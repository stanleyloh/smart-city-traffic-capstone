
# Conditional Probability and Congestion Analysis

## Document Information

| Attribute | Details |
|---|---|
| Project | Smart City Traffic Analytics Capstone |
| Project Component | Part 1 - Data Analytics |
| Task | Task 3.2 - Conditional Probability Analysis |
| Document Version | 1.0 |
| Date | 3 December 2026 |
| Database | traffic.db |
| Source Table | traffic_volume_hourly |
| Analytical Tool | DB Browser for SQLite |
| SQL Reference | SQL 112-119 |
| Status | Analytical Results Validated; Reproducibility Verification Completed |

---

# 1. Executive Summary

This analysis extends the basic probability analysis completed
under Task 3.1 by examining conditional probabilities,
statistical independence and the relative odds of traffic
congestion under different weather conditions.

The analysis was conducted using the validated hourly traffic
dataset containing 40,575 unique hourly observations.

Traffic congestion was defined as hourly traffic volume
exceeding 5,500 vehicles, while high temperature was defined
as temperature exceeding 292 Kelvin.

The principal analytical findings are:

| Analytical Metric | Result |
|---|---:|
| Total Hourly Observations | 40,575 |
| Total Congested Observations | 6,107 |
| Eligible Congested Observations for Weather Analysis | 6,104 |
| Eligible Congested Observations for Temperature Analysis | 6,104 |
| P(Clear Weather Given Congestion) | 28.8663% |
| P(High Temperature Given Congestion) | 27.8342% |
| Observed Joint Probability | 4.3505% |
| Expected Joint Probability Under Independence | 4.9734% |
| Independence Probability Difference | -0.6229 Percentage Points |
| P(Congestion Given Clear Weather) | 13.1837% |
| P(Congestion Given Cloudy Weather) | 17.1653% |
| Congestion Odds Ratio | 0.732820 |
| Relative Change in Congestion Odds | -26.7180% |

The observed joint probability of congestion and clear
weather was lower than the expected joint probability
under statistical independence.

Consequently, congestion and clear weather were not
empirically independent within the observed dataset.

The congestion odds ratio indicates that the odds of
congestion during clear weather were approximately
26.72% lower than during cloudy weather.

Supplementary sensitivity analysis demonstrated that
the principal analytical conclusions remained consistent
across six analytical scenarios.

These findings represent observed statistical associations
and do not establish causal relationships.

---

# 2. Analysis Objectives

## 2.1 Primary Objectives

The primary objectives of Task 3.2 are to:

1. Calculate the conditional probability of clear weather
   given traffic congestion.

2. Calculate the conditional probability of high temperature
   given traffic congestion.

3. Determine whether congestion and clear weather can be
   considered empirically independent.

4. Calculate the odds ratio of congestion during clear
   weather relative to cloudy weather.

5. Interpret the relationship between weather conditions
   and traffic congestion.

## 2.2 Supplementary Objectives

Additional analytical objectives include:

- Validate the eligible observation populations.
- Establish a mutually exclusive contingency table.
- Calculate congestion probabilities by weather category.
- Assess the impact of flagged observations.
- Assess the impact of alternative weather classifications.
- Consolidate analytical results for subsequent reporting.
- Establish reproducible SQL-based analytical procedures.

## 2.3 Assignment Requirements Mapping

| Assignment Requirement | SQL Reference |
|---|---|
| P(Clear Weather Given Congestion) | SQL 113 |
| P(High Temperature Given Congestion) | SQL 114 |
| Statistical Independence Assessment | SQL 115 |
| Clear versus Cloudy Weather Odds Ratio | SQL 116-117 |
| Analytical Interpretation | SQL 113-119 |

---

# 3. Dataset and Analytical Scope

## 3.1 Source Dataset

The analysis uses the validated hourly traffic dataset
established during the preceding data preparation and
validation activities.

| Dataset Attribute | Value |
|---|---|
| Original Dataset | Metro Interstate Traffic Volume |
| Database | traffic.db |
| Source Table | traffic_volume_hourly |
| Total Hourly Observations | 40,575 |
| Earliest Observation | 2012-10-02 09:00:00 |
| Latest Observation | 2018-09-30 23:00:00 |
| Unit of Analysis | One Observed Hour |
| Valid Traffic Observations | 40,575 |
| Valid Traffic-Weather Pairs | 40,501 |
| Valid Traffic-Temperature Pairs | 40,501 |

The hourly consolidated dataset prevents repeated source
records associated with the same timestamp from
disproportionately influencing the probability analysis.

## 3.2 Relevant Dataset Attributes

| Attribute | Analytical Purpose |
|---|---|
| date_time | Unique hourly observation |
| traffic_volume | Congestion classification |
| weather_main | Weather classification |
| temp | Temperature classification in Kelvin |
| traffic_volume_anomaly | Traffic anomaly sensitivity analysis |
| weather_data_anomaly | Weather anomaly sensitivity analysis |
| temp_imputed | Temperature imputation sensitivity analysis |

## 3.3 Analytical Population

The analytical population varies according to the
requirements of each probability calculation.

| Analysis | Eligible Population |
|---|---|
| Congestion Classification | All valid traffic observations |
| Weather Conditional Probability | Congested observations with valid weather |
| Temperature Conditional Probability | Congested observations with valid temperature |
| Independence Assessment | Valid paired traffic-weather observations |
| Odds Ratio | Valid traffic observations classified as Clear or Clouds |

The weather and temperature eligibility criteria are
evaluated separately.

Although both populations contain 40,501 observations,
identical population sizes alone do not establish that
their underlying records are identical.

## 3.4 Missing Temporal Observations

The analysis is restricted to observed hourly records.

Missing timestamps identified during the earlier temporal
completeness assessment were not reconstructed or imputed.

Consequently, the reported probabilities describe the
available observed dataset rather than the complete
historical hourly timeline.

---

# 4. Statistical Methodology

## 4.1 Congestion Classification

Traffic congestion is defined as:

    Congestion = traffic_volume > 5500

Non-congestion is defined as:

    Non-Congestion = traffic_volume <= 5500

| Traffic Volume | Classification |
|---|---|
| Greater than 5,500 | Congested |
| Less than or equal to 5,500 | Non-Congested |

Observations containing exactly 5,500 vehicles are
classified as non-congested.

This definition follows the assignment requirements.

## 4.2 Clear Weather Classification

The primary analysis uses strict weather classification.

    weather_main = 'Clear'

