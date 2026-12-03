# 04 – Descriptive Statistics

## 1. Document Overview

| Item | Description |
|---|---|
| Project | Smart City Traffic Intelligence: From Data Analytics to AI-Powered Mobility |
| Project Component | Part 1 – Data Analytics |
| Assessment Task | Task 2.1 – Traffic Volume Statistics |
| Dataset | Metro Interstate Traffic Volume |
| Database | SQLite |
| Source Table | traffic_volume_hourly |
| Analysis Date | 3 December 2026 |
| SQL Reference | SQL 91–98 |
| Status | Analytical Results Validated; Reproducibility Verification Completed |

## 2. Analysis Objectives

The objective of this analysis is to calculate and interpret descriptive statistics for hourly traffic volume to understand its central tendency, dispersion and variability.

In accordance with the capstone assessment requirements, the following statistical measures are calculated:

- Mean
- Median
- Standard deviation
- Variance
- Range

Supplementary temperature statistics are calculated to establish a statistical baseline for subsequent correlation analysis under Task 2.2.

Additional objectives include:

- Validating the analytical dataset before statistical calculations.
- Distinguishing between population and sample statistics.
- Assessing the influence of previously identified traffic volume anomalies.
- Establishing a reproducible statistical baseline for subsequent project components.
- Documenting analytical assumptions and limitations.

## 3. Analytical Scope and Methodology

### 3.1 Source Dataset

The analysis uses the consolidated hourly dataset produced during the data preparation and validation stage.

| Attribute | Description |
|---|---|
| Source Table | traffic_volume_hourly |
| Analytical Granularity | One observation per recorded hourly timestamp |
| Earliest Observation | 2012-10-02 09:00:00 |
| Latest Observation | 2018-09-30 23:00:00 |
| Total Hourly Observations | 40,575 |
| Traffic Volume Unit | Vehicles per hour |
| Original Temperature Unit | Kelvin |
| Supplementary Temperature Unit | Celsius |

Unlike the annual traffic analysis under Task 1.2, this analysis uses the entire available consolidated dataset, including observations from 2018.

### 3.2 Statistical Treatment

The following methodological decisions are applied:

1. All available hourly traffic observations are included in the primary analysis.
2. NULL values are excluded from the statistical calculations for the respective variables.
3. Previously flagged traffic volume observations are retained in the primary analysis.
4. Previously imputed temperature observations are retained.
5. Missing hourly timestamps are not imputed.
6. No additional missing attribute values are imputed.
7. Population statistics are used as the primary descriptive measures.
8. Sample statistics are calculated as supplementary measures.
9. Celsius statistics are derived directly from Kelvin measurements to minimise intermediate rounding discrepancies.
10. Statistical calculations use unrounded intermediate values, with final results rounded to four decimal places where applicable.

### 3.3 Population and Sample Statistics

Population variance and population standard deviation describe the variability of the available analytical dataset.

Sample variance and sample standard deviation apply Bessel's correction by using an observation count denominator of n − 1.

Both approaches are included for methodological completeness.

The use of population statistics does not imply that the dataset represents every traffic observation across the complete calendar period or the entire road network.

## 4. Dataset Readiness Validation

### 4.1 Validation Query

SQL Reference: SQL 91 – Descriptive Statistics Dataset Readiness

Before statistical calculations, the consolidated dataset was validated against the established data quality baseline.

### 4.2 Validation Results

| Validation Metric | Expected Result | Actual Result | Status |
|---|---:|---:|---|
| Total Hourly Records | 40,575 | 40,575 | PASS |
| Unique Hourly Timestamps | 40,575 | 40,575 | PASS |
| Available Traffic Observations | 40,575 | 40,575 | PASS |
| Missing Traffic Observations | 0 | 0 | PASS |
| Available Temperature Observations | 40,501 | 40,501 | PASS |
| Missing Temperature Observations | 74 | 74 | PASS |
| Available Celsius Observations | 40,501 | 40,501 | PASS |
| Flagged Traffic Hours | 46 | 46 | PASS |
| Flagged Weather Hours | 78 | 78 | PASS |
| Imputed Temperature Hours | 10 | 10 | PASS |
| Earliest Observation | 2012-10-02 09:00:00 | 2012-10-02 09:00:00 | PASS |
| Latest Observation | 2018-09-30 23:00:00 | 2018-09-30 23:00:00 | PASS |

