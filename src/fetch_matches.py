
import os
import sqlite3
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_FOOTBALL_KEY")
DB_PATH = "database/football.db"

headers = {
    "x-apisports-key": API_KEY
}

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Hämta ligor + säsonger
cursor.execute("""
    SELECT DISTINCT api_league_id, season
    FROM leagues
""")
leagues = cursor.fetchall()

base_url = "https://v3.football.api-sports.io/fixtures"

for api_league_id, season in leagues:
    print(f"Hämtar matcher: liga {api_league_id}, säsong {season}")

    params = {
        "league": api_league_id,
        "season": season
    }

    response = requests.get(base_url, headers=headers, params=params)
    data = response.json().get("response", [])

    for match in data:
        fixture = match["fixture"]
        teams = match["teams"]
        goals = match["goals"]

        cursor.execute("""
            INSERT OR IGNORE INTO matches (
                api_match_id,
                league_id,
                season,
                date,
                home_team_id,
                away_team_id,
                home_goals,
                away_goals,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            fixture["id"],
            api_league_id,
            season,
            fixture["date"],
            teams["home"]["id"],
            teams["away"]["id"],
            goals["home"],
            goals["away"],
            fixture["status"]["short"]
        ))

    conn.commit()

conn.close()
print("✅ Matcher sparade i databasen")
