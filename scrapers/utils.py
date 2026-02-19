"""
Rotación de proxies, headers, backoff exponencial.
"""
import random
import time
import logging
from typing import Any

logger = logging.getLogger(__name__)


def backoff_delay(attempt: int, base_delay: float = 2, max_delay: float = 60) -> float:
    """Backoff exponencial con jitter (±20%)."""
    delay = min(base_delay * (2 ** attempt) + random.uniform(0, 1), max_delay)
    jitter = delay * random.uniform(-0.2, 0.2)
    return max(0.5, delay + jitter)


def fetch_with_backoff(
    fetch_fn,
    *args,
    max_retries: int = 5,
    base_delay: float = 2,
    max_delay: float = 60,
    retry_on: tuple[int, ...] = (429, 500, 502, 503),
    **kwargs,
) -> Any:
    """
    Ejecuta fetch_fn con reintentos y backoff.
    fetch_fn debe devolver un objeto con .status_code (ej: requests.Response).
    """
    last_exception = None
    for attempt in range(max_retries):
        try:
            response = fetch_fn(*args, **kwargs)
            status = getattr(response, "status_code", None) or 200
            if status == 200:
                return response
            if status in retry_on:
                delay = backoff_delay(attempt, base_delay, max_delay)
                logger.warning("Retry %s/%s after %s (status=%s)", attempt + 1, max_retries, delay, status)
                time.sleep(delay)
            else:
                response.raise_for_status()
        except Exception as e:
            last_exception = e
            delay = backoff_delay(attempt, base_delay, max_delay)
            logger.warning("Retry %s/%s after %s: %s", attempt + 1, max_retries, delay, e)
            time.sleep(delay)
    raise last_exception or RuntimeError("Max retries exceeded")


def mobile_headers() -> dict[str, str]:
    """Headers tipo usuario móvil para reducir detección como bot."""
    return {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-AR,es;q=0.9,en-US;q=0.8,en;q=0.7",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }
