
-- ============================================================
-- SMART CITY TRAFFIC ANALYTICS CAPSTONE PROJECT
-- Part 1: Data Analytics
-- Task 1.2: Annual Traffic Volume Analysis (2012-2017)
--
-- File: 07_annual_traffic_analysis.sql
-- Date: 2026-11-30
-- Database: SQLite
-- Analytical table: traffic_volume_hourly
-- SQL References: SQL 74-82
--
-- Prerequisites:
--   01_data_validation.sql
--   02_data_cleaning.sql
--   03_hourly_consolidation.sql
--   04_temporal_completeness.sql
--   05_missing_value_treatment.sql
--   06_final_data_validation.sql
--
-- Objectives:
--   1. Calculate observed annual traffic volumes.
--   2. Calculate year-on-year traffic volume changes.
--   3. Assess annual temporal completeness.
--   4. Calculate average hourly traffic volumes.
--   5. Evaluate sensitivity to flagged traffic anomalies.
--   6. Consolidate annual analytical results.
--
-- Methodological considerations:
--   - One record per observed hourly timestamp.
--   - Analysis restricted to 2012-2017.
--   - Missing hourly observations are not imputed.
--   - Flagged traffic observations retained in primary analysis.
--   - Annual totals represent observed traffic volumes.
--   - Temporal coverage differs across calendar years.
--   - All queries are read-only.
--
-- Supporting documentation:
--   docs/01_data_quality_assessment.md
--   docs/02_annual_traffic_analysis.md
-- ============================================================


-- ============================================================
-- SQL 74
-- Analytical Dataset Readiness Validation
-- ============================================================

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT date_time) AS unique_timestamps,
    COUNT(*) - COUNT(traffic_volume) AS missing_traffic_volume,
    SUM(traffic_volume_anomaly) AS traffic_anomaly_records,
    SUM(weather_data_anomaly) AS weather_anomaly_records,
    SUM(temp_imputed) AS imputed_temperature_records,
    MIN(date_time) AS earliest_timestamp,
    MAX(date_time) AS latest_timestamp
FROM traffic_volume_hourly;

-- Expected results:
-- Total records:                  40575
-- Unique timestamps:              40575
-- Missing traffic volume:          0
-- Traffic anomaly records:         46
-- Weather anomaly records:         78
-- Imputed temperature records:     10
-- Earliest timestamp:              2012-10-02 09:00:00
-- Latest timestamp:                2018-09-30 23:00:00


-- ============================================================
-- SQL 75
-- Calculate Total Observed Annual Traffic Volume
-- ============================================================

SELECT
    STRFTIME('%Y', date_time) AS year,
    COUNT(*) AS observed_hours,
    SUM(traffic_volume) AS total_traffic_volume
FROM traffic_volume_hourly
WHERE date_time >= '2012-01-01 00:00:00'
  AND date_time < '2018-01-01 00:00:00'
GROUP BY STRFTIME('%Y', date_time)
ORDER BY year;

-- Expected results:
-- Year    Observed Hours    Total Traffic Volume
-- 2012    2103              6785754
-- 2013    7294              24139878
-- 2014    4501              14718915
-- 2015    3593              11706145
-- 2016    7838              25032183
-- 2017    8713              29420221
--
-- Total observed hours:     34042
-- Total traffic volume:     111803096


-- ============================================================
-- SQL 76
-- Annual Traffic Volume Aggregation Reconciliation
-- ============================================================

WITH annual_traffic AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        COUNT(*) AS observed_hours,
        SUM(traffic_volume) AS total_traffic_volume
    FROM traffic_volume_hourly
    WHERE date_time >= '2012-01-01 00:00:00'
      AND date_time < '2018-01-01 00:00:00'
    GROUP BY STRFTIME('%Y', date_time)
),
annual_summary AS (
    SELECT
        COUNT(*) AS total_years,
        SUM(observed_hours) AS aggregated_hours,
        SUM(total_traffic_volume) AS aggregated_traffic
    FROM annual_traffic
),
source_summary AS (
    SELECT
        COUNT(*) AS source_hours,
        SUM(traffic_volume) AS source_traffic
    FROM traffic_volume_hourly
    WHERE date_time >= '2012-01-01 00:00:00'
      AND date_time < '2018-01-01 00:00:00'
)
SELECT
    total_years,
    aggregated_hours,
    source_hours,
    aggregated_hours - source_hours AS hour_difference,
    aggregated_traffic,
    source_traffic,
    aggregated_traffic - source_traffic AS traffic_difference,
    CASE
        WHEN total_years = 6
         AND aggregated_hours = source_hours
         AND aggregated_traffic = source_traffic
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status
FROM annual_summary
CROSS JOIN source_summary;

