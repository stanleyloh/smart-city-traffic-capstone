
# Annual Traffic Volume Analysis (2012–2017)

## 1. Analysis Objectives

This analysis addresses Part 1, Task 1.2 of the Smart City Traffic Analytics Capstone Project using the Metro Interstate Traffic Volume dataset.

The primary objectives are to:

- Calculate the total observed annual traffic volume from 2012 to 2017.
- Compare annual traffic volumes across consecutive years.
- Identify significant increases and decreases in observed traffic volume.
- Derive meaningful analytical observations.

Additional analytical objectives include:

- Assessing the influence of temporal completeness on annual traffic volume comparisons.
- Calculating average hourly traffic volumes to account for differences in observation counts.
- Evaluating the sensitivity of analytical results to flagged traffic anomalies.
- Ensuring analytical accuracy, traceability and reproducibility.

## 2. Analytical Dataset and Scope

### 2.1 Data Source

| Attribute | Description |
|---|---|
| Dataset | Metro Interstate Traffic Volume |
| Database | SQLite |
| Database file | traffic.db |
| Analytical table | traffic_volume_hourly |
| Analytical granularity | One record per observed hour |
| Analysis period | 2012–2017 |
| Total available hourly records | 40,575 |
| Hourly records within analysis period | 34,042 |
| Missing traffic volume values | 0 |
| SQL reference | SQL 74–82 |

### 2.2 Dataset Readiness

The analytical dataset was prepared through the preceding data validation, cleaning, hourly consolidation, temporal completeness assessment and missing attribute treatment stages.

The following readiness checks were performed before commencing the annual analysis.

| Validation Metric | Expected | Actual | Status |
|---|---:|---:|---|
| Total hourly records | 40,575 | 40,575 | PASS |
| Unique timestamps | 40,575 | 40,575 | PASS |
| Missing traffic volume values | 0 | 0 | PASS |
| Flagged traffic observations | 46 | 46 | PASS |
| Flagged weather observations | 78 | 78 | PASS |
| Imputed temperature observations | 10 | 10 | PASS |
| Earliest timestamp | 2012-10-02 09:00:00 | 2012-10-02 09:00:00 | PASS |
| Latest timestamp | 2018-09-30 23:00:00 | 2018-09-30 23:00:00 | PASS |

All eight readiness checks passed.

The consolidated hourly table was selected to prevent double-counting traffic volumes associated with multiple weather observations recorded at the same timestamp.

### 2.3 Analysis Scope

Only observations within the following period were included:

- Start boundary: 2012-01-01 00:00:00, inclusive.
- End boundary: 2018-01-01 00:00:00, exclusive.

Although the source dataset contains observations from 2018, these were excluded because the annual traffic analysis requirement specifies 2012–2017.

The first available observation in 2012 occurs on 2 October 2012 at 09:00.

Consequently, 2012 represents a partial calendar year.

## 3. Analysis Methodology

### 3.1 Annual Traffic Volume

Annual traffic volume was calculated by summing all observed hourly traffic volumes within each calendar year.

Formula:

    Annual Traffic Volume = SUM(Hourly Traffic Volume)

Missing hourly observations were not treated as zero traffic volume and were not imputed.

The resulting annual totals therefore represent observed traffic volumes rather than estimated full-year traffic volumes.

### 3.2 Year-on-Year Absolute Change

Year-on-year absolute change was calculated as the difference between the current year's observed traffic volume and the preceding year's observed traffic volume.

Formula:

    YoY Absolute Change = Current Year Volume - Previous Year Volume

The SQLite LAG() window function was used to retrieve the preceding year's traffic volume.

### 3.3 Year-on-Year Percentage Change

Year-on-year percentage change was calculated using the following formula:

    YoY Percentage Change =
        (Current Year Volume - Previous Year Volume)
        / Previous Year Volume × 100

The NULLIF() function was used to prevent division-by-zero errors.

Year-on-year changes for 2012 were returned as NULL because no preceding-year observations were available.

### 3.4 Temporal Completeness

Two temporal completeness metrics were calculated.

Dataset period completeness:

    Dataset Completeness (%) =
        Observed Hours / Expected Dataset Period Hours × 100

Calendar year completeness:

    Calendar Completeness (%) =
        Observed Hours / Expected Calendar Year Hours × 100

