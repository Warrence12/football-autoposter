"""Confirmed lineups from Highlightly (free plan: 100 requests a day)."""
import datetime as dt, os, re
import requests
import media

BASE = "https://soccer.highlightly.net"
LEAGUES = {"Premier League": "Premier League", "Primera Division": "La Liga", "Serie A": "Serie A",
           "Bundesliga": "Bundesliga", "Ligue 1": "Ligue 1",
           "UEFA Champions League": "UEFA Champions League"}
DAILY_LIMIT = 95
_lists = {}


def _get(state, path, **params):
    if state.get("hl", 0) >= DAILY_LIMIT:
        raise RuntimeError("daily lineup request limit reached")
    state["hl"] = state.get("hl", 0) + 1
    r = requests.get(BASE + path, params=params, timeout=25,
                     headers={"x-rapidapi-key": os.environ["HIGHLIGHTLY_API_KEY"]})
    r.raise_for_status()
    return r.json()


def _words(name):
    skip = {"fc", "cf", "afc", "club", "de", "the", "ac", "as", "rc", "cd", "ud", "ssc", "sc", "real",
            "united", "city"}
    words = set(media.plain(name).split())
    return words - skip or words


def same_club(a, b):
    a_all, b_all = media.plain(a), media.plain(b)
    # "Manchester United" must not match "Manchester City" or "Newcastle United"
    for word in ("united", "city"):
        other = "city" if word == "united" else "united"
        if word in a_all.split() and other in b_all.split():
            return False
    x, y = _words(a), _words(b)
    return bool(x & y) and (x <= y or y <= x)


def find_id(state, m):
    league = LEAGUES.get(m["competition"])
    if not league:
        return None
    day = m["kickoff"].strftime("%Y-%m-%d")
    if (day, league) not in _lists:
        _lists[(day, league)] = _get(state, "/matches", date=day, leagueName=league, limit=100).get("data", [])
    for x in _lists[(day, league)]:
        when = dt.datetime.fromisoformat(x["date"].replace("Z", "+00:00"))
        if (abs((when - m["kickoff"]).total_seconds()) < 1800
                and same_club(m["home_full"], x["homeTeam"]["name"])
                and same_club(m["away_full"], x["awayTeam"]["name"])):
            return x["id"]
    print(f"lineups: {m['home']} v {m['away']} not found on Highlightly")
    return None


def _team(t):
    start = t.get("initialLineup") or []
    nested = bool(start) and isinstance(start[0], list)
    players = [p for row in start for p in row] if nested else start

    def shape(p):
        return {"name": p["name"], "number": p.get("number", ""), "pos": p.get("position", "")}

    if len(players) != 11:
        return None
    return {"name": t.get("name", ""), "formation": t.get("formation") or "",
            "players": [shape(p) for p in players],
            "rows": [[shape(p) for p in row] for row in start] if nested else None}


def fetch(state, m):
    """(home, away) once both XIs are published, else None."""
    ids = state.setdefault("hl_ids", {})
    if m["id"] not in ids:
        found = find_id(state, m)
        if not found:
            return None
        ids[m["id"]] = found
    data = _get(state, f"/lineups/{ids[m['id']]}")
    home, away = _team(data.get("homeTeam", {})), _team(data.get("awayTeam", {}))
    return (home, away) if home and away else None
