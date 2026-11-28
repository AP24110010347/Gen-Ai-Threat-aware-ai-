"""ThreatAware AI - Gradio front end. Run with: python app.py"""
from __future__ import annotations

import gradio as gr

from backends import get_backend
from pipeline import RejectedRequest, generate_training_visuals
from prompts import SCENARIOS, STYLES

LABEL_TO_KEY = {s.label: s.key for s in SCENARIOS.values()}
BACKEND_CHOICES = {
    "Offline placeholder (no model needed)": "placeholder",
    "OpenAI image model – GPT Image (requires API key)": "openai",
    "Local Stable Diffusion 1.5 (recommended for 6 GB NVIDIA GPU)": "sd15",
}


def run(scenario_label, style_key, detail, seed, count, backend_label, annotate_on):
    try:
        backend = get_backend(BACKEND_CHOICES[backend_label])
        images = generate_training_visuals(
            backend,
            scenario_key=LABEL_TO_KEY[scenario_label],
            style_key=style_key,
            detail=detail or "",
            seed=int(seed),
            count=int(count),
            add_annotations=bool(annotate_on),
        )
        return images, f"Generated {len(images)} visual(s) with {backend.name}."
    except RejectedRequest as err:
        return [], f"Request blocked: {err}"
    except Exception as err:  # surface backend errors (missing key, no GPU, etc.)
        return [], f"Generation failed: {err}"


with gr.Blocks(title="ThreatAware AI") as demo:
    gr.Markdown(
        "# ThreatAware AI\n"
        "Generate fictional security-awareness training visuals from short scenario descriptions. "
        "Outputs are labelled as training examples and include warning-sign legends."
    )
    with gr.Row():
        with gr.Column():
            scenario = gr.Dropdown(list(LABEL_TO_KEY), value="Phishing email", label="Threat scenario")
            style = gr.Dropdown(list(STYLES), value="flat", label="Style")
            detail = gr.Textbox(
                label="Extra scene details (optional, use generic names only)",
                placeholder="e.g. a hospital reception desk in the morning",
                max_lines=3,
            )
            backend = gr.Dropdown(list(BACKEND_CHOICES), value="Local Stable Diffusion 1.5 (recommended for 6 GB NVIDIA GPU)", label="Image backend")
            with gr.Row():
                seed = gr.Number(value=42, precision=0, label="Seed")
                count = gr.Slider(1, 4, value=1, step=1, label="Number of images")
            annotate_on = gr.Checkbox(value=True, label="Add training banner and warning-sign legend")
            button = gr.Button("Generate", variant="primary")
        with gr.Column():
            gallery = gr.Gallery(label="Results", columns=2, height="auto")
            status = gr.Markdown()

    button.click(
        run,
        inputs=[scenario, style, detail, seed, count, backend, annotate_on],
        outputs=[gallery, status],
    )

if __name__ == "__main__":
    demo.launch()
