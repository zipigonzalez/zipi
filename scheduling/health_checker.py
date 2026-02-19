"""
Valida estructuras de sitios (selectores) para detectar cambios que rompan el scraper.
"""
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scrapers.reddit_scraper import RedditScraper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def health_check() -> bool:
    reddit_ok = RedditScraper(delay_seconds=1).health_check()
    logger.info("Reddit health: %s", reddit_ok)
    return reddit_ok


if __name__ == "__main__":
    ok = health_check()
    sys.exit(0 if ok else 1)