### 4.3 Validation Conclusion

All 12 dataset readiness validation metrics matched the established data quality baseline.

The dataset contains no duplicate hourly timestamps and no missing traffic volume values within the available observations.

Temperature statistics are calculated using 40,501 available measurements, excluding 74 observations with missing temperature values.

The consolidated dataset is suitable for descriptive statistical analysis, subject to previously documented data quality and temporal coverage limitations.

## 5. Mean Calculation

### 5.1 Statistical Definition

The arithmetic mean represents the sum of available observations divided by the number of observations.

Formula:

    Mean = Σx / n

Where:

- x represents an individual observation.
- n represents the number of available observations.

### 5.2 SQL Implementation

SQL Reference: SQL 92 – Mean Calculation

SQLite's AVG() function is used to calculate the arithmetic mean.

NULL observations are automatically excluded.

### 5.3 Results

| Variable | Measurement Unit | Observations | Mean |
|---|---|---:|---:|
| Traffic Volume | Vehicles per hour | 40,575 | 3,290.6505 |
| Temperature | Kelvin | 40,501 | 281.3864 |
| Temperature | Celsius | 40,501 | 8.2364 |

### 5.4 Interpretation

The average observed hourly traffic volume is approximately 3,291 vehicles.

The average observed temperature is approximately 8.24°C.

These values represent averages across available observations rather than averages across every hour of the complete calendar period.

### 5.5 Validation

- Observation counts matched the dataset readiness results.
- Missing temperature observations were excluded.
- The difference between Kelvin and Celsius mean temperatures was 273.15.
- All validation checks passed.

## 6. Median Calculation

### 6.1 Statistical Definition

The median represents the central value of an ordered dataset.

For an odd number of observations:

    Median position = (n + 1) / 2

For an even number of observations, the median is calculated as the arithmetic mean of the two central observations.

### 6.2 SQL Implementation

SQL Reference: SQL 93 – Median Calculation

SQLite window functions are used to rank observations and determine the central positions.

The implementation supports both odd and even observation counts without requiring expensive self-joins.

### 6.3 Median Positions

| Variable | Observation Count | Median Position |
|---|---:|---:|
| Traffic Volume | 40,575 | 20,288 |
| Temperature | 40,501 | 20,251 |

### 6.4 Results

| Variable | Measurement Unit | Observations | Median |
|---|---|---:|---:|
| Traffic Volume | Vehicles per hour | 40,575 | 3,427.0000 |
| Temperature | Kelvin | 40,501 | 282.8910 |
| Temperature | Celsius | 40,501 | 9.7410 |

### 6.5 Interpretation

The median hourly traffic volume is 3,427 vehicles.

The median exceeds the mean traffic volume by 136.3495 vehicles per hour.

Similarly, the median temperature exceeds the mean temperature by 1.5046°C.

These differences suggest that lower observations may influence the arithmetic mean. However, the relationship between mean and median alone is insufficient to establish the direction or magnitude of distribution skewness.

### 6.6 Validation

- Observation counts matched the established baseline.
- Median positions were consistent with the observation counts.
- Kelvin and Celsius median values differed by 273.15.
- All validation checks passed.

## 7. Variance Calculation

### 7.1 Statistical Definition

Variance measures the average squared deviation of observations from their mean.

Population variance:

    σ² = Σ(x − μ)² / N

Sample variance:

    s² = Σ(x − x̄)² / (n − 1)

Variance is expressed in squared measurement units.

### 7.2 SQL Implementation

SQL Reference: SQL 94 – Variance Calculation

The calculation is performed using a two-stage approach:

