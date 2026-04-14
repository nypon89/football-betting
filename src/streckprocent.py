
import pandas as pd


def load_streck():
    df = pd.read_csv("data/streckprocent.csv")
    return df


def latest_streck(df):
    return df.sort_values("timestamp").groupby("match").tail(1)


def first_streck(df):
    return df.sort_values("timestamp").groupby("match").head(1)


def streck_change(df):
    first = first_streck(df)
    last = latest_streck(df)

    merged = first.merge(
        last,
        on="match",
        suffixes=("_first", "_last")
    )

    merged["home_change"] = merged["home_last"] - merged["home_first"]
    merged["draw_change"] = merged["draw_last"] - merged["draw_first"]
    merged["away_change"] = merged["away_last"] - merged["away_first"]

    return merged
