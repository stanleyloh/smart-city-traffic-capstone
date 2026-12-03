
# Basic Probability Analysis

## Document Information

| Attribute | Description |
|---|---|
| Project | Smart City Traffic Analytics and Prediction |
| Dataset | Metro Interstate Traffic Volume |
| Project Component | Part 1 - Data Analytics |
| Assessment Task | Task 3.1 - Basic Probability Analysis |
| Database | traffic.db |
| Source Table | traffic_volume_hourly |
| Analytical Tool | SQLite / DB Browser for SQLite |
| SQL Reference | 11_basic_probability_analysis.sql |
| SQL Query Range | SQL 104 - SQL 111 |
| Documentation Date | 3 December 2026 |
| Status | Analytical Results Validated; Reproducibility Verification Completed |

---

## 1. Executive Summary

This analysis evaluates the empirical probabilities of
traffic congestion, clear weather and the simultaneous
occurrence of congestion and clear weather using the
validated hourly traffic dataset.

Traffic congestion is defined in accordance with the
assessment requirements as traffic volume exceeding
5,500 vehicles per hour.

The analysis was conducted using 40,575 observed hourly
traffic records, of which 40,501 contain available
weather information.

### 1.1 Principal Results

| Probability Metric | Probability | Percentage |
|---|---:|---:|
| P(Congestion) | 0.150511 | 15.0511% |
| P(Clear Weather) | 0.329992 | 32.9992% |
| P(Congestion AND Clear Weather) | 0.043505 | 4.3505% |

Approximately 15.05% of observed hours experienced
traffic congestion.

Approximately 33.00% of observed hours with available
weather information experienced exclusively clear
weather.

Approximately 4.35% of observations containing both
valid traffic and weather information experienced
congestion and clear weather simultaneously.

### 1.2 Analytical Robustness

Sensitivity analysis was performed to evaluate the
impact of:

- Excluding flagged traffic observations.
- Excluding flagged weather observations.
- Excluding both categories of flagged observations.
- Adopting an inclusive clear weather classification.

The maximum absolute probability changes remained
below 0.02 percentage points across the tested
scenarios.

The primary analytical methodology was therefore
retained.

These results establish the analytical foundation
for the conditional probability, independence and
odds ratio assessments in Task 3.2.

---

## 2. Analysis Objectives

### 2.1 Assessment Requirements

The mandatory requirements for Task 3.1 are to
calculate:

1. Probability of congestion.
2. Probability of clear weather.
3. Joint probability of congestion and clear weather.

Congestion is defined as:

    traffic_volume > 5500

### 2.2 Supplementary Analytical Objectives

Additional analytical objectives include:

- Validating dataset readiness.
- Assessing weather category distributions.
- Establishing consistent weather classifications.
- Validating congestion threshold classifications.
- Identifying missing weather observations.
- Evaluating probability sensitivity to flagged
  observations.
- Evaluating alternative clear weather definitions.
- Establishing paired marginal probabilities for
  subsequent independence analysis.
- Supporting reproducible analytical execution.

---

## 3. Dataset and Analytical Scope

### 3.1 Source Dataset

The analysis uses the validated hourly dataset
established during the preceding data cleaning,
hourly consolidation and data quality assessment
activities.

| Attribute | Value |
|---|---|
| Database | traffic.db |
| Source Table | traffic_volume_hourly |
| Unit of Analysis | One observed hour |
| Total Hourly Observations | 40,575 |
| Earliest Observation | 2012-10-02 09:00:00 |
| Latest Observation | 2018-09-30 23:00:00 |

### 3.2 Analytical Variables

| Variable | Description |
|---|---|
| date_time | Hourly observation timestamp |
| traffic_volume | Recorded hourly traffic volume |
| weather_main | Consolidated weather classification |
| traffic_volume_anomaly | Traffic anomaly indicator |
| weather_data_anomaly | Weather anomaly indicator |

### 3.3 Analytical Population

| Population | Observations |
|---|---:|
| Total Observed Hours | 40,575 |
| Valid Traffic Observations | 40,575 |
| Valid Weather Observations | 40,501 |
| Valid Paired Observations | 40,501 |
| Missing Weather Observations | 74 |

### 3.4 Temporal Coverage

The dataset contains 40,575 observed hours across
an expected continuous stored timestamp timeline
of 52,551 hours.

| Coverage Metric | Value |
|---|---:|
| Expected Hours | 52,551 |
| Observed Hours | 40,575 |
| Unobserved Hours | 11,976 |
| Temporal Completeness | 77.2107% |

