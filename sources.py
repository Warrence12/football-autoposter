"""Free data: football-data.org, RSS news, Google Trends."""
import datetime as dt
import os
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
                    "home_full": home["name"], "away_full": away["name"],
                    "home_crest": home.get("crest"), "away_crest": away.get("crest"),
                    "home_score": score.get("home"), "away_score": score.get("away"),
                    "top": x["competition"].get("code") == "CL" or any(
                        t in n for t in config.BIG_TEAMS for n in (home["name"], away["name"]))})
    return out


def rss(url):
    root = ET.fromstring(get(url).content)
    for item in root.iter("item"):
        yield {"title": (item.findtext("title") or "").strip(),
               "summary": (item.findtext("description") or "").strip(),
               "link": (item.findtext("link") or "").strip()}


def news():
    lists = []
    for name, url in config.NEWS_FEEDS.items():
        try:
            lists.append([dict(i, source=name) for i in rss(url)][:25])
        except Exception as e:
            print(f"news {name}: {e}")
    # alternate between sources
    return [x for group in zip(*lists) for x in group] if len(lists) > 1 else sum(lists, [])


def trends():
    titles = []
    for url in config.TRENDS_FEEDS:
        try:
            for item in ET.fromstring(get(url).content).iter("item"):
                heads = [e.text for e in item.iter() if e.tag.endswith("news_item_title") and e.text]
                titles.append({"term": item.findtext("title"), "headlines": heads[:3]})
        except Exception as e:
            print(f"trends: {e}")
    return titles
