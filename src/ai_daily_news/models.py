from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Article:
    title: str
    url: str
    source: str
    published: datetime | None = None
    summary: str = ""
    tags: list[str] = field(default_factory=list)

    @property
    def dedup_key(self) -> str:
        return self.url.split("?")[0].rstrip("/")
