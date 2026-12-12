# Smart City Traffic Intelligence

## From Data Analytics to AI-Powered Mobility

![Part 1](https://img.shields.io/badge/Part%201-Completed-success)
![Part 2](https://img.shields.io/badge/Part%202-Completed-success)
![Part 3](https://img.shields.io/badge/Part%203-Completed-success)
![Part 2 Python](https://img.shields.io/badge/Part%202%20Python-3.15.2-blue)
![Part 3 Python](https://img.shields.io/badge/Part%203%20Python-3.12.10-blue)
![Final Validation](https://img.shields.io/badge/Validation-13%2F13%20PASS-success)

**Author:** Stanley Loh

**Programme:** NUS School of Computing - AI, Machine Learning and Data Science

---

## 1. Project Overview

This capstone project simulates a Smart City Mobility Analytics
Team supporting a city government in improving traffic management
and commuter mobility through data analytics, machine learning
and artificial intelligence.

The objective is to transform historical traffic and weather
data into an end-to-end, reproducible traffic intelligence
solution.

The project is divided into three parts:

1. Data Analytics using SQLite and Power BI
2. Python Data Analytics and Feature Engineering
3. Machine Learning and Artificial Intelligence

---

## 2. Project Objectives

- Analyse historical traffic patterns using SQL and statistical methods.
- Assess congestion using probability and conditional probability.
- Develop an interactive Power BI dashboard.
- Build a reproducible Python data processing pipeline.
- Engineer features for machine learning applications.
- Develop supervised, unsupervised and deep learning models.
- Apply Explainable AI (XAI) techniques.
- Develop a traffic recommendation system.
- Implement MLOps, deployment simulation and model monitoring.
- Evaluate responsible AI, governance and sustainability considerations.

---

## 3. Dataset

| Attribute | Description |
|---|---|
| Dataset | Metro Interstate Traffic Volume |
| Source | Kaggle |
| Location | Westbound Interstate 94, Minneapolis-St Paul, Minnesota, USA |
| Period | October 2012 to September 2018 |
| Original records | 48,204 |
| Original attributes | 9 |
| Validated hourly observations | 40,575 |
| Processed hourly attributes | 16 |
| Feature-engineered attributes | 58 |
| Temporal completeness | 77.21% |

The dataset includes:

- Traffic volume
- Temperature
- Rainfall and snowfall
- Cloud coverage
- Weather conditions
- Date and time
- US holiday information

The original dataset is preserved separately from processed
datasets to maintain data integrity and reproducibility.

Place the original CSV file at:

`data/raw/Metro_Interstate_Traffic_Volume.csv`

Generated datasets are excluded from version control and can
be reproduced using the documented processing workflows.

---

## 4. Part 1 - Data Analytics

**Status: Completed**

Part 1 establishes the analytical and data quality foundation
for subsequent Python and machine learning development.

### 4.1 Data Quality and SQL Processing

- Source data profiling and validation
- Exact duplicate removal
- Anomaly detection and treatment
- Holiday label correction
- Hourly record consolidation
- Temporal completeness assessment
- Missing value treatment
- Final analytical dataset validation

### 4.2 Statistical Analysis

- Descriptive statistics
- Temporal traffic patterns
- Weather-related traffic analysis
- Temperature correlation
- Traffic congestion analysis
- Probability and conditional probability

### 4.3 Power BI Dashboard

An interactive traffic intelligence dashboard was developed
to support exploratory analysis and data-driven decision-making.

The dashboard includes:

- Traffic volume indicators
- Daily and hourly traffic trends
- Weather condition comparisons
- Temperature and traffic relationships
- Interactive filtering and cross-visual interactions

Dashboard location:

[Power BI Dashboard](part1_data_analytics/powerbi/traffic_intelligence_dashboard.pbix)

### 4.4 Documentation

- [Data Analytics Insights Report](docs/09_data_analytics_insights_report.md)
- [Power BI Dashboard Documentation](docs/08_powerbi_dashboard.md)

---

## 5. Part 2 - Python Data Analytics

**Status: Completed**

Part 2 independently reproduces the SQLite data processing
methodology using Python and extends the analytical dataset
through feature engineering, automated visualisations and
an interactive command-line application.

### 5.1 Python Processing Pipeline

The modular pipeline performs:

1. Raw dataset loading
2. Schema validation
3. Initial data quality assessment
4. Source data cleaning
5. Hourly consolidation
6. Missing value assessment
7. Temperature imputation
8. Final hourly dataset validation
9. Feature engineering
10. CSV export
11. Automated visualisation generation

### 5.2 Data Processing Outcomes

| Metric | Result |
|---|---:|
| Original records | 48,204 |
| Exact duplicates removed | 17 |
| Cleaned source records | 48,187 |
| Excess records consolidated | 7,612 |
| Final hourly observations | 40,575 |
| Flagged traffic anomaly hours | 46 |
| Flagged weather source records | 78 |
| Imputed temperature observations | 10 |
| Missing historical hours | 11,976 |
| Temporal completeness | 77.21% |

Traffic anomalies are retained and flagged for transparency.

Temperature imputation is limited to documented gaps supported
by neighbouring observations. Missing historical traffic hours
are not artificially generated.

### 5.3 Feature Engineering

The hourly dataset is expanded from 16 to 58 columns through
the creation of 42 additional features.

Feature categories include:

- Calendar and temporal attributes
- Weekday and weekend indicators
- Cyclical temporal encoding
- Multi-label weather encoding
- Rainfall and snowfall indicators
- Adverse weather indicators
- Low-visibility indicators
- Min-max normalisation
- Numerical standardisation
- Fixed traffic categories
- Quartile-based congestion classification

#### Quartile-Based Congestion Classification

| Level | Traffic Volume | Observed Hours |
|---|---|---:|
| Low | Up to 1,248.5 | 10,144 |
| Moderate | Above 1,248.5 to 3,427 | 10,144 |
| High | Above 3,427 to 4,952 | 10,145 |
| Severe | Above 4,952 | 10,142 |

These congestion classifications describe the observed
traffic distribution. They are not externally validated
road-capacity or congestion engineering standards.

Training-specific transformation parameters and statistical
thresholds were fitted separately on training data during Part 3
to mitigate data leakage.

### 5.4 Automated Visualisations

Five high-resolution Matplotlib visualisations are generated
automatically by the pipeline.

#### Hourly Traffic: Weekday versus Weekend

![Hourly Traffic](part2_python/figures/01_hourly_traffic_weekday_weekend.png)

Weekday traffic demonstrates pronounced morning and evening
commuting peaks.

The highest average weekday traffic occurs at 16:00,
with approximately 6,241 vehicles per hour.

#### Traffic Volume Distribution

![Traffic Distribution](part2_python/figures/02_traffic_volume_distribution.png)

Historical traffic volume quartiles provide a descriptive
basis for congestion classification.

#### Traffic by Weather Condition

![Weather Analysis](part2_python/figures/03_average_traffic_by_weather.png)

Weather categories with fewer than 100 observed hours
are visually distinguished to highlight sample size limitations.

#### Temperature and Traffic Relationship

![Temperature Relationship](part2_python/figures/04_temperature_vs_traffic.png)

Temperature exhibits a weak positive Pearson correlation
with traffic volume (r = 0.1394).

This observational relationship does not establish causation.

#### Day-of-Week and Hourly Traffic Heatmap

![Traffic Heatmap](part2_python/figures/05_traffic_day_hour_heatmap.png)

Wednesday at 16:00 represents the highest average day-hour
combination, with approximately 6,414 vehicles per hour.

### 5.5 Interactive Command-Line Application

The command-line application provides five analytical commands.

| Command | Function |
|---|---|
| summary | Overall traffic statistics |
| hourly | Traffic analysis by hour |
| weather | Traffic analysis by weather condition |
| congestion | Quartile-based congestion distribution |
| date | Daily traffic and hourly coverage analysis |

The application supports input validation, exception handling,
case-insensitive weather searches, multiple weather selection
modes and structured logging.

### 5.6 Validation and Reconciliation

The Python pipeline passed 139 automated validation checks.

The command-line application passed 35 recorded functional,
analytical, input-handling and logging verification checks.

Independent reconciliation against the Part 1 SQLite
reference dataset produced the following results:

| Metric | Result |
|---|---:|
| Matched timestamps | 40,575 |
| Compared columns | 16 |
| Compared cells | 649,200 |
| Exact matches | 649,035 |
| Numeric tolerance matches | 165 |
| Order-only matches | 0 |
| Null mismatches | 0 |
| Value mismatches | 0 |
| Uncompared cells | 0 |
| Accepted match rate | 100% |
| Validated columns | 16/16 |

Numeric differences were accepted within an absolute
tolerance of 0.000001.

The complete pipeline was subsequently executed again,
reproducing the reconciliation results and visualisations.

### 5.7 Documentation and Validation Evidence

- [Python Analytics Report](docs/11_python_analytics_report.md)
- [SQLite-Python Reconciliation Report](docs/10_sqlite_python_reconciliation.csv)
- [Sample Pipeline Execution Log](docs/12_sample_pipeline.log)

---

## 6. Part 3 - Machine Learning and Artificial Intelligence

**Status: Completed — final technical validation passed**

Part 3 builds on the independently validated data-processing
foundation established in Parts 1 and 2. A chronological split of
28,402 training, 6,086 validation and 6,087 independent test
observations supports model selection and evaluation. All 31
predictors use training-fitted preprocessing. Congestion thresholds
are derived from the training-set traffic-volume quartiles.

### 6.1 Implementation Status

| Milestone | Status |
|---|---|
| 1. Isolated ML environment | Completed |
| 2. Machine learning data preparation | Completed |
| 3. Regression modelling | Completed |
| 4. Classification modelling | Completed |
| 5. Unsupervised learning | Completed |
| 6. Deep learning | Completed |
| 7. Explainable AI | Completed |
| 8. MLflow experiment tracking | Completed |
| 9. Recommendation system | Completed |
| 10. FastAPI deployment | Completed |
| 11. Monitoring and responsible AI | Completed |
| 12. Final documentation and validation | Completed — 13/13 checks passed |

### 6.2 Key Results

| Evaluation | Result |
|---|---:|
| Independent test observations | 6,087 |
| Selected regression model | Deep Neural Network |
| DNN test RMSE (vehicles/hour) | 367.81 |
| DNN test MAE (vehicles/hour) | 224.40 |
| Random Forest test RMSE (vehicles/hour) | 367.70 |
| DNN test R-squared | 0.9655 |
| Congestion classification accuracy | 89.09% |
| Severe congestion recall | 91.38% |
| Accident-risk proxy classification accuracy | 98.19% |
| Elevated risk-proxy recall | 99.20% |
| Elevated risk-proxy ROC-AUC | 0.9979 |
| Recommendation replay windows | 252 |
| Lower mean traffic relative to earliest departure in replay | 41.37% |
| MLflow experiment runs | 20 |
| Part 3 analytical figures | 27 |
| Recorded API integration tests | 18/18 passed |
| Final cross-stage validation | 13/13 passed |

The DNN was selected using validation-set RMSE. The Random Forest
achieved almost identical independent test performance. The accident-risk
classifier predicts a constructed proxy, not actual accident probability.
The recommendation replay compares mean observed traffic volume for the
recommended hour with the earliest eligible departure (06:00) across
252 complete historical test-day windows using realised weather. It does
not establish journey-time savings or real-world safety benefits.

### 6.3 Project Documentation

- [Responsible AI and monitoring](docs/13_responsible_ai_and_monitoring.md)
- [Machine learning and AI technical report](docs/14_machine_learning_and_ai_report.md)
- [Final validation results](docs/15_final_validation.csv)
- [Final validation summary](docs/15_final_validation.json)
- [Part 3 analytical figures](part3_machine_learning/figures/)
- [Machine learning analytical reports](part3_machine_learning/reports/)

---

## 7. Repository Structure

```text
smart-city-traffic-capstone/
|
|-- data/
|   |-- raw/
|   |-- processed/
|
|-- part1_data_analytics/
|   |-- sql/
|   |-- powerbi/
|   |-- statistics/
|
|-- part2_python/
|   |-- cli_app/
|   |   |-- __init__.py
|   |   |-- __main__.py
|   |-- figures/
|   |-- logs/
|   |-- config.py
|   |-- logging_config.py
|   |-- pipeline.py
|   |-- data_cleaning.py
|   |-- missing_value_treatment.py
|   |-- data_validation.py
|   |-- feature_engineering.py
|   |-- visualisations.py
|   |-- reconciliation.py
|
|-- part3_machine_learning/
|   |-- notebooks/
|   |-- models/                   # Generated locally
|   |-- mlflow/                   # Local tracking database and artifacts
|   |-- deployment/
|   |-- recommendation_system/
|   |-- monitoring/
|   |-- figures/
|   |-- reports/
|   |-- config.py
|   |-- data_preparation.py
|   |-- regression.py
|   |-- classification.py
|   |-- unsupervised_learning.py
|   |-- deep_learning.py
|   |-- explainability.py
|   |-- experiment_tracking.py
|   |-- final_validation.py
|
|-- docs/
|-- .gitignore
|-- requirements.txt
|-- requirements_ml.txt
|-- README.md
```

---

## 8. Technologies and Tools

| Technology | Purpose | Status |
|---|---|---|
| SQLite | Database and SQL analysis | Implemented |
| Power BI | Interactive dashboard | Implemented |
| Python | Data processing and application development | Implemented |
| Pandas | Data manipulation and feature engineering | Implemented |
| NumPy | Numerical computation | Implemented |
| Matplotlib | Data visualisation | Implemented |
| SciPy | Statistical computing | Available |
| Scikit-learn | Machine learning | Implemented |
| PyTorch | Deep neural network | Implemented |
| SHAP and LIME | Global and local explainability | Implemented |
| MLxtend | Association rule mining | Implemented |
| MLflow | Experiment tracking | Implemented |
| FastAPI and Uvicorn | Local deployment simulation | Implemented |
| Git and GitHub | Version control | Implemented |
| Visual Studio Code | Development environment | Implemented |

---

## 9. Installation and Execution

### 9.1 Clone the Repository

```powershell
git clone https://github.com/stanleyloh/smart-city-traffic-capstone.git
cd smart-city-traffic-capstone
```

### 9.2 Create a Part 2 Virtual Environment

The Part 2 implementation was validated using Python 3.15.2.

```powershell
py -3.15 -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 9.3 Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

Verify dependency consistency:

```powershell
python -m pip check
```

### 9.4 Prepare the Source Dataset

Place the original Metro Interstate Traffic Volume CSV at:

`data/raw/Metro_Interstate_Traffic_Volume.csv`

The raw dataset is not committed to the repository.

### 9.5 Execute the Python Pipeline

Run all commands from the repository root.

```powershell
python -m part2_python.pipeline
```

Execute with detailed debugging output:

```powershell
python -m part2_python.pipeline --log-level DEBUG
```

A custom source dataset path can also be specified:

```powershell
python -m part2_python.pipeline --input data/raw/Metro_Interstate_Traffic_Volume.csv
```

The pipeline includes dataset-specific baseline validation
and expects the original capstone dataset.

### 9.6 Generated Outputs

| Output | Location |
|---|---|
| Hourly processed dataset | data/processed/traffic_hourly_python.csv |
| Feature-engineered dataset | data/processed/traffic_features_python.csv |
| Analytical visualisations | part2_python/figures/ |
| Pipeline runtime log | part2_python/logs/pipeline.log |

### 9.7 Execute SQLite-Python Reconciliation

The SQLite reference dataset must first be exported from
the completed Part 1 processing workflow and placed at:

`data/processed/traffic_hourly_sqlite_reference.csv`

Then execute:

```powershell
python -m part2_python.reconciliation
```

Expected results:

- 40,575 matched timestamps
- 649,200 accepted cell comparisons
- 100% accepted match rate
- Zero unresolved mismatches

The generated reconciliation report is saved at:

`data/processed/sqlite_python_reconciliation.csv`

### 9.8 Machine Learning Environment

Part 3 uses a separate Python 3.12 environment.

From the repository root in Windows PowerShell, deactivate the Part 2
virtual environment first if it is active. Then run:

```powershell
py -3.12 -m venv .venv_ml
.\.venv_ml\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install "torch==2.15.0+cpu" --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements_ml.txt
```

The documented environment was validated using Python 3.12.10
and CPU-based PyTorch.

### 9.9 Reproducing the Workflow

First follow the Part 1 and Part 2 instructions in Sections 4 and 9.1–9.7 to
prepare the source data and generate:

`data/processed/traffic_features_python.csv`

Activate the Part 3 machine learning environment and execute
the following modules from the repository root:

```powershell
python -m part3_machine_learning.data_preparation
python -m part3_machine_learning.regression
python -m part3_machine_learning.classification
python -m part3_machine_learning.unsupervised_learning
python -m part3_machine_learning.deep_learning
python -m part3_machine_learning.explainability
python -m part3_machine_learning.experiment_tracking
python -m part3_machine_learning.recommendation_system validate
python -m part3_machine_learning.deployment.api_validation
python -m part3_machine_learning.monitoring
python -m part3_machine_learning.final_validation
```

Generated datasets, trained model binaries, virtual environments,
runtime logs and the local MLflow database are not distributed
as part of the Git repository.

They can be regenerated using the source modules and dataset.
Trained model files and MLflow tracking records are retained locally
for separate submission packaging.

The recorded final validation verified existing artifacts, independent
test inference and fresh API smoke tests in the development environment.
It did not retrain the models or reproduce the entire workflow in a fresh
environment. Exact numerical performance and execution timings may vary
with software versions and hardware.

### 9.10 Recommendation System

Example:

```powershell
python -m part3_machine_learning.recommendation_system recommend --date 2018-07-18 --start-hour 12 --end-hour 20 --weather Rain --temp 18 --rain 4 --clouds 90
```

### 9.11 MLflow Dashboard

```powershell
$db = (Resolve-Path .\part3_machine_learning\mlflow\tracking\mlflow.db).Path.Replace('\','/')
mlflow server --backend-store-uri "sqlite:///$db" --host 127.0.0.1 --port 5000 --no-serve-artifacts
```

Open http://127.0.0.1:5000 and select the Model training workspace.

### 9.12 FastAPI Deployment

```powershell
python -m uvicorn part3_machine_learning.deployment.api:app --host 127.0.0.1 --port 8000
```

Available local endpoints:

- http://127.0.0.1:8000/docs
- http://127.0.0.1:8000/redoc
- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/model-info

---

## 10. CLI Usage

Display the available commands:

```powershell
python -m part2_python.cli_app --help
```

### Overall Traffic Summary

```powershell
python -m part2_python.cli_app summary
```

### Hourly Traffic Analysis

```powershell
python -m part2_python.cli_app hourly --hour 16
```

### Weather Condition Analysis

Single weather conditions:

```powershell
python -m part2_python.cli_app weather --condition clear
```

Include combined weather conditions:

```powershell
python -m part2_python.cli_app weather --condition clear --mode inclusive
```

### Congestion Distribution

```powershell
python -m part2_python.cli_app congestion
```

### Daily Traffic Analysis

```powershell
python -m part2_python.cli_app date --date 2017-08-31
```

### Input Validation Example

```powershell
python -m part2_python.cli_app hourly --hour 25
```

Invalid arguments return exit code 2 and are recorded
in the application log.

---

## 11. Logging Configuration

Centralised logging supports four logging levels:

| Level | Purpose |
|---|---|
| DEBUG | Detailed processing and diagnostic information |
| INFO | Normal execution and validation outcomes |
| WARNING | Data quality issues and analytical limitations |
| ERROR | Invalid input and execution failures |

Runtime logs are stored locally in `part2_python/logs/`.

| Log File | Purpose |
|---|---|
| pipeline.log | Data processing and feature engineering |
| reconciliation.log | Independent dataset validation |
| traffic_cli.log | CLI execution and input validation |

A verified sample execution log is retained in the
documentation directory.

Runtime logs are excluded from version control.

### Exit Codes

| Exit Code | Meaning |
|---|---|
| 0 | Successful execution |
| 1 | Processing or application failure |
| 2 | Invalid command-line arguments |

---

## 12. Reproducibility and Software Engineering

The project follows software engineering practices including:

- Modular and documented source code
- Centralised configuration
- Dedicated Python virtual environments
- Dependency management
- Structured logging
- Exception handling
- Automated analytical validation
- Separation of raw and processed datasets
- Independent cross-platform data reconciliation
- Incremental Git commits
- Documented analytical and modelling decisions

The Python implementation was independently reconciled
against the SQLite processing results to demonstrate
analytical reproducibility.

---

## 13. Responsible AI and Limitations

- The dataset represents a single westbound interstate corridor.
- Findings may not generalise to other geographical locations.
- Historical temporal completeness is approximately 77.21%.
- Some weather conditions have limited observations.
- Observed statistical associations do not establish causation.
- Traffic volume alone does not establish road capacity
  or actual congestion severity.
- Dataset-wide descriptive transformations were refitted on
  training data for predictive modelling.
- The quoted accident-risk classification metrics measure performance
  against a rule-derived proxy, not observed accident outcomes.
- Historical recommendation replay uses realised weather, not live
  forecasts, and cannot establish actual travel-time savings.
- Monitoring detected two significant feature-distribution shifts,
  two monthly performance alerts and one contextual subgroup alert.
- Weekend severe-congestion recall was 9.84%, substantially lower than
  the aggregate independent test recall of 91.38%. These findings
  require investigation before operational deployment.

No actual accident dataset was sourced. An elevated proxy-risk
label was assigned when high or severe congestion occurred together
with adverse weather or low-visibility weather indicators. This
proxy is intended for educational demonstration and should not be
interpreted as actual accident probability.

The models are not validated for present-day traffic, autonomous
driving or safety-critical use. See the
[Responsible AI and Monitoring Report](docs/13_responsible_ai_and_monitoring.md)
for the monitoring findings, governance and sustainability discussion.

---

## 14. Project Status

- [x] Part 1 - Data Analytics
- [x] Part 2 - Python Data Analytics
- [x] Part 3 - Machine Learning and Artificial Intelligence
- [x] Final technical integration and validation (13/13 checks passed)
- [ ] Final submission packaging and delivery

The technical validation confirms the cross-stage project artifacts
and local inference and API tests. It does not establish completion
of the submission process or resolution of all monitoring alerts.

---

## 15. Disclaimer

This project is developed for educational purposes and is
not intended for direct operational deployment without
further validation, governance and human oversight.


---