Only observations explicitly classified as Clear are
considered clear-weather observations.

Mixed weather categories containing Clear alongside
other weather conditions are excluded from the primary
clear-weather classification.

Valid weather observations not strictly classified as
Clear are classified as non-clear weather for the
conditional probability and independence analyses.

Missing weather observations are excluded rather than
classified as non-clear weather.

## 4.3 Cloudy Weather Classification

Cloudy weather is defined as:

    weather_main = 'Clouds'

The primary odds ratio compares observations classified
strictly as Clear against observations classified
strictly as Clouds.

Other weather conditions and mixed weather categories
are excluded from the primary odds ratio calculation.

This ensures that the two comparison groups are
mutually exclusive.

## 4.4 High Temperature Classification

High temperature is defined as:

    temp > 292

Non-high temperature is defined as:

    temp <= 292

The temperature threshold is expressed in Kelvin.

Using the Kelvin-to-Celsius conversion:

    Temperature (Celsius) = Temperature (Kelvin) - 273.15

Therefore:

    292 Kelvin = 18.85 Degrees Celsius

The original Kelvin attribute is used directly to avoid
classification differences arising from rounding during
temperature conversion.

## 4.5 Conditional Probability

Conditional probability represents the probability of
an event occurring given that another event has occurred.

The general formula is:

    P(A | B) = P(A AND B) / P(B)

Using observation counts:

    P(A | B) = N(A AND B) / N(B)

The denominator is restricted to observations eligible
for the relevant conditional probability calculation.

For weather:

    P(Clear Weather | Congestion)

        = Clear Congested Observations
          / Congested Observations with Valid Weather

For temperature:

    P(High Temperature | Congestion)

        = High Temperature Congested Observations
          / Congested Observations with Valid Temperature

## 4.6 Statistical Independence

Two events are independent when:

    P(A AND B) = P(A) * P(B)

For this analysis:

    Event A = Traffic Congestion

    Event B = Clear Weather

The observed joint probability is compared against
the expected joint probability under independence.

    Observed Joint Probability = N(A AND B) / N

    Expected Joint Probability = P(A) * P(B)

The probability difference is calculated as:

    Probability Difference

        = Observed Joint Probability
          - Expected Joint Probability

Interpretation:

| Probability Difference | Interpretation |
|---|---|
| Negative | Negative Empirical Association |
| Zero | Empirical Independence |
| Positive | Positive Empirical Association |

All marginal and joint probabilities are calculated
using the same eligible paired population.

To avoid floating-point rounding affecting the
independence classification, the equality assessment
uses integer cross-multiplication:

    N(A AND B) * N = N(A) * N(B)

The assessment evaluates empirical independence within
the observed dataset.

It is not a formal statistical hypothesis test.

## 4.7 Odds and Odds Ratio

Probability and odds represent different statistical
quantities.

Probability is calculated as:

    Probability = Event Count / Total Observation Count

Odds are calculated as:

    Odds = Event Count / Non-Event Count

The congestion odds ratio compares the odds of congestion
during clear weather against the odds of congestion
during cloudy weather.

    Odds Ratio = Clear Weather Congestion Odds
                 / Cloudy Weather Congestion Odds

Using a 2 x 2 contingency table:

| Weather | Congested | Non-Congested |
|---|---:|---:|
| Clear | a | b |
| Cloudy | c | d |

The odds ratio is:

    OR = (a / b) / (c / d)

Equivalent formulation:

    OR = (a * d) / (b * c)

Interpretation:

| Odds Ratio | Interpretation |
|---|---|
| Less than 1 | Lower Congestion Odds in Clear Weather |
| Equal to 1 | Equal Congestion Odds |
| Greater than 1 | Higher Congestion Odds in Clear Weather |

Cloudy weather is the reference category.

## 4.8 Relative Odds Change

The relative change in congestion odds is calculated as:

    Relative Odds Change (%) = (OR - 1) * 100

A negative result indicates lower odds of congestion
during clear weather relative to cloudy weather.

A percentage change in odds must not be interpreted
as an equivalent percentage change in probability.

## 4.9 Missing Value Treatment

Missing weather and temperature observations are
excluded only from analyses requiring the corresponding
attribute.

Missing weather is not interpreted as non-clear weather.

Missing temperature is not interpreted as non-high
temperature.

No additional missing value imputation was performed
during Task 3.2.

## 4.10 Anomaly Treatment

The primary analysis retains eligible observations
containing previously established anomaly flags.

Previously imputed temperature values are also retained
in the primary temperature analysis.

Supplementary sensitivity analysis evaluates the impact
of excluding these observations.

## 4.11 Numerical Precision

| Metric | Reporting Precision |
|---|---|
| Probability | 6 Decimal Places |
| Percentage | 4 Decimal Places |
| Probability Difference | 6 Decimal Places |
| Percentage Point Difference | 4 Decimal Places |
| Odds | 6 Decimal Places |
| Odds Ratio | 6 Decimal Places |

Intermediate calculations retain their available
numerical precision.

Rounding is applied only to the final reported results.

Consequently, differences calculated from displayed
rounded values may differ slightly from differences
calculated using unrounded values.

---

# 5. Conditional Probability Dataset Readiness

## 5.1 SQL Reference

    SQL 112 - Conditional Probability Dataset Readiness

## 5.2 Objective

Validate the analytical populations and establish the
observation counts required for conditional probability,
independence assessment and odds ratio analysis.

## 5.3 Validation Results

| Validation Metric | Result |
|---|---:|
| Total Hourly Records | 40,575 |
| Valid Traffic Observations | 40,575 |
| Congested Observations | 6,107 |
| Valid Traffic-Weather Pairs | 40,501 |
| Valid Traffic-Temperature Pairs | 40,501 |
| Congested with Valid Weather | 6,104 |
| Congested with Valid Temperature | 6,104 |
| Congested with Missing Weather | 3 |
| Congested with Missing Temperature | 3 |
| Clear Weather Observations | 13,365 |
| Cloudy Weather Observations | 15,042 |
| High Temperature Observations | 10,527 |
| Traffic Anomaly Observations | 46 |
| Weather Anomaly Observations | 78 |
| Imputed Temperature Observations | 10 |

## 5.4 Population Reconciliation

Weather conditional probability population:

    6,104 + 3 = 6,107

Temperature conditional probability population:

    6,104 + 3 = 6,107

Weather paired population:

    40,501 + 74 = 40,575

