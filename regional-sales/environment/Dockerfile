FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy input artifacts into the container image.
# Python stdlib only (csv, json, pathlib) — no extra packages needed.
COPY input_artifacts/ /input_artifacts/

WORKDIR /workspace
