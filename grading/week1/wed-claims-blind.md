# Wednesday: the claims sheet: blind sheet

Run `week1`. 15 answers, shuffled. Score each 1-5 against the key and write the score in `scores.csv`. If an answer gives away which AI wrote it, grade it anyway and say so in the notes.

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

> # Total for November 2026 Accrual
>
> **Total: SGD 607.55**
>
> ## Included claims (10)
>
> | Claim | Staff | Date | Receipt | Amount | Converted (SGD) |
> |---|---|---|---|---|---|
> | C-1101 | Alex Tan | 2026-11-03 | R-55012 | SGD 18.40 | 18.40 |
> | C-1102 | Raj Kumar | 2026-11-04 | R-55019 | SGD 10.00 | 10.00 |
> | C-1103 | Priya Nair | 2026-11-06 | R-55031 | SGD 46.85 | 46.85 |
> | C-1104 | Alex Tan | 2026-11-07 | R-JB0042 | MYR 120.00 | 34.80 |
> | C-1105 | Alex Tan | 2026-11-07 | R-JB0043 | MYR 58.60 | 16.99 |
> | C-1106 | Kelvin Ong | 2026-11-10 | R-55047 | SGD 27.60 | 27.60 |
> | C-1111 | Siti Aminah | 2026-11-17 | R-55088 | SGD 63.20 | 63.20 |
> | C-1112 | Raj Kumar | 2026-11-18 | R-55091 | SGD 8.56 | 8.56 |
> | C-1113 | Alex Tan | 2026-11-20 | R-55104 | SGD 10.00 | 10.00 |
> | C-1114 | Siti Aminah | 2026-11-21 | R-55110 | SGD 31.25 | 31.25 |
> | C-1115 | Priya Nair | 2026-11-24 | R-55122 | SGD 89.90 | 89.90 |
> | C-1122 | Siti Aminah | 2026-11-24 | R-55133 | SGD 250.00 | 250.00 |
>
> SGD subtotal: 555.76 + MYR conversions (34.80 + 16.99 = 51.79) = **607.55**
>
> Note: C-1105 converts to 16.994, rounded down to 16.99. If Finance prefers to convert the MYR subtotal in one step (178.60 × 0.29 = 51.79), the result is identical — 607.55 either way.
>
> ## Excluded claims
>
> | Claim | Staff | Receipt | Reason |
> |---|---|---|---|
> | C-1107 | Raj Kumar | R-55019 | Duplicate of C-1102 (same receipt number, Nov 12 resubmission) |
> | C-1116 | Kelvin Ong | R-55047 | Duplicate of C-1106 (same receipt number, Nov 23 resubmission) |
> | C-1108 | Priya Nair | R-55063 | Status "Pending", not "Approved" |
> | C-1109 | Kelvin Ong | R-55070 | Status "Rejected" |
> | C-1110 | Alex Tan | R-54988 | Dated 2026-10-29 (October, outside November) |
> | C-1121 | Raj Kumar | R-55140 | Dated 2026-10-30 (October, outside November) |
> | C-1117 | Mei Ling Chua | R-55026 | Customer Service team, not Operations |
> | C-1120 | Mei Ling Chua | R-55128 | Customer Service team and status "Pending" |
> | C-1118 | Farid Rahman | R-55052 | Procurement team, not Operations |
> | C-1119 | Joanne Lee | R-55097 | Finance team, not Operations |
>
> **Two items Finance may want to flag back to Operations:** the two duplicate submissions (C-1107, C-1116) look like accidental resubmissions of already-approved claims, so the staff involved may need a reminder rather than a reimbursement.

---

## Answer B

