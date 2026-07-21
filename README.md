# AI Daily News

A small Python pipeline that fetches AI-related news from RSS feeds, optionally
summarizes each article with Claude, and builds a daily digest (Markdown +
HTML), optionally emailed out via SMTP.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env  # fill in ANTHROPIC_API_KEY / SMTP_* if you want those features
```

## Usage

Generate today's digest (writes `digests/YYYY-MM-DD.md`):

```bash
python -m ai_daily_news.main
```

Generate a digest for a specific date and email it (requires `SMTP_*` env vars):

```bash
python -m ai_daily_news.main --date 2026-07-21 --send-email
```

Feeds are configured in [`config/sources.yaml`](config/sources.yaml) — add,
remove, or reorder entries there. The same file's `keywords:` list filters
out fetched articles that aren't AI-related before they're summarized/
included in the digest; clear the list to disable filtering.

## Development

```bash
pytest          # run tests
ruff check .    # lint
```

A GitHub Actions workflow (`.github/workflows/daily-digest.yml`) runs the
pipeline on a daily schedule and commits the resulting digest back to the
`digests/` directory; `.github/workflows/ci.yml` runs lint + tests on every
push/PR.
