ARG PYTHON_VERSION=3.14
FROM python:$PYTHON_VERSION-slim
ARG VERSION="0.0.1"

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DEFAULT_TIMEOUT=100 \
    PIP_NO_CACHE_DIR=1 \
    # https://docs.astral.sh/uv/guides/integration/docker/#compiling-bytecode
    UV_COMPILE_BYTECODE=1 \
    # https://docs.astral.sh/uv/guides/integration/docker/#caching
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH" \
    WEB_CONCURRENCY=3 \
    PYTHONPATH=/app

WORKDIR /app

# https://docs.astral.sh/uv/guides/integration/docker/#using-the-environment
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

RUN apt-get update && apt-get install --no-install-recommends -y \
    # This are build dependencies for Psycopg (Postgres Adapter)
    # It is recommended by the Authors to compile from source for production
    gcc python3-dev libpq-dev \
    # For translations
    gettext && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Ref: https://docs.astral.sh/uv/guides/integration/docker/#intermediate-layers
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project

# Ref: https://docs.astral.sh/uv/guides/integration/docker/#intermediate-layers
COPY ./pyproject.toml ./uv.lock /app/
RUN --mount=type=cache,target=/root/.cache/uv uv sync

COPY . /app/
RUN echo "VERSION = '${VERSION}'" > /app/movie_tracker_config/build_config.py
RUN python manage.py compilemessages
RUN python manage.py collectstatic --noinput --link
RUN useradd --create-home appuser &&\
     mkdir -p /app/staticfiles &&\
     mkdir -p /app/mediafiles &&\
     chown -R appuser:appuser /app/

USER appuser

EXPOSE 8000

CMD ["gunicorn", \
  "--forwarded-allow-ips=*", \
   "--log-level=info", \
   "--bind=0.0.0.0:8000", \
   "movie_tracker_config.asgi:application", \
   "--worker-class=movie_tracker_config.uvicorn_worker.MyUvicornWorker" \
]
