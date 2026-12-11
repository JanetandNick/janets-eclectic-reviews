#!/usr/bin/env python3
"""Builds Janet's Eclectic Reviews from the files in _source/.

Usage (from the repository root):
    python3 _source/build.py                 # build the live site into the repo root
    python3 _source/build.py --out /tmp/x    # build somewhere else (for previews)
    python3 _source/build.py --theme evening # override the theme in site.json
    python3 _source/build.py --samples --out /tmp/x   # placeholder reviews, previews only

Needs: Python 3 and the 'markdown' and 'pillow' packages (pip install markdown pillow).
See CLAUDE.md in the repository root for how everything fits together.
"""
import argparse
import datetime as dt
import html
import json
import re
import shutil
import sys
from pathlib import Path

import io

import markdown
from PIL import Image, ImageOps

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
MANIFEST = ".generated.json"
HOME_MENU = "<!--home-menu-->"
OL_COVER = "https://covers.openlibrary.org/b/id/{id}-{size}.jpg"
OL_GONE = "this.closest('.item-thumb,.lead-pic').remove()"   # if Open Library ever drops a cover, show nothing
# optional header lines shown as a details list on the review page (mostly for books)
FACTS = [("author", "Author"), ("published", "Published"), ("series", "Series"), ("recommendation", "Recommendation"),
         ("where", "Where"), ("website", "Website")]


def esc(s):
    return html.escape(str(s), quote=True)


