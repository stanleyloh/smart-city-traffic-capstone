# Data Quality Assessment

**Project:** Smart City Traffic Intelligence — From Data Analytics to AI-Powered Mobility  
**Phase:** Part 1 – Data Analytics  
**Assessment date:** 29 November 2026  
**Dataset:** Metro Interstate Traffic Volume  
**Database:** SQLite, `traffic_volume`  
**Validation script:** [01_data_validation.sql](../part1_data_analytics/sql/01_data_validation.sql)

## 1. Objective

Assess completeness, uniqueness, validity, consistency and temporal coverage before data cleaning, exploratory analysis and machine learning. Findings below are based on the executed SQL queries; remediation measures are proposals, not completed transformations.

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

## 3. Data quality findings

| Dimension | Finding | Proposed treatment |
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

## 6. Temporal coverage

| Year | Raw records | Distinct timestamps | Distinct days |
|---|---:|---:|---:|
| 2012 | 2,559 | 2,103 | 91 |
| 2013 | 8,573 | 7,294 | 356 |
| 2014 | 4,839 | 4,501 | 214 |
| 2015 | 4,373 | 3,593 | 195 |
| 2016 | 9,306 | 7,838 | 366 |
| 2017 | 10,605 | 8,713 | 365 |
| 2018 | 7,949 | 6,533 | 273 |

The largest gap is between 2014-08-08 01:00 and 2015-06-11 20:00 (7,386 missing nominal hourly slots). The second largest contains 242 missing slots. Calculations do not explicitly account for daylight saving time. Annual totals are not directly comparable without accounting for coverage.

## 7. Proposed cleaning and transformation strategy

1. Preserve the original CSV and raw SQLite table unchanged.
2. Remove exact duplicate rows in a derived dataset.
3. Flag invalid numerical readings before aggregation; retain anomaly indicators for auditability.
4. Consolidate to one row per timestamp. Retain one consistent traffic volume, average valid temperature and cloud observations provisionally, retain consistent snowfall, and investigate rainfall conflicts before selecting an aggregation rule. Preserve distinct weather labels rather than arbitrarily choosing the first row.
5. Derive date-level holiday/event indicators from observed labels, subject to checking conflicting labels and missing holiday dates. State Fair should not automatically be treated as a public holiday. Consider an external calendar if appropriate.
6. Preserve temporal gaps. Use timestamp-aware lag and rolling features, chronological train/test splits, and avoid training sequences across missing intervals. Fit any learned imputation or preprocessing on training data only.
7. Revalidate the derived dataset and record row counts, missing values, uniqueness and transformation decisions.

The expected hourly row count is 40,575 if all observed timestamps are retained. Final aggregation, imputation and zero-volume handling decisions remain open.

## 8. Limitations and conclusion

The dataset has no detected SQL NULL values but contains exact duplicates, repeated timestamps, invalid measurements, sparse holiday labels and substantial temporal gaps. The cause of anomalies and gaps cannot be established from these observations alone. A separate cleaned hourly dataset is recommended before traffic trend analysis or modelling. The raw dataset remains the reference for reproducibility. This assessment is based on SQL result screenshots rather than an independent rerun against the source database.
