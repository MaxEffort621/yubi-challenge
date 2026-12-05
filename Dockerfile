# Multi-platform OCI index digest pins the exact official Python base image.
FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY . .
RUN mkdir -p /app/data

EXPOSE 8000

# Bind to all container interfaces so Docker port publishing can reach the API.
CMD ["python", "-c", "from src.api.server import serve; serve(host='0.0.0.0', port=8000)"]
