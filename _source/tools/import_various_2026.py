#!/usr/bin/env python3
"""One-off import of Janet's 'Various Reviews2026.odt' (restaurants, cafes, hotels) into _source/reviews/.

Usage: python3 _source/tools/import_various_2026.py "<Reviews 2026 folder>"
The document has no regular layout, so every entry is listed by hand in ENTRIES (paragraph number of
its name line, section, title, how many address/website lines follow the name). Entries Janet has not
finished are in SKIP. Re-running overwrites the imported reviews.
"""
import re, sys, datetime as dt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from odt_text import paras

SRC = Path(__file__).resolve().parents[1]
MONTHS = {m[:3]: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())}
H, R = "hotels/uk", "restaurants/uk"
ENTRIES = [
    (5, H, "Mercure Exeter Southgate", 0), (10, R, "Rockfish, Exeter", 0), (18, H, "Crowne Plaza, Plymouth", 1),
    (26, R, "Half Way House, Liskeard", 1), (34, R, "Lost in Rio, Plymouth", 1), (47, R, "El Inca Plebeyo, London", 0),
    (53, R, "Camino Monument, London", 1), (60, R, "Cote Brasserie, St Katharine's Dock, London", 1),
    (68, R, "Found Restaurant, London", 1), (74, R, "Alto Napoli, London", 1), (80, H, "Hilton Paddington, London", 1),
    (86, H, "Southwest Manor Hotel, Redditch", 1), (92, R, "Wagamama, Hereford", 1), (98, R, "Ivy Asia, Cardiff", 1),
    (105, R, "Fluffy Fluffy, Cardiff", 1), (111, R, "Greek Gourmet, Hereford", 2), (120, R, "Sakura, Weston-super-Mare", 1),
    (126, R, "Taste from Hungary, Cambridge", 1), (133, R, "The Third Crossing, Oulton Broad", 2),
    (152, R, "Falgate Inn, Potter Heigham", 1), (158, H, "Hilton Hotel Utilita, Southampton", 1), (161, R, "Beefy's, Southampton", 0),
    (169, H, "Moor Hall Hotel, Sutton Coldfield", 1), (178, R, "Bravus, Swindon", 1), (190, R, "The Melusine, London", 2),
    (197, R, "Bizzarro, London", 2), (204, R, "Newton's Coffee, London", 0), (208, R, "The Gateway Cafe, Cotswold Water Park", 1),
    (221, R, "Lapanza, Bristol", 1), (240, R, "Shakespeare Tavern, Bristol", 1),
    (248, H, "Hampton by Hilton Broad Street, Birmingham", 1), (254, R, "Las Iguanas, Birmingham", 1),
    (264, R, "Las Iguanas, Cardiff", 0), (271, R, "Giovannis in the Hayes, Cardiff", 1), (275, R, "Le Monde, Cardiff", 2),
    (280, R, "Asador 44, Cardiff", 1), (287, R, "Mykonoss, London", 1), (292, R, "The Cellarium, Westminster Abbey", 1),
    (305, R, "Tambayan Filipino Kitchen, Kenilworth", 1), (310, H, "Holiday Inn Kenilworth-Warwick", 1), (318, R, "Raku57, Kenilworth", 1),
    (345, R, "Hanwoo Village, London", 1), (349, R, "Nonos, London", 1), (358, R, "Chapel Street Kitchen, London", 1),
    (365, R, "Hum Ming Garden, Hereford", 1),
]
# unfinished in the document (no text, notes only, or a gap such as "xxx"): name-line paragraph -> name
SKIP = {143: "The Swan, Loddon", 185: "The Derby (Hilton Curio), London", 216: "Doubletree by Hilton Bristol City Centre",
        230: "Latino Street Bites, Bristol", 235: "Harbour House, Bristol", 267: "Base Camp Indian Kitchen, Cardiff",
        297: "Morinoya, London", 326: "Radnorshire Arms, Presteigne", 329: "Cwmru Hotel, Aberystwyth", 332: "Marine Hotel, Aberystwyth",
        335: "Baravin, Aberystwyth", 339: "Ultracomida, Aberystwyth", 354: "Red Earth"}
BREAKS = {2, 44, 214, 246, 260, 262, 285, 303, 324, 343}          # trip headings
DATES = {92: ("2026-03-05", "March 2026"), 152: ("2026-04-23", "April 2026"), 158: ("2026-05-06", "5–6 May 2026"),
         161: ("2026-05-06", "5–6 May 2026"), 264: ("2026-09-02", "1–6 September 2026"), 271: ("2026-09-03", "1–6 September 2026"),
         275: ("2026-09-04", "1–6 September 2026"), 280: ("2026-09-05", "1–6 September 2026"),
         345: ("2026-10-29", "October 2026"), 349: ("2026-10-30", "October 2026")}
