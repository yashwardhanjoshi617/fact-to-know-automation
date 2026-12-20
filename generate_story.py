
import json
import os
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-2.5-flash"

if not API_KEY:
    raise SystemExit("Missing GEMINI_API_KEY in GitHub Secrets.")

story_format = sys.argv[1] if len(sys.argv) > 1 else "long"

if story_format not in ("short", "long"):
    raise SystemExit("Format must be short or long.")

length = (
    "45-60 seconds, around 100-140 words"
    if story_format == "short"
    else "8-10 minutes, around 1000-1250 words"
)

prompt = f"""
Write a completely original fictional mystery story for
the YouTube channel Fact To Know.

Format: {story_format}
Length: {length}

Style: cinematic, suspenseful, imaginative and suitable
for a general audience. Use English narration.
This is fiction, NOT history.

Include:
1. Catchy title
2. Strong opening hook
3. Complete narration
4. 5-8 visual scene suggestions
5. YouTube description
6. Relevant hashtags

Keep it non-graphic. Do not copy existing films,
books, characters or creators.
End with a surprising twist.
"""

url = (
    f"https://generativelanguage.googleapis.com/"
    f"v1beta/models/{MODEL}:generateContent?key={API_KEY}"
)

payload = {
    "contents": [
        {"parts": [{"text": prompt}]}
    ],
    "generationConfig": {
        "temperature": 0.9,
        "maxOutputTokens": 7000
    }
}

request = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=120) as response:
        data = json.loads(response.read().decode("utf-8"))
except urllib.error.HTTPError:
    raise SystemExit("Gemini API error. Check your API key and model.")
except Exception:
    raise SystemExit("Could not connect to Gemini.")

parts = data.get("candidates", [{}])[0].get(
    "content", {}
).get("parts", [])

story = "\n".join(
    part["text"] for part in parts if "text" in part
).strip()

if not story:
    raise SystemExit("Gemini did not return a story.")

os.makedirs("output", exist_ok=True)

timestamp = datetime.now(timezone.utc).strftime(
    "%Y%m%d-%H%M%S"
)

filename = f"output/{timestamp}-{story_format}-mystery.md"

with open(filename, "w", encoding="utf-8") as file:
    file.write(story + "\n")

print("Story created:", filename)
