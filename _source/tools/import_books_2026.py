#!/usr/bin/env python3
"""One-off import of Janet's 'Book Reviews 2026.odt' into _source/reviews/books/.

Usage: python3 _source/tools/import_books_2026.py "<Reviews 2026 folder>"
The folder must hold 'Book Reviews 2026.odt' and 'Review Pics/'. Re-running overwrites the
imported reviews, so do not hand-edit them and then re-run. Kept as a pattern for other years,
whose documents are laid out differently.
"""
import re, sys, json, datetime as dt
from pathlib import Path
from PIL import Image, ImageOps
sys.path.insert(0, str(Path(__file__).parent))
from odt_text import paras

SRC = Path(__file__).resolve().parents[1]
MONTHS = {m: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())}

# Slips of the keyboard put right. Janet's wording is otherwise untouched.
FIXES = [
    ("publihers happy", "publishers happy"), ("Azizona", "Arizona"), ("When cole was", "When Cole was"),
    ("got interested an stayed for the almost the duration", "got interested and stayed for almost the duration"),
    ("more tha surface", "more than surface"), ("themslves", "themselves"), ("childrens' shelter", "children's shelter"),
    ("Howver", "However"), ("realised ths was", "realised this was"), ("original adition", "original edition"),
    ("simpler that spy novels", "simpler than spy novels"), ("book eplained", "book explained"),
    ("to rewew their", "to renew their"), ("Guatamala", "Guatemala"), ("Willaset-Wilsey", "Willasey-Wilsey"),
    ("inLithuania", "in Lithuania"), ("Bill de Ropp. originally", "Bill de Ropp, originally"),
    ("park an once", "park and once"), ("so all told the was a", "so all told this was a"),
    ("that that someone", "that someone"), ("after a reading a few", "after reading a few"),
    ("as good a read of many", "as good a read as many"), ("Sexuality,it", "Sexuality, it"),
    ("one on his children", "one of his children"), ("abandoned.An interesting", "abandoned. An interesting"),
    ("inhabitants not the Brazilian", "inhabitants nor the Brazilian"), ("for women. and how", "for women, and how"),
    ("evicted them, However", "evicted them. However"), ("escaped), She survived", "escaped). She survived"),
    ("Franco - Prussian", "Franco-Prussian"), ('Lower Norwood" It was', 'Lower Norwood". It was'),
    # names of real people
    ("Georgia O'Keefe", "Georgia O'Keeffe"), ("Camille Pisarro", "Camille Pissarro"), ("Ben MacIntyre", "Ben Macintyre"),
    ("Billy Connelly", "Billy Connolly"), ("Mick Heron", "Mick Herron"), ("Eliot Rappaport", "Elliot Rappaport"),
    ("Alan Sutton publihers", "Alan Sutton Publishers"),
]
PICS = {("fiction", 2): "SBPCover.jpg", ("fiction", 3): "The Guardians.jpg", ("fiction", 4): "BrokenHarbour.jpg",
        ("fiction", 7): "DeathInPrint.jpg", ("fiction", 8): "TableForTwo.jpg", ("fiction", 9): "GervasePhinn.jpg",
        ("fiction", 11): "EchoesInTheCotswolds.jpg", ("fiction", 15): "WhenTheNightEnds.jpg",
        ("fiction", 16): "Keeper-of-Lost-Children-by-Sadeqa-Johnson-February-2026.jpeg",
        ("fiction", 17): "817b38_d71bd1faf54a43448ac1565f3c87ce12~mv2.jpg", ("fiction", 19): "WeSolveMurders.jpg",
        ("fiction", 20): "InvisibleOnes.jpg", ("fiction", 24): "s-l1600.jpg", ("fiction", 25): "MarthasStory.jpg",
        ("fiction", 26): "pro_pbid_249565-3076932588.jpg", ("fiction", 28): "ComfortableCairs.jpg",
        ("non-fiction", 5): "2026 Nonfiction/ReadingTheGlass.jpg", ("non-fiction", 10): "LostInTranslation.png"}
# where the document gives no exact day: (sort date, text to show; "none" shows nothing)
DATES = {("fiction", 33): ("2026-08-28", "Did not finish, August 2026"), ("fiction", 37): ("2026-09-30", "none"),
         ("non-fiction", 2): ("2026-02-20", "February 2026")}
TAGLINE_NOT_SERIES = {("fiction", 25)}
LINKS = [("The Spy and the Devil (link)", "[The Spy and the Devil](/books/non-fiction/the-spy-and-the-devil-tim-willasey-wilsey/)"),
         ("As in Venezuela (link)", "As in [Venezuela](/books/non-fiction/in-venezuela-michael-palin/)"),
         ('"(link)', '"'), (" (link)", "")]   # links to reviews from earlier years: add when those are imported


def tidy(t):
    t = re.sub(r"[ \t ]+", " ", t).strip()
    for a, b in FIXES:
        t = t.replace(a, b)
    return t


def slugify(text):
    text = text.lower().replace("&", " and ").replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


