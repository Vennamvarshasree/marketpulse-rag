"""
MarketPulse - Day 1: SEC Filings Ingestion
Pulls recent 10-K / 10-Q filing metadata + document text via SEC EDGAR (free, no API key,
but requires an identifiable User-Agent per SEC's fair-use policy).
"""

import requests
import json
import os
import time

DATA_DIR = "data"

# SEC requires a real identifying User-Agent (name + email). Replace before running.
HEADERS = {"User-Agent": "Varsha <your_email@example.com>"}

# CIKs (Central Index Key) - permanent SEC identifiers, zero-padded to 10 digits
TICKER_CIK = {
    "NVDA": "0001045810",
    "TSLA": "0001318605",
    "AAPL": "0000320193",
}


def get_filing_index(cik: str):
    """Get the full filing history JSON for a company."""
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    r = requests.get(url, headers=HEADERS)
    r.raise_for_status()
    return r.json()


def get_recent_filings(filing_index: dict, form_types=("10-K", "10-Q"), limit=3):
    """Extract the most recent filings of given form types from the index."""
    recent = filing_index["filings"]["recent"]
    results = []
    for i, form in enumerate(recent["form"]):
        if form in form_types:
            results.append({
                "form": form,
                "filingDate": recent["filingDate"][i],
                "accessionNumber": recent["accessionNumber"][i],
                "primaryDocument": recent["primaryDocument"][i],
                "reportDate": recent["reportDate"][i],
            })
        if len(results) >= limit:
            break
    return results


def build_document_url(cik: str, accession_number: str, primary_document: str):
    """Build the direct URL to a filing document."""
    acc_no_dashes = accession_number.replace("-", "")
    cik_int = str(int(cik))  # strip leading zeros for the Archives path
    return f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_no_dashes}/{primary_document}"


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    for ticker, cik in TICKER_CIK.items():
        print(f"Fetching filings for {ticker} (CIK {cik})...")
        try:
            index = get_filing_index(cik)
            filings = get_recent_filings(index)
            for f in filings:
                f["documentUrl"] = build_document_url(cik, f["accessionNumber"], f["primaryDocument"])

            out_path = os.path.join(DATA_DIR, f"filings_{ticker}.json")
            with open(out_path, "w") as fp:
                json.dump(filings, fp, indent=2)
            print(f"  Saved {len(filings)} filings -> {out_path}")

            time.sleep(0.3)  # be polite to SEC's rate limits (max ~10 req/sec)
        except Exception as e:
            print(f"  ERROR fetching {ticker}: {e}")

    print("\nDay 1 filings ingestion complete.")
    print("Next step (Day 2): download + parse the actual filing text from documentUrl fields.")


if __name__ == "__main__":
    main()