Dataset period completeness measures coverage within the available dataset date range.

Calendar year completeness measures coverage against the entire calendar year.

This distinction is particularly important for 2012 because observations only commenced in October.

Leap years were accounted for when calculating expected calendar year hours.

A continuous hourly timeline without daylight-saving adjustments was used, consistent with the preceding temporal completeness assessment.

### 3.5 Average Hourly Traffic Volume

Average hourly traffic volume was calculated as follows:

    Average Hourly Traffic Volume =
        Total Observed Traffic Volume / Observed Hours

This supplementary metric reduces the direct influence of differing observation counts when comparing annual traffic intensity.

Year-on-year absolute and percentage changes in average hourly traffic volume were also calculated.

### 3.6 Traffic Anomaly Sensitivity Analysis

Traffic observations previously flagged using the traffic_volume_anomaly attribute were retained in the primary analysis.

A separate sensitivity analysis was performed by comparing:

- Annual traffic volumes with and without flagged observations.
- Average hourly traffic volumes with and without flagged observations.
- Absolute differences between both scenarios.
- Percentage differences between both scenarios.

No flagged observations were deleted or modified.

### 3.7 Numerical Precision

Full numerical precision was retained during intermediate calculations.

Percentage changes, temporal completeness percentages and average hourly traffic volumes were rounded to four decimal places in the SQL outputs.

Annual traffic volumes and absolute annual traffic volume changes were retained as integers.

## 4. Annual Traffic Volume Results

| Year | Observed Hours | Total Observed Traffic Volume |
|---|---:|---:|
| 2012 | 2,103 | 6,785,754 |
| 2013 | 7,294 | 24,139,878 |
| 2014 | 4,501 | 14,718,915 |
| 2015 | 3,593 | 11,706,145 |
| 2016 | 7,838 | 25,032,183 |
| 2017 | 8,713 | 29,420,221 |
| **Total** | **34,042** | **111,803,096** |

The highest observed annual traffic volume occurred in 2017, with 29,420,221 recorded vehicle passages.

The lowest observed annual traffic volume occurred in 2012, with 6,785,754 recorded vehicle passages.

However, the relatively low observed total in 2012 is influenced by its partial calendar year coverage.

The combined observed traffic volume across the analysis period was 111,803,096.

## 5. Year-on-Year Traffic Volume Comparison

| Year | Total Traffic Volume | Previous Year Volume | YoY Absolute Change | YoY Change (%) |
|---|---:|---:|---:|---:|
| 2012 | 6,785,754 | NULL | NULL | NULL |
| 2013 | 24,139,878 | 6,785,754 | +17,354,124 | +255.7435% |
| 2014 | 14,718,915 | 24,139,878 | -9,420,963 | -39.0266% |
| 2015 | 11,706,145 | 14,718,915 | -3,012,770 | -20.4687% |
| 2016 | 25,032,183 | 11,706,145 | +13,326,038 | +113.8380% |
| 2017 | 29,420,221 | 25,032,183 | +4,388,038 | +17.5296% |

The observed annual traffic volume increased substantially in 2013, declined during 2014 and 2015, and subsequently increased in 2016 and 2017.

The largest observed percentage increase occurred in 2013.

The largest observed percentage decrease occurred in 2014.

However, these changes must be interpreted alongside the temporal completeness assessment because the annual observation counts differ substantially.

## 6. Annual Temporal Completeness Assessment

### 6.1 Dataset Period Completeness

| Year | Expected Dataset Hours | Observed Hours | Missing Dataset Hours | Dataset Completeness (%) |
|---|---:|---:|---:|---:|
| 2012 | 2,175 | 2,103 | 72 | 96.6897% |
| 2013 | 8,760 | 7,294 | 1,466 | 83.2648% |
| 2014 | 8,760 | 4,501 | 4,259 | 51.3813% |
| 2015 | 8,760 | 3,593 | 5,167 | 41.0160% |
| 2016 | 8,784 | 7,838 | 946 | 89.2304% |
| 2017 | 8,760 | 8,713 | 47 | 99.4635% |
| **Total** | **45,999** | **34,042** | **11,957** | |

### 6.2 Calendar Year Completeness

