import os
import subprocess
import tempfile
import shutil
from fastapi import FastAPI, HTTPException, Query, BackgroundTasks
from fastapi.responses import FileResponse

app = FastAPI(title="Media Downloader API")


def cleanup_dir(path: str):
    try:
        shutil.rmtree(path, ignore_errors=True)
    except Exception:
        pass


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/download")
def download_media(
    background_tasks: BackgroundTasks,
    url: str = Query(..., description="Media URL"),
    mode: str = Query("720p", description="1080p, 720p, 480p or audio"),
):
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Invalid URL")

    tmp_dir = tempfile.mkdtemp(prefix="dl_")
    output_template = os.path.join(tmp_dir, "media.%(ext)s")

    base_cmd = [
        "yt-dlp",
        "--no-playlist",
        "--no-warnings",
        "--geo-bypass",
        "--user-agent",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "-o",
        output_template,
    ]

    if mode == "audio":
        cmd = base_cmd + [
            "-f",
            "bestaudio/best",
            "-x",
            "--audio-format",
            "mp3",
            "--audio-quality",
            "192K",
            url,
        ]
    else:
        height_map = {
            "1080p": "1080",
            "720p": "720",
            "480p": "480",
        }
        max_h = height_map.get(mode, "720")
        fmt = (
            f"bestvideo[height<={max_h}][ext=mp4]+bestaudio[ext=m4a]/"
            f"best[height<={max_h}][ext=mp4]/"
            f"bestvideo[height<={max_h}]+bestaudio/best[height<={max_h}]/best"
        )
        cmd = base_cmd + [
            "-f",
            fmt,
            "--merge-output-format",
            "mp4",
            url,
        ]

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode != 0:
            err_msg = (proc.stderr or proc.stdout or "yt-dlp failed").strip()
            raise HTTPException(status_code=500, detail=err_msg[-500:])

        files = [
            os.path.join(tmp_dir, f)
            for f in os.listdir(tmp_dir)
            if os.path.isfile(os.path.join(tmp_dir, f))
        ]
        if not files:
            raise HTTPException(status_code=500, detail="Downloaded file not found")

        target_file = max(files, key=os.path.getsize)
        background_tasks.add_task(cleanup_dir, tmp_dir)

        if mode == "audio":
            return FileResponse(
                path=target_file,
                media_type="audio/mpeg",
                filename="audio.mp3",
            )

        return FileResponse(
            path=target_file,
            media_type="video/mp4",
            filename="video.mp4",
        )

    except subprocess.TimeoutExpired:
        cleanup_dir(tmp_dir)
        raise HTTPException(status_code=504, detail="Download timed out")
    except HTTPException:
        cleanup_dir(tmp_dir)
        raise
    except Exception as e:
        cleanup_dir(tmp_dir)
        raise HTTPException(status_code=500, detail=str(e))