Temperature paired population:

    40,501 + 74 = 40,575

All relevant observation counts reconcile with the
previously validated dataset.

## 5.5 Readiness Assessment

| Validation Area | Status |
|---|---|
| Traffic Observation Completeness | PASS |
| Weather Eligibility | PASS |
| Temperature Eligibility | PASS |
| Congestion Population Reconciliation | PASS |
| Weather Category Reconciliation | PASS |
| Anomaly Flag Reconciliation | PASS |
| Analytical Dataset Readiness | PASS |

The readiness assessment is based on the observed
SQL 112 output and reconciliation against previously
established dataset counts.

No additional data cleaning was required.

---

# 6. Probability of Clear Weather Given Congestion

## 6.1 SQL Reference

    SQL 113 - Probability of Clear Weather Given Congestion

## 6.2 Objective

Calculate the probability that an observed congested
hour occurred during clear weather.

## 6.3 Observation Distribution

| Observation Category | Count |
|---|---:|
| Total Congested Observations | 6,107 |
| Eligible Congested Observations | 6,104 |
| Excluded Congested Observations | 3 |
| Clear Congested Observations | 1,762 |
| Non-Clear Congested Observations | 4,342 |

Population reconciliation:

    1,762 + 4,342 = 6,104

## 6.4 Probability Calculation

    P(Clear Weather | Congestion)

        = 1,762 / 6,104

        = 0.288663

        = 28.8663%

Complementary probability:

    P(Non-Clear Weather | Congestion)

        = 4,342 / 6,104

        = 0.711337

        = 71.1337%

## 6.5 Analytical Results

| Probability Metric | Probability | Percentage |
|---|---:|---:|
| Clear Weather Given Congestion | 0.288663 | 28.8663% |
| Non-Clear Weather Given Congestion | 0.711337 | 71.1337% |
| Total | 1.000000 | 100.0000% |

## 6.6 Comparison with Overall Weather Probability

Task 3.1 established the overall probability of clear
weather using 40,501 valid weather observations.

| Metric | Percentage |
|---|---:|
| Overall Clear Weather Probability | 32.9992% |
| Clear Weather Given Congestion | 28.8663% |
| Difference | -4.1329 Percentage Points |

Clear weather was proportionally less prevalent
during congested hours than across the overall
eligible observation population.

## 6.7 Interpretation

Approximately 28.87% of eligible congested observations
occurred during clear weather.

The remaining 71.13% occurred during other valid
weather conditions.

This finding describes the distribution of weather
conditions during congestion.

It must not be interpreted as the probability of
congestion occurring during clear weather.

The lower conditional probability relative to the
overall clear-weather probability suggests a negative
empirical association between clear weather and
congestion.

## 6.8 Validation Status

    PASS

---

# 7. Probability of High Temperature Given Congestion

## 7.1 SQL Reference

    SQL 114 - Probability of High Temperature Given Congestion

## 7.2 Objective

Calculate the probability that an observed congested
hour occurred when the temperature exceeded 292 Kelvin.

## 7.3 Observation Distribution

| Observation Category | Count |
|---|---:|
| Total Congested Observations | 6,107 |
| Eligible Congested Observations | 6,104 |
| Excluded Congested Observations | 3 |
| High Temperature Congested Observations | 1,699 |
| Non-High Temperature Congested Observations | 4,405 |

Population reconciliation:

    1,699 + 4,405 = 6,104

## 7.4 Probability Calculation

    P(High Temperature | Congestion)

        = 1,699 / 6,104

        = 0.278342

        = 27.8342%

Complementary probability:

    P(Non-High Temperature | Congestion)

        = 4,405 / 6,104

        = 0.721658

        = 72.1658%

## 7.5 Analytical Results

| Probability Metric | Probability | Percentage |
|---|---:|---:|
| High Temperature Given Congestion | 0.278342 | 27.8342% |
| Non-High Temperature Given Congestion | 0.721658 | 72.1658% |
| Total | 1.000000 | 100.0000% |

## 7.6 Comparison with Overall Temperature Probability

SQL 112 established 10,527 high-temperature observations
among 40,501 valid traffic-temperature pairs.

The overall probability is calculated as:

    P(High Temperature) = 10,527 / 40,501

The overall high-temperature probability is approximately
25.99%.

The conditional high-temperature probability during
congestion is approximately 27.83%.

High-temperature conditions were therefore approximately
1.84 percentage points more prevalent during congested
hours than across the overall eligible population.

This supplementary comparison is derived from the
validated SQL 112 and SQL 114 observation counts.

## 7.7 Interpretation

Approximately 27.83% of eligible congested observations
occurred during high-temperature conditions.

The remaining 72.17% occurred at temperatures less
than or equal to 292 Kelvin.

High-temperature conditions were slightly more prevalent
during congestion than across the overall eligible
temperature population.

This represents a descriptive association and does not
establish that high temperatures cause congestion.

Potential contributing factors include seasonal
traffic patterns, commuting behaviour and time-of-day
effects.

## 7.8 Validation Status

    PASS

---

# 8. Statistical Independence Assessment

## 8.1 SQL Reference

    SQL 115 - Statistical Independence Assessment

## 8.2 Objective

Determine whether clear weather and traffic congestion
satisfy the empirical probability condition for
statistical independence.

## 8.3 Eligible Observation Population

| Observation Category | Count |
|---|---:|
| Valid Paired Observations | 40,501 |
| Congested Observations | 6,104 |
| Clear Weather Observations | 13,365 |
| Congestion and Clear Weather Observations | 1,762 |

All probability calculations use the same eligible
population of 40,501 observations.

## 8.4 Supporting Contingency Table

| Weather Classification | Congested | Non-Congested | Total |
|---|---:|---:|---:|
| Clear | 1,762 | 11,603 | 13,365 |
| Non-Clear | 4,342 | 22,794 | 27,136 |
| Total | 6,104 | 34,397 | 40,501 |

This supporting contingency table is derived from the
validated observation counts.

The non-clear category includes all other valid weather
conditions, including mixed weather classifications.

It does not include observations with missing weather.

This differs from the strict clear-versus-cloudy
contingency table used for odds ratio analysis.

## 8.5 Marginal Probabilities

Congestion probability:

    P(Congestion)

        = 6,104 / 40,501

        = 0.150712

Clear weather probability:

    P(Clear Weather)

        = 13,365 / 40,501

        = 0.329992

