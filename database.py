import sqlite3
from aiogram import Router, F
from aiogram.types import Message

lgrouter = Router()


@lgrouter.message(F.text == "/start")
async def cmd_start(message: Message):
    user = message.from_user

    user_id = user.id
    username = user.username
    first_name = user.first_name
    last_name = user.last_name
    language_code = user.language_code
    is_premium = user.is_premium or False

    # 1. Подключаемся к базе данных
    db = sqlite3.connect('database.db')
    c = db.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS tg_users (
    -- В SQLite BIGINT автоматически превращается в INTEGER, это нормально
    user_id INTEGER PRIMARY KEY,
    
    username VARCHAR(32) DEFAULT NULL,
    first_name VARCHAR(64) NOT NULL,
    last_name VARCHAR(64) DEFAULT NULL,
    language_code VARCHAR(10) DEFAULT NULL,
    is_premium BOOLEAN DEFAULT FALSE,
    phone_number VARCHAR(20) DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)""")

    # 2. Выполняем UPSERT запрос
    c.execute("""
        INSERT INTO tg_users (user_id, username, first_name, last_name, language_code, is_premium)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            username = excluded.username,
            first_name = excluded.first_name,
            last_name = excluded.last_name,
            language_code = excluded.language_code,
            is_premium = excluded.is_premium,
            updated_at = CURRENT_TIMESTAMP
    """, (user_id, username, first_name, last_name, language_code, is_premium))

    c.execute("SELECT * FROM tg_users")
    print(c.fetchall())

    # 3. Сохраняем изменения и закрываем соединение
    db.commit()
    db.close()

    await message.answer(f"Привет, {first_name}! Твой профиль успешно обновлен в базе данных.")

