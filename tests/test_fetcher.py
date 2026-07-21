from types import SimpleNamespace

from ai_daily_news.fetcher import fetch_articles


def test_fetch_articles_parses_entries(monkeypatch):
    fake_feed = SimpleNamespace(
        entries=[
            {
                "title": "Big AI Breakthrough",
                "link": "https://example.com/breakthrough",
                "summary": "Something happened.",
                "published_parsed": (2026, 1, 1, 12, 0, 0, 0, 0, 0),
            }
        ]
    )

    monkeypatch.setattr("ai_daily_news.fetcher.feedparser.parse", lambda url: fake_feed)

    articles = fetch_articles([{"name": "Test Source", "url": "https://example.com/rss"}])

    assert len(articles) == 1
    assert articles[0].title == "Big AI Breakthrough"
    assert articles[0].source == "Test Source"
    assert articles[0].published is not None


def test_fetch_articles_handles_errors(monkeypatch):
    def _raise(url):
        raise RuntimeError("boom")

    monkeypatch.setattr("ai_daily_news.fetcher.feedparser.parse", _raise)

    articles = fetch_articles([{"name": "Broken", "url": "https://example.com/broken"}])

    assert articles == []


def test_fetch_articles_respects_max_per_source(monkeypatch):
    fake_feed = SimpleNamespace(
        entries=[
            {"title": f"Article {i}", "link": f"https://example.com/{i}"} for i in range(5)
        ]
    )

    monkeypatch.setattr("ai_daily_news.fetcher.feedparser.parse", lambda url: fake_feed)

    articles = fetch_articles(
        [{"name": "Test Source", "url": "https://example.com/rss"}], max_per_source=2
    )

    assert len(articles) == 2
