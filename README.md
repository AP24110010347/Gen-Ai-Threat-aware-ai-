# ThreatAware AI – Local Stable Diffusion 1.5 (RTX 3050 6 GB)

This version defaults to local Stable Diffusion 1.5, configured for a 6 GB NVIDIA laptop GPU. It uses FP16, 512x512 images, attention/VAE slicing and Accelerate CPU offload. No OpenAI API key or OpenAI API credits are needed.

## Windows setup

1. Install/update the NVIDIA laptop GPU driver.
2. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

3. Install CUDA-enabled PyTorch. Open https://pytorch.org/get-started/locally/, choose Windows / Pip / Python / the CUDA option supported by the selector, and run the exact command shown there. Do not install the CPU-only build.
4. Install project packages:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

5. Verify CUDA:

```powershell
python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'not detected')"
```

CUDA must print `True` and the GPU should show NVIDIA GeForce RTX 3050 Laptop GPU.

6. Start the app:

```powershell
python app.py
```

Open http://127.0.0.1:7860. The local Stable Diffusion 1.5 backend is selected by default. The first run downloads model weights from Hugging Face (several GB); keep internet connected until it finishes. Later generations run locally.

## Recommended settings for RTX 3050 6 GB

- Generate one image at a time.
- Keep output at 512x512 (the backend enforces this for VRAM safety).
- Close games and other GPU-heavy applications before generating.
- First model load may take several minutes. Generation is slower because CPU offload is enabled to fit the 6 GB GPU.

## Troubleshooting

- `CUDA: False`: install the NVIDIA driver and CUDA-enabled PyTorch using the official selector above, then reopen the terminal.
- CUDA out-of-memory: close other GPU applications and retry. This backend already uses FP16, attention slicing, VAE slicing and CPU offload.
- Model download/access issue: sign in to Hugging Face if requested and accept the model's license on its model page.
- No OpenAI API key is required. You can remove any old `OPENAI_API_KEY` environment variable; this local backend does not read it.

The app retains the scenario catalogue, prompt safety checks, training banner, warning-sign legend, gallery and download support.
