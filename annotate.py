"""Add a 'training example' banner and a numbered warning-sign legend to a visual."""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont

BANNER_TEXT = "TRAINING EXAMPLE - FICTIONAL SCENARIO"
CANVAS = 768
LINE_HEIGHT = 18


def annotate(img: Image.Image, warning_signs: tuple[str, ...] | list[str]) -> Image.Image:
    base = img.convert("RGB").resize((CANVAS, CANVAS))
    banner_h = 30
    legend_h = LINE_HEIGHT * len(warning_signs) + 24
    canvas = Image.new("RGB", (CANVAS, banner_h + CANVAS + legend_h), "white")

    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    draw.rectangle([0, 0, CANVAS, banner_h], fill=(180, 30, 30))
    draw.text((12, 9), BANNER_TEXT, fill="white", font=font)
    canvas.paste(base, (0, banner_h))

    y = banner_h + CANVAS + 12
    draw.text((12, y), "Warning signs to look for:", fill="black", font=font)
    for i, sign in enumerate(warning_signs, start=1):
        y += LINE_HEIGHT
        draw.text((12, y), f"{i}. {sign}", fill="black", font=font)
    return canvas
