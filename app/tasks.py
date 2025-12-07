from celery import Celery
from .config import settings
import time

celery_app = Celery(
    "worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

@celery_app.task(name="process_data", bind=True)
def process_data(self, data: str):
    total_steps = 5

    for step in range(1, total_steps + 1):
        # Update task progress
        self.update_state(
            state="PROGRESS",
            meta={
                "step": step,
                "total": total_steps,
                "percent": int((step / total_steps) * 100)
            }
        )

        time.sleep(6)  # simulate heavy step

    return {
        "msg": "processed successfully",
        "input": data
    }
