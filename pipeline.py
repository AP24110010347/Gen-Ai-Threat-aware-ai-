"""Ties together safety checks, prompt building, generation and annotation."""
from __future__ import annotations

from PIL import Image

from annotate import annotate
from backends import ImageBackend
from prompts import SCENARIOS, build_prompt
from safety import check_text

IMAGE_SIZE = 1024


class RejectedRequest(ValueError):
    """Raised when a request fails the safety screen."""


def generate_training_visuals(
    backend: ImageBackend,
    scenario_key: str,
    style_key: str,
    detail: str,
    seed: int = 42,
    count: int = 1,
    add_annotations: bool = True,
) -> list[Image.Image]:
    safety = check_text(detail)
    if not safety.allowed:
        raise RejectedRequest(" ".join(safety.reasons))

    prompt, negative = build_prompt(scenario_key, style_key, detail)
    warning_signs = SCENARIOS[scenario_key].warning_signs

    images = []
    for i in range(count):
        img = backend.generate(prompt, negative, seed + i, IMAGE_SIZE)
        if add_annotations:
            img = annotate(img, warning_signs)
        images.append(img)
    return images
