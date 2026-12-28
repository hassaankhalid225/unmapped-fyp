# ---- build (context = "Code Base")
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends libgeos-c1v5 libgomp1 && rm -rf /var/lib/apt/lists/*

# Install local ML package (used by hazard road-status classifier & replay benchmark)
COPY ml/pyproject.toml /ml/pyproject.toml
COPY ml/src /ml/src
RUN pip install --upgrade pip && pip install /ml

# Install API package
COPY services/api/pyproject.toml ./pyproject.toml
COPY services/api/app ./app
RUN pip install ".[ml]"

COPY services/api/alembic ./alembic
COPY services/api/alembic.ini ./alembic.ini
COPY services/api/scripts ./scripts

# ---- runtime
RUN useradd -m appuser
USER appuser
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--workers", "2"]
