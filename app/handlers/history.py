from html import escape

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.database.repository import get_history
from app.database.session import async_session_factory


router = Router()


@router.message(Command("history"))
async def history_handler(
    message: Message,
) -> None:
    telegram_user = message.from_user

    if telegram_user is None:
        return

    async with async_session_factory() as session:
        history = await get_history(
            session=session,
            telegram_id=telegram_user.id,
        )

    if not history:
        await message.answer(
            "Історія поки порожня.\n\n"
            "Використайте /word, щоб отримати перше слово."
        )
        return

    lines = ["<b>Ваша історія слів:</b>\n"]

    for index, word in enumerate(
        history,
        start=1,
    ):
        safe_word = escape(word.word)
        safe_translation = escape(word.translation)

        lines.append(
            f"{index}. <b>{safe_word}</b> — "
            f"{safe_translation}"
        )

    text = "\n".join(lines)

    await message.answer(
        text,
        parse_mode="HTML",
    )