---
title: About
description: How this site is built, how to edit it from a tablet, and the performance budget.
active: about
breadcrumb:
  - ["Home", "/"]
  - ["About", null]
---

# About this site

Johnson House Tours is a static website. There is no database, no login, no JavaScript framework, no analytics, no third-party fonts, no tracking pixels. The pages you read are HTML files generated from Markdown sources by a small Python build script.

## Editing from a tablet

Every page on this site has an **✎ Edit this page on GitHub** link at the bottom. That link opens GitHub's web editor for the underlying Markdown file. The web editor works fine on iPad and Android tablets:

1. Tap **Edit this page on GitHub** at the bottom of the page you want to change.
2. GitHub will ask you to sign in (one-time on a new device).
3. Make your edits in the textbox. Markdown is just regular text — `**bold**`, `[link text](https://...)`, lists with `-` at the start of the line.
4. Scroll to the bottom and tap **Commit changes**. Use the default commit message or write your own.
5. The site rebuilds and redeploys automatically within ~60 seconds.

### Checkboxes

Pages like the [Booking Checklist](uk-2026/booking-checklist.html) use a custom checklist style. To mark something done, edit the page and add `done` to the line, or just rewrite the line to start with a checkmark — both work and round-trip cleanly through the GitHub editor.

## Performance budget

This site is built to load fast on a slow network on a slow phone. Specifically:

| Budget | Limit | Why |
|--------|-------|-----|
| HTML per page (gzipped) | ≤ 30 KB | Fits in one TCP slow-start window |
| Inline CSS | ≤ 14 KB | Single round-trip critical CSS (Alex Russell's bound) |
| JavaScript | 0 KB | We ship none. Content pages do not need it. |
| Web fonts | None | System font stack only — instant first paint |
| Third-party requests | 0 | No analytics, no ad networks, no CDN fonts |
| Image (any single) | ≤ 200 KB | AVIF preferred; responsive `srcset` |

These budgets are enforced by `check_budgets.py`, which runs in CI. **A pull request that blows budget cannot merge.** This is intentional discipline — most sites get slow because the budget is implicit, so it is always exceeded.

## Adding a new section

Three steps to add a new project section (e.g., "Garden 2027"):

1. Create `src/<section-slug>/` and put markdown files inside.
2. Add a card on the home page (`src/index.md`) linking to `<section-slug>/index.html`.
3. Add a nav link in `templates/base.html` if it deserves top-level navigation.

Push to `main`. CI will build, check budgets, and deploy.

## What this site deliberately does not do

- **No SPA framework** (no React, Vue, Next, Astro). Static HTML loads faster and is more durable.
- **No build-time JavaScript bundler.** A 150-line Python script is the entire build.
- **No comments, no analytics, no auth.** The audience is the household and a small group of trip collaborators.
- **No edit-back form.** GitHub web editor on tablet handles 100% of v1 needs. A custom edit-back UI is a v2 conversation if Drew wants form-style editing without GitHub login.

## Source code

Everything is at [github.com/andrejo-msft/johnson-house-tours](https://github.com/andrejo-msft/johnson-house-tours).
