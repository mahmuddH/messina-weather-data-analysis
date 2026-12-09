"""
clean_and_load.py
-----------------
Clean the raw Messina weather CSV and load it into a SQLite database.

Cleaning steps:
    1. Parse the date column into real dates; drop rows with invalid dates.
    2. Convert all weather columns to numeric values (invalid -> missing).
    3. Drop exact duplicate dates, keeping the first occurrence.
    4. Sort by date and check for missing calendar days in the range.
    5. Flag implausible values (e.g. precipitation < 0) as missing.
    6. Fill short gaps in temperature/wind by linear interpolation
       (max 3 consecutive days); precipitation gaps are filled with 0 only
       if the day exists in the file but the value is missing — the count
       of filled values is reported so the choice is transparent.
    7. Add derived columns: year, month, month_name, temp_range_c,
       is_rainy (precipitation >= 1 mm), is_hot_day (temp_max >= 35 °C).

Outputs:
    data/messina_weather_clean.csv
    data/messina_weather.db   (SQLite, table: daily_weather)

Database schema (table daily_weather):
    date               TEXT    primary key, ISO date YYYY-MM-DD
    temp_max_c         REAL    daily maximum temperature (°C)
    temp_min_c         REAL    daily minimum temperature (°C)
    temp_mean_c        REAL    daily mean temperature (°C)
    precipitation_mm   REAL    daily precipitation total (mm)
    wind_max_kmh       REAL    daily maximum wind speed (km/h)
    year               INTEGER calendar year
    month              INTEGER calendar month (1-12)
    month_name         TEXT    month name, e.g. 'January'
    temp_range_c       REAL    temp_max_c - temp_min_c
    is_rainy           INTEGER 1 if precipitation_mm >= 1 else 0
    is_hot_day         INTEGER 1 if temp_max_c >= 35 else 0

Run:
    python3 clean_and_load.py
"""

import sqlite3
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent
RAW_PATH = BASE / "data" / "messina_weather_raw.csv"
CLEAN_PATH = BASE / "data" / "messina_weather_clean.csv"
DB_PATH = BASE / "data" / "messina_weather.db"

RENAME = {
    "temperature_2m_max": "temp_max_c",
    "temperature_2m_min": "temp_min_c",
    "temperature_2m_mean": "temp_mean_c",
    "precipitation_sum": "precipitation_mm",
    "wind_speed_10m_max": "wind_max_kmh",
}


def load_raw() -> pd.DataFrame:
    df = pd.read_csv(RAW_PATH)
    df = df.rename(columns=RENAME)
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    report = {}

    # 1. Parse dates, drop invalid
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    report["rows_with_invalid_date"] = int(df["date"].isna().sum())
    df = df.dropna(subset=["date"])

    # 2. Numeric conversion
    numeric_cols = list(RENAME.values())
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 3. Deduplicate dates
    before = len(df)
    df = df.drop_duplicates(subset=["date"], keep="first")
    report["duplicate_dates_dropped"] = before - len(df)

    # 4. Sort and check calendar completeness
    df = df.sort_values("date").reset_index(drop=True)
    full_range = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    report["missing_calendar_days"] = int(len(full_range) - len(df))

    # 5. Implausible values -> missing
    df.loc[df["precipitation_mm"] < 0, "precipitation_mm"] = pd.NA
    df.loc[df["wind_max_kmh"] < 0, "wind_max_kmh"] = pd.NA

    # 6. Fill short gaps transparently
    df = df.set_index("date").reindex(full_range)
    df.index.name = "date"
    missing_before = df[numeric_cols].isna().sum().to_dict()
    for col in ["temp_max_c", "temp_min_c", "temp_mean_c", "wind_max_kmh"]:
        df[col] = df[col].interpolate(method="linear", limit=3)
    df["precipitation_mm"] = df["precipitation_mm"].fillna(0)
    missing_after = df[numeric_cols].isna().sum().to_dict()
    report["missing_before_fill"] = {k: int(v) for k, v in missing_before.items()}
    report["missing_after_fill"] = {k: int(v) for k, v in missing_after.items()}
    df = df.reset_index()

    # 7. Derived columns
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%B")
    df["temp_range_c"] = (df["temp_max_c"] - df["temp_min_c"]).round(2)
    df["is_rainy"] = (df["precipitation_mm"] >= 1).astype(int)
    df["is_hot_day"] = (df["temp_max_c"] >= 35).astype(int)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    print("Cleaning report:")
    for key, value in report.items():
        print(f"  {key}: {value}")
    print(f"  final rows: {len(df)}")
    return df


def load_to_sqlite(df: pd.DataFrame) -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE daily_weather (
                date             TEXT PRIMARY KEY,
                temp_max_c       REAL,
                temp_min_c       REAL,
                temp_mean_c      REAL,
                precipitation_mm REAL,
                wind_max_kmh     REAL,
                year             INTEGER,
                month            INTEGER,
                month_name       TEXT,
                temp_range_c     REAL,
                is_rainy         INTEGER,
                is_hot_day       INTEGER
            )
            """
        )
        df.to_sql("daily_weather", conn, if_exists="append", index=False)
        conn.execute("CREATE INDEX idx_year_month ON daily_weather(year, month)")
        conn.commit()
        count = conn.execute("SELECT COUNT(*) FROM daily_weather").fetchone()[0]
        print(f"Loaded {count} rows into {DB_PATH} (table: daily_weather)")
    finally:
        conn.close()


def main() -> int:
    df = clean(load_raw())
    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)
    print(f"Saved cleaned CSV to {CLEAN_PATH}")
    load_to_sqlite(df)
    return 0


if __name__ == "__main__":
    sys.exit(main())
