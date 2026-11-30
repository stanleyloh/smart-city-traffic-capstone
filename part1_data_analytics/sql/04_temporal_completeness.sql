-- Smart City Traffic Intelligence | SQLite
-- Reconstructed SQL 58–64. Read-only; nominal hourly timeline, no DST adjustment.
-- Requires traffic_volume_hourly. No missing timestamps are inserted.

-- SQL 58: Overall coverage
WITH coverage AS (
 SELECT MIN(date_time) AS earliest_timestamp, MAX(date_time) AS latest_timestamp,
 CAST(ROUND((JULIANDAY(MAX(date_time))-JULIANDAY(MIN(date_time)))*24) AS INTEGER)+1 AS expected_hours,
 COUNT(DISTINCT date_time) AS observed_hours FROM traffic_volume_hourly
)
SELECT *, expected_hours-observed_hours AS missing_hours,
 ROUND(100.0*observed_hours/expected_hours,4) AS completeness_pct,
 ROUND(100.0*(expected_hours-observed_hours)/expected_hours,4) AS missing_pct FROM coverage;

-- SQL 59: Missing intervals
WITH hours AS (SELECT DISTINCT date_time FROM traffic_volume_hourly),
 ordered AS (SELECT date_time, LAG(date_time) OVER (ORDER BY date_time) AS previous_timestamp FROM hours),
 gaps AS (SELECT previous_timestamp,date_time AS next_timestamp,
 CAST(ROUND((JULIANDAY(date_time)-JULIANDAY(previous_timestamp))*24) AS INTEGER)-1 AS missing_hours FROM ordered)
SELECT previous_timestamp,next_timestamp,DATETIME(previous_timestamp,'+1 hour') AS gap_start,
 DATETIME(next_timestamp,'-1 hour') AS gap_end,missing_hours FROM gaps WHERE missing_hours>0 ORDER BY missing_hours DESC,gap_start;

-- SQL 60: Gap distribution
WITH hours AS (SELECT DISTINCT date_time FROM traffic_volume_hourly),
 ordered AS (SELECT date_time,LAG(date_time) OVER (ORDER BY date_time) AS prev FROM hours),
 gaps AS (SELECT CAST(ROUND((JULIANDAY(date_time)-JULIANDAY(prev))*24) AS INTEGER)-1 AS n FROM ordered),
 buckets AS (SELECT CASE WHEN n=1 THEN 1 WHEN n<=6 THEN 2 WHEN n<=24 THEN 3 ELSE 4 END AS bucket,n FROM gaps WHERE n>0),
 totals AS (SELECT bucket,COUNT(*) AS gap_count,SUM(n) AS missing_hours FROM buckets GROUP BY bucket)
SELECT CASE bucket WHEN 1 THEN '1 hour' WHEN 2 THEN '2-6 hours' WHEN 3 THEN '7-24 hours' ELSE '>24 hours' END AS gap_duration,
 gap_count,missing_hours,ROUND(100.0*gap_count/SUM(gap_count) OVER (),4) AS gap_pct,
 ROUND(100.0*missing_hours/SUM(missing_hours) OVER (),4) AS missing_hours_pct FROM totals ORDER BY bucket;

-- SQL 61: Coverage by year
WITH RECURSIVE bounds AS (SELECT MIN(date_time) AS first_hour,MAX(date_time) AS last_hour FROM traffic_volume_hourly),
 calendar(ts) AS (SELECT first_hour FROM bounds WHERE first_hour IS NOT NULL UNION ALL SELECT DATETIME(ts,'+1 hour') FROM calendar,bounds WHERE ts<last_hour),
 expected AS (SELECT STRFTIME('%Y',ts) AS period,MIN(ts) AS first_hour,MAX(ts) AS last_hour,COUNT(*) AS expected_hours FROM calendar GROUP BY period),
 observed AS (SELECT STRFTIME('%Y',date_time) AS period,COUNT(DISTINCT date_time) AS observed_hours FROM traffic_volume_hourly GROUP BY period)
SELECT e.period AS year,e.first_hour,e.last_hour,e.expected_hours,COALESCE(o.observed_hours,0) AS observed_hours,
 e.expected_hours-COALESCE(o.observed_hours,0) AS missing_hours,
 ROUND(100.0*COALESCE(o.observed_hours,0)/e.expected_hours,4) AS completeness_pct,
 ROUND(100.0*(e.expected_hours-COALESCE(o.observed_hours,0))/e.expected_hours,4) AS missing_pct
FROM expected e LEFT JOIN observed o ON e.period=o.period ORDER BY e.period;

