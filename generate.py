"""Draw the Saturday 5 December 2026 broadsheet with Pillow and DejaVu."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


GOLD = (232, 184, 75)
WHITE = (255, 255, 255)
MUTED = (159, 179, 200)
SEA = (20, 50, 79)
FRAME = (12, 753, 332, 897)
PAGE = (0, 0, 1024, 1024)
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
NAVY = "#0e1d2c"
PAPER = "#f5f0e4"
STATUS = {
    "CONFIRMED": ("#1c7545", "two or more outlets agree"),
    "OFFICIAL": ("#21568e", "government, army or agency statement"),
    "REPORTED": ("#975c05", "one outlet or witnesses"),
    "CLAIM": ("#aa3436", "a party says it and it is unverified"),
}


@dataclass(frozen=True)
class Story:
    place: str
    field: str
    region: str
    headline: str
    sources: str
    status: str
    location: tuple[float, float]
    deck: str = ""


STORIES = (
    Story("Pakistan", "Security", "Asia", "Raid on Reko Diq gold mine leaves 8 dead",
          "BBC · NYT · CBC", "CONFIRMED", (64, 29),
          "Separatist gunmen stormed Barrick’s mine camp in Balochistan, killing eight, "
          "including three foreigners, among them Australians. Officials say all the attackers died."),
    Story("Fort Hood, Texas", "Justice", "Americas", "US Army executes Hasan at Fort Hood",
          "US ARMY · FRANCE 24 · BBC", "OFFICIAL", (-98, 31),
          "A firing squad put Nidal Hasan to death at the base where he killed 13 people "
          "in 2009. It was the first US military execution since 1961."),
    Story("Ukraine", "War", "Europe", "Drone hits crowd by Ukraine Christmas tree",
          "KYIV INDEPENDENT · GUARDIAN", "REPORTED", (35, 48),
          "A Russian drone struck a gathering in Zaporizhzhia. Kyiv called it vile. "
          "A local ceasefire lets crews repair the nearby nuclear plant’s power lines."),
    Story("Gambia", "Election", "Africa", "Gambians cast marble ballots as Barrow seeks third term",
          "NYT · DW", "OFFICIAL", (-16, 13)),
    Story("Strait of Hormuz", "Conflict", "Middle East", "US pilot pulled from the sea near Iran",
          "US MILITARY", "OFFICIAL", (56, 26)),
    Story("Washington", "Politics", "Americas", "Trump picks UN envoy Mike Waltz as press secretary",
          "CNA · CBC · DW", "OFFICIAL", (-77, 39)),
    Story("Lebanon", "Politics", "Middle East", "Hezbollah chief vows open-ended protests against government",
          "FRANCE 24 · NYT", "REPORTED", (35.5, 34)),
    Story("London", "Security", "Europe", "MI6 chief warns of unprecedented risk from AI and Russian lies",
          "SKY NEWS · KYIV IND.", "OFFICIAL", (0, 51.5)),
    Story("United States", "Tech", "Americas", "OpenAI and Anthropic say finding spurred US encryption alert",
          "BBC", "REPORTED", (-122, 37.5)),
    Story("Uganda", "Disaster", "Africa", "Bus and taxi collide in Kassanda, killing 10 and injuring 6",
          "XINHUA", "REPORTED", (31.8, 0.3)),
    Story("France", "Diplomacy", "Europe", "France to halve tourist visas for Russians in 2027",
          "KYIV INDEPENDENT", "OFFICIAL", (2.3, 48.9)),
)
ALSO = (
    ("French Guiana", "Culture", "Americas", "Six victims of the 1892 Paris human zoo were reburied at home", "AP"),
    ("Afghanistan", "Disaster", "Asia", "A landslide killed 3 in Kunar", "XINHUA"),
    ("Nauru", "Health", "Oceania", "Nauru ordered HIV tests for arrivals from Fiji", "AFP"),
    ("United Nations", "Diplomacy", "Middle East", "UN chief says Iran may reopen Hormuz if the US accepts its nuclear rights", "GUARDIAN"),
    ("Saudi Arabia", "Conflict", "Middle East", "Houthis hit oil and financial targets", "NYT"),
    ("Syria", "Conflict", "Middle East", "Israel says it killed 6 militants in the south", "NYT"),
    ("English Channel", "Migration", "Europe", "An 11-year-old girl died on a migrant boat", "GUARDIAN"),
    ("Greece", "Tech", "Europe", "A cyberattack took the tax website offline", "BBC"),
    ("WEF", "Business", "Europe", "Forum offered ECB chief Christine Lagarde its top job", "CNA"),
    ("New York", "Justice", "Americas", "Mangione asked for a 25-year sentence cap", "CBC · BBC"),
    ("California", "Politics", "Americas", "Trump renamed a forest for John Wayne", "BBC"),
    ("Canada", "Diplomacy", "Americas", "Carney is to receive a European unity prize", "CBC"),
    ("Australia", "Climate", "Oceania", "Heat puts the south-east at high bushfire risk", "CNA"),
    ("Peru", "Climate", "Americas", "El Niño is driving anchovies out of reach", "NYT"),
    ("Formula 1", "Sport", "Middle East", "Hadjar took his first pole in Abu Dhabi", "ABC"),
    ("Football", "Sport", "Europe", "Fans blocked Man United’s bus, delaying the game", "ABC"),
    ("AI", "Tech", "Europe", "An Anthropic investor warned of human extinction risk", "BBC"),
    ("Cricket", "Sport", "Oceania", "Sydney Sixers won the WBBL title in the last over", "ABC"),
)

# Hand-drawn coastline vertices in longitude and latitude, in layer order.
LAND = (
    # Asia
    "30,69 43,68 53,68 60,72 69,73 76,71 86,74 99,76 111,73 124,73 137,72 145,71 156,70 166,68 179,67 179,63 170,62 163,59 161,55 157,51 154,53 156,58 150,59 144,58 139,55 137,50 130,43 129,39 126,38 125,41 121,39 122,35 121,31 119,26 116,23 110,21 108,18 109,14 107,10 104,10 103,2 100,5 98,11 96,16 93,20 89,22 86,20 83,17 81,13 77,8 74,13 72,20 68,23 64,25 60,25 56,27 54,25 58,22 56,18 51,15 45,13 43,16 40,20 36,28 34,31 35,36 29,40 38,43 42,47 48,47 49,52 42,55 31,58",
    # North America
    "-179,66 -169,68 -158,71 -148,70 -140,69 -134,70 -124,70 -113,68 -106,69 -98,71 -91,70 -85,69 -81,65 -86,61 -91,57 -86,54 -81,55 -79,60 -76,63 -68,61 -64,58 -59,54 -58,51 -63,48 -68,47 -71,44 -75,40 -76,36 -80,32 -80,26 -82,25 -84,29 -89,30 -94,29 -97,25 -96,20 -92,18 -88,21 -86,20 -88,16 -85,15 -83,11 -79,9 -77,8 -79,7 -83,9 -87,12 -92,15 -98,17 -104,20 -108,24 -112,29 -115,31 -113,27 -109,23 -112,24 -116,29 -118,33 -122,37 -125,44 -124,49 -128,52 -133,55 -138,59 -146,60 -153,57 -161,55 -168,54 -164,58 -167,61 -173,63",
    # South America
    "-79,8 -76,10 -72,12 -69,10 -64,10 -60,8 -56,6 -52,4 -50,0 -46,-1 -42,-3 -37,-5 -35,-8 -38,-13 -39,-18 -42,-23 -47,-26 -51,-30 -54,-34 -58,-37 -61,-40 -63,-45 -66,-48 -68,-53 -67,-55 -72,-54 -75,-50 -74,-45 -73,-39 -72,-34 -71,-29 -71,-23 -73,-18 -76,-14 -79,-9 -81,-5 -80,0 -77,4",
    # Africa
    "-17,15 -16,21 -13,27 -10,30 -6,35 0,36 7,37 11,36 12,33 16,31 20,32 25,31 30,31 33,29 35,23 39,16 43,12 51,12 49,7 45,2 42,-2 40,-7 39,-13 36,-18 35,-23 32,-27 29,-31 25,-34 19,-35 16,-31 14,-26 12,-21 12,-16 13,-11 10,-6 9,-1 5,4 -1,5 -6,4 -10,6 -13,9 -16,11",
    # Europe
    "-10,36 -9,43 -2,44 -5,48 -2,49 4,51 8,54 10,57 12,56 11,54 16,55 20,55 24,59 27,60 25,65 22,66 19,60 16,57 13,56 11,59 6,60 5,63 10,66 17,69 25,71 30,70 35,68 41,67 48,68 56,69 62,66 60,59 57,53 51,48 46,47 40,47 37,44 32,46 29,45 28,41 24,40 24,36 22,36 20,40 17,42 15,45 12,45 15,41 17,39 16,37 13,38 11,42 8,44 4,43 2,42 0,39 -5,36",
    # Australia
    "113,-22 114,-18 121,-15 125,-14 129,-15 132,-12 136,-12 137,-16 141,-17 142,-11 144,-15 146,-19 149,-22 152,-25 153,-29 151,-34 147,-38 143,-39 140,-37 137,-36 134,-32 129,-32 125,-33 120,-35 116,-35 114,-31 114,-27",
    # Greenland, Arctic Canada, Iceland
    "-73,78 -66,81 -54,82 -44,82 -32,82 -22,81 -17,78 -19,75 -22,72 -24,69 -30,67 -38,65 -43,60 -47,61 -50,65 -54,69 -56,73 -62,75",
    "-124,73 -120,76 -113,77 -106,75 -99,76 -94,80 -84,81 -75,81 -67,80 -74,77 -82,75 -80,72 -72,73 -66,70 -63,66 -69,63 -76,65 -79,69 -87,72 -97,73 -105,72 -116,71",
    "-24,65 -22,66 -17,66 -13,65 -15,64 -20,63",
    # Britain, Ireland, Japan, Taiwan, Philippines
    "-6,50 -3,51 1,51 2,53 -1,55 -2,57 -4,59 -6,58 -5,55 -4,53 -6,52",
    "-10,52 -10,55 -7,55 -6,53 -8,51",
    "130,32 133,34 136,35 139,36 141,41 140,42 143,45 146,44 144,42 142,39 141,35 137,34 134,33 131,31",
    "120,22 122,25 122,24 121,22",
    "120,19 122,18 122,15 124,13 123,11 126,10 126,7 123,6 122,9 121,12 119,15",
    # Sumatra, Borneo, Java, Sulawesi, New Guinea
    "95,6 98,5 102,1 105,-3 106,-6 103,-5 100,-2 97,1",
    "108,1 110,5 115,7 118,5 119,2 117,-1 116,-4 112,-3 109,-1",
    "105,-6 108,-6 112,-7 115,-8 112,-9 108,-8",
    "119,0 122,2 125,2 124,0 122,-1 123,-4 121,-5 120,-2",
    "131,-1 135,-2 138,-2 141,-3 144,-3 147,-6 151,-9 147,-10 143,-8 140,-8 137,-6 135,-4 132,-4",
    # Sri Lanka, Madagascar, Tasmania, New Zealand, Cuba
    "80,10 82,8 82,6 80,6 79,8",
    "49,-12 51,-15 50,-19 47,-24 44,-26 43,-23 44,-19 46,-16",
    "144,-40 148,-40 147,-43 145,-44 144,-42",
    "172,-34 175,-36 178,-37 177,-40 174,-41 174,-38",
    "174,-40 173,-43 170,-46 167,-47 166,-45 168,-43 171,-42",
    "-85,22 -82,23 -79,23 -74,20 -77,19 -81,22",
)


@lru_cache
def font(size, face="DejaVuSans"):
    return ImageFont.truetype(str(FONT_DIR / f"{face}.ttf"), size)


def bold(size):
    return font(size, "DejaVuSans-Bold")


def contains(outer, inner):
    return (outer[0] <= inner[0] and outer[1] <= inner[1]
            and inner[2] <= outer[2] and inner[3] <= outer[3])


def label(draw, point, value, face, color, box, anchor="lt"):
    bounds = draw.textbbox(point, value, font=face, anchor=anchor)
    if not contains(box, bounds):
        raise ValueError(f"Text outside its box: {value!r} ({bounds} vs {box})")
    draw.text(point, value, font=face, fill=color, anchor=anchor)


def wrap(value, face, width, max_lines=None):
    lines = []
    line = ""
    for word in value.split():
        candidate = f"{line} {word}" if line else word
        if face.getlength(candidate) <= width:
            line = candidate
        else:
            if not line or face.getlength(word) > width:
                raise ValueError(f"Word too wide: {word!r}")
            lines.append(line)
            line = word
    lines.append(line)
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError(f"Text needs more than {max_lines} lines: {value!r}")
    return lines


def project(lon, lat):
    left, top, right, bottom = FRAME
    return (round(left + (lon + 180) * (right - left) / 360),
            round(top + (83 - lat) * (bottom - top) / 140))


def circle(point, radius):
    x, y = point
    return x - radius, y - radius, x + radius, y + radius


def badge(draw, point, radius, number, color, size):
    bounds = circle(point, radius)
    draw.ellipse(bounds, fill=color, outline=NAVY)
    label(draw, point, str(number), bold(size), NAVY, bounds, "mm")


def chip(draw, x, y, value, color, size=9, align="left"):
    face = bold(size)
    width = round(face.getlength(value)) + 9
    left = x - width if align == "right" else x
    box = (left, y, left + width, y + size + 5)
    draw.rectangle(box, fill=color)
    label(draw, (left + 4, y + 2), value, face, WHITE, box)
    return box


def paragraph(draw, box, value, face, color, step, max_lines):
    left, top, right, bottom = box
    lines = wrap(value, face, right - left - 1, max_lines)
    for index, line in enumerate(lines):
        y = top + index * step
        label(draw, (left, y), line, face, color, (left - 1, y, right, min(y + step, bottom)))


def headline(draw, box, value, lead):
    left, top, right, bottom = box
    start, minimum, limit = (22, 18, 2) if lead else (15, 12, 3)
    for size in range(start, minimum - 1, -1):
        face = font(size, "DejaVuSerif-Bold") if lead else bold(size)
        lines = wrap(value, face, right - left - 1)
        step = size + 4 if lead else size + 2
        if len(lines) <= limit and top + step * len(lines) <= bottom:
            paragraph(draw, box, value, face, NAVY, step, limit)
            return top + step * len(lines)
    raise ValueError(f"Headline does not fit: {value!r}")


def draw_header(draw):
    label(draw, (14, 10), "THE WORLD IN ONE IMAGE  ·  EVERY STORY ON THIS PAGE IS FROM SATURDAY 5 DECEMBER 2026",
          bold(12), GOLD, (14, 8, 795, 27))
    label(draw, (13, 31), "Saturday 5 December 2026", font(44, "DejaVuSerif-Bold"),
          WHITE, (12, 29, 790, 76))
    label(draw, (14, 80), "The day in one page for readers who missed it  ·  numbered pins on the map  ·  sources and status on the cards",
          font(12), MUTED, (13, 79, 1010, 95))
    regions = {story.region for story in STORIES} | {item[2] for item in ALSO}
    for y, value, size, color in (
        (15, f"{len(STORIES) + len(ALSO)} STORIES", 26, GOLD),
        (48, f"{len(regions)} REGIONS · {len(STORIES)} DRAWN SCENES", 12, WHITE),
        (64, "EDITION DATE 2026-12-05", 12, MUTED),
    ):
        label(draw, (1010, y), value, bold(size), color, (790, y, 1010, y + size + 2), "rt")
    draw.rectangle((0, 96, 1023, 99), fill=GOLD)


def draw_numbers(draw):
    paragraph(draw, (14, 108, 86, 153), "SATURDAY IN NUMBERS", bold(11), GOLD, 14, 3)
    for index, (number, caption) in enumerate((
        ("8", "killed at Reko Diq mine"),
        ("1961", "previous US military execution"),
        ("10", "dead in Uganda bus-taxi crash"),
        ("6", "human zoo victims sent home"),
        ("3", "killed in Kunar landslide"),
    )):
        x = 88 + 185 * index
        draw.line((x, 104, x, 152), fill=SEA)
        label(draw, (x + 10, 106), number, bold(28), GOLD, (x + 10, 104, x + 184, 134))
        label(draw, (x + 10, 139), caption, font(10), WHITE, (x + 10, 138, x + 184, 153))


def flame(draw, x, y, scale=1):
    draw.polygon(((x - 9 * scale, y), (x - 3 * scale, y - 14 * scale),
                  (x, y - 27 * scale), (x + 5 * scale, y - 12 * scale),
                  (x + 9 * scale, y)), fill="#dd532c")
    draw.polygon(((x - 4 * scale, y), (x + scale, y - 15 * scale),
                  (x + 5 * scale, y)), fill=GOLD)


def smoke(draw, x, y):
    for index in range(5):
        draw.ellipse(circle((x + index * 7, y - index * 7), 5 + index * 2),
                     fill="#50484c")


def person(draw, x, ground, color, scale=1):
    draw.ellipse(circle((x, ground - 15 * scale), 3 * scale), fill=color)
    draw.polygon(((x - 3 * scale, ground - 11 * scale), (x + 3 * scale, ground - 11 * scale),
                  (x + 5 * scale, ground), (x - 5 * scale, ground)), fill=color)


def draw_mine(draw):
    draw.polygon(((0, 96), (58, 35), (118, 80), (176, 24), (275, 86),
                  (302, 55), (328, 71), (328, 118), (0, 118)), fill="#805735")
    draw.rectangle((0, 94, 328, 118), fill="#9a6a3d")
    draw.rectangle((33, 83, 115, 100), fill="#4e4542")
    smoke(draw, 72, 52)
    flame(draw, 70, 83, 1.2)
    draw.line(((210, 95), (237, 27), (261, 95)), fill="#382f2b", width=3)
    draw.line(((219, 72), (252, 72)), fill="#382f2b", width=3)
    draw.line(((227, 52), (245, 52)), fill="#382f2b", width=3)
    draw.ellipse(circle((237, 27), 8), fill="#382f2b")
    for x in (147, 166, 184):
        person(draw, x, 111, "#302823", 1.3)


def draw_squad(draw):
    draw.rectangle((0, 31, 328, 96), fill="#9e7959")
    for x in range(0, 328, 28):
        draw.rectangle((x, 25, x + 15, 33), fill="#9e7959")
    for y in (53, 74):
        draw.line((0, y, 328, y), fill="#b38e6d")
    draw.rectangle((0, 96, 328, 118), fill="#70654f")
    draw.rectangle((168, 42, 173, 101), fill="#483b33")
    draw.ellipse(circle((170, 41), 6), fill="#483b33")
    draw.line((306, 9, 306, 47), fill="#ece3ce", width=2)
    draw.rectangle((306, 10, 327, 25), fill="#b55752")
    for y in (13, 18, 23):
        draw.line((307, y, 327, y), fill="#e9d9be", width=2)
    draw.rectangle((306, 10, 314, 17), fill="#314463")
    for x in (38, 64, 90, 116):
        person(draw, x, 114, "#262c31", 2)
        draw.line((x + 1, 83, x + 25, 76), fill="#262c31", width=3)


def draw_city(draw):
    for index, x in enumerate(range(0, 328, 24)):
        top = 37 + (index * 17 % 37)
        draw.rectangle((x, top, x + 19, 103), fill="#424d66")
        for y in range(top + 6, 102, 10):
            draw.rectangle((x + 4, y, x + 8, y + 3), fill="#eec571")
    draw.rectangle((0, 102, 328, 118), fill="#202333")
    for x, y in ((92, 65), (275, 82)):
        smoke(draw, x + 4, y - 28)
        flame(draw, x, y)
    for y, extent in ((51, 8), (65, 14), (83, 20)):
        draw.polygon(((164, y), (164 - extent, y + 24), (164 + extent, y + 24)),
                     fill="#29815a")
    draw.ellipse(circle((164, 47), 4), fill=GOLD)
    for x, y in ((160, 67), (171, 76), (153, 87), (174, 96), (164, 101)):
        draw.ellipse(circle((x, y), 2), fill=GOLD)


def draw_ballot(draw):
    draw.rectangle((0, 35, 244, 39), fill="#b19c71")
    draw.rectangle((83, 12, 163, 35), fill="#825138")
    draw.rectangle((83, 12, 163, 19), fill="#9f6642")
    draw.line((107, 16, 140, 16), fill=NAVY, width=2)
    draw.ellipse(circle((124, 9), 3), fill="#337dab")
    for x, color in ((61, "#c24036"), (69, "#488654"), (76, "#337dab")):
        draw.ellipse(circle((x, 33), 2), fill=color)


def draw_rescue(draw):
    draw.rectangle((0, 24, 244, 39), fill="#225778")
    for x in range(24, 244, 22):
        draw.line((x, 28, x + 10, 28), fill="#a3c2ce")
    draw.polygon(((58, 11), (84, 12), (104, 8), (94, 16), (82, 19),
                  (75, 15), (62, 15)), fill="#e4ebef")
    draw.polygon(((155, 30), (200, 30), (191, 36), (162, 36)), fill="#aa5039")
    draw.rectangle((171, 24, 185, 29), fill=WHITE)
    draw.ellipse(circle((208, 31), 2), fill=GOLD)


def draw_podium(draw):
    for x, color in ((52, "#476da4"), (181, "#ab3842")):
        draw.line((x, 2, x, 37), fill="#cbd3e1", width=2)
        draw.rectangle((x, 3, x + 31, 15), fill=color)
    draw.line(((117, 24), (119, 12), (129, 10)), fill="#cbd3e1", width=2)
    draw.ellipse(circle((130, 10), 3), fill="#cbd3e1")
    draw.rectangle((91, 22, 154, 39), fill="#8d603b")
    draw.rectangle((86, 21, 159, 24), fill="#9f734b")
    draw.ellipse(circle((122, 32), 4), fill=GOLD)


def draw_protest(draw):
    for index, x in enumerate(range(19, 244, 15)):
        if index % 3 == 2:
            color = "#a13e36" if index % 2 else "#b78930"
            draw.line((x + 3, 10, x + 3, 37), fill="#604838")
            draw.rectangle((x - 7, 7, x + 12, 13), fill=color)
        person(draw, x, 39, "#62453e", 0.8)


def draw_eye(draw):
    for row in range(3):
        for x in range(20, 244, 12):
            value = str((x // 12 + row * (x // 12 + 1)) % 2)
            y = 2 + row * 13
            label(draw, (x, y), value, font(8, "DejaVuSansMono"), "#447d75",
                  (0, y, 244, y + 10))
    draw.ellipse((64, 8, 178, 32), fill="#e5eaeb")
    draw.ellipse(circle((121, 20), 11), fill="#448daf")
    draw.ellipse(circle((121, 20), 5), fill=NAVY)
    draw.ellipse(circle((123, 17), 2), fill=WHITE)


def draw_lock(draw):
    for x in range(12, 244, 16):
        draw.line((x, 0, x, 39), fill="#35415b")
    for y in (9, 19, 29):
        draw.line((0, y, 244, y), fill="#35415b")
    draw.rounded_rectangle((104, 5, 139, 32), radius=12, outline=GOLD, width=4)
    draw.rectangle((95, 18, 148, 36), fill=GOLD)
    draw.ellipse(circle((122, 24), 3), fill=NAVY)
    draw.rectangle((121, 25, 123, 31), fill=NAVY)


def draw_crash(draw):
    draw.rectangle((0, 22, 244, 39), fill="#65686d")
    draw.line((0, 31, 244, 31), fill="#e3e1d6", width=2)
    draw.rectangle((48, 13, 127, 29), fill="#dba837")
    for x in range(53, 125, 14):
        draw.rectangle((x, 16, x + 10, 21), fill="#90aeb4")
    draw.polygon(((143, 29), (150, 23), (177, 22), (187, 27), (193, 30),
                  (143, 30)), fill="#e0e4e1")
    for x in (61, 114, 152, 183):
        draw.ellipse(circle((x, 30), 3), fill=NAVY)
    flame(draw, 134, 26, 0.64)


def draw_passport(draw):
    draw.rectangle((65, 4, 116, 37), fill="#8d2935")
    draw.ellipse(circle((90, 19), 7), outline=GOLD)
    draw.ellipse((87, 12, 93, 26), outline=GOLD)
    draw.line((83, 19, 97, 19), fill=GOLD)
    draw.rectangle((124, 7, 201, 34), fill=PAPER)
    draw.ellipse((137, 12, 188, 29), outline="#b72d37", width=2)
    draw.line((139, 10, 187, 31), fill="#b72d37", width=2)


SCENES = (
    ("#d7aa70", draw_mine), ("#c9b89c", draw_squad), ("#263654", draw_city),
    ("#e4d4ae", draw_ballot), ("#79a8c8", draw_rescue), ("#293f60", draw_podium),
    ("#d9c6a1", draw_protest), ("#182630", draw_eye), ("#212b40", draw_lock),
    ("#a2bc90", draw_crash), ("#572331", draw_passport),
)


def draw_scene(number, width, height):
    color, illustrate = SCENES[number - 1]
    scene = Image.new("RGB", (width, height), color)
    illustrate(ImageDraw.Draw(scene))
    return scene


def draw_cards(image, draw):
    for number, story in enumerate(STORIES, 1):
        lead = number <= 3
        row, column = divmod(number - 4, 4) if not lead else (0, number - 1)
        width, height, art_height = (328, 296, 118) if lead else (244, 128, 40)
        x = 12 + column * (width + 8)
        y = 158 if lead else 462 + row * 136
        right, bottom = x + width - 1, y + height - 1
        draw.rectangle((x, y, right, bottom), fill=PAPER)
        image.paste(draw_scene(number, width, art_height), (x, y))
        badge(draw, (x + 16, y + 15), 11 if lead else 10, number, GOLD, 11)
        if lead:
            chip(draw, right - 5, y + 6, story.place.upper(), NAVY, 10, "right")
        left = x + (10 if lead else 8)
        color = STATUS[story.status][0]
        top = y + art_height + 7
        label(draw, (left, top), f"{story.place.upper()} · {story.field.upper()}",
              bold(11 if lead else 10), color, (left, top, right - 7, top + 13))
        footer = bottom - (19 if lead else 15)
        deck_top = headline(draw, (left, top + 17 if lead else top + 14,
                                   right - 8, footer - (72 if lead else 2)),
                            story.headline, lead)
        if lead:
            paragraph(draw, (left, deck_top + 3, right - 8, footer - 3),
                      story.deck, font(13), "#303846", 16, 4)
        status_box = chip(draw, right - 6, footer, story.status, color, 9, "right")
        label(draw, (left, footer + 3), f"5 DEC · {story.sources}", font(10 if lead else 9),
              "#465467", (left, footer, status_box[0] - 4, bottom))


def draw_map(draw):
    label(draw, (12, 739), "WHERE IT HAPPENED · PINS MATCH STORY NUMBERS",
          bold(10), GOLD, (12, 737, 332, 752))
    draw.rectangle(FRAME, fill=SEA)
    for coastline in LAND:
        points = [project(*map(int, pair.split(","))) for pair in coastline.split()]
        draw.polygon(points, fill=(217, 196, 138), outline=(170, 145, 90))
    offsets = ((9, -5), (0, 0), (8, -7), (0, 0), (-7, 10), (0, 0),
               (-3, 8), (-10, -10), (0, 0), (0, 0), (-7, 10))
    locations = [project(*story.location) for story in STORIES]
    markers = [(x + dx, y + dy) for (x, y), (dx, dy) in zip(locations, offsets)]
    for point in markers:
        if not contains(FRAME, circle(point, 7)):
            raise ValueError(f"Badge outside map frame: {point}")
    for first, second in combinations(markers, 2):
        if dist(first, second) < 15:
            raise ValueError(f"Map badges overlap: {first}, {second}")
    for point, location in zip(markers, locations):
        if point != location:
            draw.line((point, location), fill=NAVY)
            draw.ellipse(circle(location, 1), fill=NAVY)
    for number, point in enumerate(markers, 1):
        badge(draw, point, 7, number, GOLD if number <= 3 else WHITE, 8)

    regions = Counter([story.region for story in STORIES] + [item[2] for item in ALSO])
    fields = Counter([story.field for story in STORIES] + [item[1] for item in ALSO])
    for y, title, counts in ((902, "BY REGION", regions), (926, "BY FIELD", fields)):
        entries = [f"{name} {count}" for name, count in counts.most_common(9)]
        if len(counts) > 9:
            entries.append(f"{len(counts) - 9} more")
        paragraph(draw, (12, y, 332, y + 24), f"{title} — " + " · ".join(entries),
                  font(10), WHITE, 12, 2)


def draw_also(draw):
    label(draw, (344, 739), "ALSO ON SATURDAY 5 DECEMBER 2026",
          bold(11), GOLD, (344, 737, 1012, 753))
    face = font(10)
    name_face = bold(10)
    split = (len(ALSO) + 1) // 2
    for x, items in ((344, ALSO[:split]), (686, ALSO[split:])):
        right = x + 326
        y = 756
        for place, _, _, summary, sources in items:
            name = f"{place.upper()} —"
            start = x + round(name_face.getlength(name)) + 5
            label(draw, (x, y), name, name_face, GOLD, (x, y, start - 2, 948))
            remaining = f"{summary} · {sources}".split()
            line = remaining.pop(0)
            while remaining and face.getlength(f"{line} {remaining[0]}") < right - start - 1:
                line += f" {remaining.pop(0)}"
            label(draw, (start, y), line, face, WHITE, (start - 1, y, right, 948))
            y += 12
            if remaining:
                lines = wrap(" ".join(remaining), face, right - x - 1, 2)
                paragraph(draw, (x, y, right, 948), " ".join(remaining), face, WHITE, 12, 2)
                y += len(lines) * 12
            y += 3


def draw_date_check(draw):
    draw.rectangle((12, 952, 664, 1016), fill=PAPER)
    draw.rectangle((12, 952, 17, 1016), fill=STATUS["CONFIRMED"][0])
    label(draw, (24, 958), "DATE CHECK", bold(12), STATUS["CONFIRMED"][0], (24, 957, 658, 972))
    paragraph(draw, (24, 974, 658, 1015),
              "Every story here happened or was first reported on Saturday 5 December 2026 (UTC). "
              "Left out as earlier news: the Fujian highway tunnel fire and John Bolton’s jail sentence "
              "(both 4 Dec), the F-16 going down near Hormuz (night of 4 Dec; only the rescue is Saturday news) "
              "and the Havana leaflet flight (4 Dec).", font(11), NAVY, 13, 3)
    for row, (status, (color, meaning)) in enumerate(STATUS.items()):
        y = 952 + row * 16
        chip(draw, 676, y, status, color)
        label(draw, (754, y + 2), meaning, font(10), WHITE, (754, y, 1012, y + 15))


def render(destination=Path(__file__).resolve().with_name("image.png")):
    image = Image.new("RGB", PAGE[2:], NAVY)
    draw = ImageDraw.Draw(image)
    draw_header(draw)
    draw_numbers(draw)
    draw_cards(image, draw)
    draw_map(draw)
    draw_also(draw)
    draw_date_check(draw)
    image.save(destination, format="PNG", optimize=True, compress_level=9)
    if Path(destination).stat().st_size > 1_048_576:
        raise ValueError("Rendered PNG exceeds 1 MiB")


def main():
    render()


if __name__ == "__main__":
    main()
