-- =====================================================================
-- analysis.sql
-- Messina Weather in Data: Rain, Heat and Seasons (2020-2025)
--
-- Database: data/messina_weather.db, table daily_weather
-- Run with:  sqlite3 data/messina_weather.db < analysis.sql
-- Each query is documented with the question it answers.
-- =====================================================================

-- ---------------------------------------------------------------------
-- Q1. Hottest and coldest months (average daily mean temperature,
--     averaged across 2020-2025). Shows Messina's seasonal temperature
--     profile: which month is warmest, which is coldest.
-- ---------------------------------------------------------------------
SELECT
    month,
    month_name,
    ROUND(AVG(temp_mean_c), 2) AS avg_temp_mean_c,
    ROUND(AVG(temp_max_c), 2)  AS avg_temp_max_c,
    ROUND(AVG(temp_min_c), 2)  AS avg_temp_min_c
FROM daily_weather
GROUP BY month, month_name
ORDER BY month;

-- ---------------------------------------------------------------------
-- Q2. Rainiest months (average monthly precipitation total across
--     2020-2025, plus average number of rainy days per month).
--     Shows when Messina's wet season falls.
-- ---------------------------------------------------------------------
SELECT
    month,
    month_name,
    ROUND(AVG(monthly_rain), 1) AS avg_monthly_rain_mm,
    ROUND(AVG(rainy_days), 1)   AS avg_rainy_days
FROM (
    SELECT year, month, month_name,
           SUM(precipitation_mm) AS monthly_rain,
           SUM(is_rainy)         AS rainy_days
    FROM daily_weather
    GROUP BY year, month, month_name
)
GROUP BY month, month_name
ORDER BY month;

-- ---------------------------------------------------------------------
-- Q3. The 10 wettest single days in the whole period.
-- ---------------------------------------------------------------------
SELECT date, precipitation_mm, temp_mean_c, wind_max_kmh
FROM daily_weather
ORDER BY precipitation_mm DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- Q4. Heat trend: number of days per year with maximum temperature
--     at or above 35 °C, plus the year's hottest day.
-- ---------------------------------------------------------------------
SELECT
    year,
    SUM(is_hot_day)          AS days_at_or_above_35c,
    ROUND(MAX(temp_max_c), 1) AS hottest_day_c,
    ROUND(AVG(temp_mean_c), 2) AS avg_temp_mean_c
FROM daily_weather
GROUP BY year
ORDER BY year;

-- ---------------------------------------------------------------------
-- Q5. Year-by-year comparison: average temperature, total rainfall,
--     rainy days and average wind for each year 2020-2025.
-- ---------------------------------------------------------------------
SELECT
    year,
    ROUND(AVG(temp_mean_c), 2)   AS avg_temp_mean_c,
    ROUND(SUM(precipitation_mm), 1) AS total_rain_mm,
    SUM(is_rainy)                AS rainy_days,
    ROUND(AVG(wind_max_kmh), 1)  AS avg_wind_max_kmh
FROM daily_weather
GROUP BY year
ORDER BY year;

-- ---------------------------------------------------------------------
-- Q6. Seasonal patterns: average temperature and rainfall by
--     meteorological season (Winter Dec-Feb, Spring Mar-May,
--     Summer Jun-Aug, Autumn Sep-Nov).
-- ---------------------------------------------------------------------
SELECT
    CASE
        WHEN month IN (12, 1, 2) THEN 'Winter'
        WHEN month IN (3, 4, 5)  THEN 'Spring'
        WHEN month IN (6, 7, 8)  THEN 'Summer'
        ELSE 'Autumn'
    END AS season,
    ROUND(AVG(temp_mean_c), 2)      AS avg_temp_mean_c,
    ROUND(AVG(precipitation_mm), 2) AS avg_daily_rain_mm,
    ROUND(100.0 * AVG(is_rainy), 1) AS pct_rainy_days
FROM daily_weather
GROUP BY season
ORDER BY CASE season
    WHEN 'Winter' THEN 1 WHEN 'Spring' THEN 2
    WHEN 'Summer' THEN 3 ELSE 4 END;

-- ---------------------------------------------------------------------
-- Q7. The 10 windiest days in the period.
-- ---------------------------------------------------------------------
SELECT date, wind_max_kmh, temp_mean_c, precipitation_mm
FROM daily_weather
ORDER BY wind_max_kmh DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- Q8. Dry spells: the longest runs of consecutive days with less
--     than 1 mm of rain. Uses a gaps-and-islands approach: each dry
--     day is grouped by (row number - count of rainy days so far).
-- ---------------------------------------------------------------------
WITH ordered AS (
    SELECT
        date,
        is_rainy,
        ROW_NUMBER() OVER (ORDER BY date) AS rn
    FROM daily_weather
),
dry AS (
    SELECT
        date,
        rn,
        ROW_NUMBER() OVER (ORDER BY date) AS dry_rn
    FROM ordered
    WHERE is_rainy = 0
),
dry_groups AS (
    -- rn - dry_rn stays constant across consecutive dry days
    SELECT date, rn - dry_rn AS grp
    FROM dry
)
SELECT
    MIN(date) AS spell_start,
    MAX(date) AS spell_end,
    COUNT(*)  AS dry_days
FROM dry_groups
GROUP BY grp
ORDER BY dry_days DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- Q9. Temperature trend check: average mean temperature in the
--     first half of the period (2020-2022) vs the second half
--     (2023-2025), overall and for summer months only.
-- ---------------------------------------------------------------------
SELECT
    CASE WHEN year <= 2022 THEN '2020-2022' ELSE '2023-2025' END AS period,
    ROUND(AVG(temp_mean_c), 2) AS avg_temp_mean_c_all_year,
    ROUND(AVG(CASE WHEN month IN (6, 7, 8) THEN temp_mean_c END), 2)
        AS avg_temp_mean_c_summer
FROM daily_weather
GROUP BY period
ORDER BY period;
