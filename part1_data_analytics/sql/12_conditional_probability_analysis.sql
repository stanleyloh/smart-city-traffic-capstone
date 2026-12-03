-- ============================================================
-- SMART CITY TRAFFIC ANALYTICS CAPSTONE
-- File: 12_conditional_probability_analysis.sql
-- Part 1 / Task 3.2 - Conditional Probability Analysis
-- Source: traffic.db / traffic_volume_hourly
-- Documentation: docs/07_conditional_probability_analysis.md
-- Version: 1.0 | Date: 4 December 2026
-- Status: Analytical Results Validated
--         Reproducibility Verification Completed
-- ============================================================
-- Methodology: one observed hour; congestion > 5500; high temp > 292 K.
-- Strict Clear and Clouds; exclude missing relevant attributes.
-- Retain eligible flagged records in primary analysis.
-- Use common paired population for empirical independence.
-- Odds ratio: (a*d)/(b*c), Clouds reference; no causal inference.
-- Read-only; run each numbered query separately in DB Browser.
-- Reconstructed queries follow validated output schema and logic.
-- ============================================================

-- ============================================================
-- SQL 112: Conditional Probability Dataset Readiness
-- Expected output (tab-separated):
-- 40575	40575	6107	40501	40501	6104	6104	3	3	13365	15042	10527	46	78	10
-- ============================================================
SELECT
    COUNT(*) AS total_hourly_records,
    COUNT(traffic_volume) AS valid_traffic_observations,
    SUM(CASE WHEN traffic_volume > 5500 THEN 1 ELSE 0 END) AS congested_observations,
    SUM(CASE WHEN traffic_volume IS NOT NULL AND weather_main IS NOT NULL AND TRIM(weather_main) <> '' THEN 1 ELSE 0 END) AS weather_pairs,
    SUM(CASE WHEN traffic_volume IS NOT NULL AND temp IS NOT NULL THEN 1 ELSE 0 END) AS temperature_pairs,
    SUM(CASE WHEN traffic_volume > 5500 AND weather_main IS NOT NULL AND TRIM(weather_main) <> '' THEN 1 ELSE 0 END) AS weather_congested,
    SUM(CASE WHEN traffic_volume > 5500 AND temp IS NOT NULL THEN 1 ELSE 0 END) AS temperature_congested,
    SUM(CASE WHEN traffic_volume > 5500 AND NOT (weather_main IS NOT NULL AND TRIM(weather_main) <> '') THEN 1 ELSE 0 END) AS missing_weather_congested,
    SUM(CASE WHEN traffic_volume > 5500 AND temp IS NULL THEN 1 ELSE 0 END) AS missing_temperature_congested,
    SUM(CASE WHEN traffic_volume IS NOT NULL AND weather_main = 'Clear' THEN 1 ELSE 0 END) AS clear_observations,
    SUM(CASE WHEN traffic_volume IS NOT NULL AND weather_main = 'Clouds' THEN 1 ELSE 0 END) AS cloudy_observations,
    SUM(CASE WHEN traffic_volume IS NOT NULL AND temp > 292 THEN 1 ELSE 0 END) AS high_temperature_observations,
    SUM(CASE WHEN traffic_volume_anomaly = 1 THEN 1 ELSE 0 END) AS traffic_anomalies,
    SUM(CASE WHEN weather_data_anomaly = 1 THEN 1 ELSE 0 END) AS weather_anomalies,
    SUM(CASE WHEN temp_imputed = 1 THEN 1 ELSE 0 END) AS imputed_temperatures
FROM traffic_volume_hourly;

