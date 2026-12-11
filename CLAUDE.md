# Notes for Claude

See README.md for how the site is built and edited.

## Share pictures (do this every time)

Whenever you add a page, or add or change a page's picture (`image`,
`newsImage`, `photo`, or `videos`), run

    pip install --break-system-packages pillow fonttools brotli   # once per session
    python3 scripts/make-share-cards.py

and commit what it writes (`static/images/share*`, `src/lib/share-images.json`)
in the same pull request. `npm run build` warns if you forgot. Look at the new
card in static/images/share/ before opening the pull request.

## Publishing

Pushes to `main` go live through Cloudflare. Work on a branch, open a pull
request, and share Cloudflare's preview link (the "Preview" link in the
Cloudflare bot's comment on the pull request). Merge only when Whitney says to.
