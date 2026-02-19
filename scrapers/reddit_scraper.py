"""
Implementación del scraper de Reddit con ScrapiReddit (sin API key).
"""
import json
import logging
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Iterator

from .base_scraper import BaseScraper, RawPost
from .utils import backoff_delay

logger = logging.getLogger(__name__)


def _load_keywords() -> list[str]:
    path = Path(__file__).resolve().parent.parent / "config" / "keywords.json"
    if not path.exists():
        return ["seguro", "aseguradora", "extorsión", "estafa", "reclamo"]
    data = json.loads(path.read_text(encoding="utf-8"))
    queries = data.get("search_queries", [])
    if not queries:
        return ["seguro", "aseguradora"]
    return queries


class RedditScraper(BaseScraper):
    """
    Scraper de Reddit usando ScrapiReddit (pip install scrapi-reddit).
    Sin autenticación; delays configurables para respetar rate limits.
    """

    source_name = "reddit"

    def __init__(
        self,
        delay_seconds: float = 3,
        max_results_per_query: int = 1000,
        include_comments: bool = True,
        subreddits: list[str] | None = None,
        data_dir: Path | None = None,
    ):
        self.delay_seconds = delay_seconds
        self.max_results_per_query = max_results_per_query
        self.include_comments = include_comments
        self.subreddits = subreddits or ["argentina", "merval"]
        self._data_dir = data_dir

    def scrape(
        self,
        since: datetime | None = None,
        until: datetime | None = None,
        query: str | None = None,
        subreddit: str | None = None,
        max_results: int = 1000,
        **kwargs: Any,
    ) -> Iterator[RawPost]:
        until = until or datetime.now(timezone.utc)
        since = since or (until - timedelta(hours=26))
        queries = [query] if query else _load_keywords()
        subreddits_to_use = [subreddit] if subreddit else self.subreddits

        # Intento 1: ScrapiReddit si está instalado
        try:
            from scrapi_reddit import SearchConfig, scrape_search
            for q in queries:
                for sub in subreddits_to_use:
                    try:
                        config = SearchConfig(
                            query=q,
                            subreddit=sub or None,
                            sort="new",
                            time_filter="day",
                            max_results=min(max_results, self.max_results_per_query),
                            include_comments=self.include_comments,
                        )
                        for item in scrape_search(config):
                            post = self._item_to_raw_post(item, sub)
                            if post and (since <= post.created_utc <= until):
                                yield post
                    except Exception as e:
                        logger.warning("ScrapiReddit error query=%s sub=%s: %s", q, sub, e)
                    if self.delay_seconds > 0:
                        import time
                        time.sleep(self.delay_seconds)
            return
        except ImportError:
            pass

        # Fallback: API JSON pública de Reddit (sin scrapi-reddit)
        import time as _time
        import urllib.parse
        import requests
        from .utils import mobile_headers, fetch_with_backoff

        for sub in subreddits_to_use:
            for q in queries:
                url = (
                    f"https://www.reddit.com/r/{sub}/search.json"
                    f"?q={urllib.parse.quote(q)}&restrict_sr=on&sort=new&limit=25"
                )
                try:
                    resp = fetch_with_backoff(
                        lambda: requests.get(url, headers=mobile_headers(), timeout=15)
                    )
                    data = resp.json()
                    for child in data.get("data", {}).get("children", [])[: max_results]:
                        item = child.get("data", {})
                        post = self._item_to_raw_post(item, sub)
                        if post and (since <= post.created_utc <= until):
                            yield post
                except Exception as e:
                    logger.warning("Reddit JSON fallback error %s %s: %s", sub, q, e)
                if self.delay_seconds > 0:
                    _time.sleep(self.delay_seconds)

    def _item_to_raw_post(self, item: Any, subreddit: str) -> RawPost | None:
        """Convierte un resultado de ScrapiReddit a RawPost."""
        try:
            created = item.get("created_utc") or item.get("created")
            if isinstance(created, (int, float)):
                created = datetime.fromtimestamp(created, tz=timezone.utc)
            elif isinstance(created, str):
                from dateutil.parser import parse as parse_dt
                created = parse_dt(created).astimezone(timezone.utc)
            else:
                created = datetime.now(timezone.utc)

            body = item.get("selftext") or item.get("body") or ""
            title = item.get("title") or (body[:200] + "..." if len(body) > 200 else body) or None

            return RawPost(
                source="reddit",
                external_id=str(item.get("id", "")),
                title=title,
                body=body or (title or ""),
                author_id=item.get("author"),
                created_utc=created,
                score=item.get("score") if isinstance(item.get("score"), int) else None,
                num_comments=item.get("num_comments"),
                url=item.get("url"),
                metadata={"subreddit": subreddit, "permalink": item.get("permalink")},
            )
        except Exception as e:
            logger.debug("Skip item: %s", e)
            return None

    def health_check(self) -> bool:
        """Comprueba que ScrapiReddit responde (búsqueda mínima)."""
        try:
            from scrapi_reddit import SearchConfig, scrape_search
            config = SearchConfig(
                query="seguro",
                subreddit="argentina",
                sort="new",
                time_filter="day",
                max_results=1,
                include_comments=False,
            )
            next(iter(scrape_search(config)), None)
            return True
        except Exception as e:
            logger.warning("Reddit health check failed: %s", e)
            return False
