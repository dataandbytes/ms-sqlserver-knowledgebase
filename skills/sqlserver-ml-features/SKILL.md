---
name: sqlserver-ml-features
description: "Build machine learning training data in T-SQL on SQL Server. Read this before writing SQL that prepares data for a model or calculates statistics, because the usual versions leak future data, change between runs or fail. Covers feature tables, scaling and binning, medians and percentiles, filling missing values forward, RFM scores, recency and frequency, train/test splits, sampling, and data leakage."
license: MIT
---

# SQL Server ML Feature Engineering

1. Pick the topics below that match the task and read those files before writing SQL. Usually one to three are enough.
2. Check the target SQL Server version. Features marked `2022+` or `2025` fail on older versions, so use the older pattern when the version is lower. If the version matters and is unknown, ask or state the assumption.
3. Adapt the examples to the user's schema. Table and column names in the files are illustrative.
4. Blocks fenced as `sql fragment` are deliberately incomplete or show a mistake. Do not copy them as they are.

## Check before answering

These run or look right, and are wrong:

- `PERCENTILE_CONT` needs `OVER (PARTITION BY ...)` and `DISTINCT`. It does not work with `GROUP BY`.
- `IGNORE NULLS` needs SQL Server 2022. Before that, use a correlated `TOP (1)` subquery.
- Split by a hash of the key, not by `NEWID()` or a rank over all rows, so a row never changes split.
- Use only data from before the snapshot date, and compute statistics on training rows only.

## Topics

- [00-feature-table-workflow](references/00-feature-table-workflow.md): Building a feature table for ML training from SQL Server data.
- [01-numeric-features](references/01-numeric-features.md): Applying log transform, z-score standardization, min-max normalization, or bucketing a numeric column into deciles/quintiles.
- [02-rfm-pattern](references/02-rfm-pattern.md): Computing RFM (Recency/Frequency/Monetary) scores for customer segmentation or ML features.
- [03-temporal-features](references/03-temporal-features.md): Engineering time-based features (recency, frequency, tenure, day-of-week, month) for ML models.
- [04-null-imputation](references/04-null-imputation.md): Handling NULL values in feature columns before ML model training.
- [05-sampling-train-test-split](references/05-sampling-train-test-split.md): Splitting a feature table into train/validation/test sets, performing stratified sampling, or splitting time-series data correctly.
- [06-data-leakage-prevention](references/06-data-leakage-prevention.md): Auditing a feature table for data leakage, or understanding the three types of leakage in SQL-based ML pipelines.
- [07-common-mistakes](references/07-common-mistakes.md): Quick reference for known ML feature engineering pitfalls when reviewing feature table code.
