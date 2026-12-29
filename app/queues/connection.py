import asyncio
from bullmq import Queue
from app.core.config import get_settings


def get_queue_options():
    settings = get_settings()

    return {
        "backend": "postgres",
        "connection": settings.database_url_unpooled.get_secret_value()
    }


async def test_queue():
    queue = Queue("incidents-test", get_queue_options())

    try:
        job = await queue.add(
            "test-job",
            {"message": "IncidentIQ queue is ready"}
        )

        print("Job added:", job.id)
    finally:
        await queue.close()


if __name__ == "__main__":
    asyncio.run(
        test_queue(),
        loop_factory=asyncio.SelectorEventLoop
    )