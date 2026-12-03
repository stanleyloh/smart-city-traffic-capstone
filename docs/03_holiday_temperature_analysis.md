
# Holiday Temperature and Traffic Analysis (2015–2017)

## Document Information

| Item | Details |
|---|---|
| Project | Smart City Traffic Analytics Capstone |
| Component | Part 1 – Data Analytics |
| Task | 1.3 – Holiday Temperature Analysis |
| Dataset | Metro Interstate Traffic Volume |
| Analysis Period | 2015–2017 |
| Analysis Date | 3 December 2026 |
| Database | SQLite |
| Source Table | traffic_volume_hourly |
| SQL Script | 08_holiday_temperature_analysis.sql |
| Status | Analytical Results Validated; Reproducibility Verification Completed |

---

## 1. Analysis Objectives

The objective of this analysis is to examine temperature patterns during New Year's Day and Labor Day between 2015 and 2017 and assess whether changes in temperature appear relevant to traffic conditions.

The specific objectives are to:

- Validate holiday dates and temporal observation coverage.
- Assess the quality and completeness of temperature measurements.
- Calculate descriptive temperature statistics for each holiday.
- Examine hourly temperature patterns.
- Identify notable year-on-year temperature changes.
- Compare traffic volumes across the selected holidays.
- Assess the directional relationship between temperature and traffic changes.
- Document analytical findings and limitations.

---

## 2. Dataset and Analytical Methodology

### 2.1 Source Dataset

The analysis uses the consolidated hourly dataset stored in the `traffic_volume_hourly` table.

This table was established during the preceding data preparation and validation activities and contains 40,575 unique hourly observations.

The relevant attributes include:

| Attribute | Description |
|---|---|
| date_time | Hourly observation timestamp |
| traffic_volume | Recorded hourly traffic volume |
| temp | Temperature in Kelvin |
| temp_celsius | Temperature in degrees Celsius |
| holiday_corrected | Corrected holiday classification |
| is_holiday | Binary holiday indicator |
| temp_imputed | Temperature imputation indicator |
| weather_data_anomaly | Weather anomaly indicator |
| traffic_volume_anomaly | Traffic volume anomaly indicator |

### 2.2 Analytical Scope

The analysis covers six calendar holiday dates.

| Year | New Year's Day | Labor Day |
|---|---|---|
| 2015 | 2015-01-01 | 2015-09-07 |
| 2016 | 2016-01-01 | 2016-09-05 |
| 2017 | 2017-01-01 | 2017-09-04 |

Each holiday is expected to contain 24 hourly observations, resulting in 144 expected calendar hours.

The analysis focuses on observations recorded on the specified holiday dates.

### 2.3 Analytical Approach

The following methodological decisions were adopted:

- Use explicit calendar dates rather than relying solely on dataset holiday classifications.
- Use the consolidated hourly dataset to prevent duplicate counting.
- Retain holidays with no observations in the analytical output.
- Preserve missing observations as NULL rather than assigning zero values.
- Calculate Celsius statistics directly from Kelvin measurements to minimise additional rounding.
- Compare absolute temperature differences rather than percentage changes in Celsius.
- Use matched-hour comparisons where temporal coverage differs.
- Distinguish observed traffic totals from complete daily traffic totals.
- Avoid interpreting descriptive relationships as evidence of causation.

Temperature conversion:

    Temperature (°C) = Temperature (K) - 273.15

Temporal completeness:

    Completeness (%) = Observed Hours / Expected Hours × 100

---

## 3. Holiday Date and Observation Coverage

### 3.1 SQL 83 – Holiday Date and Observation Coverage Validation

The selected holiday dates were compared against the consolidated hourly dataset.

A LEFT JOIN was used to ensure that holidays without observations remained visible in the analytical results.

### 3.2 Results

