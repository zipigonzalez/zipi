"""
Clasificación de nivel de alerta según umbrales (early_warning, suspicious, crisis).
"""
from dataclasses import dataclass
from enum import Enum
from typing import Any

from config.settings import PROJECT_ROOT


class AlertLevel(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ScraperAlert:
    timestamp: str
    level: AlertLevel
    component: str
    message: str
    context: dict[str, Any]

    def should_notify(self) -> bool:
        return self.level in (AlertLevel.ERROR, AlertLevel.CRITICAL)


def _load_thresholds() -> dict[str, Any]:
    path = PROJECT_ROOT / "config" / "sentiment_thresholds.yaml"
    if not path.exists():
        return {}
    try:
        import yaml
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def classify_alert_level(
    mentions_24h: int,
    mentions_72h: int,
    avg_sentiment_compound: float,
    velocity_zscore: float = 0,
    regulators_mentioned: bool = False,
) -> AlertLevel:
    """
    Clasifica según especificación: early_warning, suspicious_pattern, potential_crisis.
    """
    t = _load_thresholds().get("alert_levels", {})
    ew = t.get("early_warning", {})
    sp = t.get("suspicious_pattern", {})
    cr = t.get("potential_crisis", {})

    if regulators_mentioned and (mentions_24h >= 3 or velocity_zscore >= 2):
        return AlertLevel.CRITICAL
    if velocity_zscore >= (cr.get("velocity_zscore_threshold") or 2.0):
        return AlertLevel.CRITICAL
    if mentions_24h >= (sp.get("min_mentions_24h") or 5) and avg_sentiment_compound <= (sp.get("sentiment_max") or -0.5):
        return AlertLevel.WARNING
    if mentions_72h >= (sp.get("min_mentions_72h") or 10) and avg_sentiment_compound <= (sp.get("sentiment_max") or -0.5):
        return AlertLevel.WARNING
    if (ew.get("min_mentions_24h") or 1) <= mentions_24h <= (ew.get("max_mentions_24h") or 3):
        return AlertLevel.INFO
    return AlertLevel.INFO
