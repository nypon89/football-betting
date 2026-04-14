
import sqlite3
import pandas as pd

conn = sqlite3.connect("database/football.db")

query = """


SELECT DISTINCT league_id, season
FROM matches
ORDER BY league_id, season;


"""

df = pd.read_sql(query, conn)
print(df)

conn.close()
