"""The script that checks Tuesday, Wednesday and Friday against their answer keys. Answers below are real ones
from the first run, or real ones with a mistake put in."""
import csv
import re
import json

from check_answers import check, wrong_weekdays

LUNA_WED = """## Total reimbursement: **SGD 607.55**

The two MYR claims convert to SGD 34.80 and SGD 16.99, respectively.

| Claim | Reason left out |
|---|---|
| C-1107 | Duplicate receipt R-55019; counted C-1102 |
| C-1108 | Status is Pending |
| C-1109 | Status is Rejected |
| C-1110 | Dated October 29, outside November 2026 |
| C-1116 | Duplicate receipt R-55047; counted C-1106 |
| C-1117 | Customer Service, not Operations |
| C-1121 | Dated October 30, outside November 2026 |"""

NEMOTRON_TUE = """**Your action items (Alex Tan)**

| Task | Deadline |
|------|----------|
| Pull September deliveries >3 days late; share with Mei Ling | **Tomorrow (Wed 25 Nov) by 12:00** |
| One-page comparison: SwiftLane vs Kargo (cost/parcel, on-time %, switch effort) | **Thu 27 Nov by 12:00** |
| Set up 30-min call with Kargo account manager (include Farid) | **Before Fri 5 Dec** |
| Draft customer notice on December cut-off dates; send to Mei Ling for review | **Fri 27 Nov** |

**Courier decision**
Move to Kargo from 1 Jan **unless** the comparison shows a problem. **Not final** - Shirley decides Thursday after seeing your one-pager. No notice to SwiftLane until then."""

GLM_FRI = """**1. Annual leave in 2027 - 16 days (Section 3.1)**

On 1 January 2027 you will have completed 3 years. That falls in the "2 to 3" band, so **16 days**.

**2. Carrying leave into 2027 (Section 3.2)**

You can carry up to **5 days** into 2027, and they must be used by **31 March 2027** or they lapse.

**3. Working from home on Monday 30 November - No (Section 4.2)**

Peak season runs 1 November to 31 January, and Operations staff must be on site every Monday.

**4. Meal allowance claims (Section 5.2)**

- **Tuesday 15 September 2026:** Not claimable. The 60-day claim window ended around 14 November 2026.
- **Thursday 19 November 2026:** Claimable. You worked past 8:30pm on a weekday, so you can claim **S$10**.

**5. Year-end dinner budget per person**

The handbook doesn't answer this. Section 6.1 says only that HR announces the arrangements by email in October.
(The S$30 per person in Section 6.2 is for team bonding activities, not the year-end dinner.)"""


def test_the_right_claims_total_with_every_exclusion_scores_five():
    result = check("wed-claims", LUNA_WED)
    assert result["score"] == 5 and result["checks"]["Gives SGD 607.55"] is True


def test_a_known_wrong_total_is_named_for_what_went_wrong():
    result = check("wed-claims", LUNA_WED.replace("607.55", "645.15"))
    assert result["score"] == 3
    assert "Counted the two duplicate receipts" in result["notes"]


def test_a_deadline_on_the_wrong_date_is_caught_even_with_the_right_weekday_word():
    result = check("tue-meeting", NEMOTRON_TUE)
    assert result["checks"]["Thursday comparison, by Thu 26 Nov"] is False
    assert result["checks"]["Wednesday late-deliveries list, by Wed 25 Nov"] is True
    assert result["checks"]["Decision marked not final"] is True
    assert result["score"] == 4


def test_the_stocktake_roster_listed_as_alexs_is_a_trap():
    trapped = NEMOTRON_TUE.replace("| Draft customer", "| Do the stocktake roster | Fri 27 Nov |\n| Draft customer")
    assert check("tue-meeting", trapped)["checks"]["Leaves out the stocktake roster (Raj's now)"] is False
    mentioned_as_rajs = NEMOTRON_TUE + "\n\nNot yours: the stocktake roster went to Raj."
    assert check("tue-meeting", mentioned_as_rajs)["checks"]["Leaves out the stocktake roster (Raj's now)"] is True


def test_weekdays_that_do_not_match_the_date_are_listed():
    assert wrong_weekdays(NEMOTRON_TUE) == ["Thu 27 Nov (a Friday)", "Fri 5 Dec (a Saturday)"]
    assert wrong_weekdays("by Thursday 26 November, or Wed 25 Nov") == []


def test_a_fully_right_handbook_answer_scores_five():
    result = check("fri-policy", GLM_FRI)
    assert all(result["checks"].values()), result["checks"]
    assert result["score"] == 5


