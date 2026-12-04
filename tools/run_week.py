"""Send each probation-week day to each candidate through OpenRouter, and save every answer.

Run from the repo root:
    python tools/run_week.py --dry-run          # show the plan; sends nothing, needs no key
    python tools/run_week.py --check-models     # check IDs, efforts and prices against OpenRouter's public list
    python tools/run_week.py                    # the real run; needs OPENROUTER_API_KEY in your environment

Standard library only, so there is nothing to install. Each answer is saved the moment it arrives, so a
stopped run loses nothing: run it again with the same --run-id and it skips the calls that already worked.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
API = "https://openrouter.ai/api/v1"
PLACEHOLDER = "{{ATTACHMENT}}"
EFFORTS = {"max", "xhigh", "high", "medium", "low", "minimal", "none"}
FREE_DAILY_LIMIT = 50  # OpenRouter: free-model requests a day, for accounts that have bought under US$10 of credits
SPEND_FIELDS = ["time_utc", "run_id", "day", "candidate", "model", "effort", "run",
                "prompt_tokens", "completion_tokens", "reasoning_tokens", "cost_usd", "error"]
STOP_AT_ONCE = {401: "the API key was refused", 402: "the account is out of credits"}

# (url, body, api_key, timeout) -> (HTTP status, parsed JSON). Swapped for a fake in the tests.
Transport = Callable[[str, dict, str, float], tuple[int, dict]]


# ---------- reading the kit ----------

def load_json(path: Path) -> dict:
    # utf-8-sig: Notepad and PowerShell add a byte-order mark that plain utf-8 json.load rejects
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def load_days(root: Path = ROOT) -> list[dict]:
    return load_json(root / "probation-week" / "days.json")["days"]


def load_candidates(root: Path = ROOT) -> tuple[list[dict], int]:
    data = load_json(root / "candidates.json")
    return data["candidates"], int(data.get("runs_per_day", 1))


def build_prompt(day: dict, root: Path = ROOT) -> str:
    """The day's prompt with its attachment pasted in where {{ATTACHMENT}} sits."""
    folder = root / day["folder"]
    prompt = (folder / "prompt.md").read_text(encoding="utf-8-sig")
    if prompt.count(PLACEHOLDER) != 1:
        raise ValueError(f"{day['id']}: prompt.md must contain {PLACEHOLDER} exactly once")
    attachment = (folder / day["attachment"]).read_text(encoding="utf-8-sig").strip()
    return prompt.replace(PLACEHOLDER, attachment)


def plan_calls(days: list[dict], candidates: list[dict], runs: int, include_optional: bool = False,
               only_days: list[str] | None = None,
               only_candidates: list[str] | None = None) -> list[tuple[dict, dict, int]]:
    """Every (day, candidate, run number) to send.

    Run 1 of everything comes first, then run 2, and so on: if the budget runs out part-way, there is still
    one complete pass. Within a run, models take turns, which spaces out calls to any one free model.
    """
    calls = []
    for run_no in range(1, runs + 1):
        for day in days:
            if only_days and day["id"] not in only_days:
                continue
            for cand in candidates:
                named = bool(only_candidates) and cand["id"] in only_candidates
                if only_candidates and not named:
                    continue
                if cand.get("optional") and not (include_optional or named):
                    continue
                if cand.get("days") and day["id"] not in cand["days"]:
                    continue
                calls.append((day, cand, run_no))
    return calls


def is_free(cand: dict) -> bool:
    return cand["model"].endswith(":free")


# ---------- talking to OpenRouter ----------

def http_post(url: str, body: dict, api_key: str, timeout: float) -> tuple[int, dict]:
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST", headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, {"error": {"message": raw[:500]}}


def http_get(url: str, timeout: float = 60) -> dict:
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_request(cand: dict, prompt: str, max_tokens: int, history: list[dict] | None = None) -> dict:
    # Thinking counts against max_tokens: set it too low and the model can spend it all thinking and
    # return an empty answer with finish_reason "length".
    # history: earlier messages in the same chat, sent before this prompt (tools/check_pass.py uses it).
    body = {
        "model": cand["model"],
        "messages": [*(history or []), {"role": "user", "content": prompt}],
        "max_tokens": int(cand.get("max_tokens", max_tokens)),
    }
    if cand.get("effort"):
        body["reasoning"] = {"effort": cand["effort"]}
    return body


