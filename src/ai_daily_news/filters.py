from __future__ import annotations

import re

from .models import Article


def filter_relevant(articles: list[Article], keywords: list[str]) -> list[Article]:
    if not keywords:
        return articles

    pattern = _build_pattern(keywords)
    return [article for article in articles if pattern.search(f"{article.title} {article.summary}")]


def _build_pattern(keywords: list[str]) -> re.Pattern[str]:
    # \b-anchored so short/ambiguous terms (e.g. "ai") match as whole words
    # ("new AI model") rather than as substrings ("email", "maintain").
    alternation = "|".join(re.escape(keyword) for keyword in keywords)
    return re.compile(rf"\b(?:{alternation})\b", re.IGNORECASE)
