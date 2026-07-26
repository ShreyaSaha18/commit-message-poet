"""Core logic for Commit Message Poet.

Turns a git diff into a short poem plus a clean Conventional Commit line.
Kept separate from the web UI so it can also power a CLI later.
"""

from __future__ import annotations

import os
import re

# Keep prompts small and cheap: never send an enormous diff to the model.
MAX_DIFF_CHARS = 6000

STYLES = {
    "haiku": "a 3-line haiku (roughly 5-7-5 syllables)",
    "limerick": "a 5-line limerick with an AABBA rhyme",
    "pirate": "a 2-4 line rhyme in the voice of a swashbuckling pirate",
    "shakespeare": "2-4 lines of mock-Shakespearean verse",
}

DEFAULT_STYLE = "haiku"


def summarize_diff(diff: str) -> str:
    """Trim a diff so big changes don't blow past token limits.

    Keeps the changed filenames and the first chunk of actual edits, which is
    plenty of signal for the model to describe the change accurately.
    """
    diff = (diff or "").strip()
    if not diff:
        return ""

    files = re.findall(r"^\+\+\+ b/(.+)$", diff, flags=re.MULTILINE)
    header = ""
    if files:
        header = "Files changed: " + ", ".join(files[:10]) + "\n\n"

    body = diff
    if len(body) > MAX_DIFF_CHARS:
        body = body[:MAX_DIFF_CHARS] + "\n... (diff truncated for length) ..."

    return header + body


def build_prompt(diff_summary: str, style: str) -> str:
    style_desc = STYLES.get(style, STYLES[DEFAULT_STYLE])
    return f"""You are a poet who writes about code changes.

Below is a git diff. Write {style_desc} that describes what ACTUALLY changed.
Be specific and grounded: name the real behavior (e.g. "null check", "login",
"retry") rather than writing vague, generic poetry. Keep it witty, not cheesy.

Then, on a new line after a blank line, write ONE Conventional Commit message
summarizing the change, in the form: type(scope): short description
(types: feat, fix, refactor, docs, test, chore, perf).

Return EXACTLY this format and nothing else:

<poem>

<conventional commit line>

---GIT DIFF---
{diff_summary}
"""


def _sample_fallback(style: str) -> str:
    """A canned response for when no model is available or the API is busy.

    This keeps the app from ever looking broken. It is clearly labelled so the
    user knows it is not describing their actual diff.
    """
    poems = {
        "haiku": "Quiet code at rest —\nthe poet is catching breath,\ntry again shortly",
        "limerick": ("The model is having a rest,\n"
                     "it's briefly a bit overstressed.\n"
                     "Give it a moment,\n"
                     "a poetic component,\n"
                     "and soon it'll be at its best."),
        "pirate": "Arr, the muse be ashore for a spell,\nheave again soon and all shall be well.",
        "shakespeare": "The muse doth pause, o'erburdened for a beat;\nreturn anon, and verse shall be complete.",
    }
    poem = poems.get(style, poems["haiku"])
    return f"{poem}\n\nchore: (sample shown — the poet is busy or no API key is set)"


def _call_gemini(prompt: str) -> str:
    """Call Google Gemini. Raises on any failure so the caller can fall back."""
    import google.generativeai as genai

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set")

    genai.configure(api_key=api_key)
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    model = genai.GenerativeModel(model_name)
    resp = model.generate_content(prompt)
    text = (getattr(resp, "text", "") or "").strip()
    if not text:
        raise RuntimeError("Empty response from model")
    return text


def poemify(diff: str, style: str = DEFAULT_STYLE) -> str:
    """Turn a diff into 'poem + conventional commit'. Never raises."""
    diff_summary = summarize_diff(diff)
    if not diff_summary:
        return ("Nothing staged, nothing sung —\n"
                "an empty diff makes no verse.\n"
                "Add some changes first.\n\n"
                "chore: (no diff provided)")

    prompt = build_prompt(diff_summary, style)
    try:
        return _call_gemini(prompt)
    except Exception:
        # Any failure (no key, rate limit, network) → graceful sample.
        return _sample_fallback(style)
