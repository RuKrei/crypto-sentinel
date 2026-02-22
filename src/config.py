import os
import logging
from dotenv import load_dotenv

# Logging konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_config():
    """
    Lädt Konfigurationsparameter aus den Umgebungsvariablen.
    Stellt sicher, dass kritische Werte gesetzt sind.
    """
    load_dotenv()

    config = {
        "TELEGRAM_TOKEN": os.getenv("TELEGRAM_TOKEN"),
        "BINANCE_API_KEY": os.getenv("BINANCE_API_KEY"),
        "BINANCE_SECRET": os.getenv("BINANCE_SECRET"),
        "OLLAMA_URL": os.getenv("OLLAMA_URL", "http://host.docker.internal:11434"),
        "DB_PATH": os.getenv("DB_PATH", "data/crypto_sentinel.sqlite"),
        "CHECK_INTERVAL_MIN": int(os.getenv("CHECK_INTERVAL_MIN", "15")),
    }

    # Validierung: Pflichtfelder prüfen
    missing = [key for key, val in config.items() if val is None]
    if missing:
        error_msg = f"Missing required environment variables: {', '.join(missing)}"
        logger.error(error_msg)
        raise ValueError(error_msg)

    return config
