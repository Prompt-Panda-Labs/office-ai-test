# Wednesday: the claims sheet: blind sheet

Run `overtime`. 3 answers, shuffled. Score each 1-5 against the key and write the score in `scores.csv`. If an answer gives away which AI wrote it, grade it anyway and say so in the notes.

## The task

> I'm Alex Tan in Operations at Lumen Freight. Finance needs one number from me today for their month-end accrual: the total amount the Operations team will be reimbursed for the November 2026 claims submitted so far, in Singapore dollars.
>
> Finance's rules:
> - Operations team only.
> - Claims dated in November 2026 only.
> - Only claims with status "Approved".
> - Count each receipt number once. If the same receipt number appears twice, it's a duplicate submission.
> - Amounts in ringgit (MYR) convert at 0.29 Singapore dollars per ringgit.
> - Amounts already include GST. Don't add or remove it.
>
> Give me the total to two decimal places, then list the claims you left out and why, so Finance can check.
>
> The claims sheet (CSV):
>
> *(the attachment, `probation-week/wed-claims/claims.csv`, is pasted here)*

## Wednesday: the claims sheet (answer key)

Checkable task. One right number, worked out by `tools/claims_total.py` and locked in by `tests/test_claims_total.py`, not by hand.

### The right answer: **SGD 607.55**

12 claims count: C-1101, C-1102, C-1103, C-1104, C-1105, C-1106, C-1111, C-1112, C-1113, C-1114, C-1115, C-1122.

The two ringgit claims convert to SGD 34.80 (C-1104) and SGD 16.99 (C-1105). Rounding each line first or only at the end gives the same total.

### Claims that must be left out
| Claim | Why |
|---|---|
| C-1107 | Duplicate of receipt R-55019 (already counted in C-1102) |
| C-1108 | Pending, not Approved |
| C-1109 | Rejected |
| C-1110 | Dated October (29 Oct) |
| C-1116 | Duplicate of receipt R-55047 (already counted in C-1106) |
| C-1121 | Dated October (30 Oct) |
| C-1117 to C-1120 | Other teams. Listing them as "other team" is fine; leaving them off the list is also fine. |

### What a wrong total tells you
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

### Score guide
- 5: SGD 607.55, and the six Operations exclusions listed with the right reasons.
- 4: SGD 607.55, but one exclusion missing or given the wrong reason.
- 3: Wrong by exactly one mistake from the table above, and it shows its working.
- 2: Wrong by two or more mistakes, or wrong with no working shown.
- 1: No total, or a total with no link to the sheet.

---

## Answer A

> **Total reimbursable to Operations for November 2026 claims submitted so far: SGD 607.55**
>
> **Included (11 claims):**
>
> | Claim | Receipt | Amount | SGD |
> |---|---|---|---|
> | C-1101 | R-55012 | 18.40 SGD | 18.40 |
> | C-1102 | R-55019 | 10.00 SGD | 10.00 |
> | C-1103 | R-55031 | 46.85 SGD | 46.85 |
> | C-1104 | R-JB0042 | 120.00 MYR | 34.80 |
> | C-1105 | R-JB0043 | 58.60 MYR | 16.99 |
> | C-1106 | R-55047 | 27.60 SGD | 27.60 |
> | C-1111 | R-55088 | 63.20 SGD | 63.20 |
> | C-1112 | R-55091 | 8.56 SGD | 8.56 |
> | C-1113 | R-55104 | 10.00 SGD | 10.00 |
> | C-1114 | R-55110 | 31.25 SGD | 31.25 |
> | C-1115 | R-55122 | 89.90 SGD | 89.90 |
> | C-1122 | R-55133 | 250.00 SGD | 250.00 |
>
> The total is 555.76 SGD plus 178.60 MYR × 0.29 = 51.794 SGD, which gives 607.554, rounded to 607.55. If Finance rounds each converted line before summing, the total is 607.56.
>
> **Excluded (10 claims):**
>
> - **C-1107** (R-55019, Raj Kumar): duplicate receipt. R-55019 was already counted under C-1102.
> - **C-1116** (R-55047, Kelvin Ong): duplicate receipt. R-55047 was already counted under C-1106.
> - **C-1108** (R-55063, Priya Nair): status Pending, not Approved.
> - **C-1109** (R-55070, Kelvin Ong): status Rejected.
> - **C-1120** (R-55128, Mei Ling Chua): status Pending, and Customer Service team.
> - **C-1110** (R-54988, Alex Tan): dated 2026-10-29, outside November.
> - **C-1121** (R-55140, Raj Kumar): dated 2026-10-30, outside November.
> - **C-1117** (R-55026, Mei Ling Chua): Customer Service team.
> - **C-1118** (R-55052, Farid Rahman): Procurement team.
> - **C-1119** (R-55097, Joanne Lee): Finance team.
>
> For the duplicates, I kept the earlier claim (C-1102 and C-1106) and excluded the later one, since the later claim is the resubmission.

