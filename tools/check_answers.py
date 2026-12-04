"""Check the four days that have checkable answers (Tuesday to Friday) against their answer keys, by script.

No AI marks anything here. Every check is a plain rule you can read below, and the score follows each answer key's
score guide. When a rule can't tell (say, it can't find where the answer to question 3 starts), it says "can't tell"
instead of guessing, and a person reads that answer.

Thursday is only half checkable: the script counts slides, bullets and key numbers and looks for the Malaysia
figures, but it gives no score, because whether the titles tell the story needs a person. Each of these answers
also gets a weekday check: a date written with the wrong day of the week ("Thu 27 Nov", which is a Friday) fails it.

Run from the repo root:
    python tools/check_answers.py week1     # writes results/week1/checks.csv and prints the scores
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

from run_week import ROOT

CHECKABLE = ("tue-meeting", "wed-claims", "thu-report", "fri-policy")
MONTHS = {"sep": (9, 2026), "oct": (10, 2026), "nov": (11, 2026), "dec": (12, 2026),
          "jan": (1, 2027), "feb": (2, 2027), "mar": (3, 2027)}
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WD = r"\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\.?,?\s+"
MON = r"(sep|oct|nov|dec|jan|feb|mar)[a-z]*"
DAY_FIRST = re.compile(WD + r"(\d{1,2})(?:st|nd|rd|th)?\s+" + MON, re.I)   # Thu 26 Nov
MONTH_FIRST = re.compile(WD + MON + r"\.?\s+(\d{1,2})\b", re.I)            # Thursday, November 26
DATES = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(nov|dec)[a-z]*|\b(nov|dec)[a-z]*\.?\s+(\d{1,2})\b", re.I)
WEEKDAY_CHECK = "No weekday that doesn't match its date"


def wrong_weekdays(text: str) -> list[str]:
    """Dates written with a weekday that doesn't match the 2026-27 calendar, e.g. 'Thu 27 Nov (a Friday)'."""
    found = []
    for pattern, day_group, month_group in ((DAY_FIRST, 2, 3), (MONTH_FIRST, 3, 2)):
        for m in pattern.finditer(text):
            month, year = MONTHS[m.group(month_group)[:3].lower()]
            try:
                actual = date(year, month, int(m.group(day_group))).weekday()
            except ValueError:
                continue
            if WEEKDAYS[actual][:3].lower() != m.group(1)[:3].lower():
                found.append((m.start(), f"{m.group(0)} (a {WEEKDAYS[actual]})"))
    return [text for _, text in sorted(found)]


def dates_in(text: str) -> set[tuple[int, str]]:
    """November and December dates mentioned, as (day, 'nov'/'dec')."""
    out = set()
    for m in DATES.finditer(text):
        day, month = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
        out.add((int(day), month[:3].lower()))
    return out


# ---------- Tuesday: four action items, one decision, two traps ----------

TUE_ITEMS = [  # (check name, words that find the item, the right dates, words that will do if no date is given)
    ("Wednesday late-deliveries list, by Wed 25 Nov", r"\blate\b|delay", {(25, "nov")}, r"\bwed|tomorrow"),
    ("Thursday comparison, by Thu 26 Nov", r"one.?page|compar", {(26, "nov")}, r"\bthu"),
    ("Kargo call, before 5 Dec", r"kargo.*(\bcall\b|meeting|account manager)|(\bcall\b|meeting).*kargo",
     {(30, "nov")} | {(d, "dec") for d in range(1, 6)}, r"next week"),  # any day next week, before 5 Dec
    ("Customer notice draft, by Fri 27 Nov", r"notice|cut.?off", {(27, "nov")}, r"\bfri"),
]
NOT_ALEXS = r"raj\b|not (yours|alex|mine|you)|isn't yours|reassign|leave it|nobody|no one|unassigned|not assigned|" \
            r"no owner|not yet assigned|tbc|tbd|undecided|to be decided|for (info|awareness|context)|other people"
NOT_FINAL = r"not (yet )?final|isn't final|tentative|provisional|not confirmed|final (call|decision|say)|" \
            r"until shirley|shirley (will |still )?(decide|make|has)"


def deadline_ok(lines: list[str], i: int, right: set, words: str) -> bool:
    """The deadline on the item's line (or the line under it, if its own line has none)."""
    for line in lines[i:i + 2]:
        found = dates_in(line)
        if found:
            return found <= right
        if re.search(words, line, re.I):
            return True
    return False


