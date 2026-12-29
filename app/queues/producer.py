from uuid import UUID
from bullmq import Queue
from app.queues.connection import get_queue_options

QUEUE_NAME = "incident-investigations"


async def enqueue_investigation(incident_id: UUID):
    queue = Queue(QUEUE_NAME, get_queue_options())

    try:
        job = await queue.add(
            "investigate-incident",
            {"incident_id": str(incident_id)},
            {
                "jobId": f"investigation-{incident_id}",
                "attempts": 3,
                "backoff": {
                    "type": "exponential",
                    "delay": 2000
                },
                "removeOnComplete": False,
                "removeOnFail": False
            }
        )
        return str(job.id)
    finally:
        await queue.close()