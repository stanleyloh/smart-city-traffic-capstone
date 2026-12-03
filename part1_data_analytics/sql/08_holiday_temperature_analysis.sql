
-- ============================================================
-- SMART CITY TRAFFIC ANALYTICS CAPSTONE
-- Part 1: Data Analytics
-- Task 1.3: Holiday Temperature Analysis
-- File: 08_holiday_temperature_analysis.sql
-- Date: 2026-12-03
-- Database: SQLite
-- Source Table: traffic_volume_hourly
-- ============================================================
--
-- OBJECTIVES
-- 1. Validate holiday dates and observation coverage.
-- 2. Assess holiday temperature data quality.
-- 3. Calculate temperature descriptive statistics.
-- 4. Analyse hourly temperature patterns.
-- 5. Compare year-on-year temperature changes.
-- 6. Analyse holiday traffic volumes.
-- 7. Assess temperature and traffic relationships.
-- 8. Consolidate analytical results.
--
-- PREREQUISITES
-- Complete SQL scripts 01 through 06.
-- Source table must contain 40,575 unique hourly observations.
--
-- EXECUTION NOTES
-- All queries are read-only.
-- Execute each query individually for result validation.
-- No database modifications or Write Changes are required.
--
-- The original SQL 87 was replaced by SQL 87A and SQL 87B
-- following an application performance issue.
--
-- ============================================================


-- ============================================================
-- SQL 83
-- Holiday Date and Observation Coverage Validation
-- ============================================================

WITH target_holidays (year, holiday, holiday_date) AS (
    VALUES
        (2015, 'New Years Day', '2015-01-01'),
        (2015, 'Labor Day',     '2015-09-07'),
        (2016, 'New Years Day', '2016-01-01'),
        (2016, 'Labor Day',     '2016-09-05'),
        (2017, 'New Years Day', '2017-01-01'),
        (2017, 'Labor Day',     '2017-09-04')
)
SELECT
    h.year,
    h.holiday,
    h.holiday_date,
    24 AS expected_hours,
    COUNT(t.date_time) AS observed_hours,
    24 - COUNT(t.date_time) AS missing_hours,
    ROUND(
        100.0 * COUNT(t.date_time) / 24,
        4
    ) AS completeness_pct,
    GROUP_CONCAT(DISTINCT t.holiday_corrected)
        AS recorded_holiday,
    CASE
        WHEN COUNT(t.date_time) = 0
            THEN 'No observations'
        WHEN COUNT(t.date_time) < 24
            THEN 'Incomplete coverage'
        ELSE 'Complete coverage'
    END AS coverage_status
FROM target_holidays h
LEFT JOIN traffic_volume_hourly t
    ON t.date_time >= h.holiday_date || ' 00:00:00'
    AND t.date_time < DATETIME(h.holiday_date, '+1 day')
GROUP BY
    h.year,
    h.holiday,
    h.holiday_date
ORDER BY
    h.year,
    h.holiday_date;

-- Expected results:
-- 6 rows, 9 columns.
-- Expected hours: 144.
-- Observed hours: 114.
-- Missing hours: 30.
-- New Year's Day 2015: 0 observed hours.
-- New Year's Day 2016: 18 observed hours.
-- New Year's Day 2017: recorded holiday classification 'None'.
-- All Labor Day dates: 24 observed hours.


-- ============================================================
-- SQL 84
-- Holiday Temperature Data Quality Assessment
-- ============================================================

WITH target_holidays (year, holiday, holiday_date) AS (
    VALUES
        (2015, 'New Years Day', '2015-01-01'),
        (2015, 'Labor Day',     '2015-09-07'),
        (2016, 'New Years Day', '2016-01-01'),
        (2016, 'Labor Day',     '2016-09-05'),
        (2017, 'New Years Day', '2017-01-01'),
        (2017, 'Labor Day',     '2017-09-04')
)
SELECT
    h.year,
    h.holiday,
    h.holiday_date,

    COUNT(t.date_time) AS observed_hours,

    COUNT(t.temp) AS available_temperature_hours,

    COUNT(t.date_time) - COUNT(t.temp)
        AS missing_temperature_hours,

    COUNT(t.temp_celsius)
        AS available_celsius_hours,

    COALESCE(SUM(t.temp_imputed), 0)
        AS imputed_temperature_hours,

    COALESCE(SUM(t.weather_data_anomaly), 0)
        AS flagged_weather_hours,

    COALESCE(SUM(t.traffic_volume_anomaly), 0)
        AS flagged_traffic_hours,

    ROUND(
        100.0 * COUNT(t.temp)
        / NULLIF(COUNT(t.date_time), 0),
        4
    ) AS temperature_completeness_pct,

    CASE
        WHEN COUNT(t.date_time) = 0
            THEN 'No observations'
        WHEN COUNT(t.temp) = 0
            THEN 'No temperature data'
        WHEN COUNT(t.temp) < COUNT(t.date_time)
            THEN 'Incomplete temperature data'
        ELSE 'Complete temperature data'
    END AS temperature_data_status

