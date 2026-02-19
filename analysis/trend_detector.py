"""
Detección de anomalías en series temporales (z-score, umbrales de alerta).
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any

logger = logging.getLogger(__name__)


def zscore(value: float, mean: float, std: float) -> float:
    if std <= 0:
        return 0.0
    return (value - mean) / std


def detect_volume_anomaly(
    series: list[tuple[datetime, float]],
    window_days: int = 30,
    threshold: float = 3.0,
) -> bool:
    """
    True si el último valor es anómalo (z-score > threshold) respecto a la ventana.
    series: [(timestamp, value), ...] ordenado por tiempo.
    """
    if len(series) < window_days + 1:
        return False
    values = [v for _, v in series[-window_days - 1 :]]
    last_val = values[-1]
    prev = values[:-1]
    mean = sum(prev) / len(prev)
    variance = sum((x - mean) ** 2 for x in prev) / max(1, len(prev) - 1)
    std = variance ** 0.5
    return abs(zscore(last_val, mean, std)) > threshold


def detect_sentiment_shift(
    recent_positive_ratio: float,
    baseline_positive_ratio: float,
    change_threshold: float = 0.20,
) -> bool:
    """Alerta si la proporción positiva cambió más de 20% en 48h."""
    return abs(recent_positive_ratio - baseline_positive_ratio) >= change_threshold
