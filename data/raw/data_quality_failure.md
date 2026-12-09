# Data Quality Failure

## Problem
Data quality checks fail during pipeline execution, causing incorrect or incomplete data to reach downstream systems.

## Symptoms
- Null values appear in mandatory columns.
- Duplicate records are detected.
- Unexpected row count changes.
- Schema validation fails.
- Downstream reports contain incorrect data.

## Possible Root Causes
- Source system sends incomplete data.
- Duplicate records are introduced during ingestion.
- Schema changes are not handled.
- Incorrect transformation logic.
- Missing data validation rules.

## Troubleshooting Steps
1. Check pipeline execution logs.
2. Identify which data quality rule failed.
3. Compare source and target record counts.
4. Check null and duplicate records.
5. Validate schema and column types.
6. Inspect recent transformation code changes.

## Prevention
- Implement data quality checks before loading.
- Add schema validation.
- Monitor null and duplicate percentages.
- Configure alerts for failed quality checks.
- Maintain data quality metrics over time.