# Free image-to-video on a 12 GB card: Wan 2.2 5B in ComfyUI on an RTX 5070

Notes from running Wan 2.2 Fun Inpaint 5B locally to make living backgrounds and effect clips for a 2D HTML5
game. The model takes a first frame and a last frame and fills in the motion between them. Give it the same image
twice and you get a clip that starts and ends on your painting, which is most of what a seamless background loop
needs.

Everything here was run on one Windows 11 desktop: RTX 5070 (12 GB), 32 GB of system RAM, ComfyUI portable 0.46.
Nothing was paid for. The scripts mentioned are in [`tools/wan/`](../tools/wan/).

## Contents

- [What gets installed](#what-gets-installed)
- [Licences](#licences)
- [Launching ComfyUI so it survives a busy GPU](#launching-comfyui-so-it-survives-a-busy-gpu)
- [Driving it from a script](#driving-it-from-a-script)
- [Timings](#timings)
- [What it is good at](#what-it-is-good-at)
- [What it is bad at](#what-it-is-bad-at)
- [Check every take by measurement, not by eye](#check-every-take-by-measurement-not-by-eye)
- [The full-resolution motion-transfer trick](#the-full-resolution-motion-transfer-trick)
- [Loop seams and region-only motion](#loop-seams-and-region-only-motion)
- [Effects on black, packed into flipbooks](#effects-on-black-packed-into-flipbooks)
- [Traps](#traps)
- [Not tried](#not-tried)

## What gets installed

1. **ComfyUI portable for Windows** (the NVIDIA build) from the
   [ComfyUI releases page](https://github.com/Comfy-Org/ComfyUI/releases). It ships its own Python in
   `python_embeded/`, so nothing touches your system Python. Version 0.46 ran the RTX 5070 (a Blackwell card)
   without any changes to its bundled Python.
2. **Three model files**, all from the Comfy-Org repackaged repository
   [Comfy-Org/Wan-2.2](https://huggingface.co/Comfy-Org/Wan-2.2), folder `split_files/`:

   | File | Goes in `ComfyUI/models/...` | Size |
   |---|---|---|
   | `wan2.2_fun_inpaint_5B_bf16.safetensors` | `diffusion_models/` | 10.0 GB |
   | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | `text_encoders/` | 6.7 GB |
   | `wan2.2_vae.safetensors` | `vae/` | 1.4 GB |

   About 18 GB in total. No custom nodes are needed: `WanFunInpaintToVideo` is a core node.

The "Fun Inpaint" variant matters. The plain Wan 2.2 5B model (TI2V) takes a start image only; the Fun Inpaint
fine-tune takes a start image *and* an end image, which is what makes the loop trick possible on a 5B model.

## Licences

Checked on the Hugging Face model pages on 4 December 2026:

- [Comfy-Org/Wan-2.2](https://huggingface.co/Comfy-Org/Wan-2.2) (the repackaged files above): tagged **Apache-2.0**.
- [alibaba-pai/Wan2.2-Fun-5B-InP](https://huggingface.co/alibaba-pai/Wan2.2-Fun-5B-InP) (the upstream Fun Inpaint
  model): **Apache-2.0**.
- [Wan-AI/Wan2.2-TI2V-5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B) (source of the VAE): **Apache-2.0**.
- The [Wan 2.2 repository README](https://github.com/Wan-Video/Wan2.2) states that the authors claim no rights over
  generated content.

- [google/umt5-xxl](https://huggingface.co/google/umt5-xxl) (origin of the text encoder): **Apache-2.0**.

Apache-2.0 allows commercial use. Licences and model cards change; read them yourself before you ship anything.

## Launching ComfyUI so it survives a busy GPU

The stock `run_nvidia_gpu.bat` starts ComfyUI with `--windows-standalone-build` and opens a browser. For scripted
use, start it yourself and log to a file:

```bat
cd ComfyUI_windows_portable
python_embeded\python.exe -s ComfyUI\main.py --windows-standalone-build --disable-auto-launch --reserve-vram 4.5 > comfy.log 2>&1
```

`--reserve-vram 4.5` tells ComfyUI to leave 4.5 GB of VRAM for everything else on the machine. This was the most
important flag. Without it, a 1280x704 job ran out of GPU memory as soon as a couple of browser windows with WebGL
game builds were open, and after that out-of-memory error the server stayed broken ("sticky" CUDA error, every
later job failed) until it was restarted. With the reserve, jobs at that size complete with browsers open, but see
the timing note on a shared GPU below.

## Driving it from a script

ComfyUI has an HTTP API on port 8188: upload images to `/upload/image`, post a workflow graph to `/prompt`, poll
`/history/<prompt_id>`. [`tools/wan/wan_loop.py`](../tools/wan/wan_loop.py) wraps that with no dependencies beyond
the standard library (plus ffmpeg to encode the result):

```bash
# a loop: one image, so the clip starts and ends on it
python wan_loop.py --image plate.png --out clip.mp4 \
  --prompt "Fixed tripod shot, the camera never moves. Thin mist drifts slowly between the trees; \
two lanterns flicker. The ground, rocks and trees stay perfectly still."

# queue several jobs, then collect them later (run only ONE collector at a time)
python wan_loop.py --image a.png --prompt "..." --out a.mp4 --submit
python wan_loop.py --image b.png --prompt "..." --out b.mp4 --submit
COMFYUI_OUTPUT=/path/to/ComfyUI/output python wan_loop.py --collect
```

The graph it builds is: `UNETLoader` -> `ModelSamplingSD3` (shift 8) -> `KSampler` (20 steps, cfg 6, `uni_pc` /
`simple`), conditioned by `WanFunInpaintToVideo` with the start and end image, decoded by `VAEDecode` (or
`VAEDecodeTiled` with `--tiled` to save VRAM), saved as PNG frames. The collector moves the frames out of ComfyUI's
output folder into `<out>_frames/` and encodes an H.264 preview.

Constraints: width and height in multiples of 32, frame count of the form 4k+1 (49, 81, 121). 121 frames is 5 s at
24 fps. For a 10 s loop, render two 5 s clips that both start and end on the plate and join them (the
post-processing script below drops the duplicate frame at each join).

## Timings

Measured on the RTX 5070, 20 steps, nothing else using the GPU:

| Size | Frames | Time per clip |
|---|---|---|
| 640x640 | 49 | about 1 min |
| 1280x704 (or 704x1280) | 121 (5 s) | about 8.5-9 min |

On a shared GPU it is a different story. One 1280x704 job that ran while game builds were open in browsers took
55-430 s *per step* and was cancelled at step 8 of 20 after 37 minutes. Close the browsers (or anything else
rendering on the card) before a batch, queue the batch, and walk away.

## What it is good at

- **Effects on pure black.** Fire, sparks, smoke puffs, shock rings, embers. Prompt with "pure black background,
  nothing else in frame" and start from a black frame (or from a frame of a previous take). Played with additive
  blending, black disappears, so you need no alpha channel and get no fringe. See the flipbook section.
- **Locked-camera scene motion at full resolution**, if the prompt pins everything that must not move. The wording
  that worked: "Fixed tripod shot ... stay perfectly still; only small things move: ..." followed by a short list.
  Naming the static parts explicitly ("the road, road lines, guard rail and tower never move") helped further.
- **Seamless effect loops.** Take a frame from the middle of an earlier fire take, where the flames are fully
  going, and use it as both first and last frame. The new take burns continuously and closes on itself.

## What it is bad at

All of these were tried and failed:

- **480p (and smaller) scene clips.** Buildings warp and fog swallows the scene. One 640x352 take of a rainy
  industrial yard came back with blue, red and cyan colour flashes over the whole frame and 6-9 px of drift. Render
  scenes at about 1280 px on the long side and use the motion-transfer trick below to get back to full resolution.
- **Subtle animation of small objects** (icons, UI symbols): gleams and glow pulses came out as shimmer, wrong
  colours or stray objects. Animate those in code or by hand.
- **Glows drift green.** Warm light sometimes turns green-yellow over the clip. `wan_post.py --warm` clamps added
  light so it cannot be greener or bluer than firelight.
- **Heavy snow at the loop point.** Snow that fills the frame mid-clip has to vanish to land on the clean plate, so
  it visibly thins out at the end of every loop. Leave weather like that to particles in the game.
- **Sky-heavy and road scenes.** The model tends to drift the whole frame, "breathe" (zoom in and out by about 2%),
  or redraw the scene. On road scenes it starts "driving": the dashes on the road crawl toward the camera. In one
  batch of nine 4:3 scene takes at 960x704, six passed.
- **Big changes between two different frames.** A first/last pair that differ a lot (night to dawn, lights off to
  lights on) tended to produce a single crossfade rather than real change, sometimes with objects floating in the
  sky. Composite those transitions yourself.

A third-party report elsewhere found the 5B model's subjects drifted badly and moved to the 14B model; for
locked-camera backgrounds with the measurement check below, 5B was usable. For character animation it may not be.

## Check every take by measurement, not by eye

Drift of half a percent is invisible when you watch a clip once and obvious once the clip loops behind a static UI
for an hour. Measure it. [`tools/wan/wan_measure.py`](../tools/wan/wan_measure.py) reports, on a region that must
stay still (by default the bottom 45% of the frame, where the ground usually is):

- **Drift:** OpenCV phase correlation of every frame against frame 0, max |dx| and |dy| in pixels.
- **Breathing:** for frames 30, 60, 90 and the last, the scale between 0.96 and 1.04 that best matches frame 0.
  Anything other than about 1.000 means the model is zooming.
- **Jumps:** the mean absolute frame-to-frame difference, and the largest single step with its time.
- **Seam:** the difference between the first and last frame.
- A contact sheet (one frame every 0.25 s), for the full-frame look at the start, middle and end.

```bash
python wan_measure.py clip_frames --region 0,400,960,704
```

Real numbers from one project's locked-camera night-scene takes (still region = bottom 45%):

| Take | Size | Drift (dx / dy) | Zoom | Steps (mean / max) | Verdict |
|---|---|---|---|---|---|
| City in rain, loop | 960x704 | 0.52 / 0.47 px | 1.000-1.0025 | 2.23 / 4.60 | Used |
| Rainy yard, loop | 1280x704 | 3.13 / 0.79 px | 0.995-1.0025 | 6.05 / 12.9 | Clean picture, but a drifting cloud and a shimmering steel leg; not used |
| Rainy yard, loop | 640x352 | 6.0 / 8.7 px | 1.01 | 11.2 / 38.3 | Rejected: colour flashes over the whole frame |
| Lights-off to lights-on, first/last pair | 960x544 | 2.20 / 1.50 px | 1.0025-1.0075 | - / 10.6 | Rejected: the whole scene changed at once, smudges in the sky |
| Night to dawn, first/last pair | 960x704 | 12.8 / 17.9 px | 0.96-0.995 | - / 15.1 at frame 1 | Rejected: structures slid |

The largest step landing on frame 1 is common: the model's first step away from the exact input frame is often a
small jump. For a clip that plays once, drop frame 0; for a loop, the crossfade below hides it.

## The full-resolution motion-transfer trick

Wan renders at about 1280x704. Upscaling that to 1920x1080 or 4K softens your carefully painted background, and
any small redraw the model did is now in your shipped art. The fix is to take only the *motion* from the clip:

```
out_i = plate + mask_i * upscale(clip_i - clip_0)
```

For each frame, the difference from the clip's first frame is upscaled and added to the full-resolution plate.
`mask_i` is a soft mask built from that difference itself: it is blurred, and values under a low threshold
(default 2.5 of 255) are dropped while values over a high one (default 9) are taken in full, with a smoothstep in
between. The model's low-level shimmer on things that should be still never reaches the output; smoke, mist,
flames and light changes do. Static areas are the plate's own pixels, so they are perfectly sharp and perfectly
still.

[`tools/wan/wan_post.py`](../tools/wan/wan_post.py) does this, chains several clips into one loop, and feathers the
edges of the clip's window when the clip was rendered at a different aspect ratio than the output:

```bash
python wan_post.py --plate plate_3840x2160.png --clips a_frames b_frames --out loop.mp4 --w 1920 --h 1080
```

Options worth knowing: `--only "x0,y0,x1,y1;..."` takes motion only inside the given boxes (fractions of the clip);
`--warm` stops added light going green; `--raw` gives the plain upscale, so you can compare the two.

The limits: motion that *reveals* something (a door opening, a figure walking in front of the scene) does not
survive this, because the difference is added onto a plate that does not contain the revealed pixels. It is made
for light, smoke, water, flames and weather.

## Loop seams and region-only motion

Two more post steps rescued takes that were otherwise rejected:

- **Loop-point crossfade.** Drop the duplicate last frame, then crossfade the last K frames into the first K
  (K = 12 at 24 fps was used). The loop is K frames shorter but the wrap never jumps. Print the seam step (first
  vs last frame) next to the clip's mean frame step to confirm: they should be similar.
- **Region-only motion.** When a take's sky is good but its ground drifts, apply the motion-transfer formula with a
  mask of the sky only: above the horizon, brighter than the dark silhouettes in front of it (which keeps tower
  lattices and tree lines out), shrunk away from their edges and feathered. Everything else is the plate,
  perfectly still. One road scene where every take moved the road was saved this way; its clouds were clean.

## Effects on black, packed into flipbooks

Effects rendered on pure black can be played as flipbook sprite sheets with additive blending: no alpha channel,
no keying, and the atlas can be an opaque lossy WebP. What made them look like they belonged in the game:

- **Floor the black.** Set every level at or below about 7/255 to pure black. Otherwise the cell shows as a faint
  square when added over a dark scene.
- **Fade every cell's edge** to black over about 8% of its side on a smoothstep, so a flame that touched the edge
  of the frame never shows a straight cut.
- **Halve the frame rate** (24 to 12 fps) and pick a cell size of 192-256 px. Effects read fine at 12 fps and the
  atlas halves.
- **Wrap loops** with a short crossfade (5 frames) the same way as background loops.
- **Grade to your palette.** Raw takes came back lemon-yellow and white-hot, brighter than the art around them,
  and faded out through muddy olive. Mapping each cell's intensity through a colour ramp taken from the game's own
  palette (black, deep red, orange, warm cream, never pure white) fixed both, and fades then cool through red
  instead of dimming through yellow.
- **Record an origin per effect** (where in the cell the effect springs from, such as the foot of a flame or the
  top of a spark shower) so game code can place it without per-effect offsets.

## Traps

- **ComfyUI's `ImageScale` with `crop: center` is a cover-crop.** A 3:2 plate rendered at 1280x704 loses its top and
  bottom; a 4:3 plate loses its sides. Either crop the plate to the render aspect yourself, or use the post step,
  which maps the clip back into the plate's window.
- **One collector at a time.** The collector *moves* frames out of ComfyUI's output folder. Two collectors running
  at once take each other's frames.
- **A crashed server stays crashed.** After a CUDA out-of-memory error, restart ComfyUI before queuing more.
- **"Breathing" is invisible in a single viewing.** Measure (see above).

## Not tried

- The larger Wan 2.2 14B first/last-frame models (about 36 GB more on disk). Third-party reports put a 14B GGUF
  build with a 4-step LoRA at about 5 minutes per shot on the same card, but that was not measured here.
- Upscaling the clip with a video upscaler (SeedVR2 and similar) instead of motion transfer.
- Frame interpolation (RIFE, FILM) to raise 16 fps output to 24 fps; the 5B model was driven at 24 fps directly.
