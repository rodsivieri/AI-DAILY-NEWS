from __future__ import annotations

import argparse
import logging
from datetime import date

from .config import Settings, load_keywords, load_sources
from .digest import build_digest
from .emailer import send_digest_email
from .fetcher import fetch_articles
from .filters import filter_relevant
from .render import render_html, render_markdown
from .summarizer import summarize_articles

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def generate_digest(settings: Settings, for_date: date) -> tuple[str, str]:
    sources = load_sources(settings.sources_path)
    keywords = load_keywords(settings.sources_path)
    articles = fetch_articles(sources, max_per_source=settings.max_articles_per_source)
    articles = filter_relevant(articles, keywords)
    articles = summarize_articles(articles, settings.anthropic_api_key)
    digest = build_digest(articles, for_date, max_total=settings.max_articles_total)

    return render_markdown(digest), render_html(digest)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the AI Daily News digest.")
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    parser.add_argument(
        "--send-email", action="store_true", help="Send the digest via SMTP if configured."
    )
    args = parser.parse_args()

    settings = Settings()
    markdown, html = generate_digest(settings, args.date)

    settings.output_dir.mkdir(parents=True, exist_ok=True)
    output_path = settings.output_dir / f"{args.date.isoformat()}.md"
    output_path.write_text(markdown, encoding="utf-8")
    logger.info("Wrote digest to %s", output_path)

    if args.send_email:
        sent = send_digest_email(
            subject=f"AI Daily News — {args.date.isoformat()}",
            html_body=html,
            settings=settings,
        )
        logger.info("Email sent: %s", sent)


if __name__ == "__main__":
    main()
