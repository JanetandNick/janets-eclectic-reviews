#!/usr/bin/env python3
"""Import of Janet's yearly 'Various Reviews' documents (restaurants, cafes, hotels, places) into _source/reviews/.

Usage: python3 _source/tools/import_various.py "<archive folder>" <year>      (also: 2024-scotland, the September 2024 trip diary)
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
 2024: dict(
    doc="Reviews 2024/Various reviews.odt", tidy_punct=True, link_text_is_where=True,
    entries=[
    (8, R, "Pasture, Cardiff", 1),
    (20, H, "Hilton Islington, London", 0, D(date="2024-01-16", label="January 2024")),
    (23, R, "Scotch Malt Whisky Society (SMWS), London", 1, D(date="2024-01-16", label="January 2024", where="Greville Street, London")),
    (27, R, "Attica, London", 1, D(date="2024-01-16", label="January 2024")),
    (32, R, "El Inca Plebeyo, London", 2, D(slug="el-inca-plebeyo-london-2024")),
    (39, R, "Pickwick Coffee Club", 0, D(date="2024-01-17", cut=("January 17th 2024",))),
    (43, O, "Grand Central, London to York", 1, D(date="2024-01-18", label="January 2024", where="11.27 service, London to York")),
    (48, R, "Omoni House, York", 1),
    (60, H, "Hilton York", 1, D(date="2024-01-21", label="18–21 January 2024")),
    (66, R, "Rustique, York", 2, D(date="2024-01-19", label="January 2024")),
    (76, R, "Bobos, York", 1, D(date="2024-01-19", label="January 2024", where="York", tagline="Cocktail bar")),
    (80, R, "Hai Zhong Lao, York", 2, D(tagline="Chinese Hotpot & BBQ Restaurant")),
    (87, R, "Lebaneat, York Station", 1, D(where="Platform 5, York station")),
    (92, R, "The Mint House, Ross-on-Wye", 1, D(date="2024-01-25", label="January 2024")),
    (96, R, "Zam Zam, Ross-on-Wye", 1, D(date="2024-01-26", label="January 2024")),
    (102, R, "Avellinos, Ross-on-Wye", 1), (108, R, "Hum Ming Garden, Hereford", 1, D(slug="hum-ming-garden-hereford-2024")),
    (114, R, "Burger King, Ross-on-Wye", 1),
    (119, H, "Doubletree by Hilton Coventry", 1, D(slug="doubletree-by-hilton-coventry-2024", date="2024-02-08", label="February 2024", list=True)),
    (131, H, "Hilton Garden Inn, Doncaster Racecourse", 2), (139, R, "Estabulo, Doncaster", 1), (144, R, "Yaks & Yetis, Ross-on-Wye", 0, D(slug="yaks-and-yetis", where="Ross-on-Wye")),
    (149, R, "China Boy Jo, Ross-on-Wye", 1, D(date="2024-02-23", label="17 and 23 February 2024")),
    (157, R, "Ikea Restaurant, Cardiff", 1), (162, R, "La'De Kitchen, Hereford", 2), (174, R, "Two Bridges Tapas, Hereford", 2),
    (184, H, "The Feathers Hotel, Ludlow", 2), (192, R, "The Angel, Ludlow", 2),
    (202, R, "The Walnut Tree, Llanddewi Skirrid", 2, D(cut=("See menu",))),
    (217, R, "Mangia Bene, London", 1), (222, R, "The Penny Farthing, Aston Crews", 2), (234, R, "Temple Bar Inn, Ewyas Harold", 2),
    (246, H, "Voco Hotel, Oxford", 1, D(date="2024-04-10", label="April 2024")),
    (256, H, "Fellows House Hotel (Hilton), Cambridge", 1, D(date="2024-04-12", label="April 2024")),
    (263, R, "Polish Restaurant & Club, Cambridge", 2, D(date="2024-04-13", label="April 2024")),
    (269, R, "Ferry Inn, Stokesby", 1, D(date="2024-04-15", label="April 2024")),
    (288, R, "Oasis Indian Dining, Stalham", 1),
    (293, R, "The Falgate Inn, Potter Heigham", 1, D(slug="falgate-inn-potter-heigham-2024", date="2024-04-21", label="April 2024")),
    (297, R, "Soyokaze, Norwich", 2), (309, R, "French Living, Nottingham", 2), (318, R, "Gusto, Nottingham", 2),
    (330, H, "Hilton Garden Inn, Heathrow Hatton Cross", 1),
    (336, O, "British Airways Club Europe, Heathrow to Paphos", 0),
    (344, HA, "Madama Residence, Nicosia", 2, D(date="2024-06-20", label="June 2024")),
    (353, RE, "Piatsa Gourounaki, Nicosia", 1, D(date="2024-06-20", label="June 2024")),
    (357, RE, "Pasta Square, Nicosia", 1, D(date="2024-06-21", label="June 2024")),
    (362, RE, "Ledrahan, Nicosia", 1),
    (385, RE, "Madami – Mom’s Vietnamese Kitchen, Berlin", 1, D(slug="madami-moms-vietnamese-kitchen-berlin", date="2024-06-24", label="June 2024")),
    (406, RE, "Le Epicure, Haldensleben", 1, D(date="2024-06-25", label="June 2024")),
    (410, RE, "Phuong Anh, Haldensleben", 2, D(date="2024-06-27", label="June 2024")),
    (414, RE, "Die Blechtrommel, Haldensleben", 1, D(date="2024-06-27", label="June 2024")),
    (418, RE, "The Malt Whisky Bar, Haldensleben", 1, D(date="2024-06-28", label="June 2024")),
    (424, HA, "Hotel Wolfsburg Centrum", 1, D(date="2024-06-29", label="June 2024")),
    (428, RE, "Sky Lounge and View Bar, Wolfsburg", 1, D(date="2024-06-29", label="June 2024")),
    (432, RE, "An Nam, Wolfsburg", 1),
    (440, HA, "Wasserturm Hotel, Cologne", 1, D(date="2024-06-30", label="June 2024", where="Cologne, Germany", tagline="Hilton Curio Collection")),
    (446, RE, "La Piazza, Cologne", 0, D(date="2024-06-30", label="June 2024", where="Cologne")),
    (449, O, "Eurostar Comfort Class, Cologne to Paris", 0),
    (456, RE, "Terminus Nord, Paris", 1, D(date="2024-07-01", label="July 2024")),
    (463, R, "The Winchester Bike Hub", 1, D(date="2024-07-11", label="July 2024")),
    (468, H, "Leonardo Grand Harbour Hotel, Southampton", 1, D(date="2024-07-12", label="July 2024")),
    (486, R, "The Place to Eat, John Lewis, Southampton", 1, D(date="2024-07-13", label="July 2024")),
    (490, R, "The Refectory, Winchester Cathedral", 1), (496, R, "Miros, Hereford", 2), (503, R, "The Wyche Inn, Malvern", 2),
    (522, R, "Penygawse Tea Rooms, Llandovery", 2),
    (555, R, "Portofino, Bath", 1, D(date="2024-08-03", label="August 2024", tagline="Oyster Bar & Mediterranean Restaurant")),
    (560, R, "The Architect, Bath", 1, D(date="2024-08-04", label="August 2024")),
    (566, R, "Ole, Bath", 2, D(date="2024-08-04", label="August 2024")),
    (581, R, "Thalio, Bridgnorth", 1), (595, R, "Cote Brasserie, Henley-on-Thames", 1), (629, R, "eN Sushi, Hereford", 2),
    (637, R, "Toby Carvery, Loughborough", 1, D(date="2024-11-20", label="November 2024")),
    (642, H, "Hilton Metropole, Birmingham NEC", 1),
    (648, R, "Brightsmiths on the Water, Birmingham NEC", 1, D(where="Hilton Metropole, Birmingham NEC")),
    (654, R, "China Court Restaurant, Birmingham", 0), (661, R, "Man of Ross, Ross-on-Wye", 0),
    ],
    # unfinished in the document (no text, notes or a menu only, or a gap such as "xxx")
    skip={15: "The Red Lion, Peterstow (notes)", 55: "Monk Bar Model Shop, York (no text)", 211: "Masigo, London (description of the Dosirak left as dots)",
        276: "Fur and Feather, Woodbastwick (has 'xxx')", 282: "The Crown, Smallburgh (has 'xx')", 369: "Lufthansa Business, Paphos to Munich (no text)",
        371: "Hilton Munich Airport (no text)", 374: "Doubletree by Hilton Berlin Ku'Damm (no text)", 379: "Miss Pho, Berlin (notes)",
        391: "Dae Mon, Berlin (has 'xx')", 398: "La Sepia, Berlin (one line)", 403: "Jacobstrasse 15, Haldensleben (stops mid-sentence)",
        472: "Argento, Southampton (no text)", 478: "Shanghai 1814, Southampton (no text)", 482: "Edo Asia, Southampton (no text)",
        514: "The Castle Hotel, Llandovery (no text)", 529: "The Waterside Hotel, Poppit Sands (menu notes)", 537: "The Hive, Aberaeron (menu notes)",
        573: "The Railway Inn, Malvern (ends 'Nick had .....'; picture RailwayInn.jpg waiting)", 587: "No. 3, Ross-on-Wye (no text)",
        601: "Purple Mango, Banbury (has 'xxx')", 608: "The Royal Oak, Prestbury (menu notes)", 618: "Bellanger, London (menu notes)",
        665: "Tweet Bar and Kitchen, Ross-on-Wye (no text)", 671: "Anatolian Palace, Gloucester Docks (notes)"},
    breaks={244, 329, 461, 512},
    drop=("With B&B", "[LINK https://www.theguardian.com/food/2023/apr/16/jay-rayner-restaurant-review-the-kolossi-attica-london-much-better-than-revelatory|https://www.theguardian.com/food/2023/apr/16/jay-rayner-restaurant-review-the-kolossi-attica-london-much-better-than-revelatory]"),
    fixes=[
    ("pretty full. The only", "pretty full). The only"), ("e.g a 1.2kg", "e.g. a 1.2kg"), ("these each come a choice", "these each come with a choice"),
    ("On bur route", "On bus route"), ("coffee as counter", "coffee at counter"), ("last year. Link. We", "last year. We"), ("18-21,2024", "18-21, 2024"),
    ("but mor expensive", "but more expensive"), ("become licenced", "become licensed"), ("a cheap as you expect", "as cheap as you expect"),
    ("unfamiliar,. What", "unfamiliar. What"), ("McDonalds", "McDonald's"), ("most rooms", "most rooms)"), ("given uprade", "given upgrade"),
    ("borguignon", "bourguignon"), ("(link to Colosseo and Indus opposite roundabout)", "(Colosseo and Indus opposite roundabout)"), ("nimute", "minute"),
    ("Char Sui", "Char Siu"), ("3 per person. We ordered", "3 per person."), ("Cirencester (link)", "Cirencester"), ("was bought after", "was brought after"),
    ("econonical", "economical"), ("ex.grat", "ex. grat"), ("ex grat", "ex. grat"), ("each(given 5)", "each (given 5)"), ("lunch with t & a", "lunch with T & A"),
    ("managed more than", "manage more than"), ("ans our bill", "and our bill"), ("unlee you", "unless you"), ("they has sold out", "they had sold out"),
    ("Rogon Josh", "Rogan Josh"), ("not eat is as often", "not eat it as often"), ("when were in Nottingham", "when we were in Nottingham"),
    ("Cerviche", "Ceviche"), ("I has a similar", "I had a similar"), ("pea puree include al dente", "pea puree included al dente"),
    ("several wears before", "several years before"), ("averagein flight", "average in flight"), ("Asmoked", "A smoked"), ("chocolate mouse", "chocolate mousse"),
    ("tranfer", "transfer"), ("€€34", "€34"), ("calmari", "calamari"), ("impotantly", "importantly"), ("pitts and salad", "pitta and salad"),
    ("appeared to Tzatziki", "appeared to be Tzatziki"), ("each od salmon", "each of salmon"), ("waashed", "washed"), ("that!The", "that! The"),
    ("emrged", "emerged"), ("raher", "rather"), ("more seting", "more seating"), ("This we did - photo!", "This we did."), ("grat. Came to", "grat. came to"),
    ("exten.sion", "extension"), ("upgaded", "upgraded"), ("separate loung ", "separate lounge "), ("our scence", "our scene"),
    ("(link La Piazza)", "(see [La Piazza](/restaurants/europe/la-piazza-cologne/))"), ("July1st", "July 1st"), ("as Neither Nick", "as neither Nick"),
    ("passes though", "passes through"), ("shopping mall. We didn’t", "shopping mall."), ("of “Refectory”.", "of “Refectory”)."),
    ("mear lunctime", "near lunchtime"), ("next vihsit", "next visit"), ("had obvious not", "had obviously not"), ("Nick just has an espresso", "Nick just had an espresso"),
    ("scallops stater", "scallops starter"), ("bruscheta", "bruschetta"), ("the Archtect", "the Architect"), ("large glaa of", "large glass of"),
    ("just ubder", "just under"), ("mild side. but", "mild side, but"), ("naan( smaller", "naan (smaller"), ("gyosa", "gyoza"), ("arrivd", "arrived"),
    ("and french beans,.", "and French beans."), ("Dauphoise", "Dauphinoise"), ("definitely also chosen", "definitely also have chosen"),
    ("surroundin ", "surrounding "), ("easch", "each"), ("suposedly", "supposedly"), ("been givn", "been given"), ("coffeee", "coffee"),
    ('"Lamb Cannon with', '"Lamb Cannon" with'), ("resaurant", "restaurant"), ("KIng Prawn", "King Prawn"), ("We intened", "We intended"),
    ("pastrries", "pastries"), ("Nick hasd", "Nick had"), ("Cheung Ying", "Chung Ying"), ("beef chcken", "beef, chicken"), ("We both has beef", "We both had beef"),
    ("Dauphiois", "Dauphinoise"), ("January21st", "January 21st"), ("Platform 5 York", "Platform 5, York"),
    ],
 ),
 "2024-scotland": dict(
    doc="Reviews 2024/Scottish adventure reviews.odt", year=2024, tidy_punct=True, drop_re=r"^[0-9OL, ]*Booked$",
    # a trip diary: the dates come from its "7th-8th" headings
    entries=[
    (9, H, "Doubletree by Hilton, Liverpool", 1, D(date="2024-09-07")), (12, R, "Jumbo City, Liverpool", 1, D(date="2024-09-07")),
    (20, H, "Brantwood Country Hotel, Stainton", 1, D(date="2024-09-08", where="Stainton, Penrith, Cumbria CA11 0EP")),
    (25, R, "The Village Rest, Luss", 1, D(date="2024-09-09")), (29, H, "Village Inn, Arrochar", 2, D(date="2024-09-09")),
    (36, R, "Kilmartin Hotel, Kilmartin", 2, D(date="2024-09-10")), (47, H, "Muthu Alexandra Hotel, Oban", 2, D(date="2024-09-10")),
    (74, H, "Loch Shiel Hotel, Acharacle", 2, D(date="2024-09-13")), (82, R, "The Seafood Shack, Arisaig", 2, D(date="2024-09-14")),
    (88, H, "Morar Hotel, Morar", 1, D(date="2024-09-14")), (96, R, "Hector's Bothy, Kyle of Lochalsh", 1, D(date="2024-09-15")),
    (106, R, "Applecross Inn, Applecross", 1, D(date="2024-09-16")), (110, H, "The Millcroft Hotel, Gairloch", 1, D(date="2024-09-16")),
    (118, R, "Driftwood Cafe, Lochinver", 1, D(date="2024-09-17")), (124, H, "The Caledonian Hotel, Ullapool", 1, D(date="2024-09-17")),
    (128, R, "Caley Inn Bar & Bistro, Ullapool", 1, D(date="2024-09-17")), (142, H, "The Tongue Hotel, Tongue", 1, D(date="2024-09-18")),
    (148, H, "Seaview Hotel, John O'Groats", 1, D(date="2024-09-19")), (157, P, "Grey Cairns of Camster", 0, D(date="2024-09-20")),
    (160, P, "Timespan Museum & Cafe, Helmsdale", 1, D(date="2024-09-20")), (166, H, "The Royal Hotel, Tain", 1, D(date="2024-09-20")),
    (172, R, "Greens Restaurant, Tain", 2, D(date="2024-09-20")), (184, H, "Highlander Hotel, Newtonmore", 1, D(date="2024-09-21")),
    (194, R, "Hettie's Tea Room, Pitlochry", 2, D(date="2024-09-22")), (202, H, "Doubletree by Hilton, North Queensferry", 1, D(date="2024-09-22")),
    (222, R, "Falstone Tea Rooms, Falstone", 0, D(date="2024-09-24")),
    (235, R, "Baltic Kitchen, Gateshead", 2, D(date="2024-09-25", label="September 2024", where="Baltic Centre for Contemporary Art, Gateshead Quays, South Shore Road, Gateshead NE8 3BA")),
    (240, R, "Sapori, Gateshead", 1, D(date="2024-09-26", label="September 2024")),
    (272, R, "Rustique, York", 1, D(slug="rustique-york-september-2024", date="2024-09-29")),
    ],
    skip={3: "Milano's, Oswestry (notes)", 41: "Loch Melfort Hotel (notes)", 54: "The Green Shack, Oban (a diary note)", 63: "St Columba Hotel, Iona (has 'xxx')",
        70: "Morvern community hub cafe (a diary note)", 100: "The Strathcarron Hotel (ends 'and ?')", 132: "Inverewe Garden (notes)", 137: "Corrieshalloch Gorge (notes)",
        178: "Highland Wildlife Park (notes)", 215: "The Pheasant Inn, Stannersburn (has 'xxx')", 229: "Leonardo Quayside, Newcastle (no text)",
        231: "Pitcher & Piano, Newcastle (one line)", 244: "Cote Brasserie, Newcastle (no text)", 248: "The Quayside (Wetherspoons) (no text)", 250: "Ury, Newcastle (no text)",
        255: "The Botanist, Newcastle (no text; picture the-botanist-newcastle.jpg waiting)", 264: "Angel of the North (one line)", 267: "Durham Cathedral Refectory (no text)",
        270: "Hilton York (one line)", 276: "Chung Ying, Birmingham (menu notes)"},
    breaks={0, 2, 7, 16, 18, 24, 34, 46, 58, 81, 93, 104, 115, 140, 146, 155, 192, 200, 213, 224, 260},
    drop=(),
    fixes=[
    ("situation we, ordered", "situation, we ordered"), ("whitbait", "whitebait"), ("needed an umbrellas", "needed an umbrella"), ("gravy. with a medium", "gravy. With a medium"),
    ("radiator that didn'r", "radiator that didn't"), ("Nick has fish", "Nick had fish"), ("Ariscraig", "Arisaig"), ("2 v.large", "2 v. large"),
    ("afterwards. friendly staff", "afterwards. Friendly staff"), ("book& souvenir", "book & souvenir"), ("4poster", "4 poster"), ("But flora and", "But Flora and"),
    ("a stater special", "a starter special"), ("pleasanr", "pleasant"), ("SanGiovese", "Sangiovese"), ("I has a glass", "I had a glass"),
    ('near lift"meant', 'near lift" meant'), ("as it the seafood offering", "as the seafood offering"), ("but art 1.15pm", "but at 1.15pm"),
    ("a Portuguese tart)", "a Portuguese tart."), ("I has frogs", "I had frogs"), ("ex grat", "ex. grat"), ("pleasant.Took", "pleasant. Took"),
    ("Museum &Cafe", "Museum & Cafe"), ("(Scottish)Eton", "(Scottish) Eton"),
    ],
 ),
}
FIXES, YEAR = [], 2026


PUNCT = False


def tidy(t):
    t = re.sub(r"[ \t\u00a0]+", " ", t).strip()
    if PUNCT:                                   # "( like this )" and "this ," -> "(like this)" and "this,"
        t = re.sub(r"\(\s+", "(", t)
        t = re.sub(r"\s+\)", ")", t)
        t = re.sub(r"(?<=\w)\s+([,.;])(?=\s|$)", r"\1", t)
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
    global FIXES, YEAR, PUNCT
    cfg = YEARS[year]
    YEAR, FIXES, PUNCT = cfg.get("year", year), cfg["fixes"], cfg.get("tidy_punct", False)
    drop_re = re.compile(cfg.get("drop_re", r"$^"))
    ps, _ = paras(Path(folder) / cfg["doc"])
    lines = {i: t for i, (tag, t) in enumerate(ps) if t.strip()}
    starts = sorted([e[0] for e in cfg["entries"]] + list(cfg["skip"]) + list(cfg["breaks"]))
    made, seen = 0, set()
    for entry in cfg["entries"]:
        idx, section, title, nwhere = entry[:4]
        opt = entry[4] if len(entry) > 4 else {}
        end = min([s for s in starts if s > idx] + [10 ** 6])
        chunk = [tidy(lines[i]) for i in sorted(lines) if idx < i < end]
        chunk = [c for c in chunk if c.lower() not in ("hotel", "restaurant", "pub/restaurant") and c not in cfg["drop"]
                 and c not in opt.get("cut", ()) and not drop_re.match(c)]
        head, rest = chunk[:nwhere], chunk[nwhere:]
        date = None
        if rest and len(rest[-1]) < 45 and (parse_date(rest[-1]) or ("date" in opt and (LOOSE_DATE.match(rest[-1]) or (len(rest[-1]) < 30 and MONTH_WORD.search(rest[-1]))))):
            date = parse_date(rest[-1]); rest = rest[:-1]
        body = []
        for para in rest:
            if opt.get("list"):                                        # a review written as headed lists ("Annoying:", "Good: ...")
                m = re.match(r"^([A-Z][a-z]+):\s*(.*)$", para)
                body += (["### " + m.group(1)] + (["- " + m.group(2)] if m.group(2) else [])) if m else ["- " + para]
            elif re.match(r"^[A-Z][a-z]+:$", para):                      # "Accommodation:", "Dinner:"
                body.append("### " + para[:-1])
            elif body and not body[-1].startswith("###") and ((not re.search(r"[.!?)]$", body[-1]) and para[:1].islower()) or body[-1].endswith((" and", " with"))):
                body[-1] += " " + para                                 # a sentence split over two lines in the document
            else:
                body.append(para)
        if body:
            body[0] = body[0][:1].upper() + body[0][1:]
        text = re.sub(r"(\n- [^\n]*)\n(?=\n- )", r"\1", "\n\n".join(body))
        meta = {"title": title}
        if opt.get("tagline"):
            meta["tagline"] = opt["tagline"]
        where, web = [], []
        for h in head:
            link = re.search(r"\[LINK ([^|]+)\|([^\]]*)\]", h)
            if link and cfg.get("link_text_is_where") and not link.group(2).strip().lower().startswith(("http", "www")):
                where.append(link.group(2).strip())                    # a map link whose text is the address
            elif link:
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
        old = dest / "review.md"
        if old.is_file() and f"source: {Path(cfg['doc']).name}," not in old.read_text(encoding="utf-8"):
            sys.exit(f"{dest} already holds a review from another document: give '{title}' its own slug")
        seen.add(dest)
        dest.mkdir(parents=True, exist_ok=True)
        fm = "".join(f"{k}: {v}\n" for k, v in meta.items())
        (dest / "review.md").write_text(f"---\n{fm}---\n\n{text}\n", encoding="utf-8")
        made += 1
        print(f"{section:18} {meta['date']} {meta.get('date_label',''):24} | {title} | {meta.get('where','')} | {meta.get('website','')} | {len(text)} | {text[:40]!r} ... {text[-40:]!r}")
    print(made, "reviews written;", len(cfg["skip"]), "left out")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if sys.argv[2].isdigit() else sys.argv[2])
