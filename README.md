# Messina Weather in Data: Rain, Heat and Seasons (2020–2025)

A small, reproducible data analysis project by **Mahmud Hasan**, third-year
BSc Data Analysis student at the University of Messina. The project uses
real daily weather data for Messina, Sicily, and answers simple questions
about temperature, rainfall, heat and wind using Python and SQL.

## The question

What does six years of daily weather in Messina (2020–2025) show about
seasons, rainfall, extreme heat and year-to-year change?

## Data source

- **Source:** [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
  (`archive-api.open-meteo.com`), free public data based on reanalysis
  weather models.
- **Location:** Messina, Italy (latitude 38.1938, longitude 15.5540).
- **Period:** 1 January 2020 to 31 December 2025 — 2,192 daily records.
- **Daily variables:** maximum, minimum and mean temperature (°C),
  precipitation total (mm), maximum wind speed (km/h).

## Method

1. **Fetch** — `fetch_data.py` downloads the daily data from the
   Open-Meteo archive API with `requests` and saves `data/messina_weather_raw.csv`.
2. **Clean and load** — `clean_and_load.py` (pandas) parses dates, converts
   columns to numeric types, removes duplicate dates, checks calendar
   completeness, flags implausible values, and adds derived columns
   (`year`, `month`, `temp_range_c`, `is_rainy`, `is_hot_day`). In this
   dataset the API returned complete data: 0 missing values, 0 duplicate
   dates and 0 missing calendar days, so no values needed filling.
   The cleaned data is saved to `data/messina_weather_clean.csv` and loaded
   into a SQLite database (`data/messina_weather.db`, table `daily_weather`).
3. **Analyse** — `analysis.sql` contains 9 documented SQL queries
   (aggregation, `GROUP BY`, filtering, subqueries, `CASE` expressions and
   window functions). Full output is in `results/analysis_output.txt`.
4. **Visualise** — `make_charts.py` (matplotlib) produces four charts in `charts/`.

## How to reproduce

```bash
pip install requests pandas matplotlib
python3 fetch_data.py        # downloads data/messina_weather_raw.csv
python3 clean_and_load.py    # writes cleaned CSV + SQLite database
sqlite3 data/messina_weather.db < analysis.sql
python3 make_charts.py       # writes the four charts in charts/
```

## Key findings (from the query outputs)

- **July is the hottest month** (average mean temperature 26.41 °C, average
  daily maximum 31.03 °C); **January is the coldest** (11.54 °C average,
  average daily minimum 8.49 °C).
- **November is the rainiest month** (110.2 mm on average, 15.3 rainy days),
  followed by March (98.2 mm). July is the driest (22.3 mm, 5.0 rainy days).
  Average annual rainfall across the period is 771.6 mm.
- **Extreme heat is concentrated in 2023–2024.** Days reaching at least
  35 °C: 0 in 2020, 7 in 2021, 5 in 2022, **13 in 2023**, 11 in 2024 and
  3 in 2025 (39 in total). The hottest single day was **25 July 2023 at
  45.0 °C**.
- **2024 was the warmest year** (average mean temperature 18.64 °C);
  2020 was the coolest (17.59 °C). Comparing halves of the period,
  2023–2025 averaged 18.29 °C against 17.90 °C in 2020–2022, and summers
  warmed from 25.02 °C to 25.70 °C on average. Six years is too short to
  claim a climate trend, but the direction is consistently warmer.
- **2025 was the wettest year** (913.9 mm, 130 rainy days); 2022 was the
  driest (644.6 mm, 109 rainy days). The wettest single day was
  27 September 2025 with 49.2 mm of rain.
- **The longest dry spell lasted 37 days** (21 June – 27 July 2025, under
  1 mm of rain per day). Long dry spells cluster in May–August.
- **Autumn is the wettest season** (39.9% of days rainy, 2.75 mm/day on
  average); summer is the driest (19.7% rainy days, 0.94 mm/day) and
  averages 25.36 °C.
- **The windiest days occur in spring:** the strongest gust day was
  23 March 2025 (48.7 km/h), and all 10 of the windiest days fall in
  March–May.

## Project structure

```
data-project-messina-weather/
├── README.md                  this file
├── writeup.md                 short plain-language results summary
├── fetch_data.py              download data from Open-Meteo
├── clean_and_load.py          clean data, build SQLite database
├── analysis.sql               9 documented SQL queries
├── make_charts.py             build the four charts
├── data/
│   ├── messina_weather_raw.csv
│   ├── messina_weather_clean.csv
│   └── messina_weather_db.zip   (SQLite database, zipped; also rebuilt by clean_and_load.py)
├── charts/
│   ├── monthly_temperature.png
│   ├── monthly_rainfall.png
│   ├── heat_days_per_year.png
│   └── yearly_temperature.png
└── results/
    └── analysis_output.txt    full SQL query output
```

## Database schema (`daily_weather`)

| Column | Type | Description |
|---|---|---|
| `date` | TEXT | ISO date (YYYY-MM-DD), primary key |
| `temp_max_c` | REAL | Daily maximum temperature (°C) |
| `temp_min_c` | REAL | Daily minimum temperature (°C) |
| `temp_mean_c` | REAL | Daily mean temperature (°C) |
| `precipitation_mm` | REAL | Daily precipitation total (mm) |
| `wind_max_kmh` | REAL | Daily maximum wind speed (km/h) |
| `year`, `month` | INTEGER | Calendar year and month |
| `month_name` | TEXT | Month name |
| `temp_range_c` | REAL | `temp_max_c - temp_min_c` |
| `is_rainy` | INTEGER | 1 if precipitation ≥ 1 mm |
| `is_hot_day` | INTEGER | 1 if maximum temperature ≥ 35 °C |

## Limitations

- Open-Meteo archive data comes from weather reanalysis models, not a
  physical weather station in Messina, so values are modelled estimates
  for the grid point nearest the city.
- Six years is a short window: year-to-year differences are descriptive,
  not evidence of a long-term climate trend.
- Daily aggregates hide within-day variation (for example, hourly heat
  peaks or short intense rain bursts).

## Skills demonstrated

Python (requests, pandas, matplotlib, sqlite3) and SQL (aggregation,
grouping, filtering, subqueries, `CASE`, window functions), plus data
cleaning, documented reproducible workflow, and plain-language reporting.
