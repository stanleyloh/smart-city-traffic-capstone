
# Smart City Traffic Intelligence
## From Data Analytics to AI-Powered Mobility

# Part 1 - Task 2.2: Correlation Analysis

---

## 1. Document Overview

| Component | Description |
|---|---|
| Project | Smart City Traffic Intelligence: From Data Analytics to AI-Powered Mobility |
| Project Phase | Part 1 - Data Analytics |
| Assessment Task | Task 2.2 - Correlation Analysis |
| Dataset | Metro Interstate Traffic Volume |
| Database Engine | SQLite |
| Primary Database | traffic.db |
| Source Table | traffic_volume_hourly |
| Analysis Date | 3 December 2026 |
| SQL References | SQL 99-103 |
| Status | Analytical Results Validated; Reproducibility Verification Completed |

---

## 2. Analysis Objectives

The objective of this analysis is to evaluate the statistical relationship between temperature and hourly traffic volume.

The assessment requirements are to:

1. Calculate the correlation coefficient between temperature and traffic volume.
2. Interpret the direction of the relationship.
3. Interpret the strength of the relationship.
4. Explain why correlation does not necessarily imply causation.

Supplementary analytical objectives include:

- Validation of paired observations.
- Verification of temperature measurement unit consistency.
- Sensitivity analysis of previously identified anomalies.
- Sensitivity analysis of previously imputed temperature values.
- Calculation of the coefficient of determination.
- Identification of implications for subsequent machine learning activities.

---

## 3. Analytical Scope and Methodology

### 3.1 Source Dataset

The analysis uses the validated hourly analytical dataset established during the preceding data preparation and quality assurance activities.

| Parameter | Description |
|---|---|
| Source Table | traffic_volume_hourly |
| Earliest Observation | 2012-10-02 09:00:00 |
| Latest Observation | 2018-09-30 23:00:00 |
| Total Hourly Observations | 40,575 |
| Temperature Variable | temp |
| Traffic Variable | traffic_volume |
| Temperature Measurement Unit | Kelvin |
| Traffic Measurement Unit | Vehicles per hour |

### 3.2 Analytical Methodology

Pearson correlation is selected as the primary statistical method for measuring the direction and strength of the linear relationship between temperature and traffic volume.

The following analytical principles are applied:

1. Include observations only when both temperature and traffic volume are available.
2. Exclude observations containing missing values in either analytical variable.
3. Retain previously flagged traffic observations in the primary analysis.
4. Retain available temperature values associated with weather anomaly flags.
5. Retain previously imputed temperature values.
6. Do not perform additional missing value imputation.
7. Do not reconstruct missing hourly timestamps.
8. Calculate both variable means using the same paired analytical population.
9. Avoid rounding intermediate statistical calculations.
10. Report primary correlation coefficients to four decimal places.
11. Report sensitivity differences to six decimal places.

### 3.3 Pearson Correlation Coefficient

The Pearson correlation coefficient is calculated using:

$$
r =
\frac{
\sum_{i=1}^{n}(x_i-\bar{x})(y_i-\bar{y})
}{
\sqrt{
\sum_{i=1}^{n}(x_i-\bar{x})^2
\sum_{i=1}^{n}(y_i-\bar{y})^2
}
}
$$

Where:

- x represents temperature.
- y represents hourly traffic volume.
- n represents the number of valid paired observations.
- x-bar represents the mean temperature of the paired observations.
- y-bar represents the mean traffic volume of the paired observations.
- r represents the Pearson correlation coefficient.

The coefficient ranges from -1 to +1.

### 3.4 Correlation Interpretation Framework

| Correlation Coefficient | Direction |
|---|---|
| r > 0 | Positive linear relationship |
| r = 0 | No linear correlation |
| r < 0 | Negative linear relationship |

The following descriptive strength classification is adopted for this project:

| Absolute Correlation Coefficient | Classification |
|---|---|
| 0 | None |
| Greater than 0 and less than 0.3 | Weak |
| 0.3 to less than 0.7 | Moderate |
| 0.7 to 1.0 | Strong |

