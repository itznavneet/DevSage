# DevSage benchmark and verification report

Report date: 2026-12-17. No credentials, application data, Docker volumes, or
AWS deployment were changed during this run.

## Environment

The repository was inspected on Windows PowerShell in
`D:\Full-stack-project\DevSage`. Host Node.js/npm were available. Docker
Compose was started through Docker Desktop and the containerized runtime was
verified. The host Python interpreter was unavailable, so the AI tests were
run inside the built AI container instead.

## Implemented measurements

| Metric | Baseline | Optimized | Improvement | Status |
|---|---:|---:|---:|---|
| Ingestion wall time | NOT MEASURED | NOT MEASURED | NOT CALCULATED | NOT VERIFIED: no live services/credentials |
| Embedding requests | Per-file batches (historical code) | Max 128 cross-file chunks/request | NOT CALCULATED | Code verified; live count NOT VERIFIED |
| Batch concurrency | 1 in staging helper | 2 bounded | N/A | Verified by code and API build |
| Active indexed chunks | N/A | 833 (537 + 296) | N/A | Verified from PostgreSQL active versions + Qdrant filters |
| Qdrant p95 vector latency | N/A | 7.109 ms | N/A | Verified: 100 sequential filtered queries |
| Embedding reuse | N/A | Hash/model-compatible reuse | NOT CALCULATED | Unit-tested; live re-index NOT run |

The live collection contained 4,677 total points, of which 833 belonged to
the two READY repositories' active index versions. Payload indexes for both
`repository_id` and `index_version` were present. The measured vector-only p95
was 7.109 ms; this is not total RAG response latency.

No 10,000+ chunk count, 65% speedup, or 90% reuse claim is supported by this
run. HTTPS was not verified; the local Nginx configuration serves HTTP on port
80.

## Reproduction

1. Start Compose and apply migrations.
2. Index a fixed public repository commit through the authenticated API.
3. Record the worker completion JSON, including file/chunk/request/duration
   counters. Repeat at least three times only if API budget allows.
4. Run `scripts/benchmark_qdrant.py` with `REPOSITORY_ID`, `INDEX_VERSION`, and
   a precomputed `QUERY_VECTOR_JSON`. It measures Qdrant only; embedding,
   keyword scrolling, LLM generation, and total API latency are excluded.
5. Re-index the unchanged repository, then repeat after a documented small
   source edit. Compare `reused_embeddings / total_chunks * 100` from worker
   completion output.

The ingestion PowerShell helper measures real API-triggered wall time but does
not manufacture a baseline. Baseline and optimized runs must use the same
commit, chunking configuration, model, hardware, and service state.

## Tests and limitations

- API tests: 11 passed.
- AI tests in the container: 13 passed.
- API TypeScript production build: passed.
- Web production build: passed.
- Docker images for AI, API, worker, and web: built successfully.
- Compose health: PostgreSQL, Redis, AI, and API healthy; worker, web, and
  Nginx started successfully.
- Prisma migrations: no pending migrations.
- Auth registration/login and foreign-repository ownership rejection: passed.
- Full authenticated question/follow-up citation smoke test: NOT VERIFIED;
  the newly created test account had no READY repository, and no new indexing
  was triggered to avoid unapproved embedding spend.
- Ingestion baseline/optimized trials and live embedding reuse: NOT VERIFIED.
- Nginx configuration is HTTP port 80 only; HTTPS must be established and
  evidenced separately on the existing deployment.
