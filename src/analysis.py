
import sqlite3
import pandas as pd

DB_PATH = "database/football.db"


def load_match_stats():
    """Ladda matchstatistik från databasen"""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("""
        SELECT
            m.league_id,
            m.season,
            m.date,
            tms.team_id,
            tms.is_home,
            tms.shots_total,
            tms.shots_on_target,
            tms.corners,
            tms.yellow_cards,
            tms.red_cards,
            tms.fouls,
            tms.possession
        FROM team_match_stats tms
        JOIN matches m ON m.id = tms.match_id
        WHERE m.status = 'FT'
    """, conn)
    conn.close()
    return df

def team_averages(df):
    """Beräkna snitt per lag"""
    return (
        df.groupby("team_id")
        .agg(
            matches=("team_id", "count"),
            avg_corners=("corners", "mean"),
            avg_shots=("shots_total", "mean"),
            avg_yellow=("yellow_cards", "mean"),
            avg_possession=("possession", "mean")
        )
        .reset_index()
        .sort_values("avg_corners", ascending=False)
    )


def home_away_split(df):
    """Snitt hemma vs borta"""
    return (
        df.groupby(["team_id", "is_home"])
        .agg(
            matches=("team_id", "count"),
            avg_corners=("corners", "mean"),
            avg_shots=("shots_total", "mean"),
            avg_yellow=("yellow_cards", "mean")
        )
        .reset_index()
    )


def recent_form(df, last_n=5):
    """Form senaste N matcher per lag"""
    df_sorted = df.sort_values("date")
    return (
        df_sorted
        .groupby("team_id")
        .tail(last_n)
        .groupby("team_id")
        .agg(
            avg_corners=("corners", "mean"),
            avg_shots=("shots_total", "mean"),
            avg_yellow=("yellow_cards", "mean")
        )
        .reset_index()
    )


if __name__ == "__main__":
    df = load_match_stats()
    print(f"Antal rader i analysdatat: {len(df)}")

    teams = team_averages(df)
    print("\nTOPP 10 lag – hörnor:")
    print(teams.head(10))
