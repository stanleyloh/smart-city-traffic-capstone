
-- ============================================================
-- SMART CITY TRAFFIC INTELLIGENCE
-- From Data Analytics to AI-Powered Mobility
-- ============================================================
--
-- Project Phase : Part 1 - Data Analytics
-- Assessment    : Task 2.2 - Correlation Analysis
-- File          : 10_correlation_analysis.sql
-- Database      : SQLite
-- Source Table  : traffic_volume_hourly
-- Analysis Date : 3 December 2026
-- SQL Reference : SQL 99-103
-- Status        : Analytical Results Validated
--                 Reproducibility Verification Completed
--
-- ============================================================
-- SECTION 1: ANALYSIS OBJECTIVES
-- ============================================================
--
-- Mandatory Assessment Requirements:
--
-- 1. Calculate the correlation coefficient between
--    temperature and traffic volume.
-- 2. Interpret the direction of the relationship.
-- 3. Interpret the strength of the relationship.
-- 4. Explain why correlation does not imply causation.
--
-- Supplementary Analysis:
--
-- 1. Paired observation readiness validation.
-- 2. Temperature measurement unit consistency.
-- 3. Traffic and weather anomaly sensitivity.
-- 4. Imputed temperature sensitivity.
-- 5. Coefficient of determination.
--
-- ============================================================
-- SECTION 2: ANALYTICAL METHODOLOGY
-- ============================================================
--
-- Primary Method:
-- Pearson correlation coefficient.
--
-- Analytical Population:
-- All available hourly observations containing both
-- temperature and traffic volume measurements.
--
-- Missing Value Treatment:
-- Exclude observations missing either analytical variable.
-- No additional imputation or timestamp reconstruction.
--
-- Anomaly Treatment:
-- Retain flagged observations in the primary analysis.
-- Evaluate their influence through sensitivity analysis.
--
-- Temperature Treatment:
-- Retain previously imputed temperature observations.
-- Derive Celsius directly from Kelvin for consistency checks.
--
-- Numerical Precision:
-- Intermediate calculations remain unrounded.
-- Correlation coefficients: 4 decimal places.
-- Sensitivity differences: 6 decimal places.
-- Unit consistency tolerance: 1e-10.
--
-- Execution:
-- All queries are read-only.
-- No Write Changes operation is required.
--
-- ============================================================
-- SECTION 3: DATASET READINESS VALIDATION
-- ============================================================

-- ------------------------------------------------------------
-- SQL 99: Correlation Dataset Readiness Validation
-- ------------------------------------------------------------
--
-- Objective:
-- Establish the valid paired analytical population.
--
-- Expected Output:
-- 1 row, 9 columns.
--
-- Expected Results:
-- Total hourly records             : 40575
-- Available traffic observations   : 40575
-- Available temperature observations: 40501
-- Valid paired observations        : 40501
-- Excluded observations            : 74
-- Paired completeness (%)          : 99.8176
-- Paired traffic anomalies         : 46
-- Paired weather anomalies         : 4
-- Paired imputed temperatures      : 10
--
-- Original Execution Status: PASS
-- ------------------------------------------------------------

SELECT
    COUNT(*) AS total_hourly_records,

    COUNT(traffic_volume)
        AS available_traffic_observations,

    COUNT(temp)
        AS available_temperature_observations,

    SUM(
        CASE
            WHEN traffic_volume IS NOT NULL
                AND temp IS NOT NULL
            THEN 1 ELSE 0
        END
    ) AS valid_paired_observations,

    SUM(
        CASE
            WHEN traffic_volume IS NULL
                OR temp IS NULL
            THEN 1 ELSE 0
        END
    ) AS excluded_observations,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN traffic_volume IS NOT NULL
                    AND temp IS NOT NULL
                THEN 1 ELSE 0
            END
        ) / COUNT(*), 4
    ) AS paired_completeness_pct,

    SUM(
        CASE
            WHEN traffic_volume IS NOT NULL
                AND temp IS NOT NULL
                AND traffic_volume_anomaly = 1
            THEN 1 ELSE 0
        END
    ) AS paired_traffic_anomalies,

    SUM(
        CASE
            WHEN traffic_volume IS NOT NULL
                AND temp IS NOT NULL
                AND weather_data_anomaly = 1
            THEN 1 ELSE 0
        END
    ) AS paired_weather_anomalies,

    SUM(
        CASE
            WHEN traffic_volume IS NOT NULL
                AND temp IS NOT NULL
                AND temp_imputed = 1
            THEN 1 ELSE 0
        END
    ) AS paired_imputed_temperatures

