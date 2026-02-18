# Use a slim base image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=True \
    PORT=8080 \
    TRANSFORMERS_CACHE=/app/model_cache

WORKDIR /app

# Install system dependencies & clean up in one layer
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install CPU-only Torch (Save ~2GB)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download the model weights during build so they are 'baked in'
# This ensures the model is ready and doesn't download on every start
RUN python -c "from transformers import pipeline; pipeline('sentiment-analysis', model='ProsusAI/finbert')"

COPY src/ src/

CMD uvicorn src.main:app --host 0.0.0.0 --port $PORT