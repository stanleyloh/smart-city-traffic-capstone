# Power BI Traffic Intelligence Dashboard

## 1. Objective

Task 4 of Part 1 presents an interactive analysis of the Metro Interstate Traffic Volume dataset using Power BI Desktop. The dashboard examines daily traffic trends, hourly patterns, weather conditions and temperature relationships, with KPI cards and interactive slicers.

## 2. Data preparation

The original CSV contains 48,204 records and nine columns. Power Query reproduces the SQLite cleaning and hourly consolidation methodology established in the preceding tasks.

- Remove 17 exact duplicate records, leaving 48,187 source records.
- Correct invalid zero Kelvin temperatures and the extreme rainfall value of 9,831.3 mm to null.
- Identify potentially anomalous traffic volumes below 100 vehicles per hour and suspicious weather records.
- Correct holiday labels across observed hours of identified holiday dates.
- Consolidate repeated timestamps into one hourly observation, retaining maximum traffic volume, holiday indicators and anomaly flags. Aggregate eligible weather measurements and retain distinct weather labels.
- Interpolate ten missing temperature observations using surrounding valid measurements; retain remaining missing values as null.
- Convert Kelvin to Celsius and derive calendar attributes, hour of day, weekend indicator and traffic category.
- Do not manufacture missing hourly observations or replace them with zero traffic.

The final hourly dataset contains 40,575 unique timestamps and 16 columns before analytical feature engineering. The analytical table contains 30 columns, including two DAX classification/sorting columns.

### Data quality summary

| Metric | Result |
|---|---:|
| Observed hours | 40,575 |
| Expected hours within observed date range | 52,551 |
| Missing hours | 11,976 |
| Temporal completeness | 77.2107% |
| Duplicate hourly timestamps | 0 |
| Missing traffic volumes | 0 |
| Flagged traffic hours | 46 |
| Flagged weather hours | 78 |
| Missing temperatures | 74 |
| Imputed temperatures | 10 |
| First observation | 2012-10-02 09:00 |
| Last observation | 2018-09-30 23:00 |

## 3. SQLite reconciliation

The processed Power Query dataset was compared with the SQLite hourly reference export (`data/processed/traffic_hourly_sqlite_reference.csv`). All 40,575 timestamp keys matched. Across 15 non-key columns, 608,542 values matched exactly and 83 matched within the numeric tolerance of 0.000001. No mismatches remained. Feature engineering was subsequently validated across 486,900 values (12 features × 40,575 rows).

## 4. Data model

The model contains two loaded tables: `traffic_analytics` (hourly fact table) and `dim_calendar` (2,190 dates). The active one-to-many relationship runs from `dim_calendar[Date]` to `traffic_analytics[calendar_date]`, with single-direction filtering. The calendar is marked as a date table. Intermediate Power Query queries are retained for reproducibility but are not loaded into the model.

Traffic categories are defined as Low (<4,500), Medium (4,500–5,500 inclusive), and High (>5,500). A hidden sort column preserves this order. Weather classification distinguishes single conditions, comma-separated multiple conditions, and missing weather.

## 5. DAX measures

```dax
Total Hours Analyzed = COUNTROWS(traffic_analytics)
Total Traffic Volume = SUM(traffic_analytics[traffic_volume])
Average Traffic Volume = AVERAGE(traffic_analytics[traffic_volume])
Average Temperature Celsius = AVERAGE(traffic_analytics[temp_celsius])
Minimum Traffic Volume = MIN(traffic_analytics[traffic_volume])
Maximum Traffic Volume = MAX(traffic_analytics[traffic_volume])
High Traffic Hours = COALESCE(CALCULATE([Total Hours Analyzed], KEEPFILTERS(traffic_analytics[traffic_volume] > 5500)), 0)
Congestion Rate = DIVIDE([High Traffic Hours], [Total Hours Analyzed])
Valid Temperature Hours = COUNT(traffic_analytics[temp_celsius])
Temperature Completeness = DIVIDE([Valid Temperature Hours], [Total Hours Analyzed])
Flagged Traffic Hours = COALESCE(CALCULATE([Total Hours Analyzed], KEEPFILTERS(traffic_analytics[traffic_volume_anomaly] = 1)), 0)
```

