# config.py

import os
from dotenv import load_dotenv

# Пытаемся загрузить .env, если он есть (для ПК). 
# Если его нет (как на сервере), ignore_errors=True не даст коду запнуться
load_dotenv(override=True)

# Считываем переменные. Если os.getenv вернул None, значит Railway еще не применил переменные
BOT_TOKEN = os.getenv("BOT_TOKEN")
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE_URL = os.getenv("TMDB_BASE_URL")

# Для полной уверенности: если после load_dotenv() переменная осталась пустой,
# мы жестко берем её напрямую из окружения среды Railway
if not BOT_TOKEN:
    import environ
    BOT_TOKEN = os.environ.get("BOT_TOKEN")
    TMDB_API_KEY = os.environ.get("TMDB_API_KEY")
    TMDB_BASE_URL = os.environ.get("TMDB_BASE_URL")


USER_LANGUAGE_PREFERENCE = "uz"

LOCALIZATION = {
    "uz": {
        "start_text": "Salom!\n\nMenga kino nomini yuboring.\nMisol:\nInterstellar, Avatar, Batman",
        "set_lang": "🇺🇿 Til muvaffaqiyatli o'rnatildi! Endi kino nomini yuborishingiz mumkin.",
        "choose_lang": "🌍 Iltimos, tilingizni tanlang:",
        "searching": "🔍 Qidirilmoqda...",
        "invalid": "❗ Noto‘g‘ri nom",
        "not_found": "❌ Kino topilmadi.\nIltimos boshqa nom kiriting.",
        "results": "🍿 <b>Topilgan natijalar:</b>",
        "choose": "👇 Kerakli kinoni tanlang:",
        "loading": "Yuklanmoqda...",
        "error": "⚠️ Server bilan bog’lanishda xatolik.",
        "detail_error": "⚠️ Detallarni yuklashda xatolik yuz berdi.",
        "caption": "🎬 Nomi: <b>{title}</b>\n🌍 Original nomi: {original_title}\n⭐ Reyting: {rating_str}\n📅 Chiqqan sana: {release_date}\n⏱ Davomiyligi: {runtime} daqiqa\n🎭 Janrlar: {genres}\n🌎 Davlat: {country}\n💰 Byudjet: {budget_str}\n💵 Daromad: {revenue_str}\n\n📝 Tavsif:\n{overview}"
    },
    "ru": {
        "start_text": "Привет!\n\nОтправьте мне название фильма.\nПример:\nИнтерстеллар, Аватар, Бэтмен",
        "set_lang": "🇷🇺 Язык успешно установлен! Теперь вы можете отправить название фильма.",
        "choose_lang": "🌍 Пожалуйста, выберите язык:",
        "searching": "🔍 Ищу...",
        "invalid": "❗ Некорректное название",
        "not_found": "❌ Фильм не найден.\nПожалуйста, введите другое название.",
        "results": "🍿 <b>Найденные результаты:</b>",
        "choose": "👇 Выберите нужный фильм:",
        "loading": "Загрузка...",
        "error": "⚠️ Ошибка связи с сервером.",
        "detail_error": "⚠️ Произошла ошибка при загрузке деталей.",
        "caption": "🎬 Название: <b>{title}</b>\n🌍 Оригинальное: {original_title}\n⭐ Рейтинг: {rating_str}\n📅 Дата выхода: {release_date}\n⏱ Длительность: {runtime} мин.\n🎭 Жанры: {genres}\n🌎 Страна: {country}\n💰 Бюджет: {budget_str}\n💵 Сборы: {revenue_str}\n\n📝 Описание:\n{overview}"
    },
    "en": {
        "start_text": "Hello!\n\nSend me a movie name.\nExample:\nInterstellar, Avatar, Batman",
        "set_lang": "🇺🇸 Language successfully set! Now you can send a movie name.",
        "choose_lang": "🌍 Please, choose your language:",
        "searching": "🔍 Searching...",
        "invalid": "❗ Invalid name",
        "not_found": "❌ Movie not found.\nPlease enter another name.",
        "results": "🍿 <b>Found results:</b>",
        "choose": "👇 Choose the movie:",
        "loading": "Loading...",
        "error": "⚠️ Server connection error.",
        "detail_error": "⚠️ Error occurred while loading details.",
        "caption": "🎬 Title: <b>{title}</b>\n🌍 Original Title: {original_title}\n⭐ Rating: {rating_str}\n📅 Release Date: {release_date}\n⏱ Runtime: {runtime} min.\n🎭 Genres: {genres}\n🌎 Country: {country}\n💰 Budget: {budget_str}\n💵 Revenue: {revenue_str}\n\n📝 Overview:\n{overview}"
    }
}