FROM traffic_volume_hourly;

-- ============================================================
-- SECTION 4: PEARSON CORRELATION ANALYSIS
-- ============================================================

-- ------------------------------------------------------------
-- SQL 100: Pearson Correlation Coefficient
-- ------------------------------------------------------------
--
-- Objective:
-- Calculate Pearson correlation directly from its
-- mathematical components.
--
-- Both variable means are calculated from the same
-- paired analytical population.
--
-- Expected Output:
-- 1 row, 5 columns.
--
-- Expected Results:
-- Observation count              : 40501
-- Sum of cross products          : 146888709.5739
-- Temperature squared deviations : 6960946.9628
-- Traffic squared deviations     : 159577438690.9210
-- Pearson correlation            : 0.1394
--
-- Interpretation:
-- Weak positive linear relationship.
--
-- Original Execution Status: PASS
-- ------------------------------------------------------------

WITH paired_observations AS (
    SELECT
        temp AS temperature,
        CAST(traffic_volume AS REAL) AS traffic_volume
    FROM traffic_volume_hourly
    WHERE temp IS NOT NULL
        AND traffic_volume IS NOT NULL
),

means AS (
    SELECT
        AVG(temperature) AS mean_temperature,
        AVG(traffic_volume) AS mean_traffic
    FROM paired_observations
),

deviations AS (
    SELECT
        temperature - mean_temperature
            AS temperature_deviation,

        traffic_volume - mean_traffic
            AS traffic_deviation

    FROM paired_observations
    CROSS JOIN means
),

correlation_components AS (
    SELECT
        COUNT(*) AS observation_count,

        SUM(
            temperature_deviation * traffic_deviation
        ) AS sum_cross_products,

        SUM(
            temperature_deviation * temperature_deviation
        ) AS sum_temperature_squared_deviations,

        SUM(
            traffic_deviation * traffic_deviation
        ) AS sum_traffic_squared_deviations

    FROM deviations
)

SELECT
    observation_count,

    ROUND(
        sum_cross_products, 4
    ) AS sum_cross_products,

    ROUND(
        sum_temperature_squared_deviations, 4
    ) AS sum_temperature_squared_deviations,

    ROUND(
        sum_traffic_squared_deviations, 4
    ) AS sum_traffic_squared_deviations,

    ROUND(
        sum_cross_products /
        NULLIF(
            SQRT(
                sum_temperature_squared_deviations
                * sum_traffic_squared_deviations
            ), 0
        ), 4
    ) AS pearson_correlation

FROM correlation_components;

-- ------------------------------------------------------------
-- SQL 101: Temperature Unit Correlation Consistency
-- ------------------------------------------------------------
--
-- Objective:
-- Verify that Pearson correlation remains unchanged
-- when temperature is converted from Kelvin to Celsius.
--
-- Celsius = Kelvin - 273.15
--
-- Celsius is derived directly from Kelvin to avoid
-- rounding differences in the stored Celsius column.
--
-- Expected Output:
-- 1 row, 5 columns.
--
-- Expected Results:
-- Observation count    : 40501
-- Kelvin correlation   : 0.1394
-- Celsius correlation  : 0.1394
-- Absolute difference  : 0.0000000000
-- Validation status    : PASS
--
-- Numerical tolerance:
-- Absolute unrounded difference must be less than 1e-10.
--
-- Original Execution Status: PASS
-- ------------------------------------------------------------

WITH paired_observations AS (
    SELECT
        temp AS temperature_kelvin,
        temp - 273.15 AS temperature_celsius,
        CAST(traffic_volume AS REAL) AS traffic_volume
    FROM traffic_volume_hourly
    WHERE temp IS NOT NULL
        AND traffic_volume IS NOT NULL
),

means AS (
    SELECT
        AVG(temperature_kelvin) AS mean_kelvin,
        AVG(temperature_celsius) AS mean_celsius,
        AVG(traffic_volume) AS mean_traffic
    FROM paired_observations
),

