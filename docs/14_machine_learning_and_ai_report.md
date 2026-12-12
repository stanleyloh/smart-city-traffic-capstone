# Smart City Traffic Intelligence Capstone
## Part 3 — Machine Learning, Artificial Intelligence and Deployment

**Author:** Stanley Loh

**Programme:** NUS School of Computing — AI, Machine Learning and Data Science

## 1. Executive Summary

This capstone implements an integrated traffic intelligence platform
covering data analytics, Python programming, machine learning,
deep learning, explainable AI, recommendation systems, model
deployment and responsible AI governance.

The project uses the Metro Interstate Traffic Volume dataset,
representing hourly westbound traffic on Interstate 94 between
Minneapolis and Saint Paul, Minnesota, from 2012 to 2018.

The platform transforms historical traffic and weather observations
into analytical insights, predictive models and a locally deployed
decision-support prototype.

Key achievements include:

- Consolidation of 48,204 source records into 40,575 observed hours.
- Successful SQLite and Python reconciliation.
- Development of 31 leakage-controlled machine learning predictors.
- Traffic-volume regression achieving an independent test R-squared
  of approximately 0.9655.
- Multiclass congestion classification achieving 89.09% test accuracy.
- Binary accident-risk proxy classification achieving 98.19% test
  accuracy.
- K-Means clustering and Apriori association rule discovery.
- PyTorch deep learning and explainable AI using SHAP and LIME.
- Centralised experiment tracking containing 20 MLflow runs.
- Intelligent departure-time recommendations.
- FastAPI deployment with automated integration validation.
- Historical data-drift, contextual performance and operational
  monitoring.
- Final cross-stage technical validation: 13 of 13 checks passed.

The accident-risk target is a constructed proxy rather than an
observed accident outcome. The system is an educational prototype
and is not validated for present-day or safety-critical decisions.

## 2. Project Integration

| Part | Scope |
|---|---|
| Part 1 | SQLite analysis, descriptive statistics, correlation, probability and interactive Power BI reporting |
| Part 2 | Automated Python data processing, validation, feature engineering, visualisation and CLI |
| Part 3 | Machine learning, deep learning, explainability, recommendations, deployment and monitoring |

The Python analytics pipeline provides the processed dataset used
by the machine learning workflow.

All model preprocessing is fitted exclusively on the training
partition, independently of the descriptive full-dataset
transformations performed during Part 2.

Relevant supporting documentation includes:

- [Data Analytics Insights Report](09_data_analytics_insights_report.md)
- [Power BI dashboard documentation](08_powerbi_dashboard.md)
- [SQLite–Python reconciliation](10_sqlite_python_reconciliation.csv)
- [Python analytics report](11_python_analytics_report.md)
- [Sample pipeline execution log](12_sample_pipeline.log)
- [Responsible AI and monitoring framework](13_responsible_ai_and_monitoring.md)

## 3. Data Quality and Exploratory Analysis

| Measure | Result |
|---|---:|
| Original observations | 48,204 |
| Consolidated hourly observations | 40,575 |
| Original variables | 9 |
| Python analytical dataset columns | 58 |
| ML predictors | 31 |
| Total observed traffic volume | 133,518,143 |
| Average hourly traffic volume | 3,290.65 |
| Median hourly traffic volume | 3,427 |
| Maximum hourly traffic volume | 7,280 |

The reconciliation process compared 16 common SQLite and Python
columns over 40,575 observations, accepting all 649,200 comparisons.
Of these, 165 numerical comparisons required floating-point tolerance.

Descriptive analysis identified recurring morning and afternoon
weekday traffic peaks, flatter weekend traffic patterns and a weak
positive relationship between temperature and traffic volume
(Pearson correlation approximately 0.1394).

Missing hourly observations and retained data anomalies are
documented limitations rather than treated as confirmed traffic
incidents. Only 40,575 of 52,551 expected hours were observed
(77.21% coverage); 11,976 missing hours were not generated or
treated as zero.

### 3.1 Part 1: Statistical, probability and dashboard findings

Observed yearly traffic totals fell in 2014–2015 and recovered
in 2016–2017. The 2017 observed total was 17.53% greater than
2016, while mean hourly volume increased by 5.73%. Uneven
temporal coverage, especially in 2015, limits interpretation of
annual totals. New Year's Day and Labor Day temperature comparisons
did not establish a consistent causal relationship with traffic.

