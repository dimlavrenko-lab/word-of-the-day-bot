from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import User, Word


async def create_or_update_user(
    session: AsyncSession,
    telegram_id: int,
    username: str | None,
) -> User:
    result = await session.execute(
        select(User).where(
            User.telegram_id == telegram_id
        )
    )

    user = result.scalar_one_or_none()

    if user is None:
        user = User(
            telegram_id=telegram_id,
            username=username,
        )

        session.add(user)

    else:
        user.username = username

    await session.commit()
    await session.refresh(user)

    return user


async def get_user_by_telegram_id(
    session: AsyncSession,
    telegram_id: int,
) -> User | None:
    result = await session.execute(
        select(User).where(
            User.telegram_id == telegram_id
        )
    )

    return result.scalar_one_or_none()


async def get_user_words(
    session: AsyncSession,
    telegram_id: int,
) -> list[str]:
    statement = (
        select(Word.word)
        .join(User)
        .where(User.telegram_id == telegram_id)
        .order_by(Word.created_at)
    )

    result = await session.execute(statement)

    return list(result.scalars().all())


async def save_word(
    session: AsyncSession,
    user: User,
    word: str,
    translation: str,
    example: str,
) -> Word:
    db_word = Word(
        user_id=user.id,
        word=word.lower().strip(),
        translation=translation.strip(),
        example=example.strip(),
    )

    session.add(db_word)

    try:
        await session.commit()

    except IntegrityError:
        await session.rollback()
        raise

    await session.refresh(db_word)

    return db_word


async def get_history(
    session: AsyncSession,
    telegram_id: int,
    limit: int = 50,
) -> list[Word]:
    statement = (
        select(Word)
        .join(User)
        .where(User.telegram_id == telegram_id)
        .order_by(Word.created_at.desc())
        .limit(limit)
    )

    result = await session.execute(statement)

    return list(result.scalars().all())