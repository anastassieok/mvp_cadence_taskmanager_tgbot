from datetime import datetime

from sqlalchemy import select

from database import async_session
from models import User, Task


# =========================
# USERS
# =========================

async def create_user(
    telegram_id: int,
    username: str | None
):
    async with async_session() as session:

        user = User(
            telegram_id=telegram_id,
            username=username
        )

        session.add(user)

        await session.commit()
        await session.refresh(user)

        return user


async def get_user_by_telegram_id(
    telegram_id: int
):
    async with async_session() as session:

        result = await session.execute(
            select(User).where(
                User.telegram_id == telegram_id
            )
        )

        return result.scalar_one_or_none()


async def delete_user(
    telegram_id: int
):
    async with async_session() as session:

        result = await session.execute(
            select(User).where(
                User.telegram_id == telegram_id
            )
        )

        user = result.scalar_one_or_none()

        if user is None:
            return False

        await session.delete(user)
        await session.commit()

        return True


async def update_username(
    telegram_id: int,
    username: str | None
):
    async with async_session() as session:

        result = await session.execute(
            select(User).where(
                User.telegram_id == telegram_id
            )
        )

        user = result.scalar_one_or_none()

        if user is None:
            return None

        user.username = username

        await session.commit()
        await session.refresh(user)

        return user


# =========================
# TASKS
# =========================

async def create_task(
    user_id: int,
    title: str,
    scheduled_at: datetime
):
    async with async_session() as session:

        task = Task(
            user_id=user_id,
            title=title,
            scheduled_at=scheduled_at
        )

        session.add(task)

        await session.commit()
        await session.refresh(task)

        return task


async def get_tasks_for_period(
    user_id: int,
    start: datetime,
    end: datetime
):
    async with async_session() as session:

        result = await session.execute(
            select(Task)
            .where(
                Task.user_id == user_id,
                Task.scheduled_at >= start,
                Task.scheduled_at < end
            )
            .order_by(Task.scheduled_at)
        )

        return result.scalars().all()


async def get_task_by_title(
    user_id: int,
    title: str
):
    async with async_session() as session:

        result = await session.execute(
            select(Task).where(
                Task.user_id == user_id,
                Task.title == title
            )
        )

        return result.scalar_one_or_none()


async def delete_task(
    user_id: int,
    task_id: int
):
    async with async_session() as session:

        result = await session.execute(
            select(Task).where(
                Task.id == task_id,
                Task.user_id == user_id
            )
        )

        task = result.scalar_one_or_none()

        if task is None:
            return False

        await session.delete(task)
        await session.commit()

        return True


async def update_task_date(
    user_id: int,
    task_id: int,
    new_date
):
    async with async_session() as session:

        result = await session.execute(
            select(Task).where(
                Task.id == task_id,
                Task.user_id == user_id
            )
        )

        task = result.scalar_one_or_none()

        if task is None:
            return None

        task.scheduled_at = task.scheduled_at.replace(
            year=new_date.year,
            month=new_date.month,
            day=new_date.day
        )

        await session.commit()
        await session.refresh(task)

        return task


async def update_task_time(
    user_id: int,
    task_id: int,
    new_time
):
    async with async_session() as session:

        result = await session.execute(
            select(Task).where(
                Task.id == task_id,
                Task.user_id == user_id
            )
        )

        task = result.scalar_one_or_none()

        if task is None:
            return None

        task.scheduled_at = task.scheduled_at.replace(
            hour=new_time.hour,
            minute=new_time.minute
        )

        await session.commit()
        await session.refresh(task)

        return task