| Holiday | Date | Expected Hours | Observed Hours | Missing Hours | Completeness (%) |
|---|---|---:|---:|---:|---:|
| New Year's Day 2015 | 2015-01-01 | 24 | 0 | 24 | 0.0000 |
| Labor Day 2015 | 2015-09-07 | 24 | 24 | 0 | 100.0000 |
| New Year's Day 2016 | 2016-01-01 | 24 | 18 | 6 | 75.0000 |
| Labor Day 2016 | 2016-09-05 | 24 | 24 | 0 | 100.0000 |
| New Year's Day 2017 | 2017-01-01 | 24 | 24 | 0 | 100.0000 |
| Labor Day 2017 | 2017-09-04 | 24 | 24 | 0 | 100.0000 |
| **Total** | | **144** | **114** | **30** | **79.1667** |

### 3.3 Coverage Assessment

Of the six selected holiday dates:

- Four holidays have complete hourly coverage.
- One holiday has incomplete hourly coverage.
- One holiday has no available observations.

New Year's Day 2015 falls within the previously identified major temporal gap extending from August 2014 to June 2015.

Consequently, temperature and traffic statistics cannot be calculated for this holiday.

New Year's Day 2016 contains only 18 of the expected 24 hourly observations.

All three Labor Day dates contain complete hourly coverage, providing a more consistent basis for year-on-year comparisons.

### 3.4 Holiday Classification Discrepancy

An additional data quality issue was identified during the validation process.

| Holiday | Recorded Holiday Classification |
|---|---|
| New Year's Day 2015 | NULL – No observations |
| Labor Day 2015 | Labor Day |
| New Year's Day 2016 | New Years Day |
| Labor Day 2016 | Labor Day |
| New Year's Day 2017 | None |
| Labor Day 2017 | Labor Day |

Although all 24 hourly observations are available for New Year's Day 2017, the dataset does not classify the date as a holiday.

This demonstrates that holiday classifications may not comprehensively identify all calendar holidays.

Explicit calendar dates were therefore used throughout this analysis.

No modifications were made to the underlying holiday classification attributes during Task 1.3.

---

## 4. Holiday Temperature Data Quality Assessment

### 4.1 SQL 84 – Temperature Data Quality Assessment

Temperature availability, imputation indicators and anomaly indicators were examined before performing statistical analysis.

### 4.2 Results

| Holiday | Observed Hours | Available Temperatures | Missing Temperatures | Imputed Temperatures | Weather Anomalies | Traffic Anomalies |
|---|---:|---:|---:|---:|---:|---:|
| New Year's Day 2015 | 0 | 0 | 0 | 0 | 0 | 0 |
| Labor Day 2015 | 24 | 24 | 0 | 0 | 0 | 0 |
| New Year's Day 2016 | 18 | 18 | 0 | 0 | 0 | 0 |
| Labor Day 2016 | 24 | 24 | 0 | 0 | 0 | 0 |
| New Year's Day 2017 | 24 | 24 | 0 | 0 | 0 | 0 |
| Labor Day 2017 | 24 | 24 | 0 | 0 | 0 | 0 |
| **Total** | **114** | **114** | **0** | **0** | **0** | **0** |

### 4.3 Data Quality Findings

All 114 available hourly observations contain temperature measurements.

The assessment identified:

- 100% temperature attribute completeness among observed hours.
- No missing temperature attributes within observed records.
- No imputed temperature measurements.
- No flagged weather anomalies.
- No flagged traffic anomalies.
- Consistent Kelvin and Celsius measurement counts.

No additional data cleaning or temperature imputation was required.

However, temperature attribute completeness must be distinguished from temporal completeness.

Although all available records contain temperature measurements, only 79.1667% of the expected holiday calendar hours are represented in the dataset.

The absence of flagged anomalies also does not independently establish that every measurement is accurate.

---

## 5. Holiday Temperature Descriptive Statistics

### 5.1 SQL 85 – Holiday Temperature Descriptive Statistics

Minimum, maximum, average and range statistics were calculated for each selected holiday.

### 5.2 Temperature Statistics in Kelvin