These thresholds are project-specific descriptive conventions rather than universal statistical standards.

A correlation coefficient close to zero does not necessarily establish the absence of a non-linear relationship.

---

## 4. Paired Observation Readiness Validation

### 4.1 Objective

SQL 99 validates the availability and completeness of paired temperature and traffic volume observations.

Unlike variable-specific descriptive statistics, correlation requires both analytical variables to be available for the same observation.

### 4.2 Validation Results

| Validation Metric | Result |
|---|---:|
| Total Hourly Records | 40,575 |
| Available Traffic Observations | 40,575 |
| Available Temperature Observations | 40,501 |
| Valid Paired Observations | 40,501 |
| Excluded Observations | 74 |
| Paired Completeness (%) | 99.8176 |
| Paired Traffic Anomalies | 46 |
| Paired Weather Anomalies | 4 |
| Paired Imputed Temperatures | 10 |

### 4.3 Analytical Observations

All hourly traffic volume observations are available.

However, 74 hourly observations contain missing temperature values and are excluded from correlation analysis.

All 46 previously flagged traffic observations have corresponding temperature measurements.

Of the 78 previously flagged weather observations, four contain available temperature measurements following the established hourly consolidation methodology.

All ten previously imputed temperature observations remain available for correlation analysis.

### 4.4 Analytical Population

The final primary analytical population consists of 40,501 paired hourly observations.

The paired observation completeness of 99.8176% refers to the available hourly records and does not represent completeness across the entire expected chronological timeline.

No additional observations were imputed or reconstructed.

Dataset readiness validation status: PASS.

---

## 5. Pearson Correlation Calculation

### 5.1 Objective

SQL 100 calculates the Pearson correlation coefficient directly from its mathematical components.

The calculation uses the same paired analytical population for both variables.

### 5.2 Calculation Components

| Statistical Component | Result |
|---|---:|
| Paired Observation Count | 40,501 |
| Sum of Cross Products | 146,888,709.5739 |
| Sum of Temperature Squared Deviations | 6,960,946.9628 |
| Sum of Traffic Squared Deviations | 159,577,438,690.9210 |
| Pearson Correlation Coefficient | 0.1394 |

### 5.3 Validation

The following validation criteria were satisfied:

- The observation count matches SQL 99.
- Both sums of squared deviations are positive.
- The correlation denominator is non-zero.
- The resulting correlation coefficient falls within the valid range of -1 to +1.
- The positive sum of cross products is consistent with the positive correlation coefficient.

### 5.4 Preliminary Finding

The calculated Pearson correlation coefficient is:

**r = +0.1394**

The result indicates a weak positive linear relationship between temperature and hourly traffic volume.

Pearson correlation calculation status: PASS.

---

## 6. Temperature Measurement Unit Consistency

### 6.1 Objective

SQL 101 verifies that converting temperature from Kelvin to Celsius does not affect the Pearson correlation coefficient.

### 6.2 Methodology

Temperature conversion is performed using:

Celsius = Kelvin - 273.15

The Celsius values are derived directly from the Kelvin measurements rather than using the previously rounded stored Celsius values.

Subtracting a constant from every observation changes the variable mean but does not change its deviations from that mean.

Consequently, Pearson correlation remains unchanged under this transformation.

### 6.3 Validation Results

| Validation Metric | Result |
|---|---:|
| Paired Observation Count | 40,501 |
| Kelvin Correlation | 0.1394 |
| Celsius Correlation | 0.1394 |
| Absolute Difference | 0.0000000000 |
| Numerical Tolerance | 0.0000000001 |
| Validation Status | PASS |

### 6.4 Interpretation

The correlation coefficient is identical at the documented reporting precision for both temperature measurement units.

The absolute difference is below the established floating-point comparison tolerance.

The statistical interpretation is therefore independent of whether temperature is expressed in Kelvin or Celsius.

Temperature measurement unit consistency status: PASS.

---

## 7. Correlation Sensitivity Analysis