Population standard deviation was 1,984.75 vehicles/hour,
with population variance of 3,939,226.41 and an observed range
of 0–7,280 vehicles/hour. Under the Part 1 fixed congestion
definition (traffic volume greater than 5,500 vehicles/hour),
congestion occurred during 6,107 observed hours (15.05%).
Within eligible records, Clear weather had a probability of
33.00%, the joint probability of Clear weather and congestion
was 4.35%, and the conditional probability of Clear weather
given congestion was 28.87%. The conditional probability of
temperature above 292 K given congestion was 27.83%.
The observed joint probability was below the 4.97% expected
under independence. The Clear-versus-Clouds congestion odds
ratio was 0.733. These results indicate historical association,
not a causal effect of weather.

The interactive Power BI dashboard includes daily and hourly
traffic patterns, weather comparisons, a temperature scatter
plot, KPI cards and slicers. Its 2017 hourly profile peaks at
16:00 (approximately 5,834 vehicles/hour), while 03:00 has the
lowest average (386 vehicles/hour). Rare weather observations
are interpreted cautiously because of low sample sizes.

The fixed Part 1 threshold is distinct from the training-set
quartile-based congestion classes used for Part 3.

### 3.2 Part 2: Reproducible analytics pipeline

The Python pipeline performs schema validation, removes 17
exact duplicates, consolidates repeated hourly records, flags
anomalies and imputes ten documented temperature gaps. It
expands the processed dataset from 16 to 58 columns and
generates five analytical visualisations. The pipeline passed
139 automated validation checks; the CLI passed 35 recorded
functional, analytical and input-handling checks.

The CLI supports overall statistics, hourly patterns, weather
analysis, congestion distributions and daily coverage. Structured
logging, exception handling, isolated environments and incremental
Git commits support reproducibility. Detailed methodology,
statistics, probability tables, dashboard analysis and pipeline
evidence are maintained in the linked Part 1 and Part 2 reports.

## 4. Machine Learning Methodology

### 4.1 Chronological Dataset Partitioning

| Partition | Observations | Period |
|---|---:|---|
| Training | 28,402 | 2012-10-02 09:00 – 2017-05-10 04:00 |
| Validation | 6,086 | 2017-05-10 05:00 – 2018-01-19 14:00 |
| Testing | 6,087 | 2018-01-19 15:00 – 2018-09-30 23:00 |

The chronological partition preserves temporal ordering and
reduces the risk of future information leaking into model training.

### 4.2 Feature Engineering

The selected predictors include:

- Calendar and temporal variables, including weekend and holiday flags.
- Cyclical hour, weekday and month encodings.
- Temperature, precipitation and cloud coverage.
- Multi-label weather indicators.
- Derived adverse-weather and low-visibility proxies.

Numerical preprocessing uses training-fitted median imputation
and standardisation. Weather indicators use training-fitted
most-frequent imputation.

Traffic-derived descriptive labels and target variables are
excluded from the supervised model predictor set. The descriptive
temperature imputations that used neighbouring observations
were reverted before machine learning preprocessing to avoid
future information leakage. The feature preprocessor and
congestion thresholds were fitted on training observations only.
Validation data supported algorithm selection and early stopping;
the independent test data was reserved for evaluation.

### 4.3 Classification Targets

Congestion classifications are derived from training traffic-volume
quartiles:

| Threshold | Vehicles per hour |
|---|---:|
| First quartile | 1,211 |
| Median | 3,364 |
| Third quartile | 4,943 |

The resulting classes are Low (up to 1,211), Moderate
(above 1,211 to 3,364), High (above 3,364 to 4,943) and
Severe (above 4,943), in vehicles per hour. These are historical
volume categories, not externally validated road-capacity standards.

The elevated accident-risk proxy combines high or severe congestion
with adverse-weather or low-visibility indicators. This target is
not derived from observed accident outcomes.

## 5. Traffic Volume Regression

Three classical regression approaches were evaluated:

- Dummy Regressor.
- Linear Regression.
- Random Forest Regressor.