| Holiday | Observations | Minimum (K) | Maximum (K) | Average (K) | Range (K) |
|---|---:|---:|---:|---:|---:|
| New Year's Day 2015 | 0 | N/A | N/A | N/A | N/A |
| Labor Day 2015 | 24 | 291.8500 | 299.6000 | 295.3242 | 7.7500 |
| New Year's Day 2016 | 18 | 263.9900 | 271.9800 | 267.0911 | 7.9900 |
| Labor Day 2016 | 24 | 291.8800 | 297.9900 | 295.0058 | 6.1100 |
| New Year's Day 2017 | 24 | 267.7100 | 271.9000 | 270.0875 | 4.1900 |
| Labor Day 2017 | 24 | 284.9300 | 296.2200 | 291.2862 | 11.2900 |

### 5.3 Temperature Statistics in Celsius

| Holiday | Observations | Minimum (°C) | Maximum (°C) | Average (°C) | Range (°C) |
|---|---:|---:|---:|---:|---:|
| New Year's Day 2015 | 0 | N/A | N/A | N/A | N/A |
| Labor Day 2015 | 24 | 18.7000 | 26.4500 | 22.1742 | 7.7500 |
| New Year's Day 2016 | 18 | -9.1600 | -1.1700 | -6.0589 | 7.9900 |
| Labor Day 2016 | 24 | 18.7300 | 24.8400 | 21.8558 | 6.1100 |
| New Year's Day 2017 | 24 | -5.4400 | -1.2500 | -3.0625 | 4.1900 |
| Labor Day 2017 | 24 | 11.7800 | 23.0700 | 18.1363 | 11.2900 |

### 5.4 Statistical Validation

The following validation checks were satisfied:

- Six holiday dates were retained.
- Temperature statistics were available for five holidays.
- All 114 temperature observations were accounted for.
- Minimum temperatures did not exceed average temperatures.
- Average temperatures did not exceed maximum temperatures.
- Kelvin and Celsius temperature ranges were identical.
- Statistics for New Year's Day 2015 remained NULL.

### 5.5 Preliminary Findings

New Year's Day 2017 recorded a higher observed average temperature than New Year's Day 2016.

Labor Day average temperatures decreased across the three selected years.

Labor Day 2017 recorded both the lowest average Labor Day temperature and the widest observed Labor Day temperature range.

The New Year's Day 2016 statistics represent only the available 18 hours and should not be interpreted as complete daily temperature statistics.

---

## 6. Hourly Temperature Pattern Analysis

### 6.1 SQL 86 – Hourly Temperature Pattern Analysis

A recursive hourly calendar was generated for each selected holiday.

The expected calendar timestamps were compared against the consolidated hourly dataset to identify available and missing observations.

### 6.2 Hourly Calendar Reconciliation

| Metric | Result |
|---|---:|
| Holiday dates | 6 |
| Expected hourly observations | 144 |
| Available hourly observations | 114 |
| Missing hourly observations | 30 |
| Missing temperatures within observed hours | 0 |

### 6.3 Missing Hours

New Year's Day 2015 contains no hourly observations.

The following six hours are missing from New Year's Day 2016:

- 02:00
- 11:00
- 15:00
- 17:00
- 19:00
- 22:00

These missing observations were retained as NULL.

No missing temperature or traffic observations were estimated.

### 6.4 Hourly Temperature Extremes

| Holiday | Minimum Temperature | Time | Maximum Temperature | Time |
|---|---:|---|---:|---|
| Labor Day 2015 | 18.70°C | 07:00 | 26.45°C | 15:00 |
| New Year's Day 2016 | -9.16°C | 06:00 | -1.17°C | 14:00 |
| Labor Day 2016 | 18.73°C | 07:00 | 24.84°C | 15:00 |
| New Year's Day 2017 | -5.44°C | 09:00 | -1.25°C | 14:00 |
| Labor Day 2017 | 11.78°C | 22:00 | 23.07°C | 15:00 |

### 6.5 New Year's Day Temperature Patterns

Both observed New Year's Day dates recorded below-freezing temperatures throughout their available observations.

The 2016 observations exhibited a wider temperature range than those recorded in 2017.

The 2017 observations were generally warmer, particularly during the early morning and late evening hours.

However, incomplete coverage in 2016 required an additional matched-hour comparison before establishing the primary year-on-year temperature change.

### 6.6 Labor Day Temperature Patterns

Labor Day 2015 and 2016 exhibited relatively similar daily temperature patterns, with lower temperatures during the early morning and higher temperatures during the afternoon.

