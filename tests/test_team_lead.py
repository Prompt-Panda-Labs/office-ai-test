"""The team lead's rules and hand-offs, with the network faked."""
import json

import pytest

import team_lead
from team_lead import decide, handle


def ok(answer="Done.", cost=0.001):
    return 200, {"choices": [{"message": {"content": answer}, "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 1000, "completion_tokens": 200, "cost": cost}}


class FakeNetwork:
    def __init__(self, replies_by_model):
        self.replies = replies_by_model
        self.sent = []

    def __call__(self, url, body, api_key, timeout):
        self.sent.append({"url": url, "body": body})
        return self.replies.get(body["model"], ok())


@pytest.fixture(autouse=True)
def keys(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-or")
    monkeypatch.setenv("OPENAI_API_KEY", "test-oa")


def hire_for(request, attachment="", flagged=False):
    return decide(request, attachment, flagged)[1][0]


def test_the_probation_week_is_handed_out_as_designed(capsys):
    assert team_lead.main(["--week", "--dry-run"]) == 0
    routed = dict(line.split()[0:3:2] for line in capsys.readouterr().out.splitlines())
    assert routed == {"mon-email": "volunteer", "tue-meeting": "volunteer", "wed-claims": "no-training",
                      "thu-report": "cheap", "fri-policy": "volunteer", "weekend-forward": "volunteer"}


@pytest.mark.parametrize("request_text, attachment", [
    ("Tidy this list", "Tan Ah Kow, S1234567D, Operations"),       # an NRIC number
    ("Who should I call back?", "Call Mrs Goh on 9123 4567"),        # a Singapore phone number
    ("Summarise this", "STRICTLY CONFIDENTIAL: restructuring plan"),
    ("Check these", "name,team,amount\nAlex,Ops,18.40"),             # a table of people and money
])
def test_private_details_stay_with_the_no_training_hire(request_text, attachment):
    assert hire_for(request_text, attachment) == "no-training hire"


def test_you_can_mark_anything_confidential_yourself():
    assert hire_for("What's a nice way to say no?", flagged=True) == "no-training hire"


def test_finished_pieces_go_to_the_cheap_hire_and_questions_do_not():
    assert hire_for("Turn this into a six-slide outline") == "cheap hire"
    assert hire_for("What's the budget for the dinner?") == "volunteer"


def test_confidential_work_is_refused_rather_than_sent_elsewhere(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY")
    net = FakeNetwork({})
    out = handle("Tidy this", "S1234567D", transport=net)
    assert out["answer"] is None and net.sent == []
    assert out["hires_tried"][0]["error"] == "OPENAI_API_KEY isn't set"


def test_a_busy_volunteer_hands_over_to_the_cheap_hire():
    net = FakeNetwork({team_lead.HIRES["volunteer"]["model"]: (429, {"error": {"message": "Rate limit exceeded"}})})
    out = handle("What's a polite way to decline a meeting?", transport=net)
    assert out["hire"] == "cheap hire" and out["answer"] == "Done."
    assert [s["body"]["model"] for s in net.sent] == [team_lead.HIRES["volunteer"]["model"],
                                                      team_lead.HIRES["cheap hire"]["model"]]


def test_each_provider_gets_its_own_request_shape():
    net = FakeNetwork({})
    handle("Tidy this", "S1234567D", transport=net)
    handle("Write a report on this", transport=net)
    openai_body, openrouter_body = net.sent[0]["body"], net.sent[1]["body"]
    assert net.sent[0]["url"].startswith("https://api.openai.com/")
    assert openai_body["reasoning_effort"] == "high" and "max_completion_tokens" in openai_body
    assert openrouter_body["reasoning"] == {"effort": "max"} and "max_tokens" in openrouter_body


def test_openai_cost_is_worked_out_from_the_listed_price():
    net = FakeNetwork({"gpt-6-luna": (200, {"choices": [{"message": {"content": "Hi"}}],
                                             "usage": {"prompt_tokens": 1_000_000, "completion_tokens": 0}})})
    out = handle("Tidy this", "S1234567D", transport=net)
    assert out["cost_usd"] == pytest.approx(0.10)


def test_a_week_run_saves_each_day_and_logs_spend(tmp_path):
    net = FakeNetwork({})
    code = team_lead.main(["--week", "--run-id", "t"], transport=net, results_root=tmp_path,
                          spend_log=tmp_path / "spend.csv")
    assert code == 0 and len(net.sent) == 6
    saved = json.loads((tmp_path / "team-lead-t" / "wed-claims.json").read_text("utf-8"))
    assert saved["hire"] == "no-training hire"
    assert len((tmp_path / "spend.csv").read_text("utf-8").splitlines()) == 7  # header + 6 calls