1. Calculate the arithmetic mean of each variable.
2. Calculate squared deviations from the unrounded mean and aggregate them using the appropriate denominator.

This approach avoids relying on previously rounded mean values.

### 7.3 Results

| Variable | Measurement Unit | Observations | Population Variance | Sample Variance |
|---|---|---:|---:|---:|
| Traffic Volume | (Vehicles/hour)² | 40,575 | 3,939,226.4139 | 3,939,323.5014 |
| Temperature | K² | 40,501 | 171.8710 | 171.8752 |
| Temperature | °C² | 40,501 | 171.8710 | 171.8752 |

### 7.4 Interpretation

Traffic volume exhibits considerable dispersion around its arithmetic mean.

The temperature variance is identical in Kelvin and Celsius because converting between these units involves subtracting a constant, which does not change the deviations from the mean.

Sample variance is slightly higher than population variance due to the use of the n − 1 denominator.

### 7.5 Validation

- All variance values were non-negative.
- Sample variance exceeded population variance.
- Kelvin and Celsius variance values were identical.
- Observation counts remained consistent.
- All validation checks passed.

## 8. Standard Deviation Calculation

### 8.1 Statistical Definition

Standard deviation is the square root of variance.

Population standard deviation:

    σ = √σ²

Sample standard deviation:

    s = √s²

Unlike variance, standard deviation is expressed in the original measurement unit, making it more directly interpretable.

### 8.2 SQL Implementation

SQL Reference: SQL 95 – Standard Deviation Calculation

The SQLite SQRT() function is applied to unrounded variance calculations.

Successful execution confirmed that the SQLite environment supports the required mathematical function.

### 8.3 Results

| Variable | Measurement Unit | Observations | Population SD | Sample SD |
|---|---|---:|---:|---:|
| Traffic Volume | Vehicles per hour | 40,575 | 1,984.7485 | 1,984.7729 |
| Temperature | Kelvin | 40,501 | 13.1100 | 13.1101 |
| Temperature | Celsius | 40,501 | 13.1100 | 13.1101 |

### 8.4 Interpretation

The population standard deviation of hourly traffic volume is approximately 1,985 vehicles per hour.

Relative to the mean of approximately 3,291 vehicles per hour, this indicates substantial variability in observed traffic conditions.

The temperature standard deviation of approximately 13.11°C also indicates considerable variation across the observed period.

### 8.5 Validation

- Standard deviation values were consistent with the corresponding variance calculations.
- Sample standard deviation exceeded population standard deviation.
- Kelvin and Celsius standard deviation values were identical.
- All validation checks passed.

## 9. Range Calculation

### 9.1 Statistical Definition

The range represents the difference between the maximum and minimum observed values.

Formula:

    Range = Maximum − Minimum

The range provides a measure of overall spread but is particularly sensitive to extreme observations.

### 9.2 SQL Implementation

SQL Reference: SQL 96 – Range Calculation

SQLite's MIN() and MAX() functions are used to identify the extreme observed values.

### 9.3 Results

| Variable | Measurement Unit | Observations | Minimum | Maximum | Range |
|---|---|---:|---:|---:|---:|
| Traffic Volume | Vehicles per hour | 40,575 | 0 | 7,280 | 7,280 |
| Temperature | Kelvin | 40,501 | 243.39 | 310.07 | 66.68 |
| Temperature | Celsius | 40,501 | -29.76 | 36.92 | 66.68 |

### 9.4 Interpretation

Observed hourly traffic volumes range from zero to 7,280 vehicles.

This wide range indicates substantial differences in road utilisation across the observed hours.

However, the zero-volume observations should be interpreted cautiously because they were previously identified as potentially anomalous.

Observed temperatures range from -29.76°C to 36.92°C, demonstrating substantial temperature variation across the available observation period.

### 9.5 Validation

- All range values were non-negative.
- Kelvin and Celsius ranges were identical.
- Temperature conversions were consistent.
- Minimum traffic volume matched the earlier data quality assessment.
- All validation checks passed.

## 10. Consolidated Descriptive Statistics

