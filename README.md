# game-dev-notes

Field notes for indie HTML5 and 2D game developers: what was tried, what was measured, what worked. Each article
stands on its own.

## Articles

| Article | What it covers |
|---|---|
| [Free image-to-video on a 12 GB card: Wan 2.2 5B in ComfyUI on an RTX 5070](articles/wan-2.2-local-video-rtx-5070.md) | Installing Wan 2.2 Fun Inpaint 5B (first + last frame) in ComfyUI portable, model licences, launch flags (`--reserve-vram`), measured timings, what it is good and bad at, checking takes for drift and zoom "breathing" by measurement, and keeping full-resolution art sharp by transferring only the clip's motion. |
| [Cheaper alternatives to Kling for game and UI animation (late 2026)](articles/kling-alternatives-for-game-animation.md) | Per-clip prices (dated), leaderboard caveats, practitioner tests of older Kling models, hosted rivals, tools for icons/upscaling/rigs/effects, loop techniques, and the licence and terms traps (including for real-money games). |
| [Why chained reel tweens judder, and the fix](articles/reel-tween-judder.md) | Why awaiting one tween per spin phase drops or holds frames, how to drive each reel with one continuous position function of the frame clock, and how to measure travel per drawn frame. |

## Code

| Path | What it is |
|---|---|
| [`tools/wan/wan_loop.py`](tools/wan/wan_loop.py) | Queue Wan 2.2 first/last-frame jobs on a local ComfyUI server over its HTTP API and collect the frames. Standard library only (plus ffmpeg). |
| [`tools/wan/wan_post.py`](tools/wan/wan_post.py) | Build a full-resolution loop by adding only the clips' motion onto the original still. |
| [`tools/wan/wan_measure.py`](tools/wan/wan_measure.py) | Measure a take: drift (phase correlation), zoom breathing, frame steps, loop seam, contact sheet. |
| [`examples/reel-plan.ts`](examples/reel-plan.ts) | Framework-agnostic reel spin as one continuous curve, plus a per-frame travel probe. |
| [`examples/reel-judder.html`](examples/reel-judder.html) | Self-contained demo: chained tweens vs one curve, side by side, with a per-frame travel readout. Open it in a browser. |

Python tools: `pip install -r tools/wan/requirements.txt` (numpy, pillow, opencv-python, imageio-ffmpeg). The Wan
tools need a running ComfyUI with the models listed in the first article. Configuration is through environment
variables (`COMFYUI_HOST`, `COMFYUI_OUTPUT`, `FFMPEG`); see each script's header.

## A note on dates

Prices, model names, leaderboard positions and vendor terms in these articles are snapshots with dates attached.
They go stale quickly. Check the linked sources before you rely on any of them.

## Licence

- **Code** (everything in `tools/` and `examples/`, and code samples in the articles): [Apache License 2.0](LICENSE).
- **Article text**: [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE-docs).

Copyright 2026 Kael Lintott.
