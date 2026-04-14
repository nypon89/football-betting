
import sqlite3
import pandas as pd

DB_PATH = "database/football.db"


# Justera dessa vid behov
ALLOWED_LEAGUES = [
    "Premier League",
    "Championship",
    "League One",
    "Allsvenskan",
    "Superettan",
    "Bundesliga",
    "La Liga",
    "Champions League",
]


def load_match_data():
    """Ladda färdig matchdata med lag- och liganamn"""
    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql("""
        SELECT
            m.id AS match_id,
            l.name AS league,
            ht.name AS home_team,
            at.name AS away_team,

            h.corners AS corners_home,
            a.corners AS corners_away,

            h.shots_total AS shots_home,
            a.shots_total AS shots_away,

            h.yellow_cards AS yellow_home,
            a.yellow_cards AS yellow_away

        FROM matches m

        JOIN leagues l ON l.api_league_id = m.league_id

        JOIN teams ht ON ht.api_team_id = m.home_team_id
        JOIN teams at ON at.api_team_id = m.away_team_id

        JOIN team_match_stats h
            ON h.match_id = m.id AND h.is_home = 1

        JOIN team_match_stats a
            ON a.match_id = m.id AND a.is_home = 0

        WHERE m.status = 'FT'
            AND l.name IN (
            'Premier League',
            'Championship',
            'League One',
            'Allsvenskan',
            'Superettan',
            'Bundesliga',
            'La Liga',
            'Champions League')            
    """, conn)

    conn.close()

    return df


def build_features(df):
    df = df.copy()

    df["corner_sum"] = df["corners_home"] + df["corners_away"]
    df["shots_sum"] = df["shots_home"] + df["shots_away"]
    df["yellow_sum"] = df["yellow_home"] + df["yellow_away"]

    df["home_corner_share"] = df["corners_home"] / df["corner_sum"]
    df["away_corner_share"] = df["corners_away"] / df["corner_sum"]

    df["home_card_share"] = df["yellow_home"] / df["yellow_sum"]
    df["away_card_share"] = df["yellow_away"] / df["yellow_sum"]

    return df


def rank_by_market(df):
    df = df.copy()

    df["corner_score"] = df["corner_sum"] / df["corner_sum"].mean()
    df["tempo_score"] = df["shots_sum"] / df["shots_sum"].mean()
    df["cards_score"] = df["yellow_sum"] / df["yellow_sum"].mean()

    return {
        "corners": df.sort_values("corner_score", ascending=False),
        "cards": df.sort_values("cards_score", ascending=False),
        "tempo": df.sort_values("tempo_score", ascending=False),
    }


def apply_thresholds(df):
    return df[
        (df["corner_sum"] >= 10) |        # Hörnor
        (df["yellow_sum"] >= 4) |         # Kort
        (df["shots_sum"] >= 26)           # Tempo
    ]


def generate_bet_idea(row):
    ideas = []

    # HÖRNOR
    if row["corner_sum"] >= 10:
        if row["home_corner_share"] >= 0.65:
            ideas.append(f"{row['home_team']} över hörnor")
        elif row["away_corner_share"] >= 0.65:
            ideas.append(f"{row['away_team']} över hörnor")
        else:
            ideas.append("Match över hörnor")

    # KORT
    if row["yellow_sum"] >= 4:
        if row["away_card_share"] >= 0.60:
            ideas.append(f"{row['away_team']} flest kort")
        elif row["home_card_share"] >= 0.60:
            ideas.append(f"{row['home_team']} flest kort")
        else:
            ideas.append("Match över kort")

    # TEMPO
    if row["shots_sum"] >= 26:
        ideas.append("Högt tempo / målpotential")

    return " | ".join(ideas)


def recommend_corner_line(avg_corners):
    if avg_corners >= 7.5:
        return "över 7.5 hörnor"
    if avg_corners >= 6.5:
        return "över 6.5 hörnor"
    if avg_corners >= 5.5:
        return "över 5.5 hörnor"
    return None


if __name__ == "__main__":

    df = load_match_data()

    if df.empty:
        print("Ingen statistik finns ännu.")
        exit()

    df = build_features(df)
    df = apply_thresholds(df)

    ranks = rank_by_market(df)

    print("\n⚽ HÖGSTA TEMPO – SKOTT (TOPP 5)\n")
    print(
        ranks["tempo"][
            ["league", "home_team", "away_team", "shots_sum"]
        ].head(5)
    )

    print("\n🔥 DAGENS BÄSTA BET – SPELIDÉER\n")

    top_matches = ranks["corners"].head(5)

    for _, row in top_matches.iterrows():
        idea = generate_bet_idea(row)

        print(f"{row['league']}")
        print(f"{row['home_team']} – {row['away_team']}")
        print(f"Spelidé: {idea}")
        print(
            f"(Hörnor: {row['corner_sum']:.1f}, "
            f"Kort: {row['yellow_sum']}, "
            f"Tempo: {row['shots_sum']})\n"
        )
