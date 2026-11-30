-- Final read-only validation | completed hourly dataset
PRAGMA quick_check;
PRAGMA table_info(traffic_volume_hourly);
WITH h AS (SELECT * FROM traffic_volume_hourly),
s AS (SELECT date_time, MAX(traffic_volume) AS volume, MAX(holiday_corrected) AS holiday, MAX(is_holiday) AS holiday_flag, MAX(traffic_volume_anomaly) AS traffic_flag, MAX(weather_data_anomaly) AS weather_flag, COUNT(*) AS n, SUM(weather_data_anomaly=0) AS eligible FROM traffic_volume_cleaned GROUP BY date_time),
checks(metric,actual,expected) AS (
SELECT 'Raw rows',COUNT(*),48204 FROM traffic_volume UNION ALL
SELECT 'Cleaned rows',COUNT(*),48187 FROM traffic_volume_cleaned UNION ALL
SELECT 'Cleaned unique source rows',COUNT(*),48187 FROM (SELECT DISTINCT holiday,temp,rain_1h,snow_1h,clouds_all,weather_main,weather_description,date_time,traffic_volume FROM traffic_volume_cleaned) UNION ALL
SELECT 'Hourly rows',COUNT(*),40575 FROM h UNION ALL
SELECT 'Unique timestamps',COUNT(DISTINCT date_time),40575 FROM h UNION ALL
SELECT 'Missing traffic',COUNT(*)-COUNT(traffic_volume),0 FROM h UNION ALL
SELECT 'Traffic anomaly hours',SUM(traffic_volume_anomaly),46 FROM h UNION ALL
SELECT 'Weather anomaly hours',SUM(weather_data_anomaly),78 FROM h UNION ALL
SELECT 'Holiday hours',SUM(is_holiday),1203 FROM h UNION ALL
SELECT 'Holiday dates',COUNT(DISTINCT CASE WHEN is_holiday=1 THEN DATE(date_time) END),53 FROM h UNION ALL
SELECT 'Invalid holiday labels',COUNT(*),0 FROM h WHERE holiday_corrected IS NULL OR is_holiday IS NOT (holiday_corrected<>'None') UNION ALL
SELECT 'Invalid flags',COUNT(*),0 FROM h WHERE temp_imputed IS NULL OR temp_imputed NOT IN (0,1) OR traffic_volume_anomaly IS NULL OR traffic_volume_anomaly NOT IN (0,1) OR weather_data_anomaly IS NULL OR weather_data_anomaly NOT IN (0,1) UNION ALL
SELECT 'Imputed temperatures',SUM(temp_imputed),10 FROM h UNION ALL
SELECT 'Invalid imputed values',COUNT(*),0 FROM h WHERE temp_imputed=1 AND (temp IS NULL OR temp_celsius IS NULL OR weather_data_anomaly<>0 OR ABS(temp_celsius-(temp-273.15))>0.0001 OR NOT (date_time BETWEEN '2014-01-31 03:00:00' AND '2014-01-31 06:00:00' OR date_time BETWEEN '2014-02-02 03:00:00' AND '2014-02-02 08:00:00') OR ABS(temp-CASE WHEN date_time LIKE '2014-01-31%' THEN 255.930 ELSE ROUND(255.37+(CAST(STRFTIME('%H',date_time) AS INTEGER)-2)*(255.62-255.37)/7.0,3) END)>0.0001) UNION ALL
SELECT 'Missing temperature',COUNT(*)-COUNT(temp),74 FROM h UNION ALL
SELECT 'Missing Celsius',COUNT(*)-COUNT(temp_celsius),74 FROM h UNION ALL
SELECT 'Missing rain',COUNT(*)-COUNT(rain_1h),75 FROM h UNION ALL
SELECT 'Missing snow',COUNT(*)-COUNT(snow_1h),74 FROM h UNION ALL
SELECT 'Missing clouds',COUNT(*)-COUNT(clouds_all),74 FROM h UNION ALL
SELECT 'Missing weather main',COUNT(*)-COUNT(weather_main),74 FROM h UNION ALL
SELECT 'Missing weather description',COUNT(*)-COUNT(weather_description),74 FROM h UNION ALL
SELECT 'Complete weather hours',COUNT(*),40500 FROM h WHERE temp IS NOT NULL AND temp_celsius IS NOT NULL AND rain_1h IS NOT NULL AND snow_1h IS NOT NULL AND clouds_all IS NOT NULL AND weather_main IS NOT NULL AND weather_description IS NOT NULL UNION ALL
SELECT 'Source rows reconciled',SUM(source_record_count),48187 FROM h UNION ALL
SELECT 'Eligible weather rows',SUM(eligible_weather_record_count),48109 FROM h UNION ALL
SELECT 'Hourly source mismatches',COUNT(*),0 FROM h LEFT JOIN s USING(date_time) WHERE s.date_time IS NULL OR h.traffic_volume IS NOT s.volume OR h.holiday_corrected IS NOT s.holiday OR h.is_holiday IS NOT s.holiday_flag OR h.traffic_volume_anomaly IS NOT s.traffic_flag OR h.weather_data_anomaly IS NOT s.weather_flag OR h.source_record_count IS NOT s.n OR h.eligible_weather_record_count IS NOT s.eligible UNION ALL
SELECT 'Missing source timestamps',COUNT(*),0 FROM s LEFT JOIN h USING(date_time) WHERE h.date_time IS NULL UNION ALL
SELECT 'Expected hours',CAST(ROUND((JULIANDAY(MAX(date_time))-JULIANDAY(MIN(date_time)))*24)+1 AS INTEGER),52551 FROM h UNION ALL
SELECT 'Missing hours',CAST(ROUND((JULIANDAY(MAX(date_time))-JULIANDAY(MIN(date_time)))*24)+1 AS INTEGER)-COUNT(DISTINCT date_time),11976 FROM h
)
SELECT metric,actual,expected,CASE WHEN actual=expected THEN 'PASS' ELSE 'FAIL' END AS status FROM checks
UNION ALL SELECT 'OVERALL',SUM(CASE WHEN actual=expected THEN 0 ELSE 1 END),0,CASE WHEN SUM(CASE WHEN actual=expected THEN 0 ELSE 1 END)=0 THEN 'PASS' ELSE 'FAIL' END FROM checks;
