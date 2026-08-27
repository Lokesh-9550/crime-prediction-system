# Backend image: Flask + scikit-learn served by gunicorn.
FROM python:3.12-slim

# - PYTHONUNBUFFERED: stream logs immediately (nice for `docker compose up`)
# - PYTHONDONTWRITEBYTECODE: no .pyc clutter
# - MODEL_DIR: where model.joblib / metrics.json / dataset.csv live (a volume)
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    MODEL_DIR=/app/model

WORKDIR /app

# Install Python dependencies first for better layer caching. All pinned
# packages ship manylinux wheels, so no compiler/toolchain is required.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application source.
COPY . .

# Make the entrypoint executable and ensure the model directory exists.
RUN chmod +x entrypoint.sh && mkdir -p "$MODEL_DIR"

EXPOSE 8002

# The entrypoint waits for MySQL, creates tables, trains the model on first
# boot, seeds sample data, then launches gunicorn.
ENTRYPOINT ["./entrypoint.sh"]
