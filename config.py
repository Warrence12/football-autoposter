"""Everything you are likely to change lives here."""
PAGE_NAME = "Football United"      # printed on every picture
TIMEZONE = "Africa/Lagos"
DAILY_TARGET = 28                 # normal posts per day (lineups are extra)
START_HOUR, END_HOUR = 7, 24      # posting window, local time
GROQ_MODEL = "openai/gpt-oss-120b"    # tried first
GEMINI_MODEL = "gemini-3.8-flash"      # backup

# A match is "top" if it is in the Champions League or a team name contains one of these
BIG_TEAMS = [
    # England
    "Arsenal", "Chelsea", "Liverpool", "Manchester City", "Manchester United",
    "Tottenham", "Newcastle", "Aston Villa", "West Ham", "Everton", "Brighton",
    "Nottingham Forest", "Leeds United",
    # Spain
    "Real Madrid", "FC Barcelona", "Atlético de Madrid", "Athletic Club",
    "Real Sociedad", "Villarreal", "Sevilla", "Real Betis", "Valencia",
    # Italy
    "Juventus", "Internazionale", "AC Milan", "Napoli", "AS Roma", "Lazio",
    "Atalanta", "Fiorentina",
    # Germany
    "Bayern", "Borussia Dortmund", "Leverkusen", "RB Leipzig", "Eintracht Frankfurt",
    # France
    "Paris Saint-Germain", "Marseille", "Olympique Lyonnais", "AS Monaco", "Lille",
    # Netherlands and Portugal
    "Ajax", "PSV", "Feyenoord", "Benfica", "FC Porto", "Sporting Clube de Portugal",
]

# A banter post goes out when one of these loses. Set to [] to switch banter off.
BANTER_TEAMS = ["Arsenal", "Chelsea", "Liverpool", "Manchester City", "Manchester United",
                "Tottenham", "Real Madrid", "FC Barcelona", "Atlético de Madrid", "Bayern",
                "Paris Saint-Germain", "Juventus", "Internazionale", "AC Milan"]

# The small photographer name on a picture is required by that photo's licence.
# False = no name on any picture: only public-domain photos are used, so far fewer player photos.
PHOTO_CREDITS = True

TREND_DAILY_MAX = 10              # extra trending posts per day, on top of DAILY_TARGET
LEAGUE_WEIGHT = {"Premier League": 4, "La Liga": 4, "Serie A": 2, "Bundesliga": 2, "Ligue 1": 1}

BBC = "https://feeds.bbci.co.uk/sport/football/"
GUARDIAN = "https://www.theguardian.com/football/"
NEWS_FEEDS = [  # (outlet, league, url), in order of priority
    ("BBC", "Premier League", BBC + "premier-league/rss.xml"),
    ("BBC", "La Liga", BBC + "spanish-la-liga/rss.xml"),
    ("Guardian", "Premier League", GUARDIAN + "premierleague/rss"),
    ("Guardian", "La Liga", GUARDIAN + "laligafootball/rss"),
    ("Sky", "Premier League", "https://www.skysports.com/rss/11661"),
    ("Guardian", "Serie A", GUARDIAN + "serieafootball/rss"),
    ("Guardian", "Bundesliga", GUARDIAN + "bundesligafootball/rss"),
    ("Guardian", "Ligue 1", GUARDIAN + "ligue1football/rss"),
    ("Sky", "", "https://www.skysports.com/rss/12040"),
    ("BBC", "", BBC + "rss.xml"),
]
TRENDS_FEEDS = ["https://trends.google.com/trending/rss?geo=NG",
                "https://trends.google.com/trending/rss?geo=GB"]
