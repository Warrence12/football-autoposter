"""Free data: football-data.org, RSS news, Google Trends."""
import datetime as dt
import os
import re
import html
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET
import requests
import config

FOOTBALL_DATA = "https://api.football-data.org/v4"
UA = {"User-Agent": "Mozilla/5.0 (football-page-bot)"}


def get(url, **params):
    r = requests.get(url, params=params, headers=UA, timeout=25)
    r.raise_for_status()
    return r


def matches(day):
    """Fixtures and results for one UTC date from football-data.org (free tier)."""
    try:
        r = requests.get(f"{FOOTBALL_DATA}/matches", timeout=25,
                         headers={"X-Auth-Token": os.environ.get("FOOTBALL_DATA_TOKEN", "")},
                         params={"dateFrom": day.isoformat(),
                                 "dateTo": (day + dt.timedelta(days=1)).isoformat()})
        r.raise_for_status()
        found = r.json().get("matches", [])
    except Exception as e:
        print(f"football-data: {e}")
        return []
    out = []
    for x in found:
        if x["utcDate"][:10] != day.isoformat():
            continue
        home, away = x["homeTeam"], x["awayTeam"]
        if not home.get("name") or not away.get("name"):
            continue
        score = x.get("score", {}).get("fullTime", {})
        status = x["status"]
        out.append({"id": str(x["id"]), "competition": x["competition"]["name"],
                    "kickoff": dt.datetime.fromisoformat(x["utcDate"].replace("Z", "+00:00")),
                    "state": "pre" if status in ("SCHEDULED", "TIMED") else status.lower(),
                    "completed": status == "FINISHED" and score.get("home") is not None,
                    "home": home.get("shortName") or home["name"],
                    "away": away.get("shortName") or away["name"],
                    "home_id": home.get("id"), "away_id": away.get("id"),
                    "home_full": home["name"], "away_full": away["name"],
                    "home_crest": home.get("crest"), "away_crest": away.get("crest"),
                    "home_score": score.get("home"), "away_score": score.get("away"),
                    "top": x["competition"].get("code") == "CL" or any(
                        t in n for t in config.BIG_TEAMS for n in (home["name"], away["name"]))})
    return out


def rss(url):
    root = ET.fromstring(get(url).content)
    for item in root.iter("item"):
        try:
            age = dt.datetime.now(dt.timezone.utc) - parsedate_to_datetime(item.findtext("pubDate"))
            if age > dt.timedelta(hours=18):
                continue
        except (TypeError, ValueError):
            pass
        summary = html.unescape(re.sub(r"<[^>]+>", " ", item.findtext("description") or ""))
        yield {"title": (item.findtext("title") or "").strip(),
               "summary": " ".join(summary.split())[:700],
               "link": (item.findtext("link") or "").strip()}


def news():
    """Stories from every feed, Premier League and La Liga first."""
    lists = []
    for name, league, url in config.NEWS_FEEDS:
        try:
            lists.append([dict(i, source=name, league=league) for i in rss(url)][:20])
        except Exception as e:
            print(f"news {name} {league}: {e}")
    out, links = [], set()
    for i in range(20):
        for items in lists:
            if i < len(items) and items[i]["link"] not in links:
                links.add(items[i]["link"])
                out.append(items[i])
    return out


COMMON = set("the a an and or of to in on for with as at is are be has have his her their from after over "
             "not but who what why how new will can says football league premier liga serie city united "
             "manager player club season game match live win".split())


def _keywords(title):
    return {w for w in re.findall(r"[a-z]{3,}", title.lower()) if w not in COMMON}


def same_story(a, b):
    x, y = _keywords(a), _keywords(b)
    return len(x & y) >= 3 or (bool(x and y) and len(x & y) / min(len(x), len(y)) >= 0.6)


def trends():
    terms = []
    for url in config.TRENDS_FEEDS:
        try:
            for item in ET.fromstring(get(url).content).iter("item"):
                terms.append((item.findtext("title") or "").strip().lower())
        except Exception as e:
            print(f"trends: {e}")
    return terms


def trending(fresh, everything):
    """Fresh stories that several outlets carry, or that people are searching for."""
    terms = [t for t in trends() if len(t) > 3]
    scored = []
    for n in fresh:
        outlets = {o["source"] for o in everything if same_story(n["title"], o["title"])}
        searched = any(re.search(r"\b%s\b" % re.escape(t), n["title"].lower()) for t in terms)
        if len(outlets) < 2 and not searched:
            continue
        score = len(outlets) * 2 + (3 if searched else 0) + config.LEAGUE_WEIGHT.get(n["league"], 0)
        scored.append((score, n))
    return [n for _, n in sorted(scored, key=lambda x: -x[0])]