EXTRA = {161: {"where": "Hilton Hotel Utilita, Southampton"}, 275: {"tagline": "Fish Bar & grill by Martinez", "where": "Cardiff CF10 1FE"}}
FIXES = [
    ("£45per head", "£45 per head"), ("Rijoca", "Rioja"), ("Serano ham", "Serrano ham"), ("Cerviche", "Ceviche"),
    ("Creme Brulee. so", "Creme Brulee, so"), ('try "Bizzaro"', 'try "Bizzarro"'), ("pleased to discovered", "pleased to discover"),
    ("MacDonalds", "McDonald's"), ("surprise(not)", "surprise (not)"), ("on a their closing day", "on their closing day"),
    ("Picana", "Picanha"), ("Tikka Marsala", "Tikka Masala"), ("St Katherine Docks", "St Katharine Docks"),
    ("day( we later", "day (we later"), ("some outdoor table overlooking", "some outdoor tables overlooking"),
    ("chips. which looked", "chips, which looked"), ("sole server aid it", "sole server said it"), ("1medium", "1 medium"),
    ("octopus ,but", "octopus, but"), ("( fish roe pate)", "(fish roe pate)"), ("Deans Yard,Westminster", "Deans Yard, Westminster"),
    ("N19EZ", "N1 9EZ"), ("CV81EF", "CV8 1EF"), ("( off Upper St)", "(off Upper St)"), ("( £130", "(£130"),
    ("seemed ( and was)", "seemed (and was)"), ("spacial mains", "special mains"), ("menu tine", "menu item"),
    ("over th night", "over the night"), ("though the since mocktails", "though since the mocktails"),
    ("a goup of 6", "a group of 6"), ("jus t right", "just right"), ("a bit reich", "a bit rich"), ("zuchini.Prices", "zucchini. Prices"),
    ("noone grumbled", "no one grumbled"), ("sea scallos", "sea scallops"), ("service,the bill", "service, the bill"),
    ("I Saganaki", "1 Saganaki"), ("Eucharist, whic were", "Eucharist, which were"), ("(main dishes looked", "(main dishes) looked"),
    ("tappanyaki", "teppanyaki"), ("whic at", "which at"), ("We hasd", "We had"), ("fro Vinho Verde.With", "for Vinho Verde. With"),
    ("childen", "children"), ("prawns wer the", "prawns were the"), ("Nick paid $3.50", "Nick paid £3.50"),
    ("17th(top)", "17th (top)"), ("Family premium Room", "Family Premium Room"),
    ("Masigo. we had", "Masigo. We had"), ("scottish Ox", "Scottish Ox"), ("wine. without", "wine. Without"),
    ("pineapple. our meal", "pineapple. Our meal"), ("Redcliffe road", "Redcliffe Road"),
    ("(link Ivy Asia)", "(see [Ivy Asia](/restaurants/uk/ivy-asia-cardiff/))"),
]


def tidy(t):
    t = re.sub(r"[ \t ]+", " ", t).strip()
    for a, b in FIXES:
        t = t.replace(a, b)
    return t


def slugify(text):
    text = text.lower().replace("&", " and ").replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def parse_date(t):
    t = t.strip().rstrip(".")
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2})$", t)
    if m:
        return dt.date(2000 + int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.match(r"^(?:(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)|([A-Za-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?)(?:\s+(\d{4}))?$", t)
    if m:
        day, mon = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
        if mon[:3].lower() in MONTHS:
            return dt.date(int(m.group(5) or 2026), MONTHS[mon[:3].lower()], int(day))
    return None


def main(folder):
    ps, _ = paras(Path(folder) / "Various Reviews2026.odt")
    lines = {i: t for i, (tag, t) in enumerate(ps) if t.strip()}
    starts = sorted([e[0] for e in ENTRIES] + list(SKIP) + list(BREAKS))
    made = 0
    for idx, section, title, nwhere in ENTRIES:
        end = min([s for s in starts if s > idx] + [10 ** 6])
        chunk = [tidy(lines[i]) for i in sorted(lines) if idx < i < end]
        chunk = [c for c in chunk if c.lower() not in ("hotel", "restaurant", "pub/restaurant")]
        head, rest = chunk[:nwhere], chunk[nwhere:]
        date = None
        if rest and (parse_date(rest[-1]) or re.match(r"^[A-Z][a-z]+ (\d{1,2}/\d{1,2}(st|nd|rd|th) )?\d{4}$", rest[-1])):
            date = parse_date(rest[-1]); rest = rest[:-1]
        body = []
        for para in rest:               # a sentence split over two lines in the document
            if body and not re.search(r"[.!?)]$", body[-1]) and para[:1].islower():
                body[-1] += " " + para
            else:
                body.append(para)
        if body:
            body[0] = body[0][:1].upper() + body[0][1:]
        text = "\n\n".join(body)
        meta = {"title": title}
        where = [h for h in head if not h.lower().startswith(("http", "www", "reservations"))]
        web = [h for h in head if h.lower().startswith(("http", "www"))]
        if where:
            meta["where"] = where[0].replace(" UK", "").replace(", GB ", " ").rstrip(". ")
        if web:
            meta["website"] = web[0]
        meta.update(EXTRA.get(idx, {}))
        if idx in DATES:
            meta["date"], meta["date_label"] = DATES[idx]
        elif date:
            meta["date"] = date.isoformat()
        else:
            sys.exit(f"No date for {title}")
        meta["source"] = f"Various Reviews2026.odt, paragraph {idx}"
        dest = SRC / "reviews" / section / slugify(title)
        dest.mkdir(parents=True, exist_ok=True)
        fm = "".join(f"{k}: {v}\n" for k, v in meta.items())
        (dest / "review.md").write_text(f"---\n{fm}---\n\n{text}\n", encoding="utf-8")
        made += 1
        print(f"{section:15} {meta['date']} {meta.get('date_label',''):22} | {title} | {meta.get('where','')} | {meta.get('website','')} | {len(text)} | {text[:50]!r} ... {text[-40:]!r}")
    print(made, "reviews written;", len(SKIP), "left out")


if __name__ == "__main__":
    main(sys.argv[1])