## 8.6 Observed Joint Probability

    P(Congestion AND Clear Weather)

        = 1,762 / 40,501

        = 0.043505

        = 4.3505%

## 8.7 Expected Joint Probability

Under independence:

    P(Congestion AND Clear Weather)

        = P(Congestion) * P(Clear Weather)

Using unrounded marginal probabilities:

    Expected Joint Probability

        = (6,104 / 40,501)
          * (13,365 / 40,501)

        = 0.049734

        = 4.9734%

## 8.8 Probability Difference

    Probability Difference

        = Observed Joint Probability
          - Expected Joint Probability

        = -0.006229

Percentage point difference:

    -0.6229 Percentage Points

## 8.9 Independence Assessment Results

| Analytical Metric | Result |
|---|---:|
| P(Congestion) | 0.150712 |
| P(Clear Weather) | 0.329992 |
| Observed Joint Probability | 0.043505 |
| Expected Joint Probability | 0.049734 |
| Probability Difference | -0.006229 |
| Difference in Percentage Points | -0.6229 |
| Independence Assessment | Empirically Not Independent |
| Association Direction | Negative Association |
| Probability Validation | PASS |

## 8.10 Interpretation

The observed joint probability is lower than the
expected joint probability under independence.

Consequently:

    P(Congestion AND Clear Weather)

        != P(Congestion) * P(Clear Weather)

Clear weather and congestion are therefore not
empirically independent within the observed dataset.

The negative probability difference indicates that
clear weather and congestion occur together less
frequently than expected under independence.

## 8.11 Statistical Limitations

The independence assessment evaluates the empirical
probability distribution of the observed dataset.

Exact inequality between the observed and expected
joint probabilities does not independently establish
statistical significance in a wider population.

No formal hypothesis test, confidence interval or
adjustment for temporal dependence was performed.

The result must therefore be interpreted as an
observed empirical association.

---

# 9. Clear versus Cloudy Weather Contingency Table

## 9.1 SQL Reference

    SQL 116 - Clear versus Cloudy Weather Contingency Table

## 9.2 Objective

Establish a validated 2 x 2 contingency table for
calculating the odds ratio of congestion during clear
weather relative to cloudy weather.

## 9.3 Eligible Observation Population

| Observation Category | Count |
|---|---:|
| Total Hourly Observations | 40,575 |
| Eligible Clear or Cloudy Observations | 28,407 |
| Excluded Observations | 12,168 |

The excluded observations consist of:

| Exclusion Category | Count |
|---|---:|
| Other Valid Weather Classifications | 12,094 |
| Missing Weather Observations | 74 |
| Total Excluded Observations | 12,168 |

Population reconciliation:

    28,407 + 12,168 = 40,575

## 9.4 Validated Contingency Table

| Weather Condition | Congested | Non-Congested | Total |
|---|---:|---:|---:|
| Clear | 1,762 | 11,603 | 13,365 |
| Cloudy | 2,582 | 12,460 | 15,042 |
| Total | 4,344 | 24,063 | 28,407 |

## 9.5 Contingency Table Parameters

| Parameter | Definition | Count |
|---|---|---:|
| a | Clear and Congested | 1,762 |
| b | Clear and Non-Congested | 11,603 |
| c | Cloudy and Congested | 2,582 |
| d | Cloudy and Non-Congested | 12,460 |

## 9.6 Validation Assessment

| Validation Criterion | Status |
|---|---|
| Weather Categories Mutually Exclusive | PASS |
| Weather Category Totals Reconciled | PASS |
| Congestion Category Totals Reconciled | PASS |
| All Four Contingency Cells Positive | PASS |
| Eligible Population Reconciled | PASS |
| Contingency Validation | PASS |

All four contingency cells contain positive
observation counts.

A continuity correction is therefore unnecessary
for the planned finite, non-zero odds ratio.

---

# 10. Odds Ratio of Congestion

## 10.1 SQL Reference

    SQL 117 - Odds Ratio of Congestion

## 10.2 Objective

Calculate the relative odds of traffic congestion
during clear weather compared with cloudy weather.

## 10.3 Probability of Congestion Given Clear Weather

    P(Congestion | Clear Weather)

        = 1,762 / 13,365

        = 0.131837

        = 13.1837%

## 10.4 Probability of Congestion Given Cloudy Weather

    P(Congestion | Cloudy Weather)

        = 2,582 / 15,042

        = 0.171653

        = 17.1653%

## 10.5 Congestion Probability Comparison

| Weather Condition | Congestion Probability |
|---|---:|
| Clear | 13.1837% |
| Cloudy | 17.1653% |

Based on the reported percentages, the congestion
probability during clear weather was approximately
3.9816 percentage points lower than during cloudy
weather.

This is an absolute probability difference rather
than a relative odds change.

## 10.6 Odds of Congestion During Clear Weather

    Clear Weather Congestion Odds

        = 1,762 / 11,603

        = 0.151857

## 10.7 Odds of Congestion During Cloudy Weather

    Cloudy Weather Congestion Odds

        = 2,582 / 12,460

        = 0.207223

## 10.8 Odds Ratio Calculation

    Odds Ratio

        = (1,762 / 11,603)
          / (2,582 / 12,460)

Equivalent cross-product calculation:

    Odds Ratio

        = (1,762 * 12,460)
          / (11,603 * 2,582)

        = 0.732820

## 10.9 Relative Odds Change

    Relative Odds Change (%)

        = (Odds Ratio - 1) * 100

        = -26.7180%

## 10.10 Consolidated Odds Ratio Results

| Analytical Metric | Result |
|---|---:|
| Eligible Observations | 28,407 |
| Clear Congested | 1,762 |
| Clear Non-Congested | 11,603 |
| Cloudy Congested | 2,582 |
| Cloudy Non-Congested | 12,460 |
| P(Congestion Given Clear Weather) | 0.131837 |
| P(Congestion Given Cloudy Weather) | 0.171653 |
| Clear Weather Congestion Odds | 0.151857 |
| Cloudy Weather Congestion Odds | 0.207223 |
| Congestion Odds Ratio | 0.732820 |
| Relative Odds Change | -26.7180% |
| Interpretation | Lower Odds in Clear Weather |
| Odds Ratio Validation | PASS |

## 10.11 Interpretation

The congestion odds ratio of 0.732820 indicates that
the odds of congestion during clear weather were
approximately 0.733 times the odds of congestion
during cloudy weather.

Equivalently, the odds of congestion during clear
weather were approximately 26.72% lower than during
cloudy weather.

