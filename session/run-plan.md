# Run plan for the session

Order of play for checkpoint 2. The key stays in your terminal the whole time; I read the output, never the key.

## Already done (before the session)
- Tests pass: `py -m pytest`.
- `py tools/run_week.py --dry-run` gives 108 calls, 36 of them to free models.
- `py tools/run_week.py --check-models` against OpenRouter's public list (3 Dec 2026): all 9 model IDs exist, and every chosen effort is one the model supports.
- Worst case if every call used its full token allowance: **US$0.99** for the main week, **US$2.97** for the optional overtime demo, **US$3.96** together. That's under the US$5 cap for AI providers. The runner stops before any call once `spend-log.csv` reaches US$4.50.

## 1. Sign-ups (about 15 minutes)
Follow `sign-up-list.md`. Screenshot each screen; I blur keys and emails before they're used anywhere.

## 2. Put the key in your terminal, hidden
In the PowerShell window you'll run from, paste this line. It asks for the key without showing it, and the key lasts only as long as that window:

```powershell
$s = Read-Host 'Paste your OpenRouter key' -AsSecureString; $env:OPENROUTER_API_KEY = [System.Net.NetworkCredential]::new('', $s).Password
```

## 3. Smoke test: 2 calls, about a cent
One free volunteer and one cheap hire on Wednesday's claims sheet, which has one right answer (SGD 607.55):

```powershell
py tools/run_week.py --days wed-claims --candidates nemotron-3-ultra-free haiku-5.5-max --runs 1 --run-id smoke
```

Check: two files in `results/smoke/wed-claims/`, a cost in `spend-log.csv`, and an answer we can read.

## 4. The full week: 108 calls, likely about an hour
Start it, then do the Chatbox setup while it runs:

```powershell
py tools/run_week.py --run-id week1
```

It saves each answer as it arrives. If it stops partway (a free limit, the network), running the same line again skips everything already saved.

## 5. Chatbox setup, while the week runs
Follow `chatbox-setup.md`. Keep free-model test messages to a handful: the week uses 36 of the 50 free calls a day.

## 6. Optional: the overtime demo (up to about US$3, I'll ask first)
Haiku at low effort on Wednesday and Thursday, and Opus 5.5 at low and max effort on Thursday's slides. This is the article's "overtime clause" shown on our own task:

```powershell
py tools/run_week.py --run-id overtime --candidates haiku-5.5-low opus-5.5-low opus-5.5-max
```

## 7. Blind grading
```powershell
py tools/make_blind_sheets.py week1
```

This writes one sheet per day to `grading/week1/`. You score each answer 1-5 against the key in `scores.csv`. The key file mapping letters back to models stays closed until you're done; git ignores it. Grading can happen in the session or afterwards, whichever you prefer.

## 8. Wrap-up
- I add the session's spend to the spend log in `decisions.md`.
- Commit the answers and the blurred screenshots, never the raw ones.
- Delete the project key or lower its limit.
