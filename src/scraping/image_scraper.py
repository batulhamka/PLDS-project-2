"""Scrape public Instagram posts with Apify and download their images."""
import logging
import os
from pathlib import Path

import pandas as pd
import requests
from apify_client import ApifyClient
from dotenv import load_dotenv

ACTOR_ID = "apify/instagram-scraper"
PROFILE_URL = "https://www.instagram.com/nancyajram/"
POSTS_LIMIT = 40
MAX_IMAGES = 40
IMAGES_DIR = Path("data/images")
METADATA_FILE = Path("data/images_metadata.csv")


class ImageScraper:
    """Fetch posts from Apify and save their images locally."""

    def __init__(self, token: str) -> None:
        self.client = ApifyClient(token)

    def fetch_posts(self, url: str, limit: int) -> list[dict]:
        """Run the Apify actor and return the posts."""
        run = self.client.actor(ACTOR_ID).call(
            run_input={"directUrls": [url], "resultsType": "posts", "resultsLimit": limit}
        )
        # apify-client 2.x returns a dict, newer versions return an object
        dataset_id = run["defaultDatasetId"] if isinstance(run, dict) else run.default_dataset_id
        return list(self.client.dataset(dataset_id).iterate_items())

    def download_images(self, posts: list[dict], max_images: int) -> pd.DataFrame:
        """Download the images of photo and carousel posts."""
        IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        rows: list[dict] = []
        for post in posts:
            if post.get("type") == "Video":
                continue
            urls = post.get("images") or [post.get("displayUrl")]
            for url in filter(None, urls):
                if len(rows) >= max_images:
                    return pd.DataFrame(rows)
                name = f"img_{len(rows) + 1:03d}.jpg"
                try:
                    response = requests.get(url, timeout=30)
                    response.raise_for_status()
                except requests.RequestException as error:
                    logging.warning("Download failed for %s: %s", name, error)
                    continue
                (IMAGES_DIR / name).write_bytes(response.content)
                rows.append(
                    {"image_id": name, "post_id": post.get("id"), "date": post.get("timestamp")}
                )
                logging.info("Saved %s", name)
        return pd.DataFrame(rows)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    load_dotenv()
    token = os.getenv("APIFY_TOKEN")
    if not token:
        raise SystemExit("APIFY_TOKEN is missing from the .env file")

    scraper = ImageScraper(token)
    posts = scraper.fetch_posts(PROFILE_URL, POSTS_LIMIT)
    logging.info("Fetched %d posts", len(posts))
    metadata = scraper.download_images(posts, MAX_IMAGES)
    metadata.to_csv(METADATA_FILE, index=False, encoding="utf-8-sig")
    logging.info("Done: %d images", len(metadata))


if __name__ == "__main__":
    main()