| Model | Validation MAE (vehicles/hour) | Validation RMSE (vehicles/hour) | Validation R-squared |
|---|---:|---:|---:|
| Dummy Regressor | 1,721.74 | 1,968.07 | -0.0024 |
| Linear Regression | 798.12 | 1,021.51 | 0.7300 |
| Random Forest | 241.94 | 391.58 | 0.9603 |

The Random Forest achieved approximately 80.10% lower validation
RMSE than the dummy baseline.

Its independent test performance was:

| Metric | Result |
|---|---:|
| MAE | 218.02 |
| RMSE | 367.70 |
| R-squared | 0.9655 |

The Random Forest used 100 trees, maximum depth 16, and
minimum leaf size 5. The substantial validation improvements
over the mean baseline and linear regression support the use
of nonlinear modelling for traffic demand. Only the selected
model was evaluated on the independent test partition at this
stage; the complete model metrics and settings are recorded in
[regression_metrics.csv](../part3_machine_learning/reports/regression_metrics.csv)
and [regression_metadata.json](../part3_machine_learning/reports/regression_metadata.json).

![Regression model comparison](../part3_machine_learning/figures/01_regression_model_comparison.png)

## 6. Classification

### 6.1 Traffic Congestion

The evaluated models include Dummy Classification, Logistic
Regression and Random Forest Classification.

Random Forest was selected based on validation macro F1,
which weights each congestion class equally.

| Candidate model | Validation accuracy | Validation macro F1 |
|---|---:|---:|
| Dummy Classifier | 23.55% | 0.0953 |
| Logistic Regression | 76.08% | 0.7567 |
| Random Forest | 88.32% | 0.8847 |

| Independent test metric | Result |
|---|---:|
| Accuracy | 89.09% |
| Macro precision | 0.8918 |
| Macro recall | 0.8929 |
| Macro F1 | 0.8921 |
| Severe congestion recall | 91.38% |

![Congestion confusion matrix](../part3_machine_learning/figures/07_congestion_confusion_matrix.png)

### 6.2 Accident-Risk Proxy

The Dummy Classifier, Logistic Regression and Random Forest
were evaluated for binary proxy-risk classification. Selection
used elevated-risk (positive-class) validation F1, rather than
accuracy alone, to account for class imbalance.

| Candidate model | Validation accuracy | Validation positive F1 | Validation ROC-AUC |
|---|---:|---:|---:|
| Dummy Classifier | 85.06% | 0.0000 | 0.5000 |
| Logistic Regression | 97.17% | 0.9120 | 0.9960 |
| Random Forest | 98.69% | 0.9567 | 0.9986 |

The dummy baseline's high accuracy but zero positive-class F1
illustrates why accuracy alone is inadequate. The selected
Random Forest used balanced class weights. Precision, recall,
F1 and other candidate metrics are preserved in
[classification_metrics.csv](../part3_machine_learning/reports/classification_metrics.csv).
Model settings are recorded in
[classification_metadata.json](../part3_machine_learning/reports/classification_metadata.json).


| Independent test metric | Result |
|---|---:|
| Accuracy | 98.19% |
| Elevated proxy-risk precision | 90.63% |
| Elevated proxy-risk recall | 99.20% |
| Elevated proxy-risk F1 | 0.9472 |
| ROC-AUC | 0.9979 |
| Average precision | 0.9878 |

These metrics demonstrate classification performance against the
constructed proxy target only. They do not establish real-world
accident prediction accuracy.

![Risk-proxy confusion matrix](../part3_machine_learning/figures/08_accident_risk_confusion_matrix.png)

The independent test set contained 994 elevated-proxy and 5,093
lower-proxy observations. The classifier identified 986 of 994
elevated-proxy observations, missing eight and incorrectly
flagging 102 lower-proxy observations. The ROC and precision–recall
curves complement the decision-threshold metrics.

![Risk-proxy ROC and precision–recall curves](../part3_machine_learning/figures/09_accident_risk_roc_pr_curves.png)

## 7. Unsupervised Learning

### 7.1 K-Means Clustering

Candidate cluster counts from two to eight were assessed using
inertia and silhouette analysis.

Three clusters were selected by the highest sampled training
silhouette score. Clustering used observed traffic volume,
cyclical hour indicators, weekend status, temperature and
cloud coverage after training-fitted imputation and scaling.
Because actual traffic volume is an input, this is descriptive
clustering, not a prospective prediction model.

