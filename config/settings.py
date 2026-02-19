"""
Variables de entorno y configuración runtime.
"""
import os
from pathlib import Path

# Rutas base
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("DATA_DIR", PROJECT_ROOT / "data"))
LOG_DIR = Path(os.environ.get("LOG_DIR", PROJECT_ROOT / "logs"))

# Estructura de datos
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
ANALYZED_DIR = DATA_DIR / "analyzed"
CHECKPOINT_FILE = DATA_DIR / "checkpoint.json"

# Scraping
SCRAPER_DELAY = int(os.environ.get("SCRAPER_DELAY", "3"))
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
REDDIT_SUBREDDITS = os.environ.get("REDDIT_SUBREDDITS", "argentina,merval").split(",")

# Base de datos (SQLite por defecto)
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    f"sqlite:///{DATA_DIR / 'scraper.db'}"
)

# Zona horaria para scheduling
TIMEZONE = "America/Argentina/Buenos_Aires"
DAILY_JOB_HOUR = 2
DAILY_JOB_MINUTE = 0

# Ventana de scraping (horas)
SCRAPE_WINDOW_HOURS = 26


def ensure_dirs():
    """Crea directorios necesarios si no existen."""
    for d in (DATA_DIR, LOG_DIR, RAW_DIR, PROCESSED_DIR, ANALYZED_DIR):
        d.mkdir(parents=True, exist_ok=True)
