"""Run the vision prompt on every image and save objects and annotated copies.

Usage (from the project root): python -m src.vision.analyse_images
"""
import io
import json
import logging
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from dotenv import load_dotenv
from PIL import Image, ImageDraw,ImageFont, ImageOps

from src.llm.vision_client import VisionLLMClient, VisionObject

log = logging.getLogger(__name__)

IMAGES_DIR = Path("data/images")
PROMPT_FILE = Path("prompts/vision.txt")
OUTPUT_FILE = Path("outputs/image_objects.json")
ANNOTATED_DIR = Path("outputs/annotated")


@dataclass
class DetectedObject:
    """One detected object; bbox is (x1, y1, x2, y2) in pixels."""

    label: str
    confidence: float
    bbox: tuple
    color: str
    size: str
    position: str

    def to_dict(self) -> dict:
        return asdict(self)


_CLASSES: dict[str, type] = {}


def make_class(label: str) -> type:
    """Create (once) a subclass per label, e.g. 'traffic light' -> TrafficLight."""
    name = "".join(w.capitalize() for w in re.findall(r"[A-Za-z0-9]+", label)) or "Unknown"
    if name not in _CLASSES:
        _CLASSES[name] = type(name, (DetectedObject,), {})
    return _CLASSES[name]


def to_object(item: VisionObject, width: int, height: int) -> DetectedObject:
    """Convert the 0-1000 box of the model to pixels and build the instance."""
    ymin, xmin, ymax, xmax = (min(max(v, 0), 1000) for v in item.box_2d)
    x1, x2 = sorted((round(xmin * width / 1000), round(xmax * width / 1000)))
    y1, y2 = sorted((round(ymin * height / 1000), round(ymax * height / 1000)))
    return make_class(item.label)(item.label, item.confidence, (x1, y1, x2, y2),
                                  item.color, item.size, item.position)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    load_dotenv()
    client = VisionLLMClient(os.environ["GEMINI_API_KEY"], os.environ["GEMINI_MODEL"])
    prompt = PROMPT_FILE.read_text(encoding="utf-8")
    ANNOTATED_DIR.mkdir(parents=True, exist_ok=True)

    results, failed = [], []
    paths = sorted(p for p in IMAGES_DIR.iterdir()
                   if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    for path in paths:
        log.info("Analysing %s", path.name)
        image = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=95)
        found = client.analyze_image(buffer.getvalue(), prompt)
        if not found:
            failed.append(path.name)
            continue

        objects = [to_object(item, *image.size) for item in found]
        results.append({"image_id": path.stem, "file": path.name,
                        "objects": [o.to_dict() for o in objects]})
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default(size=image.width // 40)
        for obj in objects:
            draw.rectangle(obj.bbox, outline="red", width=4)
            draw.text((obj.bbox[0] + 6, obj.bbox[1] + 6), type(obj).__name__,
                      fill="yellow",font=font)
        image.save(ANNOTATED_DIR / f"{path.stem}.jpg")

    OUTPUT_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2),
                           encoding="utf-8")
    log.info("Done: %d images, failed: %s, invalid responses: %d",
             len(results), failed, client.invalid)


if __name__ == "__main__":
    main()