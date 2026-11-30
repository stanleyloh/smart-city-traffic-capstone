# Data Quality Assessment

**Project:** Smart City Traffic Intelligence — From Data Analytics to AI-Powered Mobility  
**Phase:** Part 1 – Data Analytics  
**Assessment date:** 29 November 2026  
**Dataset:** Metro Interstate Traffic Volume  
**Database:** SQLite (`traffic_volume`, `traffic_volume_cleaned`, `traffic_volume_hourly`)
**Validation script:** [01_data_validation.sql](../part1_data_analytics/sql/01_data_validation.sql)

## 1. Objective

Assess completeness, uniqueness, validity, consistency and temporal coverage before data cleaning, exploratory analysis and machine learning. This document records the initial assessment, completed transformations and reported validation results through working SQL 73. Initial findings refer to raw observations; later sections refer to derived tables.

## 2. Dataset profile

| Metric | Result |
|---|---:|
| Raw records | 48,204 |
| Attributes | 9 |
| Earliest timestamp | 2012-10-02 09:00:00 |
| Latest timestamp | 2018-09-30 23:00:00 |
| Distinct timestamps | 40,575 |
| Distinct full records | 48,187 |
| Excess exact duplicate rows | 17 |
| Timestamps with multiple observations | 5,445 |
| Rows in excess of one per timestamp | 7,629 |

## 3. Initial data quality findings

| Dimension | Finding | Initial proposed treatment |
|---|---|---|
| Completeness | No SQL NULL values in any of the nine columns; no empty or space-only values in the four text fields tested | Preserve raw data; validate semantic missingness separately |
| Exact duplicates | 17 excess identical rows | Remove exact duplicates in derived data |
| Temporal uniqueness | 5,445 timestamps have multiple observations | Consolidate to hourly grain without discarding distinct weather categories |
| Target consistency | All 5,445 repeated timestamps have consistent traffic volume | Retain one traffic volume per timestamp; do not sum repeated values |
| Temperature validity | 10 readings of 0 K | Flag as invalid and convert to missing in derived data; assess suitable treatment |
| Rainfall validity | One reading of 9,831.3 mm | Flag as implausible and convert to missing pending investigation |
| Traffic volume validity | Two zero-volume observations; no negative values | Flag and investigate; do not assume zero is erroneous |
| Other numerical validity | No negative rainfall or snowfall; no cloud coverage outside 0–100% | Retain subject to further checks |
| Weather consistency | 78 timestamps with conflicting temperature, 9 rainfall, 32 cloud coverage; none for snowfall or holiday | Investigate and document aggregation rules |
| Holiday labelling | 61 labelled rows across 53 dates, all at midnight | Derive date-level event labels; distinguish holidays from special events |
| Temporal coverage | Largest gap contains 7,386 nominal missing hourly slots | Preserve gaps; avoid interpolation across prolonged missing periods |

SQLite's default TRIM removes ordinary spaces, not every whitespace character. Absence of SQL NULL values does not establish semantic completeness.

## 4. Numerical profile (raw observations)

| Variable | Minimum | Maximum | Mean (rounded) |
|---|---:|---:|---:|
| Temperature (K) | 0 | 310.07 | 281.21 |
| Rainfall (mm) | 0 | 9831.3 | 0.33 |
| Snowfall (mm) | 0 | 0.51 | 0.00 |
| Cloud coverage (%) | 0 | 100 | 49.36 |
| Traffic volume | 0 | 7280 | 3259.82 |

These statistics include anomalies and repeated timestamps and should not be treated as cleaned hourly statistics.

### 4.1 Anomaly investigation

- Four zero-temperature observations on 31 January 2014 (03:00–06:00) and six on 2 February 2014 (03:00–08:00). All have zero rain, snow and cloud coverage and clear weather. A collection failure or default substitution is possible but unconfirmed.
- Rainfall of 9,831.3 mm on 11 July 2016 at 17:00, with traffic volume 5,535 and weather description `very heavy rain`. The numerical reading is implausible; the categorical label need not be discarded automatically.
- Zero traffic volume on 23 July 2016 at 18:00 and 23:00. Road closure or sensor failure are possible explanations, not established facts.
- The rainfall screening threshold of 100 mm/hour is a heuristic for investigation, not a universal validity boundary.

