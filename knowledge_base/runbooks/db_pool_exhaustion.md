---
id: RB-001
category: database
technology: PostgreSQL
---
# Database connection pool exhaustion

## Symptoms
- Connection acquisition timeout
- Increased API latency
- Connection pool exhausted errors

## Possible causes
- Database connection leaks
- Long-running queries
- High concurrent request volume

## Investigation
- Inspect active connections and idle transactions.
- Check query latency and pool utilization.
- Verify that sessions are closed after each request.

## Remediation
- Resolve connection leaks.
- Optimize slow queries.
- Adjust pool size only after checking DB capacity.
- Require engineer approval for configuration changes.