#!/usr/bin/env python3
"""Import of Janet's yearly 'Book Reviews 20xx.odt' documents into _source/reviews/books/.

Usage: python3 _source/tools/import_books.py "<archive folder>" <year>
The archive folder is Nick's 'Book reviews' folder (it holds 'Reviews 2026', 'Reviews 2025', ...).
Everything particular to a year (document, pictures, typo fixes, odd dates) is in YEARS below.
Re-running overwrites that year's imported reviews, so do not hand-edit them and then re-run.
Entries with almost no review text (under MIN_TEXT characters) are left out and listed.
"""
import re, sys, json, datetime as dt
from pathlib import Path
from PIL import Image, ImageOps
sys.path.insert(0, str(Path(__file__).parent))
from odt_text import paras

SRC = Path(__file__).resolve().parents[1]
MONTHS = {m: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())}

MIN_TEXT = 70

YEARS = {
 2026: dict(
    doc="Reviews 2026/Book Reviews 2026.odt",
    # Slips of the keyboard put right. Janet's wording is otherwise untouched.
    fixes=[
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
    ],
    pics={("fiction", 2): "Reviews 2026/Review Pics/SBPCover.jpg", ("fiction", 3): "Reviews 2026/Review Pics/The Guardians.jpg",
          ("fiction", 4): "Reviews 2026/Review Pics/BrokenHarbour.jpg", ("fiction", 7): "Reviews 2026/Review Pics/DeathInPrint.jpg",
          ("fiction", 8): "Reviews 2026/Review Pics/TableForTwo.jpg", ("fiction", 9): "Reviews 2026/Review Pics/GervasePhinn.jpg",
          ("fiction", 11): "Reviews 2026/Review Pics/EchoesInTheCotswolds.jpg", ("fiction", 15): "Reviews 2026/Review Pics/WhenTheNightEnds.jpg",
          ("fiction", 16): "Reviews 2026/Review Pics/Keeper-of-Lost-Children-by-Sadeqa-Johnson-February-2026.jpeg",
          ("fiction", 17): "Reviews 2026/Review Pics/817b38_d71bd1faf54a43448ac1565f3c87ce12~mv2.jpg",
          ("fiction", 19): "Reviews 2026/Review Pics/WeSolveMurders.jpg", ("fiction", 20): "Reviews 2026/Review Pics/InvisibleOnes.jpg",
          ("fiction", 23): "Reviews 2025/Review Pictures 2025/GirlInCellar.jpg", ("fiction", 24): "Reviews 2026/Review Pics/s-l1600.jpg",
          ("fiction", 25): "Reviews 2026/Review Pics/MarthasStory.jpg", ("fiction", 26): "Reviews 2026/Review Pics/pro_pbid_249565-3076932588.jpg",
          ("fiction", 28): "Reviews 2026/Review Pics/ComfortableCairs.jpg", ("fiction", 32): "Reviews 2025/Review Pictures 2025/9781529155327.jpg",
          ("fiction", 35): "Reviews 2025/Review Pictures 2025/InTooDeep.jpg",
          ("non-fiction", 5): "Reviews 2026/Review Pics/2026 Nonfiction/ReadingTheGlass.jpg", ("non-fiction", 10): "Reviews 2026/Review Pics/LostInTranslation.png"},
    # where the document gives no exact day: (sort date, text to show; "none" shows nothing)
    dates={("fiction", 33): ("2026-08-28", "Did not finish, August 2026"), ("fiction", 37): ("2026-09-30", "none"),
           ("non-fiction", 2): ("2026-02-20", "February 2026")},
    tagline={("fiction", 25)},          # fiction entries whose second line is the book's subtitle, not a series
    # The Director: no author in Janet's document; Nick confirmed Daniel Kehlmann (11 Dec 2026). Its address stays as first published.
    override={("fiction", 33): {"author": "Daniel Kehlmann", "slug": "the-director"}},
    untabbed=("The Director",),         # entry lines that have no tab between title and author
    links=[("The Spy and the Devil (link)", "[The Spy and the Devil](/books/non-fiction/the-spy-and-the-devil-tim-willasey-wilsey/)"),
           ("As in Venezuela (link)", "As in [Venezuela](/books/non-fiction/in-venezuela-michael-palin/)"),
           ('"When the Guilty Cry" (link)', '"[When the Guilty Cry](/books/fiction/when-the-guilty-cry-m-j-lee/)"'),
           ('"(link)', '"'), (" (link)", "")],   # "Rules of Civility": link once its year is imported
 ),
 2025: dict(
    doc="Reviews 2025/Book Reviews 2025.odt",
    fixes=[
        ("and is is easy", "and it is easy"), ("Marvellous Mixture are", "Marvellous Mixture\u201d are"), ("brought up my their mother", "brought up by their mother"),
        ("disappearance of of three", "disappearance of three"), ("Gamache (14 )", "Gamache (14)"), ("Curse of the Pharoahs", "Curse of the Pharaohs"),
        ("is afar more personal", "is far more personal"), ("paedeatric", "paediatric"), ("but also. of the concept", "but also of the concept"),
        ("Abigails mother", "Abigail's mother"), ("(BLCC2016)", "(BLCC 2016)"), ("( BLCC series)", "(BLCC series)"),
        ("( charity shop purchase)", "(charity shop purchase)"), ("inspector Blampignon", "Inspector Blampignon"),
        ("rescue teams.; the", "rescue teams; the"), ("Dyke(1981/ 1982)", "Dyke (1981/1982)"), ("Kennett & Avon", "Kennet & Avon"),
        ("June11th", "June 11th"), ("Echoes of the Dead", "Echo of the Dead"), ("The Thing Round Your Neck", "The Thing Around Your Neck"),   # title as on the book (Nick, 11 Dec 2026)
    ],
    pics={("fiction", 1): "Reviews 2025/Review Pictures 2025/SixMotivesForMurder.jpg", ("fiction", 2): "Reviews 2025/Review Pictures 2025/SparringPartners.jpg",
          ("fiction", 6): "Reviews 2025/Review Pictures 2025/MurderInVienna.jpg", ("fiction", 7): "Reviews 2025/Review Pictures 2025/The-Long-Call.jpg",
          ("fiction", 13): "Reviews 2025/Review Pictures 2025/WhenGuiltyCry.jpg", ("fiction", 16): "Reviews 2025/Review Pictures 2025/9781529386622.jpg",
          ("fiction", 20): "Reviews 2025/Review Pictures 2025/BreathOnDyingEmbers.jpg", ("fiction", 21): "Reviews 2025/Review Pictures 2025/AnthemForDoomedYouth.jpg",
          ("fiction", 22): "Reviews 2025/Review Pictures 2025/murder-under-the-tuscan-sun-cover.jpg", ("fiction", 25): "Reviews 2025/Review Pictures 2025/lyinggame.jpg",
          ("fiction", 28): "Reviews 2025/Review Pictures 2025/DeathOfKingfisher.jpg", ("fiction", 31): "Reviews 2025/Review Pictures 2025/HiddenDepths.jpg",
          ("fiction", 34): "Reviews 2025/Review Pictures 2025/HarbourStreet.jpg", ("fiction", 36): "Reviews 2025/Review Pictures 2025/TrustYourEyes.jpg",
          ("fiction", 37): "Reviews 2025/Review Pictures 2025/BookOfBeginnings.jpg", ("fiction", 38): "Reviews 2025/Review Pictures 2025/TheEstate.jpg",
          ("fiction", 45): "Reviews 2025/Review Pictures 2025/CluffStandsFirm.jpg",
          ("non-fiction", 1): "Reviews 2025/Review Pictures 2025/Non fiction/HolyGound.jpg",
          ("non-fiction", 2): "Reviews 2025/Review Pictures 2025/Non fiction/WorldIn80Plants.jpg",
          ("non-fiction", 10): "Reviews 2025/Review Pictures 2025/Non fiction/Wales.jpg"},
    dates={("non-fiction", 7): ("2025-05-17", "17 May 2025 (read over 3 weeks)")},
    tagline={("fiction", 43)},
    # entries whose first line runs several things together in the document
    override={("fiction", 22): {"published": ""},
              ("fiction", 30): {"slug": "echoes-of-the-dead-alex-gray"},
              ("fiction", 43): {"slug": "the-thing-round-your-neck-chimamanda-ngozi-adichie"},      # address stays as first published
              ("fiction", 55): {"author": "James Patterson & Tad Safran", "published": "2022", "rec": "Cover blurb, Season"},
              ("non-fiction", 2): {"published": "2021 (illustrations by Lucille Clerc)"},
              ("non-fiction", 4): {"rec": "Friends (R&EK) \u2013 Bought from Charity shop", "split_body_at": "A couple in their 60s"}},
    links=[("(A Breath on Dying Embers Link)", "([A Breath on Dying Embers](/books/fiction/a-breath-on-dying-embers-denzil-meyrick/))"),
           ("Barn Owl book.(link)", "[Barn Owl book](/books/non-fiction/the-book-of-the-barn-owl-sally-coulthard/)."),
           ("[LINK https://www.sallycoulthard.co.uk/books|https://www.sallycoulthard.co.uk/books]", "[sallycoulthard.co.uk/books](https://www.sallycoulthard.co.uk/books)")],
 ),
 2024: dict(
    doc="Reviews 2024/Book reviews.odt",
    fixes=[
        ("(originally1944)", "(originally 1944)"), ("Ann Clevess", "Ann Cleeves"), ("Ann Cleves", "Ann Cleeves"), ("Clare Douglas", "Claire Douglas"),
        ("Montral Surete", "Montreal Surete"), ("She is contacted to an American", "She is contracted to an American"), ("smashed skelton", "smashed skeleton"),
        ("connection betwen", "connection between"), ("a re-union school friends", "a re-union of school friends"), ("Vers suspects", "Vera suspects"),
        ("ofJonathan", "of Jonathan"), ("Andy Carterand", "Andy Carter and"), ("found the the first", "found the first"), ("( 21)", "(21)"),
        ("( 2013 BLCC)", "(2013 BLCC)"), ("an american lady", "an American lady"), ("new(to me)", "new (to me)"), ("crime part from the period", "crime apart from the period"),
        ("all the character are", "all the characters are"), ("starts discreetly investigate", "starts to discreetly investigate"), ("Savernake ,", "Savernake,"),
        ('her"pilgrimages"', 'her "pilgrimages"'), ("LIbrary", "Library"), ("Storyof", "Story of"), ("Pricess of Altai", "Princess of Altai"),
        ("Meditteranean", "Mediterranean"), ("nonethelsss", "nonetheless"), ("Macchu Picchu", "Machu Picchu"), ("raialism", "racialism"),
        ("ago, a racial attitudes", "ago, and racial attitudes"), ("( whites, naturally)", "(whites, naturally)"), ("nature though experiencing", "nature through experiencing"),
        ("how other church cope", "how other churches cope"), ("shady characters A sad story", "shady characters. A sad story"), ("A Serious, but", "A serious, but"),
        ("Detective Agency ( )", "Detective Agency"), ("black girl, no magic:", "black girl, no magic"), ("rather silly ,", "rather silly,"), ("beginning ,", "beginning,"),
        ("living there ;", "living there;"),
        # names of real people, as printed on the covers
        ("Stephen Cotterell", "Stephen Cottrell"), ("Stanley Spence by", "Stanley Spencer by"), ("Kimberley Macintosh", "Kimberly McIntosh"),
    ],
    pics={("fiction", 1): "Reviews 2024/Review Pictures 2024/Shack.jpg", ("fiction", 2): "Reviews 2024/Review Pictures 2024/MurderAfterChristmas.jpg", ("fiction", 3): "Reviews 2024/Review Pictures 2024/CrystalPalace.jpg", ("fiction", 4): "Reviews 2024/Review Pictures 2024/LostDaughter.jpg",
          ("fiction", 5): "Reviews 2024/Review Pictures 2024/QuestionsForDeadMan.jpg", ("fiction", 6): "Reviews 2024/Review Pictures 2024/BlackWidows.jpg", ("fiction", 7): "Reviews 2024/Review Pictures 2024/Shack.jpg", ("fiction", 8): "Reviews 2024/Review Pictures 2024/ElegyForEddiejpg.jpg",
          ("fiction", 9): "Reviews 2024/Review Pictures 2024/MaureenFry.jpg", ("fiction", 10): "Reviews 2024/Review Pictures 2024/TheCatch.jpg", ("fiction", 11): "Reviews 2024/Review Pictures 2024/MurderInside.jpg", ("fiction", 12): "Reviews 2024/Review Pictures 2024/HeronsCry.jpg",
          ("fiction", 13): "Reviews 2024/Review Pictures 2024/NatureOfTheBeast.jpg", ("fiction", 14): "Reviews 2024/Review Pictures 2024/SoShallYouReap.jpg", ("fiction", 15): "Reviews 2024/Review Pictures 2024/ThenSheVanishes.jpg", ("fiction", 16): "Reviews 2024/Review Pictures 2024/DeathAtSeaside.jpg",
          ("fiction", 17): "Reviews 2024/Review Pictures 2024/MysteryInWhite.jpg", ("fiction", 18): "Reviews 2024/Review Pictures 2024/LadyInTheLake.jpg", ("fiction", 21): "Reviews 2024/Review Pictures 2024/BeautifulMystery.jpg", ("fiction", 22): "Reviews 2024/Review Pictures 2024/RequiemForMezzo.jpeg",
          ("fiction", 23): "Reviews 2024/Review Pictures 2024/ProdigalSummer.jpg", ("fiction", 24): "Reviews 2024/Review Pictures 2024/mistletoe-and-murder.jpeg", ("fiction", 25): "Reviews 2024/Review Pictures 2024/DoNotDisturb.jpg",
          ("fiction", 26): ("Reviews 2024/Review Pictures 2024/GreatReckoning.jpg", "trim"), ("fiction", 27): "Reviews 2024/Review Pictures 2024/RattleHisBones.jpg", ("fiction", 28): ("Reviews 2024/Review Pictures 2024/GlassHouses.jpg", "right-half"),
          ("fiction", 29): "Reviews 2024/Review Pictures 2024/WorldOfProse.jpg", ("fiction", 30): "Reviews 2024/Review Pictures 2024/RaiseElephant.jpg", ("fiction", 31): "Reviews 2024/Review Pictures 2024/TroublesomeTourist.jpg", ("fiction", 33): "Reviews 2024/Review Pictures 2024/BeforeWeSayGoodbye.jpg",
          ("fiction", 34): "Reviews 2024/Review Pictures 2024/StyxStones.jpg", ("fiction", 37): "Reviews 2024/Review Pictures 2024/Unsheltered.jpg", ("fiction", 38): ("Reviews 2024/Review Pictures 2024/MurderInTheVillage.jpg", "trim"), ("fiction", 42): "Reviews 2024/Review Pictures 2024/DieLaughing.jpg",
          ("fiction", 43): "Reviews 2024/Review Pictures 2024/ConsequencesOfFear.jpg", ("fiction", 44): "Reviews 2024/Review Pictures 2024/RagingStorm.jpg", ("fiction", 46): "Reviews 2024/Review Pictures 2024/DeadInTheWater.jpg", ("fiction", 50): "Reviews 2024/Review Pictures 2024/TheCanalMurders.jpg",
          ("fiction", 51): "Reviews 2024/Review Pictures 2024/Showstopper.jpg", ("fiction", 52): "Reviews 2024/Review Pictures 2024/SantKlausMurder.jpg",
          ("non-fiction", 1): "Reviews 2024/Review Pictures 2024/NonFiction/PrisonDoctorFinal.jpg", ("non-fiction", 2): "Reviews 2024/Review Pictures 2024/NonFiction/EverythingAboutArt.jpg", ("non-fiction", 4): "Reviews 2024/Review Pictures 2024/NonFiction/ChristInWildernss.jpg",
          ("non-fiction", 5): "Reviews 2024/Review Pictures 2024/NonFiction/NoonereadsTolstoy.jpg", ("non-fiction", 6): "Reviews 2024/Review Pictures 2024/NonFiction/blackgirlnomagic.jpg", ("non-fiction", 7): "Reviews 2024/Review Pictures 2024/NonFiction/YoungNaturalist.jpg",
          ("non-fiction", 8): ("Reviews 2024/Review Pictures 2024/NonFiction/SteepleChasing.png", "trim-top"), ("non-fiction", 9): "Reviews 2024/Review Pictures 2024/NonFiction/LastWilderness.jpg", ("non-fiction", 12): ("Reviews 2024/Review Pictures 2024/NonFiction/XMarksSpot.jpg", "trim")},
    dates={("fiction", 1): ("2024-01-07", "January 2024"), ("fiction", 2): ("2024-01-14", "January 2024"), ("fiction", 3): ("2024-01-21", "January 2024"),
           ("fiction", 4): ("2024-01-28", "January 2024"), ("fiction", 36): ("2024-08-25", "August 2024"), ("fiction", 41): ("2024-10-20", "October 2024"),
           ("non-fiction", 14): ("2024-12-20", "December 2024")},
    tagline={("fiction", 39)},
    skip={("non-fiction", 3)},      # 12 Birds to Save Your Life: only a list of the twelve birds
    override={("fiction", 7): {"title": "The Shack (second reading)", "slug": "the-shack-william-p-young-second-reading"},
              ("fiction", 10): {"slug": "the-catch-mick-herron-2024"},     # Janet read and reviewed it again in 2026
              ("non-fiction", 7): {"rec": "Reputation of author", "second": ""}},
    links=[("(link to Stephen Cottrell)", "(see [Christ in the Wilderness](/books/non-fiction/christ-in-the-wilderness-stephen-cottrell/))")],
 ),
}
FIXES = []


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
    d = dt.date(int(m.group(5) or YEAR), MONTHS[month.lower()], int(day))
    return d, m.group(6)


