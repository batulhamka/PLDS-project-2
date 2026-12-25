"""Image analysis, added on top of the team's LLMClient."""
import hashlib
import logging
from typing import Literal

from google.genai import types
from pydantic import BaseModel, Field, ValidationError

from src.llm.client import LLMClient

log = logging.getLogger(__name__)


class VisionObject(BaseModel):
    label: str
    confidence: float = Field(ge=0, le=1)
    box_2d: list[int] = Field(min_length=4, max_length=4)  # ymin, xmin, ymax, xmax (0-1000)
    color: str
    size: Literal["small", "medium", "large"]
    position: Literal["left", "center", "right"]


class ImageResult(BaseModel):
    objects: list[VisionObject] = Field(min_length=3, max_length=3)


class VisionLLMClient(LLMClient):
    """LLMClient plus analyze_image()."""

    def analyze_image(self, image: bytes, prompt: str) -> list[VisionObject]:
        """Analyse one JPEG image. Returns [] if the answers stay invalid."""
        key = hashlib.sha256((self.model + prompt).encode() + image).hexdigest()
        path = self.cache / f"{key}.json"
        if path.exists():
            return ImageResult.model_validate_json(path.read_text(encoding="utf-8")).objects

        contents = [types.Part.from_bytes(data=image, mime_type="image/jpeg"), prompt]
        for attempt in range(1, 3):
            answer = self._call(contents, ImageResult)
            try:
                result = ImageResult.model_validate_json(answer or "")
            except ValidationError as error:
                self.invalid += 1
                log.warning("Invalid response (try %d): %s", attempt, error)
                continue
            path.write_text(answer, encoding="utf-8")
            return result.objects
        return []