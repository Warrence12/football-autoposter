"""Used only when no AI is available. Edit freely."""
import random

QUESTIONS = ["Who is the greatest footballer of all time?",
             "Which league is the most entertaining?",
             "Would you rather win the Champions League or the World Cup?",
             "Who is the best Nigerian footballer ever?",
             "Which club has the most passionate fans?",
             "Is VAR good for football?",
             "Which position is hardest to play?",
             "Who is the best manager in football history?",
             "Attack or defence: what wins trophies?",
             "Which derby do you never miss?",
             "Should penalty shootouts be replaced?",
             "Which retired player would you bring back?",
             "Best football kit of all time: which club?",
             "Goalkeeper or striker: who matters more?"]

NEWS_ENDINGS = ["What do you think? 👇", "Your thoughts? 👇", "Good or bad news? 👇",
                "Drop your reaction below 👇"]

FOOTBALL_WORDS = ["football", "premier league", "champions league", "la liga", "serie a",
                  "super eagles", "transfer", "arsenal", "chelsea", "liverpool",
                  "manchester united", "manchester city", "real madrid", "barcelona"]


def news(title):
    return {"headline": title, "caption": f"{title}\n\n{random.choice(NEWS_ENDINGS)}"}


def trend(items):
    for t in items:
        text = " ".join([t["term"]] + t["headlines"]).lower()
        if any(w in text for w in FOOTBALL_WORDS):
            return {"term": t["term"], "headline": t["headlines"][0],
                    "caption": f"Trending: {t['headlines'][0]}\n\nWhat's your take? 👇"}
    return {"term": "", "headline": "", "caption": ""}


def debate(recent):
    unused = [q for q in QUESTIONS if "d:" + q not in recent] or QUESTIONS
    q = random.choice(unused)
    return {"headline": q, "caption": f"{q} Tell us why 👇"}


BANTER = [("{loser} have left the chat.", "Someone please check on your {loser} friends."),
          ("{loser} fans, network problem today?", "{winner} did not read the script."),
          ("{winner} came, saw, collected.", "{loser} will not be taking questions."),
          ("{loser}: we go again. Again.", "The group chat is about to be very quiet."),
          ("Thoughts and vibes for {loser}.", "{winner} fans, you may now make noise."),
          ("{loser} ordered three points. Delivery failed.", "{winner} kept the package.")]


def banter(winner, loser):
    headline, line = random.choice(BANTER)
    return {"headline": headline.format(winner=winner, loser=loser),
            "caption": line.format(winner=winner, loser=loser) + " 😂"}