deviations AS (
    SELECT
        temperature_kelvin - mean_kelvin
            AS kelvin_deviation,

        temperature_celsius - mean_celsius
            AS celsius_deviation,

        traffic_volume - mean_traffic
            AS traffic_deviation

    FROM paired_observations
    CROSS JOIN means
),

correlations AS (
    SELECT
        COUNT(*) AS observation_count,

        SUM(kelvin_deviation * traffic_deviation)
        / NULLIF(
            SQRT(
                SUM(kelvin_deviation * kelvin_deviation)
                * SUM(traffic_deviation * traffic_deviation)
            ), 0
        ) AS kelvin_correlation,

        SUM(celsius_deviation * traffic_deviation)
        / NULLIF(
            SQRT(
                SUM(celsius_deviation * celsius_deviation)
                * SUM(traffic_deviation * traffic_deviation)
            ), 0
        ) AS celsius_correlation

    FROM deviations
)

SELECT
    observation_count,

    ROUND(kelvin_correlation, 4)
        AS kelvin_correlation,

    ROUND(celsius_correlation, 4)
        AS celsius_correlation,

    ROUND(
        ABS(kelvin_correlation - celsius_correlation), 10
    ) AS absolute_difference,

    CASE
        WHEN ABS(
            kelvin_correlation - celsius_correlation
        ) < 0.0000000001
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM correlations;

-- ============================================================
-- SECTION 5: CORRELATION SENSITIVITY ANALYSIS
-- ============================================================

-- ------------------------------------------------------------
-- SQL 102: Correlation Sensitivity Analysis
-- ------------------------------------------------------------
--
-- Objective:
-- Evaluate the influence of previously identified
-- anomalies and imputed temperature observations.
--
-- Analytical Scenarios:
--
-- 1. All paired observations.
-- 2. Traffic anomalies excluded.
-- 3. Weather anomalies excluded.
-- 4. Imputed temperatures excluded.
-- 5. All flags excluded.
--
-- Each scenario recalculates its own variable means
-- and correlation coefficient.
--
-- Expected Output:
-- 5 rows, 6 columns.
--
-- Expected Results:
--
-- Scenario                  Count  Excl.  Pearson r
-- All Paired Observations   40501      0     0.1394
-- Traffic Anomalies Excl.   40455     46     0.1417
-- Weather Anomalies Excl.   40497      4     0.1395
-- Imputed Temperatures Excl.40491     10     0.1390
-- All Flags Excluded        40441     60     0.1414
--
-- Scenario                  Signed Change  Absolute Change
-- All Paired Observations        0.000000         0.000000
-- Traffic Anomalies Excl.        0.002327         0.002327
-- Weather Anomalies Excl.        0.000120         0.000120
-- Imputed Temperatures Excl.    -0.000391         0.000391
-- All Flags Excluded             0.002056         0.002056
--
-- Correlation changes are calculated using unrounded
-- coefficients before rounding to six decimal places.
--
-- Original Execution Status: PASS
-- ------------------------------------------------------------

WITH paired_observations AS (
    SELECT
        temp AS temperature,
        CAST(traffic_volume AS REAL) AS traffic_volume,
        traffic_volume_anomaly,
        weather_data_anomaly,
        temp_imputed
    FROM traffic_volume_hourly
    WHERE temp IS NOT NULL
        AND traffic_volume IS NOT NULL
),

scenarios AS (
    SELECT
        1 AS scenario_id,
        'All Paired Observations' AS analysis_scope,
        temperature,
        traffic_volume
    FROM paired_observations

    UNION ALL

    SELECT
        2,
        'Traffic Anomalies Excluded',
        temperature,
        traffic_volume
    FROM paired_observations
    WHERE traffic_volume_anomaly = 0

    UNION ALL

    SELECT
        3,
        'Weather Anomalies Excluded',
        temperature,
        traffic_volume
    FROM paired_observations
    WHERE weather_data_anomaly = 0

    UNION ALL

    SELECT
        4,
        'Imputed Temperatures Excluded',
        temperature,
        traffic_volume
    FROM paired_observations
    WHERE temp_imputed = 0

    UNION ALL

    SELECT
        5,
        'All Flags Excluded',
        temperature,
        traffic_volume
    FROM paired_observations
    WHERE traffic_volume_anomaly = 0
        AND weather_data_anomaly = 0
        AND temp_imputed = 0
),

