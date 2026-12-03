
-- ============================================================
-- SMART CITY TRAFFIC ANALYTICS AND PREDICTION
-- ============================================================
--
-- File: 11_basic_probability_analysis.sql
-- Project Component: Part 1 - Data Analytics
-- Assessment Task: Task 3.1 - Basic Probability Analysis
-- Dataset: Metro Interstate Traffic Volume
-- Database: traffic.db
-- Source Table: traffic_volume_hourly
-- Database Engine: SQLite
-- Analytical Tool: DB Browser for SQLite
-- Documentation: docs/06_basic_probability_analysis.md
-- Query Range: SQL 104 - SQL 111
-- Date: 3 December 2026
--
-- Status:
-- Analytical Results Validated
-- Reproducibility Verification Completed
--
-- ============================================================
-- SECTION 1: ANALYSIS OBJECTIVES
-- ============================================================
--
-- 1.1 Mandatory Assessment Requirements
--
-- Calculate:
--
--   1. P(Congestion)
--   2. P(Clear Weather)
--   3. P(Congestion AND Clear Weather)
--
-- Congestion is defined as:
--
--   traffic_volume > 5500
--
-- 1.2 Supplementary Analytical Objectives
--
--   - Validate dataset readiness.
--   - Assess weather category distributions.
--   - Establish consistent weather classifications.
--   - Validate congestion threshold classification.
--   - Reconcile eligible analytical populations.
--   - Assess probability sensitivity to anomaly exclusions.
--   - Assess alternative clear weather classifications.
--   - Establish paired marginal probabilities.
--   - Support subsequent independence analysis.
--   - Support reproducible analytical execution.
--
-- ============================================================
-- SECTION 2: DATASET AND ANALYTICAL METHODOLOGY
-- ============================================================
--
-- 2.1 Dataset Information
--
-- Total hourly observations:        40575
-- Valid traffic observations:       40575
-- Valid weather observations:       40501
-- Valid paired observations:        40501
-- Missing weather observations:        74
--
-- Earliest observation: 2012-10-02 09:00:00
-- Latest observation:   2018-09-30 23:00:00
--
-- Expected continuous hourly timeline: 52551
-- Observed hours:                      40575
-- Unobserved hours:                    11976
-- Temporal completeness:             77.2107%
--
-- Unit of analysis:
-- One observed hourly record.
--
-- Missing timestamps are not reconstructed or imputed.
--
-- ------------------------------------------------------------
-- 2.2 Analytical Variables
-- ------------------------------------------------------------
--
-- date_time
-- traffic_volume
-- weather_main
-- traffic_volume_anomaly
-- weather_data_anomaly
--
-- ------------------------------------------------------------
-- 2.3 Congestion Classification
-- ------------------------------------------------------------
--
-- Congested:
--     traffic_volume > 5500
--
-- Non-congested:
--     traffic_volume <= 5500
--
-- Missing traffic:
--     traffic_volume IS NULL
--
-- Observations containing exactly 5500 vehicles are
-- classified as non-congested.
--
-- ------------------------------------------------------------
-- 2.4 Primary Weather Classification
-- ------------------------------------------------------------
--
-- Strict clear weather:
--     weather_main = 'Clear'
--
-- Non-clear weather:
--     Available weather classifications other than
--     exclusively Clear.
--
-- Missing weather:
--     NULL or blank weather classification.
--
-- Mixed clear and cloudy observations are classified
-- as non-clear under the primary definition.
--
-- ------------------------------------------------------------
-- 2.5 Alternative Weather Classification
-- ------------------------------------------------------------
--
-- Inclusive clear weather:
--
--     INSTR(
--         ',' || weather_main || ',',
--         ',Clear,'
--     ) > 0
--
-- Eligible categories:
--
--     Clear
--     Clouds,Clear
--     Clear,Clouds
--
-- The inclusive classification is evaluated through
-- sensitivity analysis.
--
-- Exact token matching prevents unrestricted
-- substring matching.
--
-- ------------------------------------------------------------
-- 2.6 Probability Methodology
-- ------------------------------------------------------------
--
-- Empirical probability:
--
--     P(A) = N(A) / N
--
-- Each eligible hourly observation contributes equally
-- to the probability calculation.
--
-- Traffic volume is not used as a probability weight.
--
-- Available-case denominators:
--
-- P(Congestion):
--     Valid traffic observations = 40575
--
-- P(Clear Weather):
--     Valid weather observations = 40501
--
-- P(Congestion AND Clear Weather):
--     Valid paired observations = 40501
--
-- Paired P(Congestion):
--     Valid paired observations = 40501
--
-- Paired P(Clear Weather):
--     Valid paired observations = 40501
--
-- Missing weather observations are excluded from
-- weather-dependent calculations.
--
-- Missing weather is not interpreted as non-clear.
--
-- ------------------------------------------------------------
-- 2.7 Independence Analysis Preparation
-- ------------------------------------------------------------
--
-- Subsequent independence assessment must use
-- probabilities calculated from the same population.
--
-- The standalone congestion probability must not
-- replace the paired congestion probability when
-- assessing independence.
--
-- Paired analytical population: 40501 observations.
--
-- ------------------------------------------------------------
-- 2.8 Anomaly Treatment
-- ------------------------------------------------------------
--
-- Eligible flagged observations are retained in the
-- primary analytical population.
--
-- Total flagged traffic observations: 46
-- Total flagged weather observations: 78
--
-- Flagged weather observations with available weather: 4
-- Flagged weather observations with missing weather:  74
--
-- Sensitivity analysis evaluates the impact of
-- excluding eligible flagged observations.
--
-- Temperature imputation flags are not separately
-- evaluated because temperature is not used in
-- the basic probability calculations.
--
-- ------------------------------------------------------------
-- 2.9 Numerical Precision
-- ------------------------------------------------------------
--
-- Observation counts: Integer
-- Probability: 6 decimal places
-- Probability percentage: 4 decimal places
-- Probability change: 6 decimal places
--
-- Probability changes are calculated using unrounded
-- intermediate probabilities.
--
-- Minor differences may occur when subtracting
-- displayed rounded probabilities.
--
-- ------------------------------------------------------------
-- 2.10 Database Modification Policy
-- ------------------------------------------------------------
--
-- All analytical queries are read-only.
--
-- No INSERT, UPDATE, DELETE, ALTER, DROP or CREATE
-- statements are required.
--
-- Source records, tables and anomaly flags remain
-- unchanged.
--
-- No Write Changes operation is required.
--
-- ============================================================
-- SECTION 3: DATASET READINESS AND WEATHER CLASSIFICATION
-- ============================================================