FROM target_holidays h
LEFT JOIN traffic_volume_hourly t
    ON t.date_time >= h.holiday_date || ' 00:00:00'
    AND t.date_time < DATETIME(h.holiday_date, '+1 day')

GROUP BY
    h.year,
    h.holiday,
    h.holiday_date

ORDER BY
    h.year,
    h.holiday_date;

-- Expected results:
-- 6 rows, 12 columns.
-- Available temperature observations: 114.
-- Missing temperatures within observed hours: 0.
-- Imputed temperatures: 0.
-- Flagged weather hours: 0.
-- Flagged traffic hours: 0.
-- Temperature completeness: 100% for observed dates.


-- ============================================================
-- SQL 85
-- Holiday Temperature Descriptive Statistics
-- ============================================================

WITH target_holidays (year, holiday, holiday_date) AS (
    VALUES
        (2015, 'New Years Day', '2015-01-01'),
        (2015, 'Labor Day',     '2015-09-07'),
        (2016, 'New Years Day', '2016-01-01'),
        (2016, 'Labor Day',     '2016-09-05'),
        (2017, 'New Years Day', '2017-01-01'),
        (2017, 'Labor Day',     '2017-09-04')
)
SELECT
    h.year,
    h.holiday,
    h.holiday_date,

    COUNT(t.temp) AS temperature_observations,

    ROUND(MIN(t.temp), 4)
        AS min_temperature_kelvin,

    ROUND(MAX(t.temp), 4)
        AS max_temperature_kelvin,

    ROUND(AVG(t.temp), 4)
        AS avg_temperature_kelvin,

    ROUND(MAX(t.temp) - MIN(t.temp), 4)
        AS temperature_range_kelvin,

    ROUND(MIN(t.temp) - 273.15, 4)
        AS min_temperature_celsius,

    ROUND(MAX(t.temp) - 273.15, 4)
        AS max_temperature_celsius,

    ROUND(AVG(t.temp) - 273.15, 4)
        AS avg_temperature_celsius,

    ROUND(MAX(t.temp) - MIN(t.temp), 4)
        AS temperature_range_celsius

FROM target_holidays h
LEFT JOIN traffic_volume_hourly t
    ON t.date_time >= h.holiday_date || ' 00:00:00'
    AND t.date_time < DATETIME(h.holiday_date, '+1 day')

GROUP BY
    h.year,
    h.holiday,
    h.holiday_date

ORDER BY
    h.year,
    h.holiday_date;

-- Expected results:
-- 6 rows, 12 columns.
-- Average temperatures in Celsius:
-- 2015 New Year's Day: NULL.
-- 2015 Labor Day: 22.1742.
-- 2016 New Year's Day: -6.0589.
-- 2016 Labor Day: 21.8558.
-- 2017 New Year's Day: -3.0625.
-- 2017 Labor Day: 18.1363.
-- Kelvin and Celsius ranges must be identical.


-- ============================================================
-- SQL 86
-- Holiday Hourly Temperature Pattern Analysis
-- ============================================================

