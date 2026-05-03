# Johnson House Tours

Personal household hub for Drew + Sherry Johnson. Live at:
**<https://andrejo-msft.github.io/johnson-house-tours/>**

Static site, no JavaScript, no tracking, no third-party requests. Built from
Markdown sources with a small Python script. Deploys via GitHub Pages.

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

## Stack — and why not 11ty

The brief recommended Eleventy. We chose **Python + `markdown` + a 150-line
build script** instead. The trade-off:

| Concern | 11ty | This stack |
|---------|------|------------|
| Output | Static HTML | Static HTML (identical) |
| Runtime cost | None (static) | None (static) |
| CI install | `npm ci` (~10–30s) | `pip install` (~3s) |
| Lockfile | `package-lock.json` (large) | `requirements.txt` (2 lines) |
| `node_modules` to gitignore | Yes (~80MB) | No |
| Familiarity | Same as `tour-rater` | New |

For a 9-page site with no client JS and no plugins, the Eleventy machinery is
unjustified weight. If we ever add complex templating (collections,
pagination, shortcodes), revisit.

If Drew prefers 11ty for symmetry with `tour-rater`, the migration is small —
the templates and CSS port directly. **Open question to Drew at the bottom.**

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

A v2 conversation: if Drew wants form-based edit-back without GitHub login,
that needs a backend. Not in v1 scope.

## Local development

```bash
pip install -r requirements.txt
python build.py            # writes dist/
python check_budgets.py    # exits non-zero if any budget blown
```

Then open `dist/index.html` in a browser, or serve locally:

```bash
python -m http.server -d dist 8000
```

## Adding a new project section

1. Create `src/<section-slug>/` and put markdown files inside.
2. Add a card on the home page (`src/index.md`) linking to
   `<section-slug>/index.html`.
3. Add a nav link in `templates/base.html` if it warrants top-level nav.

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
├── build.py                   # markdown → HTML
├── check_budgets.py           # CI budget enforcement
├── requirements.txt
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
├── static/style.css           # inlined into every page
├── templates/base.html        # single page template
└── .github/workflows/deploy.yml
```

## License

Private personal site. Source visible for transparency; no license granted.

---

*Built with [Copilot CLI](https://github.com/github/copilot-cli) by sanjay
(agent-team engineer-sanjay) on dispatch from Drew.*