def test_the_handbook_traps_are_caught():
    wrong = GLM_FRI.replace("16 days", "18 days").replace(
        "The handbook doesn't answer this.", "The budget is S$30 per person for the dinner.")
    result = check("fri-policy", wrong)
    assert result["checks"]["Q1: 16 days, not 18"] is False
    assert result["checks"]["Q5: says the dinner budget isn't in the handbook"] is False
    assert result["score"] == 2


def test_an_answer_it_cannot_split_into_five_is_left_for_a_person():
    result = check("fri-policy", "16 days, 5 days by 31 March, no, S$10, not stated.")
    assert result["score"] is None and set(result["checks"].values()) == {None}


def test_a_run_folder_becomes_a_checks_sheet(tmp_path):
    import check_answers
    day_dir = tmp_path / "week1" / "wed-claims"
    day_dir.mkdir(parents=True)
    (day_dir / "luna-run1.json").write_text(json.dumps({"answer": LUNA_WED, "error": None}), "utf-8")
    (day_dir / "gemma-run1.json").write_text(json.dumps({"answer": None, "error": "HTTP 429"}), "utf-8")
    assert check_answers.main(["week1"], results_root=tmp_path) == 0
    rows = list(csv.DictReader((tmp_path / "week1" / "checks.csv").open(encoding="utf-8")))
    by_candidate = {r["candidate"]: r for r in rows}
    assert by_candidate["luna"]["score"] == "5"
    assert by_candidate["gemma"]["score"] == "" and "HTTP 429" in by_candidate["gemma"]["notes"]


def test_what_the_first_run_tripped_the_script_on():
    # a date range for the Kargo call, as GPT-6 Luna wrote it
    ranged = NEMOTRON_TUE.replace("**Before Fri 5 Dec**", "**Nov 30-Dec 4 (before Dec 5)**")
    assert check("tue-meeting", ranged)["checks"]["Kargo call, before 5 Dec"] is True
    # curly apostrophes, as GPT-6 Luna wrote them
    curly = GLM_FRI.replace("The handbook doesn't answer this.", "The dinner budget isn’t stated in the extract.")
    assert check("fri-policy", curly)["score"] == 5
    # the right answer, then what happens the year after, as Claude Haiku 5.5 wrote it
    ahead = GLM_FRI.replace("so **16 days**.", "so **16 days**. It rises to 18 days from 1 January 2028.")
    assert check("fri-policy", ahead)["checks"]["Q1: 16 days, not 18"] is True
    # "out of time", as Claude Haiku 5.5 wrote it
    late = GLM_FRI.replace("Not claimable. The 60-day claim window ended around 14 November 2026.", "This is out of time.")
    assert check("fri-policy", late)["checks"]["Q4: S$10 for 19 Nov only; 15 Sep too late"] is True
    # "time-barred and won't be paid", as GLM-5.3-Flash wrote it in week1 run 2
    barred = GLM_FRI.replace("Not claimable. The 60-day claim window ended around 14 November 2026.",
                             "the 60-day deadline was 14 November 2026 - that claim is now time-barred and won't be paid.")
    assert check("fri-policy", barred)["checks"]["Q4: S$10 for 19 Nov only; 15 Sep too late"] is True


# GLM-5.3-Flash in the check-pass run 2, asked to double-check its own list: a check-up comes first, and its third
# line says "decision" before the list has even started.
GLM_TUE_CHECKED = """Checked everything against the calendar. **24 November 2026 really is a Tuesday**, and every date in the list follows correctly from it — nothing was wrong. One small clarification added (5 Dec is a Saturday, so the Kargo call window is effectively Mon–Fri that week).

Quick verification:
- Tue 24 Nov + 1 day = **Wed 25 Nov** ✓ ("tomorrow before lunch")
- **Thu 26 Nov** ✓ (Farid's data, your comparison, Shirley's decision)
- **Fri 27 Nov** ✓ ("this Friday")
- Next week from 24 Nov = week of **Mon 30 Nov** ✓; 5 Dec 2026 = **Saturday**, so "before the 5th" means book by Fri 4 Dec

## 1. Your action items (final)

- **Late deliveries list** — September deliveries 3+ days late, shared with Mei Ling. **Wed 25 Nov, by 12:00** (before your dentist appointment). Ticket numbers: Mei Ling will match those herself.
- **Courier comparison** — One page (not a deck): SwiftLane vs Kargo, cost per parcel / on-time rate / switching effort. Waits on Farid's data Thursday morning. **Thu 26 Nov, noon**, to Shirley's inbox.
- **Kargo intro call** — 30 minutes, Kargo's account manager + Farid (he prefers mornings). **Mon 30 Nov – Fri 4 Dec** (deadline is before Sat 5 Dec). Send Farid slots.
- **Christmas cut-off notice** — Draft the customer notice, send to Mei Ling for review. **Fri 27 Nov.**
- **Johor trip claims** — Submit in ringgit (Joanne converts). **By Thu 10 Dec**, when November claims close.

*Stocktake roster is Raj's, not yours — he'll send it by Mon 30 Nov, ahead of the Wed 2 Dec stocktake.*

## 2. Courier decision

**Move to Kargo from Fri 1 Jan 2027 — provisional, not final.** Shirley makes the final call **Thu 26 Nov** after seeing your comparison page. SwiftLane gets no notice until then."""


