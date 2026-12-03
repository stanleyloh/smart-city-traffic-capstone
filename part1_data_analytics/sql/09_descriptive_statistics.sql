
-- ============================================================
-- SMART CITY TRAFFIC INTELLIGENCE
-- Part 1: Data Analytics
-- Task 2.1: Descriptive Statistics
-- ============================================================
--
-- File: 09_descriptive_statistics.sql
-- Analysis Date: 3 December 2026
-- Database Engine: SQLite
-- Execution Tool: DB Browser for SQLite
-- Primary Database: traffic.db
-- Source Table: traffic_volume_hourly
-- Documentation: docs/04_descriptive_statistics.md
--
-- SQL References: SQL 91-98
--
-- Status:
-- Analytical Results Validated
-- Reproducibility Verification Completed
--
-- ============================================================
-- 1. ANALYSIS OBJECTIVES
-- ============================================================
--
-- Calculate and interpret:
--
-- 1. Mean
-- 2. Median
-- 3. Variance
-- 4. Standard deviation
-- 5. Range
--
-- Supplementary analysis:
--
-- 1. Temperature descriptive statistics
-- 2. Population and sample statistics
-- 3. Traffic volume anomaly sensitivity analysis
--
-- ============================================================
-- 2. PREREQUISITES
-- ============================================================
--
-- Complete the preceding data preparation scripts:
--
-- 01_data_validation.sql
-- 02_data_cleaning.sql
-- 03_hourly_consolidation.sql
-- 04_temporal_completeness.sql
-- 05_missing_value_treatment.sql
-- 06_final_data_validation.sql
--
-- Required source table:
-- traffic_volume_hourly
--
-- Required columns:
--
-- date_time
-- traffic_volume
-- temp
-- temp_celsius
-- traffic_volume_anomaly
-- weather_data_anomaly
-- temp_imputed
--
-- SQLite environment must support:
--
-- Common Table Expressions (CTEs)
-- Window functions
-- SQRT() mathematical function
--
-- ============================================================
-- 3. ANALYTICAL METHODOLOGY
-- ============================================================
--
-- 1. Use all available consolidated hourly observations.
-- 2. Exclude NULL values from variable-specific calculations.
-- 3. Retain flagged traffic observations in primary analysis.
-- 4. Retain previously imputed temperature observations.
-- 5. Do not impute additional missing values or timestamps.
-- 6. Use population statistics as primary descriptive measures.
-- 7. Include sample statistics as supplementary measures.
-- 8. Derive Celsius statistics directly from Kelvin.
-- 9. Avoid rounding intermediate statistical calculations.
-- 10. Round final statistical results to four decimal places
--     where applicable.
--
-- All queries in this script are read-only.
-- No Write Changes operation is required.
--
-- ============================================================
-- SQL 91: DESCRIPTIVE STATISTICS DATASET READINESS
-- ============================================================
--
-- Objective:
-- Validate the analytical dataset against the established
-- data quality baseline.
--
-- Expected output:
-- 1 row, 12 columns.
--
-- Expected results:
--
-- Total hourly records:              40575
-- Unique hourly timestamps:          40575
-- Available traffic observations:    40575
-- Missing traffic observations:      0
-- Available temperature observations:40501
-- Missing temperature observations:  74
-- Available Celsius observations:    40501
-- Flagged traffic hours:             46
-- Flagged weather hours:             78
-- Imputed temperature hours:         10
-- Earliest observation: 2012-10-02 09:00:00
-- Latest observation:   2018-09-30 23:00:00
--
-- Original analytical execution: PASS
-- ============================================================

SELECT
    COUNT(*) AS total_hourly_records,
    COUNT(DISTINCT date_time) AS unique_hourly_timestamps,
    COUNT(traffic_volume) AS available_traffic_observations,
    COUNT(*) - COUNT(traffic_volume) AS missing_traffic_observations,
    COUNT(temp) AS available_temperature_observations,
    COUNT(*) - COUNT(temp) AS missing_temperature_observations,
    COUNT(temp_celsius) AS available_celsius_observations,
    SUM(traffic_volume_anomaly) AS flagged_traffic_hours,
    SUM(weather_data_anomaly) AS flagged_weather_hours,
    SUM(temp_imputed) AS imputed_temperature_hours,
    MIN(date_time) AS earliest_observation,
    MAX(date_time) AS latest_observation
