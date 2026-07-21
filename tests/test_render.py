from datetime import date

from ai_daily_news.digest import Digest
from ai_daily_news.models import Article
from ai_daily_news.render import render_html, render_markdown


def test_render_markdown_includes_articles():
    digest = Digest(
        date=date(2026, 1, 1),
        articles=[
            Article(
                title="Test Title",
                url="https://example.com",
                source="Test",
                summary="A summary.",
            )
        ],
    )

    output = render_markdown(digest)

    assert "Test Title" in output
    assert "https://example.com" in output


def test_render_html_escapes_content():
    digest = Digest(
        date=date(2026, 1, 1),
        articles=[
            Article(title="<script>alert(1)</script>", url="https://example.com", source="Test")
        ],
    )

    output = render_html(digest)

    assert "<script>alert(1)</script>" not in output
