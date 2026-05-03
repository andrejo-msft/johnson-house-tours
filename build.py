"""Johnson House Tours — static site builder.

Reads markdown sources from src/, applies templates/base.html, inlines
static/style.css into every page, writes everything to dist/.

No external runtime. Build deps: markdown + pyyaml.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

import markdown as md
import yaml

ROOT = Path(__file__).parent
SRC = ROOT / "src"
STATIC = ROOT / "static"
TEMPLATES = ROOT / "templates"
DIST = ROOT / "dist"

REPO_URL = "https://github.com/andrejo-msft/johnson-house-tours"
SITE_URL = "https://andrejo-msft.github.io/johnson-house-tours/"

NAV_KEYS = {"home": "/", "uk": "/uk-2026/", "house": "/house-tours", "about": "/about"}


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Extract YAML frontmatter between leading --- markers."""
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            meta = yaml.safe_load(text[4:end]) or {}
            body = text[end + 5 :]
            return meta, body
    return {}, text


def md_to_html(body: str) -> str:
    """Convert markdown to HTML with table + extra extensions."""
    return md.markdown(
        body,
        extensions=["tables", "fenced_code", "attr_list", "md_in_html", "sane_lists"],
        output_format="html5",
    )


def relpath_to_root(out_rel: Path) -> str:
    """Return relative path prefix from a page back to site root."""
    depth = len(out_rel.parts) - 1
    return "../" * depth if depth > 0 else ""


def nav_attr(active: str, key: str) -> str:
    return ' aria-current="page"' if active == key else ""


def build_breadcrumb(meta: dict, root: str) -> str:
    crumbs = meta.get("breadcrumb")
    if not crumbs:
        return ""
    parts = []
    for label, href in crumbs:
        if href:
            href_full = href if href.startswith("http") else f"{root}{href.lstrip('/')}"
            parts.append(f'<a href="{href_full}">{label}</a>')
        else:
            parts.append(label)
    return f'    <p class="crumb">{" / ".join(parts)}</p>\n'


def build_edit_link(src_rel: Path) -> str:
    posix = src_rel.as_posix()
    url = f"{REPO_URL}/edit/main/src/{posix}"
    return (
        f'    <a class="edit-link" href="{url}" rel="noopener">'
        f"✎ Edit this page on GitHub</a>\n"
    )


def render_page(src_path: Path, css: str, template: str) -> tuple[Path, str]:
    """Render a single markdown file. Returns (output relative path, html)."""
    text = src_path.read_text(encoding="utf-8")
    meta, body_md = parse_frontmatter(text)
    body_html = md_to_html(body_md)

    rel = src_path.relative_to(SRC)
    # Map src/foo.md -> dist/foo.html ; src/dir/index.md -> dist/dir/index.html
    out_rel = rel.with_suffix(".html")
    root = relpath_to_root(out_rel)

    title = meta.get("title", src_path.stem.replace("-", " ").title())
    description = meta.get("description", "Johnson House Tours")
    active = meta.get("active", "")

    canonical = SITE_URL + out_rel.as_posix()
    breadcrumb = build_breadcrumb(meta, root)
    edit_link = build_edit_link(rel) if meta.get("edit", True) else ""

    html = template.format(
        title=title,
        description=description,
        canonical=canonical,
        css=css,
        root=root,
        nav_home=nav_attr(active, "home"),
        nav_uk=nav_attr(active, "uk"),
        nav_house=nav_attr(active, "house"),
        nav_about=nav_attr(active, "about"),
        breadcrumb=breadcrumb,
        body=body_html,
        edit_link=edit_link,
    )
    return out_rel, html


def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    css = (STATIC / "style.css").read_text(encoding="utf-8")
    # Strip CSS comments + collapse whitespace to keep budget tight.
    css_min = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    css_min = re.sub(r"\s+", " ", css_min).strip()
    template = (TEMPLATES / "base.html").read_text(encoding="utf-8")

    pages = sorted(SRC.rglob("*.md"))
    for src_path in pages:
        out_rel, html = render_page(src_path, css_min, template)
        out_path = DIST / out_rel
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding="utf-8")
        print(f"  built {out_rel.as_posix()} ({len(html):,} bytes)")

    # No JS to copy. No images yet. .nojekyll so GH Pages serves all paths verbatim.
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    print(f"\nBuilt {len(pages)} pages -> {DIST}")


if __name__ == "__main__":
    main()
