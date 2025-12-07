from .tasks import celery_app

# This file exists only to make it easier to start the Celery worker:
# celery -A app.celery_worker.celery_app worker --loglevel=info
