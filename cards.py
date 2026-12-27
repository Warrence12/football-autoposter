"""Draws every picture the page posts. No source-site photos are used."""
import io, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageOps
import config

W, H = 1080, 1350
BG, ACCENT, WHITE, MUTED = (11, 18, 32), (0, 230, 118), (255, 255, 255), (150, 165, 185)


def font(size, bold=True):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + name, size)


def fit(d, text, size, width, bold=True):
    while size > 14 and d.textlength(text, font=font(size, bold)) > width:
        size -= 2
    return font(size, bold)


def png(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def headline_card(tag, headline, footer="", badges=()):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.ellipse([620, -260, 1340, 460], outline=(28, 48, 70), width=18)
    d.rectangle([0, 0, 22, H], fill=ACCENT)
    tag = tag.upper()[:28]
    d.rectangle([80, 90, 130 + d.textlength(tag, font=font(34)), 160], fill=ACCENT)
    d.text((105, 105), tag, font=font(34), fill=BG)

    size = 92
    while True:
        lines = textwrap.wrap(headline, width=int(1700 / size))
        if len(lines) * size * 1.25 <= 850 or size <= 44:
            break
        size -= 4
    y = 290
    for line in lines:
        d.text((80, y), line, font=fit(d, line, size, W - 140), fill=WHITE)
        y += size * 1.25
    for i, b in enumerate(badges):
        _put_badge(img, b, 220 + i * 340, 990, 190)
    if footer:
        d.text((80, H - 160), footer, font=fit(d, footer, 30, W - 160, False), fill=MUTED)
    d.text((80, H - 100), config.PAGE_NAME, font=font(36), fill=ACCENT)
    return png(img)


def list_card(tag, title, rows, badges=()):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 210], fill=ACCENT)
    d.text((60, 45), tag.upper(), font=font(34), fill=BG)
    d.text((60, 100), title, font=fit(d, title, 64, W - 120), fill=BG)
    y = 250
    for left, right in rows[:10]:
        d.rounded_rectangle([40, y, W - 40, y + 90], 16, fill=(22, 34, 54))
        pair = badges[(y - 250) // 100] if badges else (None, None)
        x = 70
        for b in pair:
            if b is not None:
                small = b.copy()
                small.thumbnail((56, 56))
                d.ellipse([x - 4, y + 13, x + 60, y + 77], fill=WHITE)
                img.paste(small, (x + 28 - small.width // 2, y + 45 - small.height // 2), small)
                x += 76
        d.text((x, y + 26), left, font=fit(d, left, 36, 830 - x), fill=WHITE)
        d.text((W - 70 - d.textlength(right, font=font(32)), y + 28), right, font=font(32), fill=ACCENT)
        y += 100
    d.text((60, H - 70), config.PAGE_NAME, font=font(34), fill=ACCENT)
    return png(img)


def _depth(p):
    pos = p["pos"].upper().split("-")[0]
    if pos in ("G", "GK"): return 0
    if pos in ("CD", "CB", "LB", "RB", "D", "SW"): return 1
    if pos in ("LWB", "RWB"): return 1.5
    if pos == "DM": return 2
    if pos in ("CM", "M", "LM", "RM"): return 3
    if pos in ("AM", "LW", "RW"): return 4
    return 5


def _side(p):
    """-1 = left side of the pitch, +1 = right side."""
    pos = p["pos"].upper()
    if pos.startswith("L"): return -1
    if pos.startswith("R"): return 1
    if pos.endswith("-L"): return -0.5
    if pos.endswith("-R"): return 0.5
    return 0


def formation_rows(players, formation):
    """Split 11 starters into rows: keeper first, forwards last."""
    ordered = sorted(players, key=_depth)
    try:
        sizes = [1] + [int(n) for n in formation.split("-")]
    except (ValueError, AttributeError):
        sizes = []
    if sum(sizes) != len(ordered):
        sizes = [1, 4, 3, 3]
    rows, i = [], 0
    for n in sizes:
        rows.append(sorted(ordered[i:i + n], key=_side))
        i += n
    return [r for r in rows if r]


def _pitch(d, x0, y0, x1, y1, team):
    d.rectangle([x0, y0, x1, y1], fill=(22, 110, 60), outline=WHITE, width=3)
    cx = (x0 + x1) // 2
    d.arc([cx - 90, y0 - 90, cx + 90, y0 + 90], 0, 180, fill=WHITE, width=3)
    d.rectangle([cx - 170, y1 - 140, cx + 170, y1], outline=WHITE, width=3)
    rows = formation_rows(team["players"], team["formation"])
    step = (y1 - y0 - 130) / max(len(rows) - 1, 1)
    for r, row in enumerate(rows):
        y = y1 - 80 - r * step            # keeper at the bottom
        slot = (x1 - x0) / len(row)
        for c, p in enumerate(row):
            x = x0 + slot * (c + 0.5)
            d.ellipse([x - 32, y - 32, x + 32, y + 32], fill=WHITE)
            num = str(p["number"])
            d.text((x - d.textlength(num, font=font(28)) / 2, y - 17), num, font=font(28), fill=BG)
            name = p["name"]
            f = fit(d, name, 24, slot - 6)
            d.text((x - d.textlength(name, font=f) / 2, y + 38), name, font=f, fill=WHITE,
                   stroke_width=2, stroke_fill=BG)


def lineup_card(label, competition, home, away):
    img = Image.new("RGB", (1600, 1350), BG)
    d = ImageDraw.Draw(img)
    title = f"{label}  •  {competition}".upper()
    d.text((800 - d.textlength(title, font=font(40)) / 2, 30), title, font=font(40), fill=ACCENT)
    for team, x in ((home, 30), (away, 815)):
        head = f"{team['name']}  ({team['formation'] or '?'})"
        f = fit(d, head, 40, 740)
        d.text((x + 378 - d.textlength(head, font=f) / 2, 105), head, font=f, fill=WHITE)
        _pitch(d, x, 175, x + 755, 1260, team)
    d.text((30, 1290), config.PAGE_NAME, font=font(34), fill=ACCENT)
    return png(img)


# ---------- cards with photos and badges ----------
def _put_badge(img, badge, cx, cy, size):
    if badge is None:
        return
    b = badge.copy()
    b.thumbnail((size, size))
    d = ImageDraw.Draw(img)
    r = int(size * 0.66)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)
    img.paste(b, (cx - b.width // 2, cy - b.height // 2), b)


def _centre(d, y, text, size, fill=WHITE):
    f = fit(d, text, size, W - 80)
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def _wrapped(d, y, text, size, max_lines=3):
    for line in textwrap.wrap(text, width=int(1750 / size))[:max_lines]:
        _centre(d, y, line, size)
        y += int(size * 1.25)


def _photo(img, photo, height):
    # cropped to fit, otherwise unaltered
    img.paste(ImageOps.fit(photo, (W, height), centering=(0.5, 0.2)), (0, 0))


def _stamp(d, text, y, colour):
    f = font(54)
    w = d.textlength(text, font=f) + 70
    d.rounded_rectangle([(W - w) / 2, y, (W + w) / 2, y + 90], 14, fill=colour)
    d.text(((W - d.textlength(text, font=f)) / 2, y + 14), text, font=f, fill=BG)


def _footer(d, credit):
    if credit:
        _centre(d, H - 92, credit, 22, MUTED)
    _centre(d, H - 56, config.PAGE_NAME, 34, ACCENT)


def photo_card(tag, headline, photo, credit, footer="", badges=()):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    _photo(img, photo, 820)
    for i, b in enumerate(badges):
        _put_badge(img, b, 110 + i * 170, 110, 100)
    _stamp(d, tag.upper(), 775, ACCENT)
    _wrapped(d, 905, headline, 60, 4)
    if footer:
        _centre(d, H - 128, footer, 26, MUTED)
    _footer(d, credit)
    return png(img)


def transfer_card(confirmed, player, headline, from_badge, to_badge, photo=None, credit=""):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    colour = ACCENT if confirmed else (255, 196, 0)
    if photo:
        _photo(img, photo, 700)
        stamp_y, name_y, badge_y, size = 655, 765, 945, 130
    else:
        d.rectangle([0, 0, W, 18], fill=colour)
        stamp_y, name_y, badge_y, size = 130, 280, 620, 240
    _stamp(d, "CONFIRMED" if confirmed else "RUMOUR", stamp_y, colour)
    _centre(d, name_y, player, 76)
    if from_badge is not None and to_badge is not None:
        _put_badge(img, from_badge, 270, badge_y, size)
        _put_badge(img, to_badge, W - 270, badge_y, size)
        d.line([440, badge_y, 620, badge_y], fill=colour, width=16)
        d.polygon([(610, badge_y - 34), (660, badge_y), (610, badge_y + 34)], fill=colour)
    else:
        _put_badge(img, to_badge or from_badge, W // 2, badge_y, size)
    _wrapped(d, 1070 if photo else 900, headline, 42 if photo else 56)
    _footer(d, credit)
    return png(img)


def versus_card(tag, home, away, home_badge, away_badge, footer, middle="VS"):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    _stamp(d, tag.upper(), 130, ACCENT)
    _put_badge(img, home_badge, 270, 530, 250)
    _put_badge(img, away_badge, W - 270, 530, 250)
    _centre(d, 490, middle, 80, ACCENT)
    _centre(d, 800, home, 72)
    _centre(d, 900, "v", 50, MUTED)
    _centre(d, 980, away, 72)
    _centre(d, 1140, footer, 36, MUTED)
    _footer(d, "")
    return png(img)


def banter_card(headline, score, badge):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    _stamp(d, "BANTER ZONE", 110, (255, 196, 0))
    _put_badge(img, badge, W // 2, 440, 260)
    _wrapped(d, 690, headline, 72, 4)
    _centre(d, 1120, score, 42, ACCENT)
    _footer(d, "")
    return png(img)