-- SQL 62: Coverage by month
WITH RECURSIVE bounds AS (SELECT MIN(date_time) AS first_hour,MAX(date_time) AS last_hour FROM traffic_volume_hourly),
 calendar(ts) AS (SELECT first_hour FROM bounds WHERE first_hour IS NOT NULL UNION ALL SELECT DATETIME(ts,'+1 hour') FROM calendar,bounds WHERE ts<last_hour),
 expected AS (SELECT STRFTIME('%Y-%m',ts) AS period,MIN(ts) AS first_hour,MAX(ts) AS last_hour,COUNT(*) AS expected_hours FROM calendar GROUP BY period),
 observed AS (SELECT STRFTIME('%Y-%m',date_time) AS period,COUNT(DISTINCT date_time) AS observed_hours FROM traffic_volume_hourly GROUP BY period)
SELECT e.period AS month,e.first_hour,e.last_hour,e.expected_hours,COALESCE(o.observed_hours,0) AS observed_hours,
 e.expected_hours-COALESCE(o.observed_hours,0) AS missing_hours,
 ROUND(100.0*COALESCE(o.observed_hours,0)/e.expected_hours,4) AS completeness_pct,
 ROUND(100.0*(e.expected_hours-COALESCE(o.observed_hours,0))/e.expected_hours,4) AS missing_pct
FROM expected e LEFT JOIN observed o ON e.period=o.period ORDER BY e.period;

-- SQL 63: Coverage by hour_of_day
WITH RECURSIVE bounds AS (SELECT MIN(date_time) AS first_hour,MAX(date_time) AS last_hour FROM traffic_volume_hourly),
 calendar(ts) AS (SELECT first_hour FROM bounds WHERE first_hour IS NOT NULL UNION ALL SELECT DATETIME(ts,'+1 hour') FROM calendar,bounds WHERE ts<last_hour),
 expected AS (SELECT STRFTIME('%H',ts) AS period,MIN(ts) AS first_hour,MAX(ts) AS last_hour,COUNT(*) AS expected_hours FROM calendar GROUP BY period),
 observed AS (SELECT STRFTIME('%H',date_time) AS period,COUNT(DISTINCT date_time) AS observed_hours FROM traffic_volume_hourly GROUP BY period)
SELECT e.period AS hour_of_day,e.first_hour,e.last_hour,e.expected_hours,COALESCE(o.observed_hours,0) AS observed_hours,
 e.expected_hours-COALESCE(o.observed_hours,0) AS missing_hours,
 ROUND(100.0*COALESCE(o.observed_hours,0)/e.expected_hours,4) AS completeness_pct,
 ROUND(100.0*(e.expected_hours-COALESCE(o.observed_hours,0))/e.expected_hours,4) AS missing_pct
FROM expected e LEFT JOIN observed o ON e.period=o.period ORDER BY e.period;

-- SQL 64: Reconcile coverage and gaps against verified baseline
WITH hours AS (SELECT DISTINCT date_time FROM traffic_volume_hourly),
 coverage AS (SELECT CAST(ROUND((JULIANDAY(MAX(date_time))-JULIANDAY(MIN(date_time)))*24) AS INTEGER)+1 AS expected_hours,COUNT(*) AS observed_hours FROM hours),
 ordered AS (SELECT date_time,LAG(date_time) OVER (ORDER BY date_time) AS prev FROM hours),
 gaps AS (SELECT CAST(ROUND((JULIANDAY(date_time)-JULIANDAY(prev))*24) AS INTEGER)-1 AS n FROM ordered),
 gap_totals AS (SELECT COUNT(*) AS gap_count,COALESCE(SUM(n),0) AS gap_missing_hours FROM gaps WHERE n>0),
 checks AS (SELECT expected_hours,observed_hours,expected_hours-observed_hours AS missing_hours,gap_count,gap_missing_hours,
 expected_hours-observed_hours-gap_missing_hours AS reconciliation_difference,
 (SELECT COUNT(*)-COUNT(DISTINCT date_time) FROM traffic_volume_hourly) AS duplicate_or_null_timestamps,
 (SELECT COUNT(*) FROM traffic_volume_hourly WHERE date_time IS NULL OR STRFTIME('%M:%S',date_time) IS NULL OR STRFTIME('%M:%S',date_time)<>'00:00') AS invalid_hour_timestamps
 FROM coverage CROSS JOIN gap_totals)
SELECT *,CASE WHEN expected_hours=52551 AND observed_hours=40575 AND missing_hours=11976 AND gap_count=2588 AND gap_missing_hours=11976 AND reconciliation_difference=0 AND duplicate_or_null_timestamps=0 AND invalid_hour_timestamps=0 THEN 'PASS' ELSE 'FAIL' END AS validation_status FROM checks;