Missing timestamps were not reconstructed or imputed
for probability analysis.

Consequently, the calculated probabilities describe
the empirical distribution of observed hours rather
than the complete calendar period.

---

## 4. Analytical Methodology

### 4.1 Empirical Probability

Empirical probability is calculated as:

    P(A) = Number of Observations Satisfying A
           / Number of Eligible Observations

Each eligible hourly observation contributes equally
to the probability calculation.

Traffic volume is used to determine whether an
observation satisfies the congestion event.

Traffic volume is not used as a probability weight.

### 4.2 Congestion Definition

| Classification | Condition |
|---|---|
| Congested | traffic_volume > 5500 |
| Non-Congested | traffic_volume <= 5500 |
| Missing Traffic | traffic_volume IS NULL |

The congestion threshold is strictly greater than
5,500 vehicles per hour.

Observations containing exactly 5,500 vehicles
are classified as non-congested.

### 4.3 Primary Weather Classification

The primary analysis adopts a strict clear weather
classification.

| Classification | Condition |
|---|---|
| Clear Weather | weather_main = 'Clear' |
| Non-Clear Weather | Available weather other than exclusively Clear |
| Missing Weather | NULL or blank weather classification |

Mixed clear and cloudy observations are classified
as non-clear under the strict definition.

This definition distinguishes exclusively clear
weather from observations containing multiple
weather conditions.

### 4.4 Alternative Weather Classification

An inclusive clear weather classification is
evaluated through sensitivity analysis.

Under this definition, an observation is classified
as clear whenever the comma-separated weather
classification contains the exact category Clear.

The following categories satisfy the inclusive
definition:

- Clear
- Clouds,Clear
- Clear,Clouds

Exact category matching is used instead of
unrestricted substring matching.

### 4.5 Probability Denominator Selection

Available-case denominators are selected according
to the variables required for each probability.

| Probability Metric | Eligible Population | Denominator |
|---|---|---:|
| P(Congestion) | Valid Traffic Observations | 40,575 |
| P(Clear Weather) | Valid Weather Observations | 40,501 |
| P(Congestion AND Clear Weather) | Valid Paired Observations | 40,501 |
| Paired P(Congestion) | Valid Paired Observations | 40,501 |
| Paired P(Clear Weather) | Valid Paired Observations | 40,501 |

Missing weather observations are excluded from
weather-dependent calculations.

Missing weather observations are not interpreted
as non-clear weather.

The standalone congestion probability uses all
available traffic observations.

### 4.6 Consistent Population for Independence Analysis

The subsequent independence assessment requires
all relevant probabilities to be calculated using
the same analytical population.

The paired marginal probabilities are therefore
calculated using the 40,501 observations with
available traffic and weather information.

The standalone congestion probability based on
40,575 observations must not be substituted for
the paired congestion probability when assessing
independence.

### 4.7 Treatment of Flagged Observations

Flagged observations containing eligible analytical
values are retained in the primary analysis.

The impact of excluding these observations is
evaluated through sensitivity analysis.

Missing weather classifications remain excluded
regardless of anomaly status.

Temperature imputation flags are not separately
evaluated because temperature is not used in the
basic probability calculations.

### 4.8 Numerical Precision

| Metric | Reporting Precision |
|---|---|
| Observation Counts | Integer |
| Probability | 6 Decimal Places |
| Probability Percentage | 4 Decimal Places |
| Probability Change | 6 Decimal Places |

Probability changes are calculated using unrounded
probabilities before applying reporting precision.

Consequently, subtracting displayed rounded
probabilities may produce minor differences from
the reported probability changes.

### 4.9 Database Modification Policy

All analytical SQL queries are read-only.

No source records, database tables, anomaly flags
or weather classifications are modified.

Weather and congestion classifications are derived
within analytical queries.

---

## 5. Probability Dataset Readiness Validation

### 5.1 Objective

SQL 104 validates the completeness and suitability
of the hourly dataset before probability analysis.

### 5.2 Validation Results

| Validation Metric | Result |
|---|---:|
| Total Hourly Records | 40,575 |
| Unique Hourly Records | 40,575 |
| Available Traffic Observations | 40,575 |
| Missing Traffic Observations | 0 |
| Available Weather Observations | 40,501 |
| Missing Weather Observations | 74 |
| Blank Weather Observations | 0 |
| Valid Paired Observations | 40,501 |
| Multi-Weather Observations | 5,348 |
| Flagged Traffic Observations | 46 |
| Flagged Weather Observations | 78 |

### 5.3 Observation Period