-- ============================================================
-- SQL 113: Probability of Clear Weather Given Congestion
-- Expected output (tab-separated):
-- 6107	6104	3	1762	4342	0.288663	28.8663	0.711337	71.1337	PASS
-- ============================================================
WITH counts AS (
 SELECT COUNT(*) AS total_congested,
        SUM(CASE WHEN weather_main IS NOT NULL AND TRIM(weather_main) <> '' THEN 1 ELSE 0 END) AS eligible_congested,
        SUM(CASE WHEN (weather_main IS NOT NULL AND TRIM(weather_main) <> '') AND weather_main = 'Clear' THEN 1 ELSE 0 END) AS event_congested
 FROM traffic_volume_hourly WHERE traffic_volume > 5500
), metrics AS (
 SELECT *, 1.0 * event_congested / NULLIF(eligible_congested,0) AS p FROM counts
)
SELECT total_congested, eligible_congested,
 total_congested-eligible_congested AS excluded_congested,
 event_congested, eligible_congested-event_congested AS non_event_congested,
 ROUND(p,6) AS conditional_probability, ROUND(100*p,4) AS conditional_percentage,
 ROUND(1-p,6) AS complementary_probability, ROUND(100*(1-p),4) AS complementary_percentage,
 CASE WHEN eligible_congested>0 AND eligible_congested<=total_congested
 AND event_congested BETWEEN 0 AND eligible_congested THEN 'PASS' ELSE 'FAIL' END AS probability_validation
FROM metrics;

-- ============================================================
-- SQL 114: Probability of High Temperature Given Congestion
-- Expected output (tab-separated):
-- 6107	6104	3	1699	4405	0.278342	27.8342	0.721658	72.1658	PASS
-- ============================================================
WITH counts AS (
 SELECT COUNT(*) AS total_congested,
        SUM(CASE WHEN temp IS NOT NULL THEN 1 ELSE 0 END) AS eligible_congested,
        SUM(CASE WHEN (temp IS NOT NULL) AND temp > 292 THEN 1 ELSE 0 END) AS event_congested
 FROM traffic_volume_hourly WHERE traffic_volume > 5500
), metrics AS (
 SELECT *, 1.0 * event_congested / NULLIF(eligible_congested,0) AS p FROM counts
)
SELECT total_congested, eligible_congested,
 total_congested-eligible_congested AS excluded_congested,
 event_congested, eligible_congested-event_congested AS non_event_congested,
 ROUND(p,6) AS conditional_probability, ROUND(100*p,4) AS conditional_percentage,
 ROUND(1-p,6) AS complementary_probability, ROUND(100*(1-p),4) AS complementary_percentage,
 CASE WHEN eligible_congested>0 AND eligible_congested<=total_congested
 AND event_congested BETWEEN 0 AND eligible_congested THEN 'PASS' ELSE 'FAIL' END AS probability_validation
FROM metrics;

-- ============================================================
-- SQL 115: Statistical Independence Assessment
-- Expected output (tab-separated):
-- 40501	6104	13365	1762	0.150712	0.329992	0.043505	0.049734	-0.006229	-0.6229	Empirically Not Independent	Negative Association	PASS
-- ============================================================
WITH counts AS (
 SELECT COUNT(*) AS n, SUM(CASE WHEN traffic_volume > 5500 THEN 1 ELSE 0 END) AS g,
 SUM(CASE WHEN weather_main = 'Clear' THEN 1 ELSE 0 END) AS cl,
 SUM(CASE WHEN traffic_volume > 5500 AND weather_main = 'Clear' THEN 1 ELSE 0 END) AS j
 FROM traffic_volume_hourly WHERE traffic_volume IS NOT NULL AND weather_main IS NOT NULL AND TRIM(weather_main) <> ''
), metrics AS (
 SELECT *, 1.0*g/NULLIF(n,0) AS pg, 1.0*cl/NULLIF(n,0) AS pc,
 1.0*j/NULLIF(n,0) AS pj FROM counts
)
SELECT n AS valid_paired_observations,g AS congested_observations,cl AS clear_weather_observations,j AS joint_observations,
 ROUND(pg,6),ROUND(pc,6),ROUND(pj,6),ROUND(pg*pc,6),ROUND(pj-pg*pc,6),ROUND(100*(pj-pg*pc),4),
 CASE WHEN n=0 THEN 'Insufficient Data' WHEN j*n=g*cl THEN 'Empirically Independent' ELSE 'Empirically Not Independent' END AS independence_assessment,
 CASE WHEN n=0 THEN 'Insufficient Data' WHEN j*n<g*cl THEN 'Negative Association' WHEN j*n>g*cl THEN 'Positive Association' ELSE 'No Observed Association' END AS association_direction,
 CASE WHEN n>0 AND j BETWEEN 0 AND MIN(g,cl) AND g<=n AND cl<=n AND j>=g+cl-n THEN 'PASS' ELSE 'FAIL' END AS probability_validation
