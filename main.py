import os
import re
import shutil
import subprocess
import tempfile
import urllib.parse
from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

app = FastAPI(title="TikTok Media Downloader API")


def cleanup_dir(path: str) -> None:
    shutil.rmtree(path, ignore_errors=True)


def extract_hashtags(text: str) -> list[str]:
    if not text:
        return []
    matches = re.findall(r"#[\w\u0400-\u04FF]+", text, flags=re.UNICODE)
    seen: list[str] = []
    for tag in matches:
        if tag not in seen:
            seen.append(tag)
    return seen


def encode_header(value: str) -> str:
    clean = (value or "").strip()
    return urllib.parse.quote(clean, safe="")


def get_metadata(url: str) -> tuple[str, str, list[str]]:
    cmd = [
        "yt-dlp",
        "--no-warnings",
        "--skip-download",
        "--print",
        "%(title)s\n---DESC---\n%(description)s",
        url,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if proc.returncode != 0:
        return "", "", []

    raw = proc.stdout or ""
    if "---DESC---" in raw:
        title_part, desc_part = raw.split("---DESC---", 1)
    else:
        title_part, desc_part = raw, ""

    title = title_part.strip()
    description = desc_part.strip()
    hashtags = extract_hashtags(f"{title} {description}")
    return title, description, hashtags


def build_yt_dlp_command(url: str, mode: str, out_template: str) -> list[str]:
    base_cmd = [
        "yt-dlp",
        "--no-warnings",
        "--no-playlist",
        "-o",
        out_template,
    ]

    if mode == "audio":
        return base_cmd + [
            "-f",
            "bestaudio/best",
            "-x",
            "--audio-format",
            "mp3",
            "--audio-quality",
            "192K",
            url,
        ]

    quality_map = {
        "144p": 144,
        "480p": 480,
        "720p": 720,
        "1080p": 1080,
    }
    max_height = quality_map.get(mode)

    if max_height:
        fmt = (
            f"bestvideo[height<={max_height}][ext=mp4]+bestaudio[ext=m4a]/"
            f"best[height<={max_height}][ext=mp4]/"
            f"bestvideo[height<={max_height}]+bestaudio/"
            f"best[height<={max_height}]/best"
        )
    else:
        fmt = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"

    return base_cmd + [
        "-f",
        fmt,
        "--merge-output-format",
        "mp4",
        url,
    ]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/download")
def download_media(
    background_tasks: BackgroundTasks,
    url: str = Query(..., min_length=5),
    mode: str = Query("best"),
):
    if "tiktok.com" not in url.lower():
        raise HTTPException(status_code=400, detail="Only TikTok URLs are supported")

    tmp_dir = tempfile.mkdtemp(prefix="tt_")
    background_tasks.add_task(cleanup_dir, tmp_dir)

    title, description, hashtags = get_metadata(url)
    out_template = os.path.join(tmp_dir, "media.%(ext)s")
    cmd = build_yt_dlp_command(url, mode, out_template)

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Download timeout exceeded")

    if proc.returncode != 0:
        err_msg = (proc.stderr or proc.stdout or "Failed to download media").strip()
        raise HTTPException(status_code=500, detail=err_msg[-500:])

    files = os.listdir(tmp_dir)
    if not files:
        raise HTTPException(status_code=500, detail="Downloaded file not found")

    # Беремо готовий файл (наприклад media.mp4 або media.mp3)
    target_file = None
    for f in files:
        if f.startswith("media.") and not f.endswith(".part") and not f.endswith(".ytdl"):
            target_file = os.path.join(tmp_dir, f)
            break

    if not target_file:
        target_file = os.path.join(tmp_dir, files[0])

    ext = os.path.splitext(target_file)[1].lower()
    media_type = "audio/mpeg" if ext == ".mp3" else "video/mp4"
    filename = "tiktok_audio.mp3" if ext == ".mp3" else f"tiktok_{mode}.mp4"

    headers = {
        "X-Title": encode_header(title),
        "X-Description": encode_header(description),
        "X-Hashtags": encode_header(",".join(hashtags)),
    }

    return FileResponse(
        path=target_file,
        media_type=media_type,
        filename=filename,
        headers=headers,
    )