## 5. Categorical profile

| Weather category | Raw records | Percentage |
|---|---:|---:|
| Clouds | 15,164 | 31.46% |
| Clear | 13,391 | 27.78% |
| Mist | 5,950 | 12.34% |
| Rain | 5,672 | 11.77% |
| Snow | 2,876 | 5.97% |
| Drizzle | 1,821 | 3.78% |
| Haze | 1,360 | 2.82% |
| Thunderstorm | 1,034 | 2.15% |
| Fog | 912 | 1.89% |
| Smoke | 20 | 0.04% |
| Squall | 4 | 0.01% |

Percentages describe raw rows, not distinct hours. Rare categories should not automatically be removed. The holiday field contains 48,143 `None` rows and 61 event-labelled rows. `None` is a literal category, not SQL NULL. Midnight-only labelling means raw holiday frequencies do not represent the proportion of holiday hours.

## 6. Data cleaning and transformation

### 6.1 Raw data preservation

The original CSV and `traffic_volume` table are retained as the reference. Transformations were applied to derived tables. The original read-only validation script remains separate from transformation scripts.

### 6.2 Exact duplicate removal

17 excess identical rows were removed in `traffic_volume_cleaned`, reducing 48,204 raw rows to 48,187 while retaining 40,575 distinct timestamps. Repeated timestamps decreased from 5,445 to 5,430. Repeated weather observations were not treated as exact duplicates.

### 6.3 Invalid numerical value treatment

Ten zero-Kelvin measurements and the implausible 9,831.3 mm rainfall measurement were treated as missing in the derived data. Celsius was derived from Kelvin by subtracting 273.15. The rainfall screening threshold is a dataset-specific heuristic, not a universal physical limit. Other numerical attributes were retained.

### 6.4 Traffic volume anomaly detection

`traffic_volume_anomaly` flags traffic volume below 100 vehicles per hour (1 = flagged, 0 = not flagged). This is a screening rule, not proof of erroneous readings. All 46 flagged hourly observations, including two zero-volume observations, were retained. No traffic volume values were imputed.

### 6.5 Holiday label correction

Non-`None` labels were propagated to observed hours on the same date using `holiday_corrected` and `is_holiday`. There were 53 identified event dates and no conflicting event names. At hourly grain, 53 originally labelled hours became 1,203 labelled hours, including 1,150 newly labelled hours. Coverage of observed hours on identified dates improved from 4.41% to 100%. The remaining 39,372 hours are labelled non-event. This does not verify the completeness of the external holiday calendar; State Fair and other source events are included in the indicator.

### 6.6 Weather anomaly detection

A suspicious recurring combination was flagged using `weather_data_anomaly`: temperature 276.793 K (tolerance 0.0001), zero rain and snow, cloud coverage 64%, `Clouds`, and `broken clouds`. The combination occurred in 78 source records at 78 distinct timestamps. It is a suspected anomaly, not a confirmed collection failure. Flagged records were retained for traceability but excluded from hourly weather aggregation. Four timestamps had alternative eligible weather observations; 74 had none. Traffic measurements were preserved at all 78 timestamps.

### 6.7 Hourly consolidation

The cleaned table contained 35,145 timestamps with one record, 3,602 with two, 1,514 with three, 276 with four, 36 with five and two with six. Repeated timestamps had no conflicting traffic volumes or corrected holiday labels. Weather variations affected 78 timestamps for temperature, 9 for rain, 32 for clouds, 5,349 for weather main and 5,386 for description; snowfall had no conflicts.

| Attribute | Consolidation rule |
|---|---|
| date_time | Group by timestamp |
| traffic_volume | MAX of consistent measurements, not SUM |
| holiday_corrected, is_holiday | MAX of consistent corrected values |
| temp, rain_1h, clouds_all | AVG of eligible non-NULL values |
| snow_1h | MAX of eligible values |
| weather_main, weather_description | GROUP_CONCAT(DISTINCT eligible values) |
| temp_celsius | Derived from aggregated Kelvin, rounded to 3 decimals |
| anomaly flags | MAX across source records |
| source_record_count | Count all cleaned source records |
| eligible_weather_record_count | Count source records not flagged for weather anomaly |

