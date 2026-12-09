
# PySpark Data Skew Troubleshooting

## Problem
A Spark job runs slowly because some partitions process significantly more data than others.

## Symptoms
- A few tasks take much longer than others.
- Most executors finish while one remains active.
- Shuffle read sizes are uneven.
- Job execution time increases.

## Possible Causes
- Uneven key distribution.
- Highly skewed join keys.
- Too few partitions.
- Large shuffle operations.
- Poor partitioning strategy.

## Troubleshooting
1. Inspect Spark UI task duration.
2. Compare shuffle read sizes across tasks.
3. Identify skewed join keys.
4. Inspect partition distribution.
5. Apply broadcast joins when appropriate.
6. Consider salting skewed keys.
7. Use Adaptive Query Execution where appropriate.

## Prevention
- Monitor partition distribution.
- Use appropriate join strategies.
- Enable Adaptive Query Execution.
- Avoid unnecessary shuffles.

## Relevant Metrics
- Task duration.
- Shuffle read bytes.
- Shuffle write bytes.
- Executor utilization.
- Skewed partition size.
