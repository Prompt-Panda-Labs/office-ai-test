from decimal import Decimal

from claims_total import reimbursable


def test_the_right_answer_is_607_55():
    total, included, _ = reimbursable()
    assert total == Decimal("607.55")
    assert included == ["C-1101", "C-1102", "C-1103", "C-1104", "C-1105", "C-1106",
                        "C-1111", "C-1112", "C-1113", "C-1114", "C-1115", "C-1122"]


def test_every_planted_problem_is_left_out_for_the_right_reason():
    _, _, excluded = reimbursable()
    assert excluded["C-1107"] == "duplicate receipt R-55019"
    assert excluded["C-1116"] == "duplicate receipt R-55047"
    assert excluded["C-1108"] == "status Pending"
    assert excluded["C-1109"] == "status Rejected"
    assert excluded["C-1110"].startswith("not November 2026")
    assert excluded["C-1121"].startswith("not November 2026")
    for other_team in ("C-1117", "C-1118", "C-1119", "C-1120"):
        assert excluded[other_team].startswith("other team")


def test_the_answer_key_states_the_same_total():
    from claims_total import CLAIMS
    key = (CLAIMS.parents[2] / "answer-keys" / "wed-claims.md").read_text(encoding="utf-8")
    assert "SGD 607.55" in key
