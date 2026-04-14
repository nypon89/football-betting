
import sqlite3
import pandas as pd

conn = sqlite3.connect("database/football.db")

df = pd.read_sql("""
    SELECT 
        COUNT(*) AS rows,
        AVG(corners) AS avg_corners,
        AVG(shots_total) AS avg_shots,
        AVG(yellow_cards) AS avg_yellows
    FROM team_match_stats
""", conn)

print(df)

conn.close()



import sqlite3

conn = sqlite3.connect("database/football.db")
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM team_match_stats")
print("Rader i team_match_stats:", cur.fetchone()[0])

conn.close()
