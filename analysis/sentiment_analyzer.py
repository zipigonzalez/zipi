"""
Análisis de sentimiento en capas: VADER (rápido) + pysentimiento (español).
Ejecución local, sin APIs de pago.
"""
import logging
from typing import Any

logger = logging.getLogger(__name__)

# VADER (inglés; útil para mezcla de idiomas y emojis)
_vader: Any = None


def _get_vader():
    global _vader
    if _vader is None:
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            _vader = SentimentIntensityAnalyzer()
        except ImportError:
            logger.warning("vaderSentiment no instalado. pip install vaderSentiment")
    return _vader


# pysentimiento (español)
_pysent: Any = None


def _get_pysentimiento():
    global _pysent
    if _pysent is None:
        try:
            from pysentimiento import create_analyzer
            _pysent = create_analyzer(task="sentiment", lang="es")
        except Exception as e:
            logger.warning("pysentimiento no disponible: %s", e)
    return _pysent


def vader_scores(text: str) -> dict[str, float]:
    """Scores VADER: neg, neu, pos, compound [-1, 1]."""
    analyzer = _get_vader()
    if analyzer is None:
        return {"compound": 0.0, "neg": 0.0, "neu": 1.0, "pos": 0.0}
    return analyzer.polarity_scores(text)


def pysentimiento_label(text: str) -> str | None:
    """Etiqueta de pysentimiento: pos/neg/neu si está disponible."""
    analyzer = _get_pysentimiento()
    if analyzer is None:
        return None
    try:
        out = analyzer.predict(text)
        return getattr(out, "output", None) or (out[0] if isinstance(out, (list, tuple)) else str(out))
    except Exception as e:
        logger.debug("pysentimiento error: %s", e)
        return None


class SentimentAnalyzer:
    """
    Wrapper unificado: VADER siempre; pysentimiento para español cuando esté disponible.
    """

    def __init__(self, use_pysentimiento: bool = True):
        self.use_pysentimiento = use_pysentimiento and _get_pysentimiento() is not None

    def analyze(self, text: str) -> dict[str, Any]:
        """
        Devuelve dict con: label (pos/neg/neu), compound, vader_scores,
        pysentimiento_label (si use_pysentimiento), confidence.
        """
        if not (text or "").strip():
            return {
                "label": "neutral",
                "compound": 0.0,
                "vader_scores": {"compound": 0.0, "neg": 0.0, "neu": 1.0, "pos": 0.0},
                "pysentimiento_label": None,
                "confidence": 0.0,
            }
        vader = vader_scores(text)
        compound = vader.get("compound", 0.0)
        label = "positive" if compound >= 0.05 else "negative" if compound <= -0.05 else "neutral"
        ps_label = None
        if self.use_pysentimiento:
            ps_label = pysentimiento_label(text[:512])
            if ps_label:
                label = ps_label
        confidence = abs(compound)
        return {
            "label": label,
            "compound": compound,
            "vader_scores": vader,
            "pysentimiento_label": ps_label,
            "confidence": confidence,
        }


def get_sentiment(text: str, use_pysentimiento: bool = True) -> dict[str, Any]:
    """Función de conveniencia."""
    return SentimentAnalyzer(use_pysentimiento=use_pysentimiento).analyze(text)