YEAR = 2026


def main(folder, year):
    global YEAR, FIXES
    YEAR, cfg = year, YEARS[year]
    FIXES = cfg["fixes"]
    PICS, DATES, TAGLINE_NOT_SERIES, LINKS = cfg["pics"], cfg["dates"], cfg["tagline"], cfg["links"]
    folder = Path(folder)
    ps, _ = paras(folder / cfg["doc"])
    entries, sub, cur = [], None, None
    for tag, raw in ps:
        line = raw.strip()
        if not line:
            continue
        if tag == "h" or line.lower() in ("fiction", "non-fiction", "non fiction", "nonfiction"):
            low = line.lower()
            sub = "fiction" if low == "fiction" else "non-fiction" if low.startswith("non") else sub
            cur = None
            continue
        m = re.match(r"^(\d{1,2})(?:[.,]\s*|\s+)(\S.*)$", line)
        if m and sub and ("\t" in raw or re.search(r"\S {3,}\S", raw) or m.group(2).strip() in cfg.get("untabbed", ())):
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
        if re.match(r"^(DNF|Read)?\s*[A-Z][a-z]+ \d{4}\.?$", t) and (cur["sub"], cur["n"]) in DATES:
            continue
        if not cur["rec"] and not cur["body"] and len(t) < 70:
            cur["second"] = t
            continue
        cur["body"].append(t)

    report, made = [], 0
    for e in entries:
        key = (e["sub"], e["n"])
        ov = cfg["override"].get(key, {})
        if "split_body_at" in ov:          # the review itself is on the title line
            head_text = e["rec"] or e["published"]
            e["body"].insert(0, head_text[head_text.index(ov["split_body_at"]):])
        if key in cfg.get("skip", ()):
            report.append(f"SKIPPED (listed in skip): {e['sub']} {e['n']}. {e['title']}")
            continue
        for k in ("author", "published", "rec", "title", "second"):
            if k in ov:
                e[k] = ov[k]
        paras_ = []
        for para in e["body"]:             # a sentence split over two lines in the document
            if paras_ and not re.search(r"[.!?)\"\u201d:]$", paras_[-1]) and para[:1].islower():
                paras_[-1] += " " + para
            else:
                paras_.append(para)
        body = "\n\n".join(paras_)
        mtail = re.search(r"\s+((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th)(?: \d{4})?)$", body)
        if mtail and not e["date"]:
            e["date"], e["note"] = parse_date(mtail.group(1)); body = body[: mtail.start()]
        if len(body) < MIN_TEXT:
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
        slug = ov.get("slug") or slugify(e["title"] + " " + re.sub(r"\(.*?\)|\"", "", author))
        dest = SRC / "reviews" / "books" / e["sub"] / slug
        src_line = f"source: {Path(cfg['doc']).name},"
        if (dest / "review.md").is_file() and src_line not in (dest / "review.md").read_text(encoding="utf-8"):
            sys.exit(f"{dest} already holds a review from another document: give {key} its own slug in 'override'")
        dest.mkdir(parents=True, exist_ok=True)
        head = [("title", e["title"]), ("author", author), ("published", published), ("series", series), ("tagline", tagline),
                ("recommendation", e["rec"]), ("date", date), ("date_label", label), ("source", f"{Path(cfg['doc']).name}, {e['sub']} no. {e['n']}")]
        if key in PICS:
            pic, mode = PICS[key] if isinstance(PICS[key], tuple) else (PICS[key], "")
            im = ImageOps.exif_transpose(Image.open(folder / pic)).convert("RGB")
            if mode == "right-half":                 # a saved screenshot showing two covers side by side
                im = im.crop((im.width // 2, 0, im.width, im.height))
            if mode == "trim-top":                   # a screenshot with a star rating under the cover
                im = im.crop((0, 0, im.width, int(im.height * 0.9)))
            if mode:                                 # cut away the plain white border
                from PIL import ImageChops
                box = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).point(lambda v: 255 if v > 18 else 0).getbbox()
                im = im.crop(box) if box else im
            im.thumbnail((1200, 1200), Image.LANCZOS)
            im.save(dest / "cover.jpg", "JPEG", quality=85, optimize=True)
            head.append(("cover", "cover.jpg"))
        fm = "".join(f"{k}: {v}\n" for k, v in head if v)
        (dest / "review.md").write_text(f"---\n{fm}---\n\n{body}\n", encoding="utf-8")
        made += 1
        report.append(f"{e['sub']:11} {e['n']:>2} {date} {'pic' if key in PICS else '   '} | {e['title']} | {author} | {published} | {series or tagline} | {e['rec']} | {label or ''} | {len(body)}")
    print("\n".join(report)); print(made, "reviews written")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
