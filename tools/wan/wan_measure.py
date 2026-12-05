"""Measure a generated take before you use it: drift, zoom "breathing", jumps and the loop seam, by numbers.

  python wan_measure.py <frames_dir> [--region x0,y0,x1,y1] [--fps 24] [--sheet out.jpg]

On the region that must stay still (default: the bottom 45% of the frame, where ground and buildings usually are):
- drift: phase-correlation shift of every frame against frame 0 (max |dx|, |dy| in px);
- breathing: the scale (0.96..1.04) that best matches frames 30, 60, 90 and the last frame to frame 0;
- the largest frame-to-frame step (mean absolute difference, 0-255) and where it is, and the mean step;
- first vs last frame (the seam, for a loop).
Also writes a contact sheet (one frame every 0.25 s) next to the frames folder, or to --sheet.

For scale, from one set of locked-camera night-city takes at 960x704: the take that was used measured drift
0.52 / 0.47 px, zoom 1.000-1.0025, mean step 2.23, largest 4.60. Rejected takes measured 2.2 px drift with zoom up to
1.0075, or 6-18 px of drift. Pick your own thresholds per scene.
Requires: numpy, pillow, opencv-python.
"""
import argparse
import glob
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("frames", help="folder of numbered PNG frames")
    a.add_argument("--region", help="x0,y0,x1,y1 in pixels: the part that must not move")
    a.add_argument("--fps", type=float, default=24)
    a.add_argument("--sheet")
    o = a.parse_args()
    files = sorted(glob.glob(os.path.join(o.frames, "*.png")))
    if len(files) < 2:
        raise SystemExit("need at least two PNG frames")
    fr = [cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY).astype(np.float32) for f in files]
    h, w = fr[0].shape
    x0, y0, x1, y1 = map(int, o.region.split(",")) if o.region else (0, int(h * 0.55), w, h)
    reg = lambda img: img[y0:y1, x0:x1]
    win = cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F)
    shifts = [cv2.phaseCorrelate(reg(fr[0]), reg(f), win)[0] for f in fr]
    dx = max(abs(s[0]) for s in shifts)
    dy = max(abs(s[1]) for s in shifts)

    def best_zoom(f):
        best = (1e9, 0.0, 1.0)
        for z in np.linspace(0.96, 1.04, 33):
            m = cv2.getRotationMatrix2D((w / 2, h / 2), 0, z)
            g = cv2.warpAffine(f, m, (w, h), borderMode=cv2.BORDER_REFLECT)
            e = float(np.abs(reg(g) - reg(fr[0])).mean())
            best = min(best, (e, abs(float(z) - 1), float(z)))
        return round(best[2], 4)

    zooms = {i: best_zoom(fr[i]) for i in sorted({30, 60, 90, len(fr) - 1}) if i < len(fr)}
    steps = [0.0] + [float(np.abs(fr[i] - fr[i - 1]).mean()) for i in range(1, len(fr))]
    big = int(np.argmax(steps))
    print(f"{o.frames}: {len(fr)} frames {w}x{h}, still region {x0},{y0},{x1},{y1}")
    print(f"  drift on still region: max |dx| {dx:.2f} px, |dy| {dy:.2f} px")
    print(f"  breathing (best scale vs frame 0): {zooms}")
    print(f"  frame-to-frame step: mean {np.mean(steps[1:]):.2f}, largest {steps[big]:.2f} at frame {big} ({big / o.fps:.2f} s)")
    print(f"  first vs last frame: {float(np.abs(fr[0] - fr[-1]).mean()):.2f}")

    every = max(1, round(o.fps / 4))
    picks = list(range(0, len(files), every))
    tw = 320
    th = int(tw * h / w)
    cols = 7
    rows = (len(picks) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 16)), (10, 10, 10))
    d = ImageDraw.Draw(sheet)
    for j, i in enumerate(picks):
        x, y = (j % cols) * tw, (j // cols) * (th + 16)
        sheet.paste(Image.open(files[i]).convert("RGB").resize((tw, th)), (x, y))
        d.text((x + 3, y + th + 2), f"{i / o.fps:.2f}s f{i}", fill=(210, 210, 210))
    base = o.frames.rstrip("/\\")
    out = o.sheet or os.path.join(os.path.dirname(base), os.path.basename(base) + "_sheet.jpg")
    sheet.save(out, quality=85)
    print(f"  sheet {out}")


if __name__ == "__main__":
    main()
