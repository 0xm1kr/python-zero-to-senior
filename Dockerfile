# syntax=docker/dockerfile:1.7

FROM python:3.12-slim AS runtime

WORKDIR /app

RUN useradd --create-home --uid 1000 appuser

COPY . .

# Cloud Run executes code in E2B sandboxes — set E2B_API_KEY at deploy time.
ENV RUNNER=e2b
ENV PYTHONUNBUFFERED=1

USER appuser

EXPOSE 8080

ENTRYPOINT ["python3", "main.py"]
