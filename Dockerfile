FROM python:3.11-slim

WORKDIR /app

# numba needs a compiler on slim images
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x scripts/fly/entrypoint.sh

# Seed/output come from BFF_* env vars (set per Machine by deploy_and_run.sh).
ENTRYPOINT ["/app/scripts/fly/entrypoint.sh"]
