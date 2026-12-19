#!/usr/bin/env bash
set -euo pipefail

# NSBM Faculty of Computing Bot — Local Startup Commands

# 1. Start API service (:8000)
uvicorn services.api.main:app --host 127.0.0.1 --port 8000 --reload &

# 2. Start STT service (:8100)
uvicorn services.stt.main:app --host 127.0.0.1 --port 8100 &

# 3. Start TTS service (:8200)
uvicorn services.tts.main:app --host 127.0.0.1 --port 8200 &

# 4. Start static Web UI (:8080)
python -m http.server 8080 --directory services/web &

# 5. Optional: Run corpus ingestion (requires Qdrant)
# python -m services.ingest.main --manifest corpus/manifest.yaml --docs-dir corpus/docs

wait
