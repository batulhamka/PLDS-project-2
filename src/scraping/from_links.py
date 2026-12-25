import os
from pathlib import Path

from apify_client import ApifyClient
from dotenv import load_dotenv

load_dotenv()
links = Path("data/reel_links.txt").read_text(encoding="utf-8-sig").split()
client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("apify/instagram-reel-scraper").call(
    run_input={"username": links, "resultsLimit": 1})
dataset_id = run["defaultDatasetId"] if isinstance(run, dict) else run.default_dataset_id

urls = []
for r in client.dataset(dataset_id).iterate_items():
    seconds = r.get("videoDuration") or 0
    ok = bool(r.get("videoUrl")) and 30 <= seconds <= 300
    print(f"{seconds:.0f}s", "OK" if ok else "SKIPPED", r.get("url"))
    if ok:
        urls.append(r.get("audioUrl") or r["videoUrl"])

Path("data/video_urls.txt").write_text("\n".join(urls), encoding="utf-8")
print("Saved", len(urls), "URLs")
