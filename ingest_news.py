"""
MarketPulse - Day 1: News Ingestion
Pulls recent news headlines/articles per ticker via NewsAPI (free tier: 100 req/day).
Sign up at https://newsapi.org/register to get a free API key.
"""

import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()  # reads NEWS_API_KEY from a local .env file

DATA_DIR = "data"
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "PASTE_YOUR_KEY_HERE")

# Map tickers to search-friendly company names (better recall than raw ticker symbols)
TICKER_QUERY = {
    "NVDA": "NVIDIA",
    "TSLA": "Tesla",
    "AAPL": "Apple",
}


def get_news(query: str, page_size: int = 15):
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "apiKey": NEWS_API_KEY,
        "pageSize": page_size,
        "sortBy": "publishedAt",
        "language": "en",
    }
    r = requests.get(url, params=params)
    r.raise_for_status()
    data = r.json()
    return data.get("articles", [])


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    if NEWS_API_KEY == "PASTE_YOUR_KEY_HERE":
        print("Set NEWS_API_KEY in a .env file first (see newsapi.org/register).")
        return

    for ticker, query in TICKER_QUERY.items():
        print(f"Fetching news for {ticker} ({query})...")
        try:
            articles = get_news(query)
            # Keep only the fields useful for RAG chunking later
            trimmed = [
                {
                    "title": a["title"],
                    "description": a["description"],
                    "content": a["content"],
                    "source": a["source"]["name"],
                    "publishedAt": a["publishedAt"],
                    "url": a["url"],
                }
                for a in articles
            ]
            out_path = os.path.join(DATA_DIR, f"news_{ticker}.json")
            with open(out_path, "w") as f:
                json.dump(trimmed, f, indent=2)
            print(f"  Saved {len(trimmed)} articles -> {out_path}")
        except Exception as e:
            print(f"  ERROR fetching {ticker}: {e}")

    print("\nDay 1 news ingestion complete.")


if __name__ == "__main__":
    main()