### 10.1 Consolidation Methodology

SQL Reference: SQL 97 – Consolidated Descriptive Statistics

A consolidated SQL query was developed to independently recalculate all descriptive statistics.

The query combines:

- Observation counts
- Arithmetic means
- Medians
- Population and sample variances
- Population and sample standard deviations
- Minimum values
- Maximum values
- Ranges

Window functions are used to support efficient ranking and aggregation.

Previously calculated results are not hardcoded into the consolidated query.

### 10.2 Consolidated Results

| Statistic | Traffic Volume | Temperature (Kelvin) | Temperature (Celsius) |
|---|---:|---:|---:|
| Observation Count | 40,575 | 40,501 | 40,501 |
| Mean | 3,290.6505 | 281.3864 | 8.2364 |
| Median | 3,427.0000 | 282.8910 | 9.7410 |
| Population Variance | 3,939,226.4139 | 171.8710 | 171.8710 |
| Sample Variance | 3,939,323.5014 | 171.8752 | 171.8752 |
| Population Standard Deviation | 1,984.7485 | 13.1100 | 13.1100 |
| Sample Standard Deviation | 1,984.7729 | 13.1101 | 13.1101 |
| Minimum | 0 | 243.39 | -29.76 |
| Maximum | 7,280 | 310.07 | 36.92 |
| Range | 7,280 | 66.68 | 66.68 |

### 10.3 Consolidation Validation

| Validation Item | Result |
|---|---|
| Expected Result Rows | 3 |
| Actual Result Rows | 3 |
| Expected Result Columns | 12 |
| Actual Result Columns | 12 |
| Numerical Results Compared | 30 |
| Numerical Results Matched | 30 |
| Numerical Discrepancies | 0 |
| Validation Status | PASS |

All consolidated numerical results matched the individual statistical calculations from SQL 92–96 at the reported precision.

## 11. Traffic Volume Anomaly Sensitivity Analysis

### 11.1 Objective

The data preparation stage identified 46 hourly traffic observations with traffic volumes below 100 vehicles per hour.

These observations were flagged rather than removed because their validity could not be conclusively established.

The objective of this sensitivity analysis is to determine whether excluding these flagged observations materially changes the descriptive statistical results.

### 11.2 SQL Implementation

SQL Reference: SQL 98 – Traffic Volume Anomaly Sensitivity Analysis

Two analytical scopes are compared:

| Analysis Scope | Description |
|---|---|
| All Observations | Includes all available hourly traffic observations |
| Anomalies Excluded | Excludes observations where traffic_volume_anomaly = 1 |

The sensitivity analysis is read-only and does not modify the underlying dataset.

### 11.3 Observation Reconciliation

| Metric | Result |
|---|---:|
| Original Observations | 40,575 |
| Flagged Observations | 46 |
| Observations After Exclusion | 40,529 |
| Percentage Excluded | 0.1134% |

### 11.4 Sensitivity Analysis Results

| Statistic | All Observations | Anomalies Excluded | Signed Change | Percentage Change |
|---|---:|---:|---:|---:|
| Observation Count | 40,575 | 40,529 | -46 | -0.1134% |
| Mean | 3,290.6505 | 3,294.3724 | +3.7219 | +0.1131% |
| Median | 3,427.0000 | 3,433.0000 | +6.0000 | +0.1751% |
| Population Variance | 3,939,226.4139 | 3,931,477.8141 | -7,748.5998 | -0.1967% |
| Population Standard Deviation | 1,984.7485 | 1,982.7955 | -1.9530 | -0.0984% |
| Minimum | 0 | 100 | +100 | Not Applicable |
| Maximum | 7,280 | 7,280 | 0 | 0.0000% |
| Range | 7,280 | 7,180 | -100 | -1.3736% |

Percentage changes are calculated relative to the original analytical scope.

The percentage change in the minimum value is undefined because the original minimum is zero.

### 11.5 Analytical Findings

Excluding the flagged traffic observations results in:

