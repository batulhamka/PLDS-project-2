"""Step 1: scrape Instagram comments with Apify and anonymise the usernames.

Run from the project root:  python src/scraping/comments_scraper.py
"""
import logging
import os
import re
from pathlib import Path

import pandas as pd
from apify_client import ApifyClient
from dotenv import load_dotenv

ACTOR_ID = "laptime/instagram-comments-scraper"
log = logging.getLogger(__name__)


class CommentScraper:
    """Downloads the comments of a list of Instagram posts."""

    def __init__(self, token: str) -> None:
        self.client = ApifyClient(token)

    def scrape(self, urls: list[str], per_post: int) -> pd.DataFrame:
        """Run the Apify actor and return one row per comment."""
        run = self.client.actor(ACTOR_ID).call(
            run_input={"directUrls": urls, "resultsLimit": per_post})
        # apify-client returns a dict (old versions) or an object (new versions)
        dataset_id = (run["defaultDatasetId"] if isinstance(run, dict)
                      else run.default_dataset_id)
        items = list(self.client.dataset(dataset_id).iterate_items())
        return self.to_table(items)

    @staticmethod
    def to_table(items: list[dict]) -> pd.DataFrame:
        """Keep the needed columns and replace usernames by user_001, ..."""
        users: dict[str, str] = {}
        rows = []
        for item in items:
            if not item.get("id"):  # skips error messages from the actor
                continue
            name = item.get("ownerUsername", "")
            users.setdefault(name, f"user_{len(users) + 1:03d}")
            match = re.search(r"/(?:p|reel)/([^/?]+)", item.get("postUrl", ""))
            rows.append({
                "comment_id": str(item["id"]),
                "post_id": match.group(1) if match else "",
                "user": users[name],
                "date": item.get("timestamp"),
                "likes": item.get("likesCount"),
                # hide @mentions too, they are usernames
                "text": re.sub(r"@[\w.]+", "@user", item.get("text") or ""),
            })
        return pd.DataFrame(rows)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    load_dotenv()
    token = os.getenv("APIFY_TOKEN")
    if not token:
        raise SystemExit("APIFY_TOKEN is missing from your .env file")

    lines = Path("data/post_urls.txt").read_text(encoding="utf-8").splitlines()
    urls = [u.strip() for u in lines if u.strip().startswith("http")]
    if not urls:
        raise SystemExit("Add your post links to data/post_urls.txt")

    df = CommentScraper(token).scrape(urls, per_post=int(os.getenv("PER_POST", "80")))
    if df.empty:
        raise SystemExit("No comments returned: check the links and the run in Apify")
    Path("data").mkdir(exist_ok=True)
    df.to_csv("data/comments_raw.csv", index=False, encoding="utf-8-sig")
    log.info("Saved %d comments from %d posts", len(df), df["post_id"].nunique())


if __name__ == "__main__":
    main()