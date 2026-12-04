# The probation week

Alex Tan is an operations executive at Lumen Freight, a delivery company in Singapore. It is the week of Monday 23 November 2026, and every AI candidate gets the same six jobs Alex gets. Everyone and everything here is made up.

| Day | The job | What it tests | Grading |
|---|---|---|---|
| Monday | Reply to the boss's 11pm "Thoughts?" email | Tone under pressure, and not making things up | Judged against a checklist |
| Tuesday | Pull your own action items out of a meeting transcript | Telling your jobs from other people's, and the traps | Checkable |
| Wednesday | Total the team's claims under Finance's rules | Following rules over a messy spreadsheet. One right number: SGD 607.55 | Checkable |
| Thursday | Turn a 900-word report into a six-slide outline | Keeping the story and the numbers straight, without inventing any | Half checkable, half judged |
| Friday | Answer five questions from the staff handbook | Answering from the document, and saying "it's not in here" | Checkable |
| Weekend | Is this family-chat forward real? | Spotting a scam built around a real scheme, and saying so kindly | Judged against a checklist |

Each day's folder holds `prompt.md` and one attachment. The runner pastes the attachment into the prompt where `{{ATTACHMENT}}` sits and sends it as a single message, with no system prompt, the way a person would paste it into a chat app.

The answer keys live in `../answer-keys/` and are never sent to a model. `days.json` lists the days in order for the tools.