DATE_RE = re.compile(r"^(?:Read\s+)?(?:(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)|([A-Za-z]+)\s*(\d{1,2})(?:st|nd|rd|th)?)\.?(?:\s+(\d{4}))?\.?\s*(\(.*\))?$")


def parse_date(line):
    m = DATE_RE.match(line.strip())
    if not m:
        return None
    day, month = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
    if month.lower() not in MONTHS:
        return None
    d = dt.date(int(m.group(5) or 2026), MONTHS[month.lower()], int(day))
    return d, m.group(6)


def main(folder):
    folder = Path(folder)
    ps, _ = paras(folder / "Book Reviews 2026.odt")
    entries, sub, cur = [], None, None
    for tag, raw in ps:
        line = raw.strip()
        if not line:
            continue
        if tag == "h":
            low = line.lower()
            sub = "fiction" if low == "fiction" else "non-fiction" if low.startswith("non") else sub
            cur = None
            continue
        m = re.match(r"^(\d+)\.\s*(\S.*)$", line)
        if m and sub and ("\t" in raw or len(line) < 60):
            head = m.group(2)
            rec = None
            if "Recommendation:" in head:
                head, rec = head.split("Recommendation:", 1)
            bits = [tidy(b) for b in re.split(r"\t+|\s{2,}", head) if b.strip()]
            cur = {"sub": sub, "n": int(m.group(1)), "title": bits[0], "author": bits[1] if len(bits) > 1 else "",
                   "published": " ".join(bits[2:]), "rec": tidy(rec) if rec else "", "second": "", "body": [], "date": None, "note": None}
            entries.append(cur)
            continue
        if line.startswith("Hot Milk"):   # an unnumbered, unreviewed entry at the end of the fiction list
            cur = None
        if cur is None:
            continue
        t = tidy(line)
        mrec = re.match(r"^Recommend(?:ation|ed)\s*:\s*(.*)$", t)
        if mrec and not cur["body"]:
            cur["rec"] = mrec.group(1)
            continue
        pd = parse_date(t)
        if pd:
            cur["date"], cur["note"] = pd
            continue
        if re.match(r"^(DNF|Read)?\s*[A-Z][a-z]+ \d{4}$", t) and (cur["sub"], cur["n"]) in DATES:
            continue
        if not cur["rec"] and not cur["body"] and len(t) < 70:
            cur["second"] = t
            continue
        cur["body"].append(t)

    report, made = [], 0
    for e in entries:
        key = (e["sub"], e["n"])
        body = "\n\n".join(e["body"])
        mtail = re.search(r"\s+((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th) \d{4})$", body)
        if mtail and not e["date"]:
            e["date"], e["note"] = parse_date(mtail.group(1)); body = body[: mtail.start()]
        if len(body) < 100:
            report.append(f"SKIPPED (no review text): {e['sub']} {e['n']}. {e['title']}")
            continue
        for a, b in LINKS:
            body = body.replace(a, b)
        rec = re.sub(r"\(\s+", "(", e["rec"]).rstrip(".")
        e["rec"] = rec[:1].upper() + rec[1:]
        author = re.sub(r"\(\s+", "(", e["author"])
        published = re.sub(r"\(\s+", "(", re.sub(r"(\d)\(", r"\1 (", re.sub(r"^Publ\s+", "", e["published"])))
        if key in DATES:
            date, label = DATES[key]
        elif e["date"]:
            date = e["date"].isoformat()
            label = f"{e['date'].day} {e['date'].strftime('%B %Y')} {e['note']}" if e["note"] else None
        else:
            sys.exit(f"No date for {key} {e['title']}")
        series = tagline = ""
        if e["second"]:
            if e["sub"] == "non-fiction" or key in TAGLINE_NOT_SERIES:
                tagline = e["second"]
            else:
                series = e["second"]
        slug = slugify(e["title"] + " " + re.sub(r"\(.*?\)|\"", "", author))
        dest = SRC / "reviews" / "books" / e["sub"] / slug
        dest.mkdir(parents=True, exist_ok=True)
        head = [("title", e["title"]), ("author", author), ("published", published), ("series", series), ("tagline", tagline),
                ("recommendation", e["rec"]), ("date", date), ("date_label", label), ("source", f"Book Reviews 2026.odt, {e['sub']} no. {e['n']}")]
        if key in PICS:
            im = ImageOps.exif_transpose(Image.open(folder / "Review Pics" / PICS[key])).convert("RGB")
            im.thumbnail((1200, 1200), Image.LANCZOS)
            im.save(dest / "cover.jpg", "JPEG", quality=85, optimize=True)
            head.append(("cover", "cover.jpg"))
        fm = "".join(f"{k}: {v}\n" for k, v in head if v)
        (dest / "review.md").write_text(f"---\n{fm}---\n\n{body}\n", encoding="utf-8")
        made += 1
        report.append(f"{e['sub']:11} {e['n']:>2} {date} {'pic' if key in PICS else '   '} | {e['title']} | {author} | {published} | {series or tagline} | {e['rec']} | {label or ''} | {len(body)}")
    print("\n".join(report)); print(made, "reviews written")


if __name__ == "__main__":
    main(sys.argv[1])
