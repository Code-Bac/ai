# RAG part: load the curriculum chunks (the whole ICT book), embed them, and search by meaning.
import hashlib
import json
import os

import numpy as np
from sentence_transformers import SentenceTransformer

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "chunks.json"), encoding="utf-8") as f:
    _raw = f.read()
chunks = json.loads(_raw)  # each chunk has: text, unit, lesson, page

# Chunks that look like exercises or quizzes are not used to explain concepts.
EXERCISE_MARKERS = ["اختبر معلوماتك", "أجب عن الأسئلة", "اختر البرنامج", "اختر ", "تمرين"]


def is_exercise(chunk):
    if "type" in chunk:  # chunks.json marks every chunk as "teaching" or "exercise"
        return chunk["type"] == "exercise"
    return any(m in chunk["text"] for m in EXERCISE_MARKERS)


# A multilingual model that is stronger in Arabic. You can switch it with the EMBED_MODEL variable.
MODEL_NAME = os.environ.get("EMBED_MODEL", "intfloat/multilingual-e5-base")
USE_E5_PREFIX = "e5" in MODEL_NAME.lower()  # e5 models expect "query: " and "passage: " prefixes
model = SentenceTransformer(MODEL_NAME)


def _passage(text):
    return ("passage: " + text) if USE_E5_PREFIX else text


def _query(text):
    return ("query: " + text) if USE_E5_PREFIX else text


# Embedding hundreds of chunks takes a while, so the result is saved next to the code
# and reused until chunks.json or the model changes.
_key = hashlib.md5((MODEL_NAME + _raw).encode("utf-8")).hexdigest()[:10]
_cache = os.path.join(HERE, f"vectors_{_key}.npy")
if os.path.exists(_cache):
    vectors = np.load(_cache)
else:
    vectors = model.encode(
        [_passage(c["text"]) for c in chunks], normalize_embeddings=True, batch_size=16, show_progress_bar=True
    )
    np.save(_cache, vectors)


def search(query, lesson=None, k=3):
    """Return (score, chunk) pairs, best first. If lesson is given, search only inside it."""
    q = model.encode([_query(query)], normalize_embeddings=True)[0]
    scores = vectors @ q
    order = np.argsort(scores)[::-1]
    results = [
        (float(scores[i]), chunks[i])
        for i in order
        if (lesson is None or chunks[i]["lesson"] == lesson) and not is_exercise(chunks[i])
    ]
    return results[:k]