### 7.1 Objective

SQL 102 evaluates the influence of previously identified traffic anomalies, weather anomalies and imputed temperature observations on the correlation coefficient.

The purpose is to assess whether the primary statistical interpretation changes when these observations are excluded.

### 7.2 Analytical Scenarios

| Scenario | Exclusion Criteria |
|---|---|
| All Paired Observations | No exclusions beyond missing paired values |
| Traffic Anomalies Excluded | traffic_volume_anomaly = 1 |
| Weather Anomalies Excluded | weather_data_anomaly = 1 |
| Imputed Temperatures Excluded | temp_imputed = 1 |
| All Flags Excluded | Any of the three flags equals 1 |

Each scenario independently recalculates the paired variable means and Pearson correlation coefficient.

### 7.3 Sensitivity Analysis Results

| Analysis Scope | Observations | Excluded | Pearson r | Signed Change | Absolute Change |
|---|---:|---:|---:|---:|---:|
| All Paired Observations | 40,501 | 0 | 0.1394 | 0.000000 | 0.000000 |
| Traffic Anomalies Excluded | 40,455 | 46 | 0.1417 | +0.002327 | 0.002327 |
| Weather Anomalies Excluded | 40,497 | 4 | 0.1395 | +0.000120 | 0.000120 |
| Imputed Temperatures Excluded | 40,491 | 10 | 0.1390 | -0.000391 | 0.000391 |
| All Flags Excluded | 40,441 | 60 | 0.1414 | +0.002056 | 0.002056 |

Correlation differences are calculated using unrounded correlation coefficients before being rounded to six decimal places.

Consequently, the reported differences may not exactly equal differences calculated directly from the displayed four-decimal correlation coefficients.

### 7.4 Observation Count Reconciliation

| Exclusion Category | Observations |
|---|---:|
| Flagged Traffic Observations | 46 |
| Flagged Weather Observations | 4 |
| Imputed Temperature Observations | 10 |
| Combined Unique Exclusions | 60 |
| Remaining Paired Observations | 40,441 |
| Combined Exclusion Rate (%) | 0.1481 |

The combined exclusion count equals the sum of the three individual exclusion counts.

This confirms that the three flag categories do not overlap within the paired analytical population.

### 7.5 Correlation Stability

| Stability Metric | Result |
|---|---:|
| Baseline Correlation | 0.1394 |
| Minimum Scenario Correlation | 0.1390 |
| Maximum Scenario Correlation | 0.1417 |
| Maximum Absolute Change | 0.002327 |
| Direction Across All Scenarios | Positive |
| Strength Across All Scenarios | Weak |

All five analytical scenarios retain the same overall relationship classification.

Excluding flagged traffic observations produces the largest absolute change in the correlation coefficient.

Excluding weather-flagged observations or previously imputed temperature observations produces smaller changes.

### 7.6 Analytical Decision

All 40,501 valid paired observations are retained in the primary correlation analysis.

The sensitivity analysis demonstrates that the overall correlation interpretation is stable under the specified exclusion scenarios.

However, this does not independently establish:

- The accuracy of every flagged observation.
- The accuracy of previously imputed temperature values.
- Robustness to other forms of data quality issues.
- The predictive influence of these observations in subsequent machine learning models.

Sensitivity analysis status: PASS.

---

## 8. Consolidated Correlation Analysis

### 8.1 Objective

SQL 103 consolidates the principal statistical results and relationship interpretation into a single analytical output.

### 8.2 Consolidated Results

| Statistical Metric | Result |
|---|---|
| Analysis Variables | Temperature and Traffic Volume |
| Correlation Method | Pearson Correlation |
| Paired Observations | 40,501 |
| Excluded Observations | 74 |
| Correlation Coefficient | 0.1394 |
| Coefficient of Determination | 0.0194 |
| Explained Variance (%) | 1.9424 |
| Relationship Direction | Positive |
| Relationship Strength | Weak |
| Causation Assessment | Correlation Does Not Imply Causation |

