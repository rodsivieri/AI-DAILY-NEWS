from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from .models import Article

if TYPE_CHECKING:
    import anthropic

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-sonnet-5"

SUMMARY_PROMPT = """Summarize the following AI news article in 2-3 sentences \
for a daily digest reader.

Title: {title}
Source: {source}
Content: {summary}
"""


def summarize_articles(articles: list[Article], api_key: str | None) -> list[Article]:
    if not api_key:
        logger.info("No ANTHROPIC_API_KEY set; skipping LLM summarization.")
        return articles

    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    for article in articles:
        if not article.summary:
            continue
        try:
            article.summary = _summarize_one(client, article)
        except Exception:
            logger.warning("Summarization failed for %s", article.url, exc_info=True)

    return articles


def _summarize_one(client: anthropic.Anthropic, article: Article) -> str:
    response = client.messages.create(
        model=DEFAULT_MODEL,
        max_tokens=200,
        messages=[
            {
                "role": "user",
                "content": SUMMARY_PROMPT.format(
                    title=article.title, source=article.source, summary=article.summary
                ),
            }
        ],
    )
    return "".join(block.text for block in response.content if block.type == "text").strip()
