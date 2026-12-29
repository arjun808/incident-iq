---
id: RB-002
category: cache
technology: Redis
---
# Redis connection failure

## Symptoms
- Redis connection refused or timeout
- Cache misses and elevated API latency
- Background jobs fail to enqueue

## Possible causes
- Redis unavailable or network failure
- Invalid connection credentials
- Connection limit or memory pressure

## Investigation
- Check Redis health and connection metrics
- Inspect application logs and network reachability
- Check memory usage and client count

## Remediation
- Restore connectivity and verify credentials
- Review connection pooling and retry behavior
- Require approval before restarting Redis