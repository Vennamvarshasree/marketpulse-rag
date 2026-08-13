# MarketPulse — Real-Time Financial Intelligence RAG Agent

An agentic RAG system that answers natural-language questions about public companies
by combining live stock prices, SEC filings, and news — grounded in real retrieved
data, with source citations, not model guesswork.

**Example**: *"What are Tesla's main risk factors?"* → a cited, filing-grounded answer.
*"How has NVDA's price moved recently?"* → real computed price stats, no filings needed.
*"Has AAPL's price changed, and is there recent news explaining why?"* → both, combined.

## The problem this solves

Retail investors and junior analysts can't manually track filings, price action, and
news across multiple companies in real time. This system automates that first pass —
retrieving the right data for a given question and generating a grounded summary,
instead of a human manually cross-referencing three different sources.

## Architecture

Ingestion (yFinance, SEC EDGAR, NewsAPI) -> Processing (chunk + embed via MiniLM)
-> Retrieval (Chroma vector search) -> Agentic Router (decides: price / text / both)
-> Generation (Groq / Llama 3.3 70B) -> Streamlit Dashboard

Separately: Kafka streaming (simulated live ticks) -> Anomaly Detection (Isolation Forest)

## What makes this more than a basic RAG demo

- **Agentic, not fixed-pipeline**: the system classifies each question first and
  decides what data it actually needs — price-only questions skip vector search
  entirely; text-only questions skip price lookups. Verified via `evaluate.py`
  with 100% routing accuracy on a hand-labeled test set.
- **Multimodal**: combines structured numeric data (price/volume) with unstructured
  text (filings, news) in one reasoning pipeline, not just "chat with a PDF."
- **Streaming**: a Kafka producer/consumer pair simulates live price ticks arriving
  in real time, rather than only reading static files once.
- **ML-based anomaly detection**: uses an unsupervised Isolation Forest model to
  flag unusual price/volume behavior — no manually picked threshold.
- **Evaluated, not just demoed**: `evaluate.py` measures routing accuracy, retrieval
  accuracy, and latency on a test set, rather than relying on "it looked right when
  I tried it."

## Tech stack

| Layer | Tool |
|---|---|
| Price data | yFinance |
| Filings | SEC EDGAR API |
| News | NewsAPI |
| Streaming | Apache Kafka |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Vector store | ChromaDB |
| LLM | Groq (Llama 3.3 70B) |
| Anomaly detection | scikit-learn (Isolation Forest) |
| Dashboard | Streamlit |

## Project structure

```
marketpulse/
├── ingest_prices.py         # Day 1: yFinance price data
├── ingest_filings.py        # Day 1: SEC EDGAR filing metadata
├── ingest_news.py           # Day 1: NewsAPI articles
├── extract_filing_text.py   # Day 2: download + clean filing HTML
├── build_vector_store.py    # Day 2: chunk, embed, store in Chroma
├── test_retrieval.py        # Day 2: retrieval sanity check
├── generate_answer.py       # Day 3: RAG generation with citations
├── agentic_router.py        # Day 4: query classification + routing
├── kafka_setup.py           # Day 5: Kafka broker setup
├── kafka_producer.py        # Day 5: simulated live price ticks
├── kafka_consumer.py        # Day 5: real-time tick processing
├── anomaly_detection.py     # Day 6: Isolation Forest anomaly detection
├── dashboard.py             # Day 6: Streamlit UI
├── evaluate.py              # Day 7: evaluation harness
├── data/                     # Ingested price/filing/news data
└── chroma_db/                # Vector store
```

## Setup

```bash
pip install streamlit pandas scikit-learn sentence-transformers chromadb groq yfinance requests beautifulsoup4 lxml python-dotenv
```

Set environment variable:
```bash
export GROQ_API_KEY=your_key_here   # free at console.groq.com
```

Run in order:
```bash
python ingest_prices.py
python ingest_filings.py
python ingest_news.py
python extract_filing_text.py
python build_vector_store.py
python evaluate.py          # optional: verify system accuracy
streamlit run dashboard.py  # launch the UI
```

For the streaming demo:
```bash
python kafka_setup.py       # starts Zookeeper + Kafka broker
python kafka_producer.py    # in one terminal
python kafka_consumer.py    # in a separate terminal
```

## Evaluation results

On a 5-question hand-labeled test set covering price-only, text-only, and combined
queries across three tickers:

- **Routing accuracy**: 100% (5/5) — correctly decided what data to fetch per question
- **Retrieval accuracy**: 100% (4/4 text-requiring cases) — found chunks from the
  correct ticker
- **Average latency**: 0.39s per question (routing + retrieval, excluding LLM
  generation time)

## Scope and design decisions

- **3 tickers (NVDA, TSLA, AAPL)**: scoped deliberately to keep the build fast and
  testable within the project timeline. Adding a new ticker is a data-ingestion
  change (add the symbol + its SEC CIK to the ingestion scripts, re-run the
  pipeline) — not an architecture change, since retrieval, routing, and generation
  are all ticker-agnostic.
- **US equities only**: filings come from SEC EDGAR, which only covers US-listed
  companies. Price and news sources are not US-limited, so extending to other
  markets would mean adding a new filings adapter, not redesigning the retrieval
  architecture.
- **Simulated streaming**: the Kafka producer replays historical price data rather
  than connecting to a live market feed, to keep the project free to run and
  reproducible — the pipeline itself doesn't distinguish between replayed and
  genuinely live data.
- **Groq/Llama instead of a paid API**: chosen to keep the project fully free to
  run and reproduce; the generation layer is provider-agnostic, so swapping in
  Claude or GPT is a small, contained change.

## Future improvements

- Expand the test set for more statistically meaningful evaluation numbers
- Add support for additional tickers and international filings sources
- Persist Kafka as a long-running service rather than a per-session demo
- Add authentication and rate limiting for a production-style deployment
