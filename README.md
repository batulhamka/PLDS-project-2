# PLDS-project-2
**Status:** In Progress — Lebanese University, Programming Languages for Data Science (2026–2027)  
**Instructor:** Dr. Hussein Hazimeh  
**Track:** Project 2 — Single Multimodal LLM Pipeline  

A modular Python pipeline that scrapes public Arabic/Lebanese social media data via Apify and analyses three modalities—text, images, and speech—using a single multimodal LLM, structured JSON validation, OOP/dataclasses, and reproducible CLI outputs.

## Team

* **Batul Hamka**
* **Laya Majdalany**
* **Zahraa Hamieh**

*(All team members contribute code via Git and track progress in the shared Notion workspace.)*

## Pipeline Overview

### 1. Data Acquisition (Apify)
* Programmatic scraping using `apify-client`.
* Target minimums: 500+ comments (`data/comments.csv`), 10+ images with at least 3 distinct objects each (`data/images/`), and 5+ Arabic audio tracks of 30s–5min (`data/audio/`).
* Text cleaning (empty/duplicate rows, URLs, emoji-only comments, Arabic normalisation) and username anonymisation (`user_001`, ...).

### 2. Multimodal LLM Client (`src/llm/`)
* Implements an `LLMClient` class with `analyze_text()`, `analyze_image()`, and `transcribe_audio()`.
* Uses `temperature=0`, retries for rate limits and errors, disk caching for responses, and token/cost logging.
* Uses one task-specific prompt per modality requesting strict JSON (stored in `prompts/` and documented in the Notion model log).
* Validates every response (e.g., `pydantic`) and reports the number of invalid responses.

### 3. Text Analysis (Sentiment + NER)
* Batches several comments per request to classify sentiment (`positive` / `negative` / `neutral` with confidence scores) and extract Arabic Named Entities (`PER`, `LOC`, `ORG`).
* Saves results to `outputs/text_results.csv` using the same schema as Project 1.

### 4. Image Analysis (Objects + Python OOP)
* Extracts exactly 3 objects per image with 3 attributes in Python (`color`, `size`, `position`) alongside confidence and bounding box.
* Validates JSON responses and converts detections into subclasses of a `@dataclass` base class `DetectedObject` with `__repr__` and `to_dict()`.
* Exports `outputs/image_objects.json` and annotated images to `outputs/annotated/`.

### 5. Speech-to-Text (Verbatim Transcription)
* Requests verbatim Arabic transcriptions via the multimodal LLM and saves UTF-8 files (`outputs/transcripts/<track_id>.txt`).
* Logs metadata (`track_id`, `duration_s`, `detected_language`, `model_size`, `processing_time_s`) to `outputs/transcripts.csv`.

## Project Structure

```text
plds-arabic-media-pipeline/
├── README.md
├── requirements.txt
├── .env.example
├── run_pipeline.py
├── data/
│   ├── comments.csv
│   ├── images/
│   └── audio/
├── prompts/
├── src/
│   ├── scraping/
│   └── llm/
├── outputs/
│   ├── text_results.csv
│   ├── image_objects.json
│   ├── annotated/
│   ├── transcripts/
│   ├── tables/
│   └── figures/
└── report/
