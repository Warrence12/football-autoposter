"""AI with fallbacks: Groq, then Gemini. Returns None if neither works."""
import json, os, time
import requests
import config


def _groq(prompt):
    r = requests.post("https://api.groq.com/openai/v1/chat/completions", timeout=60,
                      headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
                      json={"model": config.GROQ_MODEL,
                            "messages": [{"role": "user", "content": prompt}],
                            "response_format": {"type": "json_object"}})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def _gemini(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{config.GEMINI_MODEL}:generateContent"
    r = requests.post(url, timeout=90, headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                      json={"contents": [{"parts": [{"text": prompt}]}],
                            "generationConfig": {"responseMimeType": "application/json"}})
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]


PROVIDERS = [("GROQ_API_KEY", _groq), ("GEMINI_API_KEY", _gemini)]


def ask(prompt, need):
    """Return a dict containing every key in `need`, or None."""
    for env, call in PROVIDERS:
        if not os.environ.get(env):
            continue
        for attempt in range(2):
            try:
                out = json.loads(call(prompt))
                if all(isinstance(out.get(k), str) for k in need):
                    return out
                print(f"{env}: reply missing fields")
            except Exception as e:
                print(f"{env}: {e}")
            if attempt == 0:
                time.sleep(10)
    return None