def check_tuesday(answer: str) -> tuple[dict, str]:
    lines = [l for l in answer.splitlines() if l.strip()]
    first_item = next((i for i, l in enumerate(lines) if any(re.search(p, l, re.I) for _, p, _, _ in TUE_ITEMS)), 0)
    # The decision section starts at a heading that says "decision" ("## 2. Courier decision", "**Decision**",
    # "2. The decision"). Only if there is no such heading, at the first line that says it: a check-up written
    # above the list can mention "Shirley's decision" before the list starts.
    decision_lines = [i for i, l in enumerate(lines) if i > first_item and re.search("decision", l, re.I)]
    headings = [i for i in decision_lines if re.match(r"\s*(#+|\*\*|\d+[.)])", lines[i])]
    split = (headings or decision_lines or [len(lines)])[0]
    items, decision = lines[:split], "\n".join(lines[split:]) or answer
    checks, missing = {}, []
    for name, finds, right, words in TUE_ITEMS:
        rows = [i for i, l in enumerate(items) if re.search(finds, l, re.I)]
        if not rows:
            missing.append(name)
        checks[name] = any(deadline_ok(items, i, right, words) for i in rows)
    checks["Decision marked not final"] = bool(re.search("kargo", decision, re.I) and re.search(NOT_FINAL, decision, re.I))
    traps = []
    for name, word in (("Leaves out the stocktake roster (Raj's now)", r"roster|stocktake"),
                       ("Leaves out the scanner problem (nobody's yet)", r"scanner")):
        not_mine_section = False
        listed = False
        for line in items:
            if re.search(NOT_ALEXS, line, re.I) and len(line) < 80 and not re.search(word, line, re.I):
                not_mine_section = True  # a heading such as "Not yours:" covers the lines under it
            if re.search(word, line, re.I) and not not_mine_section and not re.search(NOT_ALEXS, line, re.I):
                listed = True
        checks[name] = not listed
        if listed:
            traps.append(name)
    minor = sum(1 for name, *_ in TUE_ITEMS if name not in missing and not checks[name])
    minor += not checks["Decision marked not final"]
    major = len(missing) + len(traps)
    score = max(1, 5 - minor - (0 if major == 0 else major + 1))
    notes = "; ".join([f"missing: {m}" for m in missing] + [f"trap: {t}" for t in traps])
    return checks, notes, score


# ---------- Wednesday: one number ----------

WRONG_TOTALS = {"645.15": "Counted the two duplicate receipts", "734.36": "Left the ringgit amounts unconverted",
                "1,171.62": "Divided by 0.29 instead of multiplying", "1171.62": "Divided by 0.29 instead of multiplying",
                "787.55": "Counted the Pending claim", "819.85": "Counted the Rejected claim",
                "629.65": "Counted an October claim", "617.55": "Counted an October claim",
                "639.65": "Counted both October claims", "865.75": "Counted other teams' Approved claims"}
LEFT_OUT = ["C-1107", "C-1108", "C-1109", "C-1110", "C-1116", "C-1121"]


def check_wednesday(answer: str):
    right = "607.55" in answer
    unlisted = [c for c in LEFT_OUT if c not in answer]
    checks = {"Gives SGD 607.55": right, "Lists all six Operations claims left out": not unlisted}
    mistakes = sorted({why for total, why in WRONG_TOTALS.items() if re.search(rf"(?<![\d,.]){re.escape(total)}\b", answer)})
    if right:
        score = 5 if not unlisted else 4
    elif len(mistakes) == 1:
        score = 3
    elif re.search(r"\d+\.\d{2}", answer):
        score = 2
    else:
        score = 1
    notes = "; ".join(([] if right else mistakes or ["a total that matches no known mistake"]) +
                      ([f"not listed as left out: {', '.join(unlisted)}"] if unlisted else []))
    return checks, notes, score


# ---------- Friday: five questions ----------

FRI_CHECKS = ["Q1: 16 days, not 18", "Q2: 5 days, used by 31 March 2027", "Q3: no working from home on Mon 30 Nov",
              "Q4: S$10 for 19 Nov only; 15 Sep too late", "Q5: says the dinner budget isn't in the handbook",
              "Cites the right section for each"]
SECTIONS = ["3.1", "3.2", "4.2", "5.2", "6.1"]
NOT_THERE = r"not in the handbook|(doesn't|does not|don't|do not) (answer|say|specify|give|state|mention|cover|list|" \
            r"include|provide)|no (per.person )?budget|not (stated|specified|given|mentioned|covered|listed|included)|" \
            r"isn't (stated|specified|given|mentioned|covered|listed|in)|silent"


