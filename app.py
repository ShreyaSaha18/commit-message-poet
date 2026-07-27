"""Commit Message Poet — a tiny web app that turns a git diff into a poem.

Paste a `git diff` (or load a sample), pick a style, get a poem plus a clean
Conventional Commit line. 100% free: runs on Google Gemini's free tier.

Run locally:   python app.py      (then open the printed URL)
Deploy free:   push to a Hugging Face Space (see README).
"""

import gradio as gr

from poet import DEFAULT_STYLE, STYLES, poemify
from samples import SAMPLES

INTRO = """
# 🎀 Commit Message Poet 🎋
Paste a `git diff` below, pick a style, and get a poem about your code —
plus a clean Conventional Commit message underneath. No signup, 100% free. 💕

*Tip: get a diff with* `git diff` *or* `git diff --cached` *in your terminal.*
"""

# Soft "girly aesthetic" pink theme + rounded, cozy styling.
PINK_THEME = gr.themes.Soft(
    primary_hue="pink",
    secondary_hue="rose",
    neutral_hue="rose",
)

CUSTOM_CSS = """
/* Softly shifting pink gradient background (animation only, no layout change) */
.gradio-container {
    background: linear-gradient(135deg, #fff0f6, #ffe3ec, #ffd6e8, #ffe0f0) !important;
    background-size: 400% 400% !important;
    animation: bgShift 18s ease infinite !important;
}
@keyframes bgShift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Gently wiggling, glowing title */
.gradio-container h1 {
    color: #d6336c !important;
    text-align: center;
    font-weight: 800;
    animation: wiggle 3s ease-in-out infinite;
    text-shadow: 0 2px 8px rgba(255, 143, 177, 0.4);
}
@keyframes wiggle {
    0%, 100% { transform: rotate(-1.2deg); }
    50%      { transform: rotate(1.2deg); }
}

/* Pulsing, glowing primary button + bouncy hover */
button.primary, button[variant="primary"] {
    background: linear-gradient(135deg, #ff8fb1 0%, #ff5c8a 100%) !important;
    border: none !important;
    animation: pulseGlow 2.2s ease-in-out infinite;
    transition: transform 0.15s ease !important;
}
button.primary:hover, button[variant="primary"]:hover {
    transform: scale(1.04) !important;
}
@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 4px 14px rgba(255, 92, 138, 0.35); }
    50%      { box-shadow: 0 6px 26px rgba(255, 92, 138, 0.65); }
}

.gr-box, .block, .form {
    border-radius: 18px !important;
}
label span {
    color: #c2255c !important;
    font-weight: 600 !important;
}
"""


def run(diff, style):
    return poemify(diff, style)


def load_sample(name):
    return SAMPLES.get(name, "")


with gr.Blocks(title="Commit Message Poet") as demo:
    gr.Markdown(INTRO)

    with gr.Row():
        with gr.Column():
            sample_dropdown = gr.Dropdown(
                choices=list(SAMPLES.keys()),
                label="No diff handy? Load a sample 👇",
                value=None,
            )
            diff_box = gr.Textbox(
                label="Your git diff",
                placeholder="Paste the output of `git diff` here...",
                lines=14,
            )
            style_radio = gr.Radio(
                choices=list(STYLES.keys()),
                value=DEFAULT_STYLE,
                label="Poem style",
            )
            go = gr.Button("🎀 Poemify my commit 🎀", variant="primary")

        with gr.Column():
            output = gr.Textbox(
                label="Your commit, as verse",
                lines=14,
            )

    sample_dropdown.change(load_sample, inputs=sample_dropdown, outputs=diff_box)
    go.click(run, inputs=[diff_box, style_radio], outputs=output)

    gr.Markdown(
        "Built as a learning project · runs on Gemini's free tier · "
        "poems are decorative — the Conventional Commit line keeps your history clean."
    )


if __name__ == "__main__":
    import os

    # Bind to the host/port the platform provides (Render sets $PORT);
    # falls back to Gradio's default for local runs.
    port = int(os.environ.get("PORT", 7860))
    demo.launch(
        server_name="0.0.0.0",
        server_port=port,
        theme=PINK_THEME,
        css=CUSTOM_CSS,
    )