FROM traffic_volume_hourly;


-- ============================================================
-- SQL 92: MEAN CALCULATION
-- ============================================================
--
-- Objective:
-- Calculate the arithmetic mean of traffic volume and
-- temperature.
--
-- Formula:
-- Mean = Sum of observations / Number of observations
--
-- SQLite AVG() automatically excludes NULL values.
--
-- Expected output:
-- 3 rows, 4 columns.
--
-- Variable       Unit                Count    Mean
-- Traffic Volume Vehicles per hour   40575    3290.6505
-- Temperature    Kelvin              40501    281.3864
-- Temperature    Celsius             40501    8.2364
--
-- Validation:
-- 1. Observation counts match SQL 91.
-- 2. Kelvin and Celsius means differ by 273.15.
-- 3. Missing temperature values are excluded.
--
-- Original analytical execution: PASS
-- ============================================================

SELECT
    'Traffic Volume' AS variable,
    'Vehicles per hour' AS measurement_unit,
    COUNT(traffic_volume) AS observation_count,
    ROUND(AVG(traffic_volume), 4) AS mean_value
FROM traffic_volume_hourly

UNION ALL

SELECT
    'Temperature',
    'Kelvin',
    COUNT(temp),
    ROUND(AVG(temp), 4)
FROM traffic_volume_hourly

UNION ALL

SELECT
    'Temperature',
    'Celsius',
    COUNT(temp),
    ROUND(AVG(temp) - 273.15, 4)
FROM traffic_volume_hourly;


-- ============================================================
-- SQL 93: MEDIAN CALCULATION
-- ============================================================
--
-- Objective:
-- Calculate the central value of ordered observations.
--
-- Method:
-- Use ROW_NUMBER() and COUNT() window functions.
--
-- Median positions:
-- (n + 1) / 2
-- (n + 2) / 2
--
-- Integer division identifies one central position for odd
-- observation counts and two positions for even counts.
--
-- Expected median positions:
--
-- Traffic Volume: 20288
-- Temperature:    20251
--
-- Expected output:
-- 3 rows, 4 columns.
--
-- Variable       Unit                Count    Median
-- Traffic Volume Vehicles per hour   40575    3427.0000
-- Temperature    Kelvin              40501    282.8910
-- Temperature    Celsius             40501    9.7410
--
-- Validation:
-- 1. Observation counts match SQL 91.
-- 2. Kelvin and Celsius medians differ by 273.15.
-- 3. Missing observations are excluded.
--
-- Original analytical execution: PASS
-- ============================================================

WITH traffic_ranked AS (
    SELECT
        traffic_volume AS value,
        ROW_NUMBER() OVER (
            ORDER BY traffic_volume
        ) AS row_num,
        COUNT(*) OVER () AS total_count
    FROM traffic_volume_hourly
    WHERE traffic_volume IS NOT NULL
),
temperature_ranked AS (
    SELECT
        temp AS value,
        ROW_NUMBER() OVER (
            ORDER BY temp
        ) AS row_num,
        COUNT(*) OVER () AS total_count
    FROM traffic_volume_hourly
    WHERE temp IS NOT NULL
)

SELECT
    'Traffic Volume' AS variable,
    'Vehicles per hour' AS measurement_unit,
    MAX(total_count) AS observation_count,
    ROUND(AVG(value), 4) AS median_value
FROM traffic_ranked
WHERE row_num IN (
    (total_count + 1) / 2,
    (total_count + 2) / 2
)

UNION ALL

SELECT
    'Temperature',
    'Kelvin',
    MAX(total_count),
    ROUND(AVG(value), 4)
FROM temperature_ranked
WHERE row_num IN (
    (total_count + 1) / 2,
    (total_count + 2) / 2
)

UNION ALL

SELECT
    'Temperature',
    'Celsius',
    MAX(total_count),
    ROUND(AVG(value) - 273.15, 4)
