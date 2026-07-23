# Mindly frontend — v0 import branch

Auto-generated branch: the Next.js app from `frontend/` on `main`, placed at
the repo root so v0.app can import it. Do not develop here — the source of
truth is the `frontend/` directory on `main`:
https://github.com/lianxulucas2-stack/mindly-multimodal-behavior-intelligence

The app runs standalone: when the FastAPI backend is unreachable, all GET
requests fall back to the bundled demo snapshots in `public/demo/`, so every
page renders with realistic synthetic data. Not a diagnostic tool.
