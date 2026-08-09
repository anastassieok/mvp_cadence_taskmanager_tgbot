from datetime import datetime

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from services import (
    create_user,
    get_user_by_telegram_id,
    create_task,
    get_tasks_for_period,
    get_task_by_title,
    delete_task,
    update_task_date,
    update_task_time,
)

from keyboards import (
    main_keyboard,
    edit_task_keyboard,
    move_task_keyboard
)
from datetime import datetime, timedelta
from aiogram.filters import Command
from services import get_tasks_for_period


router = Router()

# =========================
# FSM ДЛЯ ДОБАВЛЕНИЯ ЗАДАЧИ
# =========================

class AddTask(StatesGroup):
    title = State()
    date = State()
    time = State()


# =========================
# START
# =========================

@router.message(CommandStart())
async def start_handler(message: Message):

    telegram_id = message.from_user.id
    username = message.from_user.username

    user = await get_user_by_telegram_id(telegram_id)

    if user is None:
        await create_user(
            telegram_id=telegram_id,
            username=username
        )

        await message.answer(
            "👋 Рады видеть вас в Cadence!\n\n"
            "Можете приступать к планированию.", 
            reply_markup=main_keyboard
        )

    else:
        await message.answer(
            "С возвращением! 👋\n\n"
            "Cadence готов к работе.",
            reply_markup=main_keyboard
        )


# =========================
# ADD TASK
# =========================

@router.message(lambda message: message.text == "➕ Добавить дело")
async def add_task_start(
    message: Message,
    state: FSMContext
):

    await state.set_state(AddTask.title)

    await message.answer(
        "📝 Что нужно сделать?"
    )


@router.message(AddTask.title)
async def add_task_title(
    message: Message,
    state: FSMContext
):

    await state.update_data(
        title=message.text
    )

    await state.set_state(AddTask.date)

    await message.answer(
        "📅 На какой день?\n"
    )


@router.message(AddTask.date)
async def add_task_date(
    message: Message,
    state: FSMContext
):

    try:
        date = datetime.strptime(
            message.text,
            "%d.%m.%Y"
        ).date()

    except ValueError:

        await message.answer(
            "❌ Неверный формат даты\n"
            "Напишите, например: 10.08.2026"
        )

        return

    await state.update_data(
        date=date
    )

    await state.set_state(AddTask.time)

    await message.answer(
        "⏰ Во сколько?\n"
    )


@router.message(AddTask.time)
async def add_task_time(
    message: Message,
    state: FSMContext
):

    try:
        time = datetime.strptime(
            message.text,
            "%H:%M"
        ).time()

    except ValueError:

        await message.answer(
            "❌ Неверный формат времени\n"
            "Напишите, например: 17:30"
        )

        return

    data = await state.get_data()

    scheduled_at = datetime.combine(
        data["date"],
        time
    )

    user = await get_user_by_telegram_id(
        message.from_user.id
    )

    if user is None:

        await message.answer(
            "❌ Пользователь не найден\n"
            "Сначала отправьте /start"
        )

        await state.clear()

        return

    task = await create_task(
        user_id=user.id,
        title=data["title"],
        scheduled_at=scheduled_at
    )

    await state.clear()

    await message.answer(
        "✅ Добавлено\n\n"
        f"📌 {task.title}\n"
        f"🕐 {task.scheduled_at:%d.%m.%Y %H:%M}"
    )

@router.message(Command("today"))
async def today_handler(message: Message):

    user = await get_user_by_telegram_id(
        message.from_user.id
    )

    if user is None:
        await message.answer(
            "❌ Сначала отправьте /start"
        )
        return

    now = datetime.now()

    start = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    end = start + timedelta(days=1)

    tasks = await get_tasks_for_period(
        user_id=user.id,
        start=start,
        end=end
    )

    if not tasks:
        await message.answer(
            "Сегодня дел нет 🎉"
        )
        return

    text = "📅 Сегодня\n\n"

    for task in tasks:
        text += (
            f"{task.scheduled_at:%H:%M} — "
            f"{task.title}\n"
        )

    await message.answer(text)


@router.message(Command("tomorrow"))
async def tomorrow_handler(message: Message):

    user = await get_user_by_telegram_id(
        message.from_user.id
    )

    if user is None:
        await message.answer(
            "❌ Сначала отправьте /start"
        )
        return

    now = datetime.now()

    start = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    ) + timedelta(days=1)

    end = start + timedelta(days=1)

    tasks = await get_tasks_for_period(
        user_id=user.id,
        start=start,
        end=end
    )

    if not tasks:
        await message.answer(
            "Завтра дел нет 🎉"
        )
        return

    text = "📅 Завтра\n\n"

    for task in tasks:
        text += (
            f"{task.scheduled_at:%H:%M} — "
            f"{task.title}\n"
        )

    await message.answer(text)


@router.message(Command("week"))
async def week_handler(message: Message):

    user = await get_user_by_telegram_id(
        message.from_user.id
    )

    if user is None:
        await message.answer(
            "❌ Сначала отправьте /start"
        )
        return

    now = datetime.now()

    start = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    end = start + timedelta(days=7)

    tasks = await get_tasks_for_period(
        user_id=user.id,
        start=start,
        end=end
    )

    if not tasks:
        await message.answer(
            "На ближайшую неделю дел нет 🎉"
        )
        return

    text = "📅 Ближайшие 7 дней\n\n"

    current_day = None

    for task in tasks:

        task_day = task.scheduled_at.date()

        if task_day != current_day:
            current_day = task_day

            text += (
                f"\n📌 {task.scheduled_at:%d.%m.%Y}\n"
            )

        text += (
            f"{task.scheduled_at:%H:%M} — "
            f"{task.title}\n"
        )

    await message.answer(text)


