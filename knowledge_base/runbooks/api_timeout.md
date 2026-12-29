---
id: RB-004
category: application
technology: HTTP
---
# API timeout

## Symptoms
- HTTP 504 Gateway Timeout
- Increased P95 and P99 response latency
- Upstream request deadline exceeded

## Possible causes
- Slow downstream APIs
- Database query bottlenecks
- Worker or connection pool saturation

## Investigation
- Inspect request traces and upstream latency
- Identify slow database queries
- Check worker utilization and timeout settings

## Remediation
- Optimize the slow dependency
- Apply bounded retries and circuit breakers
- Cache suitable read-heavy responses
- Require approval before changing timeouts