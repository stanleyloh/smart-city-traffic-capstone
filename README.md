
# Smart City Traffic Intelligence
## From Data Analytics to AI-Powered Mobility

## 1. Project Overview

This capstone project is developed as part of the NUS School of Computing
AI, Machine Learning and Data Science programme.

The project simulates a Smart City Mobility Analytics Team supporting a
city government in improving traffic management and commuter mobility
through data analytics, machine learning and artificial intelligence.

The objective is to transform historical traffic and weather data into
an end-to-end, reproducible traffic intelligence solution.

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

## 3. Dataset

**Dataset:** Metro Interstate Traffic Volume

**Source:** Kaggle

**Location:** Westbound Interstate 94, Minneapolis–St Paul, Minnesota, USA

**Period:** October 2012 to September 2018

The dataset contains approximately 48,000 traffic observations, including:

- Traffic volume
- Temperature
- Rainfall and snowfall
- Cloud coverage
- Weather conditions
- Date and time
- US holiday information

The original dataset is preserved separately from processed datasets
to maintain data integrity and reproducibility.

Place the source CSV at:

`data/raw/Metro_Interstate_Traffic_Volume.csv`

## 4. Project Components

### Part 1 – Data Analytics

- SQLite-based traffic analysis
- Descriptive statistics and correlation
- Probability and congestion analysis
- Power BI traffic intelligence dashboard
- Data analytics insights report

### Part 2 – Python

- Data pipeline construction and validation
- Data cleaning and feature engineering
- Traffic data visualisation
- Command-line traffic analytics application
- Python logging and reproducibility

### Part 3 – Machine Learning and AI

- Supervised machine learning
- Unsupervised machine learning
- Deep learning and explainability
- Advanced AI techniques
- Traffic recommendation system
- MLOps and deployment simulation
- Responsible and sustainable AI

## 5. Repository Structure

```text
smart-city-traffic-capstone/
├── data/
│   ├── raw/
│   └── processed/
├── part1_data_analytics/
│   ├── sql/
│   ├── powerbi/
│   └── statistics/
├── part2_python/
│   ├── cli_app/
│   └── figures/
├── part3_machine_learning/
│   ├── notebooks/
│   ├── models/
│   ├── mlflow/
│   ├── deployment/
│   ├── recommendation_system/
│   └── monitoring/
├── docs/
├── .gitignore
└── README.md
```

## 6. Technologies and Tools

| Technology | Purpose |
|---|---|
| SQLite | Database and SQL analysis |
| Power BI | Interactive dashboard and visualisation |
| Python | Data processing and AI development |
| NumPy | Numerical computation |
| Pandas | Data manipulation and feature engineering |
| Matplotlib | Data visualisation |
| Scikit-learn | Machine learning |
| MLflow | Experiment tracking and model versioning |
| FastAPI | Model deployment simulation |
| Git and GitHub | Version control and reproducibility |
| Visual Studio Code | Development environment |

## 7. Reproducibility

The project follows professional software development practices,
including:

- Modular and documented source code
- Dedicated Python virtual environment
- Dependency management
- Incremental Git commits
- Structured logging
- Separation of raw and processed data
- Documented analytical and modelling decisions

Installation and execution instructions will be updated as the
project progresses.

## 8. Responsible AI and Limitations

The dataset represents a single westbound interstate corridor and
may not generalise to other geographical locations or traffic networks.

As no actual accident dataset is provided, a documented proxy
accident-risk label will be used for classification.

This proxy is intended for educational and methodological
demonstration and should not be interpreted as a prediction
of actual accident probabilities.

## 9. Project Status

- [ ] Part 1 – Data Analytics
- [ ] Part 2 – Python
- [ ] Part 3 – Machine Learning and AI
- [ ] Final Integration and Documentation

## 10. Disclaimer

This project is developed for educational purposes and is not
intended for direct operational deployment without further
validation, governance and human oversight.