Labor Day 2017 exhibited a more pronounced temperature decline during the late afternoon and evening.

A particularly notable change occurred between 16:00 and 17:00 on Labor Day 2017:

| Time | Temperature |
|---|---:|
| 16:00 | 23.00°C |
| 17:00 | 14.69°C |
| Change | -8.31°C |

This observation was retained because it was not flagged by the established weather anomaly checks.

The cause and accuracy of this temperature change were not independently verified.

---

## 7. Year-on-Year Temperature Comparison

### 7.1 SQL 87A – Conventional Year-on-Year Comparison

Average holiday temperatures were compared against the corresponding holiday in the preceding year.

Temperature changes were calculated as absolute differences:

    YoY Temperature Change = Current Average - Previous Average

### 7.2 Results

| Holiday | 2015 Average (°C) | 2016 Average (°C) | 2017 Average (°C) | 2016 YoY Change (°C) | 2017 YoY Change (°C) |
|---|---:|---:|---:|---:|---:|
| New Year's Day | N/A | -6.0589 | -3.0625 | N/A | +2.9964 |
| Labor Day | 22.1742 | 21.8558 | 18.1363 | -0.3183 | -3.7196 |

The conventional comparison indicates that New Year's Day 2017 was approximately 3°C warmer than the available observations for 2016.

However, the comparison uses different numbers of hourly observations.

### 7.3 SQL 87B – Matched-Hour Temperature Comparison

To improve comparability, New Year's Day temperatures for 2016 and 2017 were compared using only hours available in both years.

Conditional aggregation was used to align observations by hour of day.

### 7.4 Matched-Hour Results

| Metric | Result |
|---|---:|
| Previous year | 2016 |
| Current year | 2017 |
| Matched hours | 18 |
| Previous matched average temperature | -6.0589°C |
| Current matched average temperature | -3.2467°C |
| Matched temperature change | +2.8122°C |
| Minimum hourly temperature change | -0.3400°C |
| Maximum hourly temperature change | +5.0400°C |
| Warmer hours | 15 |
| Cooler hours | 3 |
| Percentage of warmer hours | 83.3333% |

### 7.5 Comparison of Methodologies

| Method | Temperature Change |
|---|---:|
| Conventional comparison | +2.9964°C |
| Matched-hour comparison | +2.8122°C |
| Difference | 0.1842°C |

Both methodologies indicate that New Year's Day 2017 was warmer than New Year's Day 2016.

The matched-hour result of +2.8122°C was selected as the primary analytical finding because it reduces the influence of unequal temporal coverage.

Labor Day comparisons did not require additional coverage adjustment because all three dates contain complete hourly observations.

### 7.6 Year-on-Year Findings

- New Year's Day 2017 was warmer than 2016 across 15 of the 18 matching hours.
- Labor Day average temperature decreased by 0.3183°C between 2015 and 2016.
- Labor Day average temperature decreased by 3.7196°C between 2016 and 2017.
- The cooling observed between 2016 and 2017 was more pronounced than the preceding year's change.

These findings describe differences between individual holiday dates and do not establish a long-term climate trend.

---

## 8. Holiday Traffic Volume Analysis

### 8.1 SQL 88 – Holiday Traffic Volume Analysis

Traffic volume statistics were calculated for each selected holiday to support the assessment of temperature relevance.

### 8.2 Results

| Holiday | Observed Hours | Total Observed Traffic | Average Hourly Traffic | Minimum | Maximum | Range |
|---|---:|---:|---:|---:|---:|---:|
| New Year's Day 2015 | 0 | N/A | N/A | N/A | N/A | N/A |
| Labor Day 2015 | 24 | 58,327 | 2,430.2917 | 255 | 4,660 | 4,405 |
| New Year's Day 2016 | 18 | 32,976 | 1,832.0000 | 533 | 3,498 | 2,965 |
| Labor Day 2016 | 24 | 51,637 | 2,151.5417 | 250 | 4,134 | 3,884 |
| New Year's Day 2017 | 24 | 51,063 | 2,127.6250 | 500 | 3,594 | 3,094 |
| Labor Day 2017 | 24 | 57,484 | 2,395.1667 | 302 | 4,377 | 4,075 |

