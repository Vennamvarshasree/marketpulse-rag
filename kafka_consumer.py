"""
MarketPulse - Day 5, Part C: Kafka Consumer
Listens to the 'price-ticks' topic and reacts to each incoming tick in real time -
this is the piece that would eventually feed into anomaly detection (Day 6).

Run this in a SEPARATE cell from the producer - conceptually, in a real system,
producer and consumer are two entirely different programs running independently.
"""

import json
from kafka import KafkaConsumer

# Track the last seen price per ticker, to detect sudden jumps between ticks
last_price = {}


def create_consumer(timeout_ms=15000):
    """timeout_ms: how long to wait for new messages before giving up (demo convenience)."""
    return KafkaConsumer(
        "price-ticks",
        bootstrap_servers="localhost:9092",
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="earliest",  # read from the beginning of the topic
        consumer_timeout_ms=timeout_ms,
    )


def process_tick(tick: dict):
    """React to a single incoming price tick."""
    ticker = tick["ticker"]
    close = tick["close"]

    print(f"Received: {ticker} @ ${close:.2f} on {tick['date']} (volume {tick['volume']:,.0f})")

    if ticker in last_price:
        pct_change = ((close - last_price[ticker]) / last_price[ticker]) * 100
        if abs(pct_change) > 2:  # flag moves over 2% between ticks - simple threshold for now
            print(f"  >>> NOTABLE MOVE: {ticker} changed {pct_change:+.2f}% since last tick")

    last_price[ticker] = close


def main():
    print("Consumer starting, listening on 'price-ticks'...\n")
    consumer = create_consumer()

    tick_count = 0
    for message in consumer:
        process_tick(message.value)
        tick_count += 1

    print(f"\nNo new messages for a while - stopping. Processed {tick_count} ticks total.")


if __name__ == "__main__":
    main()
