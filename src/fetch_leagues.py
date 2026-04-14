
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

# Dina ligor (api_league_id: (namn, land))
LEAGUES = {
    
    39: ("Premier League", "England"),
    40: ("Championship", "England"),
    41: ("League One", "England"),
    113: ("Allsvenskan", "Sweden"),
    114: ("Superettan", "Sweden"),
    140: ("La Liga", "Spain"),
    78: ("Bundesliga", "Germany"),
    2: ("Champions League", "Europe")

}

SEASONS = [2025, 2024, 2023]  # innevarande + föregående

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

for league_id, (name, country) in LEAGUES.items():
    for season in SEASONS:
        print(f"Hämtar liga {name} – säsong {season}")

        cursor.execute("""
            INSERT INTO leagues (api_league_id, name, country, season)
            VALUES (?, ?, ?, ?)
        """, (league_id, name, country, season))

conn.commit()
conn.close()

print("✅ Ligor och säsonger sparade i databasen")
