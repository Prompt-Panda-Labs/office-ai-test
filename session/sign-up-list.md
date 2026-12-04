# Sign-up list (you do these; I watch and take notes)

Account sign-ups, passwords, payments and keys are yours to enter. I never see the key: you paste it into your own terminal (see `run-plan.md`) and into Chatbox. Screenshots get keys and email addresses blurred before they go anywhere.

Each item says what we already know and what we still have to check on screen.

## 1. OpenRouter account
- Sign up at openrouter.ai.
- **Checked:** one OpenRouter key reaches every candidate in `candidates.json`, free and paid.

## 2. Privacy settings, before any call
- Go to openrouter.ai/settings/privacy.
- **Checked:** there are separate training settings for paid and free models. Turn training **off** for paid models.
- **To check on screen:** whether free models only work if you allow providers that may train on or log prompts. If they do, that is the volunteers' real price, and it goes in the article. It's acceptable for this run because every probation-week file is made up. Nothing of yours goes to a free model.

## 3. Credits
- Buy a small amount. The whole plan's worst case is about US$4 (see `run-plan.md`), and the runner stops itself at US$4.50.
- **Checked:** free models allow 50 requests a day, or 1,000 a day once you've bought US$10 of credits. Our plan needs 36 free calls, so there's no need to buy US$10 just for the free limit.
- **To check on screen:** the minimum purchase, and any card or processing fee.

## 4. An API key for this project
- Create one key just for this, named something like `appraisal-season`, so it can be deleted afterwards without touching anything else.
- **To check on screen:** whether OpenRouter lets you set a spending limit on the key. If it does, set about US$5.
- Copy the key once and keep it in your password manager. Never paste it into chat, a file, or a screenshot.

## 5. Chatbox (the chat app for the "afternoon" path)
- Download it yourself from the official link on its GitHub page (chatboxai/chatbox).
- **Checked:** it is open source (GPL-3.0).
- **To check on screen:** that it connects to OpenRouter, either as a built-in provider or as a custom one pointed at `https://openrouter.ai/api/v1`. Setup steps are in `chatbox-setup.md`.

## Afterwards
- Delete the project key, or lower its limit, once the session's runs are done.
