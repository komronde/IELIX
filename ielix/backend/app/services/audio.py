"""ffmpeg helpers: normalise browser recordings (webm/ogg/mp4) so Gemini can ingest them."""
import asyncio
import shutil


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


async def to_mp3(data: bytes, *, sample_rate: int = 16000, bitrate: str = "64k", timeout: float = 60.0) -> bytes:
    """Convert any ffmpeg-readable audio into mono MP3. Raises RuntimeError on failure."""
    if not ffmpeg_available():
        raise RuntimeError("ffmpeg is not installed")
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", "pipe:0", "-vn", "-ac", "1", "-ar", str(sample_rate), "-b:a", bitrate, "-f", "mp3", "pipe:1",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        out, err = await asyncio.wait_for(proc.communicate(data), timeout=timeout)
    except asyncio.TimeoutError as exc:
        proc.kill()
        raise RuntimeError("ffmpeg timed out") from exc
    if proc.returncode != 0 or not out:
        raise RuntimeError(f"ffmpeg failed: {err.decode(errors='ignore')[:300]}")
    return out
