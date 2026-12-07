import json

from redis import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import NotFoundError
from app.features.tasks import repository
from app.features.tasks.model import Task
from app.features.tasks.schemas import TaskCreate, TaskResponse, TaskUpdate
from app.features.tasks.tasks import send_notification


async def invalidate_task_cache(redis: Redis):
    await redis.incr("tasks:list:version")


async def list_tasks(db: AsyncSession, redis: Redis, page, limit):
    version = await redis.get("tasks:list:version") or "1"
    cache_key = f"tasks:list:v{version}:page:{page}:limit:{limit}"

    cached = await redis.get(cache_key)
    if cached:
        return json.loads(cached)

    tasks = await repository.get_all(db, page, limit)

    data = [TaskResponse.model_validate(task).model_dump() for task in tasks]
    await redis.set(cache_key, json.dumps(data, default=str), 3600)

    return tasks


async def get_task(db: AsyncSession, task_id: int):
    task = await repository.get_by_id(db, task_id)

    if not task:
        raise NotFoundError("Task not found")

    return task


async def create_task(
    db: AsyncSession,
    payload: TaskCreate,
    redis: Redis,
    user_id: int,
):
    task = Task(
        title=payload.title,
        description=payload.description,
        user_id=user_id,
    )

    task = await repository.create(db, task)

    await db.commit()

    await invalidate_task_cache(redis)
    send_notification.delay(user_id, f"Task created: {task.title}")

    return task


async def update_task(
    db: AsyncSession,
    task_id: int,
    redis: Redis,
    payload: TaskUpdate,
):
    task = await repository.get_by_id(db, task_id)

    if not task:
        raise NotFoundError("Task not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)

    task = await repository.update(db, task)

    await db.commit()

    await invalidate_task_cache(redis)

    return task


async def delete_task(db: AsyncSession, redis: Redis, task_id):
    task = await repository.get_by_id(db, task_id)

    if not task:
        raise NotFoundError("Task not found")

    await repository.delete(db, task)

    await db.commit()
    await invalidate_task_cache(redis)