FROM temperature_ranked
WHERE row_num IN (
    (total_count + 1) / 2,
    (total_count + 2) / 2
);


-- ============================================================
-- SQL 94: VARIANCE CALCULATION
-- ============================================================
--
-- Objective:
-- Calculate population and sample variance.
--
-- Population variance:
-- Sum of squared deviations / N
--
-- Sample variance:
-- Sum of squared deviations / (n - 1)
--
-- Method:
-- Calculate unrounded means before calculating deviations.
--
-- Expected output:
-- 3 rows, 5 columns.
--
-- Variable       Population Variance   Sample Variance
-- Traffic Volume 3939226.4139          3939323.5014
-- Temperature K  171.8710              171.8752
-- Temperature C  171.8710              171.8752
--
-- Validation:
-- 1. All variances are non-negative.
-- 2. Sample variance exceeds population variance.
-- 3. Kelvin and Celsius variances are identical.
-- 4. Observation counts remain consistent.
--
-- Original analytical execution: PASS
-- ============================================================

WITH means AS (
    SELECT
        AVG(traffic_volume) AS mean_traffic,
        AVG(temp) AS mean_temperature
    FROM traffic_volume_hourly
),
squared_deviations AS (
    SELECT
        traffic_volume,
        temp,

        (traffic_volume - mean_traffic)
        * (traffic_volume - mean_traffic)
            AS traffic_squared_deviation,

        (temp - mean_temperature)
        * (temp - mean_temperature)
            AS temperature_squared_deviation

    FROM traffic_volume_hourly
    CROSS JOIN means
)

SELECT
    'Traffic Volume' AS variable,
    'Vehicles per hour squared' AS measurement_unit,
    COUNT(traffic_volume) AS observation_count,

    ROUND(
        SUM(traffic_squared_deviation)
        / NULLIF(COUNT(traffic_volume), 0),
        4
    ) AS population_variance,

    ROUND(
        SUM(traffic_squared_deviation)
        / NULLIF(COUNT(traffic_volume) - 1, 0),
        4
    ) AS sample_variance

FROM squared_deviations

UNION ALL

SELECT
    'Temperature',
    'Kelvin squared',
    COUNT(temp),

    ROUND(
        SUM(temperature_squared_deviation)
        / NULLIF(COUNT(temp), 0),
        4
    ),

    ROUND(
        SUM(temperature_squared_deviation)
        / NULLIF(COUNT(temp) - 1, 0),
        4
    )

FROM squared_deviations

UNION ALL

SELECT
    'Temperature',
    'Celsius squared',
    COUNT(temp),

    ROUND(
        SUM(temperature_squared_deviation)
        / NULLIF(COUNT(temp), 0),
        4
    ),

    ROUND(
        SUM(temperature_squared_deviation)
        / NULLIF(COUNT(temp) - 1, 0),
        4
    )

FROM squared_deviations;


-- ============================================================
-- SQL 95: STANDARD DEVIATION CALCULATION
-- ============================================================
--
-- Objective:
-- Calculate population and sample standard deviation.
--
-- Formula:
-- Standard deviation = Square root of variance
--
-- SQRT() is applied to unrounded variance calculations.
--
-- Expected output:
-- 3 rows, 5 columns.
--
-- Variable       Population SD    Sample SD
-- Traffic Volume 1984.7485        1984.7729
-- Temperature K  13.1100          13.1101
-- Temperature C  13.1100          13.1101
--
-- Validation:
-- 1. Results are consistent with SQL 94.
-- 2. Sample SD exceeds population SD.
-- 3. Kelvin and Celsius SD values are identical.
--
-- Original analytical execution: PASS
-- ============================================================

WITH means AS (
    SELECT
        AVG(traffic_volume) AS mean_traffic,
        AVG(temp) AS mean_temperature
    FROM traffic_volume_hourly
),
squared_deviations AS (
    SELECT
        traffic_volume,
        temp,

        (traffic_volume - mean_traffic)
        * (traffic_volume - mean_traffic)
            AS traffic_squared_deviation,

        (temp - mean_temperature)
        * (temp - mean_temperature)
            AS temperature_squared_deviation

    FROM traffic_volume_hourly
    CROSS JOIN means
)

