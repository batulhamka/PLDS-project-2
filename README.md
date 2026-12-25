# Lebanese Singers on Instagram: Analysis with One LLM

Course project for Programming Languages for Data Science, Lebanese University
(2026–2027). Instructor: Dr. Hussein Hazimeh. Project 2: single multimodal LLM.

## Team

- Name:Batul hamka  role:Repository Lead & Text Modality (Comments Scraping&Cleaning)
- Name:laya majdalany  role:Audio Modality (Speech Data Scraping & Organisation 
- Name:Zahraa hamieh role:Visual  Modality (Image Data Scraping & Organisation)

## Status

| Part | State |
|---|---|
| Comment scraping and cleaning | Done |
| Sentiment and named entities | Done |
| Image analysis | Not started |
| Speech transcription | Not started |

## Data

Public comments from 9 Instagram posts about Lebanese singers, collected with
the Apify actor `laptime/instagram-comments-scraper`. 1,800 comments were
collected and 562 remained after cleaning. Usernames are anonymised.

## Setup

    pip install -r requirements.txt

Create a `.env` file (never commit it):

    APIFY_TOKEN=your_token
    GEMINI_API_KEY=your_key
    PER_POST=200

## Run

Run from the project folder. The first command calls Apify, costs credit and
replaces the raw data.

    python src/scraping/comments_scraper.py
    python src/scraping/clean_comments.py
    python src/text/analyze_comments.py

## Method

- Cleaning removes URLs, empty, duplicate and emoji-only comments, and
  normalises Arabic text.
- `gemini-3.5-flash-lite` (temperature 0) labels 25 comments per request.
  Responses are validated with pydantic and cached on disk.

## Outputs

- `outputs/text_results.csv`: sentiment, score and entities for each comment
- `outputs/figures/sentiment.png`: sentiment distribution
- `outputs/tables/top_entities.csv`: most frequent entities per type

## Limitations

- `sentiment_score` is the model's own estimate, not a measured probability.
- Sarcasm, and insults mixed with praise or hearts, can be labelled wrongly.

## AI assistance

The code and this README were prepared with help from Claude (Anthropic).