| Attribute | Result |
|---|---|
| Earliest Observation | 2012-10-02 09:00:00 |
| Latest Observation | 2018-09-30 23:00:00 |

### 5.4 Attribute Completeness

| Attribute | Completeness |
|---|---:|
| Traffic Volume | 100.0000% |
| Weather Classification | 99.8176% |

All observed hourly records contain valid traffic
volume information.

A total of 74 observations do not contain available
weather classifications.

### 5.5 Validation Conclusion

The dataset is suitable for empirical probability
analysis using the defined available-case
methodology.

Validation Status: PASS

---

## 6. Weather Category Assessment and Classification

### 6.1 Objective

SQL 105 evaluates the distribution of consolidated
weather classifications and identifies the
presence of mixed weather categories.

### 6.2 Weather Classification Distribution

| Classification | Observations |
|---|---:|
| Single Weather Condition | 35,153 |
| Multiple Weather Conditions | 5,348 |
| Missing Weather | 74 |
| Total | 40,575 |

The query returned 236 distinct output rows,
including the missing weather category.

Different ordering of comma-separated weather
categories may represent the same combination
of weather conditions.

The output therefore represents distinct stored
weather classifications rather than 236
independent meteorological phenomena.

### 6.3 Principal Weather Categories

| Weather Category | Observations | Percentage of All Observed Hours |
|---|---:|---:|
| Clouds | 15,042 | 37.0721% |
| Clear | 13,365 | 32.9390% |
| Rain | 2,628 | 6.4769% |
| Mist | 1,936 | 4.7714% |
| Snow | 1,248 | 3.0758% |

The percentages in this table use all 40,575
observed hours as the denominator.

These distribution percentages differ from the
weather probability calculation, which excludes
missing weather observations.

### 6.4 Clear Weather Category Assessment

| Weather Category | Observations | Congested Observations |
|---|---:|---:|
| Clear | 13,365 | 1,762 |
| Clouds,Clear | 4 | 1 |
| Clear,Clouds | 2 | 0 |
| Total Inclusive Clear | 13,371 | 1,763 |

Only six mixed-weather observations contain the
Clear category.

### 6.5 Classification Decision

The primary analysis uses exclusively Clear
observations.

The six mixed clear and cloudy observations are
retained within the analytical population but
classified as non-clear under the strict
definition.

The inclusive definition is evaluated separately
through sensitivity analysis.

For the subsequent clear versus cloudy odds
ratio assessment, exclusively Clear and
exclusively Clouds categories provide mutually
exclusive comparison groups.

### 6.6 Weather Anomaly Distribution

| Weather Availability | Flagged Observations |
|---|---:|
| Available Weather | 4 |
| Missing Weather | 74 |
| Total | 78 |

The four flagged observations with available
weather classifications remain eligible for
the primary analysis.

### 6.7 Validation Conclusion

Weather classifications and observation counts
were reconciled against SQL 104.

Validation Status: PASS

---

## 7. Congestion Classification Validation

### 7.1 Objective

SQL 106 validates the implementation of the
congestion threshold and reconciles congested
and non-congested observations.

### 7.2 Classification Results

| Validation Metric | Result |
|---|---:|
| Total Hourly Records | 40,575 |
| Valid Traffic Observations | 40,575 |
| Congested Observations | 6,107 |
| Non-Congested Observations | 34,468 |
| Threshold Boundary Observations | 7 |
| Missing Traffic Observations | 0 |
| Flagged Congested Observations | 0 |
| Flagged Non-Congested Observations | 46 |
| Congested with Available Weather | 6,104 |
| Congested with Missing Weather | 3 |

### 7.3 Classification Reconciliation

    6,107 + 34,468 = 40,575

All available traffic observations were assigned
to exactly one congestion classification.

### 7.4 Threshold Boundary Assessment

Seven observations contain a traffic volume of
exactly 5,500 vehicles.

These observations are classified as
non-congested in accordance with the assessment
definition.

### 7.5 Anomaly Assessment

All 46 flagged traffic observations belong to
the non-congested classification.

No flagged traffic observations satisfy the
congestion threshold.

### 7.6 Weather Availability Reconciliation

    6,104 + 3 = 6,107

Three congested observations lack weather
information.

These observations remain eligible for the
standalone congestion probability but are
excluded from weather-dependent calculations.

### 7.7 Validation Conclusion

Congestion classification was successfully
reconciled against the complete observed
traffic population.

Validation Status: PASS

---

## 8. Probability of Congestion

### 8.1 Objective

SQL 107 calculates the empirical probability
of traffic congestion.

### 8.2 Formula

    P(C) = N(C) / N

