"""
Normalización de texto para español rioplatense: codificación, URLs, menciones,
abreviaturas y regionalismos según especificación.
"""
import re
import unicodedata
from typing import Optional

# Abreviaturas coloquiales → expansión
ABBREV_MAP = {
    "q": "que",
    "xq": "porque",
    "pq": "porque",
    "tb": "también",
    "tmb": "también",
    "xd": "",
    "x": "por",
    "d": "de",
    "k": "que",
    "salu2": "saludos",
    "bn": "bien",
    "xfa": "por favor",
    "pf": "por favor",
    "np": "no problema",
    "nq": "no quiero",
    "qcy": "que se yo",
    "tkm": "te quiero mucho",
    "tqm": "te quiero mucho",
}


def _normalize_encoding(text: str) -> str:
    """UTF-8 consistente, NFC para caracteres combinados."""
    if not isinstance(text, str):
        text = str(text, errors="replace")
    return unicodedata.normalize("NFC", text.strip())


def _replace_urls(text: str) -> str:
    """Reemplaza URLs por token <URL>."""
    url_pattern = re.compile(
        r"https?://[^\s]+|www\.[^\s]+",
        re.IGNORECASE,
    )
    return url_pattern.sub("<URL>", text)


def _replace_mentions(text: str) -> str:
    """Reemplaza @usuario o /u/usuario por <USER>."""
    text = re.sub(r"@\w+", "<USER>", text, flags=re.IGNORECASE)
    text = re.sub(r"/u/\w+", "<USER>", text, flags=re.IGNORECASE)
    return text


def _normalize_whitespace(text: str) -> str:
    """Elimina espacios múltiples, preserva un salto de línea significativo."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _expand_abbrevs(text: str) -> str:
    """Expande abreviaturas coloquiales (solo palabras completas)."""
    words = text.split()
    out = []
    for w in words:
        lower = w.lower()
        if lower in ABBREV_MAP:
            replacement = ABBREV_MAP[lower]
            if replacement:
                out.append(replacement)
        else:
            out.append(w)
    return " ".join(out)


def clean_text(
    text: str,
    replace_urls: bool = True,
    replace_mentions: bool = True,
    expand_abbrevs: bool = True,
    normalize_unicode: bool = True,
) -> str:
    """
    Limpia y normaliza texto para almacenamiento y análisis.
    Preserva emojis y puntuación repetida (relevante para VADER).
    """
    if not text or not isinstance(text, str):
        return ""
    if normalize_unicode:
        text = _normalize_encoding(text)
    if replace_urls:
        text = _replace_urls(text)
    if replace_mentions:
        text = _replace_mentions(text)
    text = _normalize_whitespace(text)
    if expand_abbrevs:
        text = _expand_abbrevs(text)
    return text


def normalize_for_sentiment(text: str) -> str:
    """
    Versión para análisis de sentimiento: misma limpieza pero sin expandir
    abreviaturas que puedan alterar carga (opcional). Por defecto igual que clean_text.
    """
    return clean_text(
        text,
        replace_urls=True,
        replace_mentions=True,
        expand_abbrevs=True,
        normalize_unicode=True,
    )
