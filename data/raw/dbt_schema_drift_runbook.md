# dbt Schema Drift Troubleshooting Runbook

## Problem
A dbt model fails after an upstream source changes its column names or data types.

## Symptoms
- Column not found errors during dbt run.
- Type mismatch errors in downstream models.
- Failed schema or data quality tests.

## Root Causes
- An upstream column was renamed or removed.
- A source column changed from integer to string.
- The staging model expects an outdated schema.

## Resolution Steps
1. Inspect the actual source schema and compare it with the expected schema.
2. Identify renamed, missing, or incompatible columns.
3. Update the staging model and source definitions after confirming the upstream contract.
4. Run `dbt build --select stg_orders+` in a development environment.
5. Validate downstream models before deploying the fix.

## Prevention
Use explicit column selection, source schema checks, model contracts where supported, and CI tests before production deployment.

## Incident Reference
Training incident ID: DBT-SCHEMA-042. This is a synthetic example for RAG testing, not a real production incident.
