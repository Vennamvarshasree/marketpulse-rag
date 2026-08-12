"""
MarketPulse - Day 3: Generation (the "G" in RAG)
Given a question, retrieve relevant chunks (same as Day 2's test_retrieval.py) and
feed them to an LLM to generate a grounded, cited answer.

Requires: a free Groq API key (console.groq.com) set as GROQ_API_KEY.
"""

import os
from sentence_transformers import SentenceTransformer
import chromadb
from groq import Groq

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
LLM_MODEL = "llama-3.3-70b-versatile"  # strong open-source model, free on Groq
TOP_K = 5  # how many chunks to retrieve per question


def retrieve(query: str, top_k: int = TOP_K):
    """Same retrieval logic as Day 2's test_retrieval.py."""
    embed_model = SentenceTransformer(EMBED_MODEL_NAME)
    client = chromadb.PersistentClient(path="chroma_db")
    collection = client.get_or_create_collection(name="marketpulse")

    query_embedding = embed_model.encode([query])[0].tolist()
    results = collection.query(query_embeddings=[query_embedding], n_results=top_k)

    chunks = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append({"text": doc, "metadata": meta})
    return chunks


def build_prompt(query: str, chunks: list) -> str:
    """Construct a prompt that forces the LLM to answer ONLY from retrieved context."""
    context_blocks = []
    for i, c in enumerate(chunks):
        source_label = f"[Source {i+1}: {c['metadata'].get('source')} - {c['metadata'].get('ticker')}]"
        context_blocks.append(f"{source_label}\n{c['text']}")

    context = "\n\n".join(context_blocks)

    prompt = f"""You are a financial research assistant. Answer the user's question using ONLY the context below.
If the context doesn't contain enough information to answer, say so explicitly - do not use outside knowledge.
When you state a fact, cite it using the source number in brackets, like [Source 1].

Context:
{context}

Question: {query}

Answer:"""
    return prompt


def generate_answer(query: str):
    chunks = retrieve(query)
    if not chunks:
        print("No relevant chunks found. Did Day 2's build_vector_store.py run successfully?")
        return

    prompt = build_prompt(query, chunks)

    client = Groq()  # reads GROQ_API_KEY from environment
    response = client.chat.completions.create(
        model=LLM_MODEL,
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )

    answer = response.choices[0].message.content

    print(f"\nQuestion: {query}\n")
    print(f"Answer:\n{answer}\n")
    print("--- Sources used ---")
    for i, c in enumerate(chunks):
        meta = c["metadata"]
        print(f"[Source {i+1}] {meta.get('source')} - {meta.get('ticker')} "
              f"{meta.get('title', meta.get('file', ''))}")


if __name__ == "__main__":
    # Try it on a few sample questions
    generate_answer("What are the main risk factors for Tesla?")
    print("\n" + "="*60 + "\n")
    generate_answer("What recent news is there about NVIDIA?")