FROM metrics;

-- ============================================================
-- SQL 116: Clear versus Cloudy Weather Contingency Table
-- Expected output (tab-separated):
-- 40575	28407	12168	1762	11603	2582	12460	13365	15042	4344	24063	PASS
-- ============================================================
WITH counts AS (SELECT COUNT(*) AS n, SUM(CASE WHEN weather_main = 'Clear' AND traffic_volume > 5500 THEN 1 ELSE 0 END) AS a, SUM(CASE WHEN weather_main = 'Clear' AND traffic_volume <= 5500 THEN 1 ELSE 0 END) AS b, SUM(CASE WHEN weather_main = 'Clouds' AND traffic_volume > 5500 THEN 1 ELSE 0 END) AS c, SUM(CASE WHEN weather_main = 'Clouds' AND traffic_volume <= 5500 THEN 1 ELSE 0 END) AS d FROM traffic_volume_hourly WHERE traffic_volume IS NOT NULL AND weather_main IN ('Clear','Clouds'))
SELECT (SELECT COUNT(*) FROM traffic_volume_hourly) AS total_hourly_records,n AS eligible_observations,
 (SELECT COUNT(*) FROM traffic_volume_hourly)-n AS excluded_observations,
 a AS clear_congested,b AS clear_non_congested,c AS cloudy_congested,d AS cloudy_non_congested,
 a+b AS total_clear_observations,c+d AS total_cloudy_observations,a+c AS total_congested_observations,b+d AS total_non_congested_observations,
 CASE WHEN n>0 AND a>0 AND b>0 AND c>0 AND d>0 AND a+b+c+d=n THEN 'PASS' ELSE 'FAIL' END AS contingency_validation FROM counts;

-- ============================================================
-- SQL 117: Odds Ratio of Congestion
-- Expected output (tab-separated):
-- 28407	1762	11603	2582	12460	0.131837	0.171653	0.151857	0.207223	0.732820	-26.7180	Lower Odds in Clear Weather	PASS
-- ============================================================
WITH counts AS (SELECT COUNT(*) AS n, SUM(CASE WHEN weather_main = 'Clear' AND traffic_volume > 5500 THEN 1 ELSE 0 END) AS a, SUM(CASE WHEN weather_main = 'Clear' AND traffic_volume <= 5500 THEN 1 ELSE 0 END) AS b, SUM(CASE WHEN weather_main = 'Clouds' AND traffic_volume > 5500 THEN 1 ELSE 0 END) AS c, SUM(CASE WHEN weather_main = 'Clouds' AND traffic_volume <= 5500 THEN 1 ELSE 0 END) AS d FROM traffic_volume_hourly WHERE traffic_volume IS NOT NULL AND weather_main IN ('Clear','Clouds')), metrics AS (SELECT *,1.0*a/NULLIF(a+b,0) AS pc,1.0*c/NULLIF(c+d,0) AS pd,
 1.0*a/NULLIF(b,0) AS oc,1.0*c/NULLIF(d,0) AS od,1.0*a*d/NULLIF(1.0*b*c,0) AS odds_ratio FROM counts)