-- ============================================================
-- SQL 104: Probability Dataset Readiness Validation
-- ============================================================
--
-- Objective:
-- Validate the completeness and suitability of the
-- hourly dataset for probability analysis.
--
-- Expected output:
-- 1 row, 13 columns.
--
-- Expected results:
--
-- total_hourly_records              = 40575
-- unique_hourly_records             = 40575
-- available_traffic_observations    = 40575
-- missing_traffic_observations      = 0
-- available_weather_observations    = 40501
-- missing_weather_observations      = 74
-- blank_weather_observations        = 0
-- valid_paired_observations         = 40501
-- multi_weather_observations        = 5348
-- flagged_traffic_observations      = 46
-- flagged_weather_observations      = 78
-- earliest_observation              = 2012-10-02 09:00:00
-- latest_observation                = 2018-09-30 23:00:00
--
-- Primary database validation: PASS
-- ============================================================

SELECT
    COUNT(*) AS total_hourly_records,

    COUNT(DISTINCT date_time)
        AS unique_hourly_records,

    COUNT(traffic_volume)
        AS available_traffic_observations,

    SUM(
        CASE WHEN traffic_volume IS NULL
        THEN 1 ELSE 0 END
    ) AS missing_traffic_observations,

    COUNT(weather_main)
        AS available_weather_observations,

    SUM(
        CASE WHEN weather_main IS NULL
        THEN 1 ELSE 0 END
    ) AS missing_weather_observations,

    SUM(
        CASE
            WHEN weather_main IS NOT NULL
            AND TRIM(weather_main) = ''
            THEN 1 ELSE 0
        END
    ) AS blank_weather_observations,

    SUM(
        CASE
            WHEN traffic_volume IS NOT NULL
            AND weather_main IS NOT NULL
            AND TRIM(weather_main) <> ''
            THEN 1 ELSE 0
        END
    ) AS valid_paired_observations,

    SUM(
        CASE WHEN weather_main LIKE '%,%'
        THEN 1 ELSE 0 END
    ) AS multi_weather_observations,

    SUM(
        CASE WHEN traffic_volume_anomaly = 1
        THEN 1 ELSE 0 END
    ) AS flagged_traffic_observations,

    SUM(
        CASE WHEN weather_data_anomaly = 1
        THEN 1 ELSE 0 END
    ) AS flagged_weather_observations,

    MIN(date_time) AS earliest_observation,

    MAX(date_time) AS latest_observation

FROM traffic_volume_hourly;


-- ============================================================
-- SQL 105: Weather Category Distribution
-- ============================================================
--
-- Objective:
-- Assess the distribution of stored weather categories
-- and identify mixed clear weather observations.
--
-- Expected output:
-- 236 rows, 6 columns.
--
-- Expected aggregate results:
--
-- Total observations:           40575
-- Single weather observations:  35153
-- Multiple weather observations: 5348
-- Missing weather observations:     74
-- Congested observations:        6107
-- Flagged weather observations:    78
--
-- Principal categories:
--
-- Category       Count     Percentage   Congested   Flagged
-- Clouds         15042     37.0721      2582        3
-- Clear          13365     32.9390      1762        1
-- Rain            2628      6.4769       419        0
-- Mist            1936      4.7714       335        0
-- Snow            1248      3.0758       142        0
--
-- Clear weather categories:
--
-- Clear          13365     1762 congested
-- Clouds,Clear       4        1 congested
-- Clear,Clouds       2        0 congested
--
-- Inclusive clear observations: 13371
-- Inclusive joint observations:  1763
--
-- Missing weather category:
--
-- Observations:         74
-- Percentage:       0.1824
-- Congested:             3
-- Flagged weather:      74
--
-- Different ordering of comma-separated weather
-- categories may represent equivalent combinations.
--
-- The 236 rows represent distinct stored classifications,
-- including the missing weather category.
--
-- Primary database validation: PASS
-- ============================================================

SELECT
    COALESCE(weather_main, 'Missing')
        AS weather_category,

    COUNT(*) AS hourly_observations,

    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM traffic_volume_hourly),
        4
    ) AS percentage_of_total,

    CASE
        WHEN weather_main IS NULL
            THEN 'Missing Weather'
        WHEN weather_main LIKE '%,%'
            THEN 'Multiple Weather Conditions'
        ELSE 'Single Weather Condition'
    END AS weather_classification,

    SUM(
        CASE WHEN traffic_volume > 5500
        THEN 1 ELSE 0 END
    ) AS congested_observations,

    SUM(
        CASE WHEN weather_data_anomaly = 1
        THEN 1 ELSE 0 END
    ) AS flagged_weather_observations