The observed congestion probabilities were also lower
during clear weather than during cloudy weather.

These findings are consistent with the negative
empirical association identified in the independence
assessment.

However, the two analyses use different weather
comparison populations.

The independence assessment compares Clear against
all other valid weather classifications.

The odds ratio compares strict Clear against
strict Clouds only.

## 10.12 Interpretation Boundaries

The odds ratio is an unadjusted descriptive measure.

It does not account for potential confounding factors
such as:

- Time of day.
- Day of week.
- Seasonal traffic patterns.
- Holiday periods.
- Temperature.
- Other weather attributes.
- Road incidents or disruptions.

The observed odds ratio must not be interpreted as
evidence that clear weather causes a reduction in
traffic congestion.

---

# 11. Conditional Probability Sensitivity Analysis

## 11.1 SQL Reference

    SQL 118 - Conditional Probability Sensitivity Analysis

## 11.2 Objective

Assess the robustness of the primary analytical
findings under alternative observation exclusions
and weather classification methodologies.

## 11.3 Sensitivity Scenarios

| Scenario | Analytical Treatment |
|---|---|
| Primary Analysis | Retain All Eligible Observations |
| Traffic Anomalies Excluded | Exclude Flagged Traffic Observations |
| Weather Anomalies Excluded | Exclude Flagged Weather Observations |
| Imputed Temperatures Excluded | Exclude Imputed Temperature Observations |
| All Flags Excluded | Exclude All Three Flag Types |
| Inclusive Weather Classification | Use Inclusive Weather Category Matching |

## 11.4 Inclusive Weather Classification

The inclusive weather scenario identifies Clear
and Clouds as individual comma-delimited category
tokens within the consolidated weather attribute.

For conditional probability and independence analysis,
observations containing the Clear token are classified
as clear weather.

For odds ratio analysis:

- Observations containing Clear but not Clouds
  are classified in the inclusive clear group.

- Observations containing Clouds but not Clear
  are classified in the inclusive cloudy group.

- Observations containing both Clear and Clouds
  are excluded from the odds ratio comparison.

- Observations containing neither category are
  excluded from the odds ratio comparison.

This maintains mutually exclusive comparison groups
while allowing alternative mixed-weather classifications.

## 11.5 Observation Count Reconciliation

| Scenario | Observations | Excluded | Weather Pairs | Temperature Pairs |
|---|---:|---:|---:|---:|
| Primary Analysis | 40,575 | 0 | 40,501 | 40,501 |
| Traffic Anomalies Excluded | 40,529 | 46 | 40,455 | 40,455 |
| Weather Anomalies Excluded | 40,497 | 78 | 40,497 | 40,497 |
| Imputed Temperatures Excluded | 40,565 | 10 | 40,491 | 40,491 |
| All Flags Excluded | 40,441 | 134 | 40,441 | 40,441 |
| Inclusive Weather Classification | 40,575 | 0 | 40,501 | 40,501 |

The all-flags-excluded scenario removes 134 hourly
observations from the full dataset.

The exclusion represents approximately 0.33% of the
40,575 observed hourly records.

Of the 134 excluded observations, 74 were already
ineligible for the primary weather and temperature
probability analyses because of missing attributes.

Consequently, the all-flags-excluded scenario reduces
each eligible paired population by 60 observations.

## 11.6 Conditional Observation Counts

| Scenario | Weather Congested | Temperature Congested | Clear Congested | High Temperature Congested |
|---|---:|---:|---:|---:|
| Primary Analysis | 6,104 | 6,104 | 1,762 | 1,699 |
| Traffic Anomalies Excluded | 6,104 | 6,104 | 1,762 | 1,699 |
| Weather Anomalies Excluded | 6,103 | 6,103 | 1,762 | 1,699 |
| Imputed Temperatures Excluded | 6,104 | 6,104 | 1,762 | 1,699 |
| All Flags Excluded | 6,103 | 6,103 | 1,762 | 1,699 |
| Inclusive Weather Classification | 6,104 | 6,104 | 1,763 | 1,699 |

## 11.7 Odds Ratio Eligible Populations

| Scenario | Eligible Observations |
|---|---:|
| Primary Analysis | 28,407 |
| Traffic Anomalies Excluded | 28,377 |
| Weather Anomalies Excluded | 28,403 |
| Imputed Temperatures Excluded | 28,397 |
| All Flags Excluded | 28,363 |
| Inclusive Weather Classification | 28,411 |

The inclusive weather scenario increases the odds
ratio eligible population by four observations
relative to the strict primary classification.

The increase reflects the inclusion of eligible
mixed-weather categories that satisfy the mutually
exclusive inclusive classification rules.

## 11.8 Conditional Probability Sensitivity Results

| Scenario | P(Clear Given Congestion) | P(High Temperature Given Congestion) |
|---|---:|---:|
| Primary Analysis | 0.288663 | 0.278342 |
| Traffic Anomalies Excluded | 0.288663 | 0.278342 |
| Weather Anomalies Excluded | 0.288710 | 0.278388 |
| Imputed Temperatures Excluded | 0.288663 | 0.278342 |
| All Flags Excluded | 0.288710 | 0.278388 |
| Inclusive Weather Classification | 0.288827 | 0.278342 |

## 11.9 Independence Sensitivity Results

| Scenario | Observed Joint Probability | Expected Joint Probability | Probability Difference |
|---|---:|---:|---:|
| Primary Analysis | 0.043505 | 0.049734 | -0.006229 |
| Traffic Anomalies Excluded | 0.043555 | 0.049787 | -0.006233 |
| Weather Anomalies Excluded | 0.043509 | 0.049732 | -0.006222 |
| Imputed Temperatures Excluded | 0.043516 | 0.049721 | -0.006205 |
| All Flags Excluded | 0.043570 | 0.049773 | -0.006203 |
| Inclusive Weather Classification | 0.043530 | 0.049756 | -0.006226 |

The probability differences are calculated using
unrounded intermediate probabilities.

Minor differences may arise when subtracting the
displayed rounded probability values.

## 11.10 Odds Ratio Sensitivity Results

| Scenario | Congestion Odds Ratio |
|---|---:|
| Primary Analysis | 0.732820 |
| Traffic Anomalies Excluded | 0.733008 |
| Weather Anomalies Excluded | 0.733050 |
| Imputed Temperatures Excluded | 0.733452 |
| All Flags Excluded | 0.733870 |
| Inclusive Weather Classification | 0.732713 |

