"""
Checkpointing: persistir último timestamp/ID para reanudación sin duplicados.
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from config.settings import CHECKPOINT_FILE, DATA_DIR

logger = logging.getLogger(__name__)


def load_checkpoint() -> dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not CHECKPOINT_FILE.exists():
        return {"last_timestamp": None, "last_id": None, "source": None}
    try:
        return json.loads(CHECKPOINT_FILE.read_text(encoding="utf-8"))
    except Exception as e:
        logger.warning("Checkpoint load failed: %s", e)
        return {"last_timestamp": None, "last_id": None, "source": None}


def save_checkpoint(timestamp: datetime | None = None, post_id: str | None = None, source: str | None = None):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    data = load_checkpoint()
    if timestamp is not None:
        data["last_timestamp"] = timestamp.isoformat()
    if post_id is not None:
        data["last_id"] = post_id
    if source is not None:
        data["source"] = source
    CHECKPOINT_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
