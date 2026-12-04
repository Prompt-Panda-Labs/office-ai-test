# Chatbox setup (as it went on 3–4 Dec 2026)

These steps were followed on screen on Windows 11, with Chatbox 1.24.4. What was seen is marked **seen**. What was not checked is marked **not checked**.

## What the reader ends up with
One free desktop chat app, one pay-as-you-go OpenRouter key with a small limit, and a model menu with the free volunteers and a cheap hire. Training stays off for paid models, and nothing confidential goes to the free ones.

## Steps
1. **Sign up at OpenRouter** and pick "Individual". **Seen:** OpenRouter makes an API key straight away, shown once and capped at US$100. Then it asks for a card and billing address. "I'll do this later" skips that, and the free models still work.
2. **Privacy settings** (Settings, then Privacy). **Seen:** paid endpoints that train on your requests are off by default. For free models there are three switches: free endpoints that train on your requests, free endpoints that publish your prompts, and a "1% discount" for your data. Leave all three off. **Not checked:** exactly what the 1% discount covers.
3. **Make a key for Chatbox** with a credit limit of about US$1 (Settings, then Keys, then Create Key). **Not checked:** the exact button names. This key was made by hand on the site, not by any script.
4. **Install Chatbox** from chatboxai.app. **Seen:** the Windows installer was 1.24.4, about 241 MB, signed by Mediocre, LLC. The first screen recommends Chatbox's own paid service. Pick "Skip guide". Six places in the app nudge you toward the paid service.
5. **Paste the key under OpenRouter**, not OpenAI (Settings, then Model Provider, then OpenRouter), then click Check. **Seen:** a key in the OpenAI slot fails with an unhelpful error that shows part of the key. Check sends two small requests to a paid model, Qwen 3.7 Plus, about US$0.0007 a press (two presses, four requests in the logs).
6. **Pick a model.** New Chat, then Select Model, then scroll to the OpenRouter section. **Seen:** "Free Models Router" is the last entry. Its first answer took about 7 seconds of thinking and cost nothing. Chatbox shows only "openrouter/free", not which model answered.
7. **Check the logs** at openrouter.ai/logs. **Seen:** the free router used five different free models from four companies in about two minutes. One chat message showed up as three free requests in the same minute. **Not checked:** what the other two requests were.
8. **Add a named hire.** Settings, then OpenRouter, then **+ New**, and paste a model ID such as `deepseek/deepseek-v4.1-flash-1017`.

## Not found or not tested
- No thinking-effort setting was found in Chatbox. Each model uses its own default there; the repo's runner is where you choose the effort.
- Chatbox's extras (web search, memory, knowledge base) were not tried.

## Things to watch for readers
- Free requests count toward OpenRouter's 50-a-day limit (1,000 a day after buying US$10 of credit once). If one message costs three requests, 50 requests is about 16 messages.
- The Check button spends a tiny bit of credit, not the free quota.
