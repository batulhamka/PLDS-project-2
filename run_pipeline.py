
"""
Main entry point for the Arab-Lebanese Singers multimodal pipeline.
"""

import logging
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SCRIPTS = [
    "src/text/analyze_comments.py",
    "src/vision/analyse_images.py",
    "src/speech/transcriber.py",
]


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )

    # Make the project root available for imports such as "from src..."
    env = os.environ.copy()
    existing_path = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = (
        str(ROOT) + os.pathsep + existing_path
        if existing_path
        else str(ROOT)
    )

    for script in SCRIPTS:
        script_path = ROOT / script

        if not script_path.exists():
            logging.error("Script not found: %s", script_path)
            sys.exit(1)

        logging.info("Running %s", script)

        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=ROOT,
            env=env,
            check=False,
        )

        if result.returncode != 0:
            logging.error("Pipeline stopped: %s failed.", script)
            sys.exit(result.returncode)

    logging.info("All pipeline stages completed successfully!")


if __name__ == "__main__":
    main()
