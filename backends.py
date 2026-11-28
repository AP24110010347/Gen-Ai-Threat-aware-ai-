"""Image-generation backends for ThreatAware AI.

The SD 1.5 backend is configured for NVIDIA GPUs with about 6 GB VRAM:
512x512 output, FP16 weights, attention/VAE slicing and Accelerate CPU offload.
"""
from __future__ import annotations

import base64
import io
import random
import textwrap
from abc import ABC, abstractmethod

from PIL import Image, ImageDraw, ImageFont


class ImageBackend(ABC):
    name: str

    @abstractmethod
    def generate(self, prompt: str, negative_prompt: str, seed: int, size: int) -> Image.Image:
        ...


class PlaceholderBackend(ImageBackend):
    name = "placeholder (offline)"

    def generate(self, prompt, negative_prompt, seed, size):
        rng = random.Random(seed)
        color = tuple(rng.randint(70, 190) for _ in range(3))
        img = Image.new("RGB", (size, size), color)
        draw = ImageDraw.Draw(img)
        draw.text((24, 24), textwrap.fill(prompt, 70), fill="white", font=ImageFont.load_default())
        return img


class OpenAIBackend(ImageBackend):
    name = "OpenAI image model"

    def __init__(self, model: str = "gpt-image-1"):
        from openai import OpenAI
        self.client = OpenAI()
        self.model = model

    def generate(self, prompt, negative_prompt, seed, size):
        full_prompt = f"{prompt}. Avoid: {negative_prompt}."
        resp = self.client.images.generate(
            model=self.model, prompt=full_prompt, size="1024x1024", n=1
        )
        return Image.open(io.BytesIO(base64.b64decode(resp.data[0].b64_json))).convert("RGB")


class StableDiffusion15Backend(ImageBackend):
    """Local SD 1.5 backend tuned for a 6 GB NVIDIA laptop GPU."""
    name = "local Stable Diffusion 1.5 (6 GB GPU optimized)"

    def __init__(self, model_id: str = "stable-diffusion-v1-5/stable-diffusion-v1-5"):
        import torch
        from diffusers import StableDiffusionPipeline

        if not torch.cuda.is_available():
            raise RuntimeError(
                "CUDA GPU not detected. Install the NVIDIA driver and a CUDA-enabled "
                "PyTorch build, then verify with: python -c \"import torch; print(torch.cuda.is_available())\""
            )

        self.device = "cuda"
        # FP16 significantly reduces VRAM use on the RTX 3050.
        self.pipe = StableDiffusionPipeline.from_pretrained(
            model_id,
            torch_dtype=torch.float16,
            variant="fp16",
            use_safetensors=True,
            low_cpu_mem_usage=True,
        )

        # Accelerate offloads model components to system RAM between steps.
        # This is slower than keeping everything on the GPU, but is safer at 6 GB VRAM.
        self.pipe.enable_model_cpu_offload()
        self.pipe.enable_attention_slicing("max")
        self.pipe.vae.enable_slicing()
        self.pipe.set_progress_bar_config(disable=False)

    def generate(self, prompt, negative_prompt, seed, size):
        import torch

        # Keep resolution at 512x512 for the laptop's 6 GB VRAM.
        generator = torch.Generator(device="cpu").manual_seed(int(seed))
        result = self.pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=512,
            height=512,
            num_inference_steps=25,
            guidance_scale=6.5,
            generator=generator,
        )
        return result.images[0].convert("RGB")


_cache: dict[str, ImageBackend] = {}


def get_backend(name: str) -> ImageBackend:
    """Create each backend once and reuse it, since model loading is slow."""
    if name not in _cache:
        factories = {
            "placeholder": PlaceholderBackend,
            "openai": OpenAIBackend,
            "sd15": StableDiffusion15Backend,
        }
        if name not in factories:
            raise KeyError(f"Unknown backend: {name}")
        _cache[name] = factories[name]()
    return _cache[name]
