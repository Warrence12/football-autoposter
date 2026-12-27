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

NEWS_FEEDS = {
    "BBC Sport": "https://feeds.bbci.co.uk/sport/football/rss.xml",
    "Sky Sports": "https://www.skysports.com/rss/12040",
}
TRENDS_FEEDS = ["https://trends.google.com/trending/rss?geo=NG",
                "https://trends.google.com/trending/rss?geo=GB"]
