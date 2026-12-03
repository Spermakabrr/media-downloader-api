import asyncio
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
import yt_dlp

app = FastAPI(title="Media Extractor API")


def _extract_media_sync(url: str, mode: str) -> dict:
    mode_clean = (mode or "best").strip().lower()

    if mode_clean in {"audio", "mp3", "m4a", "sound", "звук", "лише звук"}:
        fmt = "bestaudio[ext=m4a]/bestaudio/best"
        media_type = "audio"
    elif mode_clean in {"1080p", "1080"}:
        fmt = "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best[height<=1080]/best"
        media_type = "video"
    elif mode_clean in {"720p", "720"}:
        fmt = "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best[height<=720]/best"
        media_type = "video"
    elif mode_clean in {"480p", "480"}:
        fmt = "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480][ext=mp4]/best[height<=480]/best"
        media_type = "video"
    else:
        fmt = "best[ext=mp4]/best"
        media_type = "video"

    ydl_opts = {
        "format": fmt,
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 20,
        "http_headers": {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        },
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    if not info:
        raise ValueError("Empty metadata returned by yt-dlp")

    if "entries" in info and info["entries"]:
        entries = [e for e in info["entries"] if e]
        if not entries:
            raise ValueError("No playable entries found")
        info = entries[0]

    direct_url: Optional[str] = info.get("url")

    if not direct_url and info.get("requested_formats"):
        for f in reversed(info["requested_formats"]):
            if f.get("url"):
                direct_url = f["url"]
                break

    if not direct_url:
        raise ValueError("Direct media URL not found")

    return {
        "ok": True,
        "url": direct_url,
        "download_url": direct_url,
        "type": media_type,
        "title": info.get("title") or "media",
        "ext": info.get("ext") or ("m4a" if media_type == "audio" else "mp4"),
    }


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/download")
async def download_media(
    url: str = Query(..., description="Ссылка на видео или медиа"),
    mode: str = Query("720p", description="Режим качества: 1080p, 720p, 480p, audio"),
):
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Invalid URL")

    try:
        result = await asyncio.to_thread(_extract_media_sync, url, mode)
        return result
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Failed to extract media: {exc}")