WITH RECURSIVE target_holidays
    (year, holiday, holiday_date) AS (
    VALUES
        (2015, 'New Years Day', '2015-01-01'),
        (2015, 'Labor Day',     '2015-09-07'),
        (2016, 'New Years Day', '2016-01-01'),
        (2016, 'Labor Day',     '2016-09-05'),
        (2017, 'New Years Day', '2017-01-01'),
        (2017, 'Labor Day',     '2017-09-04')
),
hours (hour) AS (
    SELECT 0
    UNION ALL
    SELECT hour + 1
    FROM hours
    WHERE hour < 23
),
holiday_calendar AS (
    SELECT
        h.year,
        h.holiday,
        h.holiday_date,
        hr.hour,
        DATETIME(
            h.holiday_date,
            '+' || hr.hour || ' hours'
        ) AS expected_timestamp
    FROM target_holidays h
    CROSS JOIN hours hr
)
SELECT
    c.year,
    c.holiday,
    c.holiday_date,
    PRINTF('%02d:00', c.hour) AS hour,
    ROUND(t.temp, 4) AS temperature_kelvin,
    ROUND(t.temp - 273.15, 4) AS temperature_celsius,
    t.traffic_volume,
    CASE
        WHEN t.date_time IS NULL
            THEN 'Missing observation'
        WHEN t.temp IS NULL
            THEN 'Missing temperature'
        ELSE 'Available'
    END AS observation_status
FROM holiday_calendar c
LEFT JOIN traffic_volume_hourly t
    ON c.expected_timestamp = t.date_time
ORDER BY
    c.year,
    c.holiday_date,
    c.hour;

-- Expected results:
-- 144 rows, 8 columns.
-- Available observations: 114.
-- Missing observations: 30.
-- Missing temperatures within observed hours: 0.
-- New Year's Day 2015: all 24 hours missing.
-- New Year's Day 2016 missing hours:
-- 02:00, 11:00, 15:00, 17:00, 19:00, 22:00.


-- ============================================================
-- SQL 87A
-- Year-on-Year Holiday Temperature Comparison
-- ============================================================
--
-- Replacement for the conventional comparison component
-- of the original SQL 87.
-- Uses aggregation and a window function without a self-join.
--
-- ============================================================

WITH target_holidays (year, holiday, holiday_date) AS (
    VALUES
        (2015, 'New Years Day', '2015-01-01'),
        (2015, 'Labor Day',     '2015-09-07'),
        (2016, 'New Years Day', '2016-01-01'),
        (2016, 'Labor Day',     '2016-09-05'),
        (2017, 'New Years Day', '2017-01-01'),
        (2017, 'Labor Day',     '2017-09-04')
),
holiday_summary AS (
    SELECT
        h.year,
        h.holiday,
        h.holiday_date,
        COUNT(t.temp) AS observed_hours,
        AVG(t.temp) AS avg_temperature
    FROM target_holidays h
    LEFT JOIN traffic_volume_hourly t
        ON t.date_time >= h.holiday_date || ' 00:00:00'
        AND t.date_time < DATETIME(h.holiday_date, '+1 day')
    GROUP BY
        h.year,
        h.holiday,
        h.holiday_date
),
annual_comparison AS (
    SELECT
        *,
        LAG(avg_temperature) OVER (
            PARTITION BY holiday
            ORDER BY year
        ) AS previous_year_temperature
    FROM holiday_summary
)
SELECT
    year,
    holiday,
    holiday_date,
    observed_hours,

    ROUND(avg_temperature - 273.15, 4)
        AS avg_temperature_celsius,

    ROUND(previous_year_temperature - 273.15, 4)
        AS previous_year_avg_celsius,

    ROUND(
        avg_temperature - previous_year_temperature,
        4
    ) AS yoy_temperature_change

FROM annual_comparison
ORDER BY year, holiday_date;

-- Expected results:
-- 6 rows, 7 columns.
-- 2016 Labor Day YoY change: -0.3183 Celsius.
-- 2017 New Year's Day YoY change: +2.9964 Celsius.
-- 2017 Labor Day YoY change: -3.7196 Celsius.
-- Comparisons without preceding observations: NULL.


-- ============================================================
-- SQL 87B
-- New Year's Day Matched-Hour Temperature Comparison
-- ============================================================
--
-- Replacement for the matched-hour comparison component
-- of the original SQL 87.
-- Uses conditional aggregation instead of a self-join.
--
-- ============================================================

