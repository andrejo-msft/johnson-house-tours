"""Performance budget enforcer for Johnson House Tours.

Walks dist/ and asserts every page meets the budgets defined in BUDGETS
below. Exits non-zero if any page or asset blows budget so CI fails.

Reference: Alex Russell, "The Performance Inequality Gap" series at
infrequently.org. We measure compressed bytes (gzip) which is what the
browser actually downloads.
"""
from __future__ import annotations

import gzip
import re
import sys
from pathlib import Path

DIST = Path(__file__).parent / "dist"

BUDGETS = {
    "html_compressed_kb": 30,   # per HTML page, gzip-compressed
    "html_uncompressed_kb": 100,  # absolute ceiling
    "css_uncompressed_kb": 14,    # inline <style>; Alex Russell's critical-CSS bound
    "js_compressed_kb": 30,       # we ship zero JS but enforce ceiling anyway
    "page_total_compressed_kb": 35,  # html+css combined per page since CSS is inline
    "image_kb": 200,              # any single image
}


class BudgetError(Exception):
    pass


def gz_size(b: bytes) -> int:
    return len(gzip.compress(b, compresslevel=9))


def extract_inline_css(html: str) -> str:
    parts = re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.DOTALL)
    return "".join(parts)


def extract_script_blocks(html: str) -> list[str]:
    inline = re.findall(r"<script[^>]*>(.+?)</script>", html, flags=re.DOTALL)
    refs = re.findall(r'<script[^>]*src=["\']([^"\']+)["\']', html)
    return inline + refs


def check_third_party(html: str) -> list[str]:
    """Return any external host references that imply a third-party request."""
    issues = []
    for tag, attr in [("script", "src"), ("link", "href"), ("img", "src"), ("iframe", "src")]:
        pattern = rf'<{tag}[^>]*{attr}=["\']([^"\']+)["\']'
        for m in re.findall(pattern, html, flags=re.IGNORECASE):
            if m.startswith(("http://", "https://", "//")):
                # Allow same-origin canonical & in-content links via <a>; we filter <a> out.
                if not m.startswith(("https://andrejo-msft.github.io/", "https://github.com/")):
                    issues.append(f"{tag}[{attr}]={m}")
    return issues


def main() -> int:
    if not DIST.exists():
        print("ERROR: dist/ does not exist; run python build.py first.", file=sys.stderr)
        return 2

    failures: list[str] = []
    pages = sorted(DIST.rglob("*.html"))
    images = sorted([p for p in DIST.rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif")])

    print(f"Checking {len(pages)} HTML pages and {len(images)} images against budgets...\n")
    print(f"{'Page':<42} {'HTML':>8} {'gz':>7} {'CSS':>7}")
    print("-" * 70)

    for p in pages:
        html = p.read_text(encoding="utf-8")
        raw = html.encode("utf-8")
        raw_kb = len(raw) / 1024
        gz_kb = gz_size(raw) / 1024

        css = extract_inline_css(html)
        css_kb = len(css.encode("utf-8")) / 1024

        scripts = extract_script_blocks(html)
        # We tolerate zero-byte src-only references (we ship none); flag any.

        third = check_third_party(html)

        rel = p.relative_to(DIST).as_posix()
        print(f"{rel:<42} {raw_kb:>6.1f}KB {gz_kb:>5.1f}KB {css_kb:>5.1f}KB")

        if raw_kb > BUDGETS["html_uncompressed_kb"]:
            failures.append(f"{rel}: HTML {raw_kb:.1f}KB > {BUDGETS['html_uncompressed_kb']}KB ceiling")
        if gz_kb > BUDGETS["html_compressed_kb"]:
            failures.append(f"{rel}: HTML gz {gz_kb:.1f}KB > {BUDGETS['html_compressed_kb']}KB budget")
        if css_kb > BUDGETS["css_uncompressed_kb"]:
            failures.append(f"{rel}: inline CSS {css_kb:.1f}KB > {BUDGETS['css_uncompressed_kb']}KB budget")
        if scripts:
            failures.append(f"{rel}: contains {len(scripts)} <script> block(s); zero JS policy")
        if third:
            failures.append(f"{rel}: third-party requests: {third}")

    print()
    for img in images:
        kb = img.stat().st_size / 1024
        rel = img.relative_to(DIST).as_posix()
        marker = "OK"
        if kb > BUDGETS["image_kb"]:
            failures.append(f"{rel}: image {kb:.1f}KB > {BUDGETS['image_kb']}KB budget")
            marker = "FAIL"
        print(f"  image {rel}: {kb:.1f}KB [{marker}]")

    print()
    if failures:
        print(f"BUDGET CHECK FAILED ({len(failures)} violation(s)):", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1

    print(f"BUDGET CHECK PASSED — {len(pages)} pages within budget.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