-- Expected results:
-- Total years:              6
-- Aggregated hours:         34042
-- Source hours:             34042
-- Hour difference:          0
-- Aggregated traffic:       111803096
-- Source traffic:           111803096
-- Traffic difference:       0
-- Validation status:        PASS


-- ============================================================
-- SQL 77
-- Calculate Year-on-Year Absolute Traffic Volume Changes
-- ============================================================

WITH annual_traffic AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        COUNT(*) AS observed_hours,
        SUM(traffic_volume) AS total_traffic_volume
    FROM traffic_volume_hourly
    WHERE date_time >= '2012-01-01 00:00:00'
      AND date_time < '2018-01-01 00:00:00'
    GROUP BY STRFTIME('%Y', date_time)
),
annual_comparison AS (
    SELECT
        year,
        observed_hours,
        total_traffic_volume,
        LAG(total_traffic_volume) OVER (
            ORDER BY year
        ) AS previous_year_traffic
    FROM annual_traffic
)
SELECT
    year,
    observed_hours,
    total_traffic_volume,
    previous_year_traffic,
    total_traffic_volume - previous_year_traffic
        AS yoy_absolute_change
FROM annual_comparison
ORDER BY year;

-- Expected year-on-year absolute changes:
-- 2012    NULL
-- 2013    17354124
-- 2014    -9420963
-- 2015    -3012770
-- 2016    13326038
-- 2017    4388038


-- ============================================================
-- SQL 78
-- Calculate Year-on-Year Percentage Traffic Volume Changes
-- ============================================================

WITH annual_traffic AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        COUNT(*) AS observed_hours,
        SUM(traffic_volume) AS total_traffic_volume
    FROM traffic_volume_hourly
    WHERE date_time >= '2012-01-01 00:00:00'
      AND date_time < '2018-01-01 00:00:00'
    GROUP BY STRFTIME('%Y', date_time)
),
annual_comparison AS (
    SELECT
        year,
        observed_hours,
        total_traffic_volume,
        LAG(total_traffic_volume) OVER (
            ORDER BY year
        ) AS previous_year_traffic
    FROM annual_traffic
)
SELECT
    year,
    observed_hours,
    total_traffic_volume,
    previous_year_traffic,
    total_traffic_volume - previous_year_traffic
        AS yoy_absolute_change,
    ROUND(
        100.0 * (total_traffic_volume - previous_year_traffic)
        / NULLIF(previous_year_traffic, 0),
        4
    ) AS yoy_percentage_change
FROM annual_comparison
ORDER BY year;

-- Expected year-on-year percentage changes:
-- 2012    NULL
-- 2013    255.7435
-- 2014    -39.0266
-- 2015    -20.4687
-- 2016    113.8380
-- 2017    17.5296
--
-- Interpretation:
-- Changes represent observed annual traffic volumes.
-- Differences in temporal coverage must be considered.


-- ============================================================
-- SQL 79
-- Annual Temporal Completeness Assessment
-- ============================================================

WITH RECURSIVE hourly_calendar(date_time) AS (
    SELECT MIN(date_time)
    FROM traffic_volume_hourly

    UNION ALL

    SELECT DATETIME(date_time, '+1 hour')
    FROM hourly_calendar
    WHERE date_time < '2017-12-31 23:00:00'
),
annual_expected AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        COUNT(*) AS expected_dataset_hours
    FROM hourly_calendar
    GROUP BY STRFTIME('%Y', date_time)
),
annual_traffic AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        COUNT(*) AS observed_hours,
        SUM(traffic_volume) AS total_traffic_volume
    FROM traffic_volume_hourly
    WHERE date_time >= '2012-01-01 00:00:00'
      AND date_time < '2018-01-01 00:00:00'
    GROUP BY STRFTIME('%Y', date_time)
),
annual_coverage AS (
    SELECT
        a.year,
        a.total_traffic_volume,
        a.observed_hours,
        e.expected_dataset_hours,
        CAST(
            ROUND(
                (
                    JULIANDAY(a.year || '-01-01', '+1 year')
                    - JULIANDAY(a.year || '-01-01')
                ) * 24
            ) AS INTEGER
        ) AS expected_calendar_hours
    FROM annual_traffic a
    JOIN annual_expected e
        ON a.year = e.year
)
SELECT
    year,
    total_traffic_volume,
    observed_hours,
    expected_dataset_hours,
    expected_dataset_hours - observed_hours
        AS missing_dataset_hours,
    ROUND(
        100.0 * observed_hours / expected_dataset_hours,
        4
    ) AS dataset_completeness_pct,
    expected_calendar_hours,
    expected_calendar_hours - observed_hours
        AS unobserved_calendar_hours,
    ROUND(
        100.0 * observed_hours / expected_calendar_hours,
        4
    ) AS calendar_completeness_pct
FROM annual_coverage
ORDER BY year;