### 8.3 Traffic Volume Reconciliation

| Metric | Result |
|---|---:|
| Total observed hours | 114 |
| Total observed traffic volume | 251,487 |
| Flagged traffic observations | 0 |

The total observed traffic volume represents the sum of recorded hourly traffic counts rather than the number of unique vehicles.

### 8.4 Traffic Volume Findings

Labor Day 2015 recorded the highest total observed traffic volume among the selected holiday dates.

Labor Day traffic declined in 2016 before recovering in 2017.

New Year's Day 2017 recorded a higher observed average hourly traffic volume than 2016.

However, the total traffic volume recorded on New Year's Day 2016 represents only 18 hours.

Consequently, its observed traffic total should not be directly compared with the complete 24-hour total for 2017 without accounting for unequal temporal coverage.

---

## 9. Temperature and Traffic Relationship Assessment

### 9.1 SQL 89 – Matched-Hour Temperature and Traffic Comparison

Temperature and traffic observations were aligned by holiday and hour of day to assess whether year-on-year changes occurred in the same or opposite directions.

The following calculations were applied:

    Temperature Change = Current Average Temperature
                         - Previous Average Temperature

    Traffic Change = Current Average Hourly Traffic
                     - Previous Average Hourly Traffic

    Traffic Change (%) = Traffic Change
                         / Previous Average Hourly Traffic × 100

### 9.2 Matched-Hour Comparison Results

| Holiday | Period | Matched Hours | Previous Avg. Temp (°C) | Current Avg. Temp (°C) | Temperature Change (°C) |
|---|---|---:|---:|---:|---:|
| New Year's Day | 2016–2017 | 18 | -6.0589 | -3.2467 | +2.8122 |
| Labor Day | 2015–2016 | 24 | 22.1742 | 21.8558 | -0.3183 |
| Labor Day | 2016–2017 | 24 | 21.8558 | 18.1363 | -3.7196 |

| Holiday | Period | Previous Avg. Traffic | Current Avg. Traffic | Absolute Change | Percentage Change |
|---|---|---:|---:|---:|---:|
| New Year's Day | 2016–2017 | 1,832.0000 | 1,988.0000 | +156.0000 | +8.5153% |
| Labor Day | 2015–2016 | 2,430.2917 | 2,151.5417 | -278.7500 | -11.4698% |
| Labor Day | 2016–2017 | 2,151.5417 | 2,395.1667 | +243.6250 | +11.3233% |

### 9.3 Directional Relationship

| Holiday | Period | Temperature Change | Traffic Change | Relationship |
|---|---|---:|---:|---|
| New Year's Day | 2016–2017 | +2.8122°C | +8.5153% | Same direction |
| Labor Day | 2015–2016 | -0.3183°C | -11.4698% | Same direction |
| Labor Day | 2016–2017 | -3.7196°C | +11.3233% | Opposite direction |

New Year's Day 2015–2016 was excluded from the matched-hour comparison because no observations were available for 2015.

### 9.4 Interpretation

Two of the three available year-on-year comparisons exhibited temperature and traffic changes in the same direction.

However, the Labor Day comparison between 2016 and 2017 exhibited the opposite relationship.

Despite a substantial reduction in average temperature, average hourly traffic increased by 11.3233%.

This inconsistency suggests that temperature alone is insufficient to explain the observed changes in holiday traffic volume.

Other potentially relevant factors include:

- Holiday travel demand.
- Day-of-week differences.
- Precipitation and other weather conditions.
- Seasonal travel behaviour.
- Changes in underlying traffic demand.
- Unobserved external events.

These factors were not independently evaluated within this analysis.

The directional assessment is descriptive and does not constitute a statistical correlation or causal analysis.

Formal temperature and traffic correlation analysis will be addressed separately under Task 2.2.

---

## 10. Key Analytical Observations

### Observation 1 – New Year's Day 2017 Was Warmer Than 2016

The matched-hour comparison identified an average temperature increase of 2.8122°C between New Year's Day 2016 and 2017.