Where:

- C represents the congestion event.
- N(C) represents congested observations.
- N represents valid traffic observations.

### 8.3 Calculation

    P(C) = 6,107 / 40,575

    P(C) = 0.150511

    P(C) = 15.0511%

### 8.4 Results

| Metric | Result |
|---|---:|
| Valid Traffic Observations | 40,575 |
| Congested Observations | 6,107 |
| Non-Congested Observations | 34,468 |
| Probability of Congestion | 0.150511 |
| Congestion Percentage | 15.0511% |
| Probability of Non-Congestion | 0.849489 |
| Non-Congestion Percentage | 84.9489% |

### 8.5 Complementary Probability Validation

    P(C) + P(Not C) = 1

    0.150511 + 0.849489 = 1.000000

### 8.6 Interpretation

Approximately 15 out of every 100 observed
hours experienced traffic congestion.

Approximately 85 out of every 100 observed
hours did not satisfy the specified congestion
threshold.

The result describes observed historical
congestion frequency.

It is not a calibrated forecast of future
congestion.

Validation Status: PASS

---

## 9. Probability of Clear Weather

### 9.1 Objective

SQL 108 calculates the empirical probability
of exclusively clear weather.

### 9.2 Formula

    P(W) = N(W) / N_weather

Where:

- W represents the strict clear weather event.
- N(W) represents exclusively clear observations.
- N_weather represents valid weather observations.

### 9.3 Calculation

    P(W) = 13,365 / 40,501

    P(W) = 0.329992

    P(W) = 32.9992%

### 9.4 Results

| Metric | Result |
|---|---:|
| Total Hourly Records | 40,575 |
| Valid Weather Observations | 40,501 |
| Missing Weather Observations | 74 |
| Clear Weather Observations | 13,365 |
| Non-Clear Weather Observations | 27,136 |
| Probability of Clear Weather | 0.329992 |
| Clear Weather Percentage | 32.9992% |
| Probability of Non-Clear Weather | 0.670008 |
| Non-Clear Weather Percentage | 67.0008% |

### 9.5 Complementary Probability Validation

    P(W) + P(Not W) = 1

    0.329992 + 0.670008 = 1.000000

### 9.6 Observation Count Reconciliation

    13,365 + 27,136 = 40,501

    40,501 + 74 = 40,575

### 9.7 Interpretation

Approximately one-third of observed hours with
available weather information experienced
exclusively clear weather.

The remaining two-thirds experienced other
available weather classifications, including
mixed clear and cloudy conditions.

Missing weather observations are not included
in either weather classification.

Validation Status: PASS

---

## 10. Joint Probability Analysis

### 10.1 Objective

SQL 109 calculates the probability that traffic
congestion and exclusively clear weather occur
during the same observed hour.

### 10.2 Formula

    P(C AND W) = N(C AND W) / N_paired

Where:

- C represents congestion.
- W represents exclusively clear weather.
- N(C AND W) represents simultaneous occurrences.
- N_paired represents valid paired observations.

### 10.3 Calculation

    P(C AND W) = 1,762 / 40,501

    P(C AND W) = 0.043505

    P(C AND W) = 4.3505%

### 10.4 Results

| Metric | Result |
|---|---:|
| Valid Paired Observations | 40,501 |
| Excluded Observations | 74 |
| Paired Congested Observations | 6,104 |
| Paired Clear Weather Observations | 13,365 |
| Joint Observations | 1,762 |
| Non-Joint Observations | 38,739 |
| Joint Probability | 0.043505 |
| Joint Probability Percentage | 4.3505% |
| Paired Congestion Probability | 0.150712 |
| Paired Clear Weather Probability | 0.329992 |

### 10.5 Joint Event Distribution

The paired analytical population can be
represented using the following contingency
table.

| Congestion Classification | Clear Weather | Non-Clear Weather | Total |
|---|---:|---:|---:|
| Congested | 1,762 | 4,342 | 6,104 |
| Non-Congested | 11,603 | 22,794 | 34,397 |
| Total | 13,365 | 27,136 | 40,501 |

### 10.6 Joint Event Reconciliation

    1,762 + 4,342 = 6,104

    1,762 + 11,603 = 13,365

    1,762 + 4,342 + 11,603 + 22,794 = 40,501

### 10.7 Joint Probability Bounds

The joint probability must not exceed either
of its paired marginal probabilities.

    P(C AND W) <= P(C)

    P(C AND W) <= P(W)

The calculated joint probability satisfies
both conditions.

The query also validates the lower joint
probability bound using the corresponding
event counts.