-- Expected results:
--
-- Year    Dataset Completeness    Calendar Completeness
-- 2012    96.6897                 23.9413
-- 2013    83.2648                 83.2648
-- 2014    51.3813                 51.3813
-- 2015    41.0160                 41.0160
-- 2016    89.2304                 89.2304
-- 2017    99.4635                 99.4635
--
-- Total expected dataset hours:      45999
-- Total observed hours:              34042
-- Total missing dataset hours:       11957
--
-- Total expected calendar hours:     52608
-- Total unobserved calendar hours:    18566
--
-- Methodological assumptions:
-- Leap years are accounted for.
-- No daylight-saving adjustments are applied.
-- 2012 represents a partial calendar year.


-- ============================================================
-- SQL 80
-- Average Hourly Traffic Volume and Year-on-Year Changes
-- ============================================================

WITH annual_traffic AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        COUNT(*) AS observed_hours,
        SUM(traffic_volume) AS total_traffic_volume,
        AVG(traffic_volume) AS average_hourly_traffic
    FROM traffic_volume_hourly
    WHERE date_time >= '2012-01-01 00:00:00'
      AND date_time < '2018-01-01 00:00:00'
    GROUP BY STRFTIME('%Y', date_time)
),
annual_comparison AS (
    SELECT
        year,
        observed_hours,
        total_traffic_volume,
        average_hourly_traffic,
        LAG(average_hourly_traffic) OVER (
            ORDER BY year
        ) AS previous_year_average
    FROM annual_traffic
)
SELECT
    year,
    observed_hours,
    total_traffic_volume,
    ROUND(average_hourly_traffic, 4)
        AS average_hourly_traffic,
    ROUND(previous_year_average, 4)
        AS previous_year_average,
    ROUND(
        average_hourly_traffic - previous_year_average,
        4
    ) AS yoy_average_absolute_change,
    ROUND(
        100.0 * (
            average_hourly_traffic - previous_year_average
        ) / NULLIF(previous_year_average, 0),
        4
    ) AS yoy_average_percentage_change
FROM annual_comparison
ORDER BY year;

-- Expected results:
--
-- Year    Hourly Average    YoY Average Change (%)
-- 2012    3226.7019         NULL
-- 2013    3309.5528         2.5677
-- 2014    3270.1433         -1.1908
-- 2015    3258.0420         -0.3701
-- 2016    3193.6952         -1.9750
-- 2017    3376.5891         5.7267
--
-- Average hourly traffic reduces the direct influence
-- of differing observation counts but does not eliminate
-- seasonal or time-of-day sampling bias.


-- ============================================================
-- SQL 81
-- Traffic Anomaly Sensitivity Analysis
-- ============================================================

WITH annual_sensitivity AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        COUNT(*) AS total_observed_hours,
        SUM(traffic_volume_anomaly) AS flagged_hours,
        SUM(traffic_volume) AS original_total_traffic,

        SUM(
            CASE
                WHEN traffic_volume_anomaly = 0
                THEN traffic_volume
                ELSE 0
            END
        ) AS anomaly_excluded_total_traffic,

        AVG(traffic_volume) AS original_hourly_average,

        AVG(
            CASE
                WHEN traffic_volume_anomaly = 0
                THEN traffic_volume
            END
        ) AS anomaly_excluded_hourly_average

    FROM traffic_volume_hourly
    WHERE date_time >= '2012-01-01 00:00:00'
      AND date_time < '2018-01-01 00:00:00'
    GROUP BY STRFTIME('%Y', date_time)
)
SELECT
    year,
    total_observed_hours,
    flagged_hours,

    ROUND(
        100.0 * flagged_hours / total_observed_hours,
        4
    ) AS flagged_hours_pct,

    original_total_traffic,
    anomaly_excluded_total_traffic,

    anomaly_excluded_total_traffic - original_total_traffic
        AS total_traffic_difference,

    ROUND(
        100.0 * (
            anomaly_excluded_total_traffic - original_total_traffic
        ) / NULLIF(original_total_traffic, 0),
        4
    ) AS total_traffic_change_pct,

    ROUND(original_hourly_average, 4)
        AS original_hourly_average,

    ROUND(anomaly_excluded_hourly_average, 4)
        AS anomaly_excluded_hourly_average,

    ROUND(
        anomaly_excluded_hourly_average - original_hourly_average,
        4
    ) AS hourly_average_difference,

    ROUND(
        100.0 * (
            anomaly_excluded_hourly_average - original_hourly_average
        ) / NULLIF(original_hourly_average, 0),
        4
    ) AS hourly_average_change_pct

FROM annual_sensitivity
ORDER BY year;