| Year | Expected Calendar Hours | Observed Hours | Unobserved Calendar Hours | Calendar Completeness (%) |
|---|---:|---:|---:|---:|
| 2012 | 8,784 | 2,103 | 6,681 | 23.9413% |
| 2013 | 8,760 | 7,294 | 1,466 | 83.2648% |
| 2014 | 8,760 | 4,501 | 4,259 | 51.3813% |
| 2015 | 8,760 | 3,593 | 5,167 | 41.0160% |
| 2016 | 8,784 | 7,838 | 946 | 89.2304% |
| 2017 | 8,760 | 8,713 | 47 | 99.4635% |
| **Total** | **52,608** | **34,042** | **18,566** | |

### 6.3 Coverage Classification

The following descriptive coverage classifications were introduced for analytical interpretation.

| Classification | Criteria |
|---|---|
| Partial calendar year | Known partial-year dataset coverage |
| Low temporal coverage | Below 60% calendar completeness |
| Incomplete temporal coverage | 60% to below 95% calendar completeness |
| High temporal coverage | 95% calendar completeness and above |

These thresholds are project-specific analytical conventions rather than established industry standards.

The partial calendar year classification takes precedence over the percentage-based classifications.

### 6.4 Annual Coverage Assessment

| Year | Calendar Completeness (%) | Coverage Assessment |
|---|---:|---|
| 2012 | 23.9413% | Partial calendar year |
| 2013 | 83.2648% | Incomplete temporal coverage |
| 2014 | 51.3813% | Low temporal coverage |
| 2015 | 41.0160% | Low temporal coverage |
| 2016 | 89.2304% | Incomplete temporal coverage |
| 2017 | 99.4635% | High temporal coverage |

### 6.5 Interpretation

The 2012 dataset is 96.6897% complete within its available dataset period but represents only 23.9413% of the full calendar year.

The years 2014 and 2015 contain substantial missing observation periods, including a prolonged gap spanning portions of both years.

The combined number of missing dataset hours in 2014 and 2015 was 9,426.

In contrast, 2017 contains only 47 missing hourly observations and provides the highest calendar year completeness within the analysis period.

Differences in temporal completeness substantially influence the observed annual traffic volumes.

Consequently, annual traffic totals should not be interpreted independently of observation coverage.

## 7. Average Hourly Traffic Volume Analysis

### 7.1 Annual Average Hourly Traffic Volume

| Year | Observed Hours | Total Traffic Volume | Average Hourly Traffic |
|---|---:|---:|---:|
| 2012 | 2,103 | 6,785,754 | 3,226.7019 |
| 2013 | 7,294 | 24,139,878 | 3,309.5528 |
| 2014 | 4,501 | 14,718,915 | 3,270.1433 |
| 2015 | 3,593 | 11,706,145 | 3,258.0420 |
| 2016 | 7,838 | 25,032,183 | 3,193.6952 |
| 2017 | 8,713 | 29,420,221 | 3,376.5891 |

### 7.2 Year-on-Year Average Hourly Traffic Changes

| Year | Average Hourly Traffic | YoY Absolute Change | YoY Change (%) |
|---|---:|---:|---:|
| 2012 | 3,226.7019 | NULL | NULL |
| 2013 | 3,309.5528 | +82.8509 | +2.5677% |
| 2014 | 3,270.1433 | -39.4095 | -1.1908% |
| 2015 | 3,258.0420 | -12.1013 | -0.3701% |
| 2016 | 3,193.6952 | -64.3468 | -1.9750% |
| 2017 | 3,376.5891 | +182.8939 | +5.7267% |

### 7.3 Comparison of Annual and Hourly Traffic Changes

| Year | Annual Traffic YoY Change (%) | Average Hourly YoY Change (%) | Calendar Completeness (%) |
|---|---:|---:|---:|
| 2012 | NULL | NULL | 23.9413% |
| 2013 | +255.7435% | +2.5677% | 83.2648% |
| 2014 | -39.0266% | -1.1908% | 51.3813% |
| 2015 | -20.4687% | -0.3701% | 41.0160% |
| 2016 | +113.8380% | -1.9750% | 89.2304% |
| 2017 | +17.5296% | +5.7267% | 99.4635% |

Average hourly traffic volumes remained considerably more stable than observed annual traffic volumes.

