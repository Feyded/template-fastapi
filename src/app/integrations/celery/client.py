from celery import Celery

from app.core.settings import settings

celery_app = Celery(
    "template-fastapi",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.features.tasks.tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Manila",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,
    worker_prefetch_multiplier=1,
)