### 10.8 Interpretation

Approximately 4.35% of observed hours with
available traffic and weather information
experienced congestion and exclusively
clear weather simultaneously.

This probability measures the simultaneous
occurrence of two events.

It does not independently establish whether
clear weather increases or decreases the
likelihood of congestion.

Conditional probability and independence
analysis are addressed in Task 3.2.

Validation Status: PASS

---

## 11. Probability Sensitivity Analysis

### 11.1 Objective

SQL 110 evaluates the sensitivity of the
probability estimates to alternative anomaly
treatments and weather classifications.

All sensitivity scenarios use the paired
analytical population as the baseline.

### 11.2 Sensitivity Scenarios

| Scenario | Description |
|---|---|
| All Paired Observations | Primary strict classification |
| Traffic Anomalies Excluded | Exclude flagged traffic observations |
| Weather Anomalies Excluded | Exclude flagged weather observations |
| All Anomalies Excluded | Exclude both anomaly categories |
| Inclusive Clear Weather | Include mixed weather containing Clear |

The combined anomaly exclusion scenario refers
to traffic and weather anomaly flags only.

### 11.3 Observation Count Comparison

| Scenario | Observations | Excluded | Congested | Clear | Joint |
|---|---:|---:|---:|---:|---:|
| All Paired Observations | 40,501 | 0 | 6,104 | 13,365 | 1,762 |
| Traffic Anomalies Excluded | 40,455 | 46 | 6,104 | 13,349 | 1,762 |
| Weather Anomalies Excluded | 40,497 | 4 | 6,103 | 13,364 | 1,762 |
| All Anomalies Excluded | 40,451 | 50 | 6,103 | 13,348 | 1,762 |
| Inclusive Clear Weather | 40,501 | 0 | 6,104 | 13,371 | 1,763 |

### 11.4 Probability Comparison

| Scenario | P(Congestion) | P(Clear) | P(Congestion AND Clear) |
|---|---:|---:|---:|
| All Paired Observations | 0.150712 | 0.329992 | 0.043505 |
| Traffic Anomalies Excluded | 0.150884 | 0.329972 | 0.043555 |
| Weather Anomalies Excluded | 0.150703 | 0.330000 | 0.043509 |
| All Anomalies Excluded | 0.150874 | 0.329979 | 0.043559 |
| Inclusive Clear Weather | 0.150712 | 0.330140 | 0.043530 |

### 11.5 Signed Probability Changes

| Scenario | Congestion Change | Clear Weather Change | Joint Probability Change |
|---|---:|---:|---:|
| All Paired Observations | 0.000000 | 0.000000 | 0.000000 |
| Traffic Anomalies Excluded | +0.000171 | -0.000020 | +0.000049 |
| Weather Anomalies Excluded | -0.000010 | +0.000008 | +0.000004 |
| All Anomalies Excluded | +0.000162 | -0.000012 | +0.000054 |
| Inclusive Clear Weather | 0.000000 | +0.000148 | +0.000025 |

Probability changes are calculated before
rounding the underlying probability estimates.

Scientific notation returned by SQLite is
represented using equivalent decimal notation
in this documentation.

### 11.6 Maximum Absolute Probability Changes

| Probability Metric | Maximum Absolute Change | Percentage Point Change |
|---|---:|---:|
| Congestion | 0.000171 | 0.0171 |
| Clear Weather | 0.000148 | 0.0148 |
| Joint Probability | 0.000054 | 0.0054 |

All maximum absolute probability changes remain
below 0.02 percentage points.

This is an observed descriptive result rather
than a predefined statistical significance
threshold.

### 11.7 Traffic Anomaly Sensitivity

Excluding the 46 flagged traffic observations:

- Reduces the analytical population to 40,455.
- Removes 16 clear weather observations.
- Removes no congested observations.
- Removes no joint observations.

The congestion probability increases slightly
because the denominator decreases while the
congestion event count remains unchanged.

### 11.8 Weather Anomaly Sensitivity

Excluding the four eligible flagged weather
observations:

- Reduces the analytical population to 40,497.
- Removes one congested observation.
- Removes one clear weather observation.
- Removes no joint observations.

The remaining 74 flagged weather observations
were already excluded because their weather
classifications are missing.

### 11.9 Combined Anomaly Sensitivity

Excluding both anomaly categories removes
50 paired observations.

    Excluded Percentage = 50 / 40,501 * 100

    Excluded Percentage = 0.1235%

The combined exclusion count indicates that
the two anomaly categories do not overlap
within the paired analytical population.

The resulting probability changes remain small.

