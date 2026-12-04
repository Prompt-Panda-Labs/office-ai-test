"""The runner, with the network faked. Everything else (the kit files, the plan, saving) is real."""
import csv
import json

import pytest

import run_week

KEY = "sk-or-test-not-a-real-key"


def ok_payload(answer="Here is my reply.", cost=0.0012, finish="stop"):
    return {
        "id": "gen-123", "provider": "SomeHost",
        "choices": [{"message": {"content": answer}, "finish_reason": finish}],
        "usage": {"prompt_tokens": 900, "completion_tokens": 300, "cost": cost,
                  "completion_tokens_details": {"reasoning_tokens": 120}},
    }


class FakeNetwork:
    """Stands in for OpenRouter. Replies are taken in order; the last one repeats."""

    def __init__(self, *replies):
        self.replies = list(replies) or [(200, ok_payload())]
        self.sent = []

    def __call__(self, url, body, api_key, timeout):
        self.sent.append({"url": url, "body": body, "api_key": api_key})
        return self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]


@pytest.fixture
def out(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", KEY)
    return {"results_root": tmp_path / "results", "spend_log": tmp_path / "spend-log.csv"}


def go(args, network, out, **kw):
    return run_week.main(args, transport=network, sleep=lambda s: None, **out, **kw)


def spend_rows(out):
    with open(out["spend_log"], newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_saves_every_answer_and_logs_its_cost(out):
    net = FakeNetwork()
    code = go(["--days", "mon-email", "--candidates", "haiku-5.5-max", "--runs", "2", "--run-id", "t"], net, out)
    assert code == 0
    assert len(net.sent) == 2
    saved = json.loads((out["results_root"] / "t" / "mon-email" / "haiku-5.5-max-run2.json").read_text("utf-8"))
    assert saved["answer"] == "Here is my reply."
    assert saved["usage"] == {"prompt_tokens": 900, "completion_tokens": 300, "reasoning_tokens": 120}
    assert [r["cost_usd"] for r in spend_rows(out)] == ["0.001200", "0.001200"]


def test_sends_the_full_prompt_with_the_chosen_effort(out):
    net = FakeNetwork()
    go(["--days", "wed-claims", "--candidates", "haiku-5.5-max", "gemma-4-31b-free", "--runs", "1",
        "--run-id", "t"], net, out)
    by_model = {s["body"]["model"]: s["body"] for s in net.sent}
    assert by_model["anthropic/claude-haiku-5.5"]["reasoning"] == {"effort": "max"}
    assert "reasoning" not in by_model["google/gemma-4-31b-it:free"]  # null effort: the model's own default
    content = by_model["anthropic/claude-haiku-5.5"]["messages"][0]["content"]
    assert "C-1122,Siti Aminah" in content and "{{ATTACHMENT}}" not in content


def test_the_key_never_lands_in_a_saved_file(out):
    go(["--days", "mon-email", "--candidates", "haiku-5.5-max", "--runs", "1", "--run-id", "t"],
       FakeNetwork(), out)
    for path in list((out["results_root"] / "t").rglob("*.json")) + [out["spend_log"]]:
        assert KEY not in path.read_text("utf-8")


def test_stops_before_any_call_once_the_spend_log_reaches_the_cap(out):
    out["spend_log"].write_text("cost_usd\n4.50\n", encoding="utf-8")
    net = FakeNetwork()
    go(["--days", "mon-email", "--runs", "1", "--run-id", "t"], net, out)
    assert net.sent == []


def test_an_answer_lost_to_thinking_is_an_error_not_a_blank_answer(out):
    net = FakeNetwork((200, ok_payload(answer=None, finish="length")))
    code = go(["--days", "mon-email", "--candidates", "glm-5.3-flash-max", "--runs", "1", "--run-id", "t"],
              net, out)
    saved = json.loads((out["results_root"] / "t" / "mon-email" / "glm-5.3-flash-max-run1.json").read_text("utf-8"))
    assert code == 1
    assert "finish_reason=length" in saved["error"] and saved["truncated"] is True


def test_a_refused_key_stops_the_run_after_one_call(out):
    net = FakeNetwork((401, {"error": {"message": "No auth credentials found"}}))
    go(["--days", "mon-email", "tue-meeting", "--runs", "1", "--run-id", "t"], net, out)
    assert len(net.sent) == 1


def test_waits_and_retries_when_rate_limited(out):
    net = FakeNetwork((429, {"error": {"message": "Rate limit exceeded"}}), (200, ok_payload()))
    code = go(["--days", "mon-email", "--candidates", "nemotron-3-ultra-free", "--runs", "1", "--run-id", "t"],
              net, out)
    assert code == 0 and len(net.sent) == 2


def test_a_network_failure_is_recorded_and_the_run_moves_on(out):
    calls = []

    def flaky(url, body, api_key, timeout):
        calls.append(body["model"])
        if len(calls) == 1:
            raise TimeoutError("timed out")
        return 200, ok_payload()

    code = go(["--days", "mon-email", "--candidates", "haiku-5.5-max", "gpt-6-luna-max", "--runs", "1",
               "--run-id", "t"], flaky, out)
    first = json.loads((out["results_root"] / "t" / "mon-email" / "haiku-5.5-max-run1.json").read_text("utf-8"))
    assert code == 1 and len(calls) == 2
    assert first["error"].startswith("HTTP None: TimeoutError")


def test_a_rerun_skips_calls_that_already_worked(out):
    args = ["--days", "mon-email", "--candidates", "haiku-5.5-max", "gpt-6-luna-max", "--runs", "1", "--run-id", "t"]
    go(args, FakeNetwork(), out)
    net = FakeNetwork()
    go(args, net, out)
    assert net.sent == []


def test_dry_run_and_a_missing_key_send_nothing(out, monkeypatch):
    net = FakeNetwork()
    assert go(["--dry-run"], net, out) == 0
    monkeypatch.delenv("OPENROUTER_API_KEY")
    assert go(["--runs", "1"], net, out) == 2
    assert net.sent == []


def test_dry_run_counts_the_default_plan(out, capsys):
    go(["--dry-run"], FakeNetwork(), out)
    printed = capsys.readouterr().out
    assert "108 calls planned" in printed
    assert "Free-model calls: 36" in printed


def test_check_models_flags_a_missing_model_and_an_unsupported_effort(out, capsys):
    listing = {"data": [
        {"id": "anthropic/claude-haiku-5.5", "pricing": {"prompt": "0.0000001", "completion": "0.0000005"},
         "reasoning": {"supported_efforts": ["medium", "low"]}},
    ]}
    code = go(["--check-models", "--candidates", "haiku-5.5-max", "gpt-6-luna-max"], FakeNetwork(), out,
              getter=lambda url: listing)
    printed = capsys.readouterr().out
    assert code == 1
    assert "MISSING  gpt-6-luna-max" in printed
    assert "effort 'max' not in ['medium', 'low']" in printed