Average hourly traffic increased from 1,832 to 1,988 vehicles across the same 18 matching hours, representing an increase of 8.5153%.

This indicates that warmer temperatures coincided with higher observed traffic volumes during this comparison.

However, the analysis does not establish that the temperature increase caused the traffic increase.

### Observation 2 – Labor Day Temperatures Decreased Across the Selected Years

Average Labor Day temperatures decreased from 22.1742°C in 2015 to 21.8558°C in 2016 and subsequently to 18.1363°C in 2017.

The overall decrease between 2015 and 2017 was approximately 4.04°C.

Labor Day 2017 also exhibited the widest observed daily temperature range of 11.29°C.

These findings describe the selected holiday observations rather than a general climatic trend.

### Observation 3 – Temperature and Traffic Changes Were Not Consistent

Labor Day 2016 recorded lower temperatures and lower traffic volumes than Labor Day 2015.

However, Labor Day 2017 recorded substantially lower temperatures while average hourly traffic increased by 11.3233%.

The opposing changes demonstrate that lower temperatures do not necessarily coincide with lower holiday traffic volumes.

Temperature should therefore be considered alongside other potentially relevant explanatory variables.

### Observation 4 – Temporal Coverage Influences Comparability

New Year's Day 2015 contained no observations, while New Year's Day 2016 contained only 75% of the expected hourly observations.

The conventional temperature comparison between 2016 and 2017 produced an increase of 2.9964°C.

After aligning matching hours, the estimated increase was 2.8122°C.

This demonstrates the importance of accounting for unequal temporal coverage when comparing holiday conditions.

### Observation 5 – Holiday Classification Requires Calendar Validation

New Year's Day 2017 was not identified as a holiday in the dataset despite containing all 24 expected hourly observations.

Reliance solely on the dataset holiday classification would therefore have excluded a relevant holiday date.

Explicit calendar date selection improved the completeness of the analytical scope.

---

## 11. Consolidated Results, Limitations and Conclusion

### 11.1 SQL 90 – Consolidated Holiday Analysis

The final analytical query consolidated holiday coverage, temperature statistics, traffic statistics, data quality indicators and holiday classification information.

### 11.2 Consolidated Results

| Holiday | Expected Hours | Observed Hours | Coverage (%) | Average Temp (°C) | Temp Range (°C) | Total Observed Traffic | Average Hourly Traffic |
|---|---:|---:|---:|---:|---:|---:|---:|
| New Year's Day 2015 | 24 | 0 | 0.0000 | N/A | N/A | N/A | N/A |
| Labor Day 2015 | 24 | 24 | 100.0000 | 22.1742 | 7.7500 | 58,327 | 2,430.2917 |
| New Year's Day 2016 | 24 | 18 | 75.0000 | -6.0589 | 7.9900 | 32,976 | 1,832.0000 |
| Labor Day 2016 | 24 | 24 | 100.0000 | 21.8558 | 6.1100 | 51,637 | 2,151.5417 |
| New Year's Day 2017 | 24 | 24 | 100.0000 | -3.0625 | 4.1900 | 51,063 | 2,127.6250 |
| Labor Day 2017 | 24 | 24 | 100.0000 | 18.1363 | 11.2900 | 57,484 | 2,395.1667 |

### 11.3 Final Analytical Validation

| Validation Metric | Expected | Actual | Status |
|---|---:|---:|---|
| Holiday dates | 6 | 6 | PASS |
| Expected calendar hours | 144 | 144 | PASS |
| Observed hours | 114 | 114 | PASS |
| Missing hours | 30 | 30 | PASS |
| Temperature observations | 114 | 114 | PASS |
| Total observed traffic volume | 251,487 | 251,487 | PASS |
| Imputed temperatures | 0 | 0 | PASS |
| Flagged weather hours | 0 | 0 | PASS |
| Flagged traffic hours | 0 | 0 | PASS |
| Temperature statistics reconciliation | Consistent | Consistent | PASS |
| Traffic statistics reconciliation | Consistent | Consistent | PASS |

All defined analytical validation checks were satisfied.

### 11.4 Analytical Limitations