WITH hourly_comparison AS (
    SELECT
        STRFTIME('%H', date_time) AS hour,

        MAX(
            CASE
                WHEN DATE(date_time) = '2016-01-01'
                THEN temp
            END
        ) AS temp_2016,

        MAX(
            CASE
                WHEN DATE(date_time) = '2017-01-01'
                THEN temp
            END
        ) AS temp_2017

    FROM traffic_volume_hourly

    WHERE DATE(date_time) IN (
        '2016-01-01',
        '2017-01-01'
    )

    GROUP BY STRFTIME('%H', date_time)
)
SELECT
    'New Years Day' AS holiday,

    2016 AS previous_year,

    2017 AS current_year,

    COUNT(*) AS matched_hours,

    ROUND(AVG(temp_2016) - 273.15, 4)
        AS previous_matched_avg_celsius,

    ROUND(AVG(temp_2017) - 273.15, 4)
        AS current_matched_avg_celsius,

    ROUND(AVG(temp_2017 - temp_2016), 4)
        AS matched_yoy_temperature_change,

    ROUND(MIN(temp_2017 - temp_2016), 4)
        AS min_hourly_temperature_change,

    ROUND(MAX(temp_2017 - temp_2016), 4)
        AS max_hourly_temperature_change,

    SUM(
        CASE WHEN temp_2017 > temp_2016
            THEN 1 ELSE 0
        END
    ) AS warmer_hours,

    SUM(
        CASE WHEN temp_2017 < temp_2016
            THEN 1 ELSE 0
        END
    ) AS cooler_hours

FROM hourly_comparison

WHERE temp_2016 IS NOT NULL
    AND temp_2017 IS NOT NULL;

-- Expected results:
-- 1 row, 11 columns.
-- Matched hours: 18.
-- Previous matched average: -6.0589 Celsius.
-- Current matched average: -3.2467 Celsius.
-- Matched temperature change: +2.8122 Celsius.
-- Minimum hourly change: -0.34 Celsius.
-- Maximum hourly change: +5.04 Celsius.
-- Warmer hours: 15.
-- Cooler hours: 3.


-- ============================================================
-- SQL 88
-- Holiday Traffic Volume Analysis
-- ============================================================

WITH target_holidays (year, holiday, holiday_date) AS (
    VALUES
        (2015, 'New Years Day', '2015-01-01'),
        (2015, 'Labor Day',     '2015-09-07'),
        (2016, 'New Years Day', '2016-01-01'),
        (2016, 'Labor Day',     '2016-09-05'),
        (2017, 'New Years Day', '2017-01-01'),
        (2017, 'Labor Day',     '2017-09-04')
)
SELECT
    h.year,
    h.holiday,
    h.holiday_date,

    COUNT(t.date_time) AS observed_hours,

    ROUND(
        100.0 * COUNT(t.date_time) / 24,
        4
    ) AS completeness_pct,

    SUM(t.traffic_volume)
        AS total_traffic_volume,

    ROUND(AVG(t.traffic_volume), 4)
        AS avg_hourly_traffic,

    MIN(t.traffic_volume)
        AS min_hourly_traffic,

    MAX(t.traffic_volume)
        AS max_hourly_traffic,

    MAX(t.traffic_volume) - MIN(t.traffic_volume)
        AS hourly_traffic_range,

    ROUND(AVG(t.temp) - 273.15, 4)
        AS avg_temperature_celsius,

    COALESCE(SUM(t.traffic_volume_anomaly), 0)
        AS flagged_traffic_hours

FROM target_holidays h
LEFT JOIN traffic_volume_hourly t
    ON t.date_time >= h.holiday_date || ' 00:00:00'
    AND t.date_time < DATETIME(h.holiday_date, '+1 day')

GROUP BY
    h.year,
    h.holiday,
    h.holiday_date

ORDER BY
    h.year,
    h.holiday_date;

-- Expected results:
-- 6 rows, 12 columns.
-- Total observed traffic:
-- 2015 New Year's Day: NULL.
-- 2015 Labor Day: 58,327.
-- 2016 New Year's Day: 32,976.
-- 2016 Labor Day: 51,637.
-- 2017 New Year's Day: 51,063.
-- 2017 Labor Day: 57,484.
-- Combined observed traffic: 251,487.
-- Flagged traffic hours: 0.


-- ============================================================
-- SQL 89
-- Matched-Hour Temperature and Traffic Relationship
-- ============================================================

