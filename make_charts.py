"""
make_charts.py
--------------
Create charts from the cleaned Messina weather data.

Charts produced (saved to charts/):
    1. monthly_temperature.png  - average monthly mean temperature
                                  with min/max band, 2020-2025
    2. monthly_rainfall.png     - average monthly rainfall and
                                  rainy days per month
    3. heat_days_per_year.png   - days at/above 35 °C per year
    4. yearly_temperature.png   - yearly average temperature trend
                                  with yearly rainfall on a second axis

Run:
    python3 make_charts.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent
CLEAN_PATH = BASE / "data" / "messina_weather_clean.csv"
CHARTS_DIR = BASE / "charts"

MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def load() -> pd.DataFrame:
    return pd.read_csv(CLEAN_PATH, parse_dates=["date"])


def chart_monthly_temperature(df: pd.DataFrame) -> Path:
    monthly = df.groupby("month").agg(
        mean=("temp_mean_c", "mean"),
        tmax=("temp_max_c", "mean"),
        tmin=("temp_min_c", "mean"),
    )
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.fill_between(monthly.index, monthly["tmin"], monthly["tmax"],
                    alpha=0.25, color="#e07b39", label="Avg min–max range")
    ax.plot(monthly.index, monthly["mean"], marker="o", color="#c1440e",
            linewidth=2, label="Avg mean temperature")
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(MONTH_LABELS)
    ax.set_ylabel("Temperature (°C)")
    ax.set_title("Messina: average monthly temperature, 2020–2025")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    out = CHARTS_DIR / "monthly_temperature.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def chart_monthly_rainfall(df: pd.DataFrame) -> Path:
    monthly_totals = df.groupby(["year", "month"]).agg(
        rain=("precipitation_mm", "sum"),
        rainy_days=("is_rainy", "sum"),
    ).reset_index()
    monthly = monthly_totals.groupby("month").agg(
        rain=("rain", "mean"), rainy_days=("rainy_days", "mean")
    )
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(monthly.index, monthly["rain"], color="#3a7ca5", alpha=0.85,
           label="Avg monthly rainfall (mm)")
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(MONTH_LABELS)
    ax.set_ylabel("Rainfall (mm)")
    ax2 = ax.twinx()
    ax2.plot(monthly.index, monthly["rainy_days"], marker="s",
             color="#144d6b", linewidth=2, label="Avg rainy days")
    ax2.set_ylabel("Rainy days per month")
    ax.set_title("Messina: average monthly rainfall, 2020–2025")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    out = CHARTS_DIR / "monthly_rainfall.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def chart_heat_days(df: pd.DataFrame) -> Path:
    yearly = df.groupby("year")["is_hot_day"].sum()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(yearly.index.astype(str), yearly.values, color="#c1440e")
    for bar, value in zip(bars, yearly.values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.4,
                str(int(value)), ha="center", fontsize=10)
    ax.set_ylabel("Days with max temperature ≥ 35 °C")
    ax.set_ylim(0, yearly.values.max() + 2)
    ax.set_title("Messina: hot days (≥ 35 °C) per year, 2020–2025")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    out = CHARTS_DIR / "heat_days_per_year.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def chart_yearly_trend(df: pd.DataFrame) -> Path:
    yearly = df.groupby("year").agg(
        temp=("temp_mean_c", "mean"),
        rain=("precipitation_mm", "sum"),
    )
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(yearly.index, yearly["temp"], marker="o", color="#c1440e",
            linewidth=2, label="Avg mean temperature (°C)")
    for year, value in yearly["temp"].items():
        ax.annotate(f"{value:.1f}", (year, value),
                    textcoords="offset points", xytext=(0, 8), ha="center")
    ax.set_ylabel("Average temperature (°C)")
    ax.set_ylim(yearly["temp"].min() - 1, yearly["temp"].max() + 1)
    ax2 = ax.twinx()
    ax2.bar(yearly.index, yearly["rain"], color="#3a7ca5", alpha=0.35,
            width=0.5, label="Total rainfall (mm)")
    ax2.set_ylabel("Total rainfall (mm)")
    ax.set_title("Messina: yearly temperature and rainfall, 2020–2025")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    out = CHARTS_DIR / "yearly_temperature.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def main() -> int:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    df = load()
    for chart_fn in (chart_monthly_temperature, chart_monthly_rainfall,
                     chart_heat_days, chart_yearly_trend):
        out = chart_fn(df)
        print(f"Saved {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