means AS (
    SELECT
        scenario_id,
        analysis_scope,
        temperature,
        traffic_volume,

        AVG(temperature) OVER (
            PARTITION BY scenario_id
        ) AS mean_temperature,

        AVG(traffic_volume) OVER (
            PARTITION BY scenario_id
        ) AS mean_traffic

    FROM scenarios
),

deviations AS (
    SELECT
        scenario_id,
        analysis_scope,

        temperature - mean_temperature
            AS temperature_deviation,

        traffic_volume - mean_traffic
            AS traffic_deviation

    FROM means
),

correlations AS (
    SELECT
        scenario_id,
        analysis_scope,
        COUNT(*) AS observation_count,

        SUM(temperature_deviation * traffic_deviation)
        / NULLIF(
            SQRT(
                SUM(
                    temperature_deviation
                    * temperature_deviation
                )
                * SUM(
                    traffic_deviation
                    * traffic_deviation
                )
            ), 0
        ) AS pearson_correlation

    FROM deviations
    GROUP BY scenario_id, analysis_scope
),

baseline AS (
    SELECT
        observation_count AS baseline_count,
        pearson_correlation AS baseline_correlation
    FROM correlations
    WHERE scenario_id = 1
)

SELECT
    analysis_scope,
    observation_count,

    baseline_count - observation_count
        AS excluded_observations,

    ROUND(pearson_correlation, 4)
        AS pearson_correlation,

    ROUND(
        pearson_correlation - baseline_correlation, 6
    ) AS correlation_change,

    ROUND(
        ABS(pearson_correlation - baseline_correlation), 6
    ) AS absolute_correlation_change

FROM correlations
CROSS JOIN baseline
ORDER BY scenario_id;

-- ------------------------------------------------------------
-- SENSITIVITY ANALYSIS FINDINGS
-- ------------------------------------------------------------
--
-- Baseline correlation        : 0.1394
-- Minimum scenario correlation: 0.1390
-- Maximum scenario correlation: 0.1417
-- Maximum absolute change     : 0.002327
-- Combined unique exclusions  : 60
-- Combined exclusion rate (%) : 0.1481
--
-- All scenarios retain a weak positive relationship.
--
-- The three flag categories do not overlap within
-- the paired analytical population.
--
-- Analytical Decision:
-- Retain all 40501 paired observations in the
-- primary correlation analysis.
--
-- Sensitivity analysis demonstrates stability under
-- the specified exclusions but does not independently
-- establish the accuracy of flagged or imputed values.
--
-- ============================================================
-- SECTION 6: CONSOLIDATED CORRELATION ANALYSIS
-- ============================================================

-- ------------------------------------------------------------
-- SQL 103: Consolidated Correlation Analysis
-- ------------------------------------------------------------
--
-- Objective:
-- Consolidate the primary statistical results and
-- relationship interpretation.
--
-- Expected Output:
-- 1 row, 10 columns.
--
-- Expected Results:
-- Analysis variables:
--     Temperature and Traffic Volume
-- Correlation method:
--     Pearson Correlation
-- Paired observations          : 40501
-- Excluded observations        : 74
-- Correlation coefficient      : 0.1394
-- Coefficient of determination : 0.0194
-- Explained variance (%)       : 1.9424
-- Relationship direction       : Positive
-- Relationship strength        : Weak
-- Causation assessment:
--     Correlation Does Not Imply Causation
--
-- Strength Classification:
-- Absolute r = 0             : None
-- Absolute r > 0 and < 0.3   : Weak
-- Absolute r >= 0.3 and < 0.7: Moderate
-- Absolute r >= 0.7          : Strong
--
-- These thresholds are descriptive project conventions,
-- not universal statistical standards.
--
-- Original Execution Status: PASS
-- ------------------------------------------------------------

WITH paired_observations AS (
    SELECT
        temp AS temperature,
        CAST(traffic_volume AS REAL) AS traffic_volume
    FROM traffic_volume_hourly
    WHERE temp IS NOT NULL
        AND traffic_volume IS NOT NULL
),

means AS (
    SELECT
        AVG(temperature) AS mean_temperature,
        AVG(traffic_volume) AS mean_traffic
    FROM paired_observations
),

