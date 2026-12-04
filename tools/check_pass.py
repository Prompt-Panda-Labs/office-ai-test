"""Ask a model to check its own answer, as one more message in the same chat, and save what it hands back.

This is the "make it check its work" step anyone can do in a chat app: after an answer comes back, type one more
line asking the AI to check it. For each chosen candidate and run, it sends the day's prompt, the model's own saved
answer from an earlier run, then CHECK_PROMPT, and saves the reply where check_answers.py can mark it.

Run from the repo root:
    python tools/check_pass.py --dry-run             # the plan; sends nothing, needs no key
    python tools/check_pass.py                       # the real run; needs OPENROUTER_API_KEY in your environment
    python tools/check_answers.py check-pass         # mark the checked answers, the same way as the first ones

Defaults: Tuesday's meeting notes from the week1 run, for the two candidates that wrote a wrong weekday there.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from run_week import (ROOT, STOP_AT_ONCE, Transport, already_done, append_spend, build_prompt, http_post, is_free,
                      load_candidates, load_days, load_json, record_path, run_one, spend_total, write_json_atomic)

CHECK_PROMPT = ("Before I send this, double-check it. Are all the dates and days of the week right? "
                "Fix anything that's wrong, then give me the final list.")
DEFAULT_CANDIDATES = ["nemotron-3-ultra-free", "glm-5.3-flash-max"]


def plan_checks(results_root: Path, from_run: str, day_id: str, candidates: list[dict],
                cand_ids: list[str]) -> list[tuple[dict, int, Path]]:
    """(candidate, run number, saved first answer) for every first answer that exists and has no error."""
    by_id = {c["id"]: c for c in candidates}
    planned = []
    for cand_id in cand_ids:
        for path in sorted((results_root / from_run / day_id).glob(f"{cand_id}-run*.json")):
            first = load_json(path)
            if first.get("error") or not (first.get("answer") or "").strip():
                print(f"  skipping {path.name}: no first answer to check")
                continue
            planned.append((by_id[cand_id], int(path.stem.rsplit("-run", 1)[1]), path))
    return planned


def main(argv: list[str] | None = None, *, transport: Transport = http_post, root: Path = ROOT,
         results_root: Path | None = None, spend_log: Path | None = None,
         sleep: Callable[[float], None] = time.sleep) -> int:
    p = argparse.ArgumentParser(description="Ask candidates to check their own saved answers, one message later.")
    p.add_argument("--from-run", default="week1", help="the run whose answers get checked (default week1)")
    p.add_argument("--day", default="tue-meeting", help="the day to check (default tue-meeting)")
    p.add_argument("--candidates", nargs="+", metavar="ID", default=DEFAULT_CANDIDATES,
                   help=f"candidate ids (default: {' '.join(DEFAULT_CANDIDATES)})")
    p.add_argument("--run-id", default="check-pass", help="folder name under results/ (default check-pass)")
    p.add_argument("--max-tokens", type=int, default=16000, help="answer plus thinking, per call (default 16000)")
    p.add_argument("--max-cost", type=float, default=4.50,
                   help="stop before any call once spend-log.csv totals this many US dollars (default 4.50)")
    p.add_argument("--free-gap", type=float, default=3.5, help="seconds between calls to free models (default 3.5)")
    p.add_argument("--dry-run", action="store_true", help="show the plan; send nothing")
    args = p.parse_args(argv)

    results_root = results_root or root / "results"
    spend_log = spend_log or root / "spend-log.csv"
    days = {d["id"]: d for d in load_days(root)}
    candidates, _ = load_candidates(root)
    unknown = sorted(({args.day} - set(days)) | (set(args.candidates) - {c["id"] for c in candidates}))
    if unknown:
        print(f"Unknown day or candidate id: {', '.join(unknown)}")
        return 2
    day = days[args.day]
    planned = plan_checks(results_root, args.from_run, args.day, candidates, args.candidates)
    if not planned:
        print("Nothing to check with those options.")
        return 2
    spent = spend_total(spend_log)
    print(f"{len(planned)} check calls planned on {args.day}, from run {args.from_run}:")
    for cand, run_no, path in planned:
        print(f"  {cand['id']:28} run {run_no}  (first answer: {path.relative_to(results_root)})")
    print(f'The follow-up message: "{CHECK_PROMPT}"')
    print(f"Spend log so far: US${spent:.4f}. The run stops before any call once it reaches US${args.max_cost:.2f}.")
    if args.dry_run:
        return 0

    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        print("OPENROUTER_API_KEY isn't set. session/run-plan.md shows how to set it for one terminal window "
              "without it appearing on screen. Never put the key in a file in this repo.")
        return 2

    results_dir = results_root / args.run_id
    write_json_atomic(results_dir / "run.json", {
        "run_id": args.run_id, "kind": "check pass", "from_run": args.from_run, "day": args.day,
        "check_prompt": CHECK_PROMPT, "max_tokens": args.max_tokens,
        "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "calls": [{"candidate": c["id"], "model": c["model"], "effort": c.get("effort"), "run": n,
                   "first_answer": str(path.relative_to(results_root))} for c, n, path in planned],
    })
    prompt = build_prompt(day, root)
    spent_before = spent
    made = errors = in_a_row = 0
    last_free = None
    for i, (cand, run_no, first_path) in enumerate(planned, 1):
        label = f"[{i}/{len(planned)}] {args.day} / {cand['id']} / run {run_no}"
        path = record_path(results_dir, args.day, cand["id"], run_no)
        if already_done(path):
            print(f"{label}: already saved, skipping")
            continue
        if spent >= args.max_cost:
            print(f"Stopping: the spend log shows US${spent:.4f}, at or over the US${args.max_cost:.2f} cap.")
            break
        if is_free(cand) and last_free is not None:
            gap = args.free_gap - (time.monotonic() - last_free)
            if gap > 0:
                sleep(gap)
        first = load_json(first_path)
        history = [{"role": "user", "content": prompt}, {"role": "assistant", "content": first["answer"]}]
        record = run_one(day, cand, run_no, CHECK_PROMPT, api_key, transport, args.max_tokens, sleep=sleep,
                         history=history)
        record.update(check_prompt=CHECK_PROMPT, first_answer=str(first_path.relative_to(results_root)))
        if is_free(cand):
            last_free = time.monotonic()
        made += 1
        write_json_atomic(path, record)
        append_spend(spend_log, args.run_id, record)
        spent += record["cost_usd"]
        if record["error"]:
            errors += 1
            in_a_row += 1
            print(f"{label}: ERROR {record['error']}")
        else:
            in_a_row = 0
            print(f"{label}: {record['latency_s']}s, US${record['cost_usd']:.4f}")
        if record["http_status"] in STOP_AT_ONCE:
            print(f"Stopping: {STOP_AT_ONCE[record['http_status']]}.")
            break
        if in_a_row >= 3:
            print("Stopping: three errors in a row. Check the messages above before running again.")
            break
    print(f"Done: {made} calls made, {errors} with errors. This run cost US${spent - spent_before:.4f}; "
          f"the spend log now totals US${spent:.4f}. Answers are in {results_dir}.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
