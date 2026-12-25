import os
from pathlib import Path

from apify_client import ApifyClient
from dotenv import load_dotenv

PAGES = ["https://www.instagram.com/nancyajram/"]  # Instagram usernames

load_dotenv()
client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("apify/instagram-reel-scraper").call(
    run_input={"username": PAGES, "resultsLimit": 40})

dataset_id = run["defaultDatasetId"] if isinstance(run, dict) else run.default_dataset_id
urls = [(i.get("audioUrl") or i["videoUrl"]) for i in client.dataset(dataset_id).iterate_items()
        if i.get("videoUrl") and 30 <= (i.get("videoDuration") or 0) <= 300]

Path("data").mkdir(exist_ok=True)
Path("data/video_urls.txt").write_text("\n".join(urls), encoding="utf-8")
print("Saved", len(urls), "URLs")
