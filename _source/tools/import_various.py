#!/usr/bin/env python3
"""Import of Janet's yearly 'Various Reviews' documents (restaurants, cafes, hotels, places) into _source/reviews/.

Usage: python3 _source/tools/import_various.py "<archive folder>" <year>
The archive folder is Nick's 'Book reviews' folder (it holds 'Reviews 2026', 'Reviews 2025', ...).
These documents have no regular layout, so every entry is listed by hand under its year in YEARS:
  (paragraph number of the name line, section, title, how many address/website lines follow the name, options)
Options: slug, date, label ("none" shows no date), where, tagline. Entries Janet has not finished are in "skip".
Re-running overwrites that year's imported reviews. To find paragraph numbers: python3 odt_text.py <document>.
"""
import re, sys, datetime as dt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from odt_text import paras

SRC = Path(__file__).resolve().parents[1]
MONTHS = {m[:3]: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())}
H, R, HA, RE, P, O = "hotels/uk", "restaurants/uk", "hotels/abroad", "restaurants/europe", "places/uk", "other"
D = dict

YEARS = {
 2026: dict(
    doc="Reviews 2026/Various Reviews2026.odt",
    entries=[
    (5, H, "Mercure Exeter Southgate", 0), (10, R, "Rockfish, Exeter", 0), (18, H, "Crowne Plaza, Plymouth", 1),
    (26, R, "Half Way House, Liskeard", 1), (34, R, "Lost in Rio, Plymouth", 1), (47, R, "El Inca Plebeyo, London", 0),
    (53, R, "Camino Monument, London", 1), (60, R, "Cote Brasserie, St Katharine's Dock, London", 1),
    (68, R, "Found Restaurant, London", 1), (74, R, "Alto Napoli, London", 1), (80, H, "Hilton Paddington, London", 1),
    (86, H, "Southwest Manor Hotel, Redditch", 1), (92, R, "Wagamama, Hereford", 1, D(date="2026-03-05", label="March 2026")), (98, R, "Ivy Asia, Cardiff", 1),
    (105, R, "Fluffy Fluffy, Cardiff", 1), (111, R, "Greek Gourmet, Hereford", 2), (120, R, "Sakura, Weston-super-Mare", 1),
    (126, R, "Taste from Hungary, Cambridge", 1), (133, R, "The Third Crossing, Oulton Broad", 2),
    (152, R, "Falgate Inn, Potter Heigham", 1, D(date="2026-04-23", label="April 2026")), (158, H, "Hilton Hotel Utilita, Southampton", 1, D(date="2026-05-06", label="5\u20136 May 2026")), (161, R, "Beefy's, Southampton", 0, D(date="2026-05-06", label="5\u20136 May 2026", where="Hilton Hotel Utilita, Southampton")),
    (169, H, "Moor Hall Hotel, Sutton Coldfield", 1), (178, R, "Bravus, Swindon", 1), (190, R, "The Melusine, London", 2),
    (197, R, "Bizzarro, London", 2), (204, R, "Newton's Coffee, London", 0), (208, R, "The Gateway Cafe, Cotswold Water Park", 1),
    (221, R, "Lapanza, Bristol", 1), (240, R, "Shakespeare Tavern, Bristol", 1),
    (248, H, "Hampton by Hilton Broad Street, Birmingham", 1), (254, R, "Las Iguanas, Birmingham", 1),
    (264, R, "Las Iguanas, Cardiff", 0, D(date="2026-09-02", label="1\u20136 September 2026")), (271, R, "Giovannis in the Hayes, Cardiff", 1, D(date="2026-09-03", label="1\u20136 September 2026")), (275, R, "Le Monde, Cardiff", 2, D(date="2026-09-04", label="1\u20136 September 2026", tagline="Fish Bar & grill by Martinez", where="Cardiff CF10 1FE")),
    (280, R, "Asador 44, Cardiff", 1, D(date="2026-09-05", label="1\u20136 September 2026")), (287, R, "Mykonoss, London", 1), (292, R, "The Cellarium, Westminster Abbey", 1),
    (305, R, "Tambayan Filipino Kitchen, Kenilworth", 1), (310, H, "Holiday Inn Kenilworth-Warwick", 1), (318, R, "Raku57, Kenilworth", 1),
    (345, R, "Hanwoo Village, London", 1, D(date="2026-10-29", label="October 2026")), (349, R, "Nonos, London", 1, D(date="2026-10-30", label="October 2026")), (358, R, "Chapel Street Kitchen, London", 1),
    (365, R, "Hum Ming Garden, Hereford", 1),
    ],
    # unfinished in the document (no text, notes only, or a gap such as "xxx"): name-line paragraph -> name
    skip={143: "The Swan, Loddon", 185: "The Derby (Hilton Curio), London", 216: "Doubletree by Hilton Bristol City Centre",
        230: "Latino Street Bites, Bristol", 235: "Harbour House, Bristol", 267: "Base Camp Indian Kitchen, Cardiff",
        297: "Morinoya, London", 326: "Radnorshire Arms, Presteigne", 329: "Cwmru Hotel, Aberystwyth", 332: "Marine Hotel, Aberystwyth",
        335: "Baravin, Aberystwyth", 339: "Ultracomida, Aberystwyth", 354: "Red Earth"},
    breaks={2, 44, 214, 246, 260, 262, 285, 303, 324, 343},          # trip headings
    drop=(),
    fixes=[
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
    ],
 ),
 2025: dict(
    doc="Reviews 2025/Various Reviews 2025.odt",
    entries=[
    (9, R, "The Kings Fee (Wetherspoons), Hereford", 1), (14, R, "Plates and Shakers, Ross-on-Wye", 1),
    (22, R, "Cote Brasserie, St Katharine's Dock, London", 1, D(slug="cote-brasserie-st-katharines-dock-london-2025")),
    (27, R, "The Crutched Friar, London", 1), (33, R, "Tang Dynasty, York", 1), (38, R, "Piazza Arrabica, York", 1),
    (56, R, "Paternoster Chop House, London", 1), (61, R, "Found Restaurant & Bar, London", 2, D(slug="found-restaurant-london-2025")),
    (74, R, "Leonardo's Bar & Grill, Cardiff", 1, D(date="2025-02-15", label="14–15 February 2025", where="1 Park Place, Cardiff")),
    (82, H, "The Hood Arms, Kilve", 1), (97, R, "The Brendon Arms, Bude", 1), (102, R, "The Weir Bistro, Bude", 2),
    (109, R, "Chapel Restaurant, Bodmin Jail", 1), (114, R, "The Stag, Maidwell", 1), (119, R, "The Waterman, Cambridge", 1),
    (125, R, "The Thai Way, Hoveton", 1),
    (131, R, "The Waterside Hotel, Hoveton", 1, D(date="2025-03-12", label="March 2025")),
    (135, R, "The Maltsters, Ranworth", 1, D(date="2025-03-13", label="March 2025")),
    (144, P, "Reedham Ferry", 0, D(date="2025-03-14", label="March 2025")),
    (147, R, "Shelly's Bistro, Swaffham", 1, D(date="2025-03-15", label="March 2025")),
    (151, H, "Leicester Hilton", 0, D(date="2025-03-20", label="none")),
    (155, R, "The Orangery, Salisbury", 2), (168, R, "The Hope & Anchor", 0), (174, R, "White Lion, Wilton, Ross-on-Wye", 1),
    (180, R, "The Bell, Stratford-upon-Avon", 1), (186, R, "Yukikazu, Stratford-upon-Avon", 2), (194, R, "Scrummy Yummy, Ross-on-Wye", 1),
    (202, R, "Yue Xin, Birmingham", 1, D(date="2025-05-11", label="May 2025")),
    (211, R, "Luder's Patisserie, Teignmouth", 2), (217, R, "Crab Shack, Teignmouth", 1), (223, R, "Pizza Express, Oxford Services", 1),
    (228, R, "Salt & Pepper Cafe, Monmouth", 1),
    (233, H, "St Anne's Manor (Hilton), Wokingham", 1, D(date="2025-06-20", label="June 2025")),
    (239, R, "Malswick House, Newent", 1), (244, H, "Hilton Hotel, Woking", 1), (251, R, "Hoshiya, Woking", 1),
    (257, R, "Cambio Marcia, Guildford", 1), (262, H, "Doubletree by Hilton Swindon", 0), (266, H, "Doubletree by Hilton, Coventry", 1),
    (274, R, "La Piccola Italia, Monmouth", 1), (282, R, "Florentino's, Carmarthen", 1), (290, R, "Blas, St Davids", 1),
    (299, R, "Thirtyfive, Solva", 1), (305, R, "Ocean Haze Sri Lankan Restaurant, St Davids", 1), (310, R, "Sensory & Rye, Hereford", 1),
    (315, R, "Amazing Asian, Hereford", 1),
    (326, HA, "NH Hotel, Hamburg", 1, D(date="2025-09-12", label="September 2025")),
    (344, HA, "Radisson Blu & Stoke, Hamburg", 1, D(date="2025-09-15", label="September 2025")),
    (355, H, "Rose & Crown / Hope & Anchor, Goodwick", 1, D(date="2025-09-19", label="September 2025")),
    (362, HA, "Talbot Hotel, Wexford", 1, D(date="2025-09-20", label="September 2025")),
    (376, HA, "Schull Harbour Hotel, Schull", 2),
    (384, HA, "Casey's Hotel, Glengarriff", 2, D(date="2025-09-23", label="22–23 September 2025")),
    (390, RE, "Golden's of Kells", 2, D(date="2025-09-23", label="September 2025")),
    (395, HA, "Butler Arms Hotel, Waterville", 1, D(date="2025-09-24", label="23–24 September 2025")),
    (402, HA, "Dingle Bay Hotel, Dingle", 1, D(date="2025-09-25", label="24–25 September 2025")),
    (407, RE, "The Boatyard Restaurant, Dingle", 1),
    (412, HA, "Barrow Lodge, Tralee", 2, D(date="2025-09-26", label="25–26 September 2025")),
    (418, RE, "Tralee Golf Club", 0, D(date="2025-09-25")),
    (421, HA, "Lynch's B&B, Kilkee", 1), (427, RE, "Stella Maris Hotel and Restaurant, Kilkee", 1),
    (433, RE, "Keatings, Kilbaha", 1, D(date="2025-09-27", label="September 2025")),
    (438, HA, "The Galmont Hotel and Spa, Galway", 1, D(date="2025-09-29", label="27–29 September 2025")),
    (448, RE, "O'Dowd's Seafood Bar, Roundstone", 1, D(date="2025-10-01", label="October 2025")),
    (452, HA, "Westport Coast Hotel, Westport", 1, D(date="2025-10-01")),
    (455, O, "Marlene's Chocolate Haven, Westport", 1, D(date="2025-10-01", label="October 2025")),
    (466, HA, "The Glasshouse, Sligo", 1, D(date="2025-10-03", label="2–3 October 2025")),
    (471, RE, "Rugantino, Sligo", 1, D(date="2025-10-02", label="October 2025")),
    (475, HA, "Alcock & Brown Hotel, Clifden", 1, D(date="2025-09-30", label="September 2025")),
    (480, RE, "Guy's Bar, Clifden", 1), (485, HA, "Broadhaven Bay Hotel, Belmullet", 1), (490, RE, "Ivy Cottage Restaurant, Doolin", 1),
    (495, HA, "Atlantic Lodge, Ardara", 1), (500, RE, "Nancy's, Ardara", 1, D(date="2025-10-03", label="October 2025")),
    (504, HA, "Shandon Hotel & Spa, Dunfanaghy", 1, D(date="2025-10-04", label="October 2025")),
    (510, HA, "Inishowen Gateway Hotel", 0, D(date="2025-10-04", label="October 2025")),
    (518, R, "Millar's Steak & Seafood, Belfast", 1, D(date="2025-10-05", label="October 2025")),
    (526, R, "The Bristly Hog, Kendal", 1, D(date="2025-10-06", label="October 2025")),
    (530, H, "The Orange Tree Hotel, Kirkby Lonsdale", 1), (536, R, "Taste of India, Kirkby Lonsdale", 1),
    (541, R, "Chung Ying, Birmingham", 1), (547, R, "The Vintry, London", 1, D(date="2025-10-22", label="October 2025")),
    (553, R, "Bellanger, London", 1), (558, R, "Tenshi, London", 1),
    (564, R, "Yo Sushi, Grand Central, Birmingham", 1, D(date="2025-12-28", label="December 2025")),
    ],
    skip={2: "BrasilPorto, Birmingham (shop)", 44: "Chi Noodle, London (menu notes; since closed)", 68: "Giovanni's in Park Place, Cardiff (has 'xxxx')",
          92: "Bijou, Wooldown Holiday Cottages, Bude (has a photo, no text)", 139: "The Falgate Inn, Potter Heigham ('Nick had .... and I had...')",
          164: "The Mill Race", 208: "Langstone Cliff Hotel, Dawlish Warren", 322: "Saloio", 333: "Cafe de Canola, Hamburg", 337: "Zaytuna, Hamburg",
          340: "Nau & Porto, Hamburg", 370: "Actons Hotel, Kinsale", 443: "Venice Ristorante, Galway", 515: "Hilton, Belfast",
          522: "Creebridge House Hotel, Newton Stewart", 569: "Mythos"},
    breaks={0, 7, 200, 206, 280, 353},
    drop=("(Midpex visit)", "Bookings.com"),
    fixes=[
        ("came ro £110", "came to £110"), ("St Katherine's Dock", "St Katharine's Dock"), ("noodles. with a large", "noodles. With a large"),
        ("! (pic).", "!"), ("Sir fried beef", "Stir fried beef"), ("Take -aways", "take-aways"), ("Popular ith", "Popular with"),
        ("clientele wer almost all Otiental", "clientele were almost all Oriental"), ("( most of the seating", "(most of the seating"),
        ("the total bill was £near £173", "the total bill was near £173"), ("soup, which what we", "soup, which is what we"),
        (" (no pic)", ""), ("Lockkepers", "Lockkeepers"), ('" Apollos"', '"Apollos"'), ("portion of bulogi", "portion of bulgogi"),
        ("Rijoca", "Rioja"), ("Walgreave Triangle", "Walsgrave Triangle"),
        ("Leicester Hilton (link)", "[Leicester Hilton](/hotels/uk/leicester-hilton/)"), ("although they has sold out", "although they had sold out"),
        ("crumble).With", "crumble). With"), ("HR12DE", "HR1 2DE"), ("The childrens' meals were goodvalue", "The children's meals were good value"),
        ("lunches. we left", "lunches. We left"), ("a180g", "a 180g"), ("terminal. and very good", "terminal, and very good"),
        ("foyer a well as", "foyer as well as"), ("semi-detatched", "semi-detached"), ("Strand Street. Dingle", "Strand Street, Dingle"),
        ("We has 5 different", "We had 5 different"), ("called in or a coffee", "called in for a coffee"), ("we were give a table", "we were given a table"),
        ("( seafood)", "(seafood)"), ("glass ogf house", "glass of house"), ("Excellent . Bill", "Excellent. Bill"), ("Alcock &Brown", "Alcock & Brown"),
        ("Nick stated with 3 oysters", "Nick started with 3 oysters"), ("€126 s(should", "€126 (should"), ("Duck. with 3 glasses", "Duck. With 3 glasses"),
        ("€180. we were in", "€180. We were in"), ("( e were eating", "(we were eating"), ("( i.e. expensive", "(i.e. expensive"),
        ("We has a first floor", "We had a first floor"), ("( called hunters", "(called hunters"), ("places). with 2 glasses", "places). With 2 glasses"),
        ("come. suitably blue", "come. Suitably blue"), ("LA62DB", "LA6 2DB"), ("beat of the Indian restaurants inthe town", "best of the Indian restaurants in the town"),
        ("Nick had hi lamb", "Nick had his lamb"), ("B54RT", "B5 4RT"), ("PrixFixe@ £25", "Prix Fixe @ £25"), ("glass o of Merlot", "glass of Merlot"),
        ("April19th", "April 19th"), ("V94HP97", "V94 HP97"), ("Waterloo Street,Teignmouth", "Waterloo Street, Teignmouth"),
        ("We had eaten lunch*,", "We had eaten lunch at [Golden's of Kells](/restaurants/europe/goldens-of-kells/),"),
        ("(e.g.boiled", "(e.g. boiled"), ("Rose&Crown/Hope&Anchor", "Rose & Crown / Hope & Anchor"),
    ],
 ),
}
FIXES, YEAR = [], 2026