### 8.3 Validation

The consolidated results were reconciled against SQL 99-102.

The paired observation count, excluded observation count and correlation coefficient match the preceding analytical outputs.

The direction and strength classifications are consistent with the established interpretation framework.

Consolidated correlation analysis status: PASS.

---

## 9. Statistical Interpretation

### 9.1 Direction of the Relationship

The Pearson correlation coefficient of +0.1394 indicates a positive linear relationship between temperature and hourly traffic volume.

Higher temperatures tend to be associated with higher traffic volumes across the available paired observations.

However, this represents an overall statistical tendency rather than a consistent increase in traffic volume for every increase in temperature.

The coefficient does not directly quantify the number of additional vehicles associated with a one-degree increase in temperature.

### 9.2 Strength of the Relationship

The absolute correlation coefficient is below 0.3.

Under the adopted descriptive interpretation framework, the relationship is classified as weak.

Temperature alone therefore has limited ability to account for variations in hourly traffic volume through a simple linear relationship.

Other variables and non-linear relationships may contribute additional explanatory or predictive information.

### 9.3 Coefficient of Determination

The coefficient of determination is calculated as:

$$
R^2 = r^2
$$

For a simple ordinary least squares regression with temperature as the sole predictor and an intercept, the squared Pearson correlation coefficient equals the in-sample coefficient of determination.

| Metric | Result |
|---|---:|
| Pearson Correlation | 0.1394 |
| Coefficient of Determination | 0.0194 |
| Explained Variation (%) | 1.9424 |
| Remaining Variation (%) | 98.0576 |

The explained variation percentage is calculated using the unrounded Pearson correlation coefficient.

Approximately 1.9424% of the observed variation in hourly traffic volume is accounted for by a simple linear regression using temperature alone.

The remaining 98.0576% is not accounted for by this single-variable linear relationship.

This does not establish that the remaining variation is entirely attributable to other identifiable variables.

The coefficient of determination also does not establish causal influence or out-of-sample predictive performance.

### 9.4 Overall Statistical Interpretation

The analysis identifies a weak positive linear association between temperature and hourly traffic volume.

The relationship is consistent across temperature measurement units and remains stable under the specified anomaly and imputation exclusion scenarios.

Temperature may provide some analytical information, but it should not be considered a sufficient standalone predictor of hourly traffic volume.

---

## 10. Correlation Does Not Imply Causation

### 10.1 Association Versus Causation

Correlation measures the statistical association between two variables.

It does not independently establish that changes in one variable directly cause changes in another variable.

Although the analysis identifies a positive relationship between temperature and traffic volume, it cannot establish that higher temperatures directly cause increased traffic volume.

### 10.2 Potential Confounding Factors

| Potential Factor | Possible Influence |
|---|---|
| Time of Day | Daytime temperatures and commuting activities may produce overlapping patterns |
| Seasonality | Seasonal temperature changes may coincide with changes in travel behaviour |
| Day of Week | Weekday and weekend travel patterns may affect the observed association |
| Public Holidays | Holiday-related travel may differ from normal commuting patterns |
| Precipitation | Rainfall or snowfall may influence travel decisions and road conditions |
| Road Conditions | Roadworks, accidents and congestion may affect traffic volumes |
| Economic and Social Activities | Employment, commercial activity and local events may influence travel demand |

These factors are potential explanations rather than statistically verified causal relationships.

### 10.3 Illustrative Example

Daytime hours may experience higher temperatures due to solar heating.

The same hours may also experience higher traffic volumes due to commuting, commercial activities and other travel requirements.

Consequently, the positive correlation between temperature and traffic volume may be partly associated with shared time-of-day patterns.

The observed association alone cannot distinguish this possibility from a direct temperature-related effect.

### 10.4 Requirements for Stronger Causal Evidence

A stronger causal investigation would require additional analytical approaches, potentially including:

- Control of relevant confounding variables.
- Multivariable statistical analysis.
- Appropriate temporal analysis.
- Explicit causal assumptions.
- Suitable experimental or quasi-experimental research designs.

