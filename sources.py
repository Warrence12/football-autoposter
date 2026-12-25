"""Free data: ESPN's public (undocumented) JSON feeds, RSS news, Google Trends."""
import datetime as dt
import xml.etree.ElementTree as ET
import requests
import config

ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer"
UA = {"User-Agent": "Mozilla/5.0 (football-page-bot)"}


def get(url, **params):
    r = requests.get(url, params=params, headers=UA, timeout=25)
    r.raise_for_status()
    return r


def matches(day):
    out = []
    for code, comp in config.LEAGUES.items():
        try:
            data = get(f"{ESPN}/{code}/scoreboard", dates=day.strftime("%Y%m%d")).json()
            for ev in data.get("events", []):
                sides = {c["homeAway"]: c for c in ev["competitions"][0]["competitors"]}
                m = {"id": ev["id"], "league": code, "competition": comp,
                     "kickoff": dt.datetime.fromisoformat(ev["date"].replace("Z", "+00:00")),
                     "state": ev["status"]["type"]["state"],            # pre / in / post
                     "completed": ev["status"]["type"].get("completed", False)}
                for k in ("home", "away"):
                    m[k] = sides[k]["team"]["displayName"]
                    m[k + "_id"] = sides[k]["team"]["id"]
                    m[k + "_score"] = sides[k].get("score", "")
                m["top"] = code == "uefa.champions" or any(
                    t in (m["home"], m["away"]) for t in config.BIG_TEAMS)
                out.append(m)
        except Exception as e:
            print(f"scoreboard {code}: {e}")
    return out


def lineups(league, event_id):
    """{'home': team, 'away': team} or None if not announced yet."""
    data = get(f"{ESPN}/{league}/summary", event=event_id).json()
    out = {}
    for side in data.get("rosters", []):
        players = [{"name": p["athlete"].get("shortName") or p["athlete"]["displayName"],
                    "number": p.get("jersey", ""),
                    "pos": p.get("position", {}).get("abbreviation", "")}
                   for p in side.get("roster", []) if p.get("starter")]
        if len(players) == 11:
            out[side["homeAway"]] = {"name": side["team"]["displayName"], "id": side["team"]["id"],
                                     "formation": side.get("formation", ""), "players": players}
    return out if len(out) == 2 else None


def last_xi(league, team_id):
    """A team's starting XI from its most recent finished league game."""
    today = dt.date.today()
    for back in range(1, 22):
        day = today - dt.timedelta(days=back)
        data = get(f"{ESPN}/{league}/scoreboard", dates=day.strftime("%Y%m%d")).json()
        for ev in data.get("events", []):
            ids = [c["team"]["id"] for c in ev["competitions"][0]["competitors"]]
            if team_id in ids and ev["status"]["type"].get("completed"):
                found = lineups(league, ev["id"])
                if found:
                    return next((t for t in found.values() if t["id"] == team_id), None)
    return None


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