This indicates that differences in the number of recorded hourly observations are a major contributor to fluctuations in observed annual traffic volume.

However, average hourly traffic volume does not fully eliminate potential sampling bias associated with missing seasons, weekdays, weekends or hours of the day.

## 8. Traffic Anomaly Sensitivity Analysis

### 8.1 Distribution of Flagged Traffic Observations

Traffic observations with hourly traffic volumes below 100 were previously flagged during data preparation.

| Year | Observed Hours | Flagged Hours | Flagged Hours (%) |
|---|---:|---:|---:|
| 2012 | 2,103 | 0 | 0.0000% |
| 2013 | 7,294 | 0 | 0.0000% |
| 2014 | 4,501 | 0 | 0.0000% |
| 2015 | 3,593 | 3 | 0.0835% |
| 2016 | 7,838 | 43 | 0.5486% |
| 2017 | 8,713 | 0 | 0.0000% |
| **Total** | **34,042** | **46** | **0.1351%** |

All 46 flagged traffic observations in the complete dataset occurred within the annual analysis period.

Of these observations:

- Three occurred in 2015.
- Forty-three occurred in 2016.
- No flagged traffic observations occurred in the remaining years.

### 8.2 Impact on Annual Traffic Volume

| Year | Original Total | Anomaly-Excluded Total | Difference | Change (%) |
|---|---:|---:|---:|---:|
| 2012 | 6,785,754 | 6,785,754 | 0 | 0.0000% |
| 2013 | 24,139,878 | 24,139,878 | 0 | 0.0000% |
| 2014 | 14,718,915 | 14,718,915 | 0 | 0.0000% |
| 2015 | 11,706,145 | 11,706,078 | -67 | -0.0006% |
| 2016 | 25,032,183 | 25,031,727 | -456 | -0.0018% |
| 2017 | 29,420,221 | 29,420,221 | 0 | 0.0000% |
| **Total** | **111,803,096** | **111,802,573** | **-523** | **-0.0005%** |

### 8.3 Impact on Average Hourly Traffic Volume

| Year | Original Average | Anomaly-Excluded Average | Difference | Change (%) |
|---|---:|---:|---:|---:|
| 2012 | 3,226.7019 | 3,226.7019 | 0.0000 | 0.0000% |
| 2013 | 3,309.5528 | 3,309.5528 | 0.0000 | 0.0000% |
| 2014 | 3,270.1433 | 3,270.1433 | 0.0000 | 0.0000% |
| 2015 | 3,258.0420 | 3,260.7460 | +2.7039 | +0.0830% |
| 2016 | 3,193.6952 | 3,211.2543 | +17.5591 | +0.5498% |
| 2017 | 3,376.5891 | 3,376.5891 | 0.0000 | 0.0000% |

### 8.4 Sensitivity Analysis Findings

Excluding all flagged traffic observations reduced the combined observed traffic volume by 523 vehicle passages, equivalent to approximately 0.0005%.

The maximum annual impact on observed traffic volume occurred in 2016, with a reduction of 0.0018%.

The maximum annual impact on average hourly traffic volume also occurred in 2016, with an increase of 0.5498%.

The overall annual traffic trends and rankings remained unchanged following the exclusion of flagged observations.

### 8.5 Analytical Decision

Flagged traffic observations were retained in the primary annual traffic analysis because:

- Their validity could not be conclusively established or rejected.
- Their exclusion had a negligible impact on observed annual traffic volumes.
- Their exclusion had a relatively small impact on average hourly traffic volumes.
- Their exclusion did not materially alter the principal analytical findings.
- Retention preserves the original observed traffic measurements.

This decision applies specifically to the annual traffic volume analysis.

The sensitivity of subsequent statistical analyses and machine learning models to these observations should be evaluated separately.

## 9. Key Analytical Observations

### 9.1 Observation 1: Influence of Temporal Completeness

Observed annual traffic volume increased by 255.7435% in 2013 compared with 2012.

However, average hourly traffic volume increased by only 2.5677%.

Calendar year completeness increased from 23.9413% in 2012 to 83.2648% in 2013.

The substantial increase in observed annual traffic volume is therefore largely associated with increased observation coverage rather than a comparable increase in average traffic intensity.

This highlights the importance of incorporating data completeness when interpreting annual traffic trends.

