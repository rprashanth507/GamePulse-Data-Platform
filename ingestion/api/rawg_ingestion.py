
import os
import json
import time
import requests

from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("RAWG_API_KEY")

if not API_KEY:
    raise ValueError("RAWG_API_KEY is missing from .env")

BASE_URL = "https://api.rawg.io/api/games"

PAGE_SIZE = 40
MAX_GAMES = 2000
MIN_RATINGS_COUNT = 100

START_DATE = "1980-01-01"
END_DATE = "2017-12-31"


OUTPUT_FILE = (
    Path(__file__).parent / "output" / "rawg_games.jsonl"
)

def extract_games():

    session = requests.Session()

    params = {
        "key": API_KEY,
        "page_size": PAGE_SIZE,
        "ordering": "-rating",
        "dates": f"{START_DATE},{END_DATE}"
    }

    next_url = BASE_URL
    total_records = 0

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

        while next_url and total_records < MAX_GAMES:

            response = session.get(
                next_url,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

            games = data.get("results", [])

            for game in games:

                ratings_count = game.get("ratings_count", 0)

                if ratings_count < MIN_RATINGS_COUNT: # Extract only games with at least 100 ratings
                    continue

                file.write(
                    json.dumps(game) + "\n"
                )

                total_records += 1

                if total_records >= MAX_GAMES:
                    break

            print(f"Records extracted: {total_records}")

            next_url = data.get("next")

            # The next URL generally contains its pagination
            # parameters, so don't resend the original params.
            params = None

            if next_url:
                time.sleep(0.5)

    print(f"Extraction complete: {total_records} games")
    print(f"Output file: {OUTPUT_FILE}")

if __name__ == "__main__":
    extract_games()