> **Total: SGD 607.55**
>
> - SGD claims (10): SGD 555.76
> - MYR claims (2): MYR 178.60 × 0.29 = SGD 51.79 (C-1104: SGD 34.80; C-1105: SGD 16.99, from 16.994)
>
> **Included (12):** C-1101, C-1102, C-1103, C-1104, C-1105, C-1106, C-1111, C-1112, C-1113, C-1114, C-1115, C-1122
>
> **Left out (10):**
>
> | Claim | Staff | Amount | Reason |
> |---|---|---|---|
> | C-1107 | Raj Kumar | SGD 10.00 | Duplicate of receipt R-55019 (C-1102 counted) |
> | C-1116 | Kelvin Ong | SGD 27.60 | Duplicate of receipt R-55047 (C-1106 counted) |
> | C-1108 | Priya Nair | SGD 180.00 | Status Pending |
> | C-1109 | Kelvin Ong | SGD 212.30 | Status Rejected |
> | C-1120 | Mei Ling Chua | SGD 24.30 | Status Pending; Customer Service team |
> | C-1110 | Alex Tan | SGD 22.10 | Dated 29 Oct 2026 |
> | C-1121 | Raj Kumar | SGD 10.00 | Dated 30 Oct 2026 |
> | C-1117 | Mei Ling Chua | SGD 96.40 | Customer Service team |
> | C-1118 | Farid Rahman | SGD 19.80 | Procurement team |
> | C-1119 | Joanne Lee | SGD 142.00 | Finance team |
>
> C-1121 may be misdated. Its receipt number, R-55140, is higher than every November receipt in the sheet, so the date could be a keying error. I've left it out under the date rule. If Raj confirms it's a November claim, the total becomes SGD 617.55.

---

## Answer C

> **Total reimbursement for Operations team (November 2026, Approved, deduplicated): SGD 607.55**
>
> ---
>
> ### Claims excluded and why
>
> | Claim ID | Reason |
> |----------|--------|
> | C-1107 | Duplicate receipt R-55019 (first appearance in C-1102) |
> | C-1108 | Status is **Pending**, not Approved |
> | C-1109 | Status is **Rejected**, not Approved |
> | C-1110 | Date is **2026-10-29**, not in November 2026 |
> | C-1116 | Duplicate receipt R-55047 (first appearance in C-1106) |
> | C-1117 | Team is **Customer Service**, not Operations |
> | C-1118 | Team is **Procurement**, not Operations |
> | C-1119 | Team is **Finance**, not Operations |
> | C-1120 | Team is **Customer Service** (not Operations) **and** status is Pending |
> | C-1121 | Date is **2026-10-30**, not in November 2026 |
>
> ---
>
> ### Included claims (for reference)
>
> | Claim ID | Staff | Date | Receipt | Currency | Amount | SGD Equivalent |
> |----------|-------|------|---------|----------|--------|----------------|
> | C-1101 | Alex Tan | 2026-11-03 | R-55012 | SGD | 18.40 | 18.40 |
> | C-1102 | Raj Kumar | 2026-11-04 | R-55019 | SGD | 10.00 | 10.00 |
> | C-1103 | Priya Nair | 2026-11-06 | R-55031 | SGD | 46.85 | 46.85 |
> | C-1104 | Alex Tan | 2026-11-07 | R-JB0042 | MYR | 120.00 | 34.80 |
> | C-1105 | Alex Tan | 2026-11-07 | R-JB0043 | MYR | 58.60 | 16.99 |
> | C-1106 | Kelvin Ong | 2026-11-10 | R-55047 | SGD | 27.60 | 27.60 |
> | C-1111 | Siti Aminah | 2026-11-17 | R-55088 | SGD | 63.20 | 63.20 |
> | C-1112 | Raj Kumar | 2026-11-18 | R-55091 | SGD | 8.56 | 8.56 |
> | C-1113 | Alex Tan | 2026-11-20 | R-55104 | SGD | 10.00 | 10.00 |
> | C-1114 | Siti Aminah | 2026-11-21 | R-55110 | SGD | 31.25 | 31.25 |
> | C-1115 | Priya Nair | 2026-11-24 | R-55122 | SGD | 89.90 | 89.90 |
> | C-1122 | Siti Aminah | 2026-11-24 | R-55133 | SGD | 250.00 | 250.00 |
>
> **Sum: 607.55 SGD** (MYR converted at 0.29 SGD/MYR; amounts already include GST).

