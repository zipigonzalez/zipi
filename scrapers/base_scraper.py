"""
Clase abstracta: interfaz común para scrapers de Reddit y Twitter.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Iterator

import logging

logger = logging.getLogger(__name__)


@dataclass
class RawPost:
    """Post normalizado crudo (independiente de la fuente)."""
    source: str  # "reddit" | "twitter"
    external_id: str
    title: str | None
    body: str
    author_id: str | None  # anonimizado si aplica
    created_utc: datetime
    score: int | None
    num_comments: int | None
    url: str | None
    metadata: dict[str, Any]


class BaseScraper(ABC):
    """Interfaz que deben implementar todos los scrapers."""

    @property
    @abstractmethod
    def source_name(self) -> str:
        """Nombre de la fuente (reddit, twitter, etc.)."""
        pass

    @abstractmethod
    def scrape(
        self,
        since: datetime | None = None,
        until: datetime | None = None,
        query: str | None = None,
        subreddit: str | None = None,
        max_results: int = 1000,
        **kwargs: Any,
    ) -> Iterator[RawPost]:
        """
        Extrae posts según criterios. Cada implementación interpreta los parámetros.
        """
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """Valida que la estructura del sitio sea la esperada. Devuelve True si OK."""
        pass
