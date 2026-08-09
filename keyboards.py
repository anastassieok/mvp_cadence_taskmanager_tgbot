from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(
                text="Добавить дело"
            )
        ],
        [
            KeyboardButton(
                text="Сегодня"
            ),
            KeyboardButton(
                text="Завтра"
            )
        ]
    ],
    resize_keyboard=True
)   

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="➕ Добавить дело")
        ],
        [
            KeyboardButton(text="📅 Сегодня"),
            KeyboardButton(text="📅 Завтра")
        ],
        [
            KeyboardButton(text="📆 Неделя")
        ]
    ],
    resize_keyboard=True
)

from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton
)


main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="➕ Добавить дело")
        ],
        [
            KeyboardButton(text="📅 Сегодня"),
            KeyboardButton(text="📅 Завтра")
        ],
        [
            KeyboardButton(text="📆 Неделя")
        ],
        [
            KeyboardButton(text="✏️ Изменить запись")
        ]
    ],
    resize_keyboard=True
)


edit_task_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="🗑 Удалить")
        ],
        [
            KeyboardButton(text="🔄 Перенести")
        ],
        [
            KeyboardButton(text="❌ Отмена")
        ]
    ],
    resize_keyboard=True
)


move_task_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📅 Изменить дату")
        ],
        [
            KeyboardButton(text="⏰ Изменить время")
        ],
        [
            KeyboardButton(text="❌ Отмена")
        ]
    ],
    resize_keyboard=True
)