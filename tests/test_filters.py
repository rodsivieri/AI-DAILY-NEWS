from ai_daily_news.filters import filter_relevant
from ai_daily_news.models import Article


def _article(title: str = "", summary: str = "") -> Article:
    return Article(title=title, url=f"https://example.com/{title}", source="Test", summary=summary)


def test_filter_relevant_keeps_matching_title():
    articles = [_article(title="New AI model announced")]

    result = filter_relevant(articles, keywords=["ai"])

    assert result == articles


def test_filter_relevant_keeps_matching_summary():
    articles = [_article(title="Quarterly earnings", summary="The company uses machine learning.")]

    result = filter_relevant(articles, keywords=["machine learning"])

    assert result == articles


def test_filter_relevant_drops_non_matching():
    articles = [_article(title="Local weather update", summary="Rain expected tomorrow.")]

    result = filter_relevant(articles, keywords=["ai", "machine learning"])

    assert result == []


def test_filter_relevant_is_case_insensitive():
    articles = [_article(title="OPENAI ships a new feature")]

    result = filter_relevant(articles, keywords=["openai"])

    assert result == articles


def test_filter_relevant_does_not_match_ai_as_substring():
    articles = [_article(title="Please maintain the email domain settings")]

    result = filter_relevant(articles, keywords=["ai"])

    assert result == []


def test_filter_relevant_with_no_keywords_keeps_everything():
    articles = [_article(title="Anything at all")]

    result = filter_relevant(articles, keywords=[])

    assert result == articles
