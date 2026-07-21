from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCES_PATH = REPO_ROOT / "config" / "sources.yaml"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "digests"


@dataclass
class Settings:
    sources_path: Path = DEFAULT_SOURCES_PATH
    output_dir: Path = DEFAULT_OUTPUT_DIR
    max_articles_per_source: int = 10
    max_articles_total: int = 25
    anthropic_api_key: str | None = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY"))
    smtp_host: str | None = field(default_factory=lambda: os.getenv("SMTP_HOST"))
    smtp_port: int = field(default_factory=lambda: int(os.getenv("SMTP_PORT", "587")))
    smtp_user: str | None = field(default_factory=lambda: os.getenv("SMTP_USER"))
    smtp_password: str | None = field(default_factory=lambda: os.getenv("SMTP_PASSWORD"))
    digest_recipients: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.digest_recipients:
            recipients = os.getenv("DIGEST_RECIPIENTS", "")
            self.digest_recipients = [r.strip() for r in recipients.split(",") if r.strip()]


def load_sources(path: Path = DEFAULT_SOURCES_PATH) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data.get("sources", [])


def load_keywords(path: Path = DEFAULT_SOURCES_PATH) -> list[str]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data.get("keywords", [])