| Cluster | Historical profile | Training hours | Mean traffic (vehicles/hour) |
|---|---|---:|---:|
| Cluster 0 | Weekend traffic | 8,104 | 2,584.80 |
| Cluster 1 | Higher-volume weekday traffic | 10,841 | 5,251.43 |
| Cluster 2 | Lower-volume weekday traffic | 9,457 | 1,569.55 |

The selected configuration achieved a training silhouette score
of approximately 0.259 and a test score of approximately 0.256.

These scores indicate limited cluster separation. The clusters
are descriptive traffic profiles rather than sharply separated
or externally validated traffic categories.

![Historical cluster profiles](../part3_machine_learning/figures/12_clustering_traffic_profiles.png)

### 7.2 Association Rule Mining

Apriori association rule mining produced:

- 267 frequent itemsets.
- 18 selected congestion-related association rules.

The training selection thresholds were support of at least 2%,
confidence of at least 60% and lift of at least 1.2.

Rules were selected on training data after discretising
time periods, weekday type, holiday and weather conditions.
All 18 selected rules continued to meet the original thresholds
on validation and independent test data. The three highest-lift
training rules were:

| Rule | Training support | Training confidence | Training lift | Test confidence | Test lift |
|---|---:|---:|---:|---:|---:|
| Weekend and overnight → Low | 6.44% | 89.36% | 3.57 | 87.39% | 3.64 |
| Overnight and Clear weather → Low | 7.69% | 85.81% | 3.43 | 85.09% | 3.55 |
| Overnight → Low | 21.49% | 85.28% | 3.41 | 84.65% | 3.53 |

For example, 89.36% of training observations satisfying the
weekend-overnight conditions had Low congestion, approximately
3.57 times the overall training prevalence of Low congestion.
The rules indicate that overnight periods were consistently
associated with lower traffic, supporting departure-time guidance.
They do not establish causation or prove that changing weather
would change congestion.

![Top association rules by lift](../part3_machine_learning/figures/13_association_rule_metrics.png)

## 8. Deep Learning

A PyTorch feedforward neural network was implemented using the
following architecture:

31 inputs → 128 → 64 → 32 → 1 output

The network employed ReLU activations, dropout, Adam optimisation
and early stopping.

The 14,465-parameter model used dropout of 0.1, learning
rate 0.001, weight decay 0.0001 and batches of 256. Training
stopped at epoch 39 (patience 12), restoring the checkpoint
from the minimum-validation-RMSE epoch, 27. Training took
approximately 14.45 seconds in the recorded CPU environment.

| Metric | Random Forest | Deep Neural Network |
|---|---:|---:|
| Validation RMSE | 391.58 | 388.64 |
| Test MAE | 218.02 | 224.40 |
| Test RMSE | 367.70 | 367.81 |
| Test R-squared | 0.9655 | 0.9655 |

The DNN was preferred for the final regression deployment because
of its slightly lower validation RMSE.

The independent test results show that both models achieve
comparable predictive performance. The DNN is not claimed to
be universally superior to Random Forest.

The deployed DNN checkpoint occupies approximately 62 KB.

![DNN learning curves](../part3_machine_learning/figures/15_dnn_training_validation_loss.png)

![Random Forest and DNN comparison](../part3_machine_learning/figures/18_dnn_random_forest_comparison.png)

## 9. Explainable AI

SHAP was implemented for the DNN and three selected Random Forest
models. Global importance was assessed using 128 independent
test observations.

The dominant feature across all four explained model outputs
was the cyclical hour cosine feature.

Weather-related predictors were particularly influential in
accident-risk proxy classification. Adverse-weather and visibility
features partly reflect the construction of the proxy label;
their importance does not validate actual accident risk.
Tree SHAP additivity was verified numerically, while the
gradient-based DNN attributions are approximate.

LIME provided local explanations for one common independent
test observation (19 January 2018, 15:00). The actual volume was
5,810 vehicles/hour and the DNN predicted approximately 5,762;
the selected classifiers correctly predicted Severe congestion
and Lower Proxy Risk for this example.

| Model | Local surrogate R-squared |
|---|---:|
| Deep Neural Network | 0.7359 |
| Congestion classifier | 0.4156 |
| Accident-risk proxy classifier | 0.4181 |

