"""Queue a Wan 2.2 Fun Inpaint 5B image-to-video job on a local ComfyUI server and collect the frames.

Give it a first frame and, optionally, a last frame. With one image the clip starts AND ends on it, which is what
a seamless background loop needs.

  python wan_loop.py --image plate.png --prompt "..." --out clip.mp4 [--end other.png]
                     [--w 1280 --h 704 --frames 121 --steps 20 --cfg 6 --shift 8 --seed 1 --fps 24]
  python wan_loop.py --image plate.png --prompt "..." --out clip.mp4 --submit   # queue and return
  python wan_loop.py --collect                                                  # fetch finished jobs

Width and height must be multiples of 32; frames must be 4k+1 (121 = 5 s at 24 fps).

Models (in ComfyUI/models/, from https://huggingface.co/Comfy-Org/Wan-2.2 split_files/):
  diffusion_models/wan2.2_fun_inpaint_5B_bf16.safetensors
  text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
  vae/wan2.2_vae.safetensors

Configuration (environment variables):
  COMFYUI_HOST    server URL, default http://127.0.0.1:8188
  COMFYUI_OUTPUT  ComfyUI's output folder (needed by --collect, which moves the frames out of it)
  FFMPEG          ffmpeg executable; default: ffmpeg on PATH, else the imageio-ffmpeg binary

Each job is appended to jobs.jsonl next to this script. Run only ONE collector at a time: two collectors would each
move frames the other is waiting for.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import uuid

HOST = os.environ.get("COMFYUI_HOST", "http://127.0.0.1:8188").rstrip("/")
OUTDIR = os.environ.get("COMFYUI_OUTPUT", "")
HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = os.path.join(HERE, "jobs.jsonl")

# The negative prompt published with the Wan models (Chinese, as the text encoder was trained on it). It lists
# over-saturation, static frames, blur, subtitles, extra fingers, deformed limbs, cluttered backgrounds and similar.
NEG = (
    "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，"
    "丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，"
    "杂乱的背景，三条腿，背景人很多，倒着走"
)


def ffmpeg():
    exe = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("ffmpeg not found: put it on PATH, set FFMPEG, or pip install imageio-ffmpeg")


def post(path, data, headers):
    req = urllib.request.Request(HOST + path, data=data, headers=headers)
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


def upload(path):
    """Upload an image to ComfyUI's input folder; returns the name to use in a LoadImage node."""
    b = "----wan" + uuid.uuid4().hex
    name = f"wan_{uuid.uuid4().hex[:8]}_{os.path.basename(path)}"
    with open(path, "rb") as fh:
        img = fh.read()
    body = (
        f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\n"
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + img + (
        f"\r\n--{b}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{b}--\r\n"
    ).encode()
    return post("/upload/image", body, {"Content-Type": f"multipart/form-data; boundary={b}"})["name"]


def graph(o, first, last, tag):
    """The ComfyUI API-format workflow: two frames in, an image sequence out."""
    if o.tiled:
        dec = {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["ks", 0], "vae": ["vae", 0], "tile_size": 512,
                                                          "overlap": 64, "temporal_size": 64, "temporal_overlap": 8}}
    else:
        dec = {"class_type": "VAEDecode", "inputs": {"samples": ["ks", 0], "vae": ["vae", 0]}}
    scale = lambda src: {"class_type": "ImageScale", "inputs": {"image": [src, 0], "upscale_method": "lanczos",
                                                                "width": o.w, "height": o.h, "crop": "center"}}
    return {
        "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors",
                                                        "type": "wan", "device": "default"}},
        "vae": {"class_type": "VAELoader", "inputs": {"vae_name": "wan2.2_vae.safetensors"}},
        "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": "wan2.2_fun_inpaint_5B_bf16.safetensors",
                                                        "weight_dtype": "default"}},
        "shift": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["unet", 0], "shift": o.shift}},
        "pos": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": o.prompt}},
        "neg": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": o.negative}},
        "a": {"class_type": "LoadImage", "inputs": {"image": first}},
        "b": {"class_type": "LoadImage", "inputs": {"image": last}},
        # note: crop=center is a cover-crop. A plate with another aspect ratio than w:h loses its edges.
        "sa": scale("a"),
        "sb": scale("b"),
        "cond": {"class_type": "WanFunInpaintToVideo", "inputs": {
            "positive": ["pos", 0], "negative": ["neg", 0], "vae": ["vae", 0], "start_image": ["sa", 0],
            "end_image": ["sb", 0], "width": o.w, "height": o.h, "length": o.frames, "batch_size": 1}},
        "ks": {"class_type": "KSampler", "inputs": {
            "model": ["shift", 0], "positive": ["cond", 0], "negative": ["cond", 1], "latent_image": ["cond", 2],
            "seed": o.seed, "steps": o.steps, "cfg": o.cfg, "sampler_name": o.sampler, "scheduler": o.scheduler,
            "denoise": 1}},
        "dec": dec,
        "save": {"class_type": "SaveImage", "inputs": {"images": ["dec", 0], "filename_prefix": tag}},
    }


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--image", required=True, help="first frame (and last frame, unless --end is given)")
    a.add_argument("--end", help="a different last frame")
    a.add_argument("--prompt", required=True)
    a.add_argument("--negative", default=NEG)
    a.add_argument("--out", required=True, help="output .mp4; the frames also land in <out>_frames/")
    a.add_argument("--w", type=int, default=1280)
    a.add_argument("--h", type=int, default=704)
    a.add_argument("--frames", type=int, default=121)
    a.add_argument("--steps", type=int, default=20)
    a.add_argument("--cfg", type=float, default=6)
    a.add_argument("--shift", type=float, default=8)
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--fps", type=int, default=24)
    a.add_argument("--sampler", default="uni_pc")
    a.add_argument("--scheduler", default="simple")
    a.add_argument("--tiled", action="store_true", help="decode in tiles (less VRAM)")
    a.add_argument("--front", action="store_true", help="put the job at the front of the queue")
    a.add_argument("--submit", action="store_true", help="queue the job and return; fetch it later with --collect")
    o = a.parse_args()
    if o.w % 32 or o.h % 32:
        sys.exit("--w and --h must be multiples of 32")
    if (o.frames - 1) % 4:
        sys.exit("--frames must be 4k+1 (e.g. 49, 81, 121)")
    first = upload(o.image)
    last = upload(o.end) if o.end else first
    tag = "wan/" + uuid.uuid4().hex[:8]
    body = {"prompt": graph(o, first, last, tag), "client_id": "wan_loop"}
    if o.front:
        body["front"] = True
    pid = post("/prompt", json.dumps(body).encode(), {"Content-Type": "application/json"})["prompt_id"]
    print("queued", pid, flush=True)
    with open(JOBS, "a", encoding="utf8") as fh:
        fh.write(json.dumps({"pid": pid, "out": os.path.abspath(o.out), "fps": o.fps, "done": False}) + "\n")
    if o.submit:
        return
    while not collect_all(only=pid):
        time.sleep(5)