Additional daily coverage measures distinguish source completeness from the number of observations selected by analytical slicers. The revised coverage logic was tested using a complete day under an hour-range filter (Section 8). The PBIX is the authoritative implementation of these revised measures.

## 6. Analytical visualisations

### 6.1 Daily average traffic (2015–2017)

The line chart uses calendar date and average traffic volume, restricted to 2015–2017. Daily averages are based on observed hourly records, not assumed full-day coverage.

| Year | Observed days | Observed hours | Complete days | Partial days | Hourly weighted average |
|---|---:|---:|---:|---:|---:|
| 2015 | 195 | 3,593 | 68 | 127 | 3,258.0420 |
| 2016 | 366 | 7,838 | 212 | 154 | 3,193.6952 |
| 2017 | 365 | 8,713 | 344 | 21 | 3,376.5891 |

2017 has the highest weighted average of the three years. Complete-day and anomaly-exclusion sensitivity checks preserve the annual ordering of mean daily averages. Extreme daily averages are more sensitive to coverage and anomalies. On 23 July 2016, the daily average was 277.25 vehicles per hour despite complete coverage, with 20 flagged traffic hours. Christmas Day was the lowest-average observed day in 2015 and 2017.

### 6.2 Hourly average traffic (2017)

The column chart displays hours 0–23 in ascending order, restricted to 2017. Coverage is 8,713 of 8,760 expected hours (99.4635%).

| Pattern | Hour | Average vehicles/hour |
|---|---|---:|
| Morning peak | 07:00 | 4,819.5359 |
| Overall peak | 16:00 | 5,834.3691 |
| Lowest average | 03:00 | 385.8072 |

The afternoon peak exceeds the morning peak by approximately 21.06%. The pattern is consistent with commuting activity, but the dataset does not establish the cause.

### 6.3 Weather conditions

The horizontal bar chart ranks single weather conditions by average traffic volume. Combined and missing conditions are excluded from this visual, but retained in the model and available through the weather slicer.

| Classification | Hours | Share of all observed hours |
|---|---:|---:|
| Single weather condition | 35,153 | 86.6371% |
| Multiple weather conditions | 5,348 | 13.1805% |
| Missing weather | 74 | 0.1824% |

| Condition | Hours | Average vehicles/hour |
|---|---:|---:|
| Smoke | 2 | 4,443.0000 |
| Haze | 462 | 3,694.1991 |
| Clouds | 15,042 | 3,623.0559 |
| Rain | 2,628 | 3,432.8565 |
| Thunderstorm | 238 | 3,218.7269 |
| Snow | 1,248 | 3,175.6426 |
| Clear | 13,365 | 3,055.3258 |
| Drizzle | 179 | 3,034.8324 |
| Fog | 52 | 2,797.3846 |
| Mist | 1,936 | 2,793.1978 |
| Squall | 1 | 420.0000 |

The highest-to-lowest difference is 4,023 vehicles/hour (Smoke versus Squall). Both categories have extremely small samples. With a minimum of ten observations per condition, Haze and Mist become the extremes, with a difference of 901.0013 vehicles/hour (32.2570% relative to Mist). At a threshold of 1,000 observations, Clouds and Mist differ by 829.8581 vehicles/hour. These thresholds are illustrative sensitivity scenarios, not statistical significance tests.

An inclusive sensitivity analysis counts an hour under each distinct weather token present. Clouds becomes the highest-average condition (3,623.4307), while Squall remains the lowest (2,061.75, four observations). Smoke falls from first to fifth. Inclusive category counts overlap and must not be summed as unique hours.

### 6.4 Temperature versus traffic volume

The scatter chart uses temperature in Celsius on the X-axis, traffic volume on the Y-axis, and the unique hourly timestamp as its grouping field. Average aggregation on both axes preserves the original values because each timestamp identifies one row. Missing temperatures are excluded.

| Metric | Result |
|---|---:|
| Valid paired observations | 40,501 |
| Missing temperatures excluded | 74 |
| Temperature range | -29.76°C to 36.92°C |
| Traffic range | 0 to 7,280 vehicles/hour |
| Pearson correlation | 0.1394 |
| Squared correlation | 1.9424% |

The overall relationship is weakly positive. Temperature alone explains little of the variation in traffic under a simple linear model. Average traffic is higher in several warmer temperature bands: 4,416.1557 at 25–<30°C and 4,773.1141 at 30–<35°C. The 35–<40°C band has only seven observations and should not be generalised.