def tidy(t):
    t = re.sub(r"[ \t\u00a0]+", " ", t).strip()
    for a, b in FIXES:
        t = t.replace(a, b)
    return t


def slugify(text):
    text = text.lower().replace("&", " and ").replace("'", "").replace("\u2019", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def parse_date(t):
    t = t.strip().rstrip(".").strip()
    m = re.match(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{2})$", t)
    if m:
        return dt.date(2000 + int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.match(r"^(?:(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)|([A-Za-z]+)\s*(\d{1,2})(?:st|nd|rd|th)?)(?:\s+(\d{4}))?$", t)
    if m:
        day, mon = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
        if mon[:3].lower() in MONTHS:
            return dt.date(int(m.group(5) or YEAR), MONTHS[mon[:3].lower()], int(day))
    return None


LOOSE_DATE = re.compile(r"^[(\d]*[A-Z(]?[a-z]*\.? ?[(\d][\d()a-z/ -]*(\d{4})?\??\.?$|^[A-Z][a-z]+ +\d{4}$|^[A-Z][a-z]+ \(?\d.*$")


MONTH_WORD = re.compile(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b")


def main(folder, year):
    global FIXES, YEAR
    YEAR, cfg = year, YEARS[year]
    FIXES = cfg["fixes"]
    ps, _ = paras(Path(folder) / cfg["doc"])
    lines = {i: t for i, (tag, t) in enumerate(ps) if t.strip()}
    starts = sorted([e[0] for e in cfg["entries"]] + list(cfg["skip"]) + list(cfg["breaks"]))
    made, seen = 0, set()
    for entry in cfg["entries"]:
        idx, section, title, nwhere = entry[:4]
        opt = entry[4] if len(entry) > 4 else {}
        end = min([s for s in starts if s > idx] + [10 ** 6])
        chunk = [tidy(lines[i]) for i in sorted(lines) if idx < i < end]
        chunk = [c for c in chunk if c.lower() not in ("hotel", "restaurant", "pub/restaurant") and c not in cfg["drop"]]
        head, rest = chunk[:nwhere], chunk[nwhere:]
        date = None
        if rest and len(rest[-1]) < 45 and (parse_date(rest[-1]) or ("date" in opt and (LOOSE_DATE.match(rest[-1]) or (len(rest[-1]) < 30 and MONTH_WORD.search(rest[-1]))))):
            date = parse_date(rest[-1]); rest = rest[:-1]
        body = []
        for para in rest:
            if re.match(r"^[A-Z][a-z]+:$", para):                      # "Accommodation:", "Dinner:"
                body.append("### " + para[:-1])
            elif body and not body[-1].startswith("###") and ((not re.search(r"[.!?)]$", body[-1]) and para[:1].islower()) or body[-1].endswith(" and")):
                body[-1] += " " + para                                 # a sentence split over two lines in the document
            else:
                body.append(para)
        if body:
            body[0] = body[0][:1].upper() + body[0][1:]
        text = "\n\n".join(body)
        meta = {"title": title}
        if opt.get("tagline"):
            meta["tagline"] = opt["tagline"]
        where, web = [], []
        for h in head:
            link = re.search(r"\[LINK ([^|]+)\|", h)
            if link:
                web.append(link.group(1))
            elif h.lower().startswith(("http", "www")):
                web.append(h)
            elif not h.lower().startswith("reservations"):
                where.append(h)
        if opt.get("where") or where:
            w = opt.get("where") or ", ".join(x.rstrip(",. ") for x in where).replace(", (", " (")
            meta["where"] = w.replace(" UK", "").replace(", GB ", " ").rstrip(". ")
        if web:
            meta["website"] = web[0].strip()
        if "date" in opt:
            meta["date"] = opt["date"]
            if opt.get("label"):
                meta["date_label"] = opt["label"]
        elif date:
            meta["date"] = date.isoformat()
        else:
            sys.exit(f"No date for {title} (last line: {rest[-1] if rest else None!r})")
        meta["source"] = f"{Path(cfg['doc']).name}, paragraph {idx}"
        dest = SRC / "reviews" / section / (opt.get("slug") or slugify(title))
        if dest in seen:
            sys.exit(f"Two entries share {dest}")
        seen.add(dest)
        dest.mkdir(parents=True, exist_ok=True)
        fm = "".join(f"{k}: {v}\n" for k, v in meta.items())
        (dest / "review.md").write_text(f"---\n{fm}---\n\n{text}\n", encoding="utf-8")
        made += 1
        print(f"{section:18} {meta['date']} {meta.get('date_label',''):24} | {title} | {meta.get('where','')} | {meta.get('website','')} | {len(text)} | {text[:40]!r} ... {text[-40:]!r}")
    print(made, "reviews written;", len(cfg["skip"]), "left out")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
