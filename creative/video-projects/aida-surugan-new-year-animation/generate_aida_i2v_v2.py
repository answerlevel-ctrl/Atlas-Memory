#!/usr/bin/env python3
"""Generate a source-conditioned Aida image-to-video clip through a public HF ZeroGPU Space.

This deliberately does not draw a substitute character. It extracts the supplied reference
image from issue #44, sends that exact crop to the remote image-to-video model, and fails
closed if the service cannot return a valid MP4.
"""
from __future__ import annotations
import json
import shutil
import subprocess
import time
from pathlib import Path

import requests
from PIL import Image
from gradio_client import Client, handle_file

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "creative/video-projects/aida-surugan-new-year-animation/output"
WORK = ROOT / "render/aida-i2v"
SOURCE_URL = "https://github.com/user-attachments/assets/6a9cc1a3-9b1b-408a-8450-cb062f7fcb4a"
SPACE = "zerogpu-aoti/wan2-2-fp8da-aoti-faster"
PROMPT = (
    "High quality Japanese theatrical anime animation, preserve the exact same adult anime "
    "woman from the reference image: same face, turquoise-blue eyes, long flowing coral-orange "
    "hair, silver hair clips, and the exact red-and-white two-piece swimsuit. Keep her identity, "
    "body proportions, swimsuit design and colors consistent in every frame. On a sunny tropical "
    "beach, ocean waves and loose strands of hair move naturally in the sea breeze. The camera "
    "makes one smooth cinematic 360-degree orbit around her, ending behind her; she gently turns "
    "her head over her shoulder and looks back toward the camera with a warm smile. Fluid hand-"
    "drawn anime motion, polished feature-film key animation, clean line art, detailed cel shading, "
    "stable anatomy, stable face, coherent perspective, natural motion, no cuts."
)
NEGATIVE = (
    "different person, face change, hair color change, outfit change, extra limbs, extra fingers, "
    "missing fingers, malformed hands, distorted anatomy, flicker, jitter, duplicate body, "
    "photorealism, 3d render, text, watermark, logo, low resolution, blurry"
)

def run(args: list[str]) -> None:
    subprocess.run(args, check=True)

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    screenshot = WORK / "issue-44-reference-page.jpg"
    response = requests.get(SOURCE_URL, timeout=60)
    response.raise_for_status()
    screenshot.write_bytes(response.content)

    # Crop only the embedded source illustration from the issue screenshot.
    with Image.open(screenshot) as page:
        page = page.convert("RGB")
        w, h = page.size
        # Screenshot layout is responsive; proportions target the visible illustration card.
        crop = page.crop((round(w * 0.208), round(h * 0.111), round(w * 0.792), round(h * 0.464)))
        if crop.width < 300 or crop.height < 300:
            raise RuntimeError(f"Reference crop unexpectedly small: {crop.size}")
        reference = WORK / "aida-reference.png"
        crop.save(reference, quality=95)

    print(f"Reference crop: {reference} ({Image.open(reference).size})")
    client = Client(SPACE, verbose=False)
    job = client.submit(
        input_image=handle_file(str(reference)),
        prompt=PROMPT,
        steps=7,
        negative_prompt=NEGATIVE,
        duration_seconds=5,
        guidance_scale=1,
        guidance_scale_2=1,
        seed=271828,
        randomize_seed=False,
        api_name="/generate_video",
    )
    started = time.time()
    while not job.done():
        status = job.status()
        print(f"HF Space status: {status}")
        if time.time() - started > 30 * 60:
            raise TimeoutError("Hugging Face ZeroGPU job exceeded 30 minutes")
        time.sleep(5)

    result = job.result()
    if not isinstance(result, (tuple, list)) or not result:
        raise RuntimeError(f"Unexpected Space result: {result!r}")
    video_value = result[0]
    if isinstance(video_value, dict):
        video_value = video_value.get("video") or video_value.get("path")
    if not video_value:
        raise RuntimeError(f"Space returned no video path: {result!r}")
    source_video = Path(str(video_value))
    if not source_video.exists():
        raise RuntimeError(f"Space output does not exist locally: {source_video}")

    mp4 = OUT / "aida-surugan-swimsuit-cinematic-v2.mp4"
    shutil.copy2(source_video, mp4)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,nb_frames,avg_frame_rate",
         "-show_entries", "format=duration,size", "-of", "json", str(mp4)],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(probe.stdout)
    stream = info["streams"][0]
    duration = float(info["format"]["duration"])
    if stream["width"] < 480 or stream["height"] < 480 or duration < 2:
        raise RuntimeError(f"Generated MP4 failed quality floor: {info}")

    gif = OUT / "aida-surugan-swimsuit-cinematic-v2.gif"
    run(["ffmpeg", "-y", "-i", str(mp4), "-vf",
         "fps=16,split[s0][s1];"
         "[s0]palettegen=max_colors=256[p];[s1][p]paletteuse=dither=bayer",
         "-loop", "0", str(gif)])
    metadata = {
        "space": SPACE,
        "source_issue": "https://github.com/answerlevel-ctrl/Atlas-Memory/issues/44",
        "source_asset": SOURCE_URL,
        "prompt": PROMPT,
        "negative_prompt": NEGATIVE,
        "seed": 271828,
        "model_settings": {"steps": 7, "duration_seconds": 5, "guidance_scale": 1},
        "video_probe": info,
        "gif_settings": {"fps": 16, "palette_colors": 256, "scale": "native model resolution"},
        "note": "V2 regeneration. Native model output retained; GIF uses full palette and native dimensions. Visual identity/anatomy still require human review.",
    }
    (OUT / "aida-surugan-swimsuit-cinematic-v2.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"mp4": str(mp4), "gif": str(gif), "probe": info}, ensure_ascii=False))

if __name__ == "__main__":
    main()