These activities are outside the scope of the current descriptive correlation analysis.

---

## 11. Implications for Subsequent Machine Learning

### 11.1 Temperature as a Candidate Feature

Despite its weak individual linear correlation, temperature should remain a candidate feature during subsequent machine learning development.

A weak Pearson correlation does not exclude the possibility of:

- Non-linear relationships.
- Interactions with other weather variables.
- Interactions with temporal variables.
- Additional predictive contribution within multivariable models.

### 11.2 Potential Complementary Features

Subsequent machine learning activities may evaluate temperature alongside:

- Hour of day.
- Day of week.
- Month and season.
- Holiday indicators.
- Rainfall.
- Snowfall.
- Cloud coverage.
- Weather categories.
- Appropriately constructed historical traffic features.

The inclusion of historical traffic features must respect the intended prediction horizon and avoid temporal data leakage.

### 11.3 Model Evaluation Considerations

The predictive contribution of temperature should be evaluated through appropriate model development and validation activities.

Potential approaches include:

- Baseline model comparison.
- Feature importance analysis.
- Feature ablation analysis.
- Evaluation of non-linear models.
- Temporally appropriate training and testing procedures.

Feature importance should not automatically be interpreted as causal importance.

The current correlation coefficient should not be used as the sole basis for excluding temperature from future models.

---

## 12. Analytical Limitations

### 12.1 Temporal Completeness

| Temporal Coverage Metric | Result |
|---|---:|
| Expected Hourly Timestamps | 52,551 |
| Observed Hourly Timestamps | 40,575 |
| Missing Hourly Timestamps | 11,976 |
| Temporal Completeness (%) | 77.2107 |

The analytical dataset contains substantial temporal gaps.

Although paired completeness is 99.8176% among available hourly records, the underlying chronological coverage remains incomplete.

The observed correlation may therefore be influenced by the temporal distribution of available observations.

### 12.2 Missing Temperature Observations

A total of 74 observations were excluded because temperature measurements were unavailable.

No additional imputation was performed during this analysis.

The excluded observations may differ systematically from the retained observations.

### 12.3 Previously Imputed Temperature Values

Ten previously imputed temperature observations were retained in the primary analysis.

Sensitivity analysis indicates that excluding these observations does not materially change the overall correlation interpretation.

However, this does not independently validate the accuracy of the imputed measurements.

### 12.4 Flagged Observations

Previously identified traffic and weather anomalies were retained where valid paired measurements were available.

Sensitivity analysis demonstrates stability under the specified exclusions but does not establish that all retained measurements are accurate.

### 12.5 Linear Relationship Assumption

Pearson correlation measures linear association.

It may not adequately capture non-linear relationships or interactions between temperature and other variables.

### 12.6 Temporal Dependence

Hourly traffic and temperature observations may exhibit temporal dependence and recurring seasonal patterns.

The observations should not automatically be treated as independent random samples.

No formal statistical significance testing or confidence interval estimation was performed.

### 12.7 Confounding Variables

The calculated coefficient represents a bivariate relationship.

Potential confounding variables have not been statistically controlled.

Consequently, the analysis cannot establish the independent causal effect of temperature on traffic volume.

### 12.8 Geographical Representativeness

The dataset represents a specific interstate traffic monitoring location.

The findings should not automatically be generalised to other roads, geographical regions or transportation networks.

### 12.9 Predictive Performance

The coefficient of determination represents an in-sample simple linear relationship.

It does not establish the performance of future predictive models.

---

## 13. SQL Consolidation and Reproducibility


### 13.1 SQL Deliverable

The analytical SQL queries have been consolidated into:

    part1_data_analytics/sql/10_correlation_analysis.sql

The consolidated script includes analytical objectives, methodology, expected results, validation criteria and completed reproducibility verification outcomes.

All five analytical queries have been preserved without changes to their original calculation logic.

### 13.2 Analytical Query Traceability