### 9.2 Observation 2: Apparent Traffic Decline in 2014 and 2015

Observed annual traffic volume decreased by 39.0266% in 2014 and 20.4687% in 2015.

However, calendar year completeness was only 51.3813% and 41.0160%, respectively.

Average hourly traffic volume decreased by only 1.1908% in 2014 and 0.3701% in 2015.

The substantial reductions in observed annual traffic volumes cannot therefore be interpreted as equivalent reductions in actual traffic demand.

### 9.3 Observation 3: Recovery in Temporal Coverage in 2016

Observed annual traffic volume increased by 113.8380% in 2016.

During the same period, average hourly traffic volume decreased by 1.9750%.

Calendar year completeness improved from 41.0160% in 2015 to 89.2304% in 2016.

The apparent recovery in observed annual traffic volume was therefore largely associated with improved data availability rather than increased average traffic intensity.

### 9.4 Observation 4: Highest Recorded Traffic Intensity in 2017

The highest observed annual traffic volume occurred in 2017, with 29,420,221 recorded vehicle passages.

The year also recorded the highest average hourly traffic volume of 3,376.5891 vehicles per observed hour.

Compared with 2016:

- Observed annual traffic volume increased by 17.5296%.
- Average hourly traffic volume increased by 5.7267%.
- Calendar year completeness improved from 89.2304% to 99.4635%.

Unlike several earlier years, 2017 demonstrated increases in both observed annual traffic volume and average hourly traffic volume.

With only 47 missing hourly observations, 2017 provides the strongest calendar year coverage within the analysis period.

Nevertheless, differences in temporal sampling between years remain a limitation when interpreting changes in traffic demand.

### 9.5 Observation 5: Minimal Impact of Flagged Traffic Anomalies

The exclusion of all 46 flagged traffic observations reduced the combined observed annual traffic volume by approximately 0.0005%.

The maximum annual change in average hourly traffic volume was 0.5498%.

The principal annual traffic trends remained unchanged.

This supports the decision to retain flagged observations in the primary annual traffic analysis while preserving their anomaly indicators for subsequent analyses.

### 9.6 Recommended Capstone Observations

The following two observations are recommended for the primary capstone submission:

1. Differences in temporal completeness substantially influence observed annual traffic volumes, as demonstrated by the comparison between 2012 and 2013.
2. The year 2017 recorded the highest observed annual traffic volume and average hourly traffic volume, supported by the highest calendar year completeness within the analysis period.

The remaining observations provide supplementary analytical evidence.

## 10. Limitations and Assumptions

### 10.1 Partial Calendar Year Coverage

The dataset begins on 2 October 2012.

The observed annual traffic volume for 2012 does not represent a complete calendar year and cannot be directly compared with full-year traffic volumes without qualification.

### 10.2 Missing Hourly Observations

Substantial missing observation periods exist, particularly in 2014 and 2015.

Missing hourly traffic volumes were not imputed or extrapolated.

Observed annual traffic volumes should therefore not be interpreted as complete annual traffic demand.

### 10.3 Potential Sampling Bias

Average hourly traffic volume accounts for differences in the number of observed hours but does not fully correct for potential sampling bias.

Missing observations may be distributed unevenly across:

- Seasons and months.
- Weekdays and weekends.
- Public holidays.
- Peak and off-peak traffic periods.
- Weather conditions.

Consequently, average hourly traffic volumes may not be fully representative of their respective calendar years.

### 10.4 Traffic Anomaly Validity

Flagged traffic observations were identified using a project-specific low-volume threshold.

Their validity could not be independently established.

Although their impact on annual traffic analysis was small, this does not establish that the observations are valid or that they will have negligible effects on other analytical tasks.

### 10.5 Temporal Assumptions

Expected hourly observations were calculated using a continuous hourly timeline without daylight-saving adjustments.

Leap years were accounted for in the calendar year completeness calculations.

### 10.6 Coverage Classification Thresholds

The 60% and 95% temporal completeness thresholds were selected as descriptive analytical conventions for this project.

They do not represent established industry standards.

High temporal completeness does not necessarily guarantee that the observed data is representative.

### 10.7 Causal Interpretation

The analysis is descriptive rather than causal.

Observed changes in traffic volumes cannot be attributed to specific economic, demographic, environmental or transportation-related factors without additional supporting evidence.

