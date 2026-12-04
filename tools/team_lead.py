"""The team lead: reads each piece of work, decides who should do it, and hands it over.

Three rules, checked in order. The first one that fits wins:
  1. Anything with people's private details stays with a hire that doesn't train on your work.
  2. Anything someone will read as a finished piece (slides, a report, a total for Finance) goes to a
     strong cheap hire working overtime.
  3. Everything else goes to a free volunteer. If the volunteer is busy, the cheap hire covers.

Confidential work never falls back to anyone else: if the no-training hire can't be reached, the team lead
refuses. The rules are deliberately simple and err on the side of caution: a false alarm costs a few cents.

Run from the repo root:
    python tools/team_lead.py "Draft a reply to this" --file email.txt
    python tools/team_lead.py --week --dry-run     # who would get each probation-week day
    python tools/team_lead.py --week               # actually send the week (needs the keys below)

Keys: OPENROUTER_API_KEY for the volunteer and the cheap hire; OPENAI_API_KEY for the no-training hire.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from run_week import ROOT, Transport, append_spend, build_prompt, http_post, load_days, write_json_atomic

HIRES = {
    "no-training hire": {"provider": "openai", "model": "gpt-6-luna", "effort": "high",
                         "price_per_million": (0.10, 0.50)},  # OpenAI's API doesn't train on API data by default
    "cheap hire": {"provider": "openrouter", "model": "deepseek/deepseek-v4.1-flash-1017", "effort": "max"},
    "volunteer": {"provider": "openrouter", "model": "nvidia/nemotron-3-ultra-550b-a55b:free", "effort": "high"},
}
PROVIDERS = {
    "openrouter": ("https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY"),
    "openai": ("https://api.openai.com/v1/chat/completions", "OPENAI_API_KEY"),
}
PRIVATE = re.compile(
    r"\b[STFGM]\d{7}[A-Z]\b"                          # NRIC / FIN numbers
    r"|\b[689]\d{3} ?\d{4}\b"                          # Singapore phone numbers
    r"|\b(confidential|payslip|pay slip|salary slip|bank account|passport|medical record|diagnosis)\b",
    re.IGNORECASE)
PEOPLE_AND_MONEY = (re.compile(r"\b(name|staff|employee)\b", re.I), re.compile(r"\b(amount|salary|pay|claim)\b", re.I))
FINISHED_PIECE = re.compile(
    r"\b(slides?|deck|outline|report|proposal|memo|spreadsheet|total|calculate|analysis|analyse|analyze)\b",
    re.IGNORECASE)  # things you make, not topics: "what's the budget?" is a question, not a finished piece
RULES = [  # (what the rule says, does it fit?, who gets it, in order of preference)
    ("It has people's private details, so it stays with the hire that doesn't train on your work.",
     lambda request, attachment, flagged: flagged or bool(PRIVATE.search(f"{request}\n{attachment}"))
     or all(p.search(attachment.splitlines()[0] if attachment else "") for p in PEOPLE_AND_MONEY),
     ["no-training hire"]),
    ("Someone will read it as a finished piece, so it goes to the strong cheap hire, working overtime.",
     lambda request, attachment, flagged: bool(FINISHED_PIECE.search(request)),
     ["cheap hire"]),
    ("It's quick, everyday work, so a free volunteer takes it; the cheap hire covers if they're busy.",
     lambda request, attachment, flagged: True,
     ["volunteer", "cheap hire"]),
]


def decide(request: str, attachment: str = "", flagged: bool = False) -> tuple[str, list[str]]:
    """Which rule fits first: (the rule in plain English, the hires to try, in order)."""
    for words, fits, hires in RULES:
        if fits(request, attachment, flagged):
            return words, hires
    raise AssertionError("the last rule always fits")


def ask(hire_name: str, prompt: str, transport: Transport, max_tokens: int = 32000) -> dict:
    """Send the work to one hire. Returns a record; a failure goes in record["error"], never raised."""
    hire = HIRES[hire_name]
    url, key_name = PROVIDERS[hire["provider"]]
    record = {"hire": hire_name, "model": hire["model"], "effort": hire["effort"], "answer": None,
              "usage": {"prompt_tokens": None, "completion_tokens": None, "reasoning_tokens": None},
              "cost_usd": 0.0, "error": None, "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    key = os.environ.get(key_name, "").strip()
    if not key:
        record["error"] = f"{key_name} isn't set"
        return record
    body = {"model": hire["model"], "messages": [{"role": "user", "content": prompt}]}
    if hire["provider"] == "openai":
        body.update(max_completion_tokens=max_tokens, reasoning_effort=hire["effort"])
    else:
        body.update(max_tokens=max_tokens, reasoning={"effort": hire["effort"]})
    t0 = time.monotonic()
    try:
        status, payload = transport(url, body, key, 300.0)
    except OSError as e:  # network trouble or a timeout
        status, payload = None, {"error": {"message": f"{type(e).__name__}: {e}"}}
    record["latency_s"] = round(time.monotonic() - t0, 2)
    if status != 200 or payload.get("error"):
        err = payload.get("error")
        record["error"] = f"HTTP {status}: {err.get('message') if isinstance(err, dict) else err}"
        return record
    usage = payload.get("usage") or {}
    record["answer"] = ((payload.get("choices") or [{}])[0].get("message") or {}).get("content")
    record["usage"] = {"prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                       "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")}
    if "cost" in usage:
        record["cost_usd"] = float(usage["cost"])
    elif "price_per_million" in hire:  # OpenAI doesn't report cost: work it out from the listed price
        p_in, p_out = hire["price_per_million"]
        record["cost_usd"] = ((usage.get("prompt_tokens") or 0) * p_in + (usage.get("completion_tokens") or 0) * p_out) / 1e6
        record["cost_note"] = "estimated from the listed price"
    if not (record["answer"] or "").strip():
        record["error"] = "empty answer"
    return record


def handle(request: str, attachment: str = "", flagged: bool = False, transport: Transport = http_post,
           dry_run: bool = False, prompt: str | None = None) -> dict:
    """Decide from the request and attachment, then try each hire in turn until one answers.

    prompt is what gets sent; by default the request with the attachment after it.
    """
    rule, hires = decide(request, attachment, flagged)
    outcome = {"rule": rule, "hires_tried": [], "answer": None, "hire": None, "cost_usd": 0.0}
    if dry_run:
        outcome["hire"] = hires[0]
        return outcome
    prompt = prompt or f"{request}\n\n{attachment}".strip()
    for name in hires:
        record = ask(name, prompt, transport)
        outcome["hires_tried"].append(record)
        outcome["cost_usd"] += record["cost_usd"]
        if not record["error"]:
            outcome.update(answer=record["answer"], hire=name)
            break
    return outcome


def main(argv: list[str] | None = None, *, transport: Transport = http_post, root: Path = ROOT,
         results_root: Path | None = None, spend_log: Path | None = None) -> int:
    p = argparse.ArgumentParser(description="Route a piece of work to the right AI hire.")
    p.add_argument("request", nargs="?", help="what you want done")
    p.add_argument("--file", type=Path, help="a file to attach (text, markdown or CSV)")
    p.add_argument("--confidential", action="store_true", help="treat it as confidential whatever the rules say")
    p.add_argument("--week", action="store_true", help="hand out the probation week instead")
    p.add_argument("--days", nargs="+", metavar="DAY", help="with --week: only these days, e.g. wed-claims")
    p.add_argument("--dry-run", action="store_true", help="say who would get it; send nothing")
    p.add_argument("--run-id", default=datetime.now().strftime("%Y%m%d-%H%M"))
    args = p.parse_args(argv)

    if not args.week:
        if not args.request:
            p.error("give a request, or --week")
        attachment = args.file.read_text(encoding="utf-8-sig") if args.file else ""
        out = handle(args.request, attachment, args.confidential, transport, args.dry_run)
        print(f"Rule: {out['rule']}\nGoes to: {out['hire'] or 'nobody (every hire failed)'}")
        for tried in out["hires_tried"]:
            if tried["error"]:
                print(f"  {tried['hire']} couldn't take it: {tried['error']}")
        if out["answer"]:
            print(f"\n{out['answer']}\n\nCost: US${out['cost_usd']:.4f}")
        return 0 if out["answer"] or args.dry_run else 1

    results_dir = (results_root or root / "results") / f"team-lead-{args.run_id}"
    spend_log = spend_log or root / "spend-log.csv"
    failed = 0
    for day in load_days(root):
        if args.days and day["id"] not in args.days:
            continue
        request = (root / day["folder"] / "prompt.md").read_text(encoding="utf-8-sig")
        attachment = (root / day["folder"] / day["attachment"]).read_text(encoding="utf-8-sig")
        out = handle(request, attachment, False, transport, args.dry_run, prompt=build_prompt(day, root))
        print(f"{day['id']:16} -> {out['hire'] or 'nobody':17} {out['rule']}")
        if args.dry_run:
            continue
        failed += 0 if out["answer"] else 1
        write_json_atomic(results_dir / f"{day['id']}.json", {"day": day["id"], **out})
        for n, tried in enumerate(out["hires_tried"], 1):
            append_spend(spend_log, f"team-lead-{args.run_id}",
                         {**tried, "day": day["id"], "candidate": f"team-lead:{tried['hire']}", "run": n})
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
