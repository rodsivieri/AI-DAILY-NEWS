from __future__ import annotations

import logging
from datetime import UTC, datetime

import feedparser

from .models import Article

logger = logging.getLogger(__name__)


def fetch_articles(sources: list[dict], max_per_source: int = 10) -> list[Article]:
    articles: list[Article] = []
    for source in sources:
        name = source.get("name", source.get("url", "unknown"))
        feed_url = source["url"]
        try:
            parsed = feedparser.parse(feed_url)
        except Exception:
            logger.warning("Failed to fetch feed %s", feed_url, exc_info=True)
            continue

        for entry in parsed.entries[:max_per_source]:
            articles.append(_entry_to_article(entry, name))

    return articles


def _entry_to_article(entry, source_name: str) -> Article:
    published = None
    published_parsed = entry.get("published_parsed")
    if published_parsed:
        published = datetime(*published_parsed[:6], tzinfo=UTC)

    return Article(
        title=entry.get("title", "Untitled"),
        url=entry.get("link", ""),
        source=source_name,
        published=published,
        summary=entry.get("summary", ""),
    )