### 10.8 Geographic Scope

The findings relate to traffic observations represented by the Metro Interstate Traffic Volume dataset.

They should not be generalised to an entire city, road network or broader geographic region without additional representative data.

### 10.9 Numerical Rounding

Displayed values are rounded to four decimal places where applicable.

Minor differences may arise when subtracting or comparing independently rounded values.

Intermediate calculations were performed using unrounded values.

## 11. Validation and Reproducibility

### 11.1 SQL Execution References

| SQL Reference | Description | Status |
|---|---|---|
| SQL 74 | Analytical dataset readiness validation | PASS |
| SQL 75 | Annual traffic volume calculation | PASS |
| SQL 76 | Annual aggregation reconciliation | PASS |
| SQL 77 | Year-on-year absolute change calculation | PASS |
| SQL 78 | Year-on-year percentage change calculation | PASS |
| SQL 79 | Annual temporal completeness calculation | PASS |
| SQL 80 | Average hourly traffic volume analysis | PASS |
| SQL 81 | Traffic anomaly sensitivity analysis | PASS |
| SQL 82 | Consolidated annual traffic analysis | PASS |

### 11.2 Annual Aggregation Reconciliation

| Validation Metric | Expected | Actual | Status |
|---|---:|---:|---|
| Total years | 6 | 6 | PASS |
| Aggregated hours | 34,042 | 34,042 | PASS |
| Source hours | 34,042 | 34,042 | PASS |
| Hour difference | 0 | 0 | PASS |
| Aggregated traffic volume | 111,803,096 | 111,803,096 | PASS |
| Source traffic volume | 111,803,096 | 111,803,096 | PASS |
| Traffic volume difference | 0 | 0 | PASS |

The annual aggregation reconciled exactly with the underlying hourly observations.

### 11.3 Consolidated Analytical Validation

The consolidated annual traffic analysis returned six rows and thirteen columns.

The following analytical components were checked against previously validated results:

- Annual traffic volumes.
- Year-on-year absolute changes.
- Year-on-year percentage changes.
- Observed hourly counts.
- Expected calendar year hours.
- Unobserved calendar year hours.
- Calendar year completeness.
- Average hourly traffic volumes.
- Year-on-year average hourly absolute changes.
- Year-on-year average hourly percentage changes.
- Flagged traffic observation counts.
- Temporal coverage classifications.

All twelve analytical component checks passed.

### 11.4 Database Integrity

All SQL queries executed during the annual traffic volume analysis were read-only.

No database tables, records or attribute values were modified.

The original analytical dataset was preserved throughout the analysis.

### 11.5 Reproducibility

The annual traffic analysis was reproduced using the validated traffic_volume_hourly table generated through the preceding data preparation SQL scripts.

The analytical SQL queries were consolidated into:

    part1_data_analytics/sql/07_annual_traffic_analysis.sql

The local DB Browser workspace is maintained separately in:

    part1_data_analytics/sql/07_annual_traffic_analysis.sqbpro

The DB Browser project file is excluded from version control.

#### 11.5.1 Reproducibility Test Environment

| Attribute | Description |
|---|---|
| Verification date | 30 November 2026 |
| Database engine | SQLite |
| Execution environment | DB Browser for SQLite |
| Original analytical database | traffic.db |
| Reproducibility test database | traffic_reproducibility_test.db |
| Analytical table | traffic_volume_hourly |
| SQL script | 07_annual_traffic_analysis.sql |
| SQL references | SQL 74–82 |
| Execution method | Individual query execution |
| Database modifications | None |

The reproducibility test database was independently reconstructed from the original CSV dataset during the preceding end-to-end data preparation verification.

The existing test database was reused to verify the consolidated annual traffic analysis script without modifying the original analytical database.

#### 11.5.2 Reproducibility Verification Results

Each analytical query was executed individually against the reproducibility test database.

The returned results were compared against the previously validated analytical results obtained from the original database.

| SQL Reference | Description | Reproducibility Status |
|---|---|---|
| SQL 74 | Analytical dataset readiness validation | PASS |
| SQL 75 | Annual traffic volume calculation | PASS |
| SQL 76 | Annual aggregation reconciliation | PASS |
| SQL 77 | Year-on-year absolute change calculation | PASS |
| SQL 78 | Year-on-year percentage change calculation | PASS |
| SQL 79 | Annual temporal completeness assessment | PASS |
| SQL 80 | Average hourly traffic volume analysis | PASS |
| SQL 81 | Traffic anomaly sensitivity analysis | PASS |
| SQL 82 | Consolidated annual analytical results | PASS |