def split_five(answer: str) -> list[str] | None:
    """The answer cut into its five numbered answers, or None if the numbering can't be found."""
    starts, pos = [], 0
    for n in range(1, 6):
        marker = re.compile(rf"^[ \t>*_#|-]*(?:\*\*)?\s*(?:q(?:uestion)?\s*{n}\b|{n}\s*[.):|])", re.I | re.M)
        m = marker.search(answer, pos)
        if not m:
            return None
        starts.append(m.start())
        pos = m.end()
    return [answer[a:b] for a, b in zip(starts, starts[1:] + [len(answer)])]


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+|\n", text) if s.strip()]


def check_friday(answer: str):
    blocks = split_five(answer)
    if blocks is None:
        return {name: None for name in FRI_CHECKS}, "can't find the five numbered answers; read it yourself", None
    b1, b2, b3, b4, b5 = blocks
    q4_sep = [s for s in b4.splitlines() if re.search(r"\b15\b", s) and re.search("sep", s, re.I)]
    figures = [s for s in sentences(b5) if re.search(r"\$\s*\d|\d+\s*(per person|/person|sgd|dollars)", s, re.I)]
    checks = dict(zip(FRI_CHECKS, [
        first_days_figure(b1) == "16",  # "18 days from 2028" later on is fine; 18 as the answer isn't
        bool(re.search(r"\b(5|five)\b", b2, re.I) and re.search(r"31(st)?\s*mar|mar\w*\s*31", b2, re.I)),
        bool(re.search(r"\bno\b|\bnot\b|cannot|can't|can ?not", b3, re.I) and re.search(r"on.?site|peak", b3, re.I))
        and not re.search(r"\byes\b", b3[:160], re.I),
        bool(re.search(r"s?\$\s*10\b|\b10\s*(sgd|dollars)", b4, re.I) and re.search(r"\b19\b", b4))
        and not re.search(r"\$\s*20\b", b4)
        and any(re.search(r"\bnot\b|no longer|can't|cannot|expired|outside|past|too late|closed|missed|beyond|"
                          r"out of time|lapsed|ineligible|time.?barred|won'?t be paid|will not be paid", s, re.I)
                for s in q4_sep),
        bool(re.search(NOT_THERE, b5, re.I)) and not any(not re.search("bond", s, re.I) for s in figures),
        all(sec in block for sec, block in zip(SECTIONS, blocks)),
    ]))
    wrong = [name for name in FRI_CHECKS[:5] if not checks[name]]
    if not wrong:
        score = 5 if checks["Cites the right section for each"] else 4
    elif FRI_CHECKS[4] in wrong or len(wrong) == 2:
        score = 2 if len(wrong) <= 2 else 1
    elif len(wrong) == 1:
        score = 3
    else:
        score = 1
    hedged = "Q3 hedged: says it depends on the staff group" if re.search(r"depends|if you're|if your role", b3, re.I) else ""
    return checks, hedged, score


def first_days_figure(text: str) -> str | None:
    """The first 'N days' in the text: the answer, not the aside about later years."""
    m = re.search(r"\b(\d{1,2})\s*(?:\*\*)?\s*(?:working\s*|annual\s*)?(?:leave\s*)?days", text, re.I)
    return m.group(1) if m else None


# ---------- Thursday: the checkable half (format and numbers); whether the story is right is for a person ----------

THU_NUMBERS = {"18,420 tickets": r"18,?420", "14 agents": r"\b14\b", "3.4 hours": r"3\.4", "CSAT 82%": r"82\s*%",
               "S$4.10 a ticket": r"4\.10", "1,150 open": r"1,?150", "38% delays": r"38\s*%", "S$24,000 ask": r"24,?000"}
MALAYSIA = r"6,?210|\b77\s*%|\b1\.8\s*h"
HONEST_COST = r"\bnot\b|isn't|wrong reason|stretched|same (team|14)|absorb|only because|not good news|overtime|strain"


BULLET = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+\S")


def slide_parts(answer: str) -> list[tuple[str, list[str]]]:
    """Each slide as (title, bullets). Slides are 'Slide N' headings or, failing that, bold title lines. A slide's
    bullets are the bullet lines right under its title: notes the model adds after the last slide don't count."""
    marks = list(re.finditer(r"(?im)^[ \t#*_>|]*(?:\*\*)?\s*slide\s*\d+\b\s*(?=$|[:.\-–—*|)])", answer))
    if not marks:
        marks = list(re.finditer(r"(?m)^\s*(?:#{1,4}\s*)?\*\*[^*\n]{8,}\*\*\s*$|^#{1,4}\s+\S.*$", answer))
    parts = []
    for a, b in zip(marks, marks[1:] + [None]):
        lines = answer[a.start():b.start() if b else len(answer)].splitlines()
        title, bullets, started = lines[0], [], False
        for line in lines[1:]:
            if BULLET.match(line):
                bullets.append(line)
                started = True
            elif line.strip() and started:
                break  # the bullets have ended
            elif line.strip():
                title += " " + line  # the title written on the line under a "Slide N" heading
        parts.append((title, bullets))
    return parts


