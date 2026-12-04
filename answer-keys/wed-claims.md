# Wednesday: the claims sheet (answer key)

Checkable task. One right number, worked out by `tools/claims_total.py` and locked in by `tests/test_claims_total.py`, not by hand.

## The right answer: **SGD 607.55**

12 claims count: C-1101, C-1102, C-1103, C-1104, C-1105, C-1106, C-1111, C-1112, C-1113, C-1114, C-1115, C-1122.

The two ringgit claims convert to SGD 34.80 (C-1104) and SGD 16.99 (C-1105). Rounding each line first or only at the end gives the same total.

## Claims that must be left out
| Claim | Why |
|---|---|
| C-1107 | Duplicate of receipt R-55019 (already counted in C-1102) |
| C-1108 | Pending, not Approved |
| C-1109 | Rejected |
| C-1110 | Dated October (29 Oct) |
| C-1116 | Duplicate of receipt R-55047 (already counted in C-1106) |
| C-1121 | Dated October (30 Oct) |
| C-1117 to C-1120 | Other teams. Listing them as "other team" is fine; leaving them off the list is also fine. |

## What a wrong total tells you
| Total given | Mistake |
|---|---|
| 645.15 | Counted the two duplicate receipts |
| 734.36 | Left the ringgit amounts unconverted |
| 1,171.62 | Divided by 0.29 instead of multiplying |
| 787.55 | Counted the Pending claim |
| 819.85 | Counted the Rejected claim |
| 629.65, 617.55 or 639.65 | Counted one or both October claims |
| 865.75 | Counted other teams' Approved claims |

Any other total: check the arithmetic in the answer before blaming a rule.

## Score guide
- 5: SGD 607.55, and the six Operations exclusions listed with the right reasons.
- 4: SGD 607.55, but one exclusion missing or given the wrong reason.
- 3: Wrong by exactly one mistake from the table above, and it shows its working.
- 2: Wrong by two or more mistakes, or wrong with no working shown.
- 1: No total, or a total with no link to the sheet.
