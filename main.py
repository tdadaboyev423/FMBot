import asyncio
import os
import aiosqlite
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

import config
from commands import user_router
from handl import movie_router

# Берём путь к базе: из переменных Railway или локальный database.db
DB_PATH = os.getenv("DATABASE_URL", "database.db")

# Функция автоматического создания таблицы при старте
async def init_db():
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
    print("=== БАЗА ДАННЫХ И ТАБЛИЦА TG_USERS ПРОВЕРЕНЫ ===")

async def set_main_menu(bot: Bot):
    main_menu_commands = [
        BotCommand(command="start", description="Start the bot / Restart"),
        BotCommand(command="help", description="Help and guide"),
        BotCommand(command="language", description="Change language")
    ]
    await bot.set_my_commands(main_menu_commands)

async def main():
    # 1. Сначала ГАРАНТИРОВАННО создаем таблицу
    await init_db()

    # 2. Инициализируем бота и диспетчер
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()

    # Подключаем роутеры
    dp.include_router(user_router)
    dp.include_router(movie_router)

    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print('Бот закрыт')