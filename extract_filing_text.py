"""
MarketPulse - Day 2, Part A: Filing Text Extraction
Downloads the actual 10-K/10-Q documents (from the URLs saved on Day 1) and strips
HTML down to clean readable text.
"""

import requests
import json
import os
from bs4 import BeautifulSoup

DATA_DIR = "data"
HEADERS = {"User-Agent": "Varsha <your_email@example.com>"}  # same as Day 1 - SEC requires this

TICKERS = ["NVDA", "TSLA", "AAPL"]


def download_filing_html(url: str) -> str:
    """Download the raw HTML of a filing document."""
    r = requests.get(url, headers=HEADERS)
    r.raise_for_status()
    return r.text


def html_to_clean_text(html: str) -> str:
    """Strip HTML tags/scripts/styles down to plain readable text."""
    soup = BeautifulSoup(html, "lxml")

    # Remove elements that aren't real content
    for tag in soup(["script", "style", "table"]):
        tag.decompose()
        # Note: we drop <table> for now (financial tables are numeric, not great
        # for text-based RAG) - Day 2 focuses on narrative sections like Risk Factors.

    text = soup.get_text(separator="\n")

    # Collapse excessive blank lines
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    return "\n".join(lines)


def main():
    for ticker in TICKERS:
        filings_path = os.path.join(DATA_DIR, f"filings_{ticker}.json")
        if not os.path.exists(filings_path):
            print(f"No filings file found for {ticker}, skipping (run Day 1 first).")
            continue

        with open(filings_path) as f:
            filings = json.load(f)

        for filing in filings:
            print(f"Downloading {ticker} {filing['form']} ({filing['filingDate']})...")
            try:
                html = download_filing_html(filing["documentUrl"])
                clean_text = html_to_clean_text(html)

                out_name = f"filing_text_{ticker}_{filing['filingDate']}.txt"
                out_path = os.path.join(DATA_DIR, out_name)
                with open(out_path, "w") as fp:
                    fp.write(clean_text)

                print(f"  Saved {len(clean_text):,} characters -> {out_path}")
            except Exception as e:
                print(f"  ERROR downloading {ticker} filing: {e}")

    print("\nFiling text extraction complete. Next: chunk this text.")


if __name__ == "__main__":
    main()