SELECT
    'Traffic Volume' AS variable,
    'Vehicles per hour' AS measurement_unit,
    COUNT(traffic_volume) AS observation_count,

    ROUND(
        SQRT(
            SUM(traffic_squared_deviation)
            / NULLIF(COUNT(traffic_volume), 0)
        ), 4
    ) AS population_standard_deviation,

    ROUND(
        SQRT(
            SUM(traffic_squared_deviation)
            / NULLIF(COUNT(traffic_volume) - 1, 0)
        ), 4
    ) AS sample_standard_deviation

FROM squared_deviations

UNION ALL

SELECT
    'Temperature',
    'Kelvin',
    COUNT(temp),

    ROUND(
        SQRT(
            SUM(temperature_squared_deviation)
            / NULLIF(COUNT(temp), 0)
        ), 4
    ),

    ROUND(
        SQRT(
            SUM(temperature_squared_deviation)
            / NULLIF(COUNT(temp) - 1, 0)
        ), 4
    )

FROM squared_deviations

UNION ALL

SELECT
    'Temperature',
    'Celsius',
    COUNT(temp),

    ROUND(
        SQRT(
            SUM(temperature_squared_deviation)
            / NULLIF(COUNT(temp), 0)
        ), 4
    ),

    ROUND(
        SQRT(
            SUM(temperature_squared_deviation)
            / NULLIF(COUNT(temp) - 1, 0)
        ), 4
    )

FROM squared_deviations;


-- ============================================================
-- SQL 96: RANGE CALCULATION
-- ============================================================
--
-- Objective:
-- Determine the minimum, maximum and range of observations.
--
-- Formula:
-- Range = Maximum - Minimum
--
-- Expected output:
-- 3 rows, 6 columns.
--
-- Variable       Count   Minimum   Maximum   Range
-- Traffic Volume 40575   0         7280      7280
-- Temperature K  40501   243.39    310.07    66.68
-- Temperature C  40501   -29.76    36.92     66.68
--
-- Validation:
-- 1. All ranges are non-negative.
-- 2. Kelvin and Celsius ranges are identical.
-- 3. Minimum traffic volume is consistent with the
--    previously documented zero-volume observations.
--
-- Original analytical execution: PASS
-- ============================================================

SELECT
    'Traffic Volume' AS variable,
    'Vehicles per hour' AS measurement_unit,
    COUNT(traffic_volume) AS observation_count,
    MIN(traffic_volume) AS minimum_value,
    MAX(traffic_volume) AS maximum_value,
    MAX(traffic_volume) - MIN(traffic_volume)
        AS range_value
FROM traffic_volume_hourly

UNION ALL

SELECT
    'Temperature',
    'Kelvin',
    COUNT(temp),
    ROUND(MIN(temp), 4),
    ROUND(MAX(temp), 4),
    ROUND(MAX(temp) - MIN(temp), 4)
FROM traffic_volume_hourly

UNION ALL

SELECT
    'Temperature',
    'Celsius',
    COUNT(temp),
    ROUND(MIN(temp) - 273.15, 4),
    ROUND(MAX(temp) - 273.15, 4),
    ROUND(MAX(temp) - MIN(temp), 4)
FROM traffic_volume_hourly;


-- ============================================================
-- SQL 97: CONSOLIDATED DESCRIPTIVE STATISTICS
-- ============================================================
--
-- Objective:
-- Independently recalculate and consolidate all descriptive
-- statistics into a single analytical output.
--
-- Expected output:
-- 3 rows, 12 columns.
--
-- Expected results:
--
-- Statistic              Traffic Volume  Kelvin     Celsius
-- Observation Count      40575           40501      40501
-- Mean                   3290.6505       281.3864   8.2364
-- Median                 3427.0000       282.8910   9.7410
-- Population Variance    3939226.4139    171.8710   171.8710
-- Sample Variance        3939323.5014    171.8752   171.8752
-- Population SD          1984.7485       13.1100    13.1100
-- Sample SD              1984.7729       13.1101    13.1101
-- Minimum                0               243.39     -29.76
-- Maximum                7280            310.07     36.92
-- Range                  7280            66.68      66.68
--
-- Validation:
-- All 30 numerical results must match the individual
-- calculations from SQL 92-96 at the reported precision.
--
-- Original analytical execution: PASS
-- Numerical results matched: 30/30
-- ============================================================

