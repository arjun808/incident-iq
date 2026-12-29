import asyncio
import json
import logging
from time import perf_counter
from uuid import UUID
from bullmq import Worker

from app.queues.connection import get_queue_options
from app.queues.producer import QUEUE_NAME
from app.services.investigation import investigate_incident


logging.basicConfig(
    level=logging.INFO,
    format="%(message)s"
)
logger = logging.getLogger(__name__)


async def process(job, job_token):
    incident_id = UUID(job.data["incident_id"])
    started = perf_counter()

    context = {
        "job_id": job.id,
        "incident_id": str(incident_id),
        "attempt": job.attemptsMade + 1
    }

    logger.info(json.dumps({
        **context,
        "event": "investigation_started"
    }))

    try:
        result = await asyncio.to_thread(
            investigate_incident,
            incident_id,
            allow_recovery=True
        )

        logger.info(json.dumps({
            **context,
            "event": "investigation_persisted",
            "status": result["status"],
            "duration_ms": round(
                (perf_counter() - started) * 1000
            )
        }))

        return {
            "incident_id": str(incident_id),
            "investigation_id": result["investigation_id"],
            "status": result["status"]
        }

    except Exception as exc:
        logger.error(json.dumps({
            **context,
            "event": "investigation_failed",
            "error_type": type(exc).__name__,
            "duration_ms": round(
                (perf_counter() - started) * 1000
            )
        }))
        raise


async def main():
    worker = Worker(
        QUEUE_NAME,
        process,
        {**get_queue_options(), "concurrency": 1}
    )

    logger.info(json.dumps({
        "event": "worker_started",
        "queue": QUEUE_NAME
    }))

    try:
        await asyncio.Event().wait()
    finally:
        await worker.close()
        logger.info(json.dumps({
            "event": "worker_stopped"
        }))


if __name__ == "__main__":
    asyncio.run(
        main(),
        loop_factory=asyncio.SelectorEventLoop
    )