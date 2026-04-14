import sqlite3
import pandas as pd

from streckprocent import load_streck, latest_streck, streck_change
from system_reducer import reduce_to_max_rows, generate_rows


DB_PATH = "database/football.db"


def load_match_data():
    """Ladda färdig matchdata med statistik och lag"""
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
        JOIN team_match_stats h ON h.match_id = m.id AND h.is_home = 1
        JOIN team_match_stats a ON a.match_id = m.id AND a.is_home = 0
        WHERE m.status = 'FT'
    """, conn)

    conn.close()
    return df


def compute_scores(row):
    """Beräkna 1 / X / 2-score för en match"""
    score_1 = 0
    score_x = 0
    score_2 = 0

    total_corners = row["corners_home"] + row["corners_away"]
    home_corner_share = row["corners_home"] / total_corners if total_corners else 0.5

    shots_total = row["shots_home"] + row["shots_away"]

    # --- HEMMASEGER (1) ---
    if home_corner_share >= 0.65:
        score_1 += 2
    if row["shots_home"] > row["shots_away"]:
        score_1 += 1
    if row["yellow_home"] < row["yellow_away"]:
        score_1 += 1

    # --- KRYSS (X) ---
    if 0.45 <= home_corner_share <= 0.55:
        score_x += 2
    if shots_total <= 24:
        score_x += 1

    # --- BORTASEGER (2) ---
    if home_corner_share <= 0.35:
        score_2 += 2
    if row["shots_away"] > row["shots_home"]:
        score_2 += 1
    if row["yellow_away"] > row["yellow_home"]:
        score_2 += 1

    return score_1, score_x, score_2


def decide_sign(score_1, score_x, score_2):
    scores = {"1": score_1, "X": score_x, "2": score_2}
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    # Spik om tydlig etta
    if sorted_scores[0][1] >= sorted_scores[1][1] + 2:
        return sorted_scores[0][0]

    # Två tecken
    if sorted_scores[0][1] == sorted_scores[1][1]:
        return sorted_scores[0][0] + sorted_scores[1][0]

    # Annars helgardering
    return "1X2"


def adjust_for_streck(score_1, score_x, score_2, streck):
    if streck["home_last"] > 65 and score_1 < max(score_x, score_2):
        return "X2"

    if streck["home_last"] < 50 and score_1 > score_x + 2:
        return "1"

    return None


def count_rows(signs):
    rows = 1
    for s in signs:
        if len(s) == 1:
            rows *= 1
        elif len(s) == 2:
            rows *= 2
        elif len(s) == 3:
            rows *= 3
    return rows



def classify_value(sign, score_1, score_x, score_2, streck_row):
    values = []

    # Underspelad etta
    if sign == "1" and streck_row["home_last"] < 50:
        values.append("VÄRDE 1 (underspelad)")

    # Skrälltvåa
    if sign == "2" and streck_row["away_last"] < 25:
        values.append("VÄRDE 2 (skräll)")

    # Underspelat kryss
    if sign == "X" and streck_row["draw_last"] < 22:
        values.append("VÄRDE X")

    # Överstreckad favorit
    if streck_row["home_last"] > 65 and score_1 < max(score_x, score_2):
        values.append("VARNING: överstreckad 1")

    return values





if __name__ == "__main__":

    df = load_match_data()

    if df.empty:
        print("Ingen statistik finns ännu.")
        exit()

    # 🔹 Streckdata
    streck_df = load_streck()
    latest = latest_streck(streck_df)

    matches_for_system = []

    for _, row in df.iterrows():

        s1, sx, s2 = compute_scores(row)
        sign = decide_sign(s1, sx, s2)

        match_key = f"{row['home_team']}-{row['away_team']}"
        streck_row = latest.loc[latest["match"] == match_key].iloc[0]

        streck_info = classify_value(sign, s1, sx, s2, streck_row)

        matches_for_system.append({
            "match": match_key,
            "selection": sign,
            "value_tags": streck_info
        })

    # 🔹 Reducera system
    selections = reduce_to_max_rows(matches_for_system, max_rows=864)
    rows = generate_rows(selections)

    print(f"\n✅ Reducerat system: {len(rows)} rader\n")
