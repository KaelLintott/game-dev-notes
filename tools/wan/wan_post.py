"""Turn wan_loop.py clips into a full-resolution background loop that keeps the source still pixel-sharp.

The model renders at about 1280x704; upscaling that would soften the whole picture. Instead only the clip's MOTION is
used: for every frame, (frame - frame 0) is upscaled and added onto the full-resolution still ("plate") through a
soft mask that drops the model's low-level shimmer where nothing really moves. Static areas stay the plate's own
pixels; smoke, mist, flames and light changes come from the clip.

  python wan_post.py --plate plate.png --clips a_frames b_frames --out loop.mp4 --w 1920 --h 1080 [--crf 25]
  python wan_post.py ... --only "0,0,1,0.4"     # take motion only in the top 40% of the clip (fractions)
  python wan_post.py ... --warm                 # added light may not be greener/bluer than firelight
  python wan_post.py ... --raw                  # no compositing: plain upscale, for an A/B comparison

Each clip must start and end on the plate (wan_loop.py with one image). The duplicate last frame of each clip is
dropped, so two 121-frame clips give 240 frames = 10.00 s at 24 fps.

ffmpeg: set FFMPEG, or have ffmpeg on PATH, or pip install imageio-ffmpeg.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter


def ffmpeg():
    exe = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("ffmpeg not found: put it on PATH, set FFMPEG, or pip install imageio-ffmpeg")


def cover(img, w, h):
    """Centre-crop to the w:h aspect, then resize (what ComfyUI's ImageScale with crop=center does)."""
    r = w / h
    iw, ih = img.size
    if iw / ih > r:
        nw = round(ih * r)
        img = img.crop(((iw - nw) // 2, 0, (iw - nw) // 2 + nw, ih))
    else:
        nh = round(iw / r)
        img = img.crop((0, (ih - nh) // 2, iw, (ih - nh) // 2 + nh))
    return img.resize((w, h), Image.LANCZOS)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--plate", required=True, help="the full-resolution still the clips were rendered from")
    a.add_argument("--clips", nargs="+", required=True, help="frame folders (0000.png ...) from wan_loop.py")
    a.add_argument("--out", required=True)
    a.add_argument("--w", type=int, default=1920)
    a.add_argument("--h", type=int, default=1080)
    a.add_argument("--lo", type=float, default=2.5, help="motion below this (0-255, blurred) is dropped")
    a.add_argument("--hi", type=float, default=9.0, help="motion above this is taken in full")
    a.add_argument("--gain", type=float, default=1.0)
    a.add_argument("--crf", type=int, default=25)
    a.add_argument("--fps", type=int, default=24)
    a.add_argument("--only", help="take motion only inside these boxes: x0,y0,x1,y1;... as fractions of the clip")
    a.add_argument("--warm", action="store_true", help="added light is kept warm (fire-lit art)")
    a.add_argument("--raw", action="store_true", help="no plate compositing: just upscale the clip (for comparison)")
    o = a.parse_args()
    plate = np.asarray(cover(Image.open(o.plate).convert("RGB"), o.w, o.h), dtype=np.float32)
    proc = subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{o.w}x{o.h}", "-r", str(o.fps), "-i", "-",
                             "-c:v", "libx264", "-preset", "slow", "-crf", str(o.crf), "-pix_fmt", "yuv420p",
                             "-movflags", "+faststart", "-an", os.path.abspath(o.out)], stdin=subprocess.PIPE)
    n = 0
    for clip in o.clips:
        files = sorted(glob.glob(os.path.join(clip, "*.png")))[:-1]  # the last frame repeats the plate
        first = Image.open(files[0]).convert("RGB")
        cw, ch = first.size
        # the clip was rendered from the plate centre-cropped to the clip's aspect: put it back in that window
        r = cw / ch
        if o.w / o.h > r:
            tw, th = round(o.h * r), o.h
        else:
            tw, th = o.w, round(o.w / r)
        x0, y0 = (o.w - tw) // 2, (o.h - th) // 2
        base = np.asarray(first.resize((tw, th), Image.BICUBIC), dtype=np.float32)
        # feather the window's edges so the strip outside it (pure plate) never shows a line
        edge = np.ones((th, tw), np.float32)
        f = 24
        ramp = np.linspace(0, 1, f, dtype=np.float32)
        if tw < o.w:
            edge[:, :f] *= ramp[None, :]
            edge[:, -f:] *= ramp[None, ::-1]
        if th < o.h:
            edge[:f, :] *= ramp[:, None]
            edge[-f:, :] *= ramp[::-1, None]
        if o.only:
            # motion is taken only inside these boxes (fractions of the clip), feathered
            keep = np.zeros((th, tw), np.float32)
            yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
            fe = 0.035 * max(tw, th)
            for box in o.only.split(";"):
                bx0, by0, bx1, by1 = [float(v) for v in box.split(",")]
                k = np.clip(np.minimum.reduce([xx - bx0 * tw, bx1 * tw - xx, yy - by0 * th, by1 * th - yy]) / fe, 0, 1)
                keep = np.maximum(keep, k * k * (3 - 2 * k))
            edge = edge * keep
        for p in files:
            fr = Image.open(p).convert("RGB").resize((tw, th), Image.BICUBIC)
            out = plate.copy()
            if o.raw:
                out[y0:y0 + th, x0:x0 + tw] = np.asarray(fr, dtype=np.float32)
            else:
                d = np.asarray(fr, dtype=np.float32) - base
                mag = Image.fromarray(np.clip(np.abs(d).max(2), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
                m = np.clip((np.asarray(mag, dtype=np.float32) - o.lo) / (o.hi - o.lo), 0, 1)
                m = m * m * (3 - 2 * m) * edge
                if o.warm:
                    # where the clip adds light, it may not be greener or bluer than a flame
                    # (the model sometimes tints glows green)
                    r = np.maximum(d[..., 0], 0)
                    d[..., 1] = np.where(d[..., 1] > 0, np.minimum(d[..., 1], r * 0.72), d[..., 1])
                    d[..., 2] = np.where(d[..., 2] > 0, np.minimum(d[..., 2], r * 0.35), d[..., 2])
                out[y0:y0 + th, x0:x0 + tw] += d * m[..., None] * o.gain
            proc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
            n += 1
    proc.stdin.close()
    proc.wait()
    print(f"{o.out}: {n} frames, {n / o.fps:.2f} s, {os.path.getsize(o.out) / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
