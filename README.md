# Open City Advocates — Astro site

The <https://www.opencityadvocates.org/> site, built with [Astro](https://astro.build)
and served by a Cloudflare Worker. It replaces the Squarespace site and uses
the same setup as the [Youth Justice Project site](https://github.com/Open-City-Advocates/youth-justice-project).

The site was ported to Hugo in July 2026 and moved to Astro in October 2026.
Page addresses match the Squarespace site (`/our-team`, no extension or
trailing slash), so links people have saved keep working. The layout, type
and colors reproduce the Squarespace site as measured on 2026-10-22
(`static/css/main.css` carries the numbers): Cormorant Garamond headings and
nav, Nunito Sans text, Fjalla One post titles, 2.6vw gutters, the two-column
pages, the brown footer with yellow links.

## Project layout

```
open-city-advocates/
├─ astro.config.mjs              # site URL, flat-file output, Markdown settings
├─ content/                      # every page, as Markdown (see below)
├─ src/
│  ├─ layouts/Base.astro         # page skeleton and <head> (title, description, social cards)
│  ├─ components/                # Header (nav), Footer, and the Defense Guide's link to the manual (ManualAccess)
│  ├─ pages/index.astro          # the homepage layout
│  ├─ pages/[...slug].astro      # every other page: bios, news, testimony, lists, Our Team
│  ├─ lib/site.ts                # menu, contact details, Neon links, URL helpers
│  ├─ lib/markdown-links.mjs     # external links open in a new tab; images load lazily
│  └─ content.config.ts          # the front matter fields pages may use
├─ static/                       # copied to the site as-is: css, fonts, images, PDFs, _redirects
│  └─ s/                         # PDFs the Squarespace site served at /s/<file>, kept at those addresses
├─ scripts/check-route-inventory.mjs  # runs after every build (see below)
├─ wrangler.jsonc                # Cloudflare Workers static-assets config
└─ public/                       # BUILD OUTPUT (generated; do not edit or commit)
```

## Setup

Node 22.22 or newer (`.node-version` pins 24 for Cloudflare's build). Then:

```bash
npm install
npm run dev        # live preview at http://localhost:4321
npm run build      # build into ./public, then run the route check
npm run preview    # serve ./public exactly as Cloudflare will (wrangler dev)
```

## Editing pages

Each Markdown file under `content/` is one page. The file's path is its address:

| File | Address |
|---|---|
| `content/_index.md` | `/` (homepage text, plus `mission` and `vision` in the front matter) |
| `content/our-team.md` | `/our-team` (lists the `staff` and `board` bio pages named in its front matter) |
| `content/penelope-spain.md` | `/penelope-spain` (a bio; `role` is the line above the name, `photo` the headshot, `email` the address its "To reach …, email …" line links to; bios without `email` show no contact line) |
| `content/news-updates/_index.md` | `/news-updates` (lists every post in the folder, newest first) |
| `content/news-updates/<name>.md` | `/news-updates/<name>` (a post; needs `date`; `image` is its thumbnail on the News list, shown in a report-cover shape (556 × 720); wider images lose their sides; `imageFit: "whole"` fits the whole image in instead) |
| `content/policy-advocacy/<name>.md` | `/policy-advocacy/<name>` (testimony; see an existing file for the fields) |
| `content/join-us/<name>.md` | `/join-us/<name>` (a job posting; listed under Join Us at the bottom of Our Team, which says there are no open positions when the folder is empty. The menu's Join Us goes to `/our-team#join-us`. When a position closes, delete its file and redirect its address to `/our-team#join-us` in `static/_redirects`) |

Front matter fields are checked at build time (`src/content.config.ts`): a
misspelled field fails the build instead of being silently ignored.

- `draft: true` keeps a page out of the build.
- `url: "/some/path"` publishes a page at a different address (the two annual
  reports use this to keep their Squarespace addresses).
- A policy archive entry with `href:` links to that address (a PDF, or another
  page) instead of getting its own page.
- A policy archive entry with `videos:` (a list of `id`, `title` and optional
  `caption`) shows each YouTube video above its text and is marked Watch in the
  archive. `id` is the 11 characters after `watch?v=` in the YouTube address
  (leave off anything after `&`). The first video in
  `content/policy-advocacy/_index.md` is the one featured at the top of the
  archive. The page shows YouTube's thumbnail and loads the player only when
  someone presses play (`src/components/YouTubeVideo.astro`). Upload videos to
  OCA's YouTube channel rather than committing video files.
- The site has no forms. The Defense Guide (and the old apply page) link to the
  Post-Disposition Defense Manual's own sign-in site, `MANUAL_URL` in
  `src/lib/site.ts`, where attorneys apply and sign in. Staff bios link to the
  person's own `email`.

## Share pictures

When someone shares a link to the site, apps show a picture chosen for that
page. A page with its own picture (`image`, `newsImage`, a bio `photo`, or
`videos`) shares it: wide ones cropped to 1200 × 630, tall or square ones
(report covers, headshots) set beside the logo. Every other page shares a
logo card named for its part of the site (`src/lib/share.ts`). `shareImage`
in a page's front matter overrides both.

After adding a page or changing a page's picture, run
`python3 scripts/make-share-cards.py` (needs `pip install pillow fonttools brotli`)
and commit what it writes. `npm run build` warns when this is out of date.

## Redirects and the route check

`static/_redirects` holds permanent redirects for Squarespace addresses the
site retired. List each old path with and without a trailing slash.

`npm run build` ends with `scripts/check-route-inventory.mjs`. It fails the
build if any address from the Squarespace sitemap (snapshot of 2026-10-22) is
neither a page nor a redirect, if a redirect points at a page that doesn't
exist, or if the sitemap lists a page that wasn't built. If you retire a
page on purpose, add a redirect for it.

## Deploying

Pushes to `main` deploy through Cloudflare Workers Builds. See
[DEPLOY-WORKERS.md](DEPLOY-WORKERS.md) for the dashboard settings and the
cutover from Squarespace.