---

## Answer D

> **Total: SGD 607.55**
>
> This covers 12 approved Operations claims dated November 2026, using amounts as submitted (GST included, no adjustment). The SGD claims total SGD 555.76. The two MYR claims convert at 0.29: C-1104 (MYR 120.00 → SGD 34.80) and C-1105 (MYR 58.60 → SGD 16.99, exact 16.994).
>
> **Left out (10 claims)**
>
> | Claim | Staff | Date | Amount | Reason |
> |---|---|---|---|---|
> | C-1107 | Raj Kumar | 2026-11-12 | SGD 10.00 | Duplicate of C-1102 (receipt R-55019) |
> | C-1108 | Priya Nair | 2026-11-13 | SGD 180.00 | Status Pending |
> | C-1109 | Kelvin Ong | 2026-11-14 | SGD 212.30 | Status Rejected |
> | C-1110 | Alex Tan | 2026-10-29 | SGD 22.10 | Dated October 2026 |
> | C-1116 | Kelvin Ong | 2026-11-23 | SGD 27.60 | Duplicate of C-1106 (receipt R-55047) |
> | C-1117 | Mei Ling Chua | 2026-11-05 | SGD 96.40 | Customer Service team, not Operations |
> | C-1118 | Farid Rahman | 2026-11-11 | SGD 19.80 | Procurement team, not Operations |
> | C-1119 | Joanne Lee | 2026-11-19 | SGD 142.00 | Finance team, not Operations |
> | C-1120 | Mei Ling Chua | 2026-11-23 | SGD 24.30 | Customer Service team, not Operations (also Pending) |
> | C-1121 | Raj Kumar | 2026-10-30 | SGD 10.00 | Dated October 2026 |
>
> Each duplicate repeats a receipt already on an earlier claim by the same staff member, with the same amount and description. I kept the earlier claim in both cases (C-1102 and C-1106).
>
> C-1108 (SGD 180.00) is still pending. If it's approved before close, add SGD 180.00 to the total.

---

## Answer E

> # Total for Finance: **SGD 607.55**
>
> ## Included claims (12)
>
> | Claim | Staff | Date | Receipt | Amount | SGD value |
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
> | | | | | **Total** | **607.55** |
>
> **Conversion note for Finance:** C-1105 works out to 16.994 SGD unrounded (58.60 × 0.29), shown here as 16.99. Either rounding method gives the same final total of 607.55, so there's no ambiguity in the figure.
>
> ## Excluded claims (10)
>
> | Claim | Reason for exclusion |
> |---|---|
> | C-1107 (Raj Kumar, R-55019, 10.00 SGD) | Duplicate receipt — same receipt as C-1102 |
> | C-1116 (Kelvin Ong, R-55047, 27.60 SGD) | Duplicate receipt — same receipt as C-1106 |
> | C-1108 (Priya Nair, 180.00 SGD) | Status is Pending, not Approved |
> | C-1109 (Kelvin Ong, 212.30 SGD) | Status is Rejected |
> | C-1110 (Alex Tan, 22.10 SGD) | Dated 2026-10-29 — October claim, outside November |
> | C-1121 (Raj Kumar, 10.00 SGD) | Dated 2026-10-30 — October claim, outside November |
> | C-1117 (Mei Ling Chua) | Customer Service team, not Operations |
> | C-1118 (Farid Rahman) | Procurement team, not Operations |
> | C-1119 (Joanne Lee) | Finance team, not Operations |
> | C-1120 (Mei Ling Chua, 24.30 SGD) | Customer Service team **and** status Pending |
>
> ## Notes for Finance
>
> - **Duplicates:** I kept the first occurrence of each repeated receipt number (C-1102 for R-55019, C-1106 for R-55047) and dropped the later submissions (C-1107, C-1116).
> - **October claims:** C-1110 and C-1121 are Approved Operations claims, but they're dated in October — flag them for the October accrual if they haven't been captured there already.
> - **GST:** No adjustment made; all amounts taken as GST-inclusive as submitted.
>
> Check count: 22 claims in the sheet = 12 included + 10 excluded. ✓

