FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt .

COPY shared/ shared/
COPY services/__init__.py services/__init__.py
COPY services/api/embeddings/ services/api/embeddings/
COPY services/ingest/ services/ingest/
COPY corpus/ corpus/

ENTRYPOINT ["python", "-m", "services.ingest.main"]
