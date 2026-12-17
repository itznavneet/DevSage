# DevSage

DevSage is a Next.js, Express/TypeScript, FastAPI, PostgreSQL, Redis/BullMQ,
and Qdrant repository-aware RAG application. Indexing uses versioned staging:
the previous active version remains queryable until a new version completes.

The ingestion worker batches chunks across file boundaries (maximum 128 per
request) with at most two in-flight batches. The AI service records
`content_hash` and `embedding_model` in Qdrant payloads and reuses compatible
vectors from the previous active version. Repository and index-version keyword
payload indexes are initialized idempotently.

## Local commands

```powershell
docker compose up --build
docker compose --profile migration run --rm api-migrate
Push-Location services/api; npm.cmd test; npm.cmd run build; Pop-Location
Push-Location apps/web; npm.cmd run build; Pop-Location
```

Live benchmark commands and current verification limits are in
[docs/BENCHMARKS.md](docs/BENCHMARKS.md).