FROM traffic_volume_hourly

GROUP BY weather_main

ORDER BY hourly_observations DESC,
         weather_category ASC;


-- ============================================================
-- SECTION 4: CONGESTION CLASSIFICATION VALIDATION
-- ============================================================


-- ============================================================
-- SQL 106: Congestion Classification Validation
-- ============================================================
--
-- Objective:
-- Validate congestion threshold implementation and
-- reconcile the complete observed traffic population.
--
-- Expected output:
-- 1 row, 11 columns.
--
-- Expected results:
--
-- total_hourly_records               = 40575
-- valid_traffic_observations         = 40575
-- congested_observations             = 6107
-- non_congested_observations         = 34468
-- threshold_boundary_observations    = 7
-- missing_traffic_observations       = 0
-- flagged_congested_observations     = 0
-- flagged_non_congested_observations = 46
-- congested_with_available_weather   = 6104
-- congested_with_missing_weather     = 3
-- classification_validation          = PASS
--
-- Reconciliation:
--
-- 6107 + 34468 = 40575
-- 6104 + 3 = 6107
--
-- Primary database validation: PASS
-- ============================================================

SELECT
    COUNT(*) AS total_hourly_records,

    COUNT(traffic_volume)
        AS valid_traffic_observations,

    SUM(
        CASE WHEN traffic_volume > 5500
        THEN 1 ELSE 0 END
    ) AS congested_observations,

    SUM(
        CASE WHEN traffic_volume <= 5500
        THEN 1 ELSE 0 END
    ) AS non_congested_observations,

    SUM(
        CASE WHEN traffic_volume = 5500
        THEN 1 ELSE 0 END
    ) AS threshold_boundary_observations,

    SUM(
        CASE WHEN traffic_volume IS NULL
        THEN 1 ELSE 0 END
    ) AS missing_traffic_observations,

    SUM(
        CASE
            WHEN traffic_volume > 5500
            AND traffic_volume_anomaly = 1
            THEN 1 ELSE 0 END
    ) AS flagged_congested_observations,

    SUM(
        CASE
            WHEN traffic_volume <= 5500
            AND traffic_volume_anomaly = 1
            THEN 1 ELSE 0 END
    ) AS flagged_non_congested_observations,

    SUM(
        CASE
            WHEN traffic_volume > 5500
            AND weather_main IS NOT NULL
            AND TRIM(weather_main) <> ''
            THEN 1 ELSE 0 END
    ) AS congested_with_available_weather,

    SUM(
        CASE
            WHEN traffic_volume > 5500
            AND (
                weather_main IS NULL
                OR TRIM(weather_main) = ''
            )
            THEN 1 ELSE 0 END
    ) AS congested_with_missing_weather,

    CASE
        WHEN COUNT(traffic_volume) =
            SUM(
                CASE WHEN traffic_volume > 5500
                THEN 1 ELSE 0 END
            )
            +
            SUM(
                CASE WHEN traffic_volume <= 5500
                THEN 1 ELSE 0 END
            )
        THEN 'PASS'
        ELSE 'FAIL'
    END AS classification_validation

FROM traffic_volume_hourly;


-- ============================================================
-- SECTION 5: MANDATORY PROBABILITY CALCULATIONS
-- ============================================================


-- ============================================================
-- SQL 107: Probability of Congestion
-- ============================================================
--
-- Objective:
-- Calculate the empirical probability of congestion
-- using all valid traffic observations.
--
-- Formula:
--
-- P(C) = N(C) / N
--
-- Calculation:
--
-- P(C) = 6107 / 40575
-- P(C) = 0.150511
-- P(C) = 15.0511%
--
-- Expected output:
-- 1 row, 8 columns.
--
-- Expected results:
--
-- valid_observations             = 40575
-- congested_observations         = 6107
-- non_congested_observations     = 34468
-- probability_of_congestion      = 0.150511
-- congestion_percentage          = 15.0511
-- probability_of_non_congestion  = 0.849489
-- non_congestion_percentage      = 84.9489
-- probability_validation         = PASS
--
-- Complementary probability:
--
-- 0.150511 + 0.849489 = 1.000000
--
-- Interpretation:
-- Approximately 15.05% of observed hours experienced
-- traffic congestion.
--
-- Primary database validation: PASS
-- ============================================================

WITH congestion_counts AS (
    SELECT
        COUNT(traffic_volume) AS valid_observations,

        SUM(
            CASE WHEN traffic_volume > 5500
            THEN 1 ELSE 0 END
        ) AS congested_observations,

        SUM(
            CASE WHEN traffic_volume <= 5500
            THEN 1 ELSE 0 END
        ) AS non_congested_observations

    FROM traffic_volume_hourly
)

SELECT
    valid_observations,

    congested_observations,

    non_congested_observations,

    ROUND(
        1.0 * congested_observations /
        NULLIF(valid_observations, 0),
        6
    ) AS probability_of_congestion,

    ROUND(
        100.0 * congested_observations /
        NULLIF(valid_observations, 0),
        4
    ) AS congestion_percentage,

    ROUND(
        1.0 * non_congested_observations /
        NULLIF(valid_observations, 0),
        6
    ) AS probability_of_non_congestion,

    ROUND(
        100.0 * non_congested_observations /
        NULLIF(valid_observations, 0),
        4
    ) AS non_congestion_percentage,

    CASE
        WHEN valid_observations > 0
        AND congested_observations
            + non_congested_observations
            = valid_observations
        THEN 'PASS'
        ELSE 'FAIL'
    END AS probability_validation