deviations AS (
    SELECT
        temperature - mean_temperature
            AS temperature_deviation,
        traffic_volume - mean_traffic
            AS traffic_deviation
    FROM paired_observations
    CROSS JOIN means
),

correlation AS (
    SELECT
        COUNT(*) AS paired_observations,

        SUM(temperature_deviation * traffic_deviation)
        / NULLIF(
            SQRT(
                SUM(
                    temperature_deviation
                    * temperature_deviation
                )
                * SUM(
                    traffic_deviation
                    * traffic_deviation
                )
            ), 0
        ) AS pearson_r

    FROM deviations
)

SELECT
    'Temperature and Traffic Volume'
        AS analysis_variables,

    'Pearson Correlation'
        AS correlation_method,

    paired_observations,

    (SELECT COUNT(*) FROM traffic_volume_hourly)
        - paired_observations
        AS excluded_observations,

    ROUND(pearson_r, 4)
        AS correlation_coefficient,

    ROUND(pearson_r * pearson_r, 4)
        AS coefficient_of_determination,

    ROUND(100.0 * pearson_r * pearson_r, 4)
        AS explained_variance_pct,

    CASE
        WHEN pearson_r IS NULL THEN 'Undefined'
        WHEN pearson_r > 0 THEN 'Positive'
        WHEN pearson_r < 0 THEN 'Negative'
        ELSE 'No Linear Correlation'
    END AS relationship_direction,

    CASE
        WHEN pearson_r IS NULL THEN 'Undefined'
        WHEN ABS(pearson_r) = 0 THEN 'None'
        WHEN ABS(pearson_r) < 0.3 THEN 'Weak'
        WHEN ABS(pearson_r) < 0.7 THEN 'Moderate'
        ELSE 'Strong'
    END AS relationship_strength,

    'Correlation Does Not Imply Causation'
        AS causation_assessment

FROM correlation;

-- ============================================================
-- SECTION 7: STATISTICAL INTERPRETATION
-- ============================================================
--
-- 7.1 Relationship Direction
--
-- Pearson r = +0.1394.
--
-- Higher temperatures tend to be associated with
-- higher hourly traffic volumes.
--
-- This represents an overall statistical tendency,
-- not a consistent increase for every observation.
--
-- 7.2 Relationship Strength
--
-- The relationship is classified as weak under the
-- adopted descriptive interpretation framework.
--
-- Temperature alone has limited linear explanatory
-- power for hourly traffic volume.
--
-- 7.3 Coefficient of Determination
--
-- R-squared = 0.0194.
--
-- Approximately 1.9424% of observed traffic volume
-- variation is accounted for by a simple linear
-- regression using temperature alone with an intercept.
--
-- The remaining 98.0576% is not accounted for by
-- this single-variable linear relationship.
--
-- This does not establish out-of-sample predictive
-- performance or causal influence.
--
-- 7.4 Correlation Versus Causation
--
-- The observed association does not establish that
-- higher temperatures directly cause increased traffic.
--
-- Potential confounding factors include:
--
-- - Time of day.
-- - Seasonality.
-- - Day of week.
-- - Public holidays.
-- - Precipitation.
-- - Road conditions.
-- - Economic and social activities.
--
-- These factors have not been statistically controlled.
--
-- 7.5 Machine Learning Implications
--
-- Temperature remains a candidate predictive feature.
--
-- Weak Pearson correlation does not exclude non-linear
-- relationships or interactions with other variables.
--
-- Predictive contribution should be evaluated during
-- subsequent feature engineering and model development.
--
-- 7.6 Analytical Limitations
--
-- - Incomplete chronological coverage.
-- - Missing temperature observations.
-- - Previously imputed temperature observations.
-- - Previously flagged traffic and weather observations.
-- - Pearson correlation measures linear association.
-- - Potential temporal dependence.
-- - Uncontrolled confounding variables.
-- - Limited geographical representativeness.
-- - No formal significance or confidence interval testing.
--

