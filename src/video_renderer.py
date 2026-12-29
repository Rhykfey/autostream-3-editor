import os
import subprocess
from PIL import Image, ImageDraw, ImageFont


def create_scene_card(text: str, output_path: str, width: int = 1080, height: int = 1920) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img = Image.new("RGB", (width, height), color=(18, 20, 26))
    draw = ImageDraw.Draw(img)

    font = ImageFont.load_default()
    lines = []
    words = (text or "").split()
    current = []
    for w in words:
        trial = " ".join(current + [w])
        if len(trial) <= 32:
            current.append(w)
        else:
            lines.append(" ".join(current))
            current = [w]
    if current:
        lines.append(" ".join(current))

    wrapped = "\n".join(lines[:10])
    draw.multiline_text((90, height // 2 - 120), wrapped, fill=(245, 245, 248), font=font, spacing=14)
    img.save(output_path)
    return output_path


def render_scene_clip(image_path: str, audio_path: str, output_path: str) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-loop", "1",
        "-i", image_path,
        "-i", audio_path,
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-shortest",
        output_path,
    ]
    subprocess.run(cmd, check=True)
    return output_path


def concat_clips(clip_paths: list[str], output_path: str) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    list_file = os.path.join(os.path.dirname(output_path), "concat.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for p in clip_paths:
            abs_p = os.path.abspath(p).replace("'", "'\''")
            f.write(f"file '{abs_p}'\n")

    cmd = [
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file,
        "-c", "copy",
        output_path,
    ]
    subprocess.run(cmd, check=True)
    return output_path