The lower classification surrogate fidelity limits the strength
of local interpretations.

SHAP values represent model attribution rather than causation.
LIME coefficients represent approximate local relationships and
may be affected by unrealistic synthetic feature perturbations.

![SHAP global feature importance](../part3_machine_learning/figures/19_shap_global_feature_importance.png)

## 10. Experiment Tracking

MLflow was selected as the advanced AI technique because it
connects model-development evidence to MLOps and supports
auditable comparison of experiments. It was implemented using
a local SQLite backend and filesystem artifact storage.

Twenty completed experiment runs were registered across:

- Data preparation.
- Classical regression.
- Classification.
- K-Means clustering.
- Apriori association rule mining.
- Deep learning.
- Explainable AI.

The runs retrospectively register existing experiment results,
parameters and artifacts. They are not presented as live MLflow
training executions.

SHA-256 fingerprints support prevention of duplicate imports.
The tracking process provides a central record of parameters,
metrics and analytical artifacts so that candidate experiments
and selected configurations can be reviewed without retraining.

### 10.1 Model versioning and limitations

The selected configurations and artifacts are:

| Model configuration | Local artifact | Independent test performance |
|---|---|---|
| Fitted preprocessing | `preprocessor.joblib` | 31 predictors; exact feature-parity check |
| Classical Random Forest regression | `best_regression_model.joblib` | RMSE 367.70 vehicles/hour |
| Random Forest congestion | `best_congestion_model.joblib` | Accuracy 89.09%; macro F1 0.8921 |
| Balanced Random Forest risk proxy | `best_accident_risk_model.joblib` | Accuracy 98.19%; positive F1 0.9472 |
| PyTorch DNN, epoch 27 | `best_dnn_model.pt` | RMSE 367.81 vehicles/hour |
| K-Means, K=3 | `traffic_clustering_model.joblib` | Silhouette 0.256 |

Source code is versioned in Git; the MLflow run identifiers,
reported parameters and configuration artifacts provide
traceable experiment records. The prototype does not implement
an MLflow Model Registry promotion workflow or live retraining.

The tracking database and locally generated model artifacts are
excluded from Git and retained locally for separate submission
packaging. Version-controlled reports include the
[MLflow run index](../part3_machine_learning/reports/mlflow_run_index.csv)
and [tracking metadata](../part3_machine_learning/reports/mlflow_tracking_metadata.json).

## 11. Intelligent Recommendation System

The recommendation engine ranks candidate hourly departure
times using a weighted combination of:

| Component | Weight |
|---|---:|
| Normalised predicted traffic volume | 60% |
| Severe congestion model probability | 25% |
| Elevated risk-proxy model probability | 15% |

The weights are manually specified and transparent.
For predicted traffic volume v, traffic pressure is computed
as v / (v + 4,943), using the training third quartile as the
reference. The score is 100 times the weighted sum of traffic
pressure, severe-congestion model probability and elevated
proxy-risk model probability. Lower scores are preferred.

### 11.1 Illustrative recommendation

For a hypothetical rainy weekday on 18 July 2018, with
candidate departure hours from 12:00 through 20:00, the engine
ranked 20:00 first (predicted traffic 2,910 vehicles/hour,
Moderate congestion, Lower Proxy Risk; composite score 23.51).

A plain-language interpretation of this recorded output is:
“Within the supplied travel window and rainy-weather scenario,
consider departing at 20:00, which has the lowest combined
recommendation score among the evaluated hours.” This is a
historical scenario, not a recommendation of actual travel
safety or present-day traffic conditions.

Feature parity validation confirmed an exact match across 64
observations and 31 predictors, comprising 1,984 compared values.

### 11.2 Historical Replay

The recommendation engine was evaluated across 252 complete
historical departure windows between 06:00 and 20:00.

| Metric | Result |
|---|---:|
| Mean actual earliest-departure volume | 4,173.06 |
| Mean actual recommended-departure volume | 2,446.59 |
| Hindsight minimum volume | 2,422.50 |
| Reduction in mean observed volume versus earliest departure (06:00) | 41.37% |
| Days with lower actual traffic | 69.84% |
| Mean regret against hindsight minimum | 24.08 |