def collect(pid, out, fps):
    """True when the job's frames were fetched and encoded (or it failed), False while it is queued or running."""
    h = json.loads(urllib.request.urlopen(f"{HOST}/history/{pid}", timeout=60).read())
    if pid not in h:
        return False
    st = h[pid].get("status", {})
    if st.get("status_str") == "error":
        print("ERROR", pid, json.dumps(st)[:2000])
        return True
    files = [f for n in h[pid].get("outputs", {}).values() for f in n.get("images", [])]
    if not files:
        return bool(st.get("completed"))
    if not OUTDIR:
        sys.exit("set COMFYUI_OUTPUT to ComfyUI's output folder (e.g. <ComfyUI>/output)")
    src = os.path.join(OUTDIR, files[0].get("subfolder", ""))
    if not os.path.exists(os.path.join(src, files[0]["filename"])):
        print("ERROR", pid, "frames are gone from", src)
        return True
    frames = os.path.splitext(out)[0] + "_frames"
    shutil.rmtree(frames, ignore_errors=True)
    os.makedirs(frames)
    for i, f in enumerate(files):
        shutil.move(os.path.join(src, f["filename"]), os.path.join(frames, f"{i:04d}.png"))
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(frames, "%04d.png"),
                    "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out], check=True)
    print(f"saved {out} ({len(files)} frames, also in {frames})", flush=True)
    return True


def collect_all(only=None):
    """Fetch every finished job in jobs.jsonl; True when nothing (or `only`) is left waiting."""
    if not os.path.exists(JOBS):
        return True
    with open(JOBS, encoding="utf8") as fh:
        jobs = [json.loads(line) for line in fh if line.strip()]
    waiting = 0
    for j in jobs:
        if j["done"] or (only and j["pid"] != only):
            continue
        j["done"] = collect(j["pid"], j["out"], j["fps"])
        if not j["done"]:
            waiting += 1
            if not only:
                print("waiting", j["pid"], os.path.basename(j["out"]), flush=True)
    with open(JOBS, "w", encoding="utf8") as fh:
        fh.writelines(json.dumps(j) + "\n" for j in jobs)
    return waiting == 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--collect":
        collect_all()
    else:
        main()
