# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

AI Daily News is a Python pipeline that fetches AI-related articles from RSS
feeds, optionally summarizes each one with the Claude API, ranks/dedupes them
into a daily `Digest`, and renders that digest to Markdown and HTML. The
Markdown file is written to `digests/YYYY-MM-DD.md`; the HTML rendering can
optionally be emailed via SMTP. A scheduled GitHub Actions workflow runs the
whole pipeline once a day and commits the resulting digest back to the repo.

## Commands

```bash
# Setup (first time)
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # fill in ANTHROPIC_API_KEY / SMTP_* to enable those features

# Run
python -m ai_daily_news.main                              # generate today's digest
python -m ai_daily_news.main --date 2026-07-21             # generate for a specific date
python -m ai_daily_news.main --send-email                  # also email it (needs SMTP_* env vars)

# Test / lint
pytest                                   # run the full test suite
pytest tests/test_digest.py::test_build_digest_dedupes_by_url   # run a single test
ruff check .                             # lint
ruff check --fix .                       # lint with autofix
```

There is no separate build step or type checker configured; `ruff` is the only
linter (`pyproject.toml` `[tool.ruff]`), and `pytest` config lives in
`[tool.pytest.ini_options]` (it adds `src/` to `pythonpath`, so tests import
`ai_daily_news` directly without an editable install — but `pip install -e .`
is still needed to run the CLI/workflows).

## Architecture

Code lives under `src/ai_daily_news/` (src-layout package). The pipeline is a
straight-line sequence of pure-ish stages, each in its own module, wired
together in `main.py::generate_digest`:

1. **`config.py`** — `Settings` dataclass reads everything from environment
   variables (via `.env`, loaded through `python-dotenv`): API keys, SMTP
   creds, recipients, and per-run limits. `load_sources()` reads the feed list
   from `config/sources.yaml`.
2. **`fetcher.py`** — `fetch_articles(sources, max_per_source)` pulls each RSS
   feed with `feedparser` and converts entries into `Article` objects
   (`models.py`). Per-feed fetch failures are caught and logged, not raised,
   so one broken feed doesn't kill the run.
3. **`filters.py`** — `filter_relevant(articles, keywords)` drops articles
   whose title+summary don't contain any configured keyword before they reach
   the (paid) summarization step. Matching is `\b`-word-boundary regex, not
   plain substring — this matters because several keywords (`ai`, `llm`) are
   short enough to false-positive inside ordinary words (`email`, `maintain`)
   under naive substring matching. An empty keyword list disables filtering.
4. **`summarizer.py`** — `summarize_articles(articles, api_key)` optionally
   rewrites each article's summary using the Claude API (`anthropic` SDK,
   model in `DEFAULT_MODEL`). If no API key is configured, this is a no-op
   passthrough — the pipeline works without an Anthropic key.
5. **`digest.py`** — `build_digest(articles, for_date, max_total)` dedupes
   articles by URL (stripping query strings, via `Article.dedup_key`), sorts
   newest-first, and truncates to `max_total`, producing a `Digest` object.
6. **`render.py`** — renders a `Digest` through Jinja2 templates in
   `templates/`: `digest.md.j2` for the Markdown file, `digest.html` for the
   emailed HTML. **Note:** the HTML template intentionally has no `.j2`
   extension — Jinja's `select_autoescape` decides whether to autoescape based
   on the template *name's* extension, and only `digest.html` triggers HTML
   escaping. If you add more HTML templates, keep them extensionless (or
   `.html`), not `.html.j2`, or output will no longer be escaped.
7. **`emailer.py`** — `send_digest_email(...)` sends the rendered HTML over
   SMTP; it silently no-ops (returns `False`, logs) if SMTP isn't fully
   configured, mirroring the summarizer's optional-dependency pattern.
8. **`main.py`** — CLI entry point (`argparse`): wires the stages together,
   writes the Markdown digest to disk, and optionally triggers the email
   send.

Two optional integrations (Claude summarization, SMTP email) are designed to
degrade gracefully to a no-op when unconfigured, rather than erroring — keep
that pattern when extending them, since local dev and CI often run without
those secrets set.

Feed sources *and* the relevance keyword list are data, not code — edit
`config/sources.yaml` (`sources:` and `keywords:` keys), not `fetcher.py` or
`filters.py`, to change them. The seeded feed list mixes general tech and
AI-specific sources; the keyword filter is what keeps non-AI articles (e.g.
unrelated TechCrunch/Verge stories) out of the digest.

## CI / automation

- `.github/workflows/ci.yml` runs `ruff check .` and `pytest` on every push
  to `main` and on PRs.
- `.github/workflows/daily-digest.yml` runs on a daily cron
  (`workflow_dispatch` also available for manual runs), executes
  `python -m ai_daily_news.main --send-email`, and commits any new file under
  `digests/` back to the repo. It reads `ANTHROPIC_API_KEY` and `SMTP_*` from
  repo secrets — both are optional; the run still succeeds without them
  (see graceful-degradation note above).
