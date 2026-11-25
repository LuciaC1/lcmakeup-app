FROM python:3.12-slim

WORKDIR /app

# Instalar uv desde la imagen oficial
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copiar manifiesto primero para aprovechar la caché de Docker
COPY pyproject.toml ./
RUN uv sync --no-dev

# Copiar código de la aplicación y migraciones
COPY alembic.ini ./
COPY alembic ./alembic
COPY app ./app

EXPOSE 8000

CMD ["uv", "run", "--no-dev", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
