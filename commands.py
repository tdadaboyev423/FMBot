import os
import aiosqlite
import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

import config

user_router = Router()

# Динамический путь: на сервере Railway прочитает переменную, на ПК создаст локально
DB_PATH = os.getenv("DATABASE_URL", "database.db")

# ФУНКЦИЯ ИНИЦИАЛИЗАЦИИ БАЗЫ ДАННЫХ (Создает таблицу, если её нет)
async def init_db():
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS tg_users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    language_code TEXT DEFAULT 'en',
                    is_premium INTEGER DEFAULT 0,
                    premium_status TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            await db.commit()
            logging.info("База данных и таблица tg_users успешно проверены/созданы.")
    except Exception as e:
        logging.error(f"Критическая ошибка при инициализации БД: {e}")

async def get_user_language(user_id: int) -> str:
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute("SELECT language_code FROM tg_users WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                if row and row[0]:
                    return row[0]
    except Exception as e:
        logging.error(f"Ошибка в get_user_language: {e}")
    return "ru"  # Язык по умолчанию

@user_router.message(Command("start"))
async def cmd_start(message: types.Message):
    user = message.from_user
    user_id = user.id
    username = user.username
    first_name = user.first_name
    last_name = user.last_name
    
    default_lang = user.language_code if user.language_code in ["uz", "ru", "en"] else "ru"
    is_premium = 1 if user.is_premium else 0

    try:
        # Автоматически создаем таблицу при первом /start, если её ещё нет
        await init_db()

        async with aiosqlite.connect(DB_PATH) as db:
            # 1. Сначала добавляем или обновляем пользователя в БД
            await db.execute("""
                INSERT INTO tg_users (user_id, username, first_name, last_name, language_code, is_premium)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = excluded.username,
                    first_name = excluded.first_name,
                    last_name = excluded.last_name,
                    is_premium = excluded.is_premium,
                    updated_at = CURRENT_TIMESTAMP
            """, (user_id, username, first_name, last_name, default_lang, is_premium))
            await db.commit()
            
            # 2. Достаем актуальный язык
            async with db.execute("SELECT language_code FROM tg_users WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                user_lang = row[0] if (row and row[0]) else default_lang

        # 4. Отправляем локализованное приветствие
        text_provider = config.LOCALIZATION[user_lang]
        await message.answer(text_provider["start_text"])
                
    except Exception as e:
        logging.error(f"Ошибка в cmd_start: {e}")
        await message.answer("Salom! / Привет! / Hello!")

@user_router.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer("Просто напиши название фильма")

# КОМАНДА /language
@user_router.message(Command("language"))
async def cmd_language(message: Message):
    user_id = message.from_user.id
    
    # Перед проверкой языка убедимся, что таблица существует
    await init_db()
    
    user_lang = await get_user_language(user_id)
    text_provider = config.LOCALIZATION[user_lang]
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="setlang_uz"),
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="setlang_ru"),
            InlineKeyboardButton(text="🇺🇸 English", callback_data="setlang_en")
        ]
    ])
    
    await message.answer(text_provider["choose_lang"], reply_markup=keyboard)

# ОБРАБОТКА НАЖАТИЯ НА КНОПКУ СМЕНЫ ЯЗЫКА 
@user_router.callback_query(F.data.startswith("setlang_"))
async def process_set_language(callback: CallbackQuery):
    chosen_lang = callback.data.split("_")[1]  # 'uz', 'ru' или 'en'
    user_id = callback.from_user.id
    
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            # 1. Обновляем данные (используем user_id)
            await db.execute("""
                UPDATE tg_users 
                SET language_code = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE user_id = ?
            """, (chosen_lang, user_id))
            await db.commit()
            
            # 2. Делаем выборку всей строки пользователя
            async with db.execute("SELECT * FROM tg_users WHERE user_id = ?", (user_id,)) as cursor:
                user_row = await cursor.fetchone()
                
                # 3. Печатаем в консоль в формате списка с кортежем
                print([user_row])
        
        text_provider = config.LOCALIZATION[chosen_lang]
        
        await callback.answer()
        await callback.message.edit_text(text_provider["set_lang"])
        
    except Exception as e:
        logging.error(f"Ошибка в process_set_language: {e}")
        await callback.answer("Ошибка смены языка / Tilni o'zgartirishda xatolik")