---
title: Commit Message Poet
emoji: 🎋
colorFrom: green
colorTo: indigo
sdk: gradio
app_file: app.py
pinned: false
---

# 🎋 Commit Message Poet

Paste a `git diff`, get a **poem** about your code — plus a clean
**Conventional Commit** message underneath. A tiny, free web app.

> Quiet code at rest —
> the null check now stands guard where
> the login once crashed
>
> `fix(auth): guard against missing session`

## Why it exists

Writing commit messages is a chore, so I taught a web app to write me a haiku
about my diff first. The surprise: reading the poem made me actually *re-read
my own changes* — and the Conventional Commit line underneath keeps my git
history clean and searchable.

## 100% free

Runs on **Google Gemini's free tier**. No paid API, no credit card. If the free
quota is briefly maxed out (e.g. lots of people using it at once), it shows a
friendly sample instead of ever breaking.

## Try it

**Online:** *(add your Hugging Face Space URL here after deploying)*

**Locally:**

```bash
pip install -r requirements.txt
export GEMINI_API_KEY=your_free_key   # Windows: set GEMINI_API_KEY=your_free_key
python app.py
```

Get a free key at <https://aistudio.google.com/app/apikey>.

## Deploy your own (free, ~5 min)

1. Create a new **Gradio Space** at <https://huggingface.co/new-space>.
2. Upload `app.py`, `poet.py`, `samples.py`, `requirements.txt`, and this `README.md`.
3. In the Space's **Settings → Secrets**, add `GEMINI_API_KEY` with your free key.
4. The Space builds and goes live at a public URL. Done.

The key lives as a Space **secret** — it is never in the code and never exposed
to visitors.

## How it works

```
git diff  →  trim/summarize (keeps filenames + key hunks)
          →  prompt Gemini for a grounded poem + a Conventional Commit line
          →  graceful sample fallback if the model is unavailable
```

Files:
- `poet.py` — diff trimming, prompt, Gemini call, fallback (UI-agnostic core)
- `app.py` — the Gradio web UI
- `samples.py` — example diffs so visitors can try it with one click

## Config

| Env var | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | *(none)* | Your free Gemini key. Without it, the app shows samples. |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Which free Gemini model to use. |
