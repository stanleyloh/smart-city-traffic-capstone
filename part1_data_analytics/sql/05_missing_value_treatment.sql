-- Reconstructed SQL 65–73. Run only on a fresh pre-imputation hourly table.
-- Requires 03_hourly_consolidation.sql to have completed successfully.
-- SQL 65: missing attributes
SELECT COUNT(*) AS total_records, COUNT(*)-COUNT(temp) AS missing_temp,
 COUNT(*)-COUNT(temp_celsius) AS missing_temp_celsius,
 COUNT(*)-COUNT(rain_1h) AS missing_rain, COUNT(*)-COUNT(snow_1h) AS missing_snow,
 COUNT(*)-COUNT(clouds_all) AS missing_clouds, COUNT(*)-COUNT(weather_main) AS missing_weather_main,
 COUNT(*)-COUNT(weather_description) AS missing_weather_description
FROM traffic_volume_hourly;
-- SQL 66: overlapping missingness patterns
SELECT temp IS NULL AS temp_missing, temp_celsius IS NULL AS celsius_missing,
 rain_1h IS NULL AS rain_missing, snow_1h IS NULL AS snow_missing,
 clouds_all IS NULL AS clouds_missing, weather_main IS NULL AS main_missing,
 weather_description IS NULL AS description_missing, COUNT(*) AS records
FROM traffic_volume_hourly GROUP BY 1,2,3,4,5,6,7 ORDER BY records DESC;
-- SQL 67: inspect boundaries and missing blocks
SELECT date_time,temp,temp_celsius,weather_data_anomaly FROM traffic_volume_hourly
WHERE date_time BETWEEN '2014-01-31 02:00:00' AND '2014-01-31 07:00:00'
 OR date_time BETWEEN '2014-02-02 02:00:00' AND '2014-02-02 09:00:00' ORDER BY date_time;
-- Stop on failed assertions; use a client that stops on SQL errors.
BEGIN TRANSACTION;
CREATE TEMP TABLE imputation_guard (ok INTEGER CHECK(ok=1));
INSERT OR ROLLBACK INTO imputation_guard SELECT CASE WHEN COUNT(*)=40575 AND COUNT(temp)=40491 AND COUNT(temp_celsius)=40491 THEN 1 ELSE 0 END FROM traffic_volume_hourly;
-- SQL 68: materialize the preview, avoiding repeated correlated scans.
CREATE TEMP TABLE temperature_preview AS
SELECT date_time, CASE WHEN date_time BETWEEN '2014-01-31 03:00:00' AND '2014-01-31 06:00:00' THEN 255.930
 ELSE ROUND(255.37+(CAST(STRFTIME('%H',date_time) AS INTEGER)-2)*(255.62-255.37)/7.0,3) END AS proposed_temp
FROM traffic_volume_hourly WHERE temp IS NULL AND temp_celsius IS NULL AND weather_data_anomaly=0
 AND rain_1h IS NOT NULL AND snow_1h IS NOT NULL AND clouds_all IS NOT NULL AND weather_main IS NOT NULL AND weather_description IS NOT NULL
 AND (date_time BETWEEN '2014-01-31 03:00:00' AND '2014-01-31 06:00:00' OR date_time BETWEEN '2014-02-02 03:00:00' AND '2014-02-02 08:00:00');