All traffic values are expressed in vehicles per hour.
The 41.37% is the relative difference between the overall
mean volumes, not an average of per-day percentage reductions.
The hindsight minimum is an oracle comparator, not an
available forecast. Recommended departures had lower actual
volume than the earliest hour on 176 of 252 days.

These results represent retrospective ranking using realised
historical weather conditions, not prospective travel forecasts.

The platform recommends departure times for one observed highway
corridor and does not perform geographical route optimisation.

![Historical recommendation replay](../part3_machine_learning/figures/24_recommendation_historical_replay.png)

## 12. Model Deployment

A FastAPI prototype exposes the trained models through REST
endpoints.

| Endpoint | Purpose |
|---|---|
| GET /health | Service readiness |
| GET /model-info | Model and feature documentation |
| POST /predict | Single-hour traffic and classification inference |
| POST /recommend | Ranked departure recommendations |
| GET /docs | Interactive Swagger documentation |

The API reuses the same prediction engine and fitted preprocessor
as the recommendation system.

All 18 recorded integration tests passed, covering successful
requests, invalid input handling, prediction parity and OpenAPI
schema validation. Four additional API smoke tests passed
during final capstone validation. Evidence is recorded in
[api_validation_results.csv](../part3_machine_learning/reports/api_validation_results.csv)
and [api_sample_responses.json](../part3_machine_learning/reports/api_sample_responses.json).

The median measured in-process inference request latency was
approximately 132.93 milliseconds.

The service is configured for local demonstration rather than
public production deployment. Swagger UI is available at
http://127.0.0.1:8000/docs after starting the service with the
commands in the [repository README](../README.md).

## 13. Model Monitoring and Responsible AI

### 13.1 Feature Drift

Thirty-one predictors were evaluated using Population Stability
Index (PSI), comparing the training-reference distribution
with the historical independent test distribution. The monitoring
thresholds were 0.10 for moderate drift and 0.25 for significant
drift.

| Status | Features |
|---|---:|
| Stable | 26 |
| Moderate drift | 3 |
| Significant drift | 2 |

The largest feature shift was observed for month (PSI 1.9141),
followed by month sine (PSI 0.6265).

Differences in chronological seasonal coverage are a plausible
contributor to these shifts.

### 13.2 Temporal Model Performance

The monitoring framework identified two monthly regression
performance alerts during January and April 2018, across nine
monthly periods. The illustrative RMSE review threshold was
1.25 times the overall validation RMSE (approximately 485.80
vehicles/hour).

January is a partial independent test month.

The overall independent test RMSE remained lower than the
validation RMSE, but aggregate performance does not eliminate
the need to investigate individual periods.

### 13.3 Contextual Performance Limitation

| Subgroup | Test observations | Severe congestion recall |
|---|---:|---:|
| Weekday | 4,321 | 94.68% |
| Weekend | 1,766 | 9.84% |
| Overall independent test | 6,087 | 91.38% |

The substantially lower weekend severe congestion recall is an
important operating limitation.

The model should not be assumed to provide equally reliable
congestion classification across all temporal contexts.

The finding requires investigation using additional appropriate
data and validation before any operational deployment. Across
nine contextual subgroups, one was flagged for review. Contextual
groups are not protected demographic groups; the dataset does
not support demographic fairness evaluation.
The independent test partition must not be reused for model
tuning simply to improve the reported result.

![Contextual subgroup performance](../part3_machine_learning/figures/26_monitoring_subgroup_performance.png)

### 13.4 Operational Monitoring

At the time of the monitoring evaluation, 22 API events had
been captured, including 18 validation events and four local
service events. No HTTP 5xx server errors were recorded.

The sample size is insufficient for production service reliability
or load-testing conclusions. Request logs record operational
metadata such as endpoint, response status and latency; they
do not record submitted request payloads.

The monitoring pipeline validation status was PASS, meaning the
checks executed successfully. This does not imply that the models
are operationally normal: two significant feature-drift alerts,
two monthly alerts and one subgroup alert were retained for
human review. No automatic retraining was performed.

### 13.5 Sustainability

The deployment supports CPU-based inference, with combined
deployment model and preprocessor artifacts occupying
approximately 32.98 MiB.

