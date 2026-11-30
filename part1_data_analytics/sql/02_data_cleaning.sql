-- Smart City Traffic Intelligence | SQLite
-- Reconstructed transformation script; run ONLY on a separate raw database copy.
-- Prerequisite: traffic_volume contains the original nine source columns.
-- Deliberately no DROP or IF NOT EXISTS: existing derived table must not be overwritten.
-- Execute as a script; if any statement fails, stop and ROLLBACK.
BEGIN TRANSACTION;

CREATE TABLE traffic_volume_cleaned AS
SELECT DISTINCT holiday, temp, rain_1h, snow_1h, clouds_all,
       weather_main, weather_description, date_time, traffic_volume
FROM traffic_volume;

UPDATE traffic_volume_cleaned SET temp = NULL WHERE temp = 0;
-- Target the documented anomalous reading, not all rainfall above a heuristic threshold.
UPDATE traffic_volume_cleaned SET rain_1h = NULL
WHERE date_time = '2016-07-11 17:00:00' AND ABS(rain_1h - 9831.3) < 0.0001;

ALTER TABLE traffic_volume_cleaned ADD COLUMN temp_celsius REAL;
UPDATE traffic_volume_cleaned SET temp_celsius = ROUND(temp - 273.15, 3);

ALTER TABLE traffic_volume_cleaned ADD COLUMN traffic_volume_anomaly INTEGER NOT NULL DEFAULT 0;
UPDATE traffic_volume_cleaned SET traffic_volume_anomaly = 1 WHERE traffic_volume < 100;

ALTER TABLE traffic_volume_cleaned ADD COLUMN holiday_corrected TEXT;
ALTER TABLE traffic_volume_cleaned ADD COLUMN is_holiday INTEGER NOT NULL DEFAULT 0;
-- Abort validation if a date has conflicting source labels.
WITH holiday_dates AS (
    SELECT DATE(date_time) AS event_date, MAX(holiday) AS event_name
    FROM traffic_volume_cleaned WHERE holiday <> 'None'
    GROUP BY DATE(date_time)
)
UPDATE traffic_volume_cleaned
SET holiday_corrected = COALESCE((SELECT event_name FROM holiday_dates
    WHERE event_date = DATE(traffic_volume_cleaned.date_time)), 'None');
UPDATE traffic_volume_cleaned SET is_holiday = CASE WHEN holiday_corrected <> 'None' THEN 1 ELSE 0 END;

ALTER TABLE traffic_volume_cleaned ADD COLUMN weather_data_anomaly INTEGER NOT NULL DEFAULT 0;
UPDATE traffic_volume_cleaned SET weather_data_anomaly = 1
WHERE ABS(temp - 276.793) < 0.0001 AND rain_1h = 0 AND snow_1h = 0
  AND clouds_all = 64 AND weather_main = 'Clouds' AND weather_description = 'broken clouds';

-- Validation gate: CHECK failure rolls back the transaction when using INSERT OR ROLLBACK.
CREATE TEMP TABLE cleaning_validation_gate (passed INTEGER NOT NULL CHECK (passed = 1));
INSERT OR ROLLBACK INTO cleaning_validation_gate
SELECT CASE WHEN
    (SELECT COUNT(*) FROM traffic_volume) = 48204
    AND COUNT(*) = 48187 AND COUNT(DISTINCT date_time) = 40575
    AND COUNT(*) - COUNT(temp) = 10 AND COUNT(*) - COUNT(rain_1h) = 1
    AND COUNT(*) - COUNT(temp_celsius) = 10
    AND SUM(weather_data_anomaly) = 78
    AND COUNT(DISTINCT CASE WHEN traffic_volume_anomaly = 1 THEN date_time END) = 46
    AND COUNT(DISTINCT CASE WHEN is_holiday = 1 THEN date_time END) = 1203
    AND COUNT(DISTINCT CASE WHEN is_holiday = 1 THEN DATE(date_time) END) = 53
    AND COUNT(holiday_corrected) = COUNT(*)
    AND NOT EXISTS (SELECT 1 FROM traffic_volume_cleaned WHERE holiday <> 'None'
        GROUP BY DATE(date_time) HAVING COUNT(DISTINCT holiday) > 1)
    THEN 1 ELSE 0 END
FROM traffic_volume_cleaned;
DROP TABLE cleaning_validation_gate;
COMMIT;

-- Read-only reconciliation (expected: 48187, 40575, 5430, 10, 1, 46, 78, 1203).
SELECT COUNT(*) AS cleaned_rows, COUNT(DISTINCT date_time) AS unique_hours,
    (SELECT COUNT(*) FROM (SELECT date_time FROM traffic_volume_cleaned GROUP BY date_time HAVING COUNT(*) > 1)) AS repeated_hours,
    COUNT(*) - COUNT(temp) AS missing_temp, COUNT(*) - COUNT(rain_1h) AS missing_rain,
    COUNT(DISTINCT CASE WHEN traffic_volume_anomaly = 1 THEN date_time END) AS flagged_traffic_hours,
    SUM(weather_data_anomaly) AS flagged_weather_rows,
    COUNT(DISTINCT CASE WHEN is_holiday = 1 THEN date_time END) AS holiday_hours
FROM traffic_volume_cleaned;