CREATE UNIQUE INDEX temperature_preview_idx ON temperature_preview(date_time);
SELECT * FROM temperature_preview ORDER BY date_time;
INSERT OR ROLLBACK INTO imputation_guard SELECT CASE WHEN COUNT(*)=10 THEN 1 ELSE 0 END FROM temperature_preview;
INSERT OR ROLLBACK INTO imputation_guard SELECT CASE WHEN COUNT(*)=4 THEN 1 ELSE 0 END FROM traffic_volume_hourly WHERE weather_data_anomaly=0 AND ((date_time IN ('2014-01-31 02:00:00','2014-01-31 07:00:00') AND ABS(temp-255.93)<0.0001) OR (date_time='2014-02-02 02:00:00' AND ABS(temp-255.37)<0.0001) OR (date_time='2014-02-02 09:00:00' AND ABS(temp-255.62)<0.0001));
-- SQL 69 / 69A
ALTER TABLE traffic_volume_hourly ADD COLUMN temp_imputed INTEGER NOT NULL DEFAULT 0;
PRAGMA table_info(traffic_volume_hourly);
-- SQL 70
SELECT COUNT(*) AS total_records,SUM(temp_imputed=0) AS non_imputed_records,SUM(temp_imputed=1) AS imputed_records,COUNT(*)-COUNT(temp_imputed) AS missing_flags,SUM(temp_imputed NOT IN (0,1)) AS invalid_flags,COUNT(*)-COUNT(temp) AS missing_temp,COUNT(*)-COUNT(temp_celsius) AS missing_temp_celsius FROM traffic_volume_hourly;
-- SQL 71
UPDATE traffic_volume_hourly SET temp=(SELECT proposed_temp FROM temperature_preview p WHERE p.date_time=traffic_volume_hourly.date_time), temp_celsius=ROUND((SELECT proposed_temp FROM temperature_preview p WHERE p.date_time=traffic_volume_hourly.date_time)-273.15,3),temp_imputed=1 WHERE date_time IN (SELECT date_time FROM temperature_preview) AND temp IS NULL AND temp_celsius IS NULL AND temp_imputed=0;
-- SQL 72
SELECT h.date_time,h.temp,h.temp_celsius,h.temp_imputed,h.weather_data_anomaly,p.proposed_temp,CASE WHEN ABS(h.temp-p.proposed_temp)<0.0001 AND ABS(h.temp_celsius-(h.temp-273.15))<0.0001 AND h.weather_data_anomaly=0 THEN 'PASS' ELSE 'FAIL' END AS validation_status FROM traffic_volume_hourly h LEFT JOIN temperature_preview p ON p.date_time=h.date_time WHERE h.temp_imputed=1 ORDER BY h.date_time;
INSERT OR ROLLBACK INTO imputation_guard SELECT CASE WHEN COUNT(*)=10 THEN 1 ELSE 0 END FROM traffic_volume_hourly h JOIN temperature_preview p ON p.date_time=h.date_time WHERE h.temp_imputed=1 AND ABS(h.temp-p.proposed_temp)<0.0001 AND ABS(h.temp_celsius-(h.temp-273.15))<0.0001 AND h.weather_data_anomaly=0;
-- SQL 73
CREATE TEMP VIEW imputation_final AS SELECT COUNT(*) AS total_records,COUNT(DISTINCT date_time) AS unique_timestamps,COUNT(*)-COUNT(traffic_volume) AS missing_traffic_volume,SUM(temp_imputed=1) AS imputed_records,SUM(temp_imputed=0) AS non_imputed_records,SUM(CASE WHEN temp_imputed IS NULL OR temp_imputed NOT IN (0,1) THEN 1 ELSE 0 END) AS invalid_flags,COUNT(*)-COUNT(temp) AS missing_temp,COUNT(*)-COUNT(temp_celsius) AS missing_temp_celsius,COUNT(*)-COUNT(rain_1h) AS missing_rain,COUNT(*)-COUNT(snow_1h) AS missing_snow,COUNT(*)-COUNT(clouds_all) AS missing_clouds,COUNT(*)-COUNT(weather_main) AS missing_weather_main,COUNT(*)-COUNT(weather_description) AS missing_weather_description,SUM(CASE WHEN temp IS NULL OR temp_celsius IS NULL OR rain_1h IS NULL OR snow_1h IS NULL OR clouds_all IS NULL OR weather_main IS NULL OR weather_description IS NULL THEN 1 ELSE 0 END) AS incomplete_weather_records,SUM(CASE WHEN temp IS NOT NULL AND temp_celsius IS NOT NULL AND rain_1h IS NOT NULL AND snow_1h IS NOT NULL AND clouds_all IS NOT NULL AND weather_main IS NOT NULL AND weather_description IS NOT NULL THEN 1 ELSE 0 END) AS complete_weather_records,SUM(traffic_volume_anomaly) AS traffic_anomaly_records,SUM(weather_data_anomaly) AS weather_anomaly_records,SUM(is_holiday) AS holiday_records,SUM(source_record_count) AS total_source_records,SUM(eligible_weather_record_count) AS total_eligible_weather_records FROM traffic_volume_hourly;
CREATE TEMP VIEW imputation_check AS SELECT *,ROUND(100.0*complete_weather_records/total_records,4) AS weather_completeness_pct,CASE WHEN total_records=40575 AND unique_timestamps=40575 AND missing_traffic_volume=0 AND imputed_records=10 AND non_imputed_records=40565 AND invalid_flags=0 AND missing_temp=74 AND missing_temp_celsius=74 AND missing_rain=75 AND missing_snow=74 AND missing_clouds=74 AND missing_weather_main=74 AND missing_weather_description=74 AND incomplete_weather_records=75 AND complete_weather_records=40500 AND traffic_anomaly_records=46 AND weather_anomaly_records=78 AND holiday_records=1203 AND total_source_records=48187 AND total_eligible_weather_records=48109 THEN 'PASS' ELSE 'FAIL' END AS validation_status FROM imputation_final;
SELECT * FROM imputation_check;
INSERT OR ROLLBACK INTO imputation_guard SELECT CASE WHEN validation_status='PASS' THEN 1 ELSE 0 END FROM imputation_check;
DROP VIEW imputation_check;
DROP VIEW imputation_final;
DROP TABLE temperature_preview;
DROP TABLE imputation_guard;
COMMIT;
