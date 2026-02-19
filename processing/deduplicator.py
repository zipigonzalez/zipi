"""
Deduplicación por SimHash/MinHash para near-duplicates.
"""
import hashlib
import logging
from typing import Iterable

logger = logging.getLogger(__name__)


def _shingles(text: str, k: int = 3) -> set[str]:
    """Genera k-shingles del texto (normalizado a minúsculas)."""
    text = text.lower().replace("\n", " ")
    if len(text) < k:
        return {text} if text else set()
    return {text[i : i + k] for i in range(len(text) - k + 1)}


def simhash(text: str, k: int = 3) -> int:
    """
    SimHash simple de 64 bits. Textos similares producen hashes cercanos (Hamming).
    """
    shingles = _shingles(text, k)
    if not shingles:
        return 0
    v = [0] * 64
    for s in shingles:
        h = int(hashlib.md5(s.encode("utf-8")).hexdigest(), 16) & ((1 << 64) - 1)
        for i in range(64):
            v[i] += 1 if (h >> i) & 1 else -1
    return sum(1 << i for i in range(64) if v[i] > 0)


def hamming(a: int, b: int) -> int:
    """Distancia de Hamming entre dos enteros (cantidad de bits distintos)."""
    x = a ^ b
    n = 0
    while x:
        n += 1
        x &= x - 1
    return n


def is_near_duplicate(
    text: str,
    existing_hashes: set[int],
    threshold: int = 3,
    k: int = 3,
) -> bool:
    """
    True si text es near-duplicate de alguno en existing_hashes
    (Hamming <= threshold).
    """
    h = simhash(text, k=k)
    for eh in existing_hashes:
        if hamming(h, eh) <= threshold:
            return True
    return False


def deduplicate_stream(
    items: Iterable[tuple[str, object]],
    key_fn=lambda x: x[0],
    threshold: int = 3,
) -> Iterable[object]:
    """
    Filtra items cuyo texto (key_fn) sea near-duplicate de uno ya emitido.
    key_fn(item) debe devolver el texto a comparar.
    """
    seen_hashes: set[int] = set()
    for item in items:
        text = key_fn(item)
        h = simhash(text or "")
        if any(hamming(h, eh) <= threshold for eh in seen_hashes):
            continue
        seen_hashes.add(h)
        yield item
