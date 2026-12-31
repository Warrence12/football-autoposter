"""Quick facts for big-match posts, built only from football-data.org so nothing is made up."""
import os, random, time
import requests
import writer


def _get(path, **params):
    r = requests.get("https://api.football-data.org/v4" + path, params=params, timeout=25,
                     headers={"X-Auth-Token": os.environ.get("FOOTBALL_DATA_TOKEN", "")})
    r.raise_for_status()
    return r.json()


def head_to_head(m):
    played = [x for x in _get(f"/matches/{m['id']}/head2head", limit=10).get("matches", [])
              if x.get("status") == "FINISHED" and x["score"]["fullTime"]["home"] is not None]
    if len(played) < 3:
        return []
    wins, draws, goals = {m["home_id"]: 0, m["away_id"]: 0}, 0, 0
    for x in played:
        h, a = x["score"]["fullTime"]["home"], x["score"]["fullTime"]["away"]
        goals += h + a
        if h == a:
            draws += 1
        else:
            winner = x["homeTeam" if h > a else "awayTeam"]["id"]
            wins[winner] = wins.get(winner, 0) + 1
    return [f"Last {len(played)} meetings on record: {m['home']} won {wins[m['home_id']]}, "
            f"{m['away']} won {wins[m['away_id']]}, {draws} drawn",
            f"Those {len(played)} meetings produced {goals} goals"]


def ground(m):
    team = _get(f"/teams/{m['home_id']}")
    out = []
    if team.get("venue"):
        out.append(f"{m['home']} play their home games at {team['venue']}")
    if team.get("founded"):
        out.append(f"{m['home']} were founded in {team['founded']}")
    return out


def league_facts(m):
    code = writer.CODES.get(m["competition"])
    if not code:
        return []
    out = []
    for row in writer.table(code):
        for side in ("home", "away"):
            if row["team"]["id"] == m[side + "_id"] and row["playedGames"]:
                out.append(f"{m[side]} are number {row['position']} in the table with {row['points']} points")
    scorer = {}
    for s in _get(f"/competitions/{code}/scorers", limit=40).get("scorers", []):
        for side in ("home", "away"):
            if s["team"]["id"] == m[side + "_id"] and side not in scorer:
                scorer[side] = f"{s['player']['name']} has {s['goals']} league goals for {m[side]}"
    return out + list(scorer.values())


def did_you_know(m, limit=3):
    """A text block with a few facts, or "" if none could be fetched."""
    found = []
    for source in (head_to_head, league_facts, ground):
        try:
            found.append(source(m))
        except Exception as e:
            print(f"facts {source.__name__}: {e}")
    random.shuffle(found)
    picks = []
    while len(picks) < limit and any(found):       # one from each kind before a second
        for group in found:
            if group and len(picks) < limit:
                picks.append(group.pop(random.randrange(len(group))))
    return "DID YOU KNOW?\n" + "\n".join("• " + p for p in picks) + "\n\n" if picks else ""