- A marginal increase in mean traffic volume.
- A marginal increase in median traffic volume.
- A marginal reduction in population variance.
- A marginal reduction in population standard deviation.
- An increase in minimum traffic volume from zero to 100 vehicles.
- No change in maximum traffic volume.
- A reduction in the overall traffic volume range.

The mean, median, variance and standard deviation each change by less than 0.2%.

The range exhibits a larger relative change because it depends directly on extreme observations.

### 11.6 Sensitivity Analysis Conclusion

The identified low-volume anomalies have limited influence on the overall descriptive statistical interpretation.

Consequently, all 40,575 hourly traffic observations are retained in the primary analysis.

This decision preserves the available traffic observations while maintaining transparency regarding potential data quality concerns.

The sensitivity analysis does not establish that flagged observations are valid, nor does it establish that their influence on subsequent probability analysis or machine learning models will necessarily be negligible.

## 12. Statistical Interpretation and Analytical Observations

### 12.1 Observation 1 – Central Tendency

The mean hourly traffic volume is 3,290.6505 vehicles, while the median is 3,427 vehicles.

The median exceeds the mean by 136.3495 vehicles per hour.

This suggests that lower traffic volume observations may influence the arithmetic mean.

Potential contributors include overnight traffic, reduced weekend activity and other low-demand periods.

However, further distribution and time-based analysis would be required to confirm these explanations and establish the shape of the traffic volume distribution.

### 12.2 Observation 2 – Substantial Traffic Variability

The population standard deviation of 1,984.7485 vehicles per hour indicates considerable variability relative to the mean traffic volume.

To provide an additional measure of relative dispersion, the coefficient of variation is calculated.

Formula:

    CV = (Population Standard Deviation / Mean) × 100

Calculation:

    CV = (1,984.7485 / 3,290.6505) × 100

    CV ≈ 60.31%

The coefficient of variation indicates that the population standard deviation is approximately 60.31% of the mean hourly traffic volume.

This demonstrates substantial relative variability in observed traffic conditions.

Potential contributors include:

- Morning and evening commuting periods.
- Overnight reductions in traffic demand.
- Weekday and weekend travel differences.
- Holiday travel patterns.
- Seasonal variation.
- Weather-related travel behaviour.

These factors represent potential explanations rather than relationships established by the descriptive statistics alone.

### 12.3 Observation 3 – Wide Traffic Volume Range

Hourly traffic volume ranges from zero to 7,280 vehicles.

The wide range demonstrates substantial differences in observed road utilisation.

However, the minimum value should be interpreted cautiously because zero-volume observations were previously flagged as potentially anomalous.

Even after excluding flagged observations, the traffic volume range remains substantial at 7,180 vehicles per hour.

### 12.4 Observation 4 – Robustness Against Identified Anomalies

Excluding 46 flagged observations increases mean traffic volume by approximately 0.1131% and reduces population standard deviation by approximately 0.0984%.

These changes are small relative to the original statistical values.

The sensitivity analysis therefore supports the robustness of the overall descriptive interpretation against the specifically identified low-volume anomalies.

### 12.5 Observation 5 – Supplementary Temperature Statistics

The observed temperature distribution has the following characteristics:

| Statistic | Temperature (Celsius) |
|---|---:|
| Mean | 8.2364 |
| Median | 9.7410 |
| Population Standard Deviation | 13.1100 |
| Minimum | -29.76 |
| Maximum | 36.92 |
| Range | 66.68 |

The substantial variation in observed temperatures provides a useful statistical baseline for subsequent analysis of the relationship between temperature and traffic volume.

These descriptive statistics do not independently establish whether temperature influences traffic volume.

The direction and strength of the relationship will be evaluated under Task 2.2.

### 12.6 Operational Implications

The descriptive statistical results suggest that traffic conditions vary considerably across the observed hours.

From a smart city mobility perspective, this highlights the limitations of relying exclusively on a single average traffic volume when assessing road utilisation.

Subsequent analysis should consider time-based traffic patterns, congestion thresholds, weather conditions and other contextual variables.

