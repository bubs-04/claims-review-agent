from __future__ import annotations

import numpy as np
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()
EMBED_MODEL = "gemini-embedding-001"


def load_chunks(path="data/plan_rules.md"):
    """Split the rulebook into one chunk per section."""
    with open(path) as f:
        text = f.read()
    chunks = []
    for part in text.split("\n## ")[1:]:
        title, _, body = part.partition("\n")
        chunks.append({"title": title.strip(), "text": body.strip()})
    return chunks


def embed(texts):
    """Turn texts into meaning-vectors."""
    result = client.models.embed_content(model=EMBED_MODEL, contents=texts)
    return np.array([e.values for e in result.embeddings])


_chunks = load_chunks()
_vectors = embed([c["title"] + ". " + c["text"] for c in _chunks])


def search_plan_rules(query: str, top_k: int = 2):
    """Return the rulebook sections closest in meaning to the query."""
    q = embed([query])[0]
    scores = _vectors @ q / (np.linalg.norm(_vectors, axis=1) * np.linalg.norm(q))
    best = np.argsort(scores)[::-1][:top_k]
    return [
        {
            "title": _chunks[i]["title"],
            "text": _chunks[i]["text"],
            "score": round(float(scores[i]), 3),
        }
        for i in best
    ]

