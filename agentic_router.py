"""
MarketPulse - Day 4: Agentic Query Routing
Adds a decision-making step BEFORE retrieval: classify the question, then fetch only
the relevant data sources (price stats, text retrieval, or both).

This is what makes the system "agentic" rather than a fixed retrieve-then-generate
pipeline - it reasons about what it needs before acting.
"""

import os
import json
import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb
from groq import Groq

DATA_DIR = "data"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
LLM_MODEL = "llama-3.3-70b-versatile"
TOP_K = 5

TICKERS = ["NVDA", "TSLA", "AAPL"]


# ---------- Step 1: Classify the question ----------

def classify_question(query: str, client: Groq) -> dict:
    """Ask the LLM what kind of data this question needs. Returns a small JSON decision."""
    classification_prompt = f"""Classify this financial question. Respond with ONLY a JSON object, no other text.

Question: "{query}"

Determine:
1. Which ticker(s) it's about (from: NVDA, TSLA, AAPL) - use [] if none/unclear
2. Whether it needs PRICE data (numeric stock price/volume trends)
3. Whether it needs TEXT data (filings or news - for reasons, risks, events)

Respond in this exact JSON format:
{{"tickers": ["NVDA"], "needs_price": true, "needs_text": true}}"""

    response = client.chat.completions.create(
        model=LLM_MODEL,
        max_tokens=150,
        messages=[{"role": "user", "content": classification_prompt}],
    )

    raw = response.choices[0].message.content.strip()
    # Strip markdown code fences if the model adds them
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: if classification fails, just fetch everything for safety
        return {"tickers": TICKERS, "needs_price": True, "needs_text": True}


# ---------- Step 2a: Fetch price data (if needed) ----------

def get_price_summary(ticker: str) -> str:
    """Compute simple stats from the Day 1 price CSV - this is the 'numeric' data source."""
    path = os.path.join(DATA_DIR, f"price_{ticker}.csv")
    if not os.path.exists(path):
        return f"No price data available for {ticker}."

    df = pd.read_csv(path)
    if df.empty:
        return f"No price data available for {ticker}."

    latest = df.iloc[-1]
    first = df.iloc[0]
    pct_change = ((latest["Close"] - first["Close"]) / first["Close"]) * 100

    return (
        f"{ticker} price summary: "
        f"Latest close ${latest['Close']:.2f}, "
        f"period change {pct_change:+.2f}%, "
        f"latest volume {latest['Volume']:,.0f}."
    )


# ---------- Step 2b: Fetch text data (same as Day 2/3) ----------

def retrieve_text(query: str, embed_model, collection, top_k: int = TOP_K):
    query_embedding = embed_model.encode([query])[0].tolist()
    results = collection.query(query_embeddings=[query_embedding], n_results=top_k)

    chunks = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append({"text": doc, "metadata": meta})
    return chunks


# ---------- Step 3: Generate the final answer ----------

def build_prompt(query: str, price_summaries: list, text_chunks: list) -> str:
    context_parts = []

    if price_summaries:
        context_parts.append("=== Price Data ===\n" + "\n".join(price_summaries))

    if text_chunks:
        text_blocks = []
        for i, c in enumerate(text_chunks):
            label = f"[Source {i+1}: {c['metadata'].get('source')} - {c['metadata'].get('ticker')}]"
            text_blocks.append(f"{label}\n{c['text']}")
        context_parts.append("=== Filing/News Excerpts ===\n" + "\n\n".join(text_blocks))

    context = "\n\n".join(context_parts) if context_parts else "No relevant data found."

    return f"""You are a financial research assistant. Answer using ONLY the context below.
If the context doesn't contain enough information, say so explicitly.
Cite text sources using their [Source N] label when used.

Context:
{context}

Question: {query}

Answer:"""


# ---------- Orchestration: the "agent" ----------

def agentic_answer_data(query: str):
    """
    Same logic as agentic_answer(), but RETURNS the results instead of printing
    them - this is what the Streamlit dashboard calls, since a dashboard needs
    the data to display, not console output.
    """
    client = Groq()

    decision = classify_question(query, client)

    price_summaries = []
    if decision.get("needs_price"):
        for ticker in decision.get("tickers", []):
            price_summaries.append(get_price_summary(ticker))

    text_chunks = []
    if decision.get("needs_text"):
        embed_model = SentenceTransformer(EMBED_MODEL_NAME)
        chroma_client = chromadb.PersistentClient(path="chroma_db")
        collection = chroma_client.get_or_create_collection(name="marketpulse")
        text_chunks = retrieve_text(query, embed_model, collection)

    prompt = build_prompt(query, price_summaries, text_chunks)

    response = client.chat.completions.create(
        model=LLM_MODEL,
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )
    answer = response.choices[0].message.content

    return answer, price_summaries, text_chunks


def agentic_answer(query: str):
    """Console version - prints everything. Used when running this file directly."""
    print(f"Question: {query}")
    print("Deciding what data is needed...")

    answer, price_summaries, text_chunks = agentic_answer_data(query)

    print(f"Answer:\n{answer}\n")
    if price_summaries:
        print("--- Price data used ---")
        for p in price_summaries:
            print(f"  {p}")
    if text_chunks:
        print("--- Text sources used ---")
        for i, c in enumerate(text_chunks):
            meta = c["metadata"]
            print(f"  [Source {i+1}] {meta.get('source')} - {meta.get('ticker')}")


if __name__ == "__main__":
    # A price-only question - should skip text retrieval
    agentic_answer("How has NVDA's stock price moved recently?")
    print("\n" + "=" * 60 + "\n")

    # A text-only question - should skip price lookup
    agentic_answer("What are Tesla's main risk factors?")
    print("\n" + "=" * 60 + "\n")

    # A combined question - should use both
    agentic_answer("Has AAPL's price changed, and is there recent news explaining why?")
