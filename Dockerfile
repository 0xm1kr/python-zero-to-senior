# syntax=docker/dockerfile:1.7

FROM python:3.12-slim AS runtime

WORKDIR /app

RUN useradd --create-home --uid 1000 appuser

COPY . .

# Default to sandbox runner — safe for public deploys.
ENV RUNNER=sandbox
ENV PYTHONUNBUFFERED=1

USER appuser

EXPOSE 8080

ENTRYPOINT ["python3", "main.py"]