#### Missing Temporal Observations

New Year's Day 2015 could not be analysed because no observations were available.

New Year's Day 2016 contained six missing hourly observations.

Matched-hour comparisons reduce differences in temporal coverage but cannot recover unavailable information or eliminate all sampling bias.

#### Limited Analytical Sample

Only six holiday dates were selected, of which five contained observations.

The results may not be representative of other holidays, years or road networks.

#### Holiday Classification Inconsistency

New Year's Day 2017 was not classified as a holiday in the source dataset.

Explicit calendar dates were used to address this issue within the analysis.

The underlying dataset classification was not modified.

#### Unverified Temperature Variations

The substantial hourly temperature decline observed on Labor Day 2017 was retained.

The established anomaly checks did not flag the observation, but its accuracy and underlying cause were not independently verified.

#### Potential Confounding Factors

Traffic conditions may be influenced by variables other than temperature.

The analysis did not control for day-of-week differences, precipitation, travel demand or other external factors.

#### Descriptive Relationship Only

The directional comparisons do not establish statistical significance, correlation strength or causation.

A separate correlation analysis will be performed under Task 2.2.

#### Analytical Scope

The analysis focuses on the specified holiday dates and does not examine surrounding days.

Consequently, it does not assess pre-holiday or post-holiday travel patterns.

### 11.5 Conclusion

The analysis identified notable temperature differences across New Year's Day and Labor Day between 2015 and 2017.

New Year's Day 2017 was approximately 2.81°C warmer than New Year's Day 2016 across matching hourly observations, accompanied by an 8.52% increase in average hourly traffic.

Labor Day temperatures decreased across the three selected years. However, traffic volumes did not exhibit a consistent corresponding decline.

In particular, Labor Day 2017 recorded substantially cooler temperatures than 2016 while average hourly traffic increased by approximately 11.32%.

The findings suggest that temperature may be relevant to holiday traffic conditions, but the observed relationships are inconsistent.

Temperature alone is therefore insufficient to explain the observed changes in traffic volume.

Further analysis incorporating additional explanatory variables and a larger sample is required to assess the relationship more comprehensively.

---

## 12. SQL Consolidation and Reproducibility Verification

### 12.1 SQL Query Inventory

| SQL Reference | Description | Analytical Status |
|---|---|---|
| SQL 83 | Holiday Date and Observation Coverage Validation | PASS |
| SQL 84 | Holiday Temperature Data Quality Assessment | PASS |
| SQL 85 | Holiday Temperature Descriptive Statistics | PASS |
| SQL 86 | Holiday Hourly Temperature Pattern Analysis | PASS |
| SQL 87A | Year-on-Year Holiday Temperature Comparison | PASS |
| SQL 87B | New Year's Day Matched-Hour Temperature Comparison | PASS |
| SQL 88 | Holiday Traffic Volume Analysis | PASS |
| SQL 89 | Matched-Hour Temperature and Traffic Relationship | PASS |
| SQL 90 | Consolidated Holiday Temperature and Traffic Analysis | PASS |

### 12.2 SQL Execution Performance Issue

During the initial execution of SQL 87, DB Browser for SQLite became unresponsive.

The original query combined conventional year-on-year comparisons and matched-hour comparisons using multiple common table expressions and a self-join.

The precise cause of the performance issue was not independently confirmed.

The application was terminated after becoming unresponsive.

Following the application restart, the saved project workspace could not be successfully recovered.

The original database was subsequently reopened directly.

### 12.3 Database Recovery Validation

The following checks were performed after reopening the original database:

| Validation Check | Expected | Actual | Status |
|---|---|---|---|
| PRAGMA quick_check | ok | ok | PASS |
| Consolidated hourly record count | 40,575 | 40,575 | PASS |

The defined recovery checks did not identify database integrity issues or changes to the consolidated hourly record count.

All analytical queries executed during Task 1.3 were read-only.

### 12.4 SQL Optimisation

The original SQL 87 was replaced with two simpler analytical queries:

- SQL 87A: Conventional year-on-year temperature comparison using aggregation and a window function.
- SQL 87B: Matched-hour temperature comparison using conditional aggregation.

