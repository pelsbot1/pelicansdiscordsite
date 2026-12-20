"""Updates season.json with the Pelicans' record, standing, playoff race and last 10.
Runs on a schedule from GitHub Actions. Uses ESPN's public data, no API key needed."""
import json, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

TEAM = "NO"
UA = {"User-Agent": "Mozilla/5.0 (pelicans-fan-guide)"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)

def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1:'st',2:'nd',3:'rd'}.get(n % 10, 'th')}"

def games_back(a, b):  # how far team a is behind team b
    gb = ((b["w"] - a["w"]) + (a["l"] - b["l"])) / 2
    return max(gb, 0)

def fmt_gb(x):
    return str(int(x)) if x == int(x) else f"{x:.1f}"

standings = get("https://site.api.espn.com/apis/v2/sports/basketball/nba/standings")
year = standings["season"]["year"]
west = next(c for c in standings["children"] if c["name"].startswith("Western"))
teams = []
for e in west["standings"]["entries"]:
    s = {x["name"]: x.get("displayValue") for x in e["stats"]}
    teams.append({"abbr": e["team"]["abbreviation"], "seed": int(s["playoffSeed"]),
                  "w": int(s["wins"]), "l": int(s["losses"])})
teams.sort(key=lambda t: t["seed"])
me = next(t for t in teams if t["abbr"] == TEAM)

schedule = get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{TEAM.lower()}/schedule")
results = []
for ev in schedule["events"]:
    c = ev["competitions"][0]
    if not c["status"]["type"]["completed"]:
        continue
    mine = next(t for t in c["competitors"] if t["team"]["abbreviation"] == TEAM)
    results.append("W" if mine.get("winner") else "L")
last10 = "".join(results[-10:])

data = {
    "label": f"{year - 1}–{str(year)[-2:]} Record",
    "record": f"{me['w']}–{me['l']}",
    "west": ordinal(me["seed"]),
    "gbPlayoffs": fmt_gb(games_back(me, teams[5])),
    "gbPlayIn": fmt_gb(games_back(me, teams[9])),
    "last10": f"{last10.count('W')}–{last10.count('L')}",
    "last10Games": last10,
    "asOf": "As of " + datetime.now(ZoneInfo("America/Chicago")).strftime("%b %-d, %Y"),
}
with open("season.json", "w") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print(data)
