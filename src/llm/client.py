"""LLM client for Gemini: retries, disk cache, token logging, validation."""
import hashlib
import json
import logging
import time
from pathlib import Path
from typing import Literal

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, Field, TypeAdapter, ValidationError

log = logging.getLogger(__name__)


class Entity(BaseModel):
    text: str
    type: Literal["PER", "LOC", "ORG", "MISC"]


class CommentResult(BaseModel):
    n: int
    sentiment: Literal["positive", "negative", "neutral"]
    score: float = Field(ge=0, le=1)
    entities: list[Entity]


class LLMClient:
    """One client for all tasks (image and audio methods are added later)."""

    def __init__(self, api_key: str, model: str, cache_dir: str = ".cache") -> None:
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.cache = Path(cache_dir)
        self.cache.mkdir(exist_ok=True)
        self.invalid = 0

    def analyze_text(self, comments: list[str], prompt: str) -> list[CommentResult]:
        """Analyse one batch. Returns [] if the answers stay invalid."""
        numbered = [{"n": i, "comment": c} for i, c in enumerate(comments)]
        full = prompt + json.dumps(numbered, ensure_ascii=False)
        key = hashlib.sha256((self.model + full).encode()).hexdigest()
        path = self.cache / f"{key}.json"
        adapter = TypeAdapter(list[CommentResult])
        if path.exists():
            return adapter.validate_json(path.read_text(encoding="utf-8"))

        for attempt in range(1, 3):
            answer = self._call(full, list[CommentResult])
            try:
                results = adapter.validate_json(answer or "")
                if sorted(r.n for r in results) != list(range(len(comments))):
                    raise ValueError("some comments are missing or repeated")
            except (ValidationError, ValueError) as error:
                self.invalid += 1
                log.warning("Invalid response (try %d): %s", attempt, error)
                continue
            path.write_text(answer, encoding="utf-8")
            return results
        return []

    def _call(self, contents: str, schema: type) -> str:
        """Call the API, waiting and retrying on rate limits or server errors."""
        config = types.GenerateContentConfig(
            temperature=0, response_mime_type="application/json",
            response_schema=schema)
        for attempt in range(5):
            try:
                response = self.client.models.generate_content(
                    model=self.model, contents=contents, config=config)
                usage = response.usage_metadata
                log.info("Tokens: input=%s output=%s", usage.prompt_token_count,
                         usage.candidates_token_count)
                return response.text
            except errors.APIError as error:
                if error.code not in (429, 500, 503) or attempt == 4:
                    raise
                wait = 20 * (attempt + 1)
                log.warning("API error %s, retrying in %ss", error.code, wait)
                time.sleep(wait)
        return ""