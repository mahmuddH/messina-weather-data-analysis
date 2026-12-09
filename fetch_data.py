"""
fetch_data.py
-------------
Download daily historical weather for Messina, Sicily from the
Open-Meteo Archive API and save it as a raw CSV.

Data source: Open-Meteo Historical Weather API
https://archive-api.open-meteo.com/v1/archive

Location: Messina, Italy (38.1938, 15.5540)
Period:   2020-01-01 to 2025-12-31
Variables (daily):
    - temperature_2m_max  : maximum temperature at 2 m (°C)
    - temperature_2m_min  : minimum temperature at 2 m (°C)
    - temperature_2m_mean : mean temperature at 2 m (°C)
    - precipitation_sum   : total precipitation (mm)
    - wind_speed_10m_max  : maximum wind speed at 10 m (km/h)

Output: data/messina_weather_raw.csv

Run:
    python3 fetch_data.py
"""

import csv
import sys
from pathlib import Path

import requests

LATITUDE = 38.1938
LONGITUDE = 15.5540
START_DATE = "2020-01-01"
END_DATE = "2025-12-31"
TIMEZONE = "Europe/Rome"

DAILY_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_max",
]

OUTPUT_PATH = Path(__file__).parent / "data" / "messina_weather_raw.csv"


def fetch_weather() -> dict:
    """Call the Open-Meteo archive API and return the parsed JSON."""
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": ",".join(DAILY_VARIABLES),
        "timezone": TIMEZONE,
    }
    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()
    return response.json()


def save_csv(payload: dict) -> int:
    """Write the daily block of the API response to CSV. Returns row count."""
    daily = payload["daily"]
    dates = daily["time"]

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date"] + DAILY_VARIABLES)
        for i, date in enumerate(dates):
            row = [date] + [daily[var][i] for var in DAILY_VARIABLES]
            writer.writerow(row)
    return len(dates)


def main() -> int:
    print(f"Fetching Messina daily weather {START_DATE} to {END_DATE} ...")
    payload = fetch_weather()
    n_rows = save_csv(payload)
    print(f"Saved {n_rows} daily rows to {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
