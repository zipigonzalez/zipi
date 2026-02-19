"""
Entry point del pipeline diario: scraping → procesamiento → análisis → persistencia.
Ejecutar: python -m scheduling.daily_job
O programar a 02:00 ART vía cron / Task Scheduler.
"""
import hashlib
import json
import logging
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Asegurar que el proyecto esté en el path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import ensure_dirs, RAW_DIR, PROCESSED_DIR, SCRAPER_DELAY, LOG_DIR
from scrapers.reddit_scraper import RedditScraper
from scrapers.base_scraper import RawPost
from processing.cleaner import clean_text, normalize_for_sentiment
from processing.validators import validate_raw_post
from processing.deduplicator import deduplicate_stream
from analysis.sentiment_analyzer import SentimentAnalyzer
from storage.checkpoint import load_checkpoint, save_checkpoint
from storage.database import get_engine, save_raw_batch, save_processed_batch
from storage.parquet_manager import write_processed_parquet, write_sentiment_parquet

# Logging
ensure_dirs()
LOG_DIR.mkdir(parents=True, exist_ok=True)
log_file = LOG_DIR / "scraper.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("daily_job")


def raw_to_dict(p: RawPost) -> dict:
    return {
        "source": p.source,
        "external_id": p.external_id,
        "title": p.title,
        "body": p.body,
        "author_id": p.author_id,
        "created_utc": p.created_utc,
        "score": p.score,
        "num_comments": p.num_comments,
        "url": p.url,
        "metadata": p.metadata or {},
    }


def run():
    logger.info("Inicio pipeline diario")
    ensure_dirs()
    until = datetime.now(timezone.utc)
    since = until - timedelta(hours=26)
    checkpoint = load_checkpoint()

    # --- Scraping Reddit ---
    scraper = RedditScraper(delay_seconds=SCRAPER_DELAY)
    raw_posts: list[RawPost] = []
    for post in scraper.scrape(since=since, until=until):
        if validate_raw_post(post):
            raw_posts.append(post)
    logger.info("Reddit: %s posts capturados", len(raw_posts))

    # Guardar crudos en JSON (por fecha) y en DB
    today = until.strftime("%Y/%m/%d")
    raw_dir = RAW_DIR / "reddit" / today
    raw_dir.mkdir(parents=True, exist_ok=True)
    raw_path = raw_dir / "posts.jsonl"
    with open(raw_path, "w", encoding="utf-8") as f:
        for p in raw_posts:
            d = raw_to_dict(p)
            d["created_utc"] = (d["created_utc"].isoformat() if hasattr(d["created_utc"], "isoformat") else str(d["created_utc"]))
            f.write(json.dumps(d, ensure_ascii=False) + "\n")

    engine = get_engine()
    if engine:
        def raw_iter():
            for p in raw_posts:
                d = raw_to_dict(p)
                yield d
        save_raw_batch(engine, raw_iter())

    # Deduplicar y procesar
    def text_key(item):
        p = item if isinstance(item, RawPost) else item
        return (p.body or "") + (p.title or "")

    processed = []
    analyzer = SentimentAnalyzer(use_pysentimiento=True)
    for post in deduplicate_stream(raw_posts, key_fn=text_key):
        body_clean = normalize_for_sentiment((post.body or "") + " " + (post.title or ""))
        sent = analyzer.analyze(body_clean)
        author_hash = hashlib.sha256(f"{post.author_id or ''}salt".encode()).hexdigest()[:16] if post.author_id else None
        processed.append({
            "external_id": post.external_id,
            "source": post.source,
            "body_cleaned": body_clean,
            "sentiment_label": sent.get("label", "neutral"),
            "sentiment_compound": sent.get("compound", 0.0),
            "sentiment_scores": sent,
            "created_utc": post.created_utc,
            "metadata": {**(post.metadata or {}), "author_id_hash": author_hash},
        })

    if engine and processed:
        save_processed_batch(engine, processed)
    write_processed_parquet(processed)
    write_sentiment_parquet(processed)

    if raw_posts:
        last = max(raw_posts, key=lambda p: p.created_utc)
        save_checkpoint(timestamp=last.created_utc, post_id=last.external_id, source="reddit")

    logger.info("Pipeline finalizado. Procesados: %s", len(processed))
    return len(processed)


if __name__ == "__main__":
    run()
