-- 03_hourly_consolidation.sql
-- Reconstructed SQL 52–57; run only on a separate rebuild database after 02.
-- Stop on any error and roll back. Never run against the existing completed database.
BEGIN TRANSACTION;
CREATE TEMP TABLE hourly_validation_gate (passed INTEGER NOT NULL CHECK(passed = 1));
INSERT OR ROLLBACK INTO hourly_validation_gate
SELECT CASE WHEN COUNT(*) = 48187 AND COUNT(DISTINCT date_time) = 40575
AND NOT EXISTS (SELECT 1 FROM traffic_volume_cleaned GROUP BY date_time
 HAVING COUNT(traffic_volume) <> COUNT(*) OR COUNT(DISTINCT traffic_volume) <> 1
 OR COUNT(DISTINCT holiday_corrected) <> 1 OR COUNT(DISTINCT is_holiday) <> 1
 OR COUNT(holiday_corrected) <> COUNT(*) OR COUNT(is_holiday) <> COUNT(*))
THEN 1 ELSE 0 END FROM traffic_volume_cleaned;

-- Consolidate traffic independently of weather eligibility.
CREATE TABLE traffic_volume_hourly AS
SELECT date_time, MAX(traffic_volume) AS traffic_volume,
 MAX(holiday_corrected) AS holiday_corrected, MAX(is_holiday) AS is_holiday,
 AVG(CASE WHEN weather_data_anomaly = 0 THEN temp END) AS temp,
 ROUND(AVG(CASE WHEN weather_data_anomaly = 0 THEN temp END)-273.15,3) AS temp_celsius,
 AVG(CASE WHEN weather_data_anomaly = 0 THEN rain_1h END) AS rain_1h,
 MAX(CASE WHEN weather_data_anomaly = 0 THEN snow_1h END) AS snow_1h,
 AVG(CASE WHEN weather_data_anomaly = 0 THEN clouds_all END) AS clouds_all,
 GROUP_CONCAT(DISTINCT CASE WHEN weather_data_anomaly = 0 THEN weather_main END) AS weather_main,
 GROUP_CONCAT(DISTINCT CASE WHEN weather_data_anomaly = 0 THEN weather_description END) AS weather_description,
 MAX(traffic_volume_anomaly) AS traffic_volume_anomaly,
 MAX(weather_data_anomaly) AS weather_data_anomaly,
 COUNT(*) AS source_record_count,
 SUM(CASE WHEN weather_data_anomaly = 0 THEN 1 ELSE 0 END) AS eligible_weather_record_count
FROM traffic_volume_cleaned GROUP BY date_time;

-- Validate pre-imputation baseline (SQL 54–56).
CREATE TEMP VIEW hourly_reconciliation AS
SELECT COUNT(*) AS total_hours, COUNT(DISTINCT date_time) AS unique_hours,
 COUNT(*)-COUNT(traffic_volume) AS missing_traffic,
 SUM(source_record_count) AS source_rows, SUM(eligible_weather_record_count) AS eligible_rows,
 SUM(source_record_count-eligible_weather_record_count) AS excluded_rows,
 SUM(traffic_volume_anomaly) AS traffic_flags, SUM(weather_data_anomaly) AS weather_flags,
 SUM(is_holiday) AS holiday_hours,
 SUM(CASE WHEN eligible_weather_record_count=0 THEN 1 ELSE 0 END) AS no_eligible_weather,
 COUNT(*)-COUNT(temp) AS missing_temp, COUNT(*)-COUNT(temp_celsius) AS missing_celsius,
 COUNT(*)-COUNT(rain_1h) AS missing_rain, COUNT(*)-COUNT(snow_1h) AS missing_snow,
 COUNT(*)-COUNT(clouds_all) AS missing_clouds, COUNT(*)-COUNT(weather_main) AS missing_main,
 COUNT(*)-COUNT(weather_description) AS missing_description,
 SUM(CASE WHEN weather_data_anomaly=1 AND eligible_weather_record_count>0 THEN 1 ELSE 0 END) AS recovered_hours
FROM traffic_volume_hourly;
SELECT * FROM hourly_reconciliation;
INSERT OR ROLLBACK INTO hourly_validation_gate
SELECT CASE WHEN total_hours=40575 AND unique_hours=40575 AND missing_traffic=0
 AND source_rows=48187 AND eligible_rows=48109 AND excluded_rows=78
 AND traffic_flags=46 AND weather_flags=78 AND holiday_hours=1203
 AND no_eligible_weather=74 AND missing_temp=84 AND missing_celsius=84 AND missing_rain=75
 AND missing_snow=74 AND missing_clouds=74 AND missing_main=74 AND missing_description=74
 AND recovered_hours=4 THEN 1 ELSE 0 END FROM hourly_reconciliation;

-- Reconcile source traffic, holiday and record counts per timestamp.
-- Materialize grouped source once; index the temporary table to avoid expensive repeated scans.
CREATE TEMP TABLE hourly_source_check AS
SELECT date_time, MAX(traffic_volume) AS traffic_volume, MAX(holiday_corrected) AS holiday_corrected,
 MAX(is_holiday) AS is_holiday, MAX(traffic_volume_anomaly) AS traffic_volume_anomaly,
 MAX(weather_data_anomaly) AS weather_data_anomaly, COUNT(*) AS source_record_count,
 SUM(CASE WHEN weather_data_anomaly=0 THEN 1 ELSE 0 END) AS eligible_weather_record_count
FROM traffic_volume_cleaned GROUP BY date_time;
CREATE UNIQUE INDEX temp.hourly_source_check_idx ON hourly_source_check(date_time);
INSERT OR ROLLBACK INTO hourly_validation_gate
SELECT CASE WHEN COUNT(*)=40575 AND SUM(CASE WHEN s.date_time IS NULL
 OR h.traffic_volume IS NOT s.traffic_volume OR h.holiday_corrected IS NOT s.holiday_corrected
 OR h.is_holiday IS NOT s.is_holiday OR h.traffic_volume_anomaly IS NOT s.traffic_volume_anomaly
 OR h.weather_data_anomaly IS NOT s.weather_data_anomaly OR h.source_record_count IS NOT s.source_record_count
 OR h.eligible_weather_record_count IS NOT s.eligible_weather_record_count THEN 1 ELSE 0 END)=0
 THEN 1 ELSE 0 END FROM traffic_volume_hourly h LEFT JOIN hourly_source_check s ON h.date_time=s.date_time;
DROP TABLE hourly_source_check;
DROP VIEW hourly_reconciliation;
DROP TABLE hourly_validation_gate;
COMMIT;
