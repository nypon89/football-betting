
import sqlite3
from pathlib import Path

# Skapa database-mapp om den inte finns
db_dir = Path("database")
db_dir.mkdir(exist_ok=True)

db_path = db_dir / "football.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# ----- LEAGUES -----
cursor.execute("""
CREATE TABLE IF NOT EXISTS leagues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    api_league_id INTEGER,
    name TEXT,
    country TEXT,
    season INTEGER
)
""")

# ----- TEAMS -----
cursor.execute("""
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    api_team_id INTEGER,
    name TEXT,
    league_id INTEGER
)
""")

# ----- MATCHES -----
cursor.execute("""
CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    api_match_id INTEGER,
    league_id INTEGER,
    season INTEGER,
    date TEXT,
    home_team_id INTEGER,
    away_team_id INTEGER,
    home_goals INTEGER,
    away_goals INTEGER,
    status TEXT
)
""")

# ----- TEAM MATCH STATS -----
cursor.execute("""
CREATE TABLE IF NOT EXISTS team_match_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id INTEGER,
    team_id INTEGER,
    is_home INTEGER,
    shots_total INTEGER,
    shots_on_target INTEGER,
    corners INTEGER,
    yellow_cards INTEGER,
    red_cards INTEGER,
    fouls INTEGER,
    possession REAL
)
""")

conn.commit()
conn.close()

print("✅ Databas och tabeller skapade:", db_path)
