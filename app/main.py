import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from app.config import BOT_TOKEN
from app.database.session import (
    engine,
    init_db,
)
from app.handlers.history import (
    router as history_router,
)
from app.handlers.start import (
    router as start_router,
)
from app.handlers.word import (
    router as word_router,
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    ),
)


async def set_commands(bot: Bot) -> None:
    commands = [
        BotCommand(
            command="start",
            description="Запустити бота",
        ),
        BotCommand(
            command="word",
            description="Отримати нове слово",
        ),
        BotCommand(
            command="history",
            description="Історія слів",
        ),
    ]

    await bot.set_my_commands(commands)


async def main() -> None:
    await init_db()

    bot = Bot(token=BOT_TOKEN)
    dispatcher = Dispatcher()

    dispatcher.include_router(start_router)
    dispatcher.include_router(word_router)
    dispatcher.include_router(history_router)

    await set_commands(bot)

    try:
        logging.info("Bot started")

        await dispatcher.start_polling(bot)

    finally:
        await bot.session.close()
        await engine.dispose()

        logging.info("Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())