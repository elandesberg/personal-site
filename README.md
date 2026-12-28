# Personal website

A small static site: one home page and a few posts. It is plain HTML and CSS with no
JavaScript, no analytics and no packages to install.

## Change something

- Home page: `content/home.html`
- Posts: `content/writing/<name>.html`. The first line holds the title and date.
- Order and one-line descriptions of the posts: `content/writing.json`
- Look and feel: `static/style.css`
- Images: `static/images/`

Then rebuild:

```bash
python3 build.py
```

This writes the site to `docs/`. It stops with an error if an internal link or image is
broken. Commit and push to `main`, and Vercel publishes `docs/` within a minute.

To look at it before publishing:

```bash
python3 -m http.server 4180 --bind 127.0.0.1 -d docs
```

Then open http://localhost:4180.

## Old addresses

`redirects.json` lists every page of the old website and where it goes now. The build turns
it into small forwarding pages in `old-domain/`. That folder is published separately, at the
old address.

## Change the site's address

Edit `SITE` at the top of `build.py` and rebuild. Then add the new address to the
`personal-site` project in Vercel and point its DNS there.
