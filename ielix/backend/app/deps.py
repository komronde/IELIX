from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from .config import get_settings
from .database import get_session
from .models import User, utcnow
from .security import InitDataError, verify_init_data
from .services.access import api_error

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def _clip(value, length: int):
    if value is None:
        return None
    return str(value)[:length]


async def upsert_telegram_user(session: AsyncSession, tg: dict) -> User:
    """Register the user on first contact, refresh Telegram profile data afterwards."""
    now = utcnow()
    values = {
        "telegram_id": int(tg["id"]),
        "username": _clip(tg.get("username"), 64),
        "first_name": _clip(tg.get("first_name"), 128),
        "last_name": _clip(tg.get("last_name"), 128),
        "language_code": _clip(tg.get("language_code"), 16),
        "photo_url": _clip(tg.get("photo_url"), 512),
        "last_seen_at": now,
    }
    stmt = (
        pg_insert(User)
        .values(**values, created_at=now, exam_type="academic", onboarded=False)
        .on_conflict_do_update(index_elements=[User.telegram_id], set_=values)
        .returning(User)
        .execution_options(populate_existing=True)
    )
    user = (await session.execute(stmt)).scalar_one()
    await session.commit()
    return user


async def current_user(session: SessionDep, authorization: Annotated[str | None, Header()] = None) -> User:
    """Authenticate the request from the Telegram initData sent as `Authorization: tma <initData>`."""
    if not authorization or not authorization[:4].lower() == "tma ":
        raise api_error(401, "unauthorized", "Open IELIX from Telegram to sign in.")
    settings = get_settings()
    try:
        tg = verify_init_data(authorization[4:].strip(), settings.bot_token, settings.init_data_max_age)
    except InitDataError as exc:
        raise api_error(401, "invalid_init_data", f"Telegram session is invalid or expired: {exc}.") from exc
    if tg.get("is_bot"):
        raise api_error(403, "bots_not_allowed", "Bots cannot use this service.")
    return await upsert_telegram_user(session, tg)


CurrentUser = Annotated[User, Depends(current_user)]
