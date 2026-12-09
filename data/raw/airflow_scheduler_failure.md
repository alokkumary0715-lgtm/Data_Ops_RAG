
# Airflow Scheduler Failure Troubleshooting

## Problem
Airflow DAGs are not being scheduled or tasks remain in a queued state.

## Symptoms
- DAG runs are not triggered.
- Tasks remain queued.
- Scheduler heartbeat is missing.
- DAG parsing takes too long.

## Possible Causes
- Scheduler process is stopped.
- Database connection issues.
- Excessive DAG parsing time.
- Executor capacity is exhausted.
- Metadata database is overloaded.

## Troubleshooting
1. Check Airflow scheduler process status.
2. Inspect scheduler logs.
3. Verify metadata database connectivity.
4. Check DAG parsing errors.
5. Inspect executor worker capacity.
6. Review scheduler heartbeat metrics.

## Prevention
- Monitor scheduler heartbeat.
- Optimize DAG parsing.
- Configure appropriate parallelism.
- Monitor metadata database health.

## Relevant Metrics
- Scheduler heartbeat.
- Queued task count.
- DAG parsing duration.
- Task scheduling latency.
