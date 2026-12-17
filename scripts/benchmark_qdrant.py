"""Measure live Qdrant vector retrieval latency without changing the live collection.

Usage: QDRANT_URL=http://localhost:6333 python scripts/benchmark_qdrant.py
The query vector is supplied through QUERY_VECTOR_JSON so embedding latency is
not included in this measurement. The script performs warmups, then 100
sequential query_points calls and reports actual timing percentiles.
"""

import json
import os
import statistics
import time
from urllib.request import Request, urlopen


COLLECTION = os.getenv("QDRANT_COLLECTION", "code_chunks")
REPOSITORY_ID = os.environ["REPOSITORY_ID"]
INDEX_VERSION = os.environ["INDEX_VERSION"]
LIMIT = int(os.getenv("QUERY_LIMIT", "5"))
if os.getenv("QUERY_VECTOR_JSON"):
    vector = json.loads(os.environ["QUERY_VECTOR_JSON"])
else:
    # Optional convenience path: prepare the embedding before the timed loop.
    from openai import OpenAI
    vector = OpenAI(api_key=os.environ["OPENAI_API_KEY"]).embeddings.create(
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        input=[os.environ.get("QUERY_TEXT", "Where is authentication implemented?")],
        dimensions=1536,
    ).data[0].embedding
base = os.getenv("QDRANT_URL", "http://localhost:6333").rstrip("/")


def request(payload):
    body = json.dumps(payload).encode()
    req = Request(f"{base}/collections/{COLLECTION}/points/query", data=body, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=30) as response:
        return json.load(response)


payload = {
    "query": vector,
    "limit": LIMIT,
    "with_payload": False,
    "filter": {"must": [
        {"key": "repository_id", "match": {"value": REPOSITORY_ID}},
        {"key": "index_version", "match": {"value": INDEX_VERSION}},
    ]},
}
for _ in range(10):
    request(payload)

durations = []
for _ in range(100):
    started = time.perf_counter_ns()
    request(payload)
    durations.append((time.perf_counter_ns() - started) / 1_000_000)

ordered = sorted(durations)
percentile = lambda p: ordered[min(len(ordered) - 1, int(len(ordered) * p) - 1)]
print(json.dumps({
    "collection": COLLECTION,
    "query_limit": LIMIT,
    "queries": len(durations),
    "average_ms": statistics.mean(durations),
    "p50_ms": percentile(0.50),
    "p95_ms": percentile(0.95),
    "p99_ms": percentile(0.99),
    "max_ms": max(durations),
    "embedding_latency_included": False,
    "hybrid_keyword_latency_included": False,
}, indent=2))
