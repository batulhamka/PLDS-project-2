"""One LLM client for the project tasks."""
import os
from pathlib import Path

from dotenv import load_dotenv

from src.speech.transcriber import SpeechTranscriber


class LLMClient:
    """Single entry point for the multimodal model."""

    def __init__(self, model: str | None = None) -> None:
        load_dotenv()
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        self.speech = SpeechTranscriber(self.model)

    def transcribe_audio(self, path: str) -> dict:
        """Return transcript, detected language and processing time."""
        return self.speech.transcribe_audio(Path(path))