The lowest temperature occurred on 18 December 2016 at 08:00 (-29.76°C, 1,462 vehicles). The highest occurred on 28 May 2018 at 16:00 (36.92°C, 3,810 vehicles). Maximum traffic occurred on 9 March 2017 at 16:00 (7,280 vehicles, -2.4°C). Two zero-traffic observations on 23 July 2016 are flagged. These observations are retained for transparency rather than automatically discarded.

Power BI may sample scatter points; the correlation and numerical summaries are calculated from the full eligible dataset, not from rendered markers.

## 7. KPI cards and slicers

| KPI | Unfiltered value |
|---|---:|
| Total Hours Analyzed | 40,575 |
| Average Traffic Volume | 3,290.65 vehicles/hour |
| Average Temperature Celsius | 8.24°C |

The hour-range slicer supports hours 0–23. Weather uses exact stored labels, including combined conditions and missing values. Traffic category supports Low, Medium and High. Slicers filter the KPI cards and analytical charts while preserving each chart's own year and weather restrictions. Slicer-to-slicer interactions are disabled to retain independent selection options.

## 8. Validation

SQLite and DAX comparisons were performed for overall and annual metrics, traffic categories, daily summaries, hourly profiles, weather classifications and rankings, sample-size sensitivity, inclusive weather analysis, temperature bands and extreme observations.

The following interactive scenarios were also checked against SQLite results:

| Scenario | Hours | Average traffic | Average temperature (°C) |
|---|---:|---:|---:|
| Unfiltered | 40,575 | 3,290.65 | 8.24 |
| Combined weather: Clear,Clouds | 2 | 3,655.00 | 25.28 |
| Hour range: 07–09 | 5,000 | 4,587.36 | 5.59 |
| Weather: Clear | 13,365 | 3,055.33 | 8.53 |
| Traffic category: High | 6,107 | 6,066.61 | 9.96 |
| 07–09, Clear, High | 521 | 6,142.59 | 5.46 |

Selecting Clear,Clouds correctly leaves the single-weather chart empty and the 2017 hourly chart empty because the selected records do not meet those visual restrictions.

For 23 July 2016 under hour filtering, SQLite and DAX both returned three selected observations, total traffic of 4,380, average traffic of 1,460 and source completeness of 100% (Complete Day). This confirms that hour filtering does not incorrectly reduce source completeness in the tested scenario. Separate weather and category coverage-independence tests were not performed.

The final dashboard screenshot shows all three baseline KPIs, reset slicers, four analytical charts, header and data limitation notes. The weather chart requires scrolling to view all eleven categories.

## 9. Dashboard presentation

The single-page dashboard uses a 1,600 × 1,140 custom canvas, navy header, light grey background, three aligned KPI cards, three slicers and a two-by-two chart layout. A footer explains missing observations, partial coverage, weather exclusions, rare categories, scatter sampling and non-causal interpretation.

## 10. Reproduction instructions

1. Clone the repository and obtain the original Metro Interstate Traffic Volume CSV from its original dataset source.
2. Place the CSV in `data/raw/` and execute the preceding SQLite preparation scripts in their documented order.
3. Export the final hourly SQLite reference to `data/processed/traffic_hourly_sqlite_reference.csv` with the expected 16 columns.
4. Open `part1_data_analytics/powerbi/traffic_intelligence_dashboard.pbix` in Power BI Desktop.
5. Update the raw CSV and SQLite reference source paths in Power Query to match the local environment. The original implementation uses local absolute paths.
6. Refresh the model and reset all slicers. Verify the baseline KPIs in Section 7 and the model row counts in Sections 2–4.
7. Repeat the interactive checks in Section 8 as required.

The PBIX save, Git commit and fresh-environment refresh are separate completion checks; this document does not claim they have already been performed.

## 11. Limitations

Temporal coverage is incomplete and uneven, including a substantial gap during 2014–2015. Observed totals are not estimates of complete annual traffic. Daily lines may connect across missing dates, and filtered daily averages describe selected hours only. Temperature interpolation uses surrounding observations and would require reconsideration for prospective prediction to avoid future information leakage. Flagged records are not necessarily confirmed errors. Weather and temperature associations may be confounded by season, time of day and other factors. No causal relationship is established.
