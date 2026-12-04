"""Blind sheets hide who wrote what, and the key can put it back."""
import json

import pytest

import make_blind_sheets
from make_blind_sheets import letters

CANDIDATES = [("haiku-5.5-high", "anthropic/claude-haiku-5.5"), ("gpt-6-luna-high", "openai/gpt-6-luna"),
              ("gemma-4-31b-free", "google/gemma-4-31b-it:free")]


@pytest.fixture
def run(tmp_path):
    """A fake run: three answers on Monday, plus one call that failed."""
    day_dir = tmp_path / "results" / "r1" / "mon-email"
    day_dir.mkdir(parents=True)
    for cid, model in CANDIDATES:
        record = {"day": "mon-email", "candidate": cid, "model": model, "effort": "high", "run": 1,
                  "answer": f"Hi Shirley, a reply written by {cid}.", "truncated": False, "error": None}
        (day_dir / f"{cid}-run1.json").write_text(json.dumps(record), encoding="utf-8")
    failed = {"day": "mon-email", "candidate": "glm-5.3-flash-high", "model": "z-ai/glm-5.3-flash",
              "effort": "high", "run": 1, "answer": None, "error": "HTTP 502: upstream error"}
    (day_dir / "glm-5.3-flash-high-run1.json").write_text(json.dumps(failed), encoding="utf-8")
    return {"results_root": tmp_path / "results", "grading_root": tmp_path / "grading"}


def make(run, *args):
    return make_blind_sheets.main(["r1", *args], **run)


def test_letters_run_past_z():
    assert letters(28)[:3] == ["A", "B", "C"] and letters(28)[25:] == ["Z", "AA", "AB"]


def test_the_sheet_shows_answers_and_the_key_but_no_model_names(run):
    make(run)
    sheet = (run["grading_root"] / "r1" / "mon-email-blind.md").read_text("utf-8")
    assert "## Answer A" in sheet and "## Answer C" in sheet and "## Answer D" not in sheet
    assert "Score guide" in sheet  # the answer key is on the sheet
    for _, model in CANDIDATES:
        assert model not in sheet
    assert "anthropic" not in sheet and "openai" not in sheet and "google/" not in sheet


def test_the_key_maps_every_letter_back_and_lists_the_failed_call(run):
    make(run)
    key = json.loads((run["grading_root"] / "r1" / "key-r1.json").read_text("utf-8"))
    sheet = (run["grading_root"] / "r1" / "mon-email-blind.md").read_text("utf-8")
    mapping = key["days"]["mon-email"]
    assert sorted(v["candidate"] for v in mapping.values()) == sorted(c for c, _ in CANDIDATES)
    for letter, who in mapping.items():
        section = sheet.split(f"## Answer {letter}\n")[1]
        assert f"written by {who['candidate']}." in section.split("## Answer")[0]
    assert key["not_graded"] == [{"day": "mon-email", "candidate": "glm-5.3-flash-high", "run": 1,
                                  "error": "HTTP 502: upstream error"}]


def test_the_same_run_always_gets_the_same_letters(run):
    make(run)
    first = (run["grading_root"] / "r1" / "key-r1.json").read_text("utf-8")
    make(run)
    assert (run["grading_root"] / "r1" / "key-r1.json").read_text("utf-8") == first


def test_scores_already_typed_in_are_never_overwritten(run):
    make(run)
    scores = run["grading_root"] / "r1" / "scores.csv"
    scores.write_text("day,letter,score,notes\nmon-email,A,4,good\n", encoding="utf-8")
    make(run)
    assert scores.read_text("utf-8") == "day,letter,score,notes\nmon-email,A,4,good\n"
