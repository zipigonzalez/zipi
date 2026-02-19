"""
Enriquecimiento de metadatos: temporales, subreddit, detección de aseguradoras.
"""
import re
from datetime import datetime
from typing import Any

from config.settings import PROJECT_ROOT


def _load_insurers() -> list[str]:
    path = PROJECT_ROOT / "config" / "keywords.json"
    if not path.exists():
        return ["Sancor", "Mapfre", "La Caja", "Allianz", "Zurich"]
    import json
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("insurers", [])


def enrich_metadata(raw: dict[str, Any], body: str, title: str | None) -> dict[str, Any]:
    """
    Añade metadatos: insurers_mentioned, has_fraud_terms, etc.
    """
    text = f"{title or ''} {body}".lower()
    insurers = _load_insurers()
    mentioned = [i for i in insurers if i.lower() in text]
    fraud_terms = ["extorsión", "estafa", "fraude", "chantaje", "timbo", "chamuyo"]
    has_fraud = any(t in text for t in fraud_terms)
    out = dict(raw)
    out["insurers_mentioned"] = mentioned
    out["has_fraud_terms"] = has_fraud
    out["word_count"] = len((body or "").split()) + len((title or "").split())
    return out
