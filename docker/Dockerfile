# Dockerfile
# Basis: Schlankes Python 3.11 Image
FROM python:3.11-slim

# Umgebungsvariablen setzen
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_VERSION=1.7.1 \
    POETRY_HOME="/opt/poetry" \
    POETRY_VIRTUALENVS_CREATE=false

# Poetry installieren (für sauberes Dependency Management)
RUN pip install "poetry==$POETRY_VERSION"

# Arbeitsverzeichnis erstellen
WORKDIR /app

# Dependencies kopieren und installieren
# (Erst nur pyproject.toml, damit Docker den Cache nutzen kann, wenn sich Code ändert)
COPY pyproject.toml poetry.lock* /app/
RUN poetry install --no-interaction --no-ansi --no-root

# Den restlichen Code kopieren
COPY src/ /app/src/
COPY docker-compose.yml /app/

# Port für Healthcheck (optional)
EXPOSE 8000

# Startbefehl
CMD ["python", "src/main.py"]
