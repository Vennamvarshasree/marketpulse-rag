"""
MarketPulse - Day 5, Part B: Kafka Producer
Simulates a live price feed by "replaying" your saved price history, one row
at a time with a short delay - as if new price ticks were arriving in real time.
"""

import pandas as pd
import json
import time
from kafka import KafkaProducer

TICKERS = ["NVDA", "TSLA", "AAPL"]
DELAY_SECONDS = 1  # time between simulated "ticks" - short for demo purposes


def create_producer():
    return KafkaProducer(
        bootstrap_servers="localhost:9092",
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )


def stream_price_ticks(producer, ticker: str, max_rows: int = 10):
    """Read the saved price CSV and publish each row as a simulated live tick."""
    path = f"data/price_{ticker}.csv"
    df = pd.read_csv(path)

    # Only stream the most recent N rows, to keep the demo quick
    df = df.tail(max_rows)

    for _, row in df.iterrows():
        tick = {
            "ticker": ticker,
            "date": str(row["Date"]),
            "close": float(row["Close"]),
            "volume": float(row["Volume"]),
        }
        producer.send("price-ticks", value=tick)
        print(f"Published: {tick}")
        time.sleep(DELAY_SECONDS)


def main():
    producer = create_producer()
    print("Producer connected. Streaming simulated price ticks...\n")

    for ticker in TICKERS:
        print(f"--- Streaming {ticker} ---")
        stream_price_ticks(producer, ticker)

    producer.flush()
    print("\nDone streaming. All ticks published to the 'price-ticks' topic.")


if __name__ == "__main__":
    main()
