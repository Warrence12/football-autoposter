"""Freely licensed player photos (Wikimedia Commons) and club badges (football-data.org)."""
import html, io, json, os, re, sys, time, unicodedata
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


def names_player(text, player):
    """Reports often use only the surname, so that is what must appear."""
    words = plain(player).split()
    return bool(words) and mentions(text, words[-1])


def same_person(wanted, title):
    """Buendia / Emi Buendia / Emiliano Buendia all match 'Emiliano Buendía'."""
    w, t = plain(wanted).split(), plain(re.sub(r"\(.*?\)", "", title)).split()
    if not w or not t:
        return False
    if len(w) == 1:
        return w == t
    return w[-1] in t and (t[0].startswith(w[0][:3]) or w[0] in t)


def badges_in(text, limit=2):
    """Badges of clubs named in the text, in the order they appear."""
    folded = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    found = []
    for names, crest in clubs():
        spots = []
        for n in names:
            n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
            m = n != "Nice" and re.search(r"\b%s\b" % re.escape(n), folded)   # case-sensitive
            if m:
                spots.append(m.start())
        if spots:
            found.append((min(spots), crest))
    crests = list(dict.fromkeys(c for _, c in sorted(found, key=lambda x: x[0])))[:limit]
    return [b for b in (badge(c) for c in crests) if b is not None]


def _json(url, **params):
    r = requests.get(url, params=dict(params, format="json", formatversion=2), headers=UA, timeout=25)
    r.raise_for_status()
    return r.json()


def player_photo(name):
    """(image, credit, page_url) for a footballer, or None. Says why in the log."""
    try:
        data = _json("https://en.wikipedia.org/w/api.php", action="query", generator="search",
                     gsrsearch=f"{name} footballer", gsrlimit=5, prop="pageimages|description",
                     piprop="name", pilicense="free")
        pages = sorted(data.get("query", {}).get("pages", []), key=lambda x: x.get("index", 99))
        page = next((x for x in pages if same_person(name, x["title"])
                     and "football" in x.get("description", "").lower()), None)
        if not page or not page.get("pageimage"):
            print(f"no photo for {name}: {'no free photo' if page else 'no matching footballer'}")
            return None
        info = _json("https://commons.wikimedia.org/w/api.php", action="query",
                     titles="File:" + page["pageimage"], prop="imageinfo",
                     iiprop="url|extmetadata", iiurlwidth=1280)
        info = info["query"]["pages"][0]["imageinfo"][0]
        meta = info["extmetadata"]
        licence = meta.get("LicenseShortName", {}).get("value", "")
        allowed = ALLOWED if config.PHOTO_CREDITS else ("cc0", "public domain")
        if not licence.lower().startswith(allowed):
            print(f"no photo for {name}: licence is {licence or 'unknown'}")
            return None
        author = html.unescape(re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "")))
        author = " ".join(author.split())[:60] or "Unknown author"
        r = requests.get(info.get("thumburl") or info["url"], headers=UA, timeout=40)
        r.raise_for_status()
        img = Image.open(io.BytesIO(r.content)).convert("RGB")
        credit = f"Photo: {author} / {licence}, Wikimedia Commons" if config.PHOTO_CREDITS else ""
        return img, credit, info["descriptionurl"]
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
        try:            # club list changes rarely, so keep it for a week
            saved = json.load(open("clubs.json"))
            if time.time() - saved["at"] < 7 * 86400:
                _clubs = [(set(n), c) for n, c in saved["clubs"]]
                return _clubs
        except (OSError, ValueError, KeyError):
            pass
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
        if len(_clubs) > 80 and "--dry-run" not in sys.argv:
            json.dump({"at": time.time(), "clubs": [[sorted(n), c] for n, c in _clubs]},
                      open("clubs.json", "w"))
    return _clubs


def club_badge(name):
    if not name:
        return None
    for names, crest in clubs():
        if any(plain(name) == plain(n) for n in names):
            return badge(crest)
    return None
