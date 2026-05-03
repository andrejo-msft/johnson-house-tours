# Johnson House Tours

Personal household hub for Drew + Sherry Johnson. Live at:
**<https://andrejo-msft.github.io/johnson-house-tours/>**

Static site, no JavaScript, no tracking, no third-party requests. Built from
Markdown sources with [Eleventy (11ty)](https://www.11ty.dev/) and a single
Nunjucks layout. Deploys via GitHub Pages.

## Sections

- **UK · September 2026** — two-week trip itinerary (London + Cumbria),
  source: Mira's v3 final-draft.
- **House Tours** — placeholder; links out to the existing
  [`tour-rater`](https://andrejo-msft.github.io/tour-rater/profiles/) site
  for now. Migration is a separate, future decision.

## Performance budget (enforced by CI)

This site is built to load fast on a slow phone on a slow network. Reference:
Alex Russell, *The Performance Inequality Gap* series at infrequently.org.

| Budget | Limit | Why |
|--------|-------|-----|
| HTML per page (gzipped) | ≤ 30 KB | One TCP slow-start window |
| Inline CSS | ≤ 14 KB | Single round-trip critical CSS |
| JavaScript | 0 KB | We ship none |
| Web fonts | None | System font stack only |
| Third-party requests | 0 | No analytics, ads, CDN fonts |
| Image (any single) | ≤ 200 KB | AVIF preferred; responsive `srcset` |

`check_budgets.py` enforces these on every push. **A PR that blows budget
cannot merge.** This is intentional discipline — most sites get slow because
the budget is implicit.

## Stack

11ty (Eleventy) v3 with Nunjucks templates. Zero client JS by default —
11ty emits static HTML and we never opt back in. CSS is read from
`static/style.css` at build time, minified, and inlined into every page via a
single `<style>` tag — no external stylesheet, no FOUC, one HTTP request per
page.

The budget enforcer (`check_budgets.py`) stays in Python. It is 120 lines of
stdlib-only code — no install step beyond `actions/setup-python@v5` in CI —
and porting it would have been pure churn for no functional gain.

Tool symmetry with [`tour-rater`](https://github.com/andrejo-msft/tour-rater)
is the reason for picking Node/11ty here even though the site is small.

## Edit-back path (tablet-friendly)

Every rendered page has an **✎ Edit this page on GitHub** link at the bottom
that opens the GitHub web editor on the underlying `.md` source. The web
editor works fine on iPad and Android tablets:

1. Tap **Edit this page on GitHub**
2. Sign in (one-time per device)
3. Edit the markdown text
4. Tap **Commit changes**
5. CI rebuilds and redeploys in ~60 seconds

Pages like the [Booking Checklist](src/uk-2026/booking-checklist.md) round-trip
cleanly through GitHub edits — emoji status markers (`🚨 / 🗓 / ✅`) survive.

## Local development

Prereqs: Node.js LTS (tested with 24.x) and Python 3.12+ (for the budget
check).

```bash
npm ci                     # install eleventy
npm run build              # writes dist/  (alias for `npx eleventy`)
python check_budgets.py    # exits non-zero if any budget blown
```

Then open `dist/index.html` in a browser, or serve locally with the built-in
11ty dev server:

```bash
npm run serve              # eleventy --serve, live reload on src/ edits
```

## Adding a new project section

1. Create `src/<section-slug>/` and put markdown files inside. Each `.md`
   file is rendered to `dist/<section-slug>/<file>.html` (URLs preserve the
   `.html` extension — no pretty-URL rewriting).
2. Add a card on the home page (`src/index.md`) linking to
   `<section-slug>/index.html`.
3. Add a nav link in `_includes/base.njk` if it warrants top-level nav.

Push to `main`. CI builds, checks budgets, deploys.

## Markdown frontmatter schema

Every `.md` file under `src/` may have YAML frontmatter:

```yaml
---
title: Page Title              # required for <title> tag
description: One-line summary  # for <meta description>
active: home|uk|house|about    # which nav link gets aria-current
breadcrumb:
  - ["Home", "/"]
  - ["UK 2026", "uk-2026/"]
  - ["This Page", null]        # null = current page, no link
edit: true                     # default; set false to hide edit link
---
```

## Project layout

```
johnson-house-tours/
├── README.md                  # this file
├── package.json               # eleventy v3 pinned
├── package-lock.json
├── .eleventy.js               # 11ty config: layout, permalinks, inlined CSS
├── check_budgets.py           # CI budget enforcement (stdlib Python)
├── src/                       # markdown sources
│   ├── index.md
│   ├── about.md
│   ├── house-tours.md
│   └── uk-2026/
│       ├── index.md           # constraint snapshot + section nav
│       ├── london.md
│       ├── cumbria.md
│       ├── travel-days.md
│       ├── booking-checklist.md
│       └── open-items.md
├── _includes/base.njk         # single Nunjucks layout
├── static/style.css           # inlined into every page at build time
└── .github/workflows/deploy.yml
```

## License

Private personal site. Source visible for transparency; no license granted.

---

*Built with [Copilot CLI](https://github.com/github/copilot-cli) by sanjay
(agent-team engineer-sanjay) on dispatch from Drew.*
