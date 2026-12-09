# Messina Weather in Data: Rain, Heat and Seasons (2020–2025)

**By Mahmud Hasan** — third-year BSc Data Analysis student, University of Messina

## The question

I live and study in Messina, Sicily. I wanted to answer a simple question
with real data: what does six years of daily weather in my city show about
seasons, rainfall, extreme heat and change from year to year?

## The data and method

I downloaded daily weather for Messina (1 January 2020 – 31 December 2025,
2,192 days) from the free Open-Meteo historical weather API: daily maximum,
minimum and mean temperature, rainfall, and maximum wind speed.

Using Python (requests and pandas), I cleaned the data — parsing dates,
checking types, duplicates and missing days — and loaded it into a SQLite
database. I then wrote nine SQL queries to answer questions about hot and
cold months, rainfall patterns, heat days, dry spells, wind and yearly
trends, and produced four charts with matplotlib. Every number below comes
directly from those query outputs, and the whole project can be re-run
from the included scripts.

## What I found

1. **A classic Mediterranean season pattern.** July is the hottest month
   (average 26.4 °C, daily highs averaging 31.0 °C) and January the coldest
   (average 11.5 °C). November is the rainiest month (110 mm on average,
   about 15 rainy days), while July is the driest (22 mm, 5 rainy days).
   Average yearly rainfall is about 772 mm.

2. **Extreme heat clustered in 2023–2024.** Messina recorded 39 days at or
   above 35 °C in six years: none in 2020, then 7 (2021), 5 (2022), 13
   (2023), 11 (2024) and 3 (2025). The single hottest day was 25 July 2023
   at 45.0 °C. 2024 was the warmest year overall (average 18.6 °C, against
   17.6 °C in 2020).

3. **A warmer second half of the period.** Average temperature rose from
   17.9 °C in 2020–2022 to 18.3 °C in 2023–2025, and summer averages rose
   from 25.0 °C to 25.7 °C. Six years is too short to prove a climate
   trend, but every comparison points the same way.

4. **Rain varies a lot year to year.** 2025 was the wettest year (914 mm),
   2022 the driest (645 mm). The wettest single day brought 49.2 mm on
   27 September 2025. At the other extreme, the longest dry spell lasted
   37 days (21 June – 27 July 2025).

5. **Spring is the windy season.** The windiest day reached 48.7 km/h on
   23 March 2025, and all 10 of the windiest days in the six years fall in
   March–May.

## Skills demonstrated

- **Python:** API data fetching (requests), data cleaning and validation
  (pandas), loading into SQLite (sqlite3), charting (matplotlib).
- **SQL:** aggregation and grouping, filtering, subqueries, `CASE`
  expressions for seasons, and window functions to find dry spells.
- **Working practice:** documented, reproducible scripts; honest reporting
  of limitations; plain-language results.

This is beginner-to-intermediate Python and SQL work, done honestly with
real data and no machine learning claims.

## Limitations

The data comes from weather reanalysis models (Open-Meteo), not a physical
station in Messina, so values are modelled estimates. Six years describes
recent weather, not long-term climate. Daily totals also hide within-day
detail such as hourly heat peaks.

## See the project

The full package includes the raw and cleaned datasets, the SQLite
database, all scripts, the SQL queries with their outputs, and the charts.
Reproduction commands are in the README.
