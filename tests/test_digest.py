from datetime import UTC, date, datetime

from ai_daily_news.digest import build_digest
from ai_daily_news.models import Article


def _article(url: str, published: datetime | None = None) -> Article:
    return Article(title=f"Article {url}", url=url, source="Test", published=published)


def test_build_digest_dedupes_by_url():
    articles = [
        _article("https://example.com/a?utm=1"),
        _article("https://example.com/a"),
        _article("https://example.com/b"),
    ]

    digest = build_digest(articles, for_date=date(2026, 1, 1))

    assert len(digest.articles) == 2


def test_build_digest_orders_newest_first():
    older = _article("https://example.com/old", datetime(2026, 1, 1, tzinfo=UTC))
    newer = _article("https://example.com/new", datetime(2026, 1, 2, tzinfo=UTC))

    digest = build_digest([older, newer], for_date=date(2026, 1, 2))

    assert digest.articles[0].url == newer.url


def test_build_digest_respects_max_total():
    articles = [_article(f"https://example.com/{i}") for i in range(5)]

    digest = build_digest(articles, for_date=date(2026, 1, 1), max_total=2)

    assert len(digest.articles) == 2