These findings provide a foundation for more detailed congestion analysis, dashboard development and predictive modelling.

## 13. Analytical Limitations

### 13.1 Incomplete Temporal Coverage

The consolidated dataset contains 40,575 observed hourly timestamps out of 52,551 expected hourly timestamps within the recorded observation period.

| Metric | Result |
|---|---:|
| Expected Hourly Timestamps | 52,551 |
| Observed Hourly Timestamps | 40,575 |
| Missing Hourly Timestamps | 11,976 |
| Temporal Completeness | 77.2107% |

The descriptive statistics therefore represent available observations rather than a complete continuous time series.

Uneven temporal coverage may affect the representativeness of the calculated statistics.

### 13.2 Missing Temperature Observations

A total of 74 hourly observations contain missing temperature measurements.

These observations are excluded from temperature-specific statistical calculations but retained in traffic volume calculations.

Consequently, the observation counts differ between traffic volume and temperature.

Subsequent correlation analysis must use paired observations containing both variables.

### 13.3 Previously Imputed Temperature Values

Ten temperature observations were previously imputed during the data preparation stage.

These observations are retained in the primary temperature descriptive statistics.

The potential influence of imputation should be considered during subsequent correlation analysis and predictive modelling.

### 13.4 Potential Traffic Volume Anomalies

The dataset contains 46 flagged low-volume traffic observations.

Sensitivity analysis indicates that their exclusion has limited influence on the overall descriptive statistics.

However, their validity remains uncertain.

### 13.5 Distributional Assumptions

The descriptive statistics do not establish that traffic volume or temperature follows a normal distribution.

The difference between mean and median does not independently establish distribution skewness.

Additional distribution visualisations or statistical measures would be required to characterise distribution shape.

### 13.6 Temporal Dependence

Hourly traffic observations may exhibit temporal dependence, including recurring daily and weekly patterns.

The descriptive calculations do not explicitly account for autocorrelation or temporal clustering.

Sample variance and sample standard deviation are provided for completeness and should not be interpreted as evidence that observations form an independent random sample.

### 13.7 Causal Interpretation

Descriptive statistics summarise observed characteristics but do not establish causal relationships.

Potential explanations involving weather, commuting behaviour, holidays and seasonal effects require further investigation.

### 13.8 Geographical Representativeness

The dataset represents traffic observations associated with a specific section of Interstate 94.

The findings should not automatically be generalised to other roads, geographical locations or transportation networks.

## 14. SQL Consolidation and Reproducibility

### 14.1 Consolidated SQL Deliverable

The analytical SQL queries are to be consolidated into:

    part1_data_analytics/sql/09_descriptive_statistics.sql

### 14.2 SQL Execution Sequence

| SQL Reference | Description | Analytical Status |
|---|---|---|
| SQL 91 | Dataset Readiness Validation | PASS |
| SQL 92 | Mean Calculation | PASS |
| SQL 93 | Median Calculation | PASS |
| SQL 94 | Variance Calculation | PASS |
| SQL 95 | Standard Deviation Calculation | PASS |
| SQL 96 | Range Calculation | PASS |
| SQL 97 | Consolidated Descriptive Statistics | PASS |
| SQL 98 | Traffic Volume Anomaly Sensitivity Analysis | PASS |

### 14.3 Execution Characteristics

All analytical SQL queries are read-only.

No underlying traffic observations, temperature measurements, anomaly flags or imputation indicators are modified.

The queries depend on the consolidated hourly dataset produced during the preceding data preparation stage.

### 14.4 Analytical Environment

| Component | Description |
|---|---|
| Database Engine | SQLite |
| SQL Execution Tool | DB Browser for SQLite |
| Primary Database | traffic.db |
| Analytical Source Table | traffic_volume_hourly |
| Analytical Project | 09_descriptive_statistics.sqbpro |
| Documentation Tool | Visual Studio Code |
| Version Control | Git and GitHub |


### 14.5 Reproducibility Verification

#### 14.5.1 Verification Environment

