# PLDS Project 2 - Single Multimodal LLM Pipeline

## Project Overview

This project uses a single multimodal Large Language Model (LLM) pipeline to analyse Arabic/Lebanese singers social media content through three tasks:

1. **Text analysis:** Sentiment analysis and Named Entity Recognition (NER) on comments.
2. **Image analysis:** Object detection and object attribute extraction.
3. **Audio analysis:** Speech-to-text transcription of audio tracks.

## Project Structure

```text
PLDS-project-2/
├── data/
│   ├── comments.csv
│   ├── comments_raw.csv
│   ├── images/
│   └── audio/
├── outputs/
│   ├── annotated/
│   ├── figures/
│   ├── tables/
│   ├── transcripts/
│   ├── image_objects.json
│   ├── text_results.csv
│   └── llm_usage.jsonl
├── prompts/
│   ├── text_analysis.txt
│   ├── vision.txt
│   └── speech.txt
├── src/
│   ├── llm/
│   ├── scraping/
│   ├── speech/
│   ├── text/
│   └── vision/
├── README.md
└── requirements.txt
```

## Technologies

- Python
- Google Gemini API
- Pydantic
- Pandas
- Matplotlib
- Pillow
- Apify

## Installation

Install the required packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=your_model_name
APIFY_TOKEN=your_apify_token
```

Never commit `.env` or API keys to GitHub.

## 1. Text Analysis

The text pipeline performs sentiment analysis and Named Entity Recognition (NER) on the collected comments.

Input:
- `data/comments.csv`

Prompt:
- `prompts/text_analysis.txt`

Run a small test:

```bash
python src/text/analyze_comments.py --limit 20
```

Run the full analysis:

```bash
python src/text/analyze_comments.py
```

Outputs:
- `outputs/text_results.csv`
- `outputs/figures/sentiment.png`
- `outputs/tables/top_entities.csv`

## 2. Image Analysis

The vision pipeline analyses images and extracts detected objects and their attributes, including color, size, and position.

Input:
- `data/images/`

Prompt:
- `prompts/vision.txt`

Run:

```bash
python -m src.vision.analyse_images
```

Outputs:
- `outputs/image_objects.json`
- `outputs/annotated/`

## 3. Audio Transcription

The audio pipeline transcribes WAV files using Gemini.

Input:
- `data/audio/`

Prompt:
- `prompts/speech.txt`

Run:

```bash
python -m src.speech.transcriber
```

Outputs:
- `outputs/transcripts/`
- `outputs/transcripts/transcripts.csv`
- `outputs/llm_usage.jsonl`

The transcription component includes retries, response validation, and disk caching.

## Environment Variables

The project uses the following environment variables:

- `GEMINI_API_KEY`: Gemini API key.
- `GEMINI_MODEL`: Gemini model name.
- `APIFY_TOKEN`: Apify API token for data collection.

Store credentials in `.env`, and do not upload them to GitHub.

## AI Assistance

AI tools were used to assist with parts of the development process. Their use and contributions are documented in the project materials.
## Data Collection

### 1. Collect Instagram Comments

Add Instagram post or Reel URLs to `data/post_urls.txt`, one URL per line.

Run:

```bash
python src/scraping/comments_scraper.py
python src/scraping/clean_comments.py
```

The scripts save the raw comments to `data/comments_raw.csv` and cleaned comments to `data/comments.csv`.

### 2. Collect Images

Run:

```bash
python src/scraping/image_scraper.py
```

The script collects images from the Instagram profile configured in the script and saves them in `data/images/`. Image information is saved in `data/images_metadata.csv`.

### 3. Collect Audio

Add the Instagram usernames or profile inputs expected by the scraper to `data/reel_links.txt`, one per line.

Run:

```bash
python -m src.scraping.from_links
python -m src.scraping.download_audio
```

The first script creates `data/video_urls.txt`. The second downloads eligible audio and saves WAV files in `data/audio/`.

**Note:** The scraping scripts require a valid `APIFY_TOKEN` in your `.env` file.