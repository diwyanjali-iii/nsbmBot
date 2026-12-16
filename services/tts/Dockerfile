FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install -r requirements.txt .

COPY shared/ shared/
COPY services/__init__.py services/__init__.py
COPY services/tts/ services/tts/

EXPOSE 8200
CMD ["uvicorn", "services.tts.main:app", "--host", "0.0.0.0", "--port", "8200"]