WITH holiday_hourly AS (
    SELECT
        CASE
            WHEN STRFTIME('%m', date_time) = '01'
                THEN 'New Years Day'
            ELSE 'Labor Day'
        END AS holiday,

        STRFTIME('%H', date_time) AS hour,

        MAX(CASE
            WHEN STRFTIME('%Y', date_time) = '2015'
            THEN temp
        END) AS temp_2015,

        MAX(CASE
            WHEN STRFTIME('%Y', date_time) = '2016'
            THEN temp
        END) AS temp_2016,

        MAX(CASE
            WHEN STRFTIME('%Y', date_time) = '2017'
            THEN temp
        END) AS temp_2017,

        MAX(CASE
            WHEN STRFTIME('%Y', date_time) = '2015'
            THEN traffic_volume
        END) AS traffic_2015,

        MAX(CASE
            WHEN STRFTIME('%Y', date_time) = '2016'
            THEN traffic_volume
        END) AS traffic_2016,

        MAX(CASE
            WHEN STRFTIME('%Y', date_time) = '2017'
            THEN traffic_volume
        END) AS traffic_2017

    FROM traffic_volume_hourly

    WHERE DATE(date_time) IN (
        '2015-01-01',
        '2015-09-07',
        '2016-01-01',
        '2016-09-05',
        '2017-01-01',
        '2017-09-04'
    )

    GROUP BY holiday, hour
),
comparison_pairs AS (
    SELECT
        holiday,
        '2015-2016' AS comparison_period,
        temp_2015 AS previous_temp,
        temp_2016 AS current_temp,
        traffic_2015 AS previous_traffic,
        traffic_2016 AS current_traffic
    FROM holiday_hourly

    UNION ALL

    SELECT
        holiday,
        '2016-2017',
        temp_2016,
        temp_2017,
        traffic_2016,
        traffic_2017
    FROM holiday_hourly
),
matched_summary AS (
    SELECT
        holiday,
        comparison_period,

        COUNT(*) AS matched_hours,

        AVG(previous_temp) - 273.15
            AS previous_avg_temp,

        AVG(current_temp) - 273.15
            AS current_avg_temp,

        AVG(current_temp - previous_temp)
            AS temperature_change,

        AVG(previous_traffic)
            AS previous_avg_traffic,

        AVG(current_traffic)
            AS current_avg_traffic,

        AVG(current_traffic - previous_traffic)
            AS traffic_change

    FROM comparison_pairs

    WHERE previous_temp IS NOT NULL
        AND current_temp IS NOT NULL
        AND previous_traffic IS NOT NULL
        AND current_traffic IS NOT NULL

    GROUP BY holiday, comparison_period
)
SELECT
    holiday,
    comparison_period,
    matched_hours,

    ROUND(previous_avg_temp, 4)
        AS previous_avg_temp_celsius,

    ROUND(current_avg_temp, 4)
        AS current_avg_temp_celsius,

    ROUND(temperature_change, 4)
        AS temperature_change_celsius,

    ROUND(previous_avg_traffic, 4)
        AS previous_avg_hourly_traffic,

    ROUND(current_avg_traffic, 4)
        AS current_avg_hourly_traffic,

    ROUND(traffic_change, 4)
        AS hourly_traffic_change,

    ROUND(
        100.0 * traffic_change
        / NULLIF(previous_avg_traffic, 0),
        4
    ) AS traffic_change_pct,

    CASE
        WHEN temperature_change = 0
            OR traffic_change = 0
            THEN 'No directional change'
        WHEN temperature_change * traffic_change > 0
            THEN 'Same direction'
        ELSE 'Opposite direction'
    END AS relationship_direction

FROM matched_summary

ORDER BY
    CASE
        WHEN holiday = 'New Years Day' THEN 1
        ELSE 2
    END,
    comparison_period;

-- Expected results:
-- 3 rows, 11 columns.
--
-- New Year's Day 2016-2017:
-- Matched hours: 18.
-- Temperature change: +2.8122 Celsius.
-- Average hourly traffic change: +156.
-- Traffic percentage change: +8.5153%.
-- Relationship: Same direction.
--
-- Labor Day 2015-2016:
-- Matched hours: 24.
-- Temperature change: -0.3183 Celsius.
-- Average hourly traffic change: -278.75.
-- Traffic percentage change: -11.4698%.
-- Relationship: Same direction.
--
-- Labor Day 2016-2017:
-- Matched hours: 24.
-- Temperature change: -3.7196 Celsius.
-- Average hourly traffic change: +243.625.
-- Traffic percentage change: +11.3233%.
-- Relationship: Opposite direction.


-- ============================================================
-- SQL 90
-- Consolidated Holiday Temperature and Traffic Analysis
-- ============================================================

