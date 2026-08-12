# MarketPulse — Day 1: Data Ingestion

Real-time financial intelligence RAG agent. Day 1 sets up ingestion from three live sources.

## Setup

```bash
pip install yfinance requests pandas python-dotenv
```

Create a `.env` file in this folder:
```
NEWS_API_KEY=your_key_from_newsapi.org
```

## Scripts

1. **`ingest_prices.py`** — Pulls price history + company info via yFinance. No API key needed.
2. **`ingest_filings.py`** — Pulls recent 10-K/10-Q filing metadata + document URLs via SEC EDGAR.
   No API key needed, but **edit the `HEADERS` User-Agent** to your real name/email — SEC requires
   this to identify traffic and will block generic requests.
3. **`ingest_news.py`** — Pulls recent news articles per ticker via NewsAPI. Needs a free key from
   newsapi.org (100 requests/day free tier).

## Run order

```bash
python ingest_prices.py
python ingest_filings.py
python ingest_news.py
```

## Output

All data lands in `data/`:
```
data/
  price_NVDA.csv       price_TSLA.csv       price_AAPL.csv
  info_NVDA.json       info_TSLA.json       info_AAPL.json
  filings_NVDA.json    filings_TSLA.json    filings_AAPL.json
  news_NVDA.json       news_TSLA.json       news_AAPL.json
```

## Next (Day 2)

- Download and parse the actual filing text from the `documentUrl` fields in `filings_*.json`
  (10-Ks are large HTML documents — will need section extraction, e.g. "Risk Factors").
- Chunk filing text + news articles into passages.
- Generate embeddings and load into a vector DB (Chroma).

## Note on tickers/CIKs

CIKs (SEC's permanent company identifiers) used here:
- NVDA: 0001045810
- TSLA: 0001318605
- AAPL: 0000320193

To add more tickers, look up their CIK at https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany
