from app.agents.graph import investigation_graph

TEST_CASES = [
    ("Database connection pool timeout", [
        "Timeout acquiring PostgreSQL connection",
        "Connection pool utilization at 100%"
    ], ["pool", "exhaust"]),
    ("Redis outage", [
        "Redis connection refused",
        "Cache misses increasing"
    ], ["redis", "connection"]),
    ("Kafka consumer lag", [
        "Consumer lag increasing",
        "Message processing timeout"
    ], ["kafka", "lag"]),
]


def evaluate():
    passed = 0

    for title, messages, expected in TEST_CASES:
        state = investigation_graph.invoke({
            "incident": {
                "title": title,
                "service": "test-service",
                "logs": [
                    {"source_id": f"log-{i}", "message": msg}
                    for i, msg in enumerate(messages, 1)
                ]
            }
        })

        cause = state["result"]["root_cause"].lower()
        relevant = all(word in cause for word in expected)
        valid = state["evidence_valid"]
        success = relevant and valid
        passed += int(success)

        print(title, "PASS" if success else "FAIL")
        print("Root cause:", cause)
        print("Evidence valid:", valid)

    print(f"Regression pass rate: {passed}/{len(TEST_CASES)}")


if __name__ == "__main__":
    evaluate()