# syntax=docker/dockerfile:1
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir --prefix=/install .

FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

RUN useradd --create-home --shell /bin/bash trunk09
WORKDIR /app

COPY --from=builder /install /usr/local
COPY --chown=trunk09:trunk09 src ./src
COPY --chown=trunk09:trunk09 migrations ./migrations
COPY --chown=trunk09:trunk09 static ./static
COPY --chown=trunk09:trunk09 eval ./eval
COPY --chown=trunk09:trunk09 scripts ./scripts

USER trunk09
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=3)" || exit 1

CMD ["uvicorn", "trunk09.main:app", "--host", "0.0.0.0", "--port", "8080", "--ws-ping-interval", "30", "--ws-ping-timeout", "30"]

