FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends curl ffmpeg && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install -r requirements.txt .

COPY shared/ shared/
COPY services/__init__.py services/__init__.py
COPY services/stt/ services/stt/

EXPOSE 8100
CMD ["uvicorn", "services.stt.main:app", "--host", "0.0.0.0", "--port", "8100"]
