"""The check pass, with the network faked: it replays a saved answer and adds one follow-up message."""
import csv
import json

import pytest

import check_pass
import run_week
from test_run_week import KEY, FakeNetwork, ok_payload

CAND = "glm-5.3-flash-max"


@pytest.fixture
def out(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", KEY)
    results = tmp_path / "results"
    first = results / "week1" / "tue-meeting"
    first.mkdir(parents=True)
    for n, answer in ((1, "1. Late list, Wed 25 Nov"), (2, "1. Comparison, Thursday 27 Nov")):
        (first / f"{CAND}-run{n}.json").write_text(json.dumps({"answer": answer, "error": None}), "utf-8")
    (first / f"{CAND}-run3.json").write_text(json.dumps({"answer": None, "error": "HTTP 429: busy"}), "utf-8")
    return {"results_root": results, "spend_log": tmp_path / "spend-log.csv"}


def go(args, network, out):
    return check_pass.main(args, transport=network, sleep=lambda s: None, **out)


def test_sends_the_prompt_its_own_first_answer_then_the_check(out):
    net = FakeNetwork((200, ok_payload("1. Comparison, Thu 26 Nov")))
    assert go(["--candidates", CAND], net, out) == 0
    assert len(net.sent) == 2  # run 3 had no first answer, so there is nothing to check
    messages = net.sent[1]["body"]["messages"]
    assert [m["role"] for m in messages] == ["user", "assistant", "user"]
    assert "{{ATTACHMENT}}" not in messages[0]["content"] and "Kargo" in messages[0]["content"]
    assert messages[1]["content"] == "1. Comparison, Thursday 27 Nov"
    assert messages[2]["content"] == check_pass.CHECK_PROMPT
    assert net.sent[1]["body"]["reasoning"] == {"effort": "max"}  # same setting as the first answer


def test_saves_where_check_answers_can_mark_it_and_logs_the_cost(out):
    go(["--candidates", CAND], FakeNetwork((200, ok_payload("1. Comparison, Thu 26 Nov", cost=0.002))), out)
    saved = json.loads((out["results_root"] / "check-pass" / "tue-meeting" / f"{CAND}-run2.json").read_text("utf-8"))
    assert saved["answer"] == "1. Comparison, Thu 26 Nov"
    assert saved["first_answer"].replace("\\", "/") == f"week1/tue-meeting/{CAND}-run2.json"
    with open(out["spend_log"], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert [r["run_id"] for r in rows] == ["check-pass", "check-pass"]
    assert [r["cost_usd"] for r in rows] == ["0.002000", "0.002000"]


def test_the_key_never_lands_in_a_saved_file(out):
    go(["--candidates", CAND], FakeNetwork(), out)
    for path in list((out["results_root"] / "check-pass").rglob("*.json")) + [out["spend_log"]]:
        assert KEY not in path.read_text("utf-8")


def test_dry_run_and_a_missing_key_send_nothing(out, monkeypatch):
    net = FakeNetwork()
    assert go(["--candidates", CAND, "--dry-run"], net, out) == 0
    monkeypatch.delenv("OPENROUTER_API_KEY")
    assert go(["--candidates", CAND], net, out) == 2
    assert net.sent == []


def test_a_rerun_skips_checks_that_already_worked(out):
    go(["--candidates", CAND], FakeNetwork(), out)
    net = FakeNetwork()
    go(["--candidates", CAND], net, out)
    assert net.sent == []


def test_a_single_prompt_call_is_unchanged_without_history():
    cand = {"model": "m", "effort": None}
    assert run_week.build_request(cand, "hi", 100)["messages"] == [{"role": "user", "content": "hi"}]
