"""Draws every picture the page posts."""
import io
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import config

W, H = 1080, 1350
INK, WHITE, SOFT = (8, 10, 20), (255, 255, 255), (182, 190, 210)
GOLD, LIME, RED = (232, 190, 92), (184, 255, 76), (255, 77, 94)
FONT_DIR = "/usr/share/fonts/truetype/montserrat/Montserrat-"
PAD = 72


def font(size, weight="Bold"):
    try:
        return ImageFont.truetype(f"{FONT_DIR}{weight}.ttf", size)
    except OSError:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


def fit(d, text, size, width, weight="Bold"):
    while size > 14 and d.textlength(text, font=font(size, weight)) > width:
        size -= 2
    return font(size, weight)


def png(img):
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "PNG")
    return buf.getvalue()


# ---------- building blocks ----------
def _glow(img, x, y, r, colour, alpha):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([x - r, y - r, x + r, y + r], fill=colour + (alpha,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(r // 2)))


def _canvas(w=W, h=H, accent=GOLD):
    """Deep navy with floodlight glows and fine diagonal lines."""
    img = Image.new("RGBA", (w, h), INK + (255,))
    _glow(img, int(w * 0.9), 40, 420, (52, 80, 190), 170)
    _glow(img, 0, int(h * 0.75), 380, accent, 60)
    lines = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lines)
    for x in range(-h, w, 46):
        d.line([x, h, x + h, 0], fill=(255, 255, 255, 9), width=2)
    img.alpha_composite(lines)
    return img


def _fade(img, top, bottom=None, strength=255):
    """Darken downwards so text reads cleanly over a photo."""
    bottom = bottom or img.height
    mask = Image.new("L", (1, img.height), 0)
    for y in range(top, img.height):
        t = min((y - top) / max(bottom - top, 1), 1)
        mask.putpixel((0, y), int(strength * t ** 0.8))
    layer = Image.new("RGBA", img.size, INK + (0,))
    layer.putalpha(mask.resize(img.size))
    img.alpha_composite(layer)


def _brand(img, accent=GOLD):
    d = ImageDraw.Draw(img)
    name = config.PAGE_NAME.upper()
    f = font(30, "ExtraBold")
    y = img.height - 70
    w = d.textlength(name, font=f)
    x = (img.width - w) / 2
    d.text((x, y), name, font=f, fill=WHITE)
    d.rectangle([x - 90, y + 17, x - 22, y + 21], fill=accent)
    d.rectangle([x + w + 22, y + 17, x + w + 90, y + 21], fill=accent)


def _credit(img, credit):
    """Small photographer credit, which the photo's licence requires."""
    if credit:
        d = ImageDraw.Draw(img)
        f = fit(d, credit, 17, img.width - 60, "Medium")
        d.text((img.width - 24 - d.textlength(credit, font=f), 14), credit, font=f,
               fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))


def _pill(img, text, x, y, colour, centre=False):
    d = ImageDraw.Draw(img)
    f = font(30, "ExtraBold")
    w = d.textlength(text, font=f) + 52
    if centre:
        x = (img.width - w) / 2
    d.rounded_rectangle([x, y, x + w, y + 62], 31, fill=colour)
    d.text((x + 26, y + 13), text, font=f, fill=INK)


def _put_badge(img, badge, cx, cy, size):
    if badge is None:
        return
    r = int(size * 0.68)
    _glow(img, cx, cy + 12, r + 14, (0, 0, 0), 150)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=GOLD, width=max(size // 45, 2))
    b = badge.copy()
    b.thumbnail((size, size))
    img.paste(b, (cx - b.width // 2, cy - b.height // 2), b)


def _lines(d, text, size, width, max_lines, weight="ExtraBold"):
    """Largest font size at which the text fits in max_lines."""
    while True:
        f, lines, line = font(size, weight), [], ""
        for word in text.split():
            trial = f"{line} {word}".strip()
            if d.textlength(trial, font=f) <= width:
                line = trial
            else:
                lines.append(line)
                line = word
        lines = [x for x in lines + [line] if x]
        if (len(lines) <= max_lines and all(d.textlength(x, font=f) <= width for x in lines)) or size <= 30:
            return f, lines[:max_lines], int(size * 1.18)
        size -= 4


def _centre(img, y, text, size, fill=WHITE, weight="ExtraBold", width=None):
    d = ImageDraw.Draw(img)
    f = fit(d, text, size, width or img.width - 2 * PAD, weight)
    d.text(((img.width - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def _headline(img, headline, bottom, size, max_lines, accent, centre=False):
    """Draw upwards from `bottom`; returns the top of the block."""
    d = ImageDraw.Draw(img)
    f, lines, step = _lines(d, headline, size, W - 2 * PAD, max_lines)
    top = y = bottom - step * len(lines)
    for line in lines:
        x = (W - d.textlength(line, font=f)) / 2 if centre else PAD
        d.text((x, y), line, font=f, fill=WHITE)
        y += step
    return top


# ---------- cards ----------
def photo_card(tag, headline, photo, credit, badges=(), accent=GOLD):
    img = Image.new("RGBA", (W, H), INK + (255,))
    img.paste(ImageOps.fit(photo, (W, 1120), centering=(0.5, 0.18)), (0, 0))   # cropped only
    _fade(img, 520, 1060)
    top = _headline(img, headline.upper(), H - 130, 70, 4, accent)
    _pill(img, tag.upper(), PAD, top - 96, accent)
    ImageDraw.Draw(img).rectangle([PAD - 30, top + 12, PAD - 18, H - 142], fill=accent)
    for i, b in enumerate(badges):
        _put_badge(img, b, 110 + i * 170, 120, 100)
    _brand(img, accent)
    _credit(img, credit)
    return png(img)


def headline_card(tag, headline, badges=(), accent=GOLD):
    img = _canvas(accent=accent)
    _pill(img, tag.upper(), PAD, 90, accent)
    d = ImageDraw.Draw(img)
    if badges:
        xs = [W // 2] if len(badges) == 1 else [300, W - 300]
        for x, b in zip(xs, badges):
            _put_badge(img, b, x, 430, 280 if len(badges) == 1 else 240)
        _headline(img, headline.upper(), 1180, 76, 4, accent, centre=True)
    else:
        f, lines, step = _lines(d, headline.upper(), 96, W - 2 * PAD, 6)
        y = (H - step * len(lines)) // 2
        d.rectangle([PAD, y - 46, PAD + 160, y - 34], fill=accent)
        for line in lines:
            d.text((PAD, y), line, font=f, fill=WHITE)
            y += step
    _brand(img, accent)
    return png(img)


def versus_card(tag, home, away, home_badge, away_badge, footer, middle="VS"):
    img = _canvas()
    _pill(img, tag.upper(), 0, 90, GOLD, centre=True)
    _put_badge(img, home_badge, 270, 480, 260)
    _put_badge(img, away_badge, W - 270, 480, 260)
    if middle == "VS":
        _centre(img, 440, "VS", 70, GOLD, "Black")
    _centre(img, 720, home.upper(), 76, weight="Black")
    if middle == "VS":
        ImageDraw.Draw(img).rectangle([W // 2 - 60, 852, W // 2 + 60, 858], fill=GOLD)
        _centre(img, 900, away.upper(), 76, weight="Black")
    else:
        _centre(img, 830, middle, 170, GOLD, "Black")
        _centre(img, 1050, away.upper(), 76, weight="Black")
    _centre(img, 1175, footer.upper(), 32, SOFT, "SemiBold")
    _brand(img)
    return png(img)


def list_card(tag, title, rows, badges=()):
    img = _canvas()
    d = ImageDraw.Draw(img)
    _pill(img, tag.upper(), PAD, 60, GOLD)
    d.text((PAD, 148), title.upper(), font=fit(d, title.upper(), 60, W - 2 * PAD, "Black"),
           fill=WHITE)
    y = 260
    for i, (left, right) in enumerate(rows[:10]):
        d.rounded_rectangle([40, y, W - 40, y + 90], 18, fill=(21, 27, 48), outline=(52, 62, 100))
        x = 66
        for b in (badges[i] if badges else ()):
            if b is not None:
                d.ellipse([x, y + 14, x + 62, y + 76], fill=WHITE)
                small = b.copy()
                small.thumbnail((46, 46))
                img.paste(small, (x + 31 - small.width // 2, y + 45 - small.height // 2), small)
                x += 72
        f = font(34, "ExtraBold")
        rw = d.textlength(right, font=f)
        d.text((x + 8, y + 24), left, font=fit(d, left, 32, W - 110 - rw - x, "SemiBold"), fill=WHITE)
        d.text((W - 68 - rw, y + 24), right, font=f, fill=GOLD)
        y += 100
    _brand(img)
    return png(img)


def table_card(league, rows, badges):
    """A full league table. rows: (position, team, played, goal difference, points)."""
    img = _canvas()
    d = ImageDraw.Draw(img)
    _pill(img, "LEAGUE TABLE", PAD, 45, GOLD)
    d.text((PAD, 122), league.upper(), font=fit(d, league.upper(), 58, W - 2 * PAD, "Black"), fill=WHITE)
    for x, head in ((760, "P"), (870, "GD"), (985, "PTS")):
        d.text((x, 212), head, font=font(24, "Bold"), fill=SOFT, anchor="ma")
    step = min(1000 // max(len(rows), 1), 54)
    y = 250
    for i, (pos, team, played, gd, points) in enumerate(rows[:20]):
        if i % 2 == 0:
            d.rounded_rectangle([40, y, W - 40, y + step - 4], 10, fill=(21, 27, 48))
        mid = y + (step - 4) // 2
        d.text((88, mid), str(pos), font=font(26, "ExtraBold"), fill=GOLD if i < 4 else SOFT, anchor="mm")
        b = badges[i]
        if b is not None:
            d.ellipse([124, mid - 22, 168, mid + 22], fill=WHITE)
            small = b.copy()
            small.thumbnail((34, 34))
            img.paste(small, (146 - small.width // 2, mid - small.height // 2), small)
        d.text((190, mid), team, font=fit(d, team, 28, 520, "SemiBold"), fill=WHITE, anchor="lm")
        d.text((760, mid), str(played), font=font(26, "SemiBold"), fill=WHITE, anchor="mm")
        d.text((870, mid), f"{gd:+d}" if gd else "0", font=font(26, "SemiBold"), fill=WHITE, anchor="mm")
        d.text((985, mid), str(points), font=font(28, "Black"), fill=GOLD, anchor="mm")
        y += step
    _brand(img)
    return png(img)


def transfer_card(confirmed, player, headline, from_badge, to_badge, photo=None, credit=""):
    accent = LIME if confirmed else GOLD
    img = _canvas(accent=accent)
    if photo:
        img.paste(ImageOps.fit(photo, (W, 930), centering=(0.5, 0.18)), (0, 0))
        _fade(img, 430, 880)
    _pill(img, "CONFIRMED" if confirmed else "RUMOUR", 0, 640 if photo else 130, accent, centre=True)
    _centre(img, 725 if photo else 250, player.upper(), 78, weight="Black")
    by, size = (930, 120) if photo else (600, 230)
    if from_badge is not None and to_badge is not None:
        _put_badge(img, from_badge, 270, by, size)
        _put_badge(img, to_badge, W - 270, by, size)
        d = ImageDraw.Draw(img)
        d.line([450, by, 610, by], fill=accent, width=12)
        d.polygon([(598, by - 28), (642, by), (598, by + 28)], fill=accent)
    else:
        _put_badge(img, to_badge or from_badge, W // 2, by, size)
    _headline(img, headline, 1240, 46 if photo else 62, 3, accent, centre=True)
    _brand(img, accent)
    _credit(img, credit)
    return png(img)


def banter_card(headline, score, badge):
    img = _canvas(accent=RED)
    _pill(img, "BANTER ZONE", 0, 90, RED, centre=True)
    _put_badge(img, badge, W // 2, 440, 270)
    _headline(img, headline.upper(), 1060, 80, 4, RED, centre=True)
    _centre(img, 1140, score, 40, GOLD)
    _brand(img, RED)
    return png(img)


def _rows(team):
    """Keeper first, forwards last. Uses the API's own rows if it sends them."""
    if team.get("rows"):
        return team["rows"]
    order = {"goalkeeper": 0, "defender": 1, "midfielder": 2, "forward": 3}
    players = sorted(team["players"], key=lambda p: order.get(p.get("pos", "").lower(), 2))
    try:
        sizes = [1] + [int(n) for n in team["formation"].split("-")]
    except (ValueError, AttributeError):
        sizes = []
    if sum(sizes) != len(players):
        sizes = [1, 4, 3, 3]
    rows, i = [], 0
    for n in sizes:
        rows.append(players[i:i + n])
        i += n
    return [r for r in rows if r]


def _pitch(img, box, team, badge):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    stripe = (y1 - y0) / 10
    for i in range(10):
        d.rectangle([x0, y0 + i * stripe, x1, y0 + (i + 1) * stripe],
                    fill=(17, 94, 58) if i % 2 else (20, 108, 66))
    line = (150, 205, 170)
    cx = (x0 + x1) // 2
    d.rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], outline=line, width=3)
    d.arc([cx - 80, y0 - 72, cx + 80, y0 + 88], 0, 180, fill=line, width=3)
    d.rectangle([cx - 170, y1 - 130, cx + 170, y1 - 8], outline=line, width=3)
    rows = _rows(team)
    step = (y1 - y0 - 150) / max(len(rows) - 1, 1)
    for r, row in enumerate(rows):
        y = y1 - 90 - r * step
        slot = (x1 - x0) / len(row)
        for c, p in enumerate(row):
            x = x0 + slot * (c + 0.5)
            d.ellipse([x - 34, y - 34, x + 34, y + 34], fill=INK, outline=GOLD, width=4)
            num = str(p.get("number", ""))
            d.text((x - d.textlength(num, font=font(27)) / 2, y - 18), num, font=font(27), fill=WHITE)
            name = p["name"].split()[-1] if len(p["name"]) > 14 else p["name"]
            f = fit(d, name, 23, slot - 10, "SemiBold")
            w = d.textlength(name, font=f)
            d.rounded_rectangle([x - w / 2 - 8, y + 40, x + w / 2 + 8, y + 74], 8, fill=(8, 10, 20))
            d.text((x - w / 2, y + 44), name, font=f, fill=WHITE)


def lineup_card(competition, home, away, home_badge, away_badge):
    img = _canvas(1600, 1350)
    _pill(img, f"CONFIRMED LINEUPS  •  {competition.upper()}", 0, 34, GOLD, centre=True)
    d = ImageDraw.Draw(img)
    for team, badge, x in ((home, home_badge, 40), (away, away_badge, 820)):
        _put_badge(img, badge, x + 55, 175, 66)
        d = ImageDraw.Draw(img)
        d.text((x + 125, 132), team["name"].upper(),
               font=fit(d, team["name"].upper(), 40, 600, "Black"), fill=WHITE)
        d.text((x + 125, 188), team["formation"] or "", font=font(28, "SemiBold"), fill=GOLD)
        _pitch(img, (x, 245, x + 740, 1250), team, badge)
    _brand(img)
    return png(img)
