from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, date, datetime

from .models import Article

_MIN_DATETIME = datetime.min.replace(tzinfo=UTC)


@dataclass
class Digest:
    date: date
    articles: list[Article] = field(default_factory=list)


def build_digest(articles: list[Article], for_date: date, max_total: int = 25) -> Digest:
    deduped = _dedupe(articles)
    ranked = sorted(deduped, key=lambda a: a.published or _MIN_DATETIME, reverse=True)
    return Digest(date=for_date, articles=ranked[:max_total])


def _dedupe(articles: list[Article]) -> list[Article]:
    seen: set[str] = set()
    result = []
    for article in articles:
        key = article.dedup_key
        if key in seen:
            continue
        seen.add(key)
        result.append(article)
    return result