WITH observations AS (
    SELECT
        'Traffic Volume' AS variable,
        'Vehicles per hour' AS measurement_unit,
        CAST(traffic_volume AS REAL) AS value
    FROM traffic_volume_hourly
    WHERE traffic_volume IS NOT NULL

    UNION ALL

    SELECT
        'Temperature',
        'Kelvin',
        temp
    FROM traffic_volume_hourly
    WHERE temp IS NOT NULL
),
ranked AS (
    SELECT
        variable,
        measurement_unit,
        value,
        ROW_NUMBER() OVER (
            PARTITION BY variable
            ORDER BY value
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY variable
        ) AS total_count,
        AVG(value) OVER (
            PARTITION BY variable
        ) AS mean_value
    FROM observations
),
statistics AS (
    SELECT
        variable,
        measurement_unit,
        COUNT(*) AS observation_count,
        AVG(value) AS mean_value,

        AVG(
            CASE
                WHEN row_num IN (
                    (total_count + 1) / 2,
                    (total_count + 2) / 2
                )
                THEN value
            END
        ) AS median_value,

        SUM(
            (value - mean_value)
            * (value - mean_value)
        ) / NULLIF(COUNT(*), 0)
            AS population_variance,

        SUM(
            (value - mean_value)
            * (value - mean_value)
        ) / NULLIF(COUNT(*) - 1, 0)
            AS sample_variance,

        MIN(value) AS minimum_value,
        MAX(value) AS maximum_value,
        MAX(value) - MIN(value) AS range_value

    FROM ranked
    GROUP BY variable, measurement_unit
)

SELECT
    variable,
    measurement_unit,
    observation_count,
    ROUND(mean_value, 4) AS mean_value,
    ROUND(median_value, 4) AS median_value,
    ROUND(population_variance, 4)
        AS population_variance,
    ROUND(sample_variance, 4)
        AS sample_variance,
    ROUND(SQRT(population_variance), 4)
        AS population_standard_deviation,
    ROUND(SQRT(sample_variance), 4)
        AS sample_standard_deviation,
    ROUND(minimum_value, 4) AS minimum_value,
    ROUND(maximum_value, 4) AS maximum_value,
    ROUND(range_value, 4) AS range_value

FROM statistics

UNION ALL

SELECT
    variable,
    'Celsius',
    observation_count,
    ROUND(mean_value - 273.15, 4),
    ROUND(median_value - 273.15, 4),
    ROUND(population_variance, 4),
    ROUND(sample_variance, 4),
    ROUND(SQRT(population_variance), 4),
    ROUND(SQRT(sample_variance), 4),
    ROUND(minimum_value - 273.15, 4),
    ROUND(maximum_value - 273.15, 4),
    ROUND(range_value, 4)

FROM statistics
WHERE variable = 'Temperature'

ORDER BY variable DESC, measurement_unit DESC;


-- ============================================================
-- SQL 98: TRAFFIC VOLUME ANOMALY SENSITIVITY ANALYSIS
-- ============================================================
--
-- Objective:
-- Assess the influence of previously flagged low-volume
-- traffic observations on descriptive statistics.
--
-- Analytical scopes:
--
-- 1. All Observations
-- 2. Anomalies Excluded
--
-- Expected output:
-- 2 rows, 9 columns.
--
-- Statistic           All Observations  Anomalies Excluded
-- Observation Count   40575             40529
-- Mean                3290.6505         3294.3724
-- Median              3427.0000         3433.0000
-- Population Variance 3939226.4139      3931477.8141
-- Population SD       1984.7485         1982.7955
-- Minimum             0                 100
-- Maximum             7280              7280
-- Range               7280              7180
--
-- Validation:
-- 1. Exactly 46 flagged observations are excluded.
-- 2. All-observation results match SQL 97.
-- 3. Minimum unflagged traffic volume is 100.
-- 4. Maximum traffic volume remains unchanged.
--
-- Original analytical execution: PASS
-- ============================================================