All odds ratios remain below 1.

The observed range is:

    Minimum Odds Ratio = 0.732713

    Maximum Odds Ratio = 0.733870

    Odds Ratio Range = 0.001157

## 11.11 Changes Relative to Primary Analysis

The following changes are calculated using the
reported six-decimal analytical results.

| Scenario | Clear Conditional Probability Change | Temperature Conditional Probability Change | Independence Difference Change | Odds Ratio Change |
|---|---:|---:|---:|---:|
| Primary Analysis | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| Traffic Anomalies Excluded | 0.000000 | 0.000000 | -0.000004 | 0.000188 |
| Weather Anomalies Excluded | 0.000047 | 0.000046 | 0.000007 | 0.000230 |
| Imputed Temperatures Excluded | 0.000000 | 0.000000 | 0.000024 | 0.000632 |
| All Flags Excluded | 0.000047 | 0.000046 | 0.000026 | 0.001050 |
| Inclusive Weather Classification | 0.000164 | 0.000000 | 0.000003 | -0.000107 |

## 11.12 Maximum Absolute Changes

| Analytical Metric | Maximum Absolute Change |
|---|---:|
| Clear Weather Conditional Probability | 0.000164 |
| High Temperature Conditional Probability | 0.000046 |
| Independence Probability Difference | 0.000026 |
| Congestion Odds Ratio | 0.001050 |

Expressed in percentage points:

| Probability Metric | Maximum Absolute Change |
|---|---:|
| Clear Weather Conditional Probability | 0.0164 Percentage Points |
| High Temperature Conditional Probability | 0.0046 Percentage Points |
| Independence Probability Difference | 0.0026 Percentage Points |

These supplementary differences are derived from
the reported rounded SQL 118 results.

They do not represent separately executed SQL queries.

## 11.13 Scenario Validation

| Scenario | Independence Assessment | Odds Ratio Interpretation | Validation |
|---|---|---|---|
| Primary Analysis | Not Independent | Lower Odds in Clear Weather | PASS |
| Traffic Anomalies Excluded | Not Independent | Lower Odds in Clear Weather | PASS |
| Weather Anomalies Excluded | Not Independent | Lower Odds in Clear Weather | PASS |
| Imputed Temperatures Excluded | Not Independent | Lower Odds in Clear Weather | PASS |
| All Flags Excluded | Not Independent | Lower Odds in Clear Weather | PASS |
| Inclusive Weather Classification | Not Independent | Lower Odds in Clear Weather | PASS |

The independence classification is empirical in
all six scenarios.

## 11.14 Sensitivity Analysis Interpretation

The conditional probability estimates remain stable
across the tested analytical scenarios.

The observed joint probability remains below the
expected joint probability under independence in
every scenario.

The congestion odds ratio remains below 1 in
every scenario.

The sensitivity analysis therefore supports the
robustness of the principal analytical conclusions
against the tested anomaly exclusions and alternative
weather classification rules.

## 11.15 Analytical Decision

Retain the established primary analytical methodology.

The decision is supported by:

- Stable conditional probability estimates.
- Consistent empirical independence classifications.
- Consistent negative association direction.
- Stable congestion odds ratios.
- Successful validation across all six scenarios.

No additional data treatment is required based on
these sensitivity analysis results.

This decision does not establish that flagged
observations are error-free or that other potential
sources of bias are absent.

---

# 12. Consolidated Conditional Probability Analysis

## 12.1 SQL Reference

    SQL 119 - Consolidated Conditional Probability Analysis

## 12.2 Objective

Consolidate the principal analytical results into
a single structured result set suitable for
documentation and subsequent reporting.

## 12.3 Consolidated Results

| Analytical Metric | Reference Observations | Metric Value | Unit | Percentage Equivalent |
|---|---:|---:|---|---:|
| P(Clear Weather Given Congestion) | 6,104 | 0.288663 | Probability | 28.8663 |
| P(High Temperature Given Congestion) | 6,104 | 0.278342 | Probability | 27.8342 |
| Observed Joint Probability | 40,501 | 0.043505 | Probability | 4.3505 |
| Expected Joint Probability | 40,501 | 0.049734 | Probability | 4.9734 |
| Independence Probability Difference | 40,501 | -0.006229 | Probability Difference | -0.6229 |
| P(Congestion Given Clear Weather) | 13,365 | 0.131837 | Probability | 13.1837 |
| P(Congestion Given Cloudy Weather) | 15,042 | 0.171653 | Probability | 17.1653 |
| Congestion Odds Ratio | 28,407 | 0.732820 | Ratio | NULL |
| Relative Odds Change | 28,407 | -26.7180 | Percentage | -26.7180 |

The percentage equivalent of the independence
probability difference represents percentage points.

The NULL percentage equivalent for the congestion
odds ratio is intentional because an odds ratio
is not a probability.

## 12.4 Analytical Interpretation Register

| Analytical Metric | Interpretation |
|---|---|
| Clear Weather Conditional Probability | Clear Weather During Congestion |
| High Temperature Conditional Probability | High Temperature During Congestion |
| Observed Joint Probability | Observed Congestion and Clear Weather |
| Expected Joint Probability | Expected Under Independence |
| Independence Probability Difference | Empirically Not Independent |
| Congestion Given Clear Weather | Congestion During Clear Weather |
| Congestion Given Cloudy Weather | Congestion During Cloudy Weather |
| Congestion Odds Ratio | Lower Odds in Clear Weather |
| Relative Odds Change | Relative to Cloudy Weather |

## 12.5 Consolidated Validation

| Validation Area | Status |
|---|---|
| Conditional Probability Reconciliation | PASS |
| Joint Probability Reconciliation | PASS |
| Independence Assessment Reconciliation | PASS |
| Weather-Specific Congestion Probability Reconciliation | PASS |
| Odds Ratio Reconciliation | PASS |
| Relative Odds Change Reconciliation | PASS |
| Metric-Level Validation | PASS |

All nine consolidated result rows returned PASS.

The consolidated analytical results reconcile with
the previously validated SQL 113-117 results at
the reported numerical precision.

---

# 13. Reproducibility and SQL Execution Register

## 13.1 SQL Consolidation

The analytical SQL queries have been consolidated
into the following version-controlled SQL script:

    part1_data_analytics/sql/
    12_conditional_probability_analysis.sql

The consolidated SQL script contains SQL 112-119
in their validated execution sequence.

