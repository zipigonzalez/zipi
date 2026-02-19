"""
Lectura/escritura de datos procesados en Parquet para análisis con pandas.
"""
import logging
from pathlib import Path
from typing import Any

from config.settings import PROCESSED_DIR, ANALYZED_DIR

logger = logging.getLogger(__name__)


def write_processed_parquet(rows: list[dict[str, Any]], path: Path | None = None) -> Path:
    """Escribe filas procesadas a Parquet. Por defecto PROCESSED_DIR/posts_unified.parquet."""
    path = path or PROCESSED_DIR / "posts_unified.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import pandas as pd
        df = pd.DataFrame(rows)
        if "created_utc" in df.columns and pd.api.types.is_datetime64_any_dtype(df["created_utc"]):
            pass
        elif "created_utc" in df.columns:
            df["created_utc"] = pd.to_datetime(df["created_utc"], errors="coerce")
        df.to_parquet(path, index=False)
        return path
    except ImportError:
        logger.warning("pandas o pyarrow no instalados. No se escribió Parquet.")
        return path


def read_processed_parquet(path: Path | None = None):
    """Lee Parquet de procesados. Retorna DataFrame o None."""
    path = path or PROCESSED_DIR / "posts_unified.parquet"
    if not path.exists():
        return None
    try:
        import pandas as pd
        return pd.read_parquet(path)
    except Exception as e:
        logger.warning("read_parquet failed: %s", e)
        return None


def write_sentiment_parquet(rows: list[dict[str, Any]], path: Path | None = None) -> Path:
    """Capa analizada: scores de sentimiento."""
    path = path or ANALYZED_DIR / "sentiment_scores.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import pandas as pd
        pd.DataFrame(rows).to_parquet(path, index=False)
        return path
    except ImportError:
        return path