The system reuses trained models, supports batched inference and
avoids unnecessary retraining. CPU inference with four PyTorch
threads and loading models once per API process avoids repeated
initialisation. Although the DNN is compact and the Random Forest
achieves comparable test performance, resource use should be
benchmarked under a representative workload before choosing a
production configuration.

Electricity consumption, carbon emissions and environmental
savings have not been measured.

### 13.6 Governance and operational readiness

Before any real-world use, the mobility team should assign an
accountable model owner, investigate the retained alerts,
obtain representative contemporary data, validate the intended
use and independently assess the model on a new holdout.
Operational changes should require documented human approval,
versioned release evidence, monitoring thresholds and a rollback
procedure. Commuter-facing outputs must explicitly communicate
the limits of the historical setting and the constructed risk
label. These are proposed governance safeguards, not evidence
of production readiness.

Further governance measures are documented in:

[Responsible AI and Monitoring](13_responsible_ai_and_monitoring.md)

## 14. Key Limitations

- Historical observations are from a single highway corridor.
- The dataset does not include actual accident outcomes.
- Missing hourly observations and historical anomalies remain
  relevant data-quality considerations.
- Traffic volume is not a direct measure of travel time or speed.
- Weather scenarios are supplied by users rather than live
  weather forecasting services.
- Prediction performance differs across operational contexts.
- Demographic fairness cannot be established using this dataset.
- Deployment and operational monitoring are local prototypes.
- Models require updated representative data before present-day
  operational use.

## 15. Future Enhancements

Potential future development includes:

1. Integration of current traffic and live weather data.
2. Collection of verified accident outcomes.
3. Extension to multiple road corridors and network topology.
4. Evaluation of additional temporal forecasting architectures.
5. Targeted investigation of weekend congestion false negatives.
6. External validation of model calibration and geographic
   generalisation.
7. Secure production deployment and automated monitoring.
8. Measured computational energy consumption.

## 16. Final Technical Validation and Reproducibility

The integrated final validation compiled 29 Python source
files and passed all 13 cross-stage checks.

| Verification | Result |
|---|---|
| Python syntax and source/feature data integrity | PASS |
| SQLite–Python reconciliation | 649,200 accepted comparisons |
| Chronological partitions and predictor validity | PASS |
| Analytical figures and report inventory | 32 figures and 33 required reports verified |
| Fresh independent test inference | PASS |
| MLflow experiment tracking | 20 unique completed runs verified |
| Recommendation feature parity and historical replay | PASS |
| FastAPI evidence and new smoke tests | 18 recorded and 4 fresh tests passed |
| Model monitoring and retained alerts | PASS; alerts retained |
| Documentation, reproducibility instructions and Git hygiene | PASS |

The final check validates existing artifacts, model inference
and API smoke tests within the development environment. It
does not establish a complete retraining run or fresh-environment
reproduction.

See [final validation CSV](15_final_validation.csv) and
[final validation summary](15_final_validation.json) for the
complete 13-check record, and the [repository README](../README.md)
for the end-to-end reproduction commands. Local model artifacts
and MLflow logs must be included in the separate submission
package alongside the source repository and reports.

## 17. Conclusion

The capstone demonstrates an integrated data-to-deployment
machine learning workflow, including analytical reconciliation,
predictive modelling, unsupervised learning, deep learning,
explainability, experiment management, recommendation systems,
API deployment and model monitoring.

The project deliberately distinguishes predictive performance
from causal interpretation, constructed proxy labels from
observed outcomes, and historical prototype metrics from
production performance.

The resulting platform provides a reproducible foundation
for further smart-city traffic intelligence research and
responsible operational development.

## 18. References

UCI Machine Learning Repository (2019).
Metro Interstate Traffic Volume.
https://archive.ics.uci.edu/dataset/492/metro+interstate+traffic+volume

National Institute of Standards and Technology (2023).
Artificial Intelligence Risk Management Framework (AI RMF 1.0).
https://doi.org/10.6028/NIST.AI.100-1

Scikit-learn documentation.
https://scikit-learn.org/

PyTorch documentation.
https://pytorch.org/docs/

SHAP documentation.
https://shap.readthedocs.io/

MLflow documentation.
https://mlflow.org/docs/

FastAPI documentation.
https://fastapi.tiangolo.com/
