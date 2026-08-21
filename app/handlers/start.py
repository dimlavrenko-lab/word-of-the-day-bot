from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.database.repository import create_or_update_user
from app.database.session import async_session_factory


router = Router()


@router.message(CommandStart())
async def start_handler(
    message: Message,
) -> None:
    telegram_user = message.from_user

    if telegram_user is None:
        return

    async with async_session_factory() as session:
        await create_or_update_user(
            session=session,
            telegram_id=telegram_user.id,
            username=telegram_user.username,
        )

    await message.answer(
        "Привіт!\n\n"
        "Я бот 'Слово дня'\n"
        "Допоможу поповнювати словниковий запас англійської\n\n"
        "/word - отримати нове слово\n"
        "/history - переглянути історію слів"
    )