"""Download 5 audio tracks (30 s to 5 min) as 16 kHz mono WAV."""
import logging
import subprocess
import wave
from pathlib import Path

import yt_dlp

URLS = Path("data/video_urls.txt")
AUDIO_DIR = Path("data/audio")
TRACKS, MIN_S, MAX_S = 5, 30, 300


def duration_of(path: Path) -> float:
    """Return the length of a WAV file in seconds."""
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def download(url: str, target: Path) -> bool:
    """Download one URL and convert it. Return False if it is not usable."""
    raw_template = str(target.with_suffix("")) + "_raw.%(ext)s"
    opts = {"format": "bestaudio/best", "outtmpl": raw_template, "noplaylist": True, "quiet": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
        length = info.get("duration") or 0
        if info.get("is_live") or (length and not MIN_S <= length <= MAX_S):
            logging.info("Skipped (%ss): %s", length, url)
            return False
        info = ydl.extract_info(url, download=True)
        raw = Path(ydl.prepare_filename(info))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-vn",
                    "-ac", "1", "-ar", "16000", "-t", str(MAX_S), str(target)], check=True)
    raw.unlink()
    if duration_of(target) < MIN_S:
        target.unlink()
        return False
    return True


def main() -> None:
    """Fill data/audio with track_001.wav ... track_005.wav."""
    logging.basicConfig(level=logging.INFO)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    done_file = AUDIO_DIR / "sources.csv"
    rows = done_file.read_text(encoding="utf-8").splitlines() if done_file.exists() else ["track_id,url"]
    seen = {r.split(",", 1)[1] for r in rows[1:]}
    for url in URLS.read_text(encoding="utf-8").split():
        if len(rows) - 1 >= TRACKS:
            break
        if url in seen:
            continue
        track_id = f"track_{len(rows):03d}"
        try:
            if download(url, AUDIO_DIR / f"{track_id}.wav"):
                rows.append(f"{track_id},{url}")
                done_file.write_text("\n".join(rows), encoding="utf-8")
                logging.info("Saved %s", track_id)
        except Exception as exc:  # one bad video must not stop the run
            logging.warning("Failed %s: %s", url, exc)
    logging.info("%d/%d tracks ready", len(rows) - 1, TRACKS)


if __name__ == "__main__":
    main()
