"""Freely licensed player photos (Wikimedia Commons) and club badges (football-data.org)."""
import html, io, os, re, unicodedata
import requests
from PIL import Image
import config

UA = {"User-Agent": "FootballUnitedBot/1.0 (https://github.com/%s)"
                    % os.environ.get("GITHUB_REPOSITORY", "football-autoposter")}
ALLOWED = ("cc by", "cc0", "public domain")
_clubs = None
_badges = {}


def plain(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return " ".join(re.findall(r"[a-z0-9]+", text))


def mentions(text, name):
    return bool(plain(name)) and f" {plain(name)} " in f" {plain(text)} "


def _json(url, **params):
    r = requests.get(url, params=dict(params, format="json", formatversion=2), headers=UA, timeout=25)
    r.raise_for_status()
    return r.json()


def player_photo(name):
    """(image, credit, page_url) for a footballer, or None."""
    if len(plain(name).split()) < 2 and len(name) < 5:
        return None
    try:
        data = _json("https://en.wikipedia.org/w/api.php", action="query", generator="search",
                     gsrsearch=f"{name} footballer", gsrlimit=1, prop="pageimages|description",
                     piprop="name", pilicense="free")
        page = data["query"]["pages"][0]
        # the article must be about this person, and about a footballer
        if not all(w in plain(page["title"]).split() for w in plain(name).split()):
            return None
        if "football" not in page.get("description", "").lower():
            return None
        info = _json("https://commons.wikimedia.org/w/api.php", action="query",
                     titles="File:" + page["pageimage"], prop="imageinfo",
                     iiprop="url|extmetadata", iiurlwidth=1280)
        info = info["query"]["pages"][0]["imageinfo"][0]
        meta = info["extmetadata"]
        licence = meta.get("LicenseShortName", {}).get("value", "")
        if not licence.lower().startswith(ALLOWED):
            return None
        author = html.unescape(re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "")))
        author = " ".join(author.split())[:60] or "Unknown author"
        r = requests.get(info.get("thumburl") or info["url"], headers=UA, timeout=40)
        r.raise_for_status()
        img = Image.open(io.BytesIO(r.content)).convert("RGB")
        return img, f"Photo: {author} / {licence}, Wikimedia Commons", info["descriptionurl"]
    except Exception as e:
        print(f"photo {name}: {e}")
        return None


def badge(url):
    if not url:
        return None
    if url not in _badges:
        try:
            r = requests.get(url, headers=UA, timeout=25)
            r.raise_for_status()
            data = r.content
            if url.lower().endswith(".svg"):
                import cairosvg
                data = cairosvg.svg2png(bytestring=data, output_width=400)
            _badges[url] = Image.open(io.BytesIO(data)).convert("RGBA")
        except Exception as e:
            print(f"badge {url}: {e}")
            _badges[url] = None
    return _badges[url]


def clubs():
    """[(names, crest_url)] for the big European leagues."""
    global _clubs
    if _clubs is None:
        _clubs = []
        for code in ("PL", "PD", "SA", "BL1", "FL1"):
            try:
                r = requests.get(f"https://api.football-data.org/v4/competitions/{code}/teams", timeout=25,
                                 headers={"X-Auth-Token": os.environ.get("FOOTBALL_DATA_TOKEN", "")})
                r.raise_for_status()
                for t in r.json()["teams"]:
                    short = t.get("shortName") or t["name"]
                    names = {t["name"], short, re.sub(r"\b(FC|AFC|CF)\b", "", t["name"]).strip()}
                    _clubs.append((names, t.get("crest")))
            except Exception as e:
                print(f"clubs {code}: {e}")
    return _clubs


def club_badge(name):
    if not name:
        return None
    for names, crest in clubs():
        if any(plain(name) == plain(n) for n in names):
            return badge(crest)
    return None
