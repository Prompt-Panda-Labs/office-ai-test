"""Turn one run's answers into blind grading sheets, one per day.

Run from the repo root:
    python tools/make_blind_sheets.py RUN_ID

Writes, under grading/RUN_ID/:
    <day>-blind.md     the task, the answer key, and every answer under a letter, with no model names
    scores.csv         a blank score sheet to fill in (never overwritten once it exists)
    key-RUN_ID.json    which letter is which model. Git ignores it. Don't open it until scoring is done.

Letters are shuffled separately for each day, so "Answer C" on Monday is not the same model as on Tuesday.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import string
import sys
from pathlib import Path

from run_week import ROOT, load_days, load_json, write_json_atomic

PLACEHOLDER = "{{ATTACHMENT}}"


def letters(n: int) -> list[str]:
    """A, B, ... Z, then AA, AB, ..."""
    out = []
    for i in range(n):
        label, i = "", i + 1
        while i:
            i, r = divmod(i - 1, 26)
            label = string.ascii_uppercase[r] + label
        out.append(label)
    return out


def load_records(run_dir: Path) -> dict[str, list[dict]]:
    """Every saved call in a run, grouped by day. A file that can't be read is reported and skipped."""
    by_day: dict[str, list[dict]] = {}
    for path in sorted(run_dir.glob("*/*.json")):
        try:
            record = load_json(path)
        except (OSError, json.JSONDecodeError) as e:
            print(f"warning: skipped {path} ({e})")
            continue
        record["_file"] = path.relative_to(run_dir).as_posix()
        by_day.setdefault(record["day"], []).append(record)
    return by_day


def assign_letters(records: list[dict], seed: str) -> tuple[dict[str, dict], list[dict]]:
    """Shuffle the answered records under letters. Returns ({letter: record}, [records with no answer])."""
    answered = sorted((r for r in records if not r.get("error")), key=lambda r: (r["candidate"], r["run"]))
    failed = [r for r in records if r.get("error")]
    random.Random(seed).shuffle(answered)
    return dict(zip(letters(len(answered)), answered)), failed


def demote_headings(markdown: str) -> str:
    """Push every heading down a level so the answer key sits inside the sheet."""
    return "\n".join("#" + line if line.startswith("#") else line for line in markdown.splitlines())


def quote(text: str) -> str:
    return "\n".join(f"> {line}" if line else ">" for line in text.strip().splitlines())


def render_sheet(day: dict, run_id: str, lettered: dict[str, dict], root: Path) -> str:
    prompt = (root / day["folder"] / "prompt.md").read_text(encoding="utf-8-sig")
    attachment = f"{day['folder']}/{day['attachment']}"
    prompt = prompt.replace(PLACEHOLDER, f"*(the attachment, `{attachment}`, is pasted here)*")
    key = (root / day["answer_key"]).read_text(encoding="utf-8-sig")
    parts = [
        f"# {day['title']}: blind sheet",
        "",
        f"Run `{run_id}`. {len(lettered)} answers, shuffled. Score each 1-5 against the key and write the "
        "score in `scores.csv`. If an answer gives away which AI wrote it, grade it anyway and say so in the notes.",
        "",
        "## The task",
        "",
        quote(prompt),
        "",
        demote_headings(key).strip(),
        "",
    ]
    for letter, record in lettered.items():
        parts += ["---", "", f"## Answer {letter}", ""]
        if record.get("truncated"):
            parts += ["*(This answer was cut off at the length limit.)*", ""]
        parts += [quote(record.get("answer") or ""), ""]
    return "\n".join(parts)


def main(argv: list[str] | None = None, *, root: Path = ROOT, results_root: Path | None = None,
         grading_root: Path | None = None) -> int:
    p = argparse.ArgumentParser(description="Make blind grading sheets for one run.")
    p.add_argument("run_id", help="the folder name under results/")
    p.add_argument("--seed", help="shuffle seed (default: the run id, so the same run always gets the same letters)")
    args = p.parse_args(argv)

    run_dir = (results_root or root / "results") / args.run_id
    if not run_dir.is_dir():
        print(f"No results folder at {run_dir}")
        return 2
    out_dir = (grading_root or root / "grading") / args.run_id
    seed = args.seed or args.run_id
    by_day = load_records(run_dir)
    key = {"run_id": args.run_id, "seed": seed, "days": {}, "not_graded": []}
    score_rows = []
    for day in load_days(root):
        records = by_day.get(day["id"])
        if not records:
            continue
        lettered, failed = assign_letters(records, f"{seed}:{day['id']}")
        sheet = out_dir / f"{day['id']}-blind.md"
        sheet.parent.mkdir(parents=True, exist_ok=True)
        sheet.write_text(render_sheet(day, args.run_id, lettered, root), encoding="utf-8", newline="\n")
        key["days"][day["id"]] = {
            letter: {k: r.get(k) for k in ("candidate", "model", "effort", "run", "_file")}
            for letter, r in lettered.items()
        }
        key["not_graded"] += [{k: r.get(k) for k in ("day", "candidate", "run", "error")} for r in failed]
        score_rows += [{"day": day["id"], "letter": letter, "score": "", "notes": ""} for letter in lettered]
        print(f"{sheet.name}: {len(lettered)} answers" + (f", {len(failed)} calls with no answer" if failed else ""))

    write_json_atomic(out_dir / f"key-{args.run_id}.json", key)
    scores = out_dir / "scores.csv"
    if scores.exists():
        print("scores.csv already exists; left it alone")
    else:
        with open(scores, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["day", "letter", "score", "notes"], lineterminator="\n")
            writer.writeheader()
            writer.writerows(score_rows)
        print(f"scores.csv: {len(score_rows)} rows to fill in")
    print(f"The key is in {out_dir / f'key-{args.run_id}.json'}. Git ignores it; keep it closed until you've scored.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
