import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy.exc import IntegrityError

from app.database.repository import (
    create_or_update_user,
    get_user_words,
    save_word,
)
from app.database.session import async_session_factory
from app.services.ai_service import (
    AIServiceError,
    ai_service,
)


logger = logging.getLogger(__name__)

router = Router()

MAX_GENERATION_ATTEMPTS = 3


@router.message(Command("word"))
async def word_handler(
    message: Message,
) -> None:
    telegram_user = message.from_user

    if telegram_user is None:
        return

    await message.answer("Шукаю нове слово...")

    async with async_session_factory() as session:
        user = await create_or_update_user(
            session=session,
            telegram_id=telegram_user.id,
            username=telegram_user.username,
        )

        previous_words = await get_user_words(
            session=session,
            telegram_id=telegram_user.id,
        )

        excluded_words = {
            word.lower()
            for word in previous_words
        }

        for _ in range(MAX_GENERATION_ATTEMPTS):
            try:
                generated = await ai_service.generate_word(
                    list(excluded_words)
                )

            except AIServiceError:
                logger.exception(
                    "AI service failed for user %s",
                    telegram_user.id,
                )

                await message.answer(
                    "AI-сервіс зараз недоступний.\n"
                    "Спробуйте ще раз трохи пізніше."
                )

                return

            normalized_word = (
                generated.word
                .strip()
                .lower()
            )

            if normalized_word in excluded_words:
                continue

            try:
                await save_word(
                    session=session,
                    user=user,
                    word=normalized_word,
                    translation=generated.translation,
                    example=generated.example,
                )

            except IntegrityError:
                excluded_words.add(normalized_word)
                continue

            await message.answer(
                "<b>Слово дня</b>\n\n"
                f"ENG: <b>{normalized_word}</b>\n"
                f"UA: {generated.translation}\n\n"
                f"Речення: <i>{generated.example}</i>",
                parse_mode="HTML",
            )

            return

    await message.answer(
        "Не вдалося згенерувати унікальне слово\n"
        "Спробуйте ще раз"
    )