# main.py
import asyncio
from aiogram import Bot, Dispatcher

import config
from commands import user_router
from handl import movie_router


async def main():
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()

    # dp.include_router(lgrouter)
    dp.include_router(user_router)
    dp.include_router(movie_router)


    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print('Бот закрыт')