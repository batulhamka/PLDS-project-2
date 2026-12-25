"""Step 2: clean the comments.

Run from the project root:  python src/scraping/clean_comments.py
"""
import logging
import re

import pandas as pd

log = logging.getLogger(__name__)


class CommentCleaner:
    """Removes useless comments and normalises Arabic text."""

    @staticmethod
    def clean_text(text: str) -> str:
        # phone numbers
        text = re.sub(r"\+?\d[\d \-]{7,}\d", " ", text)
        text = re.sub(r"https?://\S+|www\.\S+", " ", text)       # URLs
        """Remove URLs and diacritics, normalise Arabic letters and spaces."""
        text = re.sub(r"https?://\S+|www\.\S+", " ", text)       # URLs
        text = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", text)  # diacritics, tatweel
        text = re.sub(r"[أإآ]", "ا", text).replace("ى", "ي")     # unify letters
        text = re.sub(r"(.)\1{3,}", r"\1\1", text)               # حلوووووو -> حلوو
        return re.sub(r"\s+", " ", text).strip()

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """Return the cleaned comments without empty or duplicate rows."""
        df = df.copy()
        df["text"] = df["text"].fillna("").astype(str).map(self.clean_text)
        # keep only comments with at least one real letter (Arabic or Latin),
        # ignoring the @user placeholder: removes empty and emoji-only comments
        has_letters = df["text"].str.replace("@user", "").map(
            lambda t: any(c.isalpha() for c in t))
        df = df[has_letters]
        df = df.drop_duplicates(subset="comment_id")
        return df.drop_duplicates(subset="text").reset_index(drop=True)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    raw = pd.read_csv("data/comments_raw.csv", dtype={"comment_id": str})
    clean = CommentCleaner().clean(raw)
    clean.to_csv("data/comments.csv", index=False, encoding="utf-8-sig")
    log.info("Kept %d of %d comments", len(clean), len(raw))
    if len(clean) < 500:
        log.warning("Need %d more comments: add more posts", 500 - len(clean))


if __name__ == "__main__":
    main()