Reproducibility verification was conducted against the independently reconstructed analytical dataset.

| Component | Description |
|---|---|
| Primary Database | traffic.db |
| Reproducibility Database | traffic_reproducibility_test.db |
| Source Table | traffic_volume_hourly |
| Database Engine | SQLite |
| Execution Tool | DB Browser for SQLite |
| SQL Deliverable | 09_descriptive_statistics.sql |
| Verification Status | Completed |

The active database identity was confirmed using PRAGMA database_list.

#### 14.5.2 SQL Reproducibility Results

All eight analytical queries were executed individually against the reproducibility test database.

| SQL Reference | Description | Original Execution | Reproduced Execution | Status |
|---|---|---|---|---|
| SQL 91 | Dataset Readiness Validation | PASS | PASS | PASS |
| SQL 92 | Mean Calculation | PASS | PASS | PASS |
| SQL 93 | Median Calculation | PASS | PASS | PASS |
| SQL 94 | Variance Calculation | PASS | PASS | PASS |
| SQL 95 | Standard Deviation Calculation | PASS | PASS | PASS |
| SQL 96 | Range Calculation | PASS | PASS | PASS |
| SQL 97 | Consolidated Descriptive Statistics | PASS | PASS | PASS |
| SQL 98 | Traffic Volume Anomaly Sensitivity Analysis | PASS | PASS | PASS |

| Verification Metric | Result |
|---|---:|
| Total Analytical Queries | 8 |
| Successfully Reproduced Queries | 8 |
| Failed Queries | 0 |
| Total Analytical Result Rows | 21 |
| Reproducibility Success Rate | 100% |

All reproduced analytical outputs matched the original analytical results at the documented reporting precision.

#### 14.5.3 Key Statistical Results Reconciliation

| Statistic | Original Result | Reproduced Result | Status |
|---|---:|---:|---|
| Traffic Observation Count | 40,575 | 40,575 | PASS |
| Temperature Observation Count | 40,501 | 40,501 | PASS |
| Traffic Volume Mean | 3,290.6505 | 3,290.6505 | PASS |
| Traffic Volume Median | 3,427.0000 | 3,427.0000 | PASS |
| Traffic Volume Population Variance | 3,939,226.4139 | 3,939,226.4139 | PASS |
| Traffic Volume Sample Variance | 3,939,323.5014 | 3,939,323.5014 | PASS |
| Traffic Volume Population SD | 1,984.7485 | 1,984.7485 | PASS |
| Traffic Volume Sample SD | 1,984.7729 | 1,984.7729 | PASS |
| Traffic Volume Minimum | 0 | 0 | PASS |
| Traffic Volume Maximum | 7,280 | 7,280 | PASS |
| Traffic Volume Range | 7,280 | 7,280 | PASS |
| Mean Temperature (Celsius) | 8.2364 | 8.2364 | PASS |
| Median Temperature (Celsius) | 9.7410 | 9.7410 | PASS |
| Temperature Population Variance | 171.8710 | 171.8710 | PASS |
| Temperature Population SD | 13.1100 | 13.1100 | PASS |
| Temperature Range | 66.68 | 66.68 | PASS |
| Flagged Traffic Observations | 46 | 46 | PASS |
| Observations After Anomaly Exclusion | 40,529 | 40,529 | PASS |
| Mean After Anomaly Exclusion | 3,294.3724 | 3,294.3724 | PASS |
| Population SD After Anomaly Exclusion | 1,982.7955 | 1,982.7955 | PASS |
| Range After Anomaly Exclusion | 7,180 | 7,180 | PASS |

The consolidated descriptive statistics and anomaly sensitivity analysis were reproduced without numerical discrepancies at the reported precision.

#### 14.5.4 Database Integrity and Read-Only Execution

All eight analytical queries were read-only.

No underlying traffic observations, temperature measurements, anomaly flags or imputation indicators were modified by these queries.

Database integrity was verified following analytical execution using:

    PRAGMA quick_check;

The database integrity check returned:

    ok

