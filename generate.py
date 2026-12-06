"""Render the 5 December 2026 front page."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


PAPER = (247, 243, 234)
INK = (26, 26, 26)
NAVY = (31, 58, 95)
GREY = (90, 86, 78)
WHITE = (255, 255, 255)
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

STORIES = (
    ("STRAIT OF HORMUZ", (179, 53, 43), "US F-16 pilot rescued by drone boat",
     "Jet down near Hormuz; drone boat reached pilot first; cause unclear."),
    ("PAKISTAN", (176, 84, 32), "Militants kill 8 at Pakistan mine",
     "Baloch gunmen storm Barrick's Reko Diq mine; 8 hostages killed; operations halted."),
    ("CHINA", (176, 132, 24), "Tunnel fire in China kills 26",
     "Truck blaze traps bus in Fujian expressway tunnel; 26 dead."),
    ("WASHINGTON", (110, 52, 96), "Bolton sentenced to 6 months in prison",
     "Ex-Trump adviser jailed in classified-notes case; fined $2.25m."),
    ("TEXAS", (46, 110, 64), "Fort Hood gunman executed by firing squad",
     "Supreme Court refused to halt; first US firing-squad execution since 1945."),
    ("SOUTH CHINA SEA", NAVY, "China fires water cannon at Philippine ship",
     "Coast guard action in South China Sea; Manila cites 9 days in its EEZ."),
)


def font(size, bold=False):
    return ImageFont.truetype(str(FONT_DIR / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


def wrap(draw, text, face, width):
    lines = [""]
    for word in text.split():
        candidate = f"{lines[-1]} {word}".strip()
        if draw.textlength(candidate, font=face) <= width:
            lines[-1] = candidate
        else:
            if draw.textlength(word, font=face) > width:
                raise ValueError(f"Word exceeds column width: {word}")
            lines.append(word)
    return lines


def icon(index, color):
    tile = Image.new("RGB", (132, 132), WHITE)
    draw = ImageDraw.Draw(tile)
    if index == 0:
        draw.polygon([(10, 78), (119, 15), (76, 119)], fill=color)
        draw.polygon([(12, 119), (25, 77), (52, 97)], fill=color)
        draw.ellipse((84, 38, 95, 49), fill=WHITE)
    elif index == 1:
        draw.polygon([(10, 107), (43, 55), (79, 107)], fill=color)
        draw.line([(36, 107), (76, 40)], fill=WHITE, width=4)
        draw.polygon([(39, 107), (77, 40), (122, 107)], fill=color)
        draw.line([(77, 45), (77, 18)], fill=color, width=4)
        draw.polygon([(79, 18), (101, 18), (95, 25), (101, 32), (79, 32)], fill=color)
        draw.polygon([(80, 21), (95, 21), (91, 25), (95, 29), (80, 29)], fill=WHITE)
    elif index == 2:
        draw.ellipse((27, 47, 105, 123), fill=color)
        draw.polygon([(28, 78), (46, 48), (69, 9), (99, 61), (104, 78)], fill=color)
        draw.ellipse((52, 83, 82, 114), fill=WHITE)
        draw.polygon([(52, 99), (68, 69), (82, 99)], fill=WHITE)
    elif index == 3:
        draw.polygon([(31, 11), (77, 11), (103, 37), (103, 121), (31, 121)], fill=color)
        draw.polygon([(78, 16), (98, 36), (78, 36)], fill=WHITE)
        for y in (55, 73, 91):
            draw.rectangle((44, y, 89, y + 4), fill=WHITE)
    elif index == 4:
        draw.line([(66, 21), (66, 113)], fill=color, width=7)
        draw.line([(24, 38), (108, 38)], fill=color, width=6)
        draw.rectangle((42, 109, 90, 116), fill=color)
        for x in (24, 108):
            draw.polygon([(x, 39), (x - 17, 82), (x + 17, 82)], fill=color)
    else:
        for y in (39, 66, 93):
            draw.line([(10, y), (29, y - 11), (47, y), (65, y + 11),
                       (84, y), (102, y - 11), (122, y)], fill=color, width=7, joint="curve")
    return tile


def render():
    image = Image.new("RGB", (1024, 1024), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1023, 117), fill=NAVY)
    draw.text((48, 34), "THE WORLD IN ONE IMAGE", font=font(46, True), fill=WHITE, anchor="lt")
    draw.text((48, 84), "Saturday 5 December 2026 — six stories that defined the day",
              font=font(24), fill=(200, 214, 232), anchor="lt")

    label_face, headline_face, detail_face = font(19, True), font(29, True), font(21)
    for index, (place, color, headline, detail) in enumerate(STORIES):
        row, column = divmod(index, 2)
        x, y = 24 + 496 * column, 136 + 268 * row
        draw.rectangle((x, y, x + 479, y + 251), fill=WHITE, outline=(210, 204, 192), width=2)
        draw.rectangle((x, y, x + 479, y + 9), fill=color)
        image.paste(icon(index, color), (x + 18, y + 34))
        draw.text((x + 168, y + 26), place, font=label_face, fill=color, anchor="lt")
        headline_bottom = y + 56
        for line_index, line in enumerate(wrap(draw, headline, headline_face, 294)):
            point = (x + 168, y + 56 + 35 * line_index)
            draw.text(point, line, font=headline_face, fill=INK, anchor="lt")
            headline_bottom = max(headline_bottom, draw.textbbox(point, line, font=headline_face, anchor="lt")[3])
        for line_index, line in enumerate(wrap(draw, detail, detail_face, 294)):
            point = (x + 168, headline_bottom + 8 + 26 * line_index)
            if draw.textbbox(point, line, font=detail_face, anchor="lt")[3] >= y + 250:
                raise ValueError(f"Detail overflows panel: {place}")
            draw.text(point, line, font=detail_face, fill=GREY, anchor="lt")

    footer_face = font(18)
    items = ["Russian missiles hit Kyiv, 2 killed", "Gold down ~35% since January",
             "Gambia votes as Barrow seeks third term", "OECD lifts 2026 growth forecast to 3.2%"]
    ticker = " · ".join(items)
    for _ in range(2):
        if draw.textlength(ticker, font=footer_face) <= 960:
            break
        items.pop()
        ticker = " · ".join(items)
    if draw.textlength(ticker, font=footer_face) > 960:
        ticker = "Missiles hit Kyiv, 2 killed · Gold down ~35% since January"
    draw.rectangle((24, 936, 999, 975), fill=(0, 0, 0))
    draw.text((512, 956), ticker, font=footer_face, fill=WHITE, anchor="mm")
    draw.text((512, 998), "Sources: Reuters · BBC · CNN · Al Jazeera · Nikkei · WSJ — 5 December 2026.",
              font=footer_face, fill=GREY, anchor="mm")
    image.save(Path(__file__).with_name("image.png"), compress_level=9, optimize=True)


if __name__ == "__main__":
    render()
