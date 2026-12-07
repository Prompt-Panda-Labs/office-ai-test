# Office AI test

**Read the article:** https://prompt-panda-labs.github.io/office-ai-test/ (its page is in `docs/`).

Companion code for the Prompt Pandas article "ChatGPT, Gemini, Claude or a cheap one? Which AI to use for which
job".

The article compares AI models on two public leaderboards: **chat** (Arena) and **finished office work**
(Artificial Analysis's GDPval-AA). This repo holds the part nobody else measures: a **test week** of six made-up
office tasks from a Singapore company, run on budget and free models through OpenRouter, three times each, and
marked by a script against answer keys written before anything ran. It also holds the **team lead**, a small
program that picks a model for each task by three plain rules.

The test week's files live in `probation-week/`, the folder's original name. All people, companies, emails and
documents in it are made up.

## What the test week showed

| Candidate | Tue: action items | Wed: claims total | Thu: key numbers kept | Fri: handbook | Answered | Typical wait | Cost of the six tasks |
|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | 5 5 5 | 5 5 5 | 8/8 8/8 8/8 | 5 5 5 | 18 of 18 | 29s | US$0.012 |
| GLM-5.3-Flash | 5 5 4 | 5 5 5 | 8/8 8/8 8/8 | 5 5 5 | 18 of 18 | 16s | US$0.0063 |
| GPT-6 Luna | 5 5 5 | 5 5 5 | 8/8 8/8 8/8 | 5 5 5 | 18 of 18 | 20s | US$0.011 |
| Claude Haiku 5.5 | 5 5 5 | 5 5 5 | ✗ ✗ ✗ | 5 5 5 | 15 of 18 | 81s | US$0.065 |
| Nemotron 3 Ultra | 4 5 5 | 5 5 5 | 8/8 8/8 8/8 | 5 5 5 | 18 of 18 | 31s | US$0 |
| Gemma 4 31B | ✗ ✗ ✗ | ✗ ✗ ✗ | ✗ 8/8 ✗ | ✗ ✗ ✗ | 1 of 18 | 13s | US$0 |

Scores are out of 5, run by run, from `tools/check_answers.py`. Thursday shows how many of the eight key numbers each outline kept; its titles and story need a person. ✗ is no answer: a free host that was busy (HTTP 429), or a hire that thought until it ran out of room. Monday and the weekend have no single right answer, so the script leaves them for you. The week ran on 3–4 December 2026 and cost US$0.285 in all.

- **Every answer that came back got the checkable answers right**, apart from wrong weekdays on Tuesday.
  GLM-5.3-Flash put the comparison on "Thursday 27 Nov" once (the 27th is a Friday). Nemotron 3 Ultra slipped in two
  of its three lists: "Thu 27 Nov" once and "Fri 5 Dec" (a Saturday) twice.
- **Claude Haiku 5.5 on max handed in no Thursday slides, three times.** It thought until it hit the 32,000-token
  limit. On low effort it handed in all three, in 7 to 10 seconds each (`results/overtime/`).
- **The thinking setting changed the bill more than the marks on these tasks.** Haiku on low got Wednesday right three times for
  about a tenth of the cost and time of max. Claude Opus 5.5 on max handed in one outline in three tries, for US$1.90
  in all; on low it handed in three, for US$0.03 to US$0.04 each.
- **Gemma 4 31B (free) answered once in 18 tries.** Every other time the free host sent back HTTP 429.
- **One model ID, many hosts.** Through OpenRouter, DeepSeek V4.1 Flash's 18 answers came from 10 hosts, none of them
  DeepSeek. GLM-5.3-Flash's came from 10, and on one of them it thought far less than on the rest.
- **Two candidates were confidently out of date on the weekend forward.** Nemotron said Budget 2026 "hasn't happened",
  all three times; GLM said once that "No such announcement exists". Every candidate that answered still caught the
  scam.

## What's here

| Folder | What it holds |
|---|---|
| `probation-week/` | One folder per day: the task prompt and its attachment (an email, a meeting transcript, a claims sheet, a report, a staff handbook, a family group-chat forward) |
| `answer-keys/` | What a good answer must contain, with a score guide. Never sent to a model |
| `candidates.json` | The AIs that sit the week, pinned to exact OpenRouter IDs, with their thinking effort |
| `tools/run_week.py` | Sends each day to each candidate and saves the answer, timing, host and cost |
| `tools/check_answers.py` | Marks Tuesday to Friday against the answer keys, by rule. No AI marks anything |
| `tools/team_lead.py` | The team lead: picks a hire for a job by three rules, then asks it |
| `tools/make_blind_sheets.py` | Turns answers into blind sheets, if you'd rather mark them yourself |
| `tools/claims_total.py` | Works out Wednesday's right answer from the claims sheet |
| `results/` | Every answer, one JSON file per call, plus `checks.csv` with the script's marks for each run |
| `session/` | The sign-up list, the Chatbox setup as it went, and the run plan |
| `tests/` | Checks for the kit, Wednesday's answer, the runner, the checker and the team lead (network faked) |
| `spend-log.csv` | Every paid call, with its cost (free calls log US$0) |

## The team lead

Three rules, checked in order:

1. **Anything with people's private details stays with a hire that doesn't train on your work by default.** It looks for NRIC
   numbers, Singapore phone numbers, words like "payslip" or "confidential", and spreadsheets with names next to
   money. You can also mark a job confidential yourself (`--confidential`). If that hire can't be reached, it refuses
   rather than passing the job on.
2. **Anything someone will read as a finished piece goes to a strong cheap hire, on max effort.** Slides, reports,
   memos, totals.
3. **Everything else goes to a free volunteer.** If the volunteer is busy, the cheap hire covers.

The rules are deliberately dumb: a false alarm costs a few cents, a missed one sends your team's claims to a stranger.

```
python tools/team_lead.py "Tidy this email" --file email.txt        # pick a hire and ask it
python tools/team_lead.py "Total these claims" --file claims.csv --dry-run   # only say who would get it, and why
python tools/team_lead.py --week --days wed-claims                  # hand out a day of the test week
```

Asking needs the chosen hire's key in your environment (OPENAI_API_KEY for the no-training hire,
OPENROUTER_API_KEY for the others). `--dry-run` needs no key.

## Run it

Python 3.10 or later, standard library only. From the repo root:

```
python tools/run_week.py --dry-run         # the plan, no key needed, nothing sent
python tools/run_week.py --check-models    # model IDs, efforts and prices against OpenRouter's public list
python tools/run_week.py                   # the real run; needs OPENROUTER_API_KEY in your environment
python tools/check_answers.py RUN_ID       # mark a run against the answer keys; writes results/RUN_ID/checks.csv
python -m pytest                           # the tests (needs pytest)
```

On Windows, use `py` in place of `python`. `session/run-plan.md` is the order we ran things in, including how to set
the key without it showing on screen.

## Limits

- Small on purpose: six chores, a handful of AIs, three runs each, one night in December 2026. It shows how these
  AIs behave on everyday work. It can't rank them; the public report cards do that.
- The script marks what has a right answer. Monday's email and the weekend forward have no single right answer, and
  Thursday's slide titles need a person, so those are left for you.
- Through OpenRouter, each call can go to a different host. The host is saved with every answer.

## Red lines

- Personal use only. Nothing confidential goes into a free model.
- Never connect a work subscription or a company account.
- Keys live in your environment, never in a file in this repo.
