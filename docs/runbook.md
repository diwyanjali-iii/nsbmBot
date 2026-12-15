# NSBM Bot — Operations Runbook

## 1. Local Development & Compose Stack
```bash
cp .env.example .env
# Set OPENROUTER_API_KEY, ADMIN_API_KEY, INTERNAL_API_KEY
docker compose --profile dev up -d --build
```

## 2. Seeding & Updating the Knowledge Base
```bash
# Via CLI (docker compose profile)
docker compose --profile ingest run --rm ingest

# Or via Admin API
curl -X POST http://localhost:8000/v1/ingest \
  -H "X-Admin-Key: $ADMIN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"manifest_path": "corpus/manifest.yaml", "docs_dir": "corpus/docs"}'
```

## 3. Health & Readiness Checks
- Liveness: `GET /v1/health` → `{"status": "ok"}`
- Readiness: `GET /v1/ready` → checks Qdrant, STT, TTS connectivity
- Metrics: `GET /metrics` → Prometheus exposition format

## 4. Rotating Keys
1. Update `OPENROUTER_API_KEY`, `ADMIN_API_KEY`, or `INTERNAL_API_KEY` in `.env`.
2. Restart affected containers: `docker compose --profile prod up -d api stt tts`.

## 5. Backup & Restore (Qdrant)
- Volume: `qdrant_data` mounted at `/qdrant/storage`.
- Backup via Qdrant snapshots API or stopping `qdrant` and archiving the volume.
