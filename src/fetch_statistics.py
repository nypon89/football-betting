
import os
import sqlite3
import requests
from dotenv import load_dotenv
import time

# ------------------------------
# Setup
# ------------------------------
load_dotenv()

API_KEY = os.getenv("API_FOOTBALL_KEY")
if not API_KEY:
    raise ValueError("API_FOOTBALL_KEY saknas i .env")

DB_PATH = "database/football.db"
API_URL = "https://v3.football.api-sports.io/fixtures/statistics"

headers = {
    "x-apisports-key": API_KEY
}

# ------------------------------
# DB connection
# ------------------------------
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ------------------------------
# Hämta spelade matcher
# ------------------------------
cursor.execute("""
    SELECT id, api_match_id, home_team_id
    FROM matches
    WHERE status = 'FT'
""")

matches = cursor.fetchall()
print(f"🟢 Antal matcher att hämta statistik för: {len(matches)}")

# ------------------------------
# Hjälpfunktion
# ------------------------------
def to_int(value):
    if value is None:
        return 0
    try:
        return int(value)
    except:
        return 0

def to_float_percent(value):
    if value is None:
        return 0.0
    try:
        return float(str(value).replace("%", ""))
    except:
        return 0.0

# ------------------------------
# Loop matcher
# ------------------------------
for match_id, api_match_id, home_team_id in matches:
    print(f"➡️ Hämtar statistik för match {api_match_id}")

    response = requests.get(
        API_URL,
        headers=headers,
        params={"fixture": api_match_id}
    )

    data = response.json().get("response", [])

    if not data:
        print(f"⚠️ Ingen statistik för match {api_match_id}")
        continue

    for team_stats in data:
        team_id = team_stats["team"]["id"]
        is_home = 1 if team_id == home_team_id else 0

        stats = {s["type"]: s["value"] for s in team_stats["statistics"]}

            
        shots_total = to_int (stats.get("Shots Total") or stats.get("Total Shots"))
        shots_on_target = to_int (stats.get("Shots on Goal") or stats.get("Shots on Target"))

        corners = to_int(stats.get("Corner Kicks"))
        yellow_cards = to_int(stats.get("Yellow Cards"))
        red_cards = to_int(stats.get("Red Cards"))
        fouls = to_int(stats.get("Fouls"))
        possession = to_float_percent(stats.get("Ball Possession"))


        cursor.execute("""
            INSERT INTO team_match_stats (
                match_id,
                team_id,
                is_home,
                shots_total,
                shots_on_target,
                corners,
                yellow_cards,
                red_cards,
                fouls,
                possession
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            match_id,
            team_id,
            is_home,
            shots_total,
            shots_on_target,
            corners,
            yellow_cards,
            red_cards,
            fouls,
            possession
        ))

    conn.commit()

    # försiktig rate limit
    time.sleep(0.3)

conn.close()

print("✅ All matchstatistik har sparats i databasen")