SELECT n,a,b,c,d,ROUND(pc,6),ROUND(pd,6),ROUND(oc,6),ROUND(od,6),ROUND(odds_ratio,6),ROUND(100*(odds_ratio-1),4),
 CASE WHEN odds_ratio IS NULL THEN 'Undefined Odds Ratio' WHEN odds_ratio<1 THEN 'Lower Odds in Clear Weather' WHEN odds_ratio>1 THEN 'Higher Odds in Clear Weather' ELSE 'Equal Odds' END, CASE WHEN n>0 AND a>0 AND b>0 AND c>0 AND d>0 AND a+b+c+d=n AND odds_ratio>0 AND ABS(odds_ratio-oc/NULLIF(od,0))<0.0000000001 THEN 'PASS' ELSE 'FAIL' END FROM metrics;

-- ============================================================
-- SQL 118: Conditional Probability Sensitivity Analysis
-- Expected output (tab-separated):
-- 6 rows; 19 columns; all PASS. Primary odds ratio 0.732820; range 0.732713 to 0.733870.
-- ============================================================
WITH scenarios(id,analysis_scope) AS (VALUES (1,'Primary Analysis'),(2,'Traffic Anomalies Excluded'),(3,'Weather Anomalies Excluded'),(4,'Imputed Temperatures Excluded'),(5,'All Flags Excluded'),(6,'Inclusive Weather Classification')), observations AS (
 SELECT id,analysis_scope,temp, CASE WHEN weather_main IS NOT NULL AND TRIM(weather_main) <> '' THEN 1 ELSE 0 END AS vw,
 CASE WHEN traffic_volume > 5500 THEN 1 ELSE 0 END AS g,
 CASE WHEN (id=6 AND INSTR(','||weather_main||',',',Clear,')>0) OR (id<>6 AND weather_main='Clear') THEN 1 ELSE 0 END AS cl,
 CASE WHEN (id=6 AND INSTR(','||weather_main||',',',Clouds,')>0) OR (id<>6 AND weather_main='Clouds') THEN 1 ELSE 0 END AS cd
 FROM traffic_volume_hourly CROSS JOIN scenarios WHERE traffic_volume IS NOT NULL AND
 (id IN (1,6) OR (id=2 AND traffic_volume_anomaly=0) OR (id=3 AND weather_data_anomaly=0) OR (id=4 AND temp_imputed=0) OR (id=5 AND traffic_volume_anomaly=0 AND weather_data_anomaly=0 AND temp_imputed=0))
), counts AS (SELECT id,analysis_scope,COUNT(*) AS n,SUM(vw) AS wp,
 SUM(CASE WHEN temp IS NOT NULL THEN 1 ELSE 0 END) AS tp,SUM(CASE WHEN vw=1 AND g=1 THEN 1 ELSE 0 END) AS wg,SUM(CASE WHEN temp IS NOT NULL AND g=1 THEN 1 ELSE 0 END) AS tg,
 SUM(CASE WHEN vw=1 AND cl=1 THEN 1 ELSE 0 END) AS clear_n,SUM(CASE WHEN vw=1 AND cl=1 AND g=1 THEN 1 ELSE 0 END) AS j,SUM(CASE WHEN temp>292 AND g=1 THEN 1 ELSE 0 END) AS h,
 SUM(CASE WHEN cl=1 AND cd=0 AND g=1 THEN 1 ELSE 0 END) AS a,SUM(CASE WHEN cl=1 AND cd=0 AND g=0 THEN 1 ELSE 0 END) AS b,
 SUM(CASE WHEN cd=1 AND cl=0 AND g=1 THEN 1 ELSE 0 END) AS c,SUM(CASE WHEN cd=1 AND cl=0 AND g=0 THEN 1 ELSE 0 END) AS d
 FROM observations GROUP BY id,analysis_scope
), metrics AS (SELECT *,1.0*j/NULLIF(wg,0) AS pc,1.0*h/NULLIF(tg,0) AS pt,
 1.0*j/NULLIF(wp,0) AS pj,(1.0*wg/NULLIF(wp,0))*(1.0*clear_n/NULLIF(wp,0)) AS pe,
 1.0*a*d/NULLIF(1.0*b*c,0) AS odds_ratio FROM counts)
