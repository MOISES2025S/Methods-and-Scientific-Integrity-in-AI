SESSION 05 - EVANGELISTA GAMARRA MOISES R

Reproducible Machine Learning Pipeline for MTC Traffic Flow Forecasting

Research Methods and Scientific Integrity in AI – UNMSM

Project Description

This project implements a reproducible Machine Learning pipeline for analyzing and forecasting monthly vehicle traffic recorded at toll stations across Peru's National Road Network, using data published by the Ministry of Transport and Communications (MTC).

Main Objectives

Perform data quality assessment, including missing values, duplicate records, invalid dates, and data consistency.

Construct temporal features using historical lags, rolling statistics, monthly differences, and seasonal components.

Apply logarithmic transformations to model monthly changes in vehicle traffic.

Implement temporal training, validation, and testing partitions to prevent data leakage.

Compare three Machine Learning models: Ridge Regression, Random Forest, and HistGradientBoosting.

Evaluate model performance against Naive and Seasonal Naive forecasting baselines.

Measure predictive performance using MAE, RMSE, MAPE, R² within-series, MASE, and forecasting skill.

Ensure computational reproducibility through controlled random seeds, Git version control, data fingerprinting, and MLflow tracking.

Dataset

Source: Ministry of Transport and Communications (MTC), Peru – Open Government Data Portal.

Dataset: Vehicle Traffic Recorded at Toll Stations of the National Road Network (2014–2026).

Main variables: Vehicle traffic volume (VEH_IMD), reporting period, year, month, and toll station identifier (CODIGO_PEAJE).

Methodology

The workflow includes data preparation, quality auditing, temporal feature engineering, feature selection, chronological data partitioning, model training, validation, testing, and performance reporting.

Reproducibility and Scientific Integrity

The implementation incorporates version-controlled code, data integrity verification using MD5 fingerprints, fixed random seeds, explicit execution logs, leakage prevention, and structured output files to support independent verification and scientific reproducibility.

Technologies

Python · Google Colab · Pandas · NumPy · Scikit-learn · Git · GitHub · MLflow

Research Focus

Reproducible Machine Learning, Time Series Forecasting, Traffic Flow Analysis, Temporal Feature Engineering, and Scientific Integrity in Artificial Intelligence.