-- Expected flagged observation counts:
-- 2012    0
-- 2013    0
-- 2014    0
-- 2015    3
-- 2016    43
-- 2017    0
--
-- Total flagged observations:         46
-- Original total traffic:             111803096
-- Anomaly-excluded total traffic:     111802573
-- Total traffic difference:           -523
--
-- Maximum annual impact:
-- Annual traffic volume:              -0.0018% (2016)
-- Average hourly traffic volume:      +0.5498% (2016)
--
-- Analytical decision:
-- Retain flagged observations in the primary analysis.
-- Their exclusion does not materially alter the principal
-- annual analytical findings.
--
-- This conclusion applies to annual traffic analysis only.


-- ============================================================
-- SQL 82
-- Consolidated Annual Traffic Analysis Results
-- ============================================================

WITH annual_traffic AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        COUNT(*) AS observed_hours,
        SUM(traffic_volume) AS total_traffic_volume,
        AVG(traffic_volume) AS average_hourly_traffic,
        SUM(traffic_volume_anomaly) AS flagged_hours
    FROM traffic_volume_hourly
    WHERE date_time >= '2012-01-01 00:00:00'
      AND date_time < '2018-01-01 00:00:00'
    GROUP BY STRFTIME('%Y', date_time)
),
annual_coverage AS (
    SELECT
        *,
        CAST(
            ROUND(
                (
                    JULIANDAY(year || '-01-01', '+1 year')
                    - JULIANDAY(year || '-01-01')
                ) * 24
            ) AS INTEGER
        ) AS expected_calendar_hours
    FROM annual_traffic
),
annual_comparison AS (
    SELECT
        *,
        LAG(total_traffic_volume) OVER (
            ORDER BY year
        ) AS previous_year_traffic,
        LAG(average_hourly_traffic) OVER (
            ORDER BY year
        ) AS previous_year_average
    FROM annual_coverage
)
SELECT
    year,
    total_traffic_volume,

    total_traffic_volume - previous_year_traffic
        AS yoy_absolute_change,

    ROUND(
        100.0 * (
            total_traffic_volume - previous_year_traffic
        ) / NULLIF(previous_year_traffic, 0),
        4
    ) AS yoy_percentage_change,

    observed_hours,
    expected_calendar_hours,

    expected_calendar_hours - observed_hours
        AS unobserved_calendar_hours,

    ROUND(
        100.0 * observed_hours / expected_calendar_hours,
        4
    ) AS calendar_completeness_pct,

    ROUND(average_hourly_traffic, 4)
        AS average_hourly_traffic,

    ROUND(
        average_hourly_traffic - previous_year_average,
        4
    ) AS yoy_average_absolute_change,

    ROUND(
        100.0 * (
            average_hourly_traffic - previous_year_average
        ) / NULLIF(previous_year_average, 0),
        4
    ) AS yoy_average_percentage_change,

    flagged_hours,

    CASE
        WHEN year = '2012'
            THEN 'Partial calendar year'
        WHEN observed_hours * 1.0 / expected_calendar_hours < 0.60
            THEN 'Low temporal coverage'
        WHEN observed_hours * 1.0 / expected_calendar_hours < 0.95
            THEN 'Incomplete temporal coverage'
        ELSE 'High temporal coverage'
    END AS coverage_assessment

FROM annual_comparison
ORDER BY year;

-- Expected output:
-- Six rows and thirteen columns.
--
-- Expected coverage classifications:
-- 2012    Partial calendar year
-- 2013    Incomplete temporal coverage
-- 2014    Low temporal coverage
-- 2015    Low temporal coverage
-- 2016    Incomplete temporal coverage
-- 2017    High temporal coverage
--
-- Coverage thresholds are project-specific analytical
-- conventions rather than established industry standards.
--
-- This consolidated result provides a reference for
-- subsequent reporting and Power BI dashboard development.


-- ============================================================
-- END OF ANNUAL TRAFFIC VOLUME ANALYSIS
--
-- Summary of validated analytical results:
--
-- Analysis period:                    2012-2017
-- Total observed hours:               34042
-- Total observed traffic volume:      111803096
-- Missing dataset hours:              11957
-- Flagged traffic observations:       46
--
-- Highest observed annual traffic:
--   Year:                             2017
--   Traffic volume:                   29420221
--
-- Highest average hourly traffic:
--   Year:                             2017
--   Average hourly traffic:           3376.5891
--
-- Highest calendar completeness:
--   Year:                             2017
--   Calendar completeness:            99.4635%
--
-- Key analytical findings:
--   1. Temporal coverage substantially influences
--      observed annual traffic volume comparisons.
--
--   2. Average hourly traffic volumes are considerably
--      more stable than observed annual traffic totals.
--
--   3. The year 2017 recorded the highest observed annual
--      traffic volume and average hourly traffic volume.
--
--   4. Excluding flagged traffic observations does not
--      materially alter the principal annual findings.
--
-- Database modifications: None
-- ============================================================