### 11.10 Inclusive Clear Weather Sensitivity

The inclusive classification:

- Retains all 40,501 paired observations.
- Adds six clear weather observations.
- Adds one joint observation.
- Does not change the congestion event count.

The clear weather probability increases from
0.329992 to 0.330140.

The joint probability increases from
0.043505 to 0.043530.

The observed changes are small relative to
the primary probability estimates.

### 11.11 Sensitivity Analysis Conclusion

The calculated probabilities demonstrate
stability under the tested alternative
anomaly treatments and weather definitions.

The primary methodology is retained:

- Eligible flagged observations remain included.
- Strict clear weather classification remains
  the primary definition.
- Missing weather remains excluded from
  weather-dependent calculations.
- Missing timestamps remain unobserved.

The sensitivity results do not establish that
all retained observations are accurate or that
other forms of sampling bias are absent.

Validation Status: PASS

---

## 12. Consolidated Probability Results

### 12.1 Objective

SQL 111 consolidates the mandatory probability
results and supplementary paired marginal
probabilities into a unified analytical output.

### 12.2 Consolidated Results

| Probability Metric | Event Count | Denominator | Excluded | Probability | Percentage | Status |
|---|---:|---:|---:|---:|---:|---|
| P(Congestion) | 6,107 | 40,575 | 0 | 0.150511 | 15.0511% | PASS |
| P(Clear Weather) | 13,365 | 40,501 | 74 | 0.329992 | 32.9992% | PASS |
| P(Congestion AND Clear Weather) | 1,762 | 40,501 | 74 | 0.043505 | 4.3505% | PASS |
| P(Congestion) - Paired | 6,104 | 40,501 | 74 | 0.150712 | 15.0712% | PASS |
| P(Clear Weather) - Paired | 13,365 | 40,501 | 74 | 0.329992 | 32.9992% | PASS |

### 12.3 Mandatory Assessment Results

The following three probability calculations
fulfil the requirements of Task 3.1:

| Requirement | Result |
|---|---:|
| P(Congestion) | 0.150511 |
| P(Clear Weather) | 0.329992 |
| P(Congestion AND Clear Weather) | 0.043505 |

### 12.4 Supplementary Paired Marginal Probabilities

| Probability | Result |
|---|---:|
| Paired P(Congestion) | 0.150712 |
| Paired P(Clear Weather) | 0.329992 |
| Paired P(Congestion AND Clear Weather) | 0.043505 |

These probabilities share the same analytical
population of 40,501 paired observations.

They establish a consistent foundation for
the independence assessment in Task 3.2.

### 12.5 Analytical Validation

All five consolidated probability metrics
returned a PASS validation status.

The consolidated output contains five rows
and eight columns.

All 40 output values were reconciled against
the expected analytical results.

Validation Status: PASS

---

## 13. Reproducibility and Verification

### 13.1 SQL Consolidation

The eight analytical SQL queries have been consolidated
into:

    part1_data_analytics/sql/
    11_basic_probability_analysis.sql

The consolidated SQL script preserves the validated
analytical query sequence, methodology and corresponding
expected results.

All eight queries were successfully executed against
the reconstructed verification database.

### 13.2 Analytical Query Register

| SQL | Description | Result Rows | Analytical Status |
|---|---|---:|---|
| 104 | Probability Dataset Readiness | 1 | PASS |
| 105 | Weather Category Distribution | 236 | PASS |
| 106 | Congestion Classification Validation | 1 | PASS |
| 107 | Probability of Congestion | 1 | PASS |
| 108 | Probability of Clear Weather | 1 | PASS |
| 109 | Joint Probability Analysis | 1 | PASS |
| 110 | Probability Sensitivity Analysis | 5 | PASS |
| 111 | Consolidated Probability Analysis | 5 | PASS |
| Total | 8 Analytical Queries | 251 | PASS |

### 13.3 Expected Reproducibility Environment

| Attribute | Expected Configuration |
|---|---|
| Primary Database | traffic.db |
| Verification Database | traffic_reproducibility_test.db |
| Source Table | traffic_volume_hourly |
| Analytical Tool | DB Browser for SQLite |
| Query Range | SQL 104 - SQL 111 |
| Expected Query Count | 8 |
| Expected Result Rows | 251 |

### 13.4 Reproducibility Verification Criteria

Reproducibility verification will assess:

- Correct verification database selection.
- Successful execution of all eight SQL queries.
- Dataset readiness metric reconciliation.
- Weather category distribution reconciliation.
- Congestion classification reconciliation.
- Probability result reconciliation.
- Sensitivity analysis reconciliation.
- Consolidated analytical output reconciliation.
- Database integrity verification.
- Preservation of read-only analytical execution.


