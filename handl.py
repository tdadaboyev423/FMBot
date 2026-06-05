import os
import logging
import aiosqlite  # Асинхронная библиотека для работы с SQLite
from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.exceptions import TelegramBadRequest

from TMDBAPI import tmdb_service
import config

movie_router = Router()

# Динамический путь: на сервере Railway прочитает переменную, на ПК создаст локально
DB_PATH = os.getenv("DATABASE_URL", "database.db")

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---

# Функция для получения языка конкретного пользователя из БД
async def get_user_language(user_id: int) -> str:
    try:
        # ИСПРАВЛЕНО: Используем DB_PATH вместо жестко зашитой строки
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute("SELECT language_code FROM tg_users WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                # Если пользователь есть в БД и у него указан язык, возвращаем его
                if row and row[0]:
                    return row[0]
    except Exception as e:
        logging.error(f"Ошибка при получении языка из БД для пользователя {user_id}: {e}")
    
    # Если пользователя нет в базе или произошла ошибка, возвращаем язык по умолчанию
    return "ru" 

def get_tmdb_lang_code(bot_lang: str) -> str:
    mapping = {"uz": "uz-UZ", "ru": "ru-RU", "en": "en-US"}
    return mapping.get(bot_lang, "ru-RU")

def get_rating_emoji(vote_average, lang: str) -> str:
    try:
        rating = float(vote_average)
        if rating >= 8.0:
            return f"{rating}/10 ⭐ Ajoyib" if lang == "uz" else (f"{rating}/10 ⭐ Отлично" if lang == "ru" else f"{rating}/10 ⭐ Excellent")
        elif rating >= 6.0:
            return f"{rating}/10 👍 Yaxshi" if lang == "uz" else (f"{rating}/10 👍 Хорошо" if lang == "ru" else f"{rating}/10 👍 Good")
        else:
            return f"{rating}/10 👎 Past baholangan" if lang == "uz" else (f"{rating}/10 👎 Низкий рейтинг" if lang == "ru" else f"{rating}/10 👎 Low rating")
    except (ValueError, TypeError):
        return "—"


# --- ПОИСК ФИЛЬМА ---
@movie_router.message()
async def search_movie(message: Message):
    query = message.text.strip()
    user_id = message.from_user.id
    
    # 1. Получаем язык ИМЕННО ЭТОГО пользователя из базы данных
    user_lang = await get_user_language(user_id)
    text_provider = config.LOCALIZATION[user_lang]
    
    if len(query) < 2:
        await message.answer(text_provider["invalid"])
        return

    search_msg = await message.answer(text_provider["searching"])

    try:
        tmdb_lang = get_tmdb_lang_code(user_lang)
        movies_list = await tmdb_service._search_movie(query, lang=tmdb_lang)
        
        if not movies_list:
            try:
                await search_msg.delete()
            except TelegramBadRequest:
                pass
                
            await message.answer(text_provider["not_found"])
            return

        top_movies = movies_list[:5]
        buttons = []
        text_message = f"{text_provider['results']}\n\n"
        
        for index, movie in enumerate(top_movies, start=1):
            title = movie.get("title", "—")
            release_date = movie.get("release_date", "")
            year = f" ({release_date[:4]})" if release_date else ""
            movie_id = movie.get("id")
            
            text_message += f"{index}. {title}{year}\n"
            
            buttons.append([
                InlineKeyboardButton(
                    text=f"{index}. {title}{year}", 
                    callback_data=f"mov_{movie_id}"
                )
            ])
            
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        
        try:
            await search_msg.delete()
        except TelegramBadRequest:
            pass
        
        await message.answer(
            text=text_message + f"\n{text_provider['choose']}", 
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    except Exception as e:
        logging.exception(e)
        try:
            await search_msg.delete()
        except TelegramBadRequest:
            pass
        await message.answer(text_provider["error"])


# --- ВЫВОД ДЕТАЛЕЙ ФИЛЬМА ---
@movie_router.callback_query(F.data.startswith("mov_"))
async def movie_callback(callback: CallbackQuery):
    movie_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    
    # 2. Получаем язык пользователя из базы данных при клике на кнопку
    user_lang = await get_user_language(user_id)
    text_provider = config.LOCALIZATION[user_lang]
    
    await callback.answer(text_provider["loading"])
    
    try:
        tmdb_lang = get_tmdb_lang_code(user_lang)
        # ИСПРАВЛЕНО: Если метод твоего сервиса это поддерживает, отправляй `append_to_response="videos"`
        movie_detail = await tmdb_service._get_movie_details(movie_id, lang=tmdb_lang)
        
        if not movie_detail:
            await callback.message.answer(text_provider["not_found"])
            return

        title = movie_detail.get("title", "—")
        original_title = movie_detail.get("original_title", "—")
        
        vote_average = movie_detail.get("vote_average")
        rating_str = get_rating_emoji(vote_average, user_lang)
        
        release_date = movie_detail.get("release_date", "—")
        runtime = movie_detail.get("runtime", "—")
        
        genres_list = movie_detail.get("genres", [])
        genres = ", ".join([g["name"] for g in genres_list]) if genres_list else "—"
        
        countries = movie_detail.get("production_countries", [])
        country = countries[0]["name"] if countries else "—"
        
        budget = movie_detail.get("budget")
        revenue = movie_detail.get("revenue")
        
        # Динамическая подгрузка заглушки описания на основе языка из БД
        overview = movie_detail.get("overview") or (
            "Текст отсутствует." if user_lang == "ru" else 
            ("Tavsif mavjud emas." if user_lang == "uz" else "No overview available.")
        )

        budget_str = f"${budget:,}" if budget and budget > 0 else "—"
        revenue_str = f"${revenue:,}" if revenue and revenue > 0 else "—"

        caption = text_provider["caption"].format(
            title=title,
            original_title=original_title,
            rating_str=rating_str,
            release_date=release_date,
            runtime=runtime,
            genres=genres,
            country=country,
            budget_str=budget_str,
            revenue_str=revenue_str,
            overview=overview
        )

        poster_path = movie_detail.get("poster_path")
        if poster_path:
            poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
            try:
                await callback.message.answer_photo(photo=poster_url, caption=caption, parse_mode="HTML")
            except TelegramBadRequest:
                await callback.message.answer(caption, parse_mode="HTML")
        else:
            await callback.message.answer(caption, parse_mode="HTML")

        # Получение трейлера
        videos = movie_detail.get("videos", {}).get("results", [])
        for video in videos:
            if video.get("type") == "Trailer" and video.get("site") == "YouTube":
                trailer_url = f"https://www.youtube.com/watch?v={video['key']}"
                await callback.message.answer(f"🎥 Trailer / Трейлер:\n{trailer_url}", parse_mode="HTML")
                break

        try:
            await callback.message.delete()
        except TelegramBadRequest:
            pass

    except Exception as e:
        logging.exception(e)
        await callback.message.answer(text_provider["detail_error"])