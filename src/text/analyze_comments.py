"""Task 2.1: sentiment and named entities of the comments with one LLM.

Run from the project root:
    python src/text/analyze_comments.py --limit 20   (test)
    python src/text/analyze_comments.py              (all comments)
"""
import argparse
import json
import logging
import os
import sys
import time
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv

sys.path.append(str(Path(__file__).resolve().parents[1]))
from llm.client import LLMClient  # noqa: E402

BATCH_SIZE = 25
log = logging.getLogger(__name__)


class TextAnalyzer:
    """Sends comments to the LLM in batches and builds the result table."""

    def __init__(self, llm: LLMClient, prompt: str) -> None:
        self.llm = llm
        self.prompt = prompt

    def analyze(self, df: pd.DataFrame) -> pd.DataFrame:
        rows = []
        for start in range(0, len(df), BATCH_SIZE):
            batch = df.iloc[start:start + BATCH_SIZE]
            texts = [t[:500] for t in batch["text"].astype(str)]  # truncate long ones
            for r in self.llm.analyze_text(texts, self.prompt):
                row = batch.iloc[r.n]
                rows.append({
                    "comment_id": row["comment_id"], "text": row["text"],
                    "sentiment": r.sentiment, "sentiment_score": r.score,
                    "entities": json.dumps([e.model_dump() for e in r.entities],
                                           ensure_ascii=False)})
            log.info("Done %d/%d", start + len(batch), len(df))
            time.sleep(5)  # stay under the free rate limit
        return pd.DataFrame(rows)


def report(result: pd.DataFrame) -> None:
    """Save the sentiment chart and the 10 most frequent entities per type."""
    Path("outputs/figures").mkdir(parents=True, exist_ok=True)
    Path("outputs/tables").mkdir(parents=True, exist_ok=True)
    result["sentiment"].value_counts().plot(kind="bar", rot=0)
    plt.title("Sentiment distribution")
    plt.ylabel("Number of comments")
    plt.tight_layout()
    plt.savefig("outputs/figures/sentiment.png")

    counts = Counter((e["type"], e["text"])
                     for cell in result["entities"] for e in json.loads(cell))
    table = pd.DataFrame(
        [(kind, text, n) for (kind, text), n in counts.most_common()],
        columns=["type", "entity", "count"])
    top = table.groupby("type").head(10).sort_values(
        ["type", "count"], ascending=[True, False])
    top.to_csv("outputs/tables/top_entities.csv", index=False, encoding="utf-8-sig")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="analyse only the first N comments")
    args = parser.parse_args()

    load_dotenv()
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is missing from your .env file")
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    df = pd.read_csv("data/comments.csv", dtype={"comment_id": str})
    if args.limit:
        df = df.head(args.limit)
    llm = LLMClient(key, model)
    prompt = Path("prompts/text_analysis.txt").read_text(encoding="utf-8")
    result = TextAnalyzer(llm, prompt).analyze(df)
    if result.empty:
        raise SystemExit("No valid results")

    Path("outputs").mkdir(exist_ok=True)
    result.to_csv("outputs/text_results.csv", index=False, encoding="utf-8-sig")
    report(result)
    log.info("Model %s: %d/%d comments analysed, %d invalid responses",
             model, len(result), len(df), llm.invalid)


if __name__ == "__main__":
    main()