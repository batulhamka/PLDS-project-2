"""Speech-to-text with Gemini: retries, disk cache, usage log and validation."""
import csv
import hashlib
import json
import logging
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from src.scraping.download_audio import AUDIO_DIR, duration_of

PROMPT_FILE = Path("prompts/speech.txt")
OUT_DIR = Path("outputs/transcripts")
CACHE_DIR = Path("outputs/cache/speech")
USAGE_LOG = Path("outputs/llm_usage.jsonl")


class Transcript(BaseModel):
    """Expected JSON answer from the model."""
    detected_language: str
    transcript: str


class SpeechTranscriber:
    """Transcribe WAV files with one Gemini model."""

    def __init__(self, model: str, max_retries: int = 5) -> None:
        self.client = genai.Client()  # reads GEMINI_API_KEY
        self.model = model
        self.max_retries = max_retries
        self.invalid = 0
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    def transcribe_audio(self, path: Path) -> dict:
        """Return transcript, language and processing time for one file."""
        audio = path.read_bytes()
        prompt = PROMPT_FILE.read_text(encoding="utf-8")
        key = hashlib.sha256(audio + prompt.encode() + self.model.encode()).hexdigest()
        cache = CACHE_DIR / f"{key}.json"
        if cache.exists():
            return json.loads(cache.read_text(encoding="utf-8"))
        for attempt in range(1, self.max_retries + 1):
            try:
                start = time.perf_counter()
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=[prompt, types.Part.from_bytes(data=audio, mime_type="audio/wav")],
                    config=types.GenerateContentConfig(
                        temperature=0,
                        response_mime_type="application/json",
                        response_schema=Transcript))
                elapsed = time.perf_counter() - start
                self._log_usage(path, response)
                result = Transcript.model_validate_json(response.text or "").model_dump()
                result["processing_time_s"] = round(elapsed, 2)
                cache.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
                return result
            except ValidationError:
                self.invalid += 1
                logging.warning("Invalid JSON for %s (attempt %d)", path.name, attempt)
            except errors.APIError as exc:
                if exc.code not in (429, 500, 503, 504):
                    raise
                logging.warning("API error %s, waiting before retry", exc.code)
                time.sleep(2 ** attempt * 5)
        raise RuntimeError(f"Could not transcribe {path.name}")

    def _log_usage(self, path: Path, response) -> None:
        usage = response.usage_metadata
        record = {"task": "speech", "file": path.name, "model": self.model,
                  "input_tokens": usage.prompt_token_count,
                  "output_tokens": usage.candidates_token_count,
                  "total_tokens": usage.total_token_count}
        with USAGE_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")


def main() -> None:
    """Transcribe all tracks and write the .txt files and transcripts.csv."""
    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stt = SpeechTranscriber(os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"))
    rows, failed = [], 0
    for path in sorted(AUDIO_DIR.glob("*.wav")):
        try:
            result = stt.transcribe_audio(path)
        except Exception as exc:
            failed += 1
            logging.error("%s failed: %s", path.name, exc)
            continue
        (OUT_DIR / f"{path.stem}.txt").write_text(result["transcript"], encoding="utf-8")
        rows.append({"track_id": path.stem, "duration_s": round(duration_of(path), 1),
                     "detected_language": result["detected_language"], "model_size": stt.model,
                     "processing_time_s": result["processing_time_s"]})
        logging.info("Done %s", path.stem)
    with (OUT_DIR / "transcripts.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["track_id", "duration_s", "detected_language",
                                               "model_size", "processing_time_s"])
        writer.writeheader()
        writer.writerows(rows)
    logging.info("OK: %d, failed: %d, invalid responses: %d", len(rows), failed, stt.invalid)


if __name__ == "__main__":
    main()