| SQL Reference | Description | Original Execution |
|---|---|---|
| SQL 99 | Correlation Dataset Readiness Validation | PASS |
| SQL 100 | Pearson Correlation Calculation | PASS |
| SQL 101 | Temperature Unit Correlation Consistency | PASS |
| SQL 102 | Correlation Sensitivity Analysis | PASS |
| SQL 103 | Consolidated Correlation Analysis | PASS |

All five analytical queries were executed successfully against the primary analytical database.

### 13.3 Read-Only Execution

All analytical queries are read-only.

No underlying traffic observations, temperature measurements, anomaly flags or imputation indicators were modified.

No Write Changes operation was required.

### 13.4 Analytical Environment

| Component | Description |
|---|---|
| Database Engine | SQLite |
| Execution Tool | DB Browser for SQLite |
| Primary Database | traffic.db |
| Source Table | traffic_volume_hourly |
| Analytical Workspace | 10_correlation_analysis.sqbpro |
| Documentation Tool | Visual Studio Code |
| Version Control | Git and GitHub |


### 13.5 Reproducibility Verification

#### 13.5.1 Verification Environment

Reproducibility verification was conducted against the independently reconstructed analytical database.

| Component | Description |
|---|---|
| Primary Database | traffic.db |
| Reconstructed Database | traffic_reproducibility_test.db |
| Source Table | traffic_volume_hourly |
| Verification Date | 3 December 2026 |
| Execution Tool | DB Browser for SQLite |
| SQL Deliverable | 10_correlation_analysis.sql |
| Verification Scope | SQL 99-103 |
| Execution Mode | Read-only |
| Verification Status | PASS |

#### 13.5.2 Analytical Query Verification

All five consolidated SQL queries were executed against the reconstructed analytical database.

The reproduced results were compared with the original analytical outputs.

| SQL Reference | Description | Output Rows | Values Matched | Verification Status |
|---|---|---:|---:|---|
| SQL 99 | Correlation Dataset Readiness Validation | 1 | 9/9 | PASS |
| SQL 100 | Pearson Correlation Calculation | 1 | 5/5 | PASS |
| SQL 101 | Temperature Unit Correlation Consistency | 1 | 5/5 | PASS |
| SQL 102 | Correlation Sensitivity Analysis | 5 | 30/30 | PASS |
| SQL 103 | Consolidated Correlation Analysis | 1 | 10/10 | PASS |
| **Total** | | **9** | **59/59** | **PASS** |

#### 13.5.3 Key Analytical Results Reconciliation

| Validation Metric | Original Result | Reproduced Result | Status |
|---|---:|---:|---|
| Total Hourly Records | 40,575 | 40,575 | PASS |
| Valid Paired Observations | 40,501 | 40,501 | PASS |
| Excluded Observations | 74 | 74 | PASS |
| Paired Completeness (%) | 99.8176 | 99.8176 | PASS |
| Pearson Correlation | 0.1394 | 0.1394 | PASS |
| Kelvin Correlation | 0.1394 | 0.1394 | PASS |
| Celsius Correlation | 0.1394 | 0.1394 | PASS |
| Minimum Scenario Correlation | 0.1390 | 0.1390 | PASS |
| Maximum Scenario Correlation | 0.1417 | 0.1417 | PASS |
| Maximum Absolute Correlation Change | 0.002327 | 0.002327 | PASS |
| Combined Flag Exclusions | 60 | 60 | PASS |
| Coefficient of Determination | 0.0194 | 0.0194 | PASS |
| Explained Variation (%) | 1.9424 | 1.9424 | PASS |
| Relationship Direction | Positive | Positive | PASS |
| Relationship Strength | Weak | Weak | PASS |

All analytical results match at the documented reporting precision.

#### 13.5.4 Database Identity and Integrity Verification

Database identity was verified using:

    PRAGMA database_list;

The active analytical database was confirmed as:

    traffic_reproducibility_test.db

Database integrity was verified using:

    PRAGMA quick_check;

The database integrity verification returned:

    ok

