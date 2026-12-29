import asyncio
from uuid import uuid4
from bullmq import Queue, Worker
from app.queues.connection import get_queue_options


async def test_retry():
    queue_name = f"incident-iq-test-{uuid4().hex}"
    queue = Queue(queue_name, get_queue_options())
    completed = asyncio.Event()
    attempts = 0

    async def process(job, token):
        nonlocal attempts
        attempts += 1
        print(f"Attempt {attempts}")

        if attempts == 1:
            raise RuntimeError("Simulated temporary failure")

        return {"status": "completed"}

    worker = Worker(queue_name, process, get_queue_options())
    worker.on("completed", lambda job, result: completed.set())

    try:
        job = await queue.add(
            "retry-test",
            {},
            {
                "attempts": 3,
                "backoff": {"type": "exponential", "delay": 2000}
            }
        )

        await asyncio.wait_for(completed.wait(), timeout=60)
        state = await queue.getJobState(job.id)

        assert attempts == 2
        assert state == "completed"
        print("Retry test: PASS")
    finally:
        await worker.close()
        await queue.close()


if __name__ == "__main__":
    asyncio.run(test_retry(), loop_factory=asyncio.SelectorEventLoop)