SELECT analysis_scope,n,(SELECT COUNT(traffic_volume) FROM traffic_volume_hourly)-n,wp,tp,wg,tg,j,h,a+b+c+d,
 ROUND(pc,6),ROUND(pt,6),ROUND(pj,6),ROUND(pe,6),ROUND(pj-pe,6),ROUND(odds_ratio,6),
 CASE WHEN wp=0 THEN 'Insufficient Data' WHEN j*wp=wg*clear_n THEN 'Empirically Independent' ELSE 'Empirically Not Independent' END,
 CASE WHEN odds_ratio IS NULL THEN 'Undefined Odds Ratio' WHEN odds_ratio<1 THEN 'Lower Odds in Clear Weather' WHEN odds_ratio>1 THEN 'Higher Odds in Clear Weather' ELSE 'Equal Odds' END, CASE WHEN wg>0 AND tg>0 AND j<=wg AND j<=clear_n AND h<=tg AND wp<=n AND tp<=n AND a>0 AND b>0 AND c>0 AND d>0 AND a+b+c+d<=wp THEN 'PASS' ELSE 'FAIL' END
FROM metrics ORDER BY id;

-- ============================================================
-- SQL 119: Consolidated Conditional Probability Analysis
-- Expected output (tab-separated):
-- 9 rows, 7 columns; all PASS; odds ratio percentage equivalent NULL.
-- ============================================================
WITH scenarios(id,analysis_scope) AS (VALUES (1,'Primary Analysis'),(2,'Traffic Anomalies Excluded'),(3,'Weather Anomalies Excluded'),(4,'Imputed Temperatures Excluded'),(5,'All Flags Excluded'),(6,'Inclusive Weather Classification')), observations AS (
 SELECT id,analysis_scope,temp, CASE WHEN weather_main IS NOT NULL AND TRIM(weather_main) <> '' THEN 1 ELSE 0 END AS vw,
 CASE WHEN traffic_volume > 5500 THEN 1 ELSE 0 END AS g,
 CASE WHEN (id=6 AND INSTR(','||weather_main||',',',Clear,')>0) OR (id<>6 AND weather_main='Clear') THEN 1 ELSE 0 END AS cl,
 CASE WHEN (id=6 AND INSTR(','||weather_main||',',',Clouds,')>0) OR (id<>6 AND weather_main='Clouds') THEN 1 ELSE 0 END AS cd
 FROM traffic_volume_hourly CROSS JOIN scenarios WHERE traffic_volume IS NOT NULL AND
 (id IN (1,6) OR (id=2 AND traffic_volume_anomaly=0) OR (id=3 AND weather_data_anomaly=0) OR (id=4 AND temp_imputed=0) OR (id=5 AND traffic_volume_anomaly=0 AND weather_data_anomaly=0 AND temp_imputed=0))
), counts AS (SELECT id,analysis_scope,COUNT(*) AS n,SUM(vw) AS wp,
 SUM(CASE WHEN temp IS NOT NULL THEN 1 ELSE 0 END) AS tp,SUM(CASE WHEN vw=1 AND g=1 THEN 1 ELSE 0 END) AS wg,SUM(CASE WHEN temp IS NOT NULL AND g=1 THEN 1 ELSE 0 END) AS tg,
 SUM(CASE WHEN vw=1 AND cl=1 THEN 1 ELSE 0 END) AS clear_n,SUM(CASE WHEN vw=1 AND cl=1 AND g=1 THEN 1 ELSE 0 END) AS j,SUM(CASE WHEN temp>292 AND g=1 THEN 1 ELSE 0 END) AS h,
 SUM(CASE WHEN cl=1 AND cd=0 AND g=1 THEN 1 ELSE 0 END) AS a,SUM(CASE WHEN cl=1 AND cd=0 AND g=0 THEN 1 ELSE 0 END) AS b,
 SUM(CASE WHEN cd=1 AND cl=0 AND g=1 THEN 1 ELSE 0 END) AS c,SUM(CASE WHEN cd=1 AND cl=0 AND g=0 THEN 1 ELSE 0 END) AS d
 FROM observations GROUP BY id,analysis_scope
), metrics AS (SELECT *,1.0*j/NULLIF(wg,0) AS pc,1.0*h/NULLIF(tg,0) AS pt,
 1.0*j/NULLIF(wp,0) AS pj,(1.0*wg/NULLIF(wp,0))*(1.0*clear_n/NULLIF(wp,0)) AS pe,
 1.0*a*d/NULLIF(1.0*b*c,0) AS odds_ratio FROM counts), results AS (
SELECT 1 AS metric_order, 'P(Clear Weather | Congestion)' AS analytical_metric, wg AS reference_observations, pc AS metric_value, 'Probability' AS metric_unit, 'Clear Weather During Congestion' AS interpretation FROM metrics WHERE id=1
UNION ALL
SELECT 2 AS metric_order, 'P(High Temperature | Congestion)' AS analytical_metric, tg AS reference_observations, pt AS metric_value, 'Probability' AS metric_unit, 'High Temperature During Congestion' AS interpretation FROM metrics WHERE id=1
UNION ALL
SELECT 3 AS metric_order, 'Observed Joint Probability' AS analytical_metric, wp AS reference_observations, pj AS metric_value, 'Probability' AS metric_unit, 'Observed Congestion and Clear Weather' AS interpretation FROM metrics WHERE id=1
UNION ALL
SELECT 4 AS metric_order, 'Expected Joint Probability' AS analytical_metric, wp AS reference_observations, pe AS metric_value, 'Probability' AS metric_unit, 'Expected Under Independence' AS interpretation FROM metrics WHERE id=1
UNION ALL
SELECT 5 AS metric_order, 'Independence Probability Difference' AS analytical_metric, wp AS reference_observations, pj-pe AS metric_value, 'Probability Difference' AS metric_unit, CASE WHEN wp=0 THEN 'Insufficient Data' WHEN j*wp=wg*clear_n THEN 'Empirically Independent' ELSE 'Empirically Not Independent' END AS interpretation FROM metrics WHERE id=1
UNION ALL
SELECT 6 AS metric_order, 'P(Congestion | Clear Weather)' AS analytical_metric, a+b AS reference_observations, 1.0*a/NULLIF(a+b,0) AS metric_value, 'Probability' AS metric_unit, 'Congestion During Clear Weather' AS interpretation FROM metrics WHERE id=1
UNION ALL
SELECT 7 AS metric_order, 'P(Congestion | Cloudy Weather)' AS analytical_metric, c+d AS reference_observations, 1.0*c/NULLIF(c+d,0) AS metric_value, 'Probability' AS metric_unit, 'Congestion During Cloudy Weather' AS interpretation FROM metrics WHERE id=1
UNION ALL
SELECT 8 AS metric_order, 'Congestion Odds Ratio' AS analytical_metric, a+b+c+d AS reference_observations, odds_ratio AS metric_value, 'Ratio' AS metric_unit, CASE WHEN odds_ratio IS NULL THEN 'Undefined Odds Ratio' WHEN odds_ratio<1 THEN 'Lower Odds in Clear Weather' WHEN odds_ratio>1 THEN 'Higher Odds in Clear Weather' ELSE 'Equal Odds' END AS interpretation FROM metrics WHERE id=1
UNION ALL
SELECT 9 AS metric_order, 'Relative Odds Change' AS analytical_metric, a+b+c+d AS reference_observations, 100*(odds_ratio-1) AS metric_value, 'Percentage' AS metric_unit, 'Relative to Cloudy Weather' AS interpretation FROM metrics WHERE id=1)
SELECT analytical_metric,reference_observations,ROUND(metric_value,CASE WHEN metric_unit='Percentage' THEN 4 ELSE 6 END) AS metric_value,metric_unit,
 CASE WHEN metric_unit IN ('Probability','Probability Difference') THEN ROUND(100*metric_value,4) WHEN metric_unit='Percentage' THEN ROUND(metric_value,4) ELSE NULL END AS percentage_equivalent,
 interpretation,CASE WHEN reference_observations<=0 OR metric_value IS NULL THEN 'FAIL' WHEN metric_unit='Probability' AND metric_value BETWEEN 0 AND 1 THEN 'PASS' WHEN metric_unit='Probability Difference' AND metric_value BETWEEN -1 AND 1 THEN 'PASS' WHEN metric_unit='Ratio' AND metric_value>0 THEN 'PASS' WHEN metric_unit='Percentage' AND metric_value>-100 THEN 'PASS' ELSE 'FAIL' END AS analytical_validation
