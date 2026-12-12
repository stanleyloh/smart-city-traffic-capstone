
# Responsible AI, Model Monitoring and Sustainability

## 1. Purpose and Intended Use

The Smart City Traffic Intelligence platform is an educational
decision-support prototype for historical traffic analysis,
traffic-volume prediction, congestion classification and
departure-time recommendation.

The system is based on a single highway corridor and historical
observations from 2012 to 2018. It is not validated for present-day
traffic conditions, emergency response, autonomous driving or
safety-critical traffic management.

## 2. Responsible AI Framework

The project adopts principles informed by the NIST AI Risk
Management Framework (AI RMF 1.0), organised around governance,
context identification, measurement and risk management.

This project does not claim formal certification or full
compliance with the framework.

## 3. Transparency and Explainability

The project implements:

- SHAP global feature-attribution analysis.
- LIME local prediction explanations.
- Documented model-selection criteria.
- Chronological training, validation and independent test sets.
- MLflow experiment tracking.
- Transparent recommendation weights.
- Documented API response schemas and model limitations.

SHAP attribution is not evidence of causation. LIME explanations
are approximate local surrogate explanations and must be
interpreted in accordance with their measured fidelity.

## 4. Fairness and Inclusivity

Contextual model performance is evaluated across:

- Weekday and weekend traffic.
- Different periods of the day.
- Adverse or low-visibility weather proxies.
- Other weather conditions and missing-weather observations.

These evaluations identify operational performance differences.
They do not constitute demographic fairness assessment.

The source dataset does not contain protected demographic
attributes, socioeconomic information, individual travel
preferences or accessibility requirements.

Users with inflexible work schedules may have less ability to
act on recommended departure times. The recommendation system
should therefore be treated as optional decision support rather
than a prescriptive travel instruction.

## 5. Accident-Risk Proxy

The accident-risk classification target is derived from traffic
congestion and weather-related indicators.

The dataset does not contain observed accident outcomes.

Consequently, the model must not be described as predicting
actual accident probability, personal safety or accident
prevention. Model probabilities reflect classification of
the constructed proxy target.

## 6. Historical Model Monitoring

Feature distribution changes are assessed using Population
Stability Index (PSI), comparing training observations with
the independent historical test partition.

Project-defined review thresholds are:

- PSI below 0.10: Stable.
- PSI from 0.10 to below 0.25: Moderate drift.
- PSI at or above 0.25: Significant drift.

These thresholds are monitoring heuristics. Seasonal variation,
missing observations and changes in traffic composition may
influence the measured distributions.

Monthly and contextual performance monitoring also measures
regression errors, classification performance and positive-class
recall, subject to minimum sample-support requirements.

Monitoring findings are available in:

- monitoring_feature_drift.csv
- monitoring_monthly_performance.csv
- monitoring_subgroup_performance.csv
- monitoring_metadata.json

## 7. Operational Monitoring

The FastAPI prototype captures structured request logs containing:

- UTC timestamp.
- Request method and endpoint.
- HTTP response status.
- Request processing duration.
- Validation or local-service environment designation.

Raw request payloads and prediction results are not stored in
these operational request logs.

HTTP 5xx errors and sustained latency above the project-defined
threshold require investigation. HTTP 4xx responses generated
by intentional validation tests are not evidence of service
failure.

The current deployment is a local prototype. It does not
implement an externally exposed production service or
continuous live model-drift detection.

## 8. Proposed Monitoring and Escalation Schedule

| Frequency | Activity | Proposed action |
|---|---|---|
| Continuous, when service runs | API request logging | Capture errors and latency |
| Daily, if deployed | Operational review | Investigate service failures |
| Weekly, when new data is available | Feature drift review | Assess distribution changes |
| Monthly, when outcomes become available | Model performance review | Assess degradation and subgroup differences |
| Upon significant change | Model governance review | Validate, approve or reject retraining |

This is a proposed operational schedule. Automated scheduling
and production alert delivery are outside the current prototype.

## 9. Human Oversight and Change Management

Monitoring alerts must be investigated by a responsible human
reviewer before model changes are made.

Where retraining is warranted:

1. Confirm data quality and investigate distribution changes.
2. Validate the proposed training dataset.
3. Refit preprocessing using training data only.
4. Evaluate candidate models chronologically.
5. Review performance, contextual differences and limitations.
6. Record experiment evidence in MLflow.
7. Obtain approval before deploying a replacement model.
8. Maintain a rollback option.

Automatic model replacement based only on drift thresholds is
not supported.

## 10. Privacy and Security

The project uses publicly available historical traffic and
weather observations rather than individual travel records.

The API is configured for local execution on the loopback
interface. Generated model binaries, runtime logs and the
MLflow database are excluded from the public Git repository.

A production implementation would require additional controls,
including authentication, authorisation, encrypted transport,
rate limiting, secure artifact storage, dependency management,
log-retention controls and infrastructure security monitoring.

Model artifacts should only be loaded from trusted sources.

## 11. Sustainability

The selected deployment supports CPU-based inference.

Resource-conscious design decisions include:

- Loading trained models once per API process.
- Reusing fitted preprocessing.
- Batch evaluation of departure-time candidates.
- Early stopping during deep learning training.
- Retaining experiment evidence rather than unnecessarily
  retraining completed models.
- Reviewing model performance before authorising retraining.

Model artifact sizes and local inference latency are recorded
as technical resource indicators.

Actual electricity consumption, carbon emissions and fuel
savings have not been measured. The project does not claim
quantified environmental benefits.

## 12. Reference

National Institute of Standards and Technology (2023).
Artificial Intelligence Risk Management Framework (AI RMF 1.0).
NIST AI 100-1.

https://doi.org/10.6028/NIST.AI.100-1
