# syntax=docker/dockerfile:1.7

FROM python:3.12-slim AS runtime

WORKDIR /app

RUN useradd --create-home --uid 1000 appuser

COPY . .

# Public Piston (emkc.org) is whitelist-only; use local unless you set
# PISTON_API_KEY or a self-hosted PISTON_URL with RUNNER=sandbox.
ENV RUNNER=local
ENV PYTHONUNBUFFERED=1

USER appuser

EXPOSE 8080

ENTRYPOINT ["python3", "main.py"]