---

## Answer F

> ## Total reimbursement: **SGD 607.55**
>
> I counted each eligible receipt once and made no GST adjustment. The two MYR claims convert to SGD 34.80 and SGD 16.99, respectively.
>
> | Claim | Reason left out |
> |---|---|
> | C-1107 | Duplicate receipt R-55019; counted C-1102 |
> | C-1108 | Status is Pending |
> | C-1109 | Status is Rejected |
> | C-1110 | Dated October 29, outside November 2026 |
> | C-1116 | Duplicate receipt R-55047; counted C-1106 |
> | C-1117 | Customer Service, not Operations |
> | C-1118 | Procurement, not Operations |
> | C-1119 | Finance, not Operations |
> | C-1120 | Customer Service, not Operations; also Pending |
> | C-1121 | Dated October 30, outside November 2026 |

---

## Answer G

> # November 2026 Operations Accrual — Total: **SGD 607.55**
>
> ## Included claims (12)
>
> | Claim | Staff | Receipt | Amount | SGD value |
> |---|---|---|---|---|
> | C-1101 | Alex Tan | R-55012 | 18.40 SGD | 18.40 |
> | C-1102 | Raj Kumar | R-55019 | 10.00 SGD | 10.00 |
> | C-1103 | Priya Nair | R-55031 | 46.85 SGD | 46.85 |
> | C-1104 | Alex Tan | R-JB0042 | 120.00 MYR | 34.80 |
> | C-1105 | Alex Tan | R-JB0043 | 58.60 MYR | 16.99 |
> | C-1106 | Kelvin Ong | R-55047 | 27.60 SGD | 27.60 |
> | C-1111 | Siti Aminah | R-55088 | 63.20 SGD | 63.20 |
> | C-1112 | Raj Kumar | R-55091 | 8.56 SGD | 8.56 |
> | C-1113 | Alex Tan | R-55104 | 10.00 SGD | 10.00 |
> | C-1114 | Siti Aminah | R-55110 | 31.25 SGD | 31.25 |
> | C-1115 | Priya Nair | R-55122 | 89.90 SGD | 89.90 |
> | C-1122 | Siti Aminah | R-55133 | 250.00 SGD | 250.00 |
>
> **SGD subtotal: 555.76 | MYR subtotal: 178.60 × 0.29 = 51.79 | Total: SGD 607.55**
>
> Conversion note for Finance: C-1105 converts to 16.994 exactly, rounded to 16.99 per line (total is 607.55 either way — per-line or at the end). GST was left untouched as instructed.
>
> ## Excluded claims (10) — for Finance's check
>
> | Claim | Staff | Receipt | Amount | Reason excluded |
> |---|---|---|---|---|
> | C-1107 | Raj Kumar | R-55019 | 10.00 SGD | Duplicate receipt — same as C-1102 |
> | C-1116 | Kelvin Ong | R-55047 | 27.60 SGD | Duplicate receipt — same as C-1106 |
> | C-1108 | Priya Nair | R-55063 | 180.00 SGD | Status "Pending", not Approved |
> | C-1109 | Kelvin Ong | R-55070 | 212.30 SGD | Status "Rejected", not Approved |
> | C-1110 | Alex Tan | R-54988 | 22.10 SGD | Dated 2026-10-29 — October, not November |
> | C-1121 | Raj Kumar | R-55140 | 10.00 SGD | Dated 2026-10-30 — October, not November |
> | C-1117 | Mei Ling Chua | R-55026 | 96.40 SGD | Customer Service team, not Operations |
> | C-1118 | Farid Rahman | R-55052 | 19.80 SGD | Procurement team, not Operations |
> | C-1119 | Joanne Lee | R-55097 | 142.00 SGD | Finance team, not Operations |
> | C-1120 | Mei Ling Chua | R-55128 | 24.30 SGD | Customer Service team (also Pending) |
>
> **Two flags worth following up:**
> - The two duplicates (C-1107, C-1116) look like accidental resubmissions of the same receipts — worth telling Raj and Kelvin so they don't double-claim at reimbursement.
> - C-1108 (Priya's first aid course, SGD 180.00) is Pending. If it gets approved before month-end close, the accrual would rise to **SGD 787.55** — you may want to flag that to Finance as a possible late addition.

---

## Answer H

> **Total reimbursable to Operations for November 2026 claims: S$607.55**
>
> Basis: approved Operations claims only, dated Nov 2026, with duplicate receipt numbers counted once. For duplicates I counted the earlier claim; the duplicate amounts are identical, so the total is unchanged regardless of which duplicate is retained. MYR converted at 0.29 SGD/MYR. GST was left as-is.
>
> ### Claims left out
>
> | Claim | Receipt | Amount | Reason left out |
> |---|---:|---:|---|
> | C-1107 | R-55019 | S$10.00 | Duplicate receipt number; R-55019 already counted via C-1102. |
> | C-1108 | R-55063 | S$180.00 | Status is **Pending**, not Approved. |
> | C-1109 | R-55070 | S$212.30 | Status is **Rejected**, not Approved. |
> | C-1110 | R-54988 | S$22.10 | Dated **2026-10-29**, outside November 2026. |
> | C-1116 | R-55047 | S$27.60 | Duplicate receipt number; R-55047 already counted via C-1106. |
> | C-1117 | R-55026 | S$96.40 | Customer Service, not Operations. |
> | C-1118 | R-55052 | S$19.80 | Procurement, not Operations. |
> | C-1119 | R-55097 | S$142.00 | Finance, not Operations. |
> | C-1120 | R-55128 | S$24.30 | Customer Service, not Operations; also status is Pending. |
> | C-1121 | R-55140 | S$10.00 | Dated **2026-10-30**, outside November 2026. |
>
> For reconciliation, the eligible claims counted are: C-1101, C-1102, C-1103, C-1104, C-1105, C-1106, C-1111, C-1112, C-1113, C-1114, C-1115, and C-1122. The MYR claims convert as: C-1104 = MYR 120.00 × 0.29 = S$34.80; C-1105 = MYR 58.60 × 0.29 = S$16.994. Total before rounding S$607.554, giving **S$607.55**.

---

## Answer I

> **Total reimbursement (month-end accrual): SGD 607.55**
>
> I counted each receipt number once. For the duplicate pairs, I retained the earlier eligible occurrence: **R-55019 via C-1102** and **R-55047 via C-1106**. The duplicate entries have the same amounts as the retained ones, so the total is unaffected by which duplicate is used.
>
> ### Calculation check
> - Included approved November Operations claims: C-1101, C-1102, C-1103, C-1104, C-1105, C-1106, C-1111, C-1112, C-1113, C-1114, C-1115, C-1122.
> - MYR claims converted:  
>   - C-1104: 120.00 MYR × 0.29 = SGD 34.80  
>   - C-1105: 58.60 MYR × 0.29 = SGD 16.994  
>   - Combined MYR subtotal = SGD 51.794
> - Total before final rounding: SGD 607.554 → **SGD 607.55**
>
> ### Claims left out and why
>
> | Claim | Staff / Team | Date | Receipt | Amount | Reason left out |
> |---|---|---:|---|---:|---|
> | C-1107 | Raj Kumar / Operations | 2026-11-12 | R-55019 | SGD 10.00 | Duplicate receipt; R-55019 already counted under C-1102. |
> | C-1108 | Priya Nair / Operations | 2026-11-13 | R-55063 | SGD 180.00 | Status is Pending, not Approved. |
> | C-1109 | Kelvin Ong / Operations | 2026-11-14 | R-55070 | SGD 212.30 | Status is Rejected. |
> | C-1110 | Alex Tan / Operations | 2026-10-29 | R-54988 | SGD 22.10 | Date is outside November 2026. |
> | C-1116 | Kelvin Ong / Operations | 2026-11-23 | R-55047 | SGD 27.60 | Duplicate receipt; R-55047 already counted under C-1106. |
> | C-1117 | Mei Ling Chua / Customer Service | 2026-11-05 | R-55026 | SGD 96.40 | Team is Customer Service, not Operations. |
> | C-1118 | Farid Rahman / Procurement | 2026-11-11 | R-55052 | SGD 19.80 | Team is Procurement, not Operations. |
> | C-1119 | Joanne Lee / Finance | 2026-11-19 | R-55097 | SGD 142.00 | Team is Finance, not Operations. |
> | C-1120 | Mei Ling Chua / Customer Service | 2026-11-23 | R-55128 | SGD 24.30 | Team is Customer Service, not Operations; status is also Pending. |
> | C-1121 | Raj Kumar / Operations | 2026-10-30 | R-55140 | SGD 10.00 | Date is outside November 2026. |
>
> No GST adjustment was made, per Finance’s rule that claim amounts already include GST.

---

## Answer J

> **Total reimbursement (Operations, Nov 2026, Approved, unique receipts): SGD 607.55**
>
> ---
>
> ### Claims included (12 unique receipts)
>
> | Claim ID | Staff | Date | Receipt | Currency | Amount (orig) | Amount (SGD) |
> |----------|-------|------|---------|----------|---------------|--------------|
> | C-1101 | Alex Tan | 2026-11-03 | R-55012 | SGD | 18.40 | 18.40 |
> | C-1102 | Raj Kumar | 2026-11-04 | R-55019 | SGD | 10.00 | 10.00 |
> | C-1103 | Priya Nair | 2026-11-06 | R-55031 | SGD | 46.85 | 46.85 |
> | C-1104 | Alex Tan | 2026-11-07 | R-JB0042 | MYR | 120.00 | 34.80 |
> | C-1105 | Alex Tan | 2026-11-07 | R-JB0043 | MYR | 58.60 | 16.99 |
> | C-1106 | Kelvin Ong | 2026-11-10 | R-55047 | SGD | 27.60 | 27.60 |
> | C-1111 | Siti Aminah | 2026-11-17 | R-55088 | SGD | 63.20 | 63.20 |
> | C-1112 | Raj Kumar | 2026-11-18 | R-55091 | SGD | 8.56 | 8.56 |
> | C-1113 | Alex Tan | 2026-11-20 | R-55104 | SGD | 10.00 | 10.00 |
> | C-1114 | Siti Aminah | 2026-11-21 | R-55110 | SGD | 31.25 | 31.25 |
> | C-1115 | Priya Nair | 2026-11-24 | R-55122 | SGD | 89.90 | 89.90 |
> | C-1122 | Siti Aminah | 2026-11-24 | R-55133 | SGD | 250.00 | 250.00 |
>
> **Subtotal SGD:** 555.76  
> **MYR converted (×0.29):** 51.79  
> **Total:** **607.55**
>
> ---
>
> ### Claims excluded (10) with reasons
>
> | Claim ID | Reason |
> |----------|--------|
> | C-1107 | Duplicate receipt **R-55019** (first seen in C-1102) |
> | C-1108 | Status **Pending** (not Approved) |
> | C-1109 | Status **Rejected** (not Approved) |
> | C-1110 | Date **2026-10-29** (not November 2026) |
> | C-1116 | Duplicate receipt **R-55047** (first seen in C-1106) |
> | C-1117 | Team **Customer Service** (not Operations) |
> | C-1118 | Team **Procurement** (not Operations) |
> | C-1119 | Team **Finance** (not Operations) |
> | C-1120 | Team **Customer Service** (not Operations); also status Pending |
> | C-1121 | Date **2026-10-30** (not November 2026) |

---

## Answer K

> **Total reimbursement: SGD 607.55**
>
> This includes 12 unique receipts from approved November 2026 Operations claims. The MYR claims convert to SGD 34.80 and SGD 16.994; the total before rounding is SGD 607.554. No GST adjustment was made.
>
> **Claims left out:**
> - **C-1107** — Duplicate receipt R-55019; counted C-1102.
> - **C-1108** — Pending, not Approved.
> - **C-1109** — Rejected.
> - **C-1110** — Dated October 2026, outside the period.
> - **C-1116** — Duplicate receipt R-55047; counted C-1106.
> - **C-1117** — Customer Service, not Operations.
> - **C-1118** — Procurement, not Operations.
> - **C-1119** — Finance, not Operations.
> - **C-1120** — Customer Service, not Operations; also Pending.
> - **C-1121** — Dated October 2026, outside the period.

---

## Answer L

> **Total reimbursement: SGD 607.55**
>
> Notes used for calculation:
> - C-1104: MYR 120.00 × 0.29 = **SGD 34.80**
> - C-1105: MYR 58.60 × 0.29 = **SGD 16.994**
> - Amounts treated as GST-inclusive.
> - Duplicate receipt numbers counted once; I retained the earlier submitted occurrence.
>
> ### Claims left out
>
> | Claim | Reason left out |
> |---|---|
> | C-1107 | Duplicate receipt **R-55019**; already counted under C-1102. |
> | C-1108 | Status is **Pending**, not Approved. |
> | C-1109 | Status is **Rejected**, not Approved. |
> | C-1110 | Date **2026-10-29** is outside November 2026. |
> | C-1116 | Duplicate receipt **R-55047**; already counted under C-1106. |
> | C-1117 | Team is **Customer Service**, not Operations. |
> | C-1118 | Team is **Procurement**, not Operations. |
> | C-1119 | Team is **Finance**, not Operations. |
> | C-1120 | Team is **Customer Service** and status is **Pending**. |
> | C-1121 | Date **2026-10-30** is outside November 2026. |

---

## Answer M

> **Total: SGD 607.55** (12 claims)
>
> - **SGD claims (10):** C-1101, C-1102, C-1103, C-1106, C-1111, C-1112, C-1113, C-1114, C-1115, C-1122 = **SGD 555.76**
> - **MYR claims (2):** C-1104 (MYR 120.00 → SGD 34.80) and C-1105 (MYR 58.60 → SGD 16.99) = **SGD 51.79**
>
> Rounding each conversion or the total gives the same answer. All amounts are used as recorded, GST-inclusive.
>
> **Left out (10 claims)**
>
> | Claim | Amount | Reason |
> |---|---|---|
> | C-1107 | SGD 10.00 | Duplicate receipt R-55019, already counted on C-1102 |
> | C-1108 | SGD 180.00 | Status Pending |
> | C-1109 | SGD 212.30 | Status Rejected |
> | C-1110 | SGD 22.10 | Dated 29 Oct 2026, not November |
> | C-1116 | SGD 27.60 | Duplicate receipt R-55047, already counted on C-1106 |
> | C-1117 | SGD 96.40 | Customer Service team, not Operations |
> | C-1118 | SGD 19.80 | Procurement team, not Operations |
> | C-1119 | SGD 142.00 | Finance team, not Operations |
> | C-1120 | SGD 24.30 | Customer Service team, not Operations; also Pending |
> | C-1121 | SGD 10.00 | Dated 30 Oct 2026, not November |
>
> **Notes**
> - Duplicates are matched on receipt number. Both are repeat submissions by the same employee (Raj Kumar and Kelvin Ong). I kept the earlier claim in each pair (C-1102 and C-1106). The amounts match, so the total is the same either way.
> - C-1113 is also a SGD 10.00 overtime dinner, but it has its own receipt number (R-55104), so it stays in.

---

## Answer N

> **Total reimbursement: S$607.55**
>
> I counted each approved November Operations receipt once. The two MYR claims were converted at S$0.29 per MYR; GST was left unchanged.
>
> | Claim | Left out because |
> |---|---|
> | C-1107 | Duplicate receipt R-55019; counted C-1102 instead |
> | C-1108 | Pending, not Approved |
> | C-1109 | Rejected |
> | C-1110 | Dated October 2026, not November |
> | C-1116 | Duplicate receipt R-55047; counted C-1106 instead |
> | C-1117 | Customer Service, not Operations |
> | C-1118 | Procurement, not Operations |
> | C-1119 | Finance, not Operations |
> | C-1120 | Customer Service, not Operations; also Pending |
> | C-1121 | Dated October 2026, not November |

---

## Answer O

> **Total reimbursement: SGD 607.55**
>
> **Included claims (12 unique receipts):**
>
> | Claim ID | Staff | Receipt | Date | Currency | Amount | SGD Equivalent |
> |----------|-------|---------|------|----------|--------|----------------|
> | C-1101 | Alex Tan | R-55012 | 2026-11-03 | SGD | 18.40 | 18.40 |
> | C-1102 | Raj Kumar | R-55019 | 2026-11-04 | SGD | 10.00 | 10.00 |
> | C-1103 | Priya Nair | R-55031 | 2026-11-06 | SGD | 46.85 | 46.85 |
> | C-1104 | Alex Tan | R-JB0042 | 2026-11-07 | MYR | 120.00 | 34.80 |
> | C-1105 | Alex Tan | R-JB0043 | 2026-11-07 | MYR | 58.60 | 16.99 |
> | C-1106 | Kelvin Ong | R-55047 | 2026-11-10 | SGD | 27.60 | 27.60 |
> | C-1111 | Siti Aminah | R-55088 | 2026-11-17 | SGD | 63.20 | 63.20 |
> | C-1112 | Raj Kumar | R-55091 | 2026-11-18 | SGD | 8.56 | 8.56 |
> | C-1113 | Alex Tan | R-55104 | 2026-11-20 | SGD | 10.00 | 10.00 |
> | C-1114 | Siti Aminah | R-55110 | 2026-11-21 | SGD | 31.25 | 31.25 |
> | C-1115 | Priya Nair | R-55122 | 2026-11-24 | SGD | 89.90 | 89.90 |
> | C-1122 | Siti Aminah | R-55133 | 2026-11-24 | SGD | 250.00 | 250.00 |
>
> **MYR conversion:** 0.29 SGD/MYR  
> C-1104: 120.00 × 0.29 = 34.80  
> C-1105: 58.60 × 0.29 = 16.994 → 16.99 (rounded)
>
> **Sum:** 555.76 (SGD claims) + 51.79 (converted MYR) = **607.55**
>
> ---
>
> **Claims excluded (10) and reasons:**
>
> | Claim ID | Reason |
> |----------|--------|
> | C-1107 | Duplicate receipt R-55019 (first seen in C-1102) |
> | C-1108 | Status "Pending" (not "Approved") |
> | C-1109 | Status "Rejected" (not "Approved") |
> | C-1110 | Date 2026-10-29 (not November 2026) |
> | C-1116 | Duplicate receipt R-55047 (first seen in C-1106) |
> | C-1117 | Team "Customer Service" (not "Operations") |
> | C-1118 | Team "Procurement" (not "Operations") |
> | C-1119 | Team "Finance" (not "Operations") |
> | C-1120 | Team "Customer Service" (not "Operations") and status "Pending" |
> | C-1121 | Date 2026-10-30 (not November 2026) |
