"""The probation week and the candidate list hang together."""
import pytest

from run_week import EFFORTS, FREE_DAILY_LIMIT, PLACEHOLDER, ROOT, build_prompt, is_free, load_candidates, \
    load_days, plan_calls

DAYS = load_days()
CANDIDATES, RUNS = load_candidates()


def test_six_days_in_order():
    assert [d["id"] for d in DAYS] == ["mon-email", "tue-meeting", "wed-claims", "thu-report",
                                       "fri-policy", "weekend-forward"]


@pytest.mark.parametrize("day", DAYS, ids=lambda d: d["id"])
def test_each_day_builds_a_complete_prompt(day):
    folder = ROOT / day["folder"]
    assert (folder / "prompt.md").read_text(encoding="utf-8").count(PLACEHOLDER) == 1
    attachment = (folder / day["attachment"]).read_text(encoding="utf-8").strip()
    prompt = build_prompt(day)
    assert PLACEHOLDER not in prompt
    assert attachment.splitlines()[0] in prompt and attachment.splitlines()[-1] in prompt
    assert (ROOT / day["answer_key"]).exists()


@pytest.mark.parametrize("day", DAYS, ids=lambda d: d["id"])
def test_no_answer_key_text_reaches_a_model(day):
    prompt = build_prompt(day)
    assert "Score guide" not in prompt and "answer key" not in prompt.lower()


def test_candidates_are_well_formed():
    ids = [c["id"] for c in CANDIDATES]
    assert len(ids) == len(set(ids))
    day_ids = {d["id"] for d in DAYS}
    for c in CANDIDATES:
        assert c["effort"] is None or c["effort"] in EFFORTS, c["id"]
        assert c["model"] == c["model"].strip() and "/" in c["model"], c["id"]
        assert set(c.get("days", [])) <= day_ids, c["id"]


def test_the_default_plan_fits_the_free_daily_limit():
    calls = plan_calls(DAYS, CANDIDATES, RUNS)
    assert sum(1 for _, c, _ in calls if is_free(c)) <= FREE_DAILY_LIMIT


def test_optional_candidates_stay_out_unless_asked_for():
    plain = plan_calls(DAYS, CANDIDATES, 1)
    assert not any(c.get("optional") for _, c, _ in plain)
    with_optional = plan_calls(DAYS, CANDIDATES, 1, include_optional=True)
    opus = [(d["id"], c["id"]) for d, c, _ in with_optional if c["id"].startswith("opus")]
    assert opus == [("thu-report", "opus-5.5-low"), ("thu-report", "opus-5.5-max")]