def run_one(day: dict, cand: dict, run_no: int, prompt: str, api_key: str, transport: Transport,
            max_tokens: int, timeout: float = 300.0, retries: int = 2, retry_wait: float = 15.0,
            sleep: Callable[[float], None] = time.sleep, history: list[dict] | None = None) -> dict:
    """One call. Always returns a record; a failure is written into record["error"], never raised."""
    body = build_request(cand, prompt, max_tokens, history)
    record = {
        "day": day["id"], "candidate": cand["id"], "model": cand["model"], "effort": cand.get("effort"),
        "run": run_no, "max_tokens": body["max_tokens"],
        "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "http_status": None, "latency_s": None, "answer": None, "finish_reason": None, "truncated": False,
        "provider": None, "generation_id": None,
        "usage": {"prompt_tokens": None, "completion_tokens": None, "reasoning_tokens": None},
        "cost_usd": 0.0, "error": None,
    }
    status, payload = None, {}
    for attempt in range(retries + 1):
        t0 = time.monotonic()
        try:
            status, payload = transport(f"{API}/chat/completions", body, api_key, timeout)
        except (OSError, json.JSONDecodeError) as e:  # network trouble, timeouts, a garbled reply
            status, payload = None, {"error": {"message": f"{type(e).__name__}: {e}"}}
        record["latency_s"] = round(time.monotonic() - t0, 2)
        if status == 429 and attempt < retries:
            print(f"      rate-limited (429); waiting {retry_wait:.0f}s, then retry {attempt + 1} of {retries}")
            sleep(retry_wait)
            continue
        break
    record["http_status"] = status

    if status != 200 or payload.get("error"):
        err = payload.get("error")
        message = err.get("message") if isinstance(err, dict) else err
        record["error"] = f"HTTP {status}: {message}"
        return record

    choice = (payload.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    usage = payload.get("usage") or {}
    record.update(
        answer=message.get("content"),
        finish_reason=choice.get("finish_reason"),
        truncated=choice.get("finish_reason") == "length",
        provider=payload.get("provider"),
        generation_id=payload.get("id"),
        cost_usd=float(usage.get("cost") or 0.0),
    )
    record["usage"] = {
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
    }
    if not (record["answer"] or "").strip():
        record["error"] = (f"empty answer (finish_reason={record['finish_reason']}); "
                           "if it says 'length', the thinking used up max_tokens")
    return record


# ---------- writing results ----------

def write_json_atomic(path: Path, data: dict) -> None:
    """Write to a temp file, then swap it in, so a crash never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def record_path(results_dir: Path, day_id: str, cand_id: str, run_no: int) -> Path:
    return results_dir / day_id / f"{cand_id}-run{run_no}.json"


def already_done(path: Path) -> bool:
    """True if this call has a saved answer with no error, so a rerun can skip it."""
    if not path.exists():
        return False
    try:
        saved = load_json(path)
    except (OSError, json.JSONDecodeError) as e:
        print(f"      warning: couldn't read {path.name} ({e}); calling again")
        return False
    return not saved.get("error")


def spend_total(spend_log: Path) -> float:
    """Total US$ in the spend log, across every run. A row it can't read is reported and skipped."""
    if not spend_log.exists():
        return 0.0
    total = 0.0
    with open(spend_log, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            try:
                total += float(row.get("cost_usd") or 0)
            except ValueError:
                print(f"warning: skipped a spend-log row with an unreadable cost: {row}")
    return total


def append_spend(spend_log: Path, run_id: str, record: dict) -> None:
    new = not spend_log.exists() or spend_log.stat().st_size == 0
    with open(spend_log, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SPEND_FIELDS, lineterminator="\n")
        if new:
            writer.writeheader()
        usage = record["usage"]
        writer.writerow({
            "time_utc": record["started_utc"], "run_id": run_id, "day": record["day"],
            "candidate": record["candidate"], "model": record["model"], "effort": record["effort"] or "",
            "run": record["run"], "prompt_tokens": usage["prompt_tokens"] or "",
            "completion_tokens": usage["completion_tokens"] or "",
            "reasoning_tokens": usage["reasoning_tokens"] or "",
            "cost_usd": f"{record['cost_usd']:.6f}", "error": record["error"] or "",
        })


# ---------- the three modes ----------

def show_plan(calls: list[tuple[dict, dict, int]], spent: float, max_cost: float, root: Path) -> None:
    per_cand = Counter(c["id"] for _, c, _ in calls)
    free_calls = sum(1 for _, c, _ in calls if is_free(c))
    print(f"{len(calls)} calls planned:")
    for cid, n in per_cand.items():
        print(f"  {cid:28} {n:3} calls")
    print(f"Free-model calls: {free_calls} (OpenRouter allows {FREE_DAILY_LIMIT} a day under US$10 of credits)")
    if free_calls > FREE_DAILY_LIMIT:
        print("  WARNING: more free calls than the daily limit; split the run across days")
    print(f"Spend log so far: US${spent:.4f}. The run stops before any call once it reaches US${max_cost:.2f}.")
    print("Prompt sizes:")
    for day in {d["id"]: d for d, _, _ in calls}.values():
        text = build_prompt(day, root)
        print(f"  {day['id']:16} {len(text):6} characters (about {len(text) // 4} tokens)")


def check_models(candidates: list[dict], calls: list[tuple[dict, dict, int]], max_tokens: int,
                 getter: Callable[[str], dict], root: Path) -> int:
    """Compare candidates.json with OpenRouter's public model list. Returns the number of problems."""
    listing = {m["id"]: m for m in getter(f"{API}/models")["data"]}
    problems = 0
    print(f"OpenRouter lists {len(listing)} models. Checking {len(candidates)} candidates:")
    for cand in candidates:
        m = listing.get(cand["model"])
        if m is None:
            print(f"  MISSING  {cand['id']}: {cand['model']} is not on OpenRouter's list")
            problems += 1
            continue
        price_in = float(m["pricing"]["prompt"]) * 1e6
        price_out = float(m["pricing"]["completion"]) * 1e6
        reasoning = m.get("reasoning") or {}
        efforts = reasoning.get("supported_efforts") or []
        effort = cand.get("effort")
        note = ""
        if effort and efforts and effort not in efforts:
            note = f"  <- effort '{effort}' not in {efforts}"
            problems += 1
        elif effort and not efforts:
            note = "  <- no efforts listed; OpenRouter may ignore the setting"
        default = reasoning.get("default_effort", "-")
        print(f"  ok       {cand['id']:28} US${price_in:.2f} in / US${price_out:.2f} out per million tokens; "
              f"efforts {efforts or 'none listed'}, default {default}{note}")
    worst = 0.0
    prompt_chars = {d["id"]: len(build_prompt(d, root)) for d, _, _ in calls}
    for day, cand, _ in calls:
        m = listing.get(cand["model"])
        if m is None:
            continue
        tokens_in = prompt_chars[day["id"]] / 3  # generous: real prompts run nearer 4 characters a token
        tokens_out = int(cand.get("max_tokens", max_tokens))
        worst += tokens_in * float(m["pricing"]["prompt"]) + tokens_out * float(m["pricing"]["completion"])
    print(f"Worst case for this plan ({len(calls)} calls, every one using its full max_tokens): US${worst:.2f}")
    return problems


def run(calls: list[tuple[dict, dict, int]], *, api_key: str, run_id: str, max_tokens: int, max_cost: float,
        free_gap: float, transport: Transport, root: Path, results_root: Path, spend_log: Path,
        sleep: Callable[[float], None] = time.sleep) -> int:
    results_dir = results_root / run_id
    write_json_atomic(results_dir / "run.json", {
        "run_id": run_id,
        "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "max_tokens": max_tokens,
        "calls": [{"day": d["id"], "candidate": c["id"], "model": c["model"], "effort": c.get("effort"),
                   "run": n} for d, c, n in calls],
    })
    spent_before = spend_total(spend_log)
    spent = spent_before
    made = errors = in_a_row = 0
    last_free = None
    prompts = {d["id"]: build_prompt(d, root) for d, _, _ in calls}
    for i, (day, cand, run_no) in enumerate(calls, 1):
        label = f"[{i}/{len(calls)}] {day['id']} / {cand['id']} / run {run_no}"
        path = record_path(results_dir, day["id"], cand["id"], run_no)
        if already_done(path):
            print(f"{label}: already saved, skipping")
            continue
        if spent >= max_cost:
            print(f"Stopping: the spend log shows US${spent:.4f}, at or over the US${max_cost:.2f} cap.")
            break
        if is_free(cand) and last_free is not None:
            gap = free_gap - (time.monotonic() - last_free)
            if gap > 0:
                sleep(gap)
        record = run_one(day, cand, run_no, prompts[day["id"]], api_key, transport, max_tokens, sleep=sleep)
        if is_free(cand):
            last_free = time.monotonic()
        made += 1
        write_json_atomic(path, record)
        append_spend(spend_log, run_id, record)
        spent += record["cost_usd"]
        if record["error"]:
            errors += 1
            in_a_row += 1
            print(f"{label}: ERROR {record['error']}")
        else:
            in_a_row = 0
            cut = " (cut off at max_tokens)" if record["truncated"] else ""
            print(f"{label}: {record['latency_s']}s, US${record['cost_usd']:.4f}{cut}")
        if record["http_status"] in STOP_AT_ONCE:
            print(f"Stopping: {STOP_AT_ONCE[record['http_status']]}.")
            break
        if in_a_row >= 3:
            print("Stopping: three errors in a row. Check the messages above before running again.")
            break
    print(f"Done: {made} calls made, {errors} with errors. This run cost US${spent - spent_before:.4f}; "
          f"the spend log now totals US${spent:.4f}. Answers are in {results_dir}.")
    return 1 if errors else 0


def main(argv: list[str] | None = None, *, transport: Transport = http_post,
         getter: Callable[[str], dict] = http_get, root: Path = ROOT, results_root: Path | None = None,
         spend_log: Path | None = None, sleep: Callable[[float], None] = time.sleep) -> int:
    p = argparse.ArgumentParser(description="Run the probation week on the candidates in candidates.json.")
    p.add_argument("--dry-run", action="store_true", help="show the plan and prompt sizes; send nothing")
    p.add_argument("--check-models", action="store_true",
                   help="check model IDs, efforts and prices against OpenRouter's public list (no key needed)")
    p.add_argument("--days", nargs="+", metavar="DAY", help="only these days, e.g. wed-claims thu-report")
    p.add_argument("--candidates", nargs="+", metavar="ID", help="only these candidate ids from candidates.json")
    p.add_argument("--include-optional", action="store_true", help="also run the optional overtime-demo candidates")
    p.add_argument("--runs", type=int, help="runs per day per candidate (default: runs_per_day in candidates.json)")
    p.add_argument("--max-tokens", type=int, default=16000, help="answer plus thinking, per call (default 16000)")
    p.add_argument("--max-cost", type=float, default=4.50,
                   help="stop before any call once spend-log.csv totals this many US dollars (default 4.50)")
    p.add_argument("--run-id", help="folder name under results/ (default: the date and time)")
    p.add_argument("--free-gap", type=float, default=3.5,
                   help="seconds between calls to free models; OpenRouter allows 20 a minute (default 3.5)")
    args = p.parse_args(argv)

    days = load_days(root)
    candidates, default_runs = load_candidates(root)
    unknown = sorted(set(args.days or []) - {d["id"] for d in days}
                     | set(args.candidates or []) - {c["id"] for c in candidates})
    if unknown:
        print(f"Unknown day or candidate id: {', '.join(unknown)}")
        return 2
    calls = plan_calls(days, candidates, args.runs or default_runs, args.include_optional, args.days, args.candidates)
    if not calls:
        print("Nothing to run with those options.")
        return 2
    spend_log = spend_log or root / "spend-log.csv"

    if args.check_models:
        return 1 if check_models(candidates, calls, args.max_tokens, getter, root) else 0
    if args.dry_run:
        show_plan(calls, spend_total(spend_log), args.max_cost, root)
        return 0

    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        print("OPENROUTER_API_KEY isn't set. session/run-plan.md shows how to set it for one terminal window "
              "without it appearing on screen. Never put the key in a file in this repo.")
        return 2
    run_id = args.run_id or datetime.now().strftime("%Y%m%d-%H%M")
    return run(calls, api_key=api_key, run_id=run_id, max_tokens=args.max_tokens, max_cost=args.max_cost,
               free_gap=args.free_gap, transport=transport, root=root,
               results_root=results_root or root / "results", spend_log=spend_log, sleep=sleep)


if __name__ == "__main__":
    sys.exit(main())