FROM congestion_counts;


-- ============================================================
-- SQL 108: Probability of Clear Weather
-- ============================================================
--
-- Objective:
-- Calculate the empirical probability of exclusively
-- clear weather using available weather observations.
--
-- Formula:
--
-- P(W) = N(W) / N_weather
--
-- Calculation:
--
-- P(W) = 13365 / 40501
-- P(W) = 0.329992
-- P(W) = 32.9992%
--
-- Expected output:
-- 1 row, 10 columns.
--
-- Expected results:
--
-- total_hourly_records              = 40575
-- valid_weather_observations        = 40501
-- missing_weather_observations      = 74
-- clear_weather_observations        = 13365
-- non_clear_weather_observations    = 27136
-- probability_of_clear_weather      = 0.329992
-- clear_weather_percentage          = 32.9992
-- probability_of_non_clear_weather  = 0.670008
-- non_clear_weather_percentage      = 67.0008
-- probability_validation            = PASS
--
-- Reconciliation:
--
-- 13365 + 27136 = 40501
-- 40501 + 74 = 40575
--
-- Complementary probability:
--
-- 0.329992 + 0.670008 = 1.000000
--
-- Interpretation:
-- Approximately one-third of observed hours with
-- available weather information experienced
-- exclusively clear weather.
--
-- Primary database validation: PASS
-- ============================================================

WITH weather_counts AS (
    SELECT
        COUNT(*) AS total_hourly_records,

        SUM(
            CASE
                WHEN weather_main IS NOT NULL
                AND TRIM(weather_main) <> ''
                THEN 1 ELSE 0
            END
        ) AS valid_weather_observations,

        SUM(
            CASE
                WHEN weather_main IS NULL
                OR TRIM(weather_main) = ''
                THEN 1 ELSE 0
            END
        ) AS missing_weather_observations,

        SUM(
            CASE WHEN weather_main = 'Clear'
            THEN 1 ELSE 0 END
        ) AS clear_weather_observations,

        SUM(
            CASE
                WHEN weather_main IS NOT NULL
                AND TRIM(weather_main) <> ''
                AND weather_main <> 'Clear'
                THEN 1 ELSE 0
            END
        ) AS non_clear_weather_observations

    FROM traffic_volume_hourly
)

SELECT
    total_hourly_records,

    valid_weather_observations,

    missing_weather_observations,

    clear_weather_observations,

    non_clear_weather_observations,

    ROUND(
        1.0 * clear_weather_observations /
        NULLIF(valid_weather_observations, 0),
        6
    ) AS probability_of_clear_weather,

    ROUND(
        100.0 * clear_weather_observations /
        NULLIF(valid_weather_observations, 0),
        4
    ) AS clear_weather_percentage,

    ROUND(
        1.0 * non_clear_weather_observations /
        NULLIF(valid_weather_observations, 0),
        6
    ) AS probability_of_non_clear_weather,

    ROUND(
        100.0 * non_clear_weather_observations /
        NULLIF(valid_weather_observations, 0),
        4
    ) AS non_clear_weather_percentage,

    CASE
        WHEN valid_weather_observations > 0
        AND clear_weather_observations
            + non_clear_weather_observations
            = valid_weather_observations
        AND valid_weather_observations
            + missing_weather_observations
            = total_hourly_records
        THEN 'PASS'
        ELSE 'FAIL'
    END AS probability_validation

FROM weather_counts;


-- ============================================================
-- SQL 109: Joint Probability of Congestion and Clear Weather
-- ============================================================
--
-- Objective:
-- Calculate the empirical probability that congestion
-- and exclusively clear weather occur during the
-- same observed hour.
--
-- Formula:
--
-- P(C AND W) = N(C AND W) / N_paired
--
-- Calculation:
--
-- P(C AND W) = 1762 / 40501
-- P(C AND W) = 0.043505
-- P(C AND W) = 4.3505%
--
-- Expected output:
-- 1 row, 11 columns.
--
-- Expected results:
--
-- valid_paired_observations          = 40501
-- excluded_observations              = 74
-- congested_observations             = 6104
-- clear_weather_observations         = 13365
-- joint_observations                 = 1762
-- non_joint_observations             = 38739
-- joint_probability                  = 0.043505
-- joint_probability_percentage       = 4.3505
-- paired_congestion_probability      = 0.150712
-- paired_clear_weather_probability   = 0.329992
-- probability_validation             = PASS
--
-- Contingency table:
--
-- Classification     Clear    Non-Clear    Total
-- Congested           1762         4342     6104
-- Non-Congested      11603        22794    34397
-- Total              13365        27136    40501
--
-- Joint probability bounds:
--
-- P(C AND W) <= P(C)
-- P(C AND W) <= P(W)
--
-- The lower joint probability bound is also
-- validated using corresponding event counts.
--
-- Interpretation:
-- Approximately 4.35% of paired observations
-- experienced both congestion and exclusively
-- clear weather.
--
-- This result does not establish causation.
--
-- Primary database validation: PASS
-- ============================================================

WITH paired_observations AS (
    SELECT
        traffic_volume,
        weather_main
    FROM traffic_volume_hourly
    WHERE traffic_volume IS NOT NULL
      AND weather_main IS NOT NULL
      AND TRIM(weather_main) <> ''
),