Both revised queries executed successfully and produced validated analytical results.

The original SQL 87 and the unverified materialised CTE alternative will not be included in the final executable SQL script.

The subsequent matched-hour temperature and traffic comparison also adopted conditional aggregation to avoid an unnecessary self-join.

### 12.5 Reproducibility Verification

**Status: Completed**

#### 12.5.1 Test Environment

Reproducibility verification was conducted against the independently reconstructed SQLite database:

`traffic_reproducibility_test.db`

The consolidated analytical SQL script was used:

`part1_data_analytics/sql/08_holiday_temperature_analysis.sql`

Prior to execution, dataset readiness was validated against the established data quality baseline of 40,575 unique hourly observations.

#### 12.5.2 Query Verification Results

| Query | Description | Result |
|---|---|---|
| SQL 83 | Holiday Date and Observation Coverage | PASS |
| SQL 84 | Temperature Data Quality Assessment | PASS |
| SQL 85 | Temperature Descriptive Statistics | PASS |
| SQL 86 | Hourly Temperature Patterns | PASS |
| SQL 87A | Year-on-Year Temperature Comparison | PASS |
| SQL 87B | Matched-Hour Temperature Comparison | PASS |
| SQL 88 | Holiday Traffic Volume Analysis | PASS |
| SQL 89 | Temperature and Traffic Relationship | PASS |
| SQL 90 | Consolidated Holiday Analysis | PASS |

All nine analytical queries were successfully executed against the reproducibility test database. No discrepancies were identified when comparing the reproduced outputs against the original validated analytical results.

#### 12.5.3 Key Reproduced Results

| Validation Metric | Reproduced Result |
|---|---:|
| Target holiday dates | 6 |
| Expected calendar hours | 144 |
| Observed hours | 114 |
| Missing hours | 30 |
| Overall temporal completeness | 79.1667% |
| Available temperature observations | 114 |
| Temperature attribute completeness across observed hours | 100% |
| Total observed traffic volume | 251,487 |
| Imputed temperature observations | 0 |
| Flagged weather observations | 0 |
| Flagged traffic observations | 0 |
| Successfully reproduced analytical queries | 9/9 |

The year-on-year temperature changes, matched-hour comparisons, traffic volume statistics and directional relationships were also successfully reproduced.

#### 12.5.4 Database Integrity and Execution Stability

The active database was confirmed using:

```sql
PRAGMA database_list;
```

Database integrity was verified using:

```sql
PRAGMA quick_check;
```

The database integrity check returned `ok`.

The revised SQL 87A and SQL 87B queries were successfully executed without recurrence of the application freeze encountered during the original SQL 87 execution.

All nine analytical queries were read-only and did not require modifications to the underlying dataset.

#### 12.5.5 Verification Limitations

Reproducibility verification was performed through comparison of the reproduced analytical outputs against the previously validated results.

An automated cell-by-cell comparison of the original and reconstructed databases was not performed.

The existing temporal coverage limitations, missing holiday observations and potential confounding factors remain applicable to the interpretation of the analytical findings.

#### 12.5.6 Reproducibility Conclusion

All nine analytical queries were successfully reproduced against the independently reconstructed test database, with no identified discrepancies in the reviewed outputs.

The consolidated SQL script is therefore considered reproducible within the established verification scope.

Task 1.3 analytical execution, SQL consolidation and reproducibility verification were completed on 3 December 2026.

## Document Status

| Component | Status |
|---|---|
| Analytical Scope | Completed |
| Holiday Coverage Validation | Completed |
| Temperature Data Quality Assessment | Completed |
| Temperature Statistical Analysis | Completed |
| Hourly Temperature Analysis | Completed |
| Year-on-Year Temperature Comparison | Completed |
| Traffic Volume Analysis | Completed |
| Temperature and Traffic Relationship | Completed |
| Analytical Observations | Completed |
| Consolidated Results | Completed |
| Markdown Documentation | Completed |
| SQL Script Consolidation | Completed |
| Reproducibility Verification | Completed |
| Git Version Control and Publication | Ready for Publication |

---

*End of Holiday Temperature and Traffic Analysis*
