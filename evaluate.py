"""
MarketPulse - Day 7: Evaluation Harness
Measures how well the system actually performs, instead of relying on "it looked
right when I tried it". Three things get measured:
  1. Routing accuracy - did the agent correctly decide what data it needed?
  2. Retrieval accuracy - did text retrieval find chunks from the RIGHT ticker?
  3. Latency - how long does an end-to-end answer take?

This is a small, hand-labeled test set - not a huge benchmark, but enough to
give real numbers instead of vibes, which is the whole point.
"""

import time
from groq import Groq
from sentence_transformers import SentenceTransformer
import chromadb

from agentic_router import classify_question, retrieve_text, EMBED_MODEL_NAME

# ---------- Test set ----------
# Each entry: the question, and what we (the human) know the correct answer looks like.
TEST_SET = [
    {
        "question": "What are Tesla's main risk factors?",
        "expected_ticker": "TSLA",
        "expected_needs_text": True,
        "expected_needs_price": False,
    },
    {
        "question": "How has NVDA's stock price moved recently?",
        "expected_ticker": "NVDA",
        "expected_needs_text": False,
        "expected_needs_price": True,
    },
    {
        "question": "What recent news is there about Apple?",
        "expected_ticker": "AAPL",
        "expected_needs_text": True,
        "expected_needs_price": False,
    },
    {
        "question": "Has AAPL's price changed, and is there recent news explaining why?",
        "expected_ticker": "AAPL",
        "expected_needs_text": True,
        "expected_needs_price": True,
    },
    {
        "question": "What risks does NVIDIA face according to its filings?",
        "expected_ticker": "NVDA",
        "expected_needs_text": True,
        "expected_needs_price": False,
    },
]


def evaluate():
    client = Groq()
    embed_model = SentenceTransformer(EMBED_MODEL_NAME)
    chroma_client = chromadb.PersistentClient(path="chroma_db")
    collection = chroma_client.get_or_create_collection(name="marketpulse")

    routing_correct = 0
    retrieval_correct = 0
    latencies = []

    print(f"Running evaluation on {len(TEST_SET)} test questions...\n")

    for i, case in enumerate(TEST_SET):
        start = time.time()

        # --- Test routing ---
        decision = classify_question(case["question"], client)
        routing_ok = (
            case["expected_ticker"] in decision.get("tickers", [])
            and decision.get("needs_text") == case["expected_needs_text"]
            and decision.get("needs_price") == case["expected_needs_price"]
        )
        if routing_ok:
            routing_correct += 1

        # --- Test retrieval (only if text retrieval was expected) ---
        retrieval_ok = None
        if case["expected_needs_text"]:
            chunks = retrieve_text(case["question"], embed_model, collection, top_k=3)
            tickers_found = [c["metadata"].get("ticker") for c in chunks]
            retrieval_ok = case["expected_ticker"] in tickers_found
            if retrieval_ok:
                retrieval_correct += 1

        elapsed = time.time() - start
        latencies.append(elapsed)

        # --- Report this case ---
        print(f"[{i+1}] \"{case['question']}\"")
        print(f"    Routing:   {'PASS' if routing_ok else 'FAIL'} (decision: {decision})")
        if retrieval_ok is not None:
            print(f"    Retrieval: {'PASS' if retrieval_ok else 'FAIL'} (tickers found: {tickers_found})")
        print(f"    Time: {elapsed:.2f}s\n")

    # --- Summary ---
    text_cases = sum(1 for c in TEST_SET if c["expected_needs_text"])
    avg_latency = sum(latencies) / len(latencies)

    print("=" * 50)
    print("SUMMARY")
    print("=" * 50)
    print(f"Routing accuracy:   {routing_correct}/{len(TEST_SET)} ({routing_correct/len(TEST_SET)*100:.0f}%)")
    if text_cases:
        print(f"Retrieval accuracy: {retrieval_correct}/{text_cases} ({retrieval_correct/text_cases*100:.0f}%)")
    print(f"Avg latency:        {avg_latency:.2f}s per question (routing + retrieval only, excludes LLM generation)")


if __name__ == "__main__":
    evaluate()