WITH target_holidays (year, holiday, holiday_date) AS (
    VALUES
        (2015, 'New Years Day', '2015-01-01'),
        (2015, 'Labor Day',     '2015-09-07'),
        (2016, 'New Years Day', '2016-01-01'),
        (2016, 'Labor Day',     '2016-09-05'),
        (2017, 'New Years Day', '2017-01-01'),
        (2017, 'Labor Day',     '2017-09-04')
)
SELECT
    h.year,
    h.holiday,
    h.holiday_date,

    24 AS expected_hours,

    COUNT(t.date_time) AS observed_hours,

    24 - COUNT(t.date_time) AS missing_hours,

    ROUND(
        100.0 * COUNT(t.date_time) / 24,
        4
    ) AS coverage_pct,

    COUNT(t.temp) AS temperature_observations,

    ROUND(MIN(t.temp) - 273.15, 4)
        AS min_temperature_celsius,

    ROUND(MAX(t.temp) - 273.15, 4)
        AS max_temperature_celsius,

    ROUND(AVG(t.temp) - 273.15, 4)
        AS avg_temperature_celsius,

    ROUND(MAX(t.temp) - MIN(t.temp), 4)
        AS temperature_range_celsius,

    SUM(t.traffic_volume)
        AS total_traffic_volume,

    ROUND(AVG(t.traffic_volume), 4)
        AS avg_hourly_traffic,

    COALESCE(SUM(t.temp_imputed), 0)
        AS imputed_temperature_hours,

    COALESCE(SUM(t.weather_data_anomaly), 0)
        AS flagged_weather_hours,

    COALESCE(SUM(t.traffic_volume_anomaly), 0)
        AS flagged_traffic_hours,

    GROUP_CONCAT(DISTINCT t.holiday_corrected)
        AS recorded_holiday,

    CASE
        WHEN COUNT(t.date_time) = 0
            THEN 'No observations'
        WHEN COUNT(t.date_time) < 24
            THEN 'Incomplete coverage'
        ELSE 'Complete coverage'
    END AS coverage_status

FROM target_holidays h
LEFT JOIN traffic_volume_hourly t
    ON t.date_time >= h.holiday_date || ' 00:00:00'
    AND t.date_time < DATETIME(h.holiday_date, '+1 day')

GROUP BY
    h.year,
    h.holiday,
    h.holiday_date

ORDER BY
    h.year,
    h.holiday_date;

-- Expected results:
-- 6 rows, 19 columns.
-- Expected calendar hours: 144.
-- Observed hours: 114.
-- Missing hours: 30.
-- Overall temporal completeness: 79.1667%.
-- Temperature observations: 114.
-- Total observed traffic volume: 251,487.
-- Imputed temperature hours: 0.
-- Flagged weather hours: 0.
-- Flagged traffic hours: 0.


-- ============================================================
-- END OF SCRIPT
-- ============================================================
--
-- ANALYTICAL SUMMARY
--
-- New Year's Day 2015:
-- No observations available.
--
-- New Year's Day 2016-2017:
-- Matched-hour temperature increased by 2.8122 Celsius.
-- Average hourly traffic increased by 8.5153%.
--
-- Labor Day 2015-2016:
-- Temperature decreased by 0.3183 Celsius.
-- Average hourly traffic decreased by 11.4698%.
--
-- Labor Day 2016-2017:
-- Temperature decreased by 3.7196 Celsius.
-- Average hourly traffic increased by 11.3233%.
--
-- CONCLUSION
-- Temperature and traffic changes exhibit inconsistent
-- directional relationships. Temperature alone is
-- insufficient to explain observed traffic changes.
--
-- LIMITATIONS
-- Missing temporal observations.
-- Limited number of holiday dates.
-- Holiday classification inconsistency.
-- Unverified temperature variations.
-- Potential confounding variables.
-- Descriptive analysis does not establish causation.
--
-- ============================================================
-- REPRODUCIBILITY STATUS
-- ============================================================
-- Analytical execution on original database: PASS.
-- Independent reproducibility verification: PASS.
-- Test database: traffic_reproducibility_test.db
-- Analytical queries reproduced: 9/9.
-- Failed analytical queries: 0.
-- Identified result discrepancies: 0.
-- Database integrity verification: PASS.
-- Verification completed: 2026-12-03.
--
-- Verification was based on analytical output comparison.
-- Automated cell-by-cell database comparison was not performed.
-- ============================================================