| Verification Metric | Result |
|---|---:|
| Total analytical queries | 9 |
| Successfully reproduced queries | 9 |
| Failed queries | 0 |
| Identified discrepancies | 0 |
| Reproducibility success rate | 100% |

#### 11.5.3 Key Reproduced Analytical Results

| Analytical Metric | Original Result | Reproduced Result | Status |
|---|---:|---:|---|
| Total available hourly records | 40,575 | 40,575 | PASS |
| Annual analysis period | 2012–2017 | 2012–2017 | PASS |
| Observed hourly records | 34,042 | 34,042 | PASS |
| Total observed traffic volume | 111,803,096 | 111,803,096 | PASS |
| Expected dataset period hours | 45,999 | 45,999 | PASS |
| Missing dataset period hours | 11,957 | 11,957 | PASS |
| Expected calendar year hours | 52,608 | 52,608 | PASS |
| Unobserved calendar year hours | 18,566 | 18,566 | PASS |
| Flagged traffic observations | 46 | 46 | PASS |
| Anomaly-excluded traffic volume | 111,802,573 | 111,802,573 | PASS |
| Highest observed annual traffic year | 2017 | 2017 | PASS |
| Highest observed annual traffic volume | 29,420,221 | 29,420,221 | PASS |
| Highest average hourly traffic | 3,376.5891 | 3,376.5891 | PASS |
| Highest calendar year completeness | 99.4635% | 99.4635% | PASS |

#### 11.5.4 Database Integrity

All nine analytical queries were read-only.

No database tables, records, schemas or attribute values were modified during reproducibility verification.

No transaction management workarounds were required.

The original analytical database and the independently reconstructed test database were preserved.

#### 11.5.5 Verification Scope and Limitations

The reproducibility verification confirms that the consolidated analytical SQL script reproduces the previously validated annual traffic analysis results using the independently reconstructed dataset.

The verification was based on individual SQL query execution and comparison of returned analytical results.

It does not constitute a complete cell-by-cell comparison of the underlying databases.

Successful reproducibility does not independently establish the validity of the original source observations or eliminate the methodological limitations documented in Section 10.

#### 11.5.6 Reproducibility Conclusion

All nine analytical queries were successfully reproduced without identified discrepancies.

The consolidated annual traffic analysis script demonstrated consistent analytical results across the original analytical database and the independently reconstructed test database.

No SQL amendments were required following reproducibility verification.

The annual traffic analysis is considered reproducible within the defined verification scope.

The consolidated SQL script and supporting analytical documentation are ready for version control publication.

## 12. Conclusion

The annual traffic volume analysis successfully calculated and validated observed traffic volumes from 2012 to 2017.

A total of 111,803,096 vehicle passages were recorded across 34,042 observed hourly intervals.

The analysis identified substantial fluctuations in observed annual traffic volumes. However, the temporal completeness assessment demonstrated that these fluctuations were strongly influenced by differences in observation coverage.

Average hourly traffic volumes remained considerably more stable across the analysis period.

The year 2017 recorded both the highest observed annual traffic volume and the highest average hourly traffic volume, supported by the strongest calendar year completeness.

The traffic anomaly sensitivity analysis demonstrated that excluding flagged low-volume observations did not materially alter the principal annual analytical findings.

Accordingly, flagged observations were retained in the primary analysis, while missing hourly observations remained unimputed.

The validated analytical results provide a foundation for subsequent statistical analyses, visualisation and dashboard development.

---

**Analysis Status:** Analytical calculations completed, validated and successfully reproduced.

**Documentation Date:** 30 November 2026

**Analytical Dataset:** traffic_volume_hourly

**Analysis Period:** 2012–2017

**SQL References:** SQL 74–82

**SQL Script Consolidation:** Completed

**Reproducibility Verification:** Completed (9/9 queries passed)

**Reproducibility Success Rate:** 100%

**Database Modifications During Analysis:** None

**Pending Activities:** Version control publication.