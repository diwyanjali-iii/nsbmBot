FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install --no-cache-dir ".[embeddings]"

COPY shared/ shared/
COPY services/__init__.py services/__init__.py
COPY services/api/embeddings/ services/api/embeddings/
COPY services/ingest/ services/ingest/
COPY corpus/ corpus/

ENTRYPOINT ["python", "-m", "services.ingest.main"]
