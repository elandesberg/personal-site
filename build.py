#!/usr/bin/env python3
"""Build the site. Needs only Python 3, no packages.

    python3 build.py

Writes two folders:
  docs/        the personal site
  old-domain/  forwarding rules for every old cimolabs.com address
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import urldefrag

SITE = "https://eddielandesberg.com"
HERE = Path(__file__).resolve().parent
OUT, OLD = HERE / "docs", HERE / "old-domain"


def load(path):
    """Split a content file into its first-line JSON header and its body."""
    head, body = path.read_text(encoding="utf-8").split("-->\n", 1)
    return json.loads(head[4:]), body


def page(title, description, path, body, root, kind="website"):
    esc = lambda s: html.escape(s, quote=True)
    full = title if path == "/" else title + " | Eddie Landesberg"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="{kind}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/images/eddie-landesberg.jpg">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
{body.replace("{{root}}", root).strip()}
<footer>Eddie Landesberg. Views are my own.</footer>
</body>
</html>
"""


def write(base, rel, text):
    target = base / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def build_site():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(HERE / "static", OUT, ignore=shutil.ignore_patterns(".DS_Store"))
    write(OUT, ".nojekyll", "")
    rows = []
    for item in json.loads((HERE / "content/writing.json").read_text(encoding="utf-8")):
        if "slug" in item:
            meta, body = load(HERE / "content/writing" / (item["slug"] + ".html"))
            href, title, day = "{{root}}writing/%s/" % item["slug"], meta["title"], date.fromisoformat(meta["date"])
            nice = f"{day:%B} {day.day}, {day.year}"
            sub = f'<p class="lede">{html.escape(meta["subtitle"])}</p>\n' if meta["subtitle"] else ""
            article = (
                f'<main class="post">\n<p class="back"><a href="{{{{root}}}}">Eddie Landesberg</a></p>\n'
                f'<h1>{html.escape(title)}</h1>\n{sub}<p class="meta date"><time datetime="{day}">{nice}</time></p>\n'
                f'{body}<p class="back" style="margin:3rem 0 0"><a href="{{{{root}}}}#writing">More writing</a></p>\n</main>'
            )
            write(OUT, f'writing/{item["slug"]}/index.html',
                  page(title, item["blurb"], f'/writing/{item["slug"]}/', article, "../../", "article"))
        else:
            href, title, day = item["url"], item["title"], date.fromisoformat(item["date"])
        rows.append((day, f'    <li><time datetime="{day}">{day:%b %Y}</time><div><a class="t" href="{href}">'
                          f'{html.escape(title)}</a>\n      <p>{html.escape(item["blurb"])}</p></div></li>'))
    rows.sort(key=lambda r: r[0], reverse=True)
    meta, body = load(HERE / "content/home.html")
    body = body.replace("{{writing}}", "\n".join(r[1] for r in rows))
    write(OUT, "index.html", page(meta["title"], meta["description"], "/", f'<main class="home">\n{body}</main>', ""))
    write(OUT, "404.html", page("Page not found", "Page not found", "/404.html",
          '<main class="post">\n<h1>Page not found</h1>\n<p>Try the <a href="{{root}}">home page</a>.</p>\n</main>', "/"))


def notice(title, body):
    style = "<style>:root{color-scheme:light dark}body{font:1.1rem/1.6 Georgia,serif;max-width:36rem;margin:4rem auto;padding:0 1.5rem}</style>"
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<meta name="robots" content="noindex">\n<title>{title}</title>\n{style}\n</head>\n<body>\n<h1>{title}</h1>\n{body}\n</body>\n</html>\n')


def build_old_domain():
    """Redirects for pages that moved, and a short notice for pages that were retired."""
    shutil.rmtree(OLD, ignore_errors=True)
    moves = json.loads((HERE / "redirects.json").read_text(encoding="utf-8"))
    rules = []
    for old, target in moves.items():
        if target.startswith("retired"):
            copy = target.partition(":")[2] or old
            write(OLD, old.strip("/") + "/index.html", notice("This page has been retired",
                  f'<p>It was an early essay or draft from CIMO Labs. You can read an '
                  f'<a href="https://web.archive.org/web/2026/https://www.cimolabs.com{copy}">archived copy</a>, '
                  f'or see <a href="{SITE}/#writing">Eddie Landesberg\u2019s current writing</a>.</p>'))
        else:
            goal = SITE + target[1:] if target.startswith("@") else target
            rules.append({"source": old, "destination": goal, "permanent": True})
    write(OLD, "404.html", notice("Page not found",
          f'<p>The CIMO Labs site has moved to <a href="{SITE}/">eddielandesberg.com</a>.</p>'))
    write(OLD, "vercel.json", json.dumps({"$schema": "https://openapi.vercel.sh/vercel.json", "framework": None,
          "installCommand": "", "buildCommand": "", "outputDirectory": ".", "trailingSlash": False,
          "redirects": rules}, indent=2) + "\n")
    return moves


def check(moves):
    """Fail on any link or image that points at nothing."""
    problems = []
    for f in OUT.rglob("*.html"):
        text = f.read_text(encoding="utf-8")
        if "{{" in text or "cimolabs.com" in text:
            problems.append(f"{f.relative_to(OUT)}: leftover placeholder or old domain")
        for ref in re.findall(r'(?:href|src)="([^"]+)"', text):
            if re.match(r"(https?:|mailto:|data:)", ref):
                continue
            path, frag = urldefrag(html.unescape(ref))
            goal = (OUT / path.lstrip("/")) if path.startswith("/") else (f.parent / path) if path else f
            goal = goal / "index.html" if goal.is_dir() else goal
            if not goal.exists():
                problems.append(f"{f.relative_to(OUT)}: {ref} is missing")
            elif frag and f'id="{frag}"' not in goal.read_text(encoding="utf-8"):
                problems.append(f"{f.relative_to(OUT)}: {ref} has no such section")
    for old, target in moves.items():
        if target.startswith("@"):
            path, frag = urldefrag(target[2:])
            goal = OUT / path / "index.html"
            if not goal.exists() or (frag and f'id="{frag}"' not in goal.read_text(encoding="utf-8")):
                problems.append(f"redirects.json: {old} -> {target} is missing")
    if problems:
        raise SystemExit("\n".join(problems))


if __name__ == "__main__":
    build_site()
    check(build_old_domain())
    print("Built docs/ and old-domain/. All internal links resolve.")
