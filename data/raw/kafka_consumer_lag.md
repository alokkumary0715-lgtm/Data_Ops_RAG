
# Kafka Consumer Lag Troubleshooting

## Problem
Kafka consumer lag continuously increases and messages
are not being processed at the expected rate.

## Symptoms
- Consumer lag increases over time.
- Processing latency increases.
- Kafka messages accumulate in partitions.
- Downstream data pipelines receive delayed data.

## Possible Causes
- Consumer processing is slower than producer throughput.
- Insufficient consumer instances.
- Uneven partition distribution.
- Slow database writes.
- Frequent consumer rebalancing.
- Long-running processing operations.

## Troubleshooting
1. Check consumer lag by topic and partition.
2. Compare producer throughput with consumer throughput.
3. Check consumer processing latency.
4. Inspect partition distribution across consumers.
5. Review database write latency.
6. Check consumer rebalance frequency.
7. Increase consumer parallelism when partition capacity allows.

## Prevention
- Monitor consumer lag continuously.
- Optimize message processing.
- Configure appropriate consumer concurrency.
- Monitor downstream database performance.
- Alert when lag exceeds the business threshold.

## Relevant Metrics
- Consumer lag.
- Messages consumed per second.
- Messages produced per second.
- Processing latency.
- Rebalance frequency.

- Monitor consumer group processing throughput.