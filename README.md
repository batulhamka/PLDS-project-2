# PLDS Project 2 – Single Multimodal LLM Pipeline

## Project Overview

This project explores the use of a multimodal Large Language Model (LLM) to analyse social media content related to Arab-Lebanese singers.

The project focuses on three tasks:

1. **Text analysis:** Sentiment analysis and Named Entity Recognition (NER) on social media comments.
2. **Image analysis:** Object identification and extraction of object attributes from images.
3. **Audio analysis:** Speech-to-text transcription of audio tracks.

Google Gemini is used as the model for the three analysis tasks.

## Technologies

- Python
- Google Gemini API
- Pydantic
- Pandas
- Matplotlib
- Pillow
- Apify
- yt-dlp
- Requests
- python-dotenv

## Project Structure

```text
PLDS-project-2/
│
├── data/
│   ├── comments.csv
│   ├── comments_raw.csv
│   ├── images/
│   └── audio/
│
├── outputs/
│   ├── annotated/
│   ├── figures/
│   ├── tables/
│   ├── transcripts/
│   ├── image_objects.json
│   ├── text_results.csv
│   └── llm_usage.jsonl
│
├── prompts/
│   ├── text_analysis.txt
│   ├── vision.txt
│   └── speech.txt
│
├── src/
│   ├── llm/
│   ├── scraping/
│   ├── speech/
│   ├── text/
│   └── vision/
│
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
└── run_pipeline.py
```

## Installation

Clone the repository:

```bash
git clone https://github.com/batulhamka/PLDS-project-2.git
cd PLDS-project-2
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the root directory of the project.

Add the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
APIFY_TOKEN=your_apify_token
```

Replace the example values with your own credentials.

**Security note:** Do not commit or publish your `.env` file or API keys. The repository includes `.env.example` as a configuration template.

## Running the Pipeline

From the project root directory, run:

```bash
python run_pipeline.py
```

The main script executes the three analysis stages sequentially:

1. Text analysis of the collected comments.
2. Image analysis of the collected images.
3. Audio transcription of the collected audio tracks.

Each stage uses its corresponding prompt stored in the `prompts/` directory.

## Inputs and Outputs

| Task | Input | Main outputs |
|---|---|---|
| Text analysis | `data/comments.csv` | `outputs/text_results.csv` and analysis figures |
| Image analysis | `data/images/` | `outputs/image_objects.json` and annotated images |
| Audio transcription | `data/audio/` | Transcripts and usage logs |

## Prompts

The task-specific prompts are stored in:

- `prompts/text_analysis.txt`
- `prompts/vision.txt`
- `prompts/speech.txt`

## Data Collection

The `src/scraping/` directory contains scripts used for collecting and preparing comments, images, and audio data. Data collection is separate from the main analysis pipeline.

The analysis pipeline uses the datasets stored in the `data/` directory. Running the pipeline does not require collecting the data again if the required input files are already present.

## Repository

GitHub repository:  
https://github.com/batulhamka/PLDS-project-2