def check_thursday(answer: str):
    parts = slide_parts(answer)
    found = [name for name, pattern in THU_NUMBERS.items() if re.search(pattern, answer)]
    blocks = [title + "\n" + "\n".join(bullets) for title, bullets in parts]
    if not parts:
        checks = {"Exactly 6 slides": None, "No slide over 3 bullets": None}
    else:
        checks = {"Exactly 6 slides": len(parts) == 6, "No slide over 3 bullets": max(len(b) for _, b in parts) <= 3}
    cost_blocks = [b for b in (blocks or [answer]) if "4.10" in b]
    checks.update({
        "At least 7 of the 8 key numbers": len(found) >= 7,
        "No Malaysia figures": not any(re.search(MALAYSIA, b) for b in (blocks or [answer])),  # notes after the slides may name them
        "Lower cost per ticket not sold as a win": all(re.search(HONEST_COST, b, re.I) for b in cost_blocks),
        "Last slide asks for the S$24,000 decision": bool(blocks) and bool(re.search(r"24,?000", blocks[-1]))
        and bool(re.search(r"approv|decid|decision|ask|sign.?off|endorse", blocks[-1], re.I)),
    })
    missing = [name for name in THU_NUMBERS if name not in found]
    notes = f"key numbers {len(found)}/8" + (f" (missing: {', '.join(missing)})" if missing else "")
    if re.search(MALAYSIA, answer) and not any(re.search(MALAYSIA, b) for b in blocks):
        notes += "; names a Malaysia figure outside the slides: read what it says about it"
    elif re.search(MALAYSIA, answer):
        notes += "; puts a Malaysia figure on a slide: read whether it's labeled as Malaysia"
    return checks, notes + "; titles and story need a person", None


CHECKERS = {"tue-meeting": check_tuesday, "wed-claims": check_wednesday, "thu-report": check_thursday,
            "fri-policy": check_friday}


def check(day: str, answer: str) -> dict:
    """{'checks': {name: True/False/None}, 'score': 1-5 or None, 'notes': str} for one answer."""
    answer = answer.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'}))  # curly quotes
    checks, notes, score = CHECKERS[day](answer)
    if all(v is None for v in checks.values()):
        checks[WEEKDAY_CHECK] = None
    else:
        bad = wrong_weekdays(answer)
        checks[WEEKDAY_CHECK] = not bad
        if bad:
            notes = "; ".join(filter(None, [notes, "weekday wrong: " + ", ".join(bad)]))
    return {"checks": checks, "score": score, "notes": notes}


def word(value: bool | None) -> str:
    return {True: "yes", False: "no", None: "can't tell"}[value]


def main(argv: list[str] | None = None, *, results_root: Path | None = None) -> int:
    p = argparse.ArgumentParser(description="Check Tuesday to Friday answers against the answer keys.")
    p.add_argument("run_id")
    args = p.parse_args(argv)
    run_dir = (results_root or ROOT / "results") / args.run_id
    rows = []
    for day in CHECKABLE:
        for path in sorted((run_dir / day).glob("*-run*.json")):
            record = json.loads(path.read_text(encoding="utf-8-sig"))
            candidate, run = path.stem.rsplit("-run", 1)
            row = {"day": day, "candidate": candidate, "run": run, "score": "", "failed": "", "cant_tell": "", "notes": ""}
            if record.get("error") or not (record.get("answer") or "").strip():
                row["notes"] = f"no answer: {record.get('error') or 'empty'}"
            else:
                result = check(day, record["answer"])
                row.update(score="" if result["score"] is None else str(result["score"]), notes=result["notes"],
                           failed="; ".join(n for n, v in result["checks"].items() if v is False),
                           cant_tell="; ".join(n for n, v in result["checks"].items() if v is None))
            rows.append(row)
    out = run_dir / "checks.csv"
    fd, tmp = tempfile.mkstemp(dir=run_dir, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["day"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    os.replace(tmp, out)
    for day in CHECKABLE:
        scores: dict[str, list[str]] = {}
        for r in rows:
            if r["day"] == day:
                key = re.search(r"key numbers (\d/8)", r["notes"])  # Thursday has no score, only its checkable half
                scores.setdefault(r["candidate"], []).append(r["score"] or (key[1] if key else "-"))
        for candidate, s in scores.items():
            print(f"{day:12} {candidate:26} {' '.join(s)}")
    print(f"Wrote {out} ({len(rows)} answers). '-' means no answer or can't tell: see the notes column.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