### 13.5 Reproducibility Verification Status

Reproducibility verification was successfully completed
against the reconstructed verification database.

#### Verification Environment

| Attribute | Configuration |
|---|---|
| Primary Database | traffic.db |
| Verification Database | traffic_reproducibility_test.db |
| Source Table | traffic_volume_hourly |
| Analytical Tool | DB Browser for SQLite |
| Verification Date | 3 December 2026 |
| Verification Workspace | 11_basic_probability_analysis_reproducibility.sqbpro |

#### Analytical Reproducibility Results

| SQL | Description | Result Rows | Output Values | Status |
|---|---|---:|---:|---|
| 104 | Probability Dataset Readiness | 1 | 13 | PASS |
| 105 | Weather Category Distribution | 236 | 1416 | PASS |
| 106 | Congestion Classification Validation | 1 | 11 | PASS |
| 107 | Probability of Congestion | 1 | 8 | PASS |
| 108 | Probability of Clear Weather | 1 | 10 | PASS |
| 109 | Joint Probability Analysis | 1 | 11 | PASS |
| 110 | Probability Sensitivity Analysis | 5 | 60 | PASS |
| 111 | Consolidated Probability Analysis | 5 | 40 | PASS |
| Total | 8 Analytical Queries | 251 | 1569 | PASS |

#### Verification Summary

| Verification Metric | Result |
|---|---|
| Successfully Reproduced Queries | 8/8 |
| Query Reproducibility Rate | 100% |
| Matching Result Rows | 251/251 |
| Matching Output Values | 1569/1569 |
| Output Value Matching Rate | 100% |
| Database Identity Verification | PASS |
| Database Integrity Verification | PASS |
| Read-Only Analytical Execution | PASS |

All analytical output values matched the primary
database results at their reported precision.

The complete SQL 105 weather category distribution
was additionally verified through a byte-for-byte
comparison of the primary and reproduced output files.

Both output files returned the same SHA-256 checksum:

    4625d60dd301e0be8f62d65a785d4e384a62c9c4079f2aec518f0690919e32d9

#### Key Probability Reconciliation

| Probability Metric | Primary Database | Verification Database | Status |
|---|---:|---:|---|
| P(Congestion) | 0.150511 | 0.150511 | PASS |
| P(Clear Weather) | 0.329992 | 0.329992 | PASS |
| P(Congestion AND Clear Weather) | 0.043505 | 0.043505 | PASS |
| Paired P(Congestion) | 0.150712 | 0.150712 | PASS |
| Paired P(Clear Weather) | 0.329992 | 0.329992 | PASS |

All five sensitivity analysis scenarios were also
successfully reproduced.

#### Database Identity Verification

The following command was executed:

    PRAGMA database_list;

The active database was confirmed as:

    traffic_reproducibility_test.db

Verification Status: PASS

#### Database Integrity Verification

The following command was executed:

    PRAGMA quick_check;

Result:

    ok

Verification Status: PASS

#### Database Modification Assessment

All analytical queries were read-only.

No database modifications or Write Changes operations
were required during reproducibility verification.

#### Verification Limitations

Successful reproduction of analytical outputs does
not establish complete record-level equivalence
between the primary and reconstructed databases.

Reproducibility verification also does not constitute
independent statistical validation using a separate
analytical engine.

#### Reproducibility Conclusion

All eight analytical queries were successfully
reproduced against the reconstructed database.

All 251 result rows and 1569 output values matched
the primary database results at their reported
precision.

Database identity and integrity checks were
successfully completed.

Overall Reproducibility Status: PASS

---

## 14. Analytical Limitations

### 14.1 Incomplete Temporal Coverage

The dataset contains 11,976 unobserved hours
across the expected continuous stored timestamp
timeline.

The probability estimates describe observed
hours and may not represent the complete
calendar period.

Missing periods may differ systematically from
observed periods.

### 14.2 Missing Weather Information

A total of 74 observations lack available
weather classifications.

These observations are excluded from
weather-dependent probability calculations.

Available-case analysis does not establish
that missing weather observations are
representative of the retained population.

### 14.3 Weather Classification Ambiguity

Hourly consolidation may preserve multiple
weather categories within the same observation.

The strict clear weather classification is
a project-specific analytical convention.

Alternative classifications may produce
different probability estimates.

The tested inclusive classification produces
only small changes for this dataset.

### 14.4 Anomaly Treatment