All eight SQL queries have been successfully
re-executed against the reconstructed reproducibility
test database.

## 13.2 SQL Execution Register

| SQL Reference | Analytical Procedure | Rows | Columns | Output Values | Primary Validation |
|---|---|---:|---:|---:|---|
| SQL 112 | Dataset Readiness | 1 | 15 | 15 | PASS |
| SQL 113 | Clear Weather Conditional Probability | 1 | 10 | 10 | PASS |
| SQL 114 | High Temperature Conditional Probability | 1 | 10 | 10 | PASS |
| SQL 115 | Statistical Independence Assessment | 1 | 13 | 13 | PASS |
| SQL 116 | Clear versus Cloudy Contingency Table | 1 | 12 | 12 | PASS |
| SQL 117 | Odds Ratio of Congestion | 1 | 13 | 13 | PASS |
| SQL 118 | Conditional Probability Sensitivity Analysis | 6 | 19 | 114 | PASS |
| SQL 119 | Consolidated Conditional Probability Analysis | 9 | 7 | 63 | PASS |
| Total | 8 SQL Queries | 21 | - | 250 | PASS |

The output value count includes the intentional NULL
returned by SQL 119.

## 13.3 Execution Characteristics

All eight analytical SQL queries are read-only.

The queries do not:

- Create permanent database tables.
- Modify existing database records.
- Delete existing database records.
- Perform additional missing value imputation.
- Alter the established analytical dataset.

Each query can be executed independently against the
validated traffic_volume_hourly source table.

## 13.4 Primary Analytical Environment

| Environment Attribute | Details |
|---|---|
| Database | traffic.db |
| Source Table | traffic_volume_hourly |
| Expected Hourly Observations | 40,575 |
| SQL Workspace | 12_conditional_probability_analysis.sqbpro |
| Analytical Tool | DB Browser for SQLite |
| SQL Queries Executed | 8 |
| Analytical Result Rows | 21 |
| Analytical Output Values | 250 |
| Primary Analytical Validation | PASS |

## 13.5 Reproducibility Verification Results

The consolidated SQL script was re-executed against
the reconstructed reproducibility test database.

| Environment Attribute | Details |
|---|---|
| Database | traffic_reproducibility_test.db |
| Source Table | traffic_volume_hourly |
| Expected Hourly Observations | 40,575 |
| SQL Workspace | 12_conditional_probability_analysis_reproducibility.sqbpro |
| Verification Date | 4 December 2026 |
| SQL Queries Reproduced | 8 of 8 |
| Analytical Result Rows Reproduced | 21 of 21 |
| Analytical Output Values Matched | 250 of 250 |
| Output Reconciliation Rate | 100.00% |
| Database Identity Verification | PASS |
| Database Integrity Check | PASS |
| Verification Status | Completed |

All eight SQL queries executed successfully.

All 21 analytical result rows and 250 output values
matched the primary analytical results at the
reported numerical precision.

All textual classifications, validation statuses
and the intentional NULL output were reproduced.

The active database identity was confirmed using:

    PRAGMA database_list;

Database integrity was confirmed using:

    PRAGMA quick_check;

The database integrity check returned:

    ok

No additional data cleaning, data modification
or missing value imputation was required.

The verification establishes reproducibility of
the reported analytical outputs.

It does not independently establish record-level
database equivalence or validation using a separate
statistical calculation engine.

## 13.6 Reproducibility Verification Register

| SQL Reference | Expected Rows | Expected Values | Matched Values | Verification Status |
|---|---:|---:|---:|---|
| SQL 112 | 1 | 15 | 15 | PASS |
| SQL 113 | 1 | 10 | 10 | PASS |
| SQL 114 | 1 | 10 | 10 | PASS |
| SQL 115 | 1 | 13 | 13 | PASS |
| SQL 116 | 1 | 12 | 12 | PASS |
| SQL 117 | 1 | 13 | 13 | PASS |
| SQL 118 | 6 | 114 | 114 | PASS |
| SQL 119 | 9 | 63 | 63 | PASS |
| Total | 21 | 250 | 250 | PASS |

All eight SQL queries were successfully reproduced.

All 250 output values matched the primary analytical
results at the reported precision.

Reproducibility Verification Result: PASS


## 13.7 Reproducibility Acceptance Criteria

The following reproducibility acceptance criteria
have been satisfied:

- All eight SQL queries executed successfully.
- All 21 expected result rows were reproduced.
- All 250 expected output values reconciled.
- All applicable validation statuses returned PASS.
- All textual analytical classifications reconciled.
- The intentional NULL output was reproduced.
- The active database identity was confirmed.
- The database integrity check returned ok.

Numerical reconciliation was performed at the
reported analytical precision.

The successful verification establishes
reproducibility of the reported SQL analytical
outputs.

It does not independently establish record-level
database equivalence or verification using a
separate statistical calculation engine.

Overall Reproducibility Verification: PASS


## 13.8 Current Verification Status

    Primary Analytical Validation: PASS

    SQL Consolidation: Completed

    Reproducibility Verification: PASS

    Database Identity Verification: PASS

    Database Integrity Verification: PASS

    Git Publication: Ready for Publication

---

# 14. Limitations and Assumptions

## 14.1 Observational Dataset

The source dataset contains observational traffic
and weather measurements.

The analytical findings represent observed statistical
relationships rather than controlled experimental
results.

## 14.2 Temporal Completeness

The source dataset contains missing hourly timestamps
identified during the earlier data quality assessment.

The observed hourly population represents approximately
77.21% of the expected hourly timeline between the
earliest and latest recorded timestamps.

The probability estimates may therefore be influenced
by incomplete temporal coverage.

Missing timestamps were not imputed.

## 14.3 Missing Weather and Temperature Attributes

Weather-dependent and temperature-dependent analyses
exclude observations with missing relevant attributes.

The resulting probability estimates are conditional
on attribute availability.

Missing observations may not be randomly distributed.

Consequently, complete-case analysis does not eliminate
the possibility of selection bias.

## 14.4 Weather Classification

The primary analysis uses strict Clear and Clouds
weather classifications.

Mixed weather conditions are treated differently
according to the analytical objective.

The inclusive classification sensitivity scenario
assesses an alternative classification methodology.

Other potential weather classification approaches
were not exhaustively evaluated.

## 14.5 Congestion Threshold

Congestion is defined using the assignment-specified
threshold of more than 5,500 vehicles per hour.