WITH observations AS (
    SELECT
        'All Observations' AS analysis_scope,
        CAST(traffic_volume AS REAL) AS value
    FROM traffic_volume_hourly
    WHERE traffic_volume IS NOT NULL

    UNION ALL

    SELECT
        'Anomalies Excluded',
        CAST(traffic_volume AS REAL)
    FROM traffic_volume_hourly
    WHERE traffic_volume IS NOT NULL
        AND traffic_volume_anomaly = 0
),
ranked AS (
    SELECT
        analysis_scope,
        value,
        ROW_NUMBER() OVER (
            PARTITION BY analysis_scope
            ORDER BY value
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY analysis_scope
        ) AS total_count,
        AVG(value) OVER (
            PARTITION BY analysis_scope
        ) AS mean_value
    FROM observations
)

SELECT
    analysis_scope,
    COUNT(*) AS observation_count,

    ROUND(AVG(value), 4) AS mean_value,

    ROUND(
        AVG(
            CASE
                WHEN row_num IN (
                    (total_count + 1) / 2,
                    (total_count + 2) / 2
                )
                THEN value
            END
        ), 4
    ) AS median_value,

    ROUND(
        SUM(
            (value - mean_value)
            * (value - mean_value)
        ) / COUNT(*), 4
    ) AS population_variance,

    ROUND(
        SQRT(
            SUM(
                (value - mean_value)
                * (value - mean_value)
            ) / COUNT(*)
        ), 4
    ) AS population_standard_deviation,

    MIN(value) AS minimum_value,
    MAX(value) AS maximum_value,
    MAX(value) - MIN(value) AS range_value

FROM ranked
GROUP BY analysis_scope
ORDER BY analysis_scope;


-- ============================================================
-- 4. CONSOLIDATED ANALYTICAL FINDINGS
-- ============================================================
--
-- Traffic volume:
--
-- Observation count:             40575
-- Mean:                          3290.6505
-- Median:                        3427.0000
-- Population variance:           3939226.4139
-- Population standard deviation: 1984.7485
-- Minimum:                       0
-- Maximum:                       7280
-- Range:                         7280
-- Coefficient of variation:      Approximately 60.31%
--
-- Temperature:
--
-- Observation count:             40501
-- Mean temperature:              8.2364 Celsius
-- Median temperature:            9.7410 Celsius
-- Population variance:           171.8710 Celsius squared
-- Population standard deviation: 13.1100 Celsius
-- Minimum temperature:           -29.76 Celsius
-- Maximum temperature:           36.92 Celsius
-- Temperature range:             66.68 Celsius
--
-- ============================================================
-- 5. SENSITIVITY ANALYSIS FINDINGS
-- ============================================================
--
-- Flagged observations excluded: 46
-- Percentage excluded:           0.1134%
--
-- Percentage changes:
--
-- Mean:                          +0.1131%
-- Median:                        +0.1751%
-- Population variance:           -0.1967%
-- Population standard deviation: -0.0984%
-- Maximum:                       0.0000%
-- Range:                         -1.3736%
--
-- The mean, median, variance and standard deviation each
-- change by less than 0.2%.
--
-- The range is more sensitive to extreme observations.
--
-- Decision:
-- Retain all 40575 hourly traffic observations in the
-- primary descriptive statistical analysis.
--
-- This sensitivity analysis does not establish the validity
-- of flagged observations or their influence on subsequent
-- probability analysis and machine learning models.
--
-- ============================================================
-- 6. ANALYTICAL LIMITATIONS
-- ============================================================
--
-- 1. Temporal coverage is incomplete.
--
--    Expected hourly timestamps: 52551
--    Observed hourly timestamps: 40575
--    Missing hourly timestamps:  11976
--    Temporal completeness:      77.2107%
--
-- 2. Missing temperature observations: 74.
--
-- 3. Previously imputed temperature observations: 10.
--
-- 4. Flagged low-volume traffic observations: 46.
--
-- 5. Mean and median differences do not independently
--    establish distribution skewness.
--
-- 6. Descriptive statistics do not establish normality.
--
-- 7. Hourly observations may exhibit temporal dependence.
--
-- 8. Sample statistics do not establish that observations
--    form an independent random sample.
--
-- 9. Descriptive statistics do not establish causation.
--
-- 10. Findings should not automatically be generalised to
--     other roads or transportation networks.
--
-- ============================================================
-- 7. ASSESSMENT REQUIREMENTS TRACEABILITY
-- ============================================================
--
-- Mean calculation:                 SQL 92
-- Median calculation:               SQL 93
-- Variance calculation:             SQL 94
-- Standard deviation calculation:   SQL 95
-- Range calculation:                SQL 96
-- Consolidated statistics:          SQL 97
-- Anomaly sensitivity analysis:     SQL 98
--
-- Statistical interpretation:
-- docs/04_descriptive_statistics.md
-- Sections 11-13
--