-- ============================================================
-- SECTION 8: REPRODUCIBILITY VERIFICATION
-- ============================================================
--
-- Verification Date:
-- 3 December 2026
--
-- Primary Database:
-- traffic.db
--
-- Reconstructed Test Database:
-- traffic_reproducibility_test.db
--
-- Verification Method:
--
-- All five consolidated SQL queries were executed
-- independently against the reconstructed analytical
-- database.
--
-- Reproduced outputs were compared against the
-- original analytical results at the documented
-- reporting precision.
--
-- ------------------------------------------------------------
-- 8.1 ANALYTICAL QUERY VERIFICATION
-- ------------------------------------------------------------
--
-- SQL     Rows    Columns    Values Matched    Status
-- 99         1          9              9/9      PASS
-- 100        1          5              5/5      PASS
-- 101        1          5              5/5      PASS
-- 102        5          6            30/30      PASS
-- 103        1         10            10/10      PASS
--
-- Total analytical queries      : 5
-- Successfully reproduced       : 5
-- Failed queries                : 0
-- Total analytical output rows  : 9
-- Total output values compared  : 59
-- Matching output values        : 59
-- Non-matching output values    : 0
-- Query reproducibility (%)     : 100.00
-- Output matching rate (%)      : 100.00
--
-- ------------------------------------------------------------
-- 8.2 KEY ANALYTICAL RESULTS RECONCILIATION
-- ------------------------------------------------------------
--
-- Total hourly records          : 40575
-- Valid paired observations     : 40501
-- Excluded observations         : 74
-- Paired completeness (%)       : 99.8176
-- Pearson correlation           : 0.1394
-- Kelvin correlation            : 0.1394
-- Celsius correlation           : 0.1394
-- Minimum scenario correlation  : 0.1390
-- Maximum scenario correlation  : 0.1417
-- Maximum absolute change       : 0.002327
-- Combined flag exclusions      : 60
-- Coefficient of determination  : 0.0194
-- Explained variance (%)        : 1.9424
-- Relationship direction        : Positive
-- Relationship strength         : Weak
--
-- All results match the original analytical outputs.
--
-- ------------------------------------------------------------
-- 8.3 DATABASE IDENTITY AND INTEGRITY VERIFICATION
-- ------------------------------------------------------------
--
-- Verification Command:
-- PRAGMA database_list;
--
-- Confirmed Database:
-- traffic_reproducibility_test.db
--
-- Database Identity Verification: PASS
--
-- Verification Command:
-- PRAGMA quick_check;
--
-- Result:
-- ok
--
-- Database Integrity Verification: PASS
--
-- All analytical queries were executed in read-only
-- mode without modifying underlying records.
--
-- No Write Changes operation was required.
--
-- ------------------------------------------------------------
-- 8.4 VERIFICATION LIMITATIONS
-- ------------------------------------------------------------
--
-- Reproducibility verification was performed at the
-- analytical output level and documented precision.
--
-- A complete record-by-record database comparison
-- was not performed.
--
-- Independent verification using a separate
-- statistical engine was not performed.
--
-- Database integrity verification does not establish
-- the semantic accuracy of every observation.
--
-- ------------------------------------------------------------
-- 8.5 VERIFICATION CONCLUSION
-- ------------------------------------------------------------
--
-- All five analytical queries were successfully
-- reproduced against the reconstructed database.
--
-- All nine analytical output rows and 59 reported
-- output values match the original results.
--
-- The Pearson correlation coefficient, relationship
-- classification, temperature unit consistency and
-- sensitivity analysis results were reproduced.
--
-- Database identity and integrity verification
-- were completed successfully.
--
-- Overall Reproducibility Verification: PASS
--


-- ============================================================
-- SECTION 9: COMPLETION STATUS
-- ============================================================
--
-- Analysis Objectives and Methodology : Completed
-- Paired Observation Validation       : Completed
-- Pearson Correlation Calculation     : Completed
-- Temperature Unit Consistency        : Completed
-- Correlation Sensitivity Analysis    : Completed
-- Relationship Direction              : Completed
-- Relationship Strength               : Completed
-- Correlation Versus Causation         : Completed
-- Consolidated Analytical Results     : Completed
-- Markdown Documentation              : Completed
-- SQL Consolidation                   : Completed
-- Reproducibility Verification        : Completed
-- Git Version Control and Publication : Ready for Publication
--

-- ============================================================
-- END OF SQL SCRIPT
-- ============================================================
--
-- Smart City Traffic Intelligence
-- From Data Analytics to AI-Powered Mobility
--
-- Part 1 - Task 2.2 - Correlation Analysis
--
-- ============================================================