@router.message(lambda message: message.text == "📅 Сегодня")
async def today_button_handler(message: Message):
    await today_handler(message)


@router.message(lambda message: message.text == "📅 Завтра")
async def tomorrow_button_handler(message: Message):
    await tomorrow_handler(message)


@router.message(lambda message: message.text == "📆 Неделя")
async def week_button_handler(message: Message):
    await week_handler(message)

# =========================
# EDIT TASK
# =========================
class EditTask(StatesGroup):
    title = State()
    action = State()
    move_type = State()
    new_date = State()
    new_time = State()


@router.message(lambda message: message.text == "✏️ Изменить запись")
async def edit_task_start(
    message: Message,
    state: FSMContext
):

    await state.set_state(EditTask.title)

    await message.answer(
        "✏️ Напишите название дела, "
        "которое хотите изменить"
    )

@router.message(EditTask.title)
async def edit_task_title(
    message: Message,
    state: FSMContext
):

    user = await get_user_by_telegram_id(
        message.from_user.id
    )

    if user is None:
        await message.answer(
            "❌ Сначала отправьте /start"
        )

        await state.clear()
        return

    task = await get_task_by_title(
        user_id=user.id,
        title=message.text
    )

    if task is None:
        await message.answer(
            "❌ Дело с таким названием не найдено\n\n"
            "Проверьте название и попробуйте ещё раз"
        )
        return

    await state.update_data(
        task_id=task.id
    )

    await state.set_state(EditTask.action)

    await message.answer(
        f"📌 {task.title}\n"
        f"🕐 {task.scheduled_at:%d.%m.%Y %H:%M}\n\n"
        "Что хотите сделать?",
        reply_markup=edit_task_keyboard
    )

@router.message(
    EditTask.action,
    lambda message: message.text == "🗑 Удалить"
)
async def delete_task_handler(
    message: Message,
    state: FSMContext
):
    data = await state.get_data()

    user = await get_user_by_telegram_id(
        message.from_user.id
    )

    if user is None:
        await message.answer(
            "❌ Пользователь не найден",
            reply_markup=main_keyboard
        )
        await state.clear()
        return

    deleted = await delete_task(
        user_id=user.id,
        task_id=data["task_id"]
    )

    await state.clear()

    if deleted:
        await message.answer(
            "🗑 Запись удалена",
            reply_markup=main_keyboard
        )
    else:
        await message.answer(
            "❌ Не удалось найти запись",
            reply_markup=main_keyboard
        )

@router.message(
    EditTask.action,
    lambda message: message.text == "🔄 Перенести"
)
async def move_task_handler(
    message: Message,
    state: FSMContext
):

    await state.set_state(EditTask.move_type)

    await message.answer(
        "🔄 Что хотите изменить?",
        reply_markup=move_task_keyboard
    )

@router.message(
    EditTask.move_type,
    lambda message: message.text == "📅 Изменить дату"
)
async def change_date_start(
    message: Message,
    state: FSMContext
):

    await state.set_state(EditTask.new_date)

    await message.answer(
        "📅 Введите новую дату\n"
    )

@router.message(EditTask.new_date)
async def change_date(
    message: Message,
    state: FSMContext
):

    try:
        new_date = datetime.strptime(
            message.text,
            "%d.%m.%Y"
        ).date()

    except ValueError:

        await message.answer(
            "❌ Неверный формат\n"
            "Напишите дату так: 12.08.2026"
        )

        return

    data = await state.get_data()
    user = await get_user_by_telegram_id(
        message.from_user.id)

    task = await update_task_date(
    user_id=user.id,
    task_id=data["task_id"],
    new_date=new_date
)

    await state.clear()

    if task is None:
        await message.answer(
            "❌ Дело не найдено",
            reply_markup=main_keyboard
        )
        return

    await message.answer(
        "✅ Дата изменена!\n\n"
        f"📌 {task.title}\n"
        f"🕐 {task.scheduled_at:%d.%m.%Y %H:%M}",
        reply_markup=main_keyboard
    )

@router.message(
    EditTask.move_type,
    lambda message: message.text == "⏰ Изменить время"
)
async def change_time_start(
    message: Message,
    state: FSMContext
):

    await state.set_state(EditTask.new_time)

    await message.answer(
        "⏰ Введите новое время\n\n"
        "Например: 18:30"
    )

@router.message(EditTask.new_time)
async def change_time(
    message: Message,
    state: FSMContext
):

    try:
        new_time = datetime.strptime(
            message.text,
            "%H:%M"
        ).time()

    except ValueError:

        await message.answer(
            "❌ Неверный формат\n"
            "Напишите время так: 18:30"
        )

        return

    data = await state.get_data()
    user = await get_user_by_telegram_id(
        message.from_user.id)

    task = await update_task_time(
    user_id=user.id,
    task_id=data["task_id"],
    new_time=new_time
)

    await state.clear()

    if task is None:
        await message.answer(
            "❌ Дело не найдено",
            reply_markup=main_keyboard
        )
        return

    await message.answer(
        "✅ Время изменено!\n\n"
        f"📌 {task.title}\n"
        f"🕐 {task.scheduled_at:%d.%m.%Y %H:%M}",
        reply_markup=main_keyboard
    )
@router.message(
    EditTask.action,
    lambda message: message.text == "❌ Отмена"
)
async def cancel_edit(
    message: Message,
    state: FSMContext
):
    await state.clear()

    await message.answer(
        "Действие отменено",
        reply_markup=main_keyboard
    )
