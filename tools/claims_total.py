"""Work out Wednesday's right answer from the claims sheet, using Finance's rules in the prompt.

Run: python tools/claims_total.py
"""
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

CLAIMS = Path(__file__).resolve().parent.parent / "probation-week" / "wed-claims" / "claims.csv"
MYR_TO_SGD = Decimal("0.29")


def reimbursable(path: Path = CLAIMS) -> tuple[Decimal, list[str], dict[str, str]]:
    """Return (total in SGD rounded to cents, included claim ids, {excluded claim id: reason})."""
    total = Decimal("0")
    included: list[str] = []
    excluded: dict[str, str] = {}
    seen_receipts: set[str] = set()
    # utf-8-sig: Excel and Notepad add a byte-order mark if someone re-saves the sheet
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            cid = row["claim_id"]
            if row["team"] != "Operations":
                excluded[cid] = f"other team ({row['team']})"
            elif not row["date"].startswith("2026-11"):
                excluded[cid] = f"not November 2026 ({row['date']})"
            elif row["status"] != "Approved":
                excluded[cid] = f"status {row['status']}"
            elif row["receipt_no"] in seen_receipts:
                excluded[cid] = f"duplicate receipt {row['receipt_no']}"
            else:
                seen_receipts.add(row["receipt_no"])
                amount = Decimal(row["amount"])
                if row["currency"] == "MYR":
                    amount *= MYR_TO_SGD
                total += amount
                included.append(cid)
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), included, excluded


if __name__ == "__main__":
    total, included, excluded = reimbursable()
    print(f"Total reimbursable: SGD {total}")
    print(f"Included ({len(included)}): {', '.join(included)}")
    for cid, reason in excluded.items():
        print(f"Excluded {cid}: {reason}")
