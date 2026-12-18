import numpy as np
import requests
from src.config import OLLAMA_URL, EMBED_MODEL


def embed_texts(texts, batch_size=32):
    out = []
    for i in range(0, len(texts), batch_size):
        r = requests.post(
            f"{OLLAMA_URL}/api/embed",
            json={"model": EMBED_MODEL, "input": texts[i:i + batch_size]},
            timeout=300,
        )
        r.raise_for_status()
        out += r.json()["embeddings"]
    return [normalize(v) for v in out]


def normalize(v):
    v = np.asarray(v, dtype="float32")
    return v / (np.linalg.norm(v) or 1.0)