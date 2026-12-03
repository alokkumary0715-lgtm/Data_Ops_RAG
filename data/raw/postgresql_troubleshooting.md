# PostgreSQL Troubleshooting

## Too Many Connections

### Problem
PostgreSQL rejects new connections because
the maximum connection limit has been reached.

### Possible Causes
- Application connection leaks.
- Too many concurrent workers.
- Missing connection pooling.
- Long-running idle sessions.

### Troubleshooting
1. Inspect pg_stat_activity.
2. Identify idle and long-running connections.
3. Review application connection handling.
4. Check max_connections configuration.
5. Inspect database connection usage over time.

### Prevention
- Use PgBouncer for connection pooling.
- Close unused connections.
- Configure sensible pool limits.
- Monitor active connections.