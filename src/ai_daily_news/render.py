from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .digest import Digest

TEMPLATES_DIR = Path(__file__).parent / "templates"

_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(enabled_extensions=("html",)),
    trim_blocks=True,
    lstrip_blocks=True,
)


def render_markdown(digest: Digest) -> str:
    template = _env.get_template("digest.md.j2")
    return template.render(digest=digest)


def render_html(digest: Digest) -> str:
    template = _env.get_template("digest.html")
    return template.render(digest=digest)