FROM results ORDER BY metric_order;

-- ============================================================
-- REPRODUCIBILITY VERIFICATION RESULTS
-- ============================================================
-- Verification Date : 4 December 2026
-- Primary Database  : traffic.db
-- Test Database     : traffic_reproducibility_test.db
-- Source Table      : traffic_volume_hourly
--
-- SQL Reference | Rows | Expected Values | Matched | Status
-- ------------------------------------------------------------
-- SQL 112       |  1   |       15        |   15    | PASS
-- SQL 113       |  1   |       10        |   10    | PASS
-- SQL 114       |  1   |       10        |   10    | PASS
-- SQL 115       |  1   |       13        |   13    | PASS
-- SQL 116       |  1   |       12        |   12    | PASS
-- SQL 117       |  1   |       13        |   13    | PASS
-- SQL 118       |  6   |      114        |  114    | PASS
-- SQL 119       |  9   |       63        |   63    | PASS
-- ------------------------------------------------------------
-- TOTAL         | 21   |      250        |  250    | PASS
--
-- Queries Reproduced       : 8 of 8
-- Result Rows Reproduced   : 21 of 21
-- Output Values Matched    : 250 of 250
-- Reconciliation Rate     : 100.00%
--
-- Database Identity Check : PASS
-- Database Integrity Check: PASS
-- Intentional NULL Check  : PASS
--
-- All numerical results matched at the reported precision.
-- All textual classifications and validation statuses matched.
--
-- Database identity was confirmed using PRAGMA database_list.
-- Database integrity was confirmed using PRAGMA quick_check.
--
-- Verification limitations:
-- Analytical output reproducibility does not establish
-- record-level database equivalence or independent
-- statistical engine validation.
--
-- Overall Reproducibility Verification: PASS
-- ============================================================
-- ============================================================
-- TASK COMPLETION STATUS
-- ============================================================
-- Analysis Objectives and Methodology      : Completed
-- Dataset Readiness                        : Completed
-- Clear Weather Conditional Probability    : Completed
-- High Temperature Conditional Probability : Completed
-- Statistical Independence Assessment      : Completed
-- Clear versus Cloudy Contingency Table     : Completed
-- Odds Ratio Analysis                      : Completed
-- Sensitivity Analysis                     : Completed
-- Consolidated Analytical Results          : Completed
-- Markdown Documentation                   : Completed
-- SQL Consolidation                        : Completed
-- Reproducibility Verification             : Completed
-- Database Identity Verification           : PASS
-- Database Integrity Verification          : PASS
-- Git Version Control and Publication      : Ready
-- ============================================================
-- END OF SCRIPT