The hourly table contains 40,575 rows, consolidating 7,612 excess cleaned rows (15.80%). Source counts reconcile to 48,187, of which 48,109 are eligible for weather aggregation. Eligibility does not imply that every weather attribute is present. SQL 54–57 passed structural, missingness, anomaly recovery and source-to-hourly consistency checks before imputation. Multi-label weather fields require token-aware category analysis; the two concatenated fields do not necessarily preserve label-description pairings. Averaging conflicting weather readings is a documented analytical convention, not verification of the true weather measurement.

## 7. Temporal completeness assessment

### 7.1 Overall temporal coverage

| Metric | Result |
|---|---:|
| First timestamp | 2012-10-02 09:00:00 |
| Last timestamp | 2018-09-30 23:00:00 |
| Expected nominal hours | 52,551 |
| Observed hours | 40,575 |
| Missing hours | 11,976 |
| Temporal completeness | 77.2107% |
| Missing percentage | 22.7893% |

Expected hours were calculated on an inclusive continuous hourly timeline, without explicit daylight-saving adjustments.

### 7.2 Temporal gap analysis

| Missing hours per gap | Gaps | Missing hours |
|---|---:|---:|
| 1 | 2,192 | 2,192 |
| 2–6 | 320 | 856 |
| 7–24 | 65 | 742 |
| Over 24 | 11 | 8,186 |
| Total | 2,588 | 11,976 |

Only 11 gaps exceed 24 hours, but account for 68.35% of missing hours. The largest gap contains 7,386 hours (307.75 days).

| Missing interval start | Missing interval end | Hours |
|---|---|---:|
| 2014-08-08 02:00:00 | 2015-06-11 19:00:00 | 7386 |
| 2013-10-27 02:00:00 | 2013-11-06 03:00:00 | 242 |
| 2015-06-14 21:00:00 | 2015-06-19 17:00:00 | 117 |
| 2014-04-29 09:00:00 | 2014-05-04 04:00:00 | 116 |
| 2015-10-23 12:00:00 | 2015-10-27 07:00:00 | 92 |

### 7.3 Annual completeness

| Year | Raw rows | Distinct days | Expected hours | Observed hours | Missing hours | Completeness (%) |
|---|---:|---:|---:|---:|---:|---:|
| 2012 | 2,559 | 91 | 2,175 | 2,103 | 72 | 96.6897 |
| 2013 | 8,573 | 356 | 8,760 | 7,294 | 1,466 | 83.2648 |
| 2014 | 4,839 | 214 | 8,760 | 4,501 | 4,259 | 51.3813 |
| 2015 | 4,373 | 195 | 8,760 | 3,593 | 5,167 | 41.0160 |
| 2016 | 9,306 | 366 | 8,784 | 7,838 | 946 | 89.2304 |
| 2017 | 10,605 | 365 | 8,760 | 8,713 | 47 | 99.4635 |
| 2018 | 7,949 | 273 | 6,552 | 6,533 | 19 | 99.7100 |

2012 and 2018 cover partial calendar years. 2014 and 2015 account for 9,426 missing hours (78.71% of all missing hours). 2017 is the most complete full year. Annual traffic totals must be presented as observed totals alongside coverage; even hourly averages may be biased by the hours and seasons sampled.

### 7.4 Monthly completeness

SQL 62 assessed all 72 months from October 2012 through September 2018. Nine consecutive full months (September 2014–May 2015) contain no observations. August 2014 has 16.5323% coverage and June 2015 has 20.6944%. Coverage improves substantially from May 2016 onward. The cause of missingness is unknown.

### 7.5 Hour-of-day completeness

SQL 63 assessed all 24 clock hours. Coverage ranges from 74.8402% at 09:00 (551 missing) to 79.4521% at 23:00 (450 missing). Missingness affects every hour; the modest differences do not establish random missingness. SQL 64 reconciled 52,551 expected hours, 40,575 observed hours, 11,976 missing hours and 2,588 gaps, returning PASS.

### 7.6 Missing timestamp treatment

Missing timestamps remain absent. No synthetic traffic targets were inserted. Lag and rolling features must respect elapsed time and avoid bridging gaps as if consecutive rows were consecutive hours. Use chronological evaluation and report coverage alongside annual comparisons.

## 8. Missing attribute value treatment