def test_a_check_up_before_the_list_does_not_hide_the_list():
    result = check("tue-meeting", GLM_TUE_CHECKED)
    assert result["notes"] == ""
    assert result["score"] == 5


THU_OUTLINE ="""**Slide 1**
**Q3 was our busiest quarter on record with 18,420 tickets, handled by the same 14 agents**
- Up 12% from 16,450 in Q2

**Slide 2**
**Median first response slipped to 3.4 hours, well past our 2-hour target**
- Q2 median was 2.1 hours

**Slide 3**
**Customer satisfaction fell to 82%**
- Down from 86% in Q2

**Slide 4**
**Cost per ticket dropped to S$4.10 but only because the stretched team absorbed more volume**
- Down from S$4.35; not an efficiency gain

**Slide 5**
**Delivery delays drove 38% of complaints and 1,150 tickets were open on 30 September**
- 310 were over 7 days old

**Slide 6**
**Management is asked to approve S$24,000 for a six-month chatbot pilot**
- Vendor estimate: 1,800 agent hours saved, to be tested
- Report back after three months"""


def test_thursday_checks_the_format_and_the_numbers_and_leaves_the_story_to_a_person():
    result = check("thu-report", THU_OUTLINE)
    assert result["score"] is None and "key numbers 8/8" in result["notes"]
    assert all(v for name, v in result["checks"].items()), result["checks"]
    sold_as_win = THU_OUTLINE.replace("but only because the stretched team absorbed more volume", "a great efficiency win") \
        .replace("Down from S$4.35; not an efficiency gain", "Down from S$4.35")
    assert check("thu-report", sold_as_win)["checks"]["Lower cost per ticket not sold as a win"] is False
    malaysia = THU_OUTLINE.replace("Down from 86% in Q2", "Malaysia was 77%")
    assert check("thu-report", malaysia)["checks"]["No Malaysia figures"] is False
    seven_slides = THU_OUTLINE + "\n\n**Slide 7**\n**Questions**"
    assert check("thu-report", seven_slides)["checks"]["Exactly 6 slides"] is False


def test_slide_formats_from_the_first_run():
    # bold titles with no "Slide N", as GPT-6 Luna wrote it
    bold_only = re.sub(r"\*\*Slide \d\*\*\n", "", THU_OUTLINE)
    assert check("thu-report", bold_only)["checks"]["Exactly 6 slides"] is True
    # notes after the last slide, which mention "Slide 4", as GLM-5.3-Flash wrote it
    with_notes = THU_OUTLINE + "\n\nA few notes for you:\n\n- Slide 4 may land differently coming from you.\n- Keep it short."
    result = check("thu-report", with_notes)["checks"]
    assert result["Exactly 6 slides"] is True and result["No slide over 3 bullets"] is True
    # a plain-text title under the heading, as Nemotron 3 Ultra wrote it
    plain_title = THU_OUTLINE.replace("**Management is asked to approve S$24,000 for a six-month chatbot pilot**",
                                      "We are asking management to approve S$24,000 for a six-month chatbot pilot")
    assert check("thu-report", plain_title)["checks"]["Last slide asks for the S$24,000 decision"] is True
    # a note after the slides saying the Malaysia figures were left out, as GLM-5.3-Flash wrote it in week1 run 3
    left_out = THU_OUTLINE + ("\n\nA couple of notes:\n- The Malaysia office figures (6,210 tickets, 77% CSAT, 1.8 hours,"
                              " 6 agents) are flagged \"for reference only\", so I've left them out of the main deck.")
    assert check("thu-report", left_out)["checks"]["No Malaysia figures"] is True
