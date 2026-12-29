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

`redirects.json` lists every page of the old cimolabs.com and where it goes now: `@/...` is a
page here, `retired` is a page that was not kept. The build turns it into `old-domain/`, which
a second Vercel project, `cimolabs-forwarding`, serves at cimolabs.com. It holds no content of
its own, so leave it alone unless a link needs changing. Keep renewing cimolabs.com: old links
and its email depend on it.

## Change the site's address

Edit `SITE` at the top of `build.py` and rebuild. Then add the new address to the
`personal-site` project in Vercel and point its DNS there.
