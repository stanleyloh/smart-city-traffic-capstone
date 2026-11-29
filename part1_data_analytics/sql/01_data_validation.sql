-- Smart City Traffic Intelligence | SQLite | Read-only validation
-- 1.1.6.1 Dataset coverage
SELECT COUNT(*) AS total_records, MIN(date_time) AS earliest_record, MAX(date_time) AS latest_record, COUNT(DISTINCT date_time) AS unique_timestamps FROM traffic_volume;
-- 1.1.6.2 NULL values
SELECT COUNT(*)-COUNT(holiday) AS missing_holiday, COUNT(*)-COUNT(temp) AS missing_temp, COUNT(*)-COUNT(rain_1h) AS missing_rain, COUNT(*)-COUNT(snow_1h) AS missing_snow, COUNT(*)-COUNT(clouds_all) AS missing_clouds, COUNT(*)-COUNT(weather_main) AS missing_weather_main, COUNT(*)-COUNT(weather_description) AS missing_weather_description, COUNT(*)-COUNT(date_time) AS missing_date_time, COUNT(*)-COUNT(traffic_volume) AS missing_traffic_volume FROM traffic_volume;
-- 1.1.6.3 Repeated timestamps
SELECT date_time, COUNT(*) AS record_count FROM traffic_volume GROUP BY date_time HAVING COUNT(*) > 1 ORDER BY record_count DESC, date_time ASC LIMIT 10;
-- 1.1.6.4 Empty strings (SQLite TRIM removes spaces by default)
SELECT SUM(CASE WHEN TRIM(holiday)='' THEN 1 ELSE 0 END) AS empty_holiday, SUM(CASE WHEN TRIM(weather_main)='' THEN 1 ELSE 0 END) AS empty_weather_main, SUM(CASE WHEN TRIM(weather_description)='' THEN 1 ELSE 0 END) AS empty_weather_description, SUM(CASE WHEN TRIM(date_time)='' THEN 1 ELSE 0 END) AS empty_date_time FROM traffic_volume;
-- 1.1.6.5 Exact duplicates
WITH counts AS (SELECT (SELECT COUNT(*) FROM traffic_volume) AS total_records, (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM traffic_volume)) AS unique_records) SELECT *, total_records-unique_records AS exact_duplicates FROM counts;
-- 1.1.6.6 Example repeated timestamp
SELECT * FROM traffic_volume WHERE date_time='2013-04-18 22:00:00';
-- 1.1.6.7 Traffic consistency
WITH repeated AS (SELECT date_time, COUNT(DISTINCT traffic_volume) AS distinct_volumes FROM traffic_volume GROUP BY date_time HAVING COUNT(*)>1) SELECT COUNT(*) AS repeated_timestamps, SUM(CASE WHEN distinct_volumes=1 THEN 1 ELSE 0 END) AS consistent_traffic_volume, SUM(CASE WHEN distinct_volumes>1 THEN 1 ELSE 0 END) AS inconsistent_traffic_volume FROM repeated;
-- 1.1.6.8a Numerical ranges
SELECT 'Temperature (Kelvin)' AS variable, MIN(temp) AS minimum, MAX(temp) AS maximum, ROUND(AVG(temp),2) AS average FROM traffic_volume
UNION ALL SELECT 'Rainfall (mm)', MIN(rain_1h), MAX(rain_1h), ROUND(AVG(rain_1h),2) FROM traffic_volume
UNION ALL SELECT 'Snowfall (mm)', MIN(snow_1h), MAX(snow_1h), ROUND(AVG(snow_1h),2) FROM traffic_volume
UNION ALL SELECT 'Cloud Coverage (%)', MIN(clouds_all), MAX(clouds_all), ROUND(AVG(clouds_all),2) FROM traffic_volume
UNION ALL SELECT 'Traffic Volume', MIN(traffic_volume), MAX(traffic_volume), ROUND(AVG(traffic_volume),2) FROM traffic_volume;
-- 1.1.6.8b Numerical anomalies (100 mm is a screening threshold)
SELECT SUM(CASE WHEN temp<=0 THEN 1 ELSE 0 END) AS invalid_temperature, SUM(CASE WHEN rain_1h<0 THEN 1 ELSE 0 END) AS negative_rainfall, SUM(CASE WHEN rain_1h>100 THEN 1 ELSE 0 END) AS extreme_rainfall, SUM(CASE WHEN snow_1h<0 THEN 1 ELSE 0 END) AS negative_snowfall, SUM(CASE WHEN clouds_all<0 OR clouds_all>100 THEN 1 ELSE 0 END) AS invalid_cloud_coverage, SUM(CASE WHEN traffic_volume<0 THEN 1 ELSE 0 END) AS negative_traffic_volume, SUM(CASE WHEN traffic_volume=0 THEN 1 ELSE 0 END) AS zero_traffic_volume FROM traffic_volume;
-- 1.1.6.9a Weather distribution
SELECT weather_main, COUNT(*) AS record_count, ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM traffic_volume),2) AS percentage FROM traffic_volume GROUP BY weather_main ORDER BY record_count DESC;
-- 1.1.6.9b Holiday distribution
SELECT holiday, COUNT(*) AS record_count, ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM traffic_volume),2) AS percentage FROM traffic_volume GROUP BY holiday ORDER BY record_count DESC;
-- 1.1.6.10 Annual coverage
SELECT STRFTIME('%Y',date_time) AS year, COUNT(*) AS total_records, COUNT(DISTINCT date_time) AS unique_timestamps, COUNT(DISTINCT DATE(date_time)) AS unique_days, COUNT(*)-COUNT(DISTINCT date_time) AS additional_records, MIN(date_time) AS earliest_record, MAX(date_time) AS latest_record FROM traffic_volume GROUP BY STRFTIME('%Y',date_time) ORDER BY year;
-- 1.1.6.11 Anomalous records
SELECT * FROM traffic_volume WHERE temp<=0 OR rain_1h>100 OR traffic_volume=0 ORDER BY date_time;
-- 1.1.6.12 Holiday labelling
SELECT STRFTIME('%H',date_time) AS hour, COUNT(*) AS holiday_records, COUNT(DISTINCT DATE(date_time)) AS distinct_holiday_dates FROM traffic_volume WHERE holiday<>'None' GROUP BY STRFTIME('%H',date_time) ORDER BY hour;
-- 1.1.6.13 Numerical consistency
WITH repeated_data AS (SELECT date_time, COUNT(DISTINCT temp) AS distinct_temp, COUNT(DISTINCT rain_1h) AS distinct_rain, COUNT(DISTINCT snow_1h) AS distinct_snow, COUNT(DISTINCT clouds_all) AS distinct_clouds, COUNT(DISTINCT holiday) AS distinct_holiday FROM traffic_volume GROUP BY date_time HAVING COUNT(*)>1)
SELECT COUNT(*) AS repeated_timestamps, SUM(CASE WHEN distinct_temp>1 THEN 1 ELSE 0 END) AS inconsistent_temp, SUM(CASE WHEN distinct_rain>1 THEN 1 ELSE 0 END) AS inconsistent_rain, SUM(CASE WHEN distinct_snow>1 THEN 1 ELSE 0 END) AS inconsistent_snow, SUM(CASE WHEN distinct_clouds>1 THEN 1 ELSE 0 END) AS inconsistent_clouds, SUM(CASE WHEN distinct_holiday>1 THEN 1 ELSE 0 END) AS inconsistent_holiday FROM repeated_data;
-- 1.1.6.14 Largest nominal hourly gaps
WITH unique_hours AS (SELECT DISTINCT date_time FROM traffic_volume), time_gaps AS (SELECT date_time, LAG(date_time) OVER (ORDER BY date_time) AS previous_timestamp FROM unique_hours), gap_hours AS (SELECT previous_timestamp, date_time AS next_timestamp, ROUND((JULIANDAY(date_time)-JULIANDAY(previous_timestamp))*24,0) AS hours_between FROM time_gaps WHERE previous_timestamp IS NOT NULL) SELECT previous_timestamp, next_timestamp, hours_between, hours_between-1 AS missing_hours FROM gap_hours WHERE hours_between>1 ORDER BY hours_between DESC LIMIT 10;