No database integrity issues were identified by this check.

#### 14.5.5 Verification Scope and Limitations

Reproducibility verification establishes that the documented SQL queries produce consistent analytical outputs when executed against the independently reconstructed dataset.

The verification was performed through comparison of analytical query outputs rather than a comprehensive row-by-row comparison of every underlying database record.

Successful reproducibility does not independently establish:

- The accuracy of every original source observation.
- Complete temporal coverage.
- The validity of previously flagged observations.
- The accuracy of previously imputed temperature values.
- The representativeness of the dataset across other transportation networks.
- The existence of causal relationships between analytical variables.

Previously documented data quality and analytical limitations remain applicable.

#### 14.5.6 Reproducibility Verification Conclusion

All eight analytical SQL queries were successfully reproduced against the independently reconstructed test database.

The reproduced outputs matched the original analytical results at the documented reporting precision.

Database identity and integrity verification were completed successfully.

The descriptive statistical analysis is therefore considered reproducible within the established analytical environment and verification scope.

Reproducibility verification status: PASS.

## 15. Assessment Requirements Traceability

| Assessment Requirement | SQL Reference | Documentation Reference | Status |
|---|---|---|---|
| Calculate Mean Traffic Volume | SQL 92 | Section 5 | Completed |
| Calculate Median Traffic Volume | SQL 93 | Section 6 | Completed |
| Calculate Traffic Volume Variance | SQL 94 | Section 7 | Completed |
| Calculate Traffic Volume Standard Deviation | SQL 95 | Section 8 | Completed |
| Calculate Traffic Volume Range | SQL 96 | Section 9 | Completed |
| Interpret Traffic Volume Statistics and Variability | SQL 92–98 | Sections 11–13 | Completed |

All analytical requirements specified under Task 2.1 have been addressed.

Supplementary temperature statistics, sample statistics, coefficient of variation and anomaly sensitivity analysis provide additional analytical context beyond the minimum assessment requirements.

## 16. Conclusion

The descriptive statistical analysis establishes a comprehensive statistical baseline for the consolidated hourly traffic dataset.

Across 40,575 available hourly traffic observations, the analysis identifies:

- Mean hourly traffic volume of 3,290.6505 vehicles.
- Median hourly traffic volume of 3,427 vehicles.
- Population variance of 3,939,226.4139.
- Population standard deviation of 1,984.7485 vehicles per hour.
- Traffic volume range of 7,280 vehicles.
- Coefficient of variation of approximately 60.31%.

The results demonstrate substantial variability in observed traffic conditions.

Sensitivity analysis confirms that excluding the 46 identified low-volume anomalies has limited influence on the overall descriptive statistical interpretation.

All available traffic observations are therefore retained in the primary analysis.

Supplementary temperature statistics establish a baseline for subsequent correlation analysis.

These findings provide a foundation for:

- Task 2.2 – Temperature and Traffic Volume Correlation Analysis.
- Task 3 – Probability and Congestion Analysis.
- Task 4 – Power BI Traffic Intelligence Dashboard.
- Part 2 – Python Data Pipeline and Feature Engineering.
- Part 3 – Machine Learning and Predictive Analytics.


## 17. Completion Status

| Deliverable | Status |
|---|---|
| Dataset Readiness Validation | Completed |
| Mean Calculation | Completed |
| Median Calculation | Completed |
| Variance Calculation | Completed |
| Standard Deviation Calculation | Completed |
| Range Calculation | Completed |
| Consolidated Descriptive Statistics | Completed |
| Anomaly Sensitivity Analysis | Completed |
| Statistical Interpretation | Completed |
| Markdown Documentation | Completed |
| SQL Consolidation | Completed |
| Reproducibility Verification | Completed |
| Database Identity Verification | Completed |
| Database Integrity Verification | Completed |
| Git Version Control and Publication | Ready for Publication |

---

End of Document

Smart City Traffic Intelligence: From Data Analytics to AI-Powered Mobility

Part 1 – Task 2.1 – Descriptive Statistics