### 8.1 Missing Attribute Assessment

Following hourly consolidation and temporal completeness assessment,
the dataset was assessed for missing attribute values.

The consolidated dataset contained 40,575 unique hourly observations.

| Attribute | Missing Values | Missing Percentage |
|---|---:|---:|
| temp | 84 | 0.2070% |
| temp_celsius | 84 | 0.2070% |
| rain_1h | 75 | 0.1848% |
| snow_1h | 74 | 0.1824% |
| clouds_all | 74 | 0.1824% |
| weather_main | 74 | 0.1824% |
| weather_description | 74 | 0.1824% |

No missing values were identified in the timestamp, traffic volume,
holiday attributes or existing data quality indicators.

### 8.2 Missingness Pattern and Overlap Analysis

Missing weather attributes were assessed collectively to identify
overlapping missingness patterns and avoid double-counting affected
observations.

| Missingness Pattern | Records | Percentage |
|---|---:|---:|
| Complete weather attributes | 40,490 | 99.7905% |
| All weather attributes missing | 74 | 0.1824% |
| Temperature only missing | 10 | 0.0246% |
| Rainfall only missing | 1 | 0.0025% |
| Total | 40,575 | 100.0000% |

A total of 85 hourly observations contained at least one missing
weather attribute.

### 8.3 Investigation of Neighbouring Weather Observations

The ten temperature-only missing observations were investigated
using neighbouring valid temperature measurements.

Two missing temperature blocks were identified:

| Missing Block | Start | End | Records |
|---|---|---|---:|
| Block 1 | 2014-01-31 03:00 | 2014-01-31 06:00 | 4 |
| Block 2 | 2014-02-02 03:00 | 2014-02-02 08:00 | 6 |

Neighbouring temperature observations were assessed to determine whether controlled interpolation was appropriate.

| Block | Previous valid timestamp | Kelvin | Next valid timestamp | Kelvin |
|---|---|---:|---|---:|
| 1 | 2014-01-31 02:00 | 255.93 | 2014-01-31 07:00 | 255.93 |
| 2 | 2014-02-02 02:00 | 255.37 | 2014-02-02 09:00 | 255.62 |

The boundary observations and missing blocks were contiguous in nominal hourly time. The validated estimates were:

| Timestamp | Kelvin | Celsius |
|---|---:|---:|
| 2014-01-31 03:00 | 255.930 | -17.220 |
| 2014-01-31 04:00 | 255.930 | -17.220 |
| 2014-01-31 05:00 | 255.930 | -17.220 |
| 2014-01-31 06:00 | 255.930 | -17.220 |
| 2014-02-02 03:00 | 255.406 | -17.744 |
| 2014-02-02 04:00 | 255.441 | -17.709 |
| 2014-02-02 05:00 | 255.477 | -17.673 |
| 2014-02-02 06:00 | 255.513 | -17.637 |
| 2014-02-02 07:00 | 255.549 | -17.601 |
| 2014-02-02 08:00 | 255.584 | -17.566 |

### 8.4 Missing Value Treatment Strategy

A selective treatment approach was adopted to preserve data
integrity and minimise unsupported assumptions.

| Missingness Category | Records | Treatment |
|---|---:|---|
| All weather attributes missing | 74 | Retain NULL |
| Temperature only missing | 10 | Linear interpolation |
| Rainfall only missing | 1 | Retain NULL |
| Complete weather attributes | 40,490 | No modification |

Records containing entirely missing weather attributes were retained
because their traffic volume observations remained available.

The missing rainfall observation was not replaced with zero,
as missing rainfall information does not necessarily indicate
an absence of rainfall.

No missing hourly timestamps were artificially generated.

### 8.5 Temperature Interpolation Implementation

Linear interpolation was applied to the ten temperature-only
missing observations using neighbouring valid measurements.

The interpolation formula was:

T(t) = T0 + ((t - t0) / (t1 - t0)) * (T1 - T0)

Where:

- T(t) represents the estimated temperature.
- T0 represents the preceding valid temperature.
- T1 represents the succeeding valid temperature.
- t0 and t1 represent the corresponding boundary timestamps.
- t represents the missing observation timestamp.

Interpolated temperatures were rounded to three decimal places.

Corresponding Celsius values were calculated using:

Temperature (Celsius) = Temperature (Kelvin) - 273.15

A new data quality indicator, `temp_imputed`, was introduced
to distinguish estimated temperatures from original observations.

| Flag Value | Description |
|---|---|
| 0 | No temperature imputation performed |
| 1 | Temperature estimated through interpolation |

The original measurements remain in `traffic_volume`; the pre-imputation cleaned values remain in `traffic_volume_cleaned`.

Only the consolidated `traffic_volume_hourly` table was modified.

### 8.6 Post-Treatment Validation

Following implementation, validation queries were executed to
verify the interpolated values, temperature conversions,
imputation flags and overall dataset consistency.

| Validation Metric | Before | After |
|---|---:|---:|
| Total hourly observations | 40,575 | 40,575 |
| Unique timestamps | 40,575 | 40,575 |
| Missing traffic volume | 0 | 0 |
| Missing temperature (Kelvin) | 84 | 74 |
| Missing temperature (Celsius) | 84 | 74 |
| Missing rainfall | 75 | 75 |
| Missing snowfall | 74 | 74 |
| Missing cloud coverage | 74 | 74 |
| Missing weather main | 74 | 74 |
| Missing weather description | 74 | 74 |
| Incomplete weather records | 85 | 75 |
| Complete weather records | 40,490 | 40,500 |
| Weather completeness | 99.7905% | 99.8152% |
| Traffic anomaly records | 46 | 46 |
| Weather anomaly records | 78 | 78 |
| Holiday records | 1,203 | 1,203 |

Additional validation confirmed:

- Exactly 10 observations were imputed.
- All 10 interpolated temperature values matched the preview.
- All Kelvin-to-Celsius conversions passed validation.
- No missing or invalid imputation flags were identified.
- No hourly observations were inserted or deleted.
- Source record count remained at 48,187.
- Eligible weather source record count remained at 48,109.

All final aggregate reconciliation criteria passed successfully.

### 8.7 Treatment Outcome and Methodological Limitations

The selective missing value treatment reduced missing temperature
observations by 11.90%, while preserving all 40,575 hourly
traffic observations.

Weather attribute completeness improved from 99.7905% to
99.8152%.

The following methodological limitations were identified:

- Interpolated temperatures are estimates rather than actual
  weather measurements.
- Dataset-specific interpolation boundaries were used in SQLite
  to avoid computationally expensive queries.
- Remaining missing weather values were intentionally retained
  to avoid unsupported assumptions.
- The temperature imputation indicator is validated through
  explicit SQL queries rather than a database-level binary
  CHECK constraint.
- Aggregate reconciliation does not constitute a complete
  cell-by-cell comparison against the original dataset.
- Interpolation uses succeeding observations and may introduce
  future-data leakage if applied directly to predictive models.
- Weather attribute completeness does not represent temporal
  completeness.

For subsequent machine learning activities, missing value treatment
must be evaluated independently within the preprocessing pipeline
to prevent data leakage.

The dataset retains 11,976 missing hourly timestamps, with overall
temporal completeness remaining at 77.2107%.

**SQL 72–73 validation status: PASS (reported execution).**


## 9. Final dataset profile

| Metric | Result |
|---|---:|
| Raw rows | 48,204 |
| Cleaned rows | 48,187 |
| Hourly rows / unique timestamps | 40,575 |
| Hourly attributes | 16 |
| Duplicate hourly timestamps | 0 |
| Missing traffic volume | 0 |
| Traffic anomaly flags | 46 |
| Weather anomaly flags | 78 |
| Holiday/event hours | 1,203 |
| Imputed temperatures | 10 |
| Complete weather rows | 40,500 |
| Incomplete weather rows | 75 |
| Weather row completeness | 99.8152% |
| Temporal completeness | 77.2107% |

## 10. Methodological limitations and reproducibility