| Verification Component | Status |
|---|---|
| Reconstructed Database Identity | PASS |
| Database Integrity | PASS |
| Read-Only Analytical Execution | PASS |

No underlying analytical records were modified during reproducibility verification.

No Write Changes operation was required.

#### 13.5.5 Verification Summary

| Verification Metric | Result |
|---|---:|
| Total Analytical Queries | 5 |
| Successfully Reproduced Queries | 5 |
| Failed Queries | 0 |
| Total Analytical Output Rows | 9 |
| Total Output Values Compared | 59 |
| Matching Output Values | 59 |
| Non-Matching Output Values | 0 |
| Query Reproducibility Rate (%) | 100.00 |
| Output Matching Rate (%) | 100.00 |

#### 13.5.6 Verification Limitations

Reproducibility verification establishes that the consolidated SQL queries produce consistent analytical outputs against the reconstructed analytical database.

The verification is subject to the following limitations:

- Results were compared at the documented reporting precision.
- Verification was performed at the analytical output level.
- A complete record-by-record database comparison was not performed.
- The same SQLite analytical methodology was used for both executions.
- Independent verification using a separate statistical engine was not performed.
- Database integrity verification does not independently establish the semantic accuracy of every observation.

These limitations do not invalidate the demonstrated analytical reproducibility.

#### 13.5.7 Verification Conclusion

All five consolidated analytical SQL queries were successfully reproduced against the reconstructed analytical database.

All nine analytical output rows and 59 reported output values match the original analytical results.

The primary Pearson correlation coefficient of +0.1394, the weak positive relationship classification, temperature measurement unit consistency and all sensitivity analysis outcomes were successfully reproduced.

Database identity and integrity verification were completed successfully.

Task 2.2 analytical reproducibility verification status: PASS.

---

## 14. Assessment Requirements Traceability

| Assessment Requirement | Evidence | Status |
|---|---|---|
| Calculate correlation between temperature and traffic volume | SQL 100; Sections 5 and 8 | Completed |
| Interpret relationship direction | Section 9.1 | Completed |
| Interpret relationship strength | Sections 9.2 and 9.3 | Completed |
| Explain why correlation does not imply causation | Section 10 | Completed |

All mandatory analytical requirements for Task 2.2 have been addressed.

Supplementary validation and sensitivity analysis provide additional evidence of analytical consistency and robustness.

---

## 15. Conclusion

The Pearson correlation analysis identifies a weak positive linear relationship between temperature and hourly traffic volume.

The primary analysis uses 40,501 valid paired hourly observations and produces a correlation coefficient of +0.1394.

The coefficient of determination is approximately 0.0194, indicating that temperature alone accounts for approximately 1.9424% of observed traffic volume variation under a simple linear regression with an intercept.

Temperature measurement unit consistency verification confirms that converting Kelvin to Celsius does not change the correlation coefficient within the established numerical tolerance.

Sensitivity analysis demonstrates that excluding previously flagged or imputed observations does not materially change the overall statistical interpretation.

The findings establish a statistical association rather than a causal relationship.

Temperature should remain a candidate feature for subsequent machine learning activities, subject to appropriate feature engineering, model development and predictive evaluation.

---

## 16. Completion Status


| Deliverable | Status |
|---|---|
| Analysis Objectives and Methodology | Completed |
| Paired Observation Readiness Validation | Completed |
| Pearson Correlation Calculation | Completed |
| Temperature Unit Correlation Consistency | Completed |
| Correlation Sensitivity Analysis | Completed |
| Relationship Direction Interpretation | Completed |
| Relationship Strength Interpretation | Completed |
| Correlation Versus Causation Discussion | Completed |
| Consolidated Analytical Results | Completed |
| Markdown Documentation | Completed |
| SQL Consolidation | Completed |
| Reproducibility Verification | Completed |
| Git Version Control and Publication | Ready for Publication |


---

**End of Document**

Smart City Traffic Intelligence: From Data Analytics to AI-Powered Mobility

Part 1 - Task 2.2 - Correlation Analysis
