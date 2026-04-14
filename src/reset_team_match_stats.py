
import sqlite3

DB_PATH = "database/football.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("DELETE FROM team_match_stats")

conn.commit()
conn.close()

print("✅ team_match_stats är nu tömd")
