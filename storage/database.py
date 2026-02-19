"""
Capa de abstracción para persistencia: SQLite (por defecto) o PostgreSQL.
"""
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

from config.settings import DATA_DIR, DATABASE_URL

logger = logging.getLogger(__name__)

_engine = None


def get_engine():
    global _engine
    if _engine is not None:
        return _engine
    if DATABASE_URL.startswith("sqlite"):
        # Asegurar que el directorio del archivo existe
        path = DATABASE_URL.replace("sqlite:///", "")
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    try:
        import sqlalchemy as sa
        _engine = sa.create_engine(DATABASE_URL, echo=False)
        _init_sqlite(_engine)
        return _engine
    except ImportError:
        logger.warning("SQLAlchemy no instalado. Almacenamiento en DB deshabilitado.")
        return None


def _init_sqlite(engine):
    try:
        import sqlalchemy as sa
        with engine.connect() as conn:
            conn.execute(sa.text("""
                CREATE TABLE IF NOT EXISTS raw_posts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT,
                    external_id TEXT UNIQUE,
                    title TEXT,
                    body TEXT,
                    author_id TEXT,
                    created_utc TEXT,
                    score INTEGER,
                    num_comments INTEGER,
                    url TEXT,
                    metadata_json TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """))
            conn.execute(sa.text("""
                CREATE TABLE IF NOT EXISTS processed_posts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    external_id TEXT UNIQUE,
                    source TEXT,
                    body_cleaned TEXT,
                    sentiment_label TEXT,
                    sentiment_compound REAL,
                    sentiment_scores_json TEXT,
                    created_utc TEXT,
                    metadata_json TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """))
            conn.commit()
    except Exception as e:
        logger.debug("Init DB: %s", e)


def save_raw_batch(engine, posts: Iterator[dict[str, Any]]) -> int:
    """Guarda posts crudos en raw_posts (insert or ignore por external_id)."""
    if engine is None:
        return 0
    import json
    import sqlalchemy as sa
    count = 0
    with engine.connect() as conn:
        for p in posts:
            try:
                created = p.get("created_utc")
                created_str = created.isoformat() if hasattr(created, "isoformat") else str(created) if created else None
                conn.execute(
                    sa.text("""
                        INSERT OR IGNORE INTO raw_posts
                        (source, external_id, title, body, author_id, created_utc, score, num_comments, url, metadata_json)
                        VALUES (:source, :external_id, :title, :body, :author_id, :created_utc, :score, :num_comments, :url, :metadata_json)
                    """),
                    {
                        "source": p.get("source"),
                        "external_id": p.get("external_id"),
                        "title": p.get("title"),
                        "body": p.get("body"),
                        "author_id": p.get("author_id"),
                        "created_utc": created_str,
                        "score": p.get("score"),
                        "num_comments": p.get("num_comments"),
                        "url": p.get("url"),
                        "metadata_json": json.dumps(p.get("metadata") or {}),
                    },
                )
                count += 1
            except Exception as e:
                logger.debug("Save raw skip: %s", e)
        conn.commit()
    return count


def save_processed_batch(engine, rows: list[dict[str, Any]]) -> int:
    """Guarda posts procesados con sentimiento."""
    if engine is None or not rows:
        return 0
    import json
    import sqlalchemy as sa
    with engine.connect() as conn:
        for r in rows:
            try:
                created_utc = r.get("created_utc")
                created_str = created_utc.isoformat() if hasattr(created_utc, "isoformat") else str(created_utc) if created_utc else None
                conn.execute(
                    sa.text("""
                        INSERT OR REPLACE INTO processed_posts
                        (external_id, source, body_cleaned, sentiment_label, sentiment_compound, sentiment_scores_json, created_utc, metadata_json)
                        VALUES (:external_id, :source, :body_cleaned, :sentiment_label, :sentiment_compound, :sentiment_scores_json, :created_utc, :metadata_json)
                    """),
                    {
                        "external_id": r.get("external_id"),
                        "source": r.get("source"),
                        "body_cleaned": r.get("body_cleaned"),
                        "sentiment_label": r.get("sentiment_label"),
                        "sentiment_compound": r.get("sentiment_compound"),
                        "sentiment_scores_json": json.dumps(r.get("sentiment_scores") or {}),
                        "created_utc": created_str,
                        "metadata_json": json.dumps(r.get("metadata") or {}),
                    },
                )
            except Exception as e:
                logger.debug("Save processed skip: %s", e)
        conn.commit()
    return len(rows)
