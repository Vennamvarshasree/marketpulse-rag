"""
MarketPulse - Day 2, Part B: Chunk + Embed + Store
Takes filing text + news articles, splits them into small chunks, converts each chunk
into a vector embedding, and stores everything in a local Chroma vector database.
"""

import os
import json
import glob
from sentence_transformers import SentenceTransformer
import chromadb

DATA_DIR = "data"
CHUNK_SIZE = 500       # characters per chunk (roughly ~100 words)
CHUNK_OVERLAP = 50     # overlap between chunks so we don't cut sentences awkwardly

# Free, local embedding model - runs on your machine, no API key needed.
# 'all-MiniLM-L6-v2' is small, fast, and good enough for a portfolio project.
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"


def chunk_text(text: str, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping chunks so retrieval can find precise passages."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def load_filing_chunks():
    """Load all filing text files and chunk them, tagging each chunk with metadata."""
    records = []
    for path in glob.glob(os.path.join(DATA_DIR, "filing_text_*.txt")):
        filename = os.path.basename(path)
        # filename format: filing_text_TICKER_DATE.txt
        parts = filename.replace(".txt", "").split("_")
        ticker = parts[2]

        with open(path) as f:
            text = f.read()

        for i, chunk in enumerate(chunk_text(text)):
            records.append({
                "id": f"{filename}_{i}",
                "text": chunk,
                "metadata": {"source": "filing", "ticker": ticker, "file": filename}
            })
    return records


def load_news_chunks():
    """Load all news JSON files and chunk each article's content."""
    records = []
    for path in glob.glob(os.path.join(DATA_DIR, "news_*.json")):
        ticker = os.path.basename(path).replace("news_", "").replace(".json", "")

        with open(path) as f:
            articles = json.load(f)

        for i, article in enumerate(articles):
            # Combine title + description + content for richer context
            full_text = " ".join(filter(None, [
                article.get("title", ""),
                article.get("description", ""),
                article.get("content", ""),
            ]))
            if not full_text.strip():
                continue

            for j, chunk in enumerate(chunk_text(full_text)):
                records.append({
                    "id": f"news_{ticker}_{i}_{j}",
                    "text": chunk,
                    "metadata": {
                        "source": "news",
                        "ticker": ticker,
                        "title": article.get("title", ""),
                        "url": article.get("url", ""),
                        "publishedAt": article.get("publishedAt", ""),
                    }
                })
    return records


def main():
    print("Loading embedding model (first run downloads it, ~90MB)...")
    model = SentenceTransformer(EMBED_MODEL_NAME)

    print("Chunking filing text...")
    filing_records = load_filing_chunks()
    print(f"  {len(filing_records)} filing chunks")

    print("Chunking news articles...")
    news_records = load_news_chunks()
    print(f"  {len(news_records)} news chunks")

    all_records = filing_records + news_records
    if not all_records:
        print("No records found. Make sure Day 1 + extract_filing_text.py ran first.")
        return

    print(f"\nGenerating embeddings for {len(all_records)} chunks...")
    texts = [r["text"] for r in all_records]
    embeddings = model.encode(texts, show_progress_bar=True)

    print("Storing in Chroma vector database...")
    client = chromadb.PersistentClient(path="chroma_db")
    collection = client.get_or_create_collection(name="marketpulse")

    collection.add(
        ids=[r["id"] for r in all_records],
        embeddings=[e.tolist() for e in embeddings],
        documents=[r["text"] for r in all_records],
        metadatas=[r["metadata"] for r in all_records],
    )

    print(f"\nDone. {collection.count()} chunks stored in chroma_db/")
    print("Next (Day 2 test): try a sample query to confirm retrieval works.")


if __name__ == "__main__":
    main()
