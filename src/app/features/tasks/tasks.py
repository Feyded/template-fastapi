from app.integrations.celery.client import celery_app


@celery_app.task(name="task.send_notification")
def send_notification(user_id: int, message: str) -> dict:
    print("executed")
    return {"status": "sent", "user_id": user_id, "message": message}
