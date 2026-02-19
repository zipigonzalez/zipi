"""
Esquemas de validación para datos crudos y procesados.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from scrapers.base_scraper import RawPost


@dataclass
class ProcessedSchema:
    """Esquema unificado de un post procesado (capa procesada)."""
    source: str
    external_id: str
    title: str | None
    body: str
    body_cleaned: str
    author_id_hash: str | None
    created_utc: datetime
    score: int | None
    num_comments: int | None
    url: str | None
    subreddit: str | None
    metadata: dict[str, Any]


def validate_raw_post(post: RawPost) -> bool:
    """Valida que un RawPost tenga campos mínimos para procesamiento."""
    if not post.external_id or not post.source:
        return False
    text = (post.body or "") or (post.title or "")
    if not text.strip():
        return False
    if not post.created_utc:
        return False
    return True