-- ============================================================
-- SECTION 8: REPRODUCIBILITY VERIFICATION
-- ============================================================

-- Verification Environment:
-- Primary Database: traffic.db
-- Test Database: traffic_reproducibility_test.db
-- Database Engine: SQLite
-- Execution Tool: DB Browser for SQLite
-- Source Table: traffic_volume_hourly

-- All analytical queries were executed individually against
-- the independently reconstructed test database.

-- Reproducibility Results:
-- SQL 91: PASS - Dataset Readiness Validation
-- SQL 92: PASS - Mean Calculation
-- SQL 93: PASS - Median Calculation
-- SQL 94: PASS - Variance Calculation
-- SQL 95: PASS - Standard Deviation Calculation
-- SQL 96: PASS - Range Calculation
-- SQL 97: PASS - Consolidated Descriptive Statistics
-- SQL 98: PASS - Traffic Volume Anomaly Sensitivity Analysis

-- Verification Summary:
-- Total Analytical Queries: 8
-- Successfully Reproduced Queries: 8
-- Failed Queries: 0
-- Reproducibility Success Rate: 100%
-- Numerical Discrepancies at Reported Precision: 0

-- Database Identity Verification:
-- Command: PRAGMA database_list;
-- Result: traffic_reproducibility_test.db confirmed
-- Status: PASS

-- Database Integrity Verification:
-- Command: PRAGMA quick_check;
-- Result: ok
-- Status: PASS

-- All analytical queries were read-only.
-- No underlying analytical data was modified.

-- Verification Limitations:
-- Reproducibility was established through comparison of
-- analytical query outputs at the documented precision.
-- A comprehensive record-level comparison was not performed.
-- Independent verification using a separate statistical
-- engine was not performed.
-- Previously documented data quality limitations remain
-- applicable.

-- Overall Reproducibility Verification Status: PASS


-- ============================================================
-- SECTION 9: COMPLETION STATUS
-- ============================================================

-- Dataset Readiness Validation: COMPLETED
-- Mean Calculation: COMPLETED
-- Median Calculation: COMPLETED
-- Variance Calculation: COMPLETED
-- Standard Deviation Calculation: COMPLETED
-- Range Calculation: COMPLETED
-- Consolidated Descriptive Statistics: COMPLETED
-- Traffic Volume Anomaly Sensitivity Analysis: COMPLETED
-- Statistical Interpretation: COMPLETED
-- Markdown Documentation: COMPLETED
-- SQL Consolidation: COMPLETED
-- Reproducibility Verification: COMPLETED
-- Database Identity Verification: PASS
-- Database Integrity Verification: PASS
-- Git Version Control and Publication: READY FOR PUBLICATION

-- ============================================================
-- END OF DESCRIPTIVE STATISTICS ANALYSIS
-- ============================================================

-- END OF SCRIPT
--
-- Smart City Traffic Intelligence:
-- From Data Analytics to AI-Powered Mobility
--
-- Part 1 - Task 2.1 - Descriptive Statistics
-- ============================================================
