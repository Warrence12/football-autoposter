"""Everything you are likely to change lives here."""
PAGE_NAME = "Football United"      # printed on every picture
TIMEZONE = "Africa/Lagos"
DAILY_TARGET = 28                 # normal posts per day (lineups are extra)
START_HOUR, END_HOUR = 7, 23      # posting window, local time
GROQ_MODEL = "openai/gpt-oss-120b"    # tried first
GEMINI_MODEL = "gemini-3.8-flash"      # backup

# ESPN league codes, biggest first
LEAGUES = {
    "uefa.champions": "Champions League",
    "eng.1": "Premier League",
    "esp.1": "La Liga",
    "ita.1": "Serie A",
    "ger.1": "Bundesliga",
    "fra.1": "Ligue 1",
    "uefa.europa": "Europa League",
    "caf.nations": "AFCON",
    "nga.1": "NPFL",
}
# A match is "top" if it is in the Champions League or involves one of these
BIG_TEAMS = ["Arsenal", "Chelsea", "Liverpool", "Manchester City", "Manchester United",
             "Tottenham Hotspur", "Newcastle United", "Real Madrid", "Barcelona",
             "Atlético Madrid", "Bayern Munich", "Borussia Dortmund", "Paris Saint-Germain",
             "Juventus", "Inter Milan", "Internazionale", "AC Milan", "Napoli", "Nigeria"]

NEWS_FEEDS = {
    "BBC Sport": "https://feeds.bbci.co.uk/sport/football/rss.xml",
    "Sky Sports": "https://www.skysports.com/rss/12040",
}
TRENDS_FEEDS = ["https://trends.google.com/trending/rss?geo=NG",
                "https://trends.google.com/trending/rss?geo=GB"]
