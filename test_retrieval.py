"""
MarketPulse - Day 2, Part C: Test Retrieval
A quick sanity check: ask a question, see which chunks come back as "most relevant."
No AI-generated answer yet (that's Day 2's final piece / Day 3) - this just proves
that retrieval is working correctly.
"""

from sentence_transformers import SentenceTransformer
import chromadb

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"


def search(query: str, top_k: int = 3):
    model = SentenceTransformer(EMBED_MODEL_NAME)
    client = chromadb.PersistentClient(path="chroma_db")
    collection = client.get_or_create_collection(name="marketpulse")

    query_embedding = model.encode([query])[0].tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
    )

    print(f"\nQuery: \"{query}\"\n")
    for i, (doc, meta, dist) in enumerate(zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    )):
        print(f"--- Result {i+1} (similarity distance: {dist:.4f}) ---")
        print(f"Source: {meta.get('source')} | Ticker: {meta.get('ticker')}")
        print(f"Text: {doc[:300]}...")
        print()


if __name__ == "__main__":
    # Try a few sample questions relevant to your tickers
    search("What are the main risk factors for this company?")
    search("Why did the stock price change recently?")