joint_counts AS (
    SELECT
        COUNT(*) AS valid_paired_observations,

        SUM(
            CASE WHEN traffic_volume > 5500
            THEN 1 ELSE 0 END
        ) AS congested_observations,

        SUM(
            CASE WHEN weather_main = 'Clear'
            THEN 1 ELSE 0 END
        ) AS clear_weather_observations,

        SUM(
            CASE
                WHEN traffic_volume > 5500
                AND weather_main = 'Clear'
                THEN 1 ELSE 0
            END
        ) AS joint_observations

    FROM paired_observations
)

SELECT
    valid_paired_observations,

    (SELECT COUNT(*) FROM traffic_volume_hourly)
        - valid_paired_observations
        AS excluded_observations,

    congested_observations,

    clear_weather_observations,

    joint_observations,

    valid_paired_observations - joint_observations
        AS non_joint_observations,

    ROUND(
        1.0 * joint_observations /
        NULLIF(valid_paired_observations, 0),
        6
    ) AS joint_probability,

    ROUND(
        100.0 * joint_observations /
        NULLIF(valid_paired_observations, 0),
        4
    ) AS joint_probability_percentage,

    ROUND(
        1.0 * congested_observations /
        NULLIF(valid_paired_observations, 0),
        6
    ) AS paired_congestion_probability,

    ROUND(
        1.0 * clear_weather_observations /
        NULLIF(valid_paired_observations, 0),
        6
    ) AS paired_clear_weather_probability,

    CASE
        WHEN valid_paired_observations > 0
        AND joint_observations >= 0
        AND joint_observations <= congested_observations
        AND joint_observations <= clear_weather_observations
        AND congested_observations <= valid_paired_observations
        AND clear_weather_observations <= valid_paired_observations
        AND joint_observations >=
            congested_observations
            + clear_weather_observations
            - valid_paired_observations
        THEN 'PASS'
        ELSE 'FAIL'
    END AS probability_validation

FROM joint_counts;


-- ============================================================
-- SECTION 6: PROBABILITY SENSITIVITY ANALYSIS
-- ============================================================


-- ============================================================
-- SQL 110: Probability Sensitivity Analysis
-- ============================================================
--
-- Objective:
-- Evaluate the sensitivity of probability estimates
-- to anomaly exclusions and alternative weather
-- classifications.
--
-- Scenarios:
--
-- 1. All Paired Observations
-- 2. Traffic Anomalies Excluded
-- 3. Weather Anomalies Excluded
-- 4. All Anomalies Excluded
-- 5. Inclusive Clear Weather
--
-- All scenarios use the paired analytical population
-- as the baseline.
--
-- Expected output:
-- 5 rows, 12 columns.
--
-- Expected observation counts:
--
-- Scenario                    Count   Excluded
-- All Paired Observations     40501          0
-- Traffic Anomalies Excluded  40455         46
-- Weather Anomalies Excluded  40497          4
-- All Anomalies Excluded      40451         50
-- Inclusive Clear Weather     40501          0
--
-- Expected event counts:
--
-- Scenario                    Congested  Clear  Joint
-- All Paired Observations          6104  13365   1762
-- Traffic Anomalies Excluded       6104  13349   1762
-- Weather Anomalies Excluded       6103  13364   1762
-- All Anomalies Excluded           6103  13348   1762
-- Inclusive Clear Weather          6104  13371   1763
--
-- Expected probabilities:
--
-- Scenario                    P(C)      P(W)      P(C AND W)
-- All Paired Observations     0.150712  0.329992  0.043505
-- Traffic Anomalies Excluded  0.150884  0.329972  0.043555
-- Weather Anomalies Excluded  0.150703  0.330000  0.043509
-- All Anomalies Excluded      0.150874  0.329979  0.043559
-- Inclusive Clear Weather     0.150712  0.330140  0.043530
--
-- Expected signed probability changes:
--
-- Scenario                    C Change   W Change   Joint Change
-- All Paired Observations     0.000000   0.000000   0.000000
-- Traffic Anomalies Excluded  0.000171  -0.000020   0.000049
-- Weather Anomalies Excluded -0.000010   0.000008   0.000004
-- All Anomalies Excluded      0.000162  -0.000012   0.000054
-- Inclusive Clear Weather     0.000000   0.000148   0.000025
--
-- Maximum absolute probability changes:
--
-- Congestion:    0.000171
-- Clear weather: 0.000148
-- Joint:         0.000054
--
-- Maximum absolute percentage point changes:
--
-- Congestion:    0.0171
-- Clear weather: 0.0148
-- Joint:         0.0054
--
-- Combined anomaly exclusions:
--
-- 50 / 40501 * 100 = approximately 0.1235%
--
-- The two anomaly categories do not overlap within
-- the paired analytical population.
--
-- Interpretation:
--
-- All tested probability changes remain below
-- 0.02 percentage points.
--
-- The primary analytical methodology is retained.
--
-- Sensitivity results demonstrate stability under
-- the tested alternatives, not the absence of
-- other data quality or sampling issues.
--
-- Scientific notation returned by SQLite is
-- numerically equivalent to the decimal values
-- documented above.
--
-- Primary database validation: PASS
-- ============================================================

