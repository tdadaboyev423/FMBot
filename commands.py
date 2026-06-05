import aiosqlite
import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

import config

user_router = Router()

async def get_user_language(user_id: int) -> str:
    try:
        async with aiosqlite.connect('database.db') as db:
            async with db.execute("SELECT language_code FROM tg_users WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                if row and row[0]:
                    return row[0]
    except Exception:
        pass
    return "ru"  #  Язык по умолчанию, если пользователя еще нет в БД

@user_router.message(Command("start"))
async def cmd_start(message: types.Message):
    user = message.from_user
    user_id = user.id
    username = user.username
    first_name = user.first_name
    last_name = user.last_name
    
    # Берем стандартный языковой код Телеграма у юзера (обычно 'ru', 'en' или 'uz')
    # Если язык в ТГ другой (например 'tr'), ставим базовый 'ru'
    default_lang = user.language_code if user.language_code in ["uz", "ru", "en"] else "ru"
    is_premium = user.is_premium or False

    try:
        async with aiosqlite.connect('database.db') as db:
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
            
            # 2. Достаем актуальный язык (если он уже менял его кнопками, вернется выбранный им язык)
            async with db.execute("SELECT language_code FROM tg_users WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                user_lang = row[0] if (row and row[0]) else default_lang

            # 3. Достаем всех пользователей для вывода в консоль (как вы просили)
            # async with db.execute("SELECT * FROM tg_users") as all_cursor:
            #     all_users = await all_cursor.fetchall()
            #     print("--- База данных пользователей ---")
            #     print(all_users)

        # 4. Отправляем локализованное приветствие
        text_provider = config.LOCALIZATION[user_lang]
        await message.answer(text_provider["start_text"])
                
    except Exception as e:
        logging.error(f"Ошибка в cmd_start: {e}")
        # Запасной вариант ответа, если БД сломалась
        await message.answer("Salom! / Привет! / Hello!")

@user_router.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer("Просто напиши название фильма")

# КОМАНДА /language
@user_router.message(Command("language"))
async def cmd_language(message: Message):
    user_id = message.from_user.id
    
    # Получаем текущий язык пользователя из БД, чтобы показать меню на правильном языке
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
# ОБРАБОТКА НАЖАТИЯ НА КНОПКУ СМЕНЫ ЯЗЫКА 
@user_router.callback_query(F.data.startswith("setlang_"))
async def process_set_language(callback: CallbackQuery):
    chosen_lang = callback.data.split("_")[1]  # 'uz', 'ru' или 'en'
    user_id = callback.from_user.id  # ID того, кто нажал на кнопку
    
    # ОБНОВЛЯЕМ ЯЗЫК В БАЗЕ ДАННЫХ И СРАЗУ ПОЛУЧАЕМ ОБНОВЛЕННУЮ СТРОКУ
    async with aiosqlite.connect('database.db') as db:
        # 1. Обновляем данные
        await db.execute("""
            UPDATE tg_users 
            SET language_code = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE user_id = ?
        """, (chosen_lang, user_id))
        await db.commit()
        
        # 2. Делаем выборку всей строки пользователя
        async with db.execute("SELECT * FROM tg_users WHERE user_id = ?", (user_id,)) as cursor:
            user_row = await cursor.fetchone()
            
            # 3. Печатаем в консоль в формате списка с кортежем, как вы просили:
            print([user_row])
    
    # Берем тексты локализации локально
    text_provider = config.LOCALIZATION[chosen_lang]
    
    await callback.answer()
    await callback.message.edit_text(text_provider["set_lang"])

# @user_router.message()
# async def echo(message: types.Message):
#     await message.answer(f"Ты написал:\n{message.text}")
#     print(echo.message)