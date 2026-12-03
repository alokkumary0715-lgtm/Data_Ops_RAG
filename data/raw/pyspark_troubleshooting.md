# PySpark Troubleshooting

## Spark Executor Out Of Memory

### Problem
A Spark job fails because an executor runs out of memory.

### Possible Causes
- Large partitions.
- Data skew.
- Excessive caching.
- Large shuffle operations.
- Insufficient executor memory.

### Troubleshooting
1. Inspect Spark UI for failed stages.
2. Check partition sizes.
3. Identify skewed join keys.
4. Review unnecessary cache operations.
5. Examine executor logs.

### Prevention
- Use appropriate partitioning.
- Apply broadcast joins when suitable.
- Avoid unnecessary caching.
- Monitor executor memory.