def slugify(text):
    text = text.lower().replace("&", " and ").replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def long_date(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def plain(html_text):
    html_text = re.sub(r"</?(a|em|strong|code|span)\b[^>]*>", "", html_text)   # inline tags leave no gap
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", html_text))).strip()


def auto_summary(text, limit=170):
    """First sentence or two of the review, kept under the limit."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    ends = [m.end() for m in re.finditer(r"[.!?](?=\s)", cut)]
    if ends and ends[-1] > 60:
        return cut[: ends[-1]]
    return cut.rsplit(" ", 1)[0].rstrip(".,;:!? ") + "\u2026"


# ---------- loading ----------

def parse_review(path, section, sub):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if not m:
        sys.exit(f"{path}: missing the '---' header block")
    meta = {}
    for line in m.group(1).splitlines():
        if line.strip() and ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip()
    for need in ("title", "date"):
        if need not in meta:
            sys.exit(f"{path}: header needs a '{need}:' line")
    body = markdown.markdown(m.group(2), extensions=["smarty", "sane_lists"])
    # a paragraph holding only an image becomes a captioned figure
    body = re.sub(
        r'<p><img alt="([^"]*)" src="([^"]+)"\s*/?></p>',
        lambda g: '<figure><img src="%s" alt="%s" loading="lazy">%s</figure>'
        % (g.group(2), g.group(1), f"<figcaption>{g.group(1)}</figcaption>" if g.group(1) else ""),
        body,
    )
    text = plain(body)
    summary = meta.get("summary") or auto_summary(plain(re.sub(r"<figure>.*?</figure>|<h[1-6]>.*?</h[1-6]>", " ", body, flags=re.S)))
    folder = path.parent
    images = sorted(p.name for p in folder.iterdir() if p.suffix.lower() in IMAGE_EXT)
    cover = meta.get("cover") or (images[0] if images else None)
    rating = None
    if meta.get("rating"):
        rating = max(0, min(5, int(float(meta["rating"]))))
    date = dt.date.fromisoformat(meta["date"])
    label = meta.get("date_label")
    date_text = long_date(date) if label is None else ("" if label.lower() == "none" else label)
    facts = [(name, meta[key]) for key, name in FACTS if meta.get(key)]
    # the main picture is shown at the top of the review unless the text already places it
    lead = cover if cover and f'src="{cover}"' not in body else None
    for key, _ in FACTS:
        if meta.get(key):
            text += " " + meta[key]
    slug = folder.name
    parts = [section["slug"]] + ([sub["slug"]] if sub else []) + [slug]
    return {
        "title": meta["title"],
        "subtitle": meta.get("subtitle") or meta.get("author", ""),
        "tagline": meta.get("tagline") or meta.get("subtitle", ""),
        "author": meta.get("author", ""),
        "facts": facts,
        "lead": lead,
        "date": date,
        "date_text": date_text,
        "rating": rating,
        "summary": summary,
        "body": body,
        "text": text,
        "images": images,
        "cover": cover,
        "folder": folder,
        "section": section,
        "sub": sub,
        "url": "/" + "/".join(parts) + "/",
    }


def load(site, base):
    reviews = []
    known = set()
    for section in site["sections"]:
        homes = [(sub, base / section["slug"] / sub["slug"]) for sub in section["subs"]] or [(None, base / section["slug"])]
        for sub, home in homes:
            known.add(home)
            if not home.is_dir():
                continue
            for folder in sorted(home.iterdir()):
                f = folder / "review.md"
                if f.is_file():
                    if folder.name != slugify(folder.name):
                        sys.exit(f"{folder}: folder name must be lower-case words joined by hyphens")
                    reviews.append(parse_review(f, section, sub))
    # catch reviews filed somewhere site.json does not know about
    for f in base.rglob("review.md"):
        if f.parent.parent not in known:
            sys.exit(f"{f}: not inside a section listed in site.json")
    # covers shown straight from Open Library (review path -> cover id); a picture in the review's folder wins
    ol_file = SRC / "covers-openlibrary.json"
    ol = json.loads(ol_file.read_text()) if ol_file.is_file() else {}
    for r in reviews:
        r["cover_ol"] = None if r["cover"] else ol.get(r["url"].strip("/"))
    reviews.sort(key=lambda r: (r["date"], r["title"]), reverse=True)
    return reviews


def make_thumb(path, size=480):
    """Small version of a review's main picture, for lists. Keeps the picture's own shape."""
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im.thumbnail((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80, optimize=True)
    return buf.getvalue()


# ---------- HTML pieces ----------

def stars(n):
    if n is None:
        return ""
    return f'<span class="rating" role="img" aria-label="{n} out of 5">{"★" * n}{"☆" * (5 - n)}</span>'


def fact_value(name, value):
    if name == "Website":
        url = value if value.startswith("http") else "https://" + value
        shown = re.sub(r"^https?://(www\.)?", "", value).rstrip("/")
        return f'<a href="{esc(url)}" rel="noopener">{esc(shown)}</a>'
    return esc(value)


def where(r):
    return r["section"]["name"] + (", " + r["sub"]["name"] if r["sub"] else "")


def where_url(r):
    return "/" + r["section"]["slug"] + "/" + (r["sub"]["slug"] + "/" if r["sub"] else "")


def item(r, level="h3", show_where=True):
    if r["cover"]:
        thumb = f'<a class="item-thumb" href="{r["url"]}" tabindex="-1" aria-hidden="true"><img src="{r["url"]}thumb.jpg" alt="" loading="lazy"></a>'
    elif r.get("cover_ol"):
        thumb = f'<a class="item-thumb" href="{r["url"]}" tabindex="-1" aria-hidden="true"><img src="{OL_COVER.format(id=r["cover_ol"], size="M")}" alt="" loading="lazy" onerror="{OL_GONE}"></a>'
    else:
        # no picture: a small tile with the section's initial keeps lists aligned (themes may hide it)
        thumb = f'<span class="item-thumb item-thumb-empty" aria-hidden="true">{esc(r["section"]["name"][0])}</span>'
    sub = f'<p class="item-sub">{esc(r["subtitle"])}</p>' if r["subtitle"] else ""
    sec = f'<a class="item-section" href="{where_url(r)}">{esc(where(r))}</a>' if show_where else ""
    return (
        f'<li class="item sec-{r["section"]["slug"]}{" has-thumb" if r["cover"] or r.get("cover_ol") else ""}">'
        f'<time class="item-date" datetime="{r["date"].isoformat()}">{esc(r["date_text"])}</time>'
        f'<div class="item-body"><{level} class="item-title"><a href="{r["url"]}">{esc(r["title"])}</a></{level}>'
        f"{sub}{sec}{stars(r['rating'])}"
        f'<p class="item-summary">{esc(r["summary"])}</p></div>{thumb}</li>'
    )


def items(reviews, level="h3", show_where=True, empty="No reviews here yet."):
    if not reviews:
        return f'<p class="empty">{empty}</p>'
    return '<ol class="items">' + "".join(item(r, level, show_where) for r in reviews) + "</ol>"


def count(n):
    return f"{n} review{'' if n == 1 else 's'}"


def page(site, *, title, description, path, body, body_class, current=None, extra_head="", scripts=""):
    full_title = site["name"] if path == "/" else f"{title} | {site['name']}"
    nav = "".join(
        f'<li><a href="/{s["slug"]}/"{" aria-current=\"page\"" if current == s["slug"] else ""}>{esc(s["name"])}</a></li>'
        for s in site["sections"]
    )
    menu = f"""<nav aria-label="Sections"><ul class="nav">{nav}</ul></nav>
<form class="search-form" action="/search/" role="search">
<label class="vh" for="q">Search reviews</label>
<input id="q" name="q" type="search" placeholder="Search reviews" autocomplete="off">
<button type="submit">Search</button>
</form>"""
    if HOME_MENU in body:
        # home page: no small title; the menu and search go where the body asks for them
        top_header = ""
        body = body.replace(HOME_MENU, f'<div class="site-header home-menu"><div class="wrap">{menu}</div></div>')
    else:
        top_header = f'''<header class="site-header"><div class="wrap">
<a class="site-name" href="/">{esc(site['name'])}</a>
{menu}
</div></header>
'''
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{site['url']}{path}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{site['url']}{path}">
<meta property="og:site_name" content="{esc(site['name'])}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{'<meta name="robots" content="noindex, nofollow">' if site.get("testing") else ''}
{extra_head}<link rel="stylesheet" href="/assets/style.css?v={site['_stamp']}">
</head>
<body class="{body_class} theme-{site['theme']}">
<a class="skip" href="#main">Skip to content</a>
{'<p class="test-banner">' + ("This site is being set up. The reviews here are invented test content." if site.get("_samples") else "This site is being set up and is not open yet.") + '</p>' if site.get("testing") else ''}
{top_header}<main id="main">
{body}
</main>
<footer class="site-footer"><div class="wrap">
<p>&copy; {site['_year']} {esc(site['name'])}</p>
</div></footer>
{scripts}</body>
</html>
"""


# ---------- pages ----------

def build(site, reviews, out):
    written = []

    def write(rel, content):
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            dest.write_bytes(content)
        else:
            dest.write_text(content, encoding="utf-8")
        written.append(rel)

    # home
    tiles = ""
    for s in site["sections"]:
        n = sum(1 for r in reviews if r["section"] is s)
        subs = "".join(f'<li><a href="/{s["slug"]}/{b["slug"]}/">{esc(b["name"])}</a></li>' for b in s["subs"])
        tiles += (
            f'<li class="tile sec-{s["slug"]}"><a class="tile-name" href="/{s["slug"]}/">{esc(s["name"])}</a>'
            f'<span class="tile-count">{count(n)}</span>'
            + (f'<ul class="tile-subs">{subs}</ul>' if subs else "")
            + "</li>"
        )
    portrait = ""
    pic = site.get("_portrait")
    if pic:
        write("assets/" + pic.name, pic.read_bytes())
        portrait = f'<figure class="portrait"><img src="/assets/{esc(pic.name)}" alt="{esc(site.get("portrait", {}).get("alt", ""))}"></figure>'
    home = f"""<div class="wrap">
<section class="intro{' has-portrait' if portrait else ''}">{portrait}<div class="intro-text"><h1>{esc(site['name'])}</h1><p class="tagline">{esc(site['tagline'])}</p></div></section>
{HOME_MENU}
<section class="recent" aria-labelledby="recent-h"><h2 id="recent-h">Latest reviews</h2>
{items(reviews[: site['recent_count']])}
</section>
<section class="browse" aria-labelledby="browse-h"><h2 id="browse-h">All sections</h2>
<ul class="tiles">{tiles}</ul>
</section>
</div>"""
    write("index.html", page(site, title=site["name"], description=site["tagline"], path="/", body=home, body_class="page-home"))

    # sections and sub-sections
    for s in site["sections"]:
        mine = [r for r in reviews if r["section"] is s]
        subnav = ""
        if s["subs"]:
            subnav = '<ul class="subnav">' + "".join(
                f'<li><a href="/{s["slug"]}/{b["slug"]}/">{esc(b["name"])}</a> <span class="subnav-count">{sum(1 for r in mine if r["sub"] is b)}</span></li>'
                for b in s["subs"]
            ) + "</ul>"
        body = f"""<div class="wrap sec-{s['slug']}">
<header class="list-head"><h1>{esc(s['name'])}</h1><p class="list-count">{count(len(mine))}</p>{subnav}</header>
{items(mine, "h2", show_where=bool(s['subs']))}
</div>"""
        write(f"{s['slug']}/index.html", page(site, title=s["name"], description=f"{s['name']} reviewed by Janet.", path=f"/{s['slug']}/", body=body, body_class="page-list", current=s["slug"]))
        for b in s["subs"]:
            theirs = [r for r in mine if r["sub"] is b]
            t = f"{s['name']}: {b['name']}"
            body = f"""<div class="wrap sec-{s['slug']}">
<header class="list-head"><nav class="crumbs" aria-label="Breadcrumb"><a href="/{s['slug']}/">{esc(s['name'])}</a></nav>
<h1>{esc(b['name'])}</h1><p class="list-count">{count(len(theirs))}</p></header>
{items(theirs, "h2", show_where=False)}
</div>"""
            write(f"{s['slug']}/{b['slug']}/index.html", page(site, title=t, description=f"{t} reviewed by Janet.", path=f"/{s['slug']}/{b['slug']}/", body=body, body_class="page-list", current=s["slug"]))

    # reviews
    for r in reviews:
        s, b = r["section"], r["sub"]
        crumbs = f'<a href="/{s["slug"]}/">{esc(s["name"])}</a>' + (f' <span aria-hidden="true">/</span> <a href="{where_url(r)}">{esc(b["name"])}</a>' if b else "")
        siblings = [x for x in reviews if x is not r and x["section"] is s and x["sub"] is b][:4]
        more = ""
        if siblings:
            more = f'<aside class="more"><h2>More in {esc(where(r))}</h2>{items(siblings, "h3", show_where=False)}</aside>'
        ld = {
            "@context": "https://schema.org", "@type": "Review", "name": r["title"],
            "datePublished": r["date"].isoformat(), "author": {"@type": "Person", "name": "Janet"},
            "itemReviewed": ({"author": {"@type": "Person", "name": r["author"]}} if r["author"] else {}) | {"@type": "Book" if s["slug"] == "books" else "Restaurant" if s["slug"] == "restaurants" else "Hotel" if s["slug"] == "hotels" else "Place" if s["slug"] == "places" else "Thing", "name": r["title"]},
            "reviewBody": r["text"][:5000],
        }
        if r["rating"] is not None:
            ld["reviewRating"] = {"@type": "Rating", "ratingValue": r["rating"], "bestRating": 5}
        head = '<meta property="og:type" content="article">\n'
        if r["cover"]:
            head += f'<meta property="og:image" content="{site["url"]}{r["url"]}{esc(r["cover"])}">\n'
        head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
        sub = f'<p class="review-sub">{esc(r["tagline"])}</p>' if r["tagline"] else ""
        facts = ""
        if r["facts"]:
            facts = '<dl class="facts">' + "".join(f"<div><dt>{esc(k)}</dt><dd>{fact_value(k, v)}</dd></div>" for k, v in r["facts"]) + "</dl>"
        lead = ""
        if r["lead"]:
            alt = f"Cover of {r['title']}" if s["slug"] == "books" else ""
            lead = f'<figure class="lead-pic"><img src="{esc(r["lead"])}" alt="{esc(alt)}"></figure>'
        elif r["cover_ol"]:
            lead = (f'<figure class="lead-pic"><img src="{OL_COVER.format(id=r["cover_ol"], size="L")}" alt="Cover of {esc(r["title"])}" onerror="{OL_GONE}">'
                    f'<figcaption class="credit">Cover from <a href="https://openlibrary.org" rel="noopener">Open Library</a></figcaption></figure>')
            head += f'<meta property="og:image" content="{OL_COVER.format(id=r["cover_ol"], size="L")}">\n'
        when = f'<time datetime="{r["date"].isoformat()}">{esc(r["date_text"])}</time>' if r["date_text"] else ""
        body = f"""<div class="wrap sec-{s['slug']}">
<article class="review">
<header class="review-head"><nav class="crumbs" aria-label="Breadcrumb">{crumbs}</nav>
<h1>{esc(r['title'])}</h1>{sub}
<p class="review-meta">{when}{stars(r['rating'])}</p></header>
<div class="prose">{lead}{facts}{r['body']}</div>
</article>
{more}
</div>"""
        rel = r["url"].strip("/")
        write(f"{rel}/index.html", page(site, title=r["title"], description=r["summary"], path=r["url"], body=body, body_class="page-review", current=s["slug"], extra_head=head))
        for name in r["images"]:
            write(f"{rel}/{name}", (r["folder"] / name).read_bytes())
        if r["cover"]:
            write(f"{rel}/thumb.jpg", make_thumb(r["folder"] / r["cover"]))

    # search
    index = [{"t": r["title"], "s": r["subtitle"], "w": where(r), "u": r["url"], "d": r["date_text"], "m": r["summary"], "r": r["rating"], "c": r["section"]["slug"], "x": r["text"].lower()} for r in reviews]
    write("search-index.json", json.dumps(index, ensure_ascii=False, separators=(",", ":")))
    body = """<div class="wrap">
<header class="list-head"><h1>Search</h1>
<form class="search-form search-big" action="/search/" role="search">
<label class="vh" for="q2">Search reviews</label>
<input id="q2" name="q" type="search" placeholder="A title, an author, a town…" autocomplete="off">
<button type="submit">Search</button></form>
<p class="list-count" id="search-status" role="status">Type a word or two to search every review.</p></header>
<div id="search-results"></div>
<noscript><p class="empty">Search needs JavaScript switched on in your browser. You can still browse by section using the links at the top.</p></noscript>
</div>"""
    write("search/index.html", page(site, title="Search", description=f"Search every review on {site['name']}.", path="/search/", body=body, body_class="page-search", scripts=f'<script src="/assets/search.js?v={site["_stamp"]}"></script>\n'))

    # 404
    body = """<div class="wrap"><header class="list-head"><h1>That page isn’t here</h1>
<p>The address may have changed. Try a search, or pick a section from the links at the top.</p></header></div>"""
    write("404.html", page(site, title="Page not found", description="Page not found.", path="/404.html", body=body, body_class="page-list"))

    # assets
    css = (SRC / "css" / "base.css").read_text(encoding="utf-8") + "\n" + (SRC / "css" / f"theme-{site['theme']}.css").read_text(encoding="utf-8")
    write("assets/style.css", css)
    write("assets/search.js", (SRC / "search.js").read_text(encoding="utf-8"))
    for f in sorted((SRC / "fonts" / site["theme"]).iterdir()):
        write(f"assets/fonts/{f.name}", f.read_bytes())

    write("favicon.svg", (SRC / "favicon.svg").read_text(encoding="utf-8"))

    # helper page for Nick while the site is being set up: books without a picture, looked up on Open Library
    wanted_file = SRC / "tools" / "covers-wanted.json"
    if site.get("testing") and wanted_file.is_file():
        number = {v: int(k) for k, v in json.loads(wanted_file.read_text()).items()}
        todo, chosen = [], []
        for r in reviews:
            n = number.get(r["url"].strip("/"))
            if n and not r["cover"] and not r["cover_ol"]:
                todo.append({"n": n, "title": r["title"], "author": r["author"]})
            if n and r["cover_ol"]:
                chosen.append((n, r))
        todo.sort(key=lambda b: b["n"])
        tpl = (SRC / "cover-check.html").read_text(encoding="utf-8")
        cells = "".join(
            f'<a class="g" href="{r["url"]}"><img src="{OL_COVER.format(id=r["cover_ol"], size="M")}" alt=""><b>{n}</b> {esc(r["title"])}<small>{esc(r["author"])}</small></a>'
            for n, r in sorted(chosen, key=lambda x: x[0]))
        write("cover-check/chosen/index.html", f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>Chosen covers</title><style>
body{{margin:0;padding:1rem;background:#221C35;color:#F3ECDD;font:.85rem/1.3 Arial,sans-serif}} h1{{font:1.4rem Georgia,serif;margin:0 0 .8rem}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(9rem,1fr));gap:1rem}} .g{{color:inherit;text-decoration:none}}
.g img{{display:block;width:100%;height:13rem;object-fit:contain;background:#2f2847;margin-bottom:.3rem}} .g b{{color:#E6B655}} .g small{{display:block;color:#BDB3CE}}
</style></head><body><h1>Covers chosen from Open Library ({len(chosen)})</h1><div class="grid">{cells}</div></body></html>""")
        write("cover-check/index.html", tpl.replace("/*BOOKS*/[]", json.dumps(todo, ensure_ascii=False).replace("</", "<\\/")))

    # sitemap and robots
    urls = ["/"] + [f"/{s['slug']}/" for s in site["sections"]] + [f"/{s['slug']}/{b['slug']}/" for s in site["sections"] for b in s["subs"]]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"<url><loc>{site['url']}{u}</loc></url>\n" for u in urls)
    sm += "".join(f"<url><loc>{site['url']}{r['url']}</loc><lastmod>{r['date'].isoformat()}</lastmod></url>\n" for r in reviews)
    write("sitemap.xml", sm + "</urlset>\n")
    if site.get("testing"):
        write("robots.txt", "User-agent: *\nDisallow: /\n")
    else:
        write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /_source/\n\nSitemap: {site['url']}/sitemap.xml\n")
    return written


def clean(out, keep):
    """Remove files the previous build wrote that this build did not."""
    mf = out / MANIFEST
    old = json.loads(mf.read_text()) if mf.is_file() else []
    for rel in old:
        if rel not in keep:
            p = out / rel
            if p.is_file():
                p.unlink()
                d = p.parent
                while d != out and not any(d.iterdir()):
                    d.rmdir()
                    d = d.parent
    mf.write_text(json.dumps(sorted(keep), indent=0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT))
    ap.add_argument("--theme")
    ap.add_argument("--samples", action="store_true", help="use _source/sample-reviews (placeholder content for design previews)")
    a = ap.parse_args()
    site = json.loads((SRC / "site.json").read_text(encoding="utf-8"))
    if a.theme:
        site["theme"] = a.theme
    # "testing": true in site.json publishes the placeholder reviews, hidden from search engines,
    # so the live site can be tried out before Janet's own reviews go in.
    # "sample_content": true swaps Janet's reviews for the invented ones (only ever alongside testing).
    testing = bool(site.get("testing"))
    samples = a.samples or bool(site.get("sample_content"))
    if samples and not testing and Path(a.out).resolve() == ROOT:
        sys.exit("Sample reviews can only go into the site itself while \"testing\" is on in site.json")
    site["_samples"] = samples
    reviews = load(site, SRC / ("sample-reviews" if samples else "reviews"))
    seen = {}
    for r in reviews:
        if r["url"] in seen:
            sys.exit(f"Two reviews share the address {r['url']}")
        seen[r["url"]] = 1
    # the picture at the top of the home page (site.json "portrait"); previews fall back to a placeholder
    site["_portrait"] = None
    want = site.get("portrait", {}).get("file")
    if want and (SRC / "images" / want).is_file():
        site["_portrait"] = SRC / "images" / want
    elif samples or testing:
        site["_portrait"] = SRC / "sample-reviews" / "portrait-placeholder.jpg"
    site["_year"] = dt.date.today().year
    site["_stamp"] = dt.datetime.now().strftime("%Y%m%d%H%M")
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    written = build(site, reviews, out)
    clean(out, set(written))
    print(f"Built {len(reviews)} reviews, {len(written)} files, theme '{site['theme']}', into {out}")


if __name__ == "__main__":
    main()
