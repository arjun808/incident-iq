---
id: RB-003
category: messaging
technology: Kafka
---
# Kafka consumer lag

## Symptoms
- Increasing consumer group lag
- Delayed event processing
- Frequent consumer rebalances

## Possible causes
- Slow message handlers or downstream services
- Insufficient consumers for partition count
- Poll interval exceeded

## Investigation
- Inspect lag by consumer group and partition
- Measure message processing latency
- Check rebalance and error logs

## Remediation
- Optimize slow message handlers
- Scale consumers up to available partitions
- Review poll settings and retry strategy
- Require approval for partition changes