Alternative congestion thresholds were not evaluated.

The resulting probabilities and odds ratios may
change under different congestion definitions.

## 14.6 High Temperature Threshold

High temperature is defined using the assignment-
specified threshold of more than 292 Kelvin.

Alternative temperature thresholds were not evaluated.

## 14.7 Previously Imputed Temperature Values

The primary analysis retains ten previously imputed
temperature observations.

Sensitivity analysis evaluates the effect of excluding
these observations.

The imputed temperature values remain estimates rather
than independently observed measurements.

## 14.8 Anomaly Flags

The primary analysis retains eligible observations
containing previously established anomaly flags.

Sensitivity analysis demonstrates stability under
the tested exclusion scenarios.

However, stability does not establish that all
flagged or unflagged observations are accurate.

## 14.9 Statistical Independence

The independence assessment evaluates exact empirical
probability equality within the observed dataset.

It does not establish statistical significance in
a wider population.

No formal hypothesis testing or confidence interval
estimation was performed.

## 14.10 Temporal Dependence

Consecutive hourly traffic and weather observations
may exhibit temporal dependence.

The analysis does not assume that every hourly
observation represents an independently sampled
experimental observation.

Temporal dependence was not explicitly modelled.

## 14.11 Confounding Factors

Potential confounding factors include:

- Hour of day.
- Day of week.
- Month and season.
- Public holidays.
- Commuting patterns.
- Temperature.
- Precipitation.
- Road incidents.
- Road maintenance.
- Special events.

The calculated odds ratio is unadjusted for these
potential confounding factors.

## 14.12 Association and Causation

The observed relationships between weather conditions
and congestion do not establish causal effects.

Clear weather may coincide with other conditions
associated with lower congestion.

Similarly, high temperatures may coincide with
seasonal or time-of-day traffic patterns.

Additional multivariable analysis would be required
to investigate these relationships while accounting
for relevant confounding factors.

## 14.13 Generalisability

The source dataset represents traffic observations
from the studied interstate highway location.

The reported probability estimates and odds ratios
should not automatically be generalised to other
roads, geographical locations or observation periods.

## 14.14 Numerical Precision

Probability calculations and odds ratios are rounded
for reporting purposes.

Supplementary differences derived from displayed
values may differ slightly from calculations based
on unrounded intermediate values.

---

# 15. Analytical Conclusion

## 15.1 Conditional Probability Findings

The probability of clear weather given congestion
was calculated as 0.288663, corresponding to 28.8663%.

The probability of high temperature given congestion
was calculated as 0.278342, corresponding to 27.8342%.

Clear weather was proportionally less prevalent
during congestion than across the overall eligible
weather population.

High-temperature conditions were slightly more
prevalent during congestion than across the overall
eligible temperature population.

## 15.2 Independence Assessment Findings

The observed joint probability of congestion and
clear weather was 0.043505.

The expected joint probability under independence
was 0.049734.

The difference was -0.006229, corresponding to
-0.6229 percentage points.

Clear weather and congestion were therefore not
empirically independent within the observed dataset.

The negative probability difference indicates a
negative empirical association.

## 15.3 Odds Ratio Findings

The congestion odds ratio for clear weather relative
to cloudy weather was 0.732820.

The odds of congestion during clear weather were
approximately 26.72% lower than during cloudy weather.

The observed probability of congestion during clear
weather was 13.1837%, compared with 17.1653% during
cloudy weather.

These results indicate an observed association
between weather classification and congestion.

## 15.4 Sensitivity Analysis Findings

The supplementary sensitivity analysis demonstrated
that the primary analytical conclusions remained
consistent across all six tested scenarios.

The congestion odds ratios ranged from 0.732713
to 0.733870.

All scenarios retained a negative empirical
association between clear weather and congestion.

The conditional probability estimates exhibited
minimal variation under the tested exclusions.

The established primary analytical methodology
was therefore retained.

## 15.5 Overall Analytical Interpretation

The probability analysis suggests that weather
conditions are associated with traffic congestion.

Clear weather and congestion occur together less
frequently than expected under empirical independence,
and congestion odds are lower during clear weather
than during cloudy weather.

High-temperature conditions are slightly more
prevalent during congested observations than across
the overall eligible temperature population.

These relationships may provide useful descriptive
insights for subsequent traffic analytics and
machine learning activities.

However, the findings do not establish that weather
conditions directly cause changes in traffic
congestion.

Potential confounding factors, incomplete temporal
coverage, missing weather attributes and temporal
dependence must be considered when interpreting
the results.

## 15.6 Assignment Requirements Conclusion

All mandatory analytical requirements specified
under Task 3.2 have been addressed.

The analytical results have been validated against
the primary database.

All eight analytical SQL queries have been
successfully reproduced against the reconstructed
reproducibility test database.

All 21 analytical result rows and 250 output values
matched at the reported precision.

SQL consolidation and reproducibility verification
have been completed.

The analytical deliverables are ready for
version-control publication.
---

# 16. Task Completion Status


## 16.1 Implementation Milestone Register

| Milestone | Status |
|---|---|
| Analysis Objectives and Methodology | Completed |
| Conditional Probability Dataset Readiness | Completed |
| Probability of Clear Weather Given Congestion | Completed |
| Probability of High Temperature Given Congestion | Completed |
| Statistical Independence Assessment | Completed |
| Clear versus Cloudy Contingency Table | Completed |
| Odds Ratio Calculation and Interpretation | Completed |
| Sensitivity Analysis | Completed |
| Consolidated Results and Interpretation | Completed |
| Markdown Documentation | Completed |
| SQL Consolidation and Reproducibility Verification | Completed |
| Git Version Control and Publication | Ready for Publication |



## 16.2 Analytical Deliverables

| Deliverable | Status |
|---|---|
| Conditional Probability Analytical Results | Completed |
| Statistical Independence Assessment | Completed |
| Contingency Table | Completed |
| Odds Ratio Analysis | Completed |
| Sensitivity Analysis | Completed |
| Consolidated Analytical Results | Completed |
| Markdown Documentation | Completed |
| Consolidated SQL Script | Completed |
| Reproducibility Verification | Completed |
| Git Publication | Ready for Publication |


## 16.3 Document Status

    Analytical Results Validated

    Markdown Documentation Completed

    SQL Consolidation Completed

    Reproducibility Verification Completed

    Database Identity Verification Passed

    Database Integrity Verification Passed

    Git Publication Ready

---

End of Document