WITH paired_observations AS (
    SELECT
        traffic_volume,
        weather_main,
        traffic_volume_anomaly,
        weather_data_anomaly,

        CASE WHEN traffic_volume > 5500
            THEN 1 ELSE 0
        END AS is_congested,

        CASE WHEN weather_main = 'Clear'
            THEN 1 ELSE 0
        END AS is_clear_strict,

        CASE
            WHEN INSTR(
                ',' || weather_main || ',',
                ',Clear,'
            ) > 0
            THEN 1 ELSE 0
        END AS is_clear_inclusive

    FROM traffic_volume_hourly

    WHERE traffic_volume IS NOT NULL
      AND weather_main IS NOT NULL
      AND TRIM(weather_main) <> ''
),

scenarios AS (
    SELECT
        1 AS scenario_id,
        'All Paired Observations' AS analysis_scope,
        is_congested,
        is_clear_strict AS is_clear
    FROM paired_observations

    UNION ALL

    SELECT
        2,
        'Traffic Anomalies Excluded',
        is_congested,
        is_clear_strict
    FROM paired_observations
    WHERE traffic_volume_anomaly = 0

    UNION ALL

    SELECT
        3,
        'Weather Anomalies Excluded',
        is_congested,
        is_clear_strict
    FROM paired_observations
    WHERE weather_data_anomaly = 0

    UNION ALL

    SELECT
        4,
        'All Anomalies Excluded',
        is_congested,
        is_clear_strict
    FROM paired_observations
    WHERE traffic_volume_anomaly = 0
      AND weather_data_anomaly = 0

    UNION ALL

    SELECT
        5,
        'Inclusive Clear Weather',
        is_congested,
        is_clear_inclusive
    FROM paired_observations
),

scenario_counts AS (
    SELECT
        scenario_id,
        analysis_scope,

        COUNT(*) AS observation_count,

        SUM(is_congested)
            AS congested_observations,

        SUM(is_clear)
            AS clear_weather_observations,

        SUM(is_congested * is_clear)
            AS joint_observations

    FROM scenarios

    GROUP BY
        scenario_id,
        analysis_scope
),

probabilities AS (
    SELECT
        *,

        1.0 * congested_observations /
            NULLIF(observation_count, 0)
            AS congestion_probability,

        1.0 * clear_weather_observations /
            NULLIF(observation_count, 0)
            AS clear_weather_probability,

        1.0 * joint_observations /
            NULLIF(observation_count, 0)
            AS joint_probability

    FROM scenario_counts
),

baseline AS (
    SELECT
        observation_count AS baseline_count,

        congestion_probability
            AS baseline_congestion_probability,

        clear_weather_probability
            AS baseline_clear_weather_probability,

        joint_probability
            AS baseline_joint_probability

    FROM probabilities
    WHERE scenario_id = 1
)

SELECT
    analysis_scope,

    observation_count,

    baseline_count - observation_count
        AS excluded_observations,

    congested_observations,

    clear_weather_observations,

    joint_observations,

    ROUND(congestion_probability, 6)
        AS congestion_probability,

    ROUND(clear_weather_probability, 6)
        AS clear_weather_probability,

    ROUND(joint_probability, 6)
        AS joint_probability,

    ROUND(
        congestion_probability
        - baseline_congestion_probability,
        6
    ) AS congestion_probability_change,

    ROUND(
        clear_weather_probability
        - baseline_clear_weather_probability,
        6
    ) AS clear_weather_probability_change,

    ROUND(
        joint_probability
        - baseline_joint_probability,
        6
    ) AS joint_probability_change

FROM probabilities

CROSS JOIN baseline

ORDER BY scenario_id;


-- ============================================================
-- SECTION 7: CONSOLIDATED PROBABILITY RESULTS
-- ============================================================


-- ============================================================
-- SQL 111: Consolidated Probability Analysis
-- ============================================================
--
-- Objective:
-- Consolidate mandatory probability calculations and
-- supplementary paired marginal probabilities.
--
-- Expected output:
-- 5 rows, 8 columns.
--
-- Expected results:
--
-- Metric: P(Congestion)
-- Scope: Valid Traffic Observations
-- Event count: 6107
-- Observation count: 40575
-- Excluded observations: 0
-- Probability: 0.150511
-- Percentage: 15.0511
-- Validation: PASS
--
-- Metric: P(Clear Weather)
-- Scope: Valid Weather Observations
-- Event count: 13365
-- Observation count: 40501
-- Excluded observations: 74
-- Probability: 0.329992
-- Percentage: 32.9992
-- Validation: PASS
--
-- Metric: P(Congestion AND Clear Weather)
-- Scope: Valid Paired Observations
-- Event count: 1762
-- Observation count: 40501
-- Excluded observations: 74
-- Probability: 0.043505
-- Percentage: 4.3505
-- Validation: PASS
--
-- Metric: P(Congestion) - Paired
-- Scope: Valid Paired Observations
-- Event count: 6104
-- Observation count: 40501
-- Excluded observations: 74
-- Probability: 0.150712
-- Percentage: 15.0712
-- Validation: PASS
--
-- Metric: P(Clear Weather) - Paired
-- Scope: Valid Paired Observations
-- Event count: 13365
-- Observation count: 40501
-- Excluded observations: 74
-- Probability: 0.329992
-- Percentage: 32.9992
-- Validation: PASS
--
-- All 40 consolidated output values were reconciled
-- against the expected analytical results.
--
-- Primary database validation: PASS
-- ============================================================

WITH analytical_counts AS (
    SELECT
        COUNT(*) AS total_hourly_records,

        COUNT(traffic_volume)
            AS valid_traffic_observations,

        SUM(
            CASE
                WHEN weather_main IS NOT NULL
                AND TRIM(weather_main) <> ''
                THEN 1 ELSE 0
            END
        ) AS valid_weather_observations,

        SUM(
            CASE
                WHEN traffic_volume IS NOT NULL
                AND weather_main IS NOT NULL
                AND TRIM(weather_main) <> ''
                THEN 1 ELSE 0
            END
        ) AS valid_paired_observations,

        SUM(
            CASE WHEN traffic_volume > 5500
            THEN 1 ELSE 0 END
        ) AS congested_observations,

        SUM(
            CASE WHEN weather_main = 'Clear'
            THEN 1 ELSE 0 END
        ) AS clear_weather_observations,

        SUM(
            CASE
                WHEN traffic_volume > 5500
                AND weather_main IS NOT NULL
                AND TRIM(weather_main) <> ''
                THEN 1 ELSE 0
            END
        ) AS paired_congested_observations,

        SUM(
            CASE
                WHEN traffic_volume IS NOT NULL
                AND weather_main = 'Clear'
                THEN 1 ELSE 0
            END
        ) AS paired_clear_observations,

        SUM(
            CASE
                WHEN traffic_volume > 5500
                AND weather_main = 'Clear'
                THEN 1 ELSE 0
            END
        ) AS joint_observations

    FROM traffic_volume_hourly
),

probability_metrics AS (
    SELECT
        1 AS metric_id,
        'P(Congestion)' AS probability_metric,
        'Valid Traffic Observations' AS analytical_scope,
        congested_observations AS event_count,
        valid_traffic_observations AS observation_count,
        total_hourly_records - valid_traffic_observations
            AS excluded_observations
    FROM analytical_counts

    UNION ALL

    SELECT
        2,
        'P(Clear Weather)',
        'Valid Weather Observations',
        clear_weather_observations,
        valid_weather_observations,
        total_hourly_records - valid_weather_observations
    FROM analytical_counts

    UNION ALL

    SELECT
        3,
        'P(Congestion AND Clear Weather)',
        'Valid Paired Observations',
        joint_observations,
        valid_paired_observations,
        total_hourly_records - valid_paired_observations
    FROM analytical_counts

    UNION ALL

    SELECT
        4,
        'P(Congestion) - Paired',
        'Valid Paired Observations',
        paired_congested_observations,
        valid_paired_observations,
        total_hourly_records - valid_paired_observations
    FROM analytical_counts

    UNION ALL

    SELECT
        5,
        'P(Clear Weather) - Paired',
        'Valid Paired Observations',
        paired_clear_observations,
        valid_paired_observations,
        total_hourly_records - valid_paired_observations
    FROM analytical_counts
)

SELECT
    probability_metric,

    analytical_scope,

    event_count,

    observation_count,

    excluded_observations,

    ROUND(
        1.0 * event_count /
        NULLIF(observation_count, 0),
        6
    ) AS probability,

    ROUND(
        100.0 * event_count /
        NULLIF(observation_count, 0),
        4
    ) AS probability_percentage,

    CASE
        WHEN observation_count > 0
        AND event_count BETWEEN 0 AND observation_count
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM probability_metrics

ORDER BY metric_id;


-- ============================================================
-- SECTION 8: REPRODUCIBILITY VERIFICATION
-- ============================================================
--
-- 8.1 Verification Environment
--
-- Primary database:
--     traffic.db
--
-- Verification database:
--     traffic_reproducibility_test.db
--
-- Source table:
--     traffic_volume_hourly
--
-- Analytical tool:
--     DB Browser for SQLite
--
-- Verification workspace:
--     11_basic_probability_analysis_reproducibility.sqbpro
--
-- Expected query count: 8
-- Expected result rows: 251
--
-- ------------------------------------------------------------
-- 8.2 Analytical Query Register
-- ------------------------------------------------------------
--
-- SQL   Description                    Rows   Columns
-- 104   Dataset Readiness                 1        13
-- 105   Weather Category Distribution   236         6
-- 106   Congestion Classification         1        11
-- 107   Probability of Congestion         1         8
-- 108   Probability of Clear Weather      1        10
-- 109   Joint Probability                 1        11
-- 110   Probability Sensitivity           5        12
-- 111   Consolidated Results              5         8
--
-- Total analytical queries: 8
-- Total expected result rows: 251
--
-- ------------------------------------------------------------
-- 8.3 Verification Procedure
-- ------------------------------------------------------------
--
-- 1. Open traffic_reproducibility_test.db.
--
-- 2. Confirm the active database using:
--
--        PRAGMA database_list;
--
-- 3. Execute SQL 104 through SQL 111 individually.
--
-- 4. Reconcile each query output against the
--    documented primary database results.
--
-- 5. Compare the complete SQL 105 weather category
--    output against the original 236-row baseline.
--
-- 6. Confirm all observation counts, event counts,
--    probability estimates and sensitivity changes.
--
-- 7. Confirm database integrity using:
--
--        PRAGMA quick_check;
--
--    Expected result:
--
--        ok
--
-- 8. Confirm that analytical execution remains
--    read-only.
--
-- 9. Update the Markdown documentation and SQL
--    verification status.
--

