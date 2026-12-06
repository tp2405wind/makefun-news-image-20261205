"""Draw the 5 December Global News Map with Pillow and DejaVu."""

from functools import lru_cache
from itertools import combinations
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


GOLD = (232, 184, 75)
WHITE = (255, 255, 255)
MUTED = (159, 179, 200)
SEA = (20, 50, 79)
FRAME = (16, 122, 1008, 522)
PAGE = (0, 0, 1024, 1024)
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
STORIES = (
    ("STRAIT OF HORMUZ", "US F-16 pilot rescued by drone boat",
     "Jet down near Hormuz; drone boat reached pilot first; cause unclear.",
     (192, 57, 43), (56.3, 26.5), (621, 317)),
    ("PAKISTAN", "Militants kill 8 at Pakistan mine",
     "Baloch gunmen storm Barrick's Reko Diq mine; 8 hostages killed; operations halted.",
     (156, 107, 26), (62.3, 29), (720, 242)),
    ("CHINA", "Tunnel fire in China kills 26",
     "Truck blaze traps bus in Fujian expressway tunnel; 26 dead.",
     (211, 84, 0), (119.6, 26), (882, 267)),
    ("WASHINGTON", "Bolton sentenced to 6 months in prison",
     "Ex-Trump adviser jailed in classified-notes case; fined $2.25m.",
     (108, 52, 131), (-77, 38.9), (256, 218)),
    ("TEXAS", "Fort Hood gunman executed by firing squad",
     "Supreme Court refused to halt; first US military firing-squad execution since 1945.",
     (30, 132, 73), (-99, 31), (203, 305)),
    ("SOUTH CHINA SEA", "China fires water cannon at Philippine ship",
     "Coast guard action in South China Sea; Manila cites 9 days in its EEZ.",
     (36, 113, 163), (115, 13.5), (867, 351)),
)
WIRE = (
    "Russian missiles hit Kyiv, 2 killed",
    "Gold down ~35% from its January peak",
    "Gambia votes as Barrow seeks third term",
    "OECD lifts 2026 growth forecast to 3.2%",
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


def wrap(value, face, width):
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
    if len(lines) > 2:
        raise ValueError(f"Text needs more than two lines: {value!r}")
    return lines


def project(lon, lat):
    return round(16 + (lon + 180) * 992 / 360), round(122 + (83 - lat) * 400 / 140)


def circle(point, radius):
    x, y = point
    return x - radius, y - radius, x + radius, y + radius


def badge(draw, point, radius, number, color, size):
    bounds = circle(point, radius)
    draw.ellipse(bounds, fill=color, outline=WHITE, width=2)
    label(draw, point, str(number), bold(size), WHITE, bounds, "mm")


def draw_header(draw):
    draw.rectangle((0, 0, 1023, 111), fill=(16, 34, 58))
    label(draw, (32, 26), "THE WORLD IN ONE IMAGE",
          font(45, "DejaVuSerif-Bold"), WHITE, (32, 0, 789, 73))
    label(draw, (32, 78),
          "SATURDAY 5 DECEMBER 2026  •  SIX STORIES THAT DEFINED THE DAY",
          font(19), GOLD, (32, 73, 992, 112))
    label(draw, (992, 30), "GLOBAL BRIEFING  ·  Nº 05", bold(13), MUTED,
          (789, 0, 992, 50), "rt")
    label(draw, (992, 52), "MAP · LIST · WIRE", bold(13), MUTED,
          (789, 50, 992, 73), "rt")
    draw.rectangle((0, 112, 1023, 113), fill=GOLD)


def draw_map(draw):
    draw.rounded_rectangle(FRAME, radius=10, fill=SEA, outline=(176, 134, 42))
    grid = (42, 74, 107)
    for lon in range(-150, 180, 30):
        x, _ = project(lon, 0)
        draw.line((x, 123, x, 521), fill=grid)
    for lat in (-30, 30, 60):
        _, y = project(0, lat)
        draw.line((17, y, 1007, y), fill=grid)
    _, equator = project(0, 0)
    for x in range(17, 1008, 16):
        draw.line((x, equator, min(x + 7, 1007), equator), fill=(90, 130, 165))
    for coastline in LAND:
        points = [project(*map(int, pair.split(","))) for pair in coastline.split()]
        draw.polygon(points, fill=(217, 196, 138), outline=(138, 122, 74))
    for name, lon, lat in (
        ("PACIFIC", -150, -8), ("ATLANTIC", -30, 8),
        ("INDIAN", 80, -28), ("PACIFIC", 165, -30),
    ):
        label(draw, project(lon, lat), name, bold(13), (110, 150, 185), FRAME, "mm")
    label(draw, (32, 488), "WHERE IT HAPPENED —", bold(13), GOLD, FRAME)
    label(draw, (32, 503), "SIX PLACES, ONE DAY", bold(13), GOLD, FRAME)
    label(draw, (992, 500), "EQUIRECTANGULAR  ·  LOCATIONS APPROXIMATE",
          font(11), MUTED, FRAME, "rt")
    draw.ellipse(circle((99, 468), 17), outline=GOLD)
    draw.polygon(((99, 454), (93, 467), (105, 467)), fill=GOLD)
    label(draw, (99, 470), "N", bold(11), GOLD, FRAME, "mt")


def draw_markers(draw):
    markers = [(story[-1], 20 if number == 1 else 15)
               for number, story in enumerate(STORIES, 1)]
    for point, radius in markers:
        if not contains((26, 132, 998, 512), circle(point, radius)):
            raise ValueError(f"Badge outside map frame: {point}")
    for (first, r1), (second, r2) in combinations(markers, 2):
        if dist(first, second) < r1 + r2 + 6:
            raise ValueError(f"Map badges overlap or lack clearance: {first}, {second}")

    for number, (_, _, _, color, location, point) in enumerate(STORIES, 1):
        dot = project(*location)
        outer_radius = markers[number - 1][1]
        distance = dist(point, dot)
        if distance <= outer_radius + 5:
            raise ValueError(f"Map badge overlaps its true point: {number}")
        direction = tuple((end - start) / distance for start, end in zip(point, dot))
        edge = tuple(round(start + offset * outer_radius)
                     for start, offset in zip(point, direction))
        dot_edge = tuple(round(end - offset * 5) for end, offset in zip(dot, direction))
        draw.ellipse(circle(dot, 5), fill=WHITE, outline=color, width=2)
        draw.line((edge, dot_edge), fill=WHITE, width=2)
        if number == 1:
            draw.ellipse(circle(point, 20), fill=GOLD)
        badge(draw, point, 18 if number == 1 else 15, number, color,
              18 if number == 1 else 16)
        if number == 1:
            draw.rounded_rectangle((647, 301, 752, 323), radius=4, fill=color)
            label(draw, (699, 312), "LEAD STORY", bold(13), WHITE,
                  (647, 301, 752, 323), "mm")


def draw_cards(draw):
    headline_face = bold(20)
    deck_face = font(14)
    for index, (place, headline, deck, color, _, _) in enumerate(STORIES):
        row, column = divmod(index, 2)
        x, y = 16 + 504 * column, 534 + 128 * row
        draw.rounded_rectangle((x, y, x + 488, y + 116), radius=8,
                               fill=(245, 239, 221), outline=(203, 192, 164))
        if index == 0:
            draw.rounded_rectangle((x, y, x + 488, y + 15), radius=8, fill=color)
            draw.rounded_rectangle((x + 1, y + 5, x + 487, y + 23), radius=4,
                                   fill=(245, 239, 221))
            draw.rectangle((x + 1, y + 9, x + 487, y + 23), fill=(245, 239, 221))
        badge(draw, (x + 30, y + 30), 17, index + 1, color, 16)
        left, right, bottom = x + 58, x + 474, y + 116
        label(draw, (left, y + 10), place, bold(14), color,
              (left, y + 10, right, y + 29))
        headlines = wrap(headline, headline_face, right - left)
        decks = wrap(deck, deck_face, right - left)
        deck_top = y + 31 + 22 * len(headlines)
        for line, value in enumerate(headlines):
            top = y + 29 + line * 22
            label(draw, (left, top), value, headline_face, (30, 32, 34),
                  (left - 1, top, right, min(top + 22, deck_top)))
        for line, value in enumerate(decks):
            top = deck_top + line * 16
            label(draw, (left, top), value, deck_face, (84, 82, 76),
                  (left - 1, top, right, min(top + 16, bottom)))


def draw_wire(draw):
    face = font(18)
    for split in (2, 1, 3):
        lines = ("  •  ".join(WIRE[:split]), "  •  ".join(WIRE[split:]))
        if all(face.getlength(line) <= 960 for line in lines):
            break
    else:
        raise ValueError("The four wire items do not fit in two lines")

    draw.rounded_rectangle((16, 916, 1008, 974), radius=6,
                           fill=(150, 40, 32), outline=GOLD)
    for y, line in zip((924, 948), lines):
        label(draw, (512, y), line, face, WHITE, (32, y, 992, y + 22), "mt")
    label(draw, (512, 984),
          "Sources: Reuters · BBC · CNN · Al Jazeera · Nikkei · WSJ — 5 December 2026.",
          font(15), MUTED, (16, 975, 1008, 1024), "mt")


def render(destination=Path(__file__).resolve().with_name("image.png")):
    image = Image.new("RGB", PAGE[2:], (12, 26, 46))
    draw = ImageDraw.Draw(image)
    draw_header(draw)
    draw_map(draw)
    draw_markers(draw)
    draw_cards(draw)
    draw_wire(draw)
    image.save(destination, format="PNG", optimize=True, compress_level=9)
    if Path(destination).stat().st_size > 1_048_576:
        raise ValueError("Rendered PNG exceeds 1 MiB")


def main():
    render()


if __name__ == "__main__":
    main()
