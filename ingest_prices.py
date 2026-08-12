"""
MarketPulse - Day 1: Price Data Ingestion
Pulls historical + current price data for target tickers using yFinance (free, no API key).
"""

import yfinance as yf
import pandas as pd
import json
import os

DATA_DIR = "data"
TICKERS = ["NVDA", "TSLA", "AAPL"]


def get_price_data(ticker: str, period: str = "1mo"):
    """Fetch historical price history + company info for a ticker."""
    stock = yf.Ticker(ticker)
    hist = stock.history(period=period)
    info = stock.info
    return hist, info


def save_price_data(ticker: str, hist: pd.DataFrame, info: dict):
    os.makedirs(DATA_DIR, exist_ok=True)

    # Save price history as CSV
    hist_path = os.path.join(DATA_DIR, f"price_{ticker}.csv")
    hist.to_csv(hist_path)

    # Save relevant company info as JSON (info dict has 100+ fields, keep useful ones)
    keep_fields = [
        "shortName", "sector", "industry", "marketCap", "currentPrice",
        "previousClose", "fiftyTwoWeekHigh", "fiftyTwoWeekLow",
        "trailingPE", "forwardPE", "volume", "averageVolume",
        "longBusinessSummary"
    ]
    filtered_info = {k: info.get(k) for k in keep_fields if k in info}
    info_path = os.path.join(DATA_DIR, f"info_{ticker}.json")
    with open(info_path, "w") as f:
        json.dump(filtered_info, f, indent=2)

    return hist_path, info_path


def main():
    for ticker in TICKERS:
        print(f"Fetching price data for {ticker}...")
        try:
            hist, info = get_price_data(ticker)
            hist_path, info_path = save_price_data(ticker, hist, info)
            print(f"  Saved {len(hist)} rows -> {hist_path}")
            print(f"  Saved company info -> {info_path}")
        except Exception as e:
            print(f"  ERROR fetching {ticker}: {e}")
    print("\nDay 1 price ingestion complete.")


if __name__ == "__main__":
    main()