-- ------------------------------------------------------------
-- 8.4 Reproducibility Verification Register
-- ------------------------------------------------------------
--
-- Verification date: 3 December 2026
--
-- SQL   Primary Validation   Reproducibility Status
-- 104   PASS                 PASS
-- 105   PASS                 PASS
-- 106   PASS                 PASS
-- 107   PASS                 PASS
-- 108   PASS                 PASS
-- 109   PASS                 PASS
-- 110   PASS                 PASS
-- 111   PASS                 PASS
--
-- SQL   Result Rows   Matching Output Values
-- 104             1                       13
-- 105           236                     1416
-- 106             1                       11
-- 107             1                        8
-- 108             1                       10
-- 109             1                       11
-- 110             5                       60
-- 111             5                       40
--
-- Total successfully reproduced queries: 8/8
-- Total matching result rows: 251/251
-- Total matching output values: 1569/1569
--
-- Query reproducibility rate: 100%
-- Output value matching rate: 100%
--
-- SQL 105 complete output comparison:
--     Byte-for-byte comparison: Identical
--     SHA-256 checksum comparison: Identical
--
-- SHA-256 checksum:
-- 4625d60dd301e0be8f62d65a785d4e384a62c9c4079f2aec518f0690919e32d9
--
-- Database identity verification:
--
--     PRAGMA database_list;
--
-- Confirmed database:
--     traffic_reproducibility_test.db
--
-- Verification status: PASS
--
-- Database integrity verification:
--
--     PRAGMA quick_check;
--
-- Result:
--     ok
--
-- Verification status: PASS
--
-- Read-only analytical execution: PASS
--
-- No database modifications or Write Changes
-- operations were required.
--
-- Overall reproducibility status: PASS
--

-- ------------------------------------------------------------
-- 8.5 Verification Limitations
-- ------------------------------------------------------------
--
-- Reproducibility verification evaluates whether
-- analytical outputs can be reproduced using the
-- reconstructed database.
--
-- Successful reproduction of aggregate results
-- does not establish complete row-level equivalence
-- between the primary and reconstructed databases.
--
-- Reproducibility verification does not constitute
-- independent validation using a separate statistical
-- engine.
--
-- ------------------------------------------------------------
-- 8.6 Analytical Limitations
-- ------------------------------------------------------------
--
-- Incomplete temporal coverage:
--
--     11976 expected hourly timestamps are unobserved.
--
-- Missing weather:
--
--     74 observations are excluded from
--     weather-dependent probability calculations.
--
-- Weather classification:
--
--     Strict clear weather classification is a
--     project-specific analytical convention.
--
-- Anomaly treatment:
--
--     Eligible flagged observations are retained.
--     Sensitivity analysis does not establish that
--     every retained observation is accurate.
--
-- Congestion threshold:
--
--     The assessment-defined traffic volume threshold
--     does not account for road capacity, speed or
--     travel time.
--
-- Temporal dependence:
--
--     Consecutive hourly observations may not be
--     statistically independent.
--
-- Confounding factors:
--
--     Hour of day, day of week, seasonality, holidays
--     and other factors are not controlled.
--
-- Causal interpretation:
--
--     Basic probability analysis does not establish
--     causation between weather and congestion.
--
-- Predictive interpretation:
--
--     Historical empirical probabilities are not
--     calibrated forecasts of future congestion.
--
-- ------------------------------------------------------------
-- 8.7 Current Verification Status
-- ------------------------------------------------------------
--
-- All eight analytical queries have been executed
-- and validated against the primary database.
--
-- Reproducibility verification against the
-- reconstructed database has been completed.
--
-- All 251 result rows and 1569 output values
-- matched at their reported precision.
--
-- Database identity and integrity verification
-- have been successfully completed.
--
-- Overall reproducibility status: PASS
--
-- ============================================================
-- SECTION 9: TASK COMPLETION STATUS
-- ============================================================
--
-- Analysis Objectives and Methodology:
--     Completed
--
-- Probability Dataset Readiness Validation:
--     Completed
--
-- Weather Category Assessment and Classification:
--     Completed
--
-- Congestion Classification Validation:
--     Completed
--
-- Probability of Congestion:
--     Completed
--
-- Probability of Clear Weather:
--     Completed
--
-- Joint Probability Calculation:
--     Completed
--
-- Probability Sensitivity Analysis:
--     Completed
--
-- Consolidated Results and Interpretation:
--     Completed
--
-- Markdown Documentation:
--     Completed
--
-- SQL Consolidation:
--     Completed
--
-- Reproducibility Verification:
--     Completed
--
-- Git Version Control and Publication:
--     Ready for Publication
--
-- ------------------------------------------------------------
-- FINAL ANALYTICAL SUMMARY
-- ------------------------------------------------------------
--
-- Mandatory probability calculations:
--
-- P(Congestion)                    = 0.150511
-- P(Clear Weather)                 = 0.329992
-- P(Congestion AND Clear Weather)  = 0.043505
--
-- Supplementary paired probabilities:
--
-- Paired P(Congestion)             = 0.150712
-- Paired P(Clear Weather)          = 0.329992
--
-- All tested sensitivity changes remain below
-- 0.02 percentage points.
--
-- The primary analytical methodology is retained.
--
-- These results establish the foundation for
-- Task 3.2:
--
--   - Conditional probability of clear weather.
--   - Conditional probability of high temperature.
--   - Independence assessment.
--   - Clear versus cloudy weather odds ratio.
--
-- All mandatory analytical requirements for
-- Task 3.1 have been addressed.
--
-- SQL consolidation and reproducibility
-- verification have been completed.
--
-- All analytical outputs have been successfully
-- reproduced against the reconstructed database.
--
-- The analytical documentation and consolidated
-- SQL script are ready for Git publication.
--
-- ============================================================
-- END OF SCRIPT
-- ============================================================
