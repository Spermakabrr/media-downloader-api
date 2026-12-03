import os
import subprocess
import tempfile
import shutil
from fastapi import FastAPI, HTTPException, Query, BackgroundTasks
from fastapi.responses import FileResponse

app = FastAPI(title="Media Downloader API")

COOKIES_CONTENT = """# Netscape HTTP Cookie File
# https://curl.haxx.se/rfc/cookie_spec.html
# This is a generated file! Do not edit.

.youtube.com\tTRUE\t/\tFALSE\t1830282383\tHSID\tAAOH7diXrtnL6r1y5
.youtube.com\tTRUE\t/\tTRUE\t1830282383\tSSID\tAGt5OLsISIn0rGJQK
.youtube.com\tTRUE\t/\tFALSE\t1830282383\tAPISID\tG5kuVH0gfnre8IJR/A8WyxkTxVB22Krnyl
.youtube.com\tTRUE\t/\tTRUE\t1830282383\tSAPISID\t78OLCdqFcMtVYA-2/AsgdkXX0ODsDM4nJl
.youtube.com\tTRUE\t/\tTRUE\t1830282383\t__Secure-1PAPISID\t78OLCdqFcMtVYA-2/AsgdkXX0ODsDM4nJl
.youtube.com\tTRUE\t/\tTRUE\t1830282383\t__Secure-3PAPISID\t78OLCdqFcMtVYA-2/AsgdkXX0ODsDM4nJl
.youtube.com\tTRUE\t/\tFALSE\t1830282386\tSID\tg.a000FQkWdlBC2cH6Pk3IY8RutnzWFGTP7QX38i6JvIt12bWD0VB9KvErouIqHZdmnSB7_6MRGgACgYKAXMSARQSFQHGX2MijvqIISeVN4hValEEccc67hoVAUF8yKokZyE6O3SqgZjHxEALGUIo0076
.youtube.com\tTRUE\t/\tTRUE\t1830282386\t__Secure-1PSID\tg.a000FQkWdlBC2cH6Pk3IY8RutnzWFGTP7QX38i6JvIt12bWD0VB90tfZ8j5RZLuj8j4kjJCqWgACgYKAUISARQSFQHGX2Mi2fOqs0jL9SVkXpWHnBuMBxoVAUF8yKpNTE6h5dfTheQ6haey_HMn0076
.youtube.com\tTRUE\t/\tTRUE\t1830282386\t__Secure-3PSID\tg.a000FQkWdlBC2cH6Pk3IY8RutnzWFGTP7QX38i6JvIt12bWD0VB9VhHqruN8iKFnWaHBIUNVHAACgYKAScSARQSFQHGX2Mi253rzYqGf9M_QCuNsrYpAxoVAUF8yKpEvK4jR5ghWY-lkJpZAMGE0076
.youtube.com\tTRUE\t/\tTRUE\t1830717152\tLOGIN_INFO\tAFmmF2swRQIhAOPwJeSjNhKt5S2dja6EWs5BDAN9rI0f56dNE4AAGWwuAiALkHjW-OFucu5SIb23T8Z7ocVo7WFtE9XGW09LgNygsA:QUQ3MjNmd25WS09kUGNiRGpjTlJLNDZlTThnbUNFOFM5TXdTSEk0ZktiTkcxeGFyRlZZaWZoT0t2UnpDV0ZLQjV6cUV6TmN1ekpUWkNiZURPcjhsRC1sbU5QaHNSWHRWT3BtaGEtdTk5d0FhQ0s0cU5ZbHVWOUpmdnl4VmxOSWtlbU9wOV9zbW53WXNvRGl1ZHVLWTR1Uy1ianVyRG5DbldB
.youtube.com\tTRUE\t/\tTRUE\t1827861344\t__Secure-1PSIDTS\tsidts-CjYBnJZzak9ASLEMz6TNxvEwknMeyKqmtMA5ByNAscIdO30mr78vswdq0CsSpAmNM8XoIc2u2RcQAA
.youtube.com\tTRUE\t/\tTRUE\t1796325944\t__Secure-1PSIDRTS\tsidts-CjYBnJZzak9ASLEMz6TNxvEwknMeyKqmtMA5ByNAscIdO30mr78vswdq0CsSpAmNM8XoIc2u2RcQAA
.youtube.com\tTRUE\t/\tTRUE\t1827861344\t__Secure-3PSIDTS\tsidts-CjYBnJZzak9ASLEMz6TNxvEwknMeyKqmtMA5ByNAscIdO30mr78vswdq0CsSpAmNM8XoIc2u2RcQAA
.youtube.com\tTRUE\t/\tTRUE\t1796325944\t__Secure-3PSIDRTS\tsidts-CjYBnJZzak9ASLEMz6TNxvEwknMeyKqmtMA5ByNAscIdO30mr78vswdq0CsSpAmNM8XoIc2u2RcQAA
.youtube.com\tTRUE\t/\tTRUE\t1830885350\tPREF\tf4=4000000&f6=40000000&tz=Europe.Kiev
.youtube.com\tTRUE\t/\tFALSE\t1827861353\tSIDCC\tAPD_SKGKmRGmw4wiNERRW4jgySlWJGZMA1JPsprwOWwvxANzViLw5Hsg5lPcUgJyuQ2-T56zxg
.youtube.com\tTRUE\t/\tTRUE\t1827861353\t__Secure-1PSIDCC\tAPD_SKE4_12vEtUQYphWAFfYorN6pliUhZ4e9xOsB9xVpGRwPvTXuiqBD5u0kQVySKaCeIvX
.youtube.com\tTRUE\t/\tTRUE\t1827861353\t__Secure-3PSIDCC\tAPD_SKGVgBZByAY5r5JxDxBuqoX4Jcq0s5KVy0fl2XfYRJca6fQbxul8kZKlnT776SyXnYWI
.youtube.com\tTRUE\t/\tTRUE\t0\tYSC\tTuUv28xdy2M
.youtube.com\tTRUE\t/\tTRUE\t1811877347\tVISITOR_INFO1_LIVE\tw9eb0Ty0uH0
.youtube.com\tTRUE\t/\tTRUE\t1811877347\tVISITOR_PRIVACY_METADATA\tCgJVQRIEGgAgZA%3D%3D
.youtube.com\tTRUE\t/\tTRUE\t1811877345\t__Secure-YNID\tCtoBCAUSjAEBDB6PDEqAS0uX7olW9lzhqjnSJGHuKB9Bx2LNHs23S2zpPNagz38RbPY14WmRYOuZSrEJs94jhvAuypOj0jmVOBv9wr5zn3NfYjiVRa88AC8XaWKStqU0lH_ZOTMS9D9-iKoDQL8ygO2oAXJo_65aqRg_t9LWRSb86RHeiEM7cRLvWjB9n81e6_GY8CgFMkUBHFj1ahJ7Pq4wV2F0_VO2jAo2ET0LNY7Top9NTt80ELNCsbPY2n-xQyPnPlo7GfEHmxUEUQNQlcPWMvPjtqEpx8lNHwo
.youtube.com\tTRUE\t/\tTRUE\t1811877345\t__Secure-ROLLOUT_TOKEN\tCLDv9N3S8_WWmwEQ27rQsvm3mAMY8_7usvm3mAM%3D
"""

COOKIES_PATH = "/tmp/yt_cookies.txt"


def ensure_cookies_file() -> str | None:
    content = COOKIES_CONTENT.strip()
    if not content:
        return None
    try:
        with open(COOKIES_PATH, "w", encoding="utf-8", newline="\n") as f:
            f.write(content + "\n")
        return COOKIES_PATH
    except Exception:
        return None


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
    cookies_file = ensure_cookies_file()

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

    if cookies_file:
        base_cmd += ["--cookies", cookies_file]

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