Flagged observations containing eligible
analytical values are retained in the
primary analysis.

Sensitivity analysis evaluates the impact
of excluding the identified flags.

It does not establish that every retained
observation is accurate or that every
potential anomaly has been identified.

### 14.5 Congestion Threshold

The congestion definition is specified by
the assessment requirements.

The threshold does not account for:

- Road capacity.
- Traffic speed.
- Travel time.
- Lane availability.
- Incident severity.
- Direction-specific operating conditions.

The resulting congestion event is therefore
an assessment-defined traffic volume
classification rather than a comprehensive
transport engineering measure.

### 14.6 Temporal Dependence

Hourly observations may exhibit temporal
dependence.

Traffic and weather conditions may persist
across consecutive observations.

The empirical probability calculations do
not require independent observations to
describe historical event frequencies.

However, temporal dependence must be
considered when conducting statistical
inference or developing predictive models.

### 14.7 Confounding Variables

The probability analysis does not control
for potential confounding factors such as:

- Hour of day.
- Day of week.
- Seasonal variation.
- Public holidays.
- Commuting patterns.
- Road incidents.
- Other weather conditions.

### 14.8 Causal Interpretation

The simultaneous occurrence of congestion
and clear weather does not establish a
causal relationship.

Basic probabilities alone do not determine
whether clear weather increases or decreases
congestion likelihood.

Further conditional probability and
association analysis is required.

### 14.9 Predictive Interpretation

Historical empirical probabilities are not
equivalent to calibrated future predictions.

Future traffic conditions may differ from
the observed historical distribution.

### 14.10 Numerical Precision

Displayed probability values are rounded
for reporting purposes.

Probability calculations and sensitivity
comparisons use unrounded intermediate
values.

Minor differences may therefore arise when
recalculating changes using displayed
rounded results.

---

## 15. Key Findings and Conclusion

### 15.1 Congestion Frequency

A total of 6,107 out of 40,575 observed
hours satisfy the specified congestion
threshold.

The empirical congestion probability is
15.0511%.

### 15.2 Clear Weather Frequency

A total of 13,365 out of 40,501 observations
with available weather information satisfy
the strict clear weather definition.

The empirical clear weather probability is
32.9992%.

### 15.3 Simultaneous Congestion and Clear Weather

A total of 1,762 out of 40,501 paired
observations satisfy both the congestion
and clear weather conditions.

The empirical joint probability is 4.3505%.

### 15.4 Analytical Robustness

The tested anomaly exclusions and alternative
clear weather classification produce small
changes in the calculated probabilities.

The maximum absolute changes remain below
0.02 percentage points.

The primary analytical methodology is
therefore retained.

### 15.5 Foundation for Conditional Probability Analysis

The paired analytical population provides
the foundation for:

- Probability of clear weather given congestion.
- Probability of high temperature given congestion.
- Assessment of independence between clear
  weather and congestion.
- Odds ratio comparison between exclusively
  clear and exclusively cloudy weather.

Temperature eligibility and the high
temperature threshold will be addressed
separately in Task 3.2.

### 15.6 Overall Conclusion

The basic probability analysis successfully
addresses all mandatory analytical requirements
of Task 3.1.

The validated empirical probabilities establish
the historical frequencies of congestion,
clear weather and their simultaneous
occurrence.

Supplementary sensitivity analysis demonstrates
that the probability estimates are stable
under the tested alternative analytical
treatments.

The results should be interpreted within
the limitations of incomplete temporal
coverage, missing weather information,
weather classification ambiguity and
potential confounding factors.

No causal relationship between weather
conditions and congestion is established
by this analysis.

---


## 16. Task Completion Status

| Activity | Status |
|---|---|
| Analysis Objectives and Methodology | Completed |
| Probability Dataset Readiness Validation | Completed |
| Weather Category Assessment and Classification | Completed |
| Congestion Classification Validation | Completed |
| Probability of Congestion | Completed |
| Probability of Clear Weather | Completed |
| Joint Probability Calculation | Completed |
| Probability Sensitivity Analysis | Completed |
| Consolidated Results and Interpretation | Completed |
| Markdown Documentation | Completed |
| SQL Consolidation and Reproducibility Verification | Completed |
| Git Version Control and Publication | Ready for Publication |

All mandatory analytical calculations have been
completed and validated.

All eight analytical queries have been successfully
reproduced against the reconstructed database.

All 251 result rows and 1569 output values matched
the primary database results.

Database identity and integrity verification have
been successfully completed.

The analytical documentation and consolidated SQL
script are ready for Git version control and
publication.

---

End of Document