- Raw statistics are not hourly statistics. Repeated timestamps must not inflate traffic totals.
- Anomaly thresholds and the recurring weather pattern are screening decisions; their causes are unverified.
- Holiday labels reflect identified source event dates rather than an independently validated public holiday calendar.
- Weather row completeness measures observed rows with all weather fields populated, including imputed values; it does not measure the availability of expected timestamps.
- For forecasting, restore imputed values to missing using `temp_imputed` where appropriate and use only information available at prediction time. Fit learned preprocessing on training data only.
- SQL 68 initially caused an application freeze; the revised preview and dataset-specific update were used instead. SQL 69 was revised without the binary CHECK constraint; subsequent schema and flag checks passed.
- The existing `01_data_validation.sql` contains the initial read-only assessment only. Later transformation and validation scripts still require reconstruction and testing against a separate database copy. The reported results are not an independent rerun of the full pipeline.

## 11. Conclusion

The completed preparation retains all observed hourly traffic measurements, removes duplicate weighting, documents anomaly handling, corrects observed event labels and selectively treats ten missing temperatures. SQL 73 returned PASS for the final aggregate reconciliation. The hourly dataset is suitable for proceeding to exploratory analysis with explicit coverage and missingness caveats. Full pipeline reproducibility remains pending SQL script consolidation and independent testing.


## 12. End-to-End Reproducibility Verification

### 12.1 Verification Environment

- Verification date: 30 November 2026
- Database engine: SQLite
- SQL client: DB Browser for SQLite
- Test database: `traffic_reproducibility_test.db`
- Source dataset: `Metro_Interstate_Traffic_Volume.csv`

A separate SQLite database was created and populated directly
from the original CSV dataset to independently reproduce the
data cleaning and transformation pipeline.

The existing working database, `traffic.db`, was not modified
during reproducibility testing.

### 12.2 SQL Execution Sequence

| SQL Script | Execution Status |
|---|---|
| 01_data_validation.sql | PASS |
| 02_data_cleaning.sql | PASS |
| 03_hourly_consolidation.sql | PASS |
| 04_temporal_completeness.sql | PASS |
| 05_missing_value_treatment.sql | PASS |
| 06_final_data_validation.sql | PASS |

### 12.3 Transaction Management Compatibility

During local execution, DB Browser for SQLite reported the
following error when executing an explicit transaction:

`cannot start a transaction within a transaction`

This occurred because DB Browser for SQLite was already
managing an active database transaction.

For execution within DB Browser, the explicit
`BEGIN TRANSACTION;` and `COMMIT;` statements were
temporarily commented out in the execution copies of:

- `02_data_cleaning.sql`
- `03_hourly_consolidation.sql`
- `05_missing_value_treatment.sql`

All transformation logic and validation gates were retained.

Database changes were committed using the Write Changes
function after successful validation of each transformation.

The original SQL files retain explicit transaction handling
for standalone SQLite execution using a client configured
to stop on SQL errors.

### 12.4 Final Reproducibility Results

| Validation Metric | Result |
|---|---:|
| Raw records | 48,204 |
| Cleaned records | 48,187 |
| Consolidated hourly records | 40,575 |
| Unique hourly timestamps | 40,575 |
| Missing traffic volume | 0 |
| Traffic anomaly hours | 46 |
| Weather anomaly hours | 78 |
| Corrected holiday hours | 1,203 |
| Imputed temperature observations | 10 |
| Invalid imputed values | 0 |
| Invalid data quality flags | 0 |
| Complete weather observations | 40,500 |
| Weather attribute completeness | 99.8152% |
| Temporal completeness | 77.2107% |
| Hourly source reconciliation mismatches | 0 |
| Total final validation checks | 28 |
| Passed validation checks | 28 |
| Failed validation checks | 0 |
| Validation success rate | 100% |

### 12.5 Verification Limitations

The reproducibility assessment confirms that the reconstructed
SQL scripts reproduce the expected dataset metrics, selected
source-level attributes and temperature imputation values.

It does not constitute a complete cell-by-cell comparison
between the original working database and the independently
reconstructed test database.

The temporal completeness assessment continues to use
nominal hourly timestamps without explicit daylight-saving
time adjustments.

### 12.6 Reproducibility Conclusion

The data preparation pipeline was successfully reproduced
from the original CSV dataset in a separate SQLite database.

All 28 final validation checks passed, with zero failed
validation checks and zero detected source reconciliation
mismatches.

The validated hourly dataset is suitable for subsequent
exploratory data analysis, statistical analysis and dashboard
development, subject to the documented data quality and
temporal coverage limitations.

**Overall Reproducibility Validation Status: PASS**