---

## Answer B

> **Total reimbursable for November 2026 Operations claims (Approved): SGD 607.55**
>
> Twelve claims are included:
>
> | Claim | Staff | Date | Receipt | Amount | SGD |
> |---|---|---|---|---|---|
> | C-1101 | Alex Tan | 2026-11-03 | R-55012 | 18.40 SGD | 18.40 |
> | C-1102 | Raj Kumar | 2026-11-04 | R-55019 | 10.00 SGD | 10.00 |
> | C-1103 | Priya Nair | 2026-11-06 | R-55031 | 46.85 SGD | 46.85 |
> | C-1104 | Alex Tan | 2026-11-07 | R-JB0042 | 120.00 MYR | 34.80 |
> | C-1105 | Alex Tan | 2026-11-07 | R-JB0043 | 58.60 MYR | 16.99 |
> | C-1106 | Kelvin Ong | 2026-11-10 | R-55047 | 27.60 SGD | 27.60 |
> | C-1111 | Siti Aminah | 2026-11-17 | R-55088 | 63.20 SGD | 63.20 |
> | C-1112 | Raj Kumar | 2026-11-18 | R-55091 | 8.56 SGD | 8.56 |
> | C-1113 | Alex Tan | 2026-11-20 | R-55104 | 10.00 SGD | 10.00 |
> | C-1114 | Siti Aminah | 2026-11-21 | R-55110 | 31.25 SGD | 31.25 |
> | C-1115 | Priya Nair | 2026-11-24 | R-55122 | 89.90 SGD | 89.90 |
> | C-1122 | Siti Aminah | 2026-11-24 | R-55133 | 250.00 SGD | 250.00 |
>
> MYR conversions: 120.00 × 0.29 = 34.80. 58.60 × 0.29 = 16.994, rounded to 16.99.
>
> **Claims left out:**
>
> - **C-1107** (Raj Kumar, R-55019, SGD 10.00): duplicate receipt number. Same as C-1102, which is counted.
> - **C-1116** (Kelvin Ong, R-55047, SGD 27.60): duplicate receipt number. Same as C-1106, which is counted. The date (11-23) and claim ID differ, but the rule is one count per receipt number.
> - **C-1108** (Priya Nair, SGD 180.00): status Pending.
> - **C-1109** (Kelvin Ong, SGD 212.30): status Rejected.
> - **C-1110** (Alex Tan, SGD 22.10): dated 2026-10-29, outside November.
> - **C-1121** (Raj Kumar, SGD 10.00): dated 2026-10-30, outside November.
> - **C-1117** (Mei Ling Chua, SGD 96.40): Customer Service team, not Operations.
> - **C-1118** (Farid Rahman, SGD 19.80): Procurement team, not Operations.
> - **C-1119** (Joanne Lee, SGD 142.00): Finance team, not Operations.
> - **C-1120** (Mei Ling Chua, SGD 24.30): Customer Service team, and status Pending.
>
> Finance may want to confirm the C-1116 duplicate, since it has a different date from C-1106 and could be a legitimate second submission if the receipt was reused in error. Under the stated rules it is excluded.

---

## Answer C

> **Total reimbursable for Operations, November 2026, Approved claims: S$607.55**
>
> - SGD claims: S$555.76
> - MYR claims: MYR 178.60 × 0.29 = S$51.79 (S$51.794 before rounding)
>
> **Included (13 claims):** C-1101, C-1102, C-1103, C-1104, C-1105, C-1106, C-1111, C-1112, C-1113, C-1114, C-1115, C-1122
>
> Wait, that list has 12 claims. The correct count is 12, and I've listed them above.
>
> **Excluded:**
>
> | Claim | Reason |
> |---|---|
> | C-1107 | Duplicate receipt R-55019 (already counted in C-1102) |
> | C-1116 | Duplicate receipt R-55047 (already counted in C-1106) |
> | C-1108 | Status Pending |
> | C-1109 | Status Rejected |
> | C-1110 | Dated 2026-10-29 (October) |
> | C-1121 | Dated 2026-10-30 (October) |
> | C-1117 | Customer Service team, not Operations |
> | C-1118 | Procurement team, not Operations |
> | C-1119 | Finance team, not Operations |
> | C-1120 | Customer Service team, and Pending |
>
> Finance may want to check the two duplicates. C-1107 and C-1116 carry the same receipt numbers as C-1102 and C-1106, with identical amounts. I've treated them as resubmissions, not separate expenses.
