"""
Scraper de Twitter/X: STUB por baja viabilidad en 2026.
La especificación recomienda no depender de scraping directo sin infraestructura dedicada.
Opcionalmente se puede integrar twitter-scraper-selenium o fuentes proxy (Nitter, agregadores).
"""
import logging
from datetime import datetime
from typing import Any, Iterator

from .base_scraper import BaseScraper, RawPost

logger = logging.getLogger(__name__)


class TwitterScraper(BaseScraper):
    """
    Stub: no realiza scraping real. Habilitar solo con evaluación de riesgo
    y mantenimiento dedicado (10-15 h/mes). Ver spec sección 3.
    """

    source_name = "twitter"

    def __init__(self, enabled: bool = False):
        self.enabled = enabled

    def scrape(
        self,
        since: datetime | None = None,
        until: datetime | None = None,
        query: str | None = None,
        subreddit: str | None = None,
        max_results: int = 1000,
        **kwargs: Any,
    ) -> Iterator[RawPost]:
        if not self.enabled:
            logger.info("Twitter scraper deshabilitado (baja viabilidad 2026).")
            return
        # Placeholder: aquí iría Selenium o fuente proxy
        yield from ()

    def health_check(self) -> bool:
        return not self.enabled  # "OK" si está deshabilitado
