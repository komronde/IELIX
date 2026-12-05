"""Server-to-server endpoints used by the Telegram bot. Protected by INTERNAL_API_KEY and
never exposed through the public reverse proxy."""
import hmac
import logging
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, Field
from sqlalchemy import select

from ..config import get_settings
from ..database import get_session
from ..deps import SessionDep, upsert_telegram_user
from ..models import User
from ..services.access import access_summary, api_error
from ..services.payments import confirm_payment, create_payment, invoice_text, validate_payment
from ..services.plans import get_plans, plan_public

log = logging.getLogger("ielix.internal")


async def require_internal_key(x_internal_key: Annotated[str | None, Header()] = None) -> None:
    expected = get_settings().internal_api_key
    if not x_internal_key or not hmac.compare_digest(x_internal_key.encode(), expected.encode()):
        raise api_error(401, "unauthorized", "Invalid internal key.")


router = APIRouter(prefix="/internal", tags=["internal"], dependencies=[Depends(require_internal_key)])


class RegisterBody(BaseModel):
    telegram_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    language_code: str | None = None


async def _user_by_telegram_id(session, telegram_id: int) -> User:
    user = (await session.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()
    if user is None:
        raise api_error(404, "user_not_found", "User is not registered yet.")
    return user


@router.post("/users/register")
async def register(body: RegisterBody, session: SessionDep):
    user = await upsert_telegram_user(
        session,
        {
            "id": body.telegram_id,
            "username": body.username,
            "first_name": body.first_name,
            "last_name": body.last_name,
            "language_code": body.language_code,
        },
    )
    return {"user_id": user.id, "access": await access_summary(session, user)}


@router.get("/users/{telegram_id}/status")
async def status(telegram_id: int, session: SessionDep):
    user = await _user_by_telegram_id(session, telegram_id)
    return {"full_name": user.full_name, "target_band": user.target_band, "access": await access_summary(session, user)}


@router.get("/plans")
async def plans():
    return {"plans": [plan_public(p) for p in get_plans().values()]}


class InvoiceBody(BaseModel):
    telegram_id: int
    plan: Literal["start", "pro", "vip"]


@router.post("/invoices")
async def create_invoice(body: InvoiceBody, session: SessionDep):
    user = await _user_by_telegram_id(session, body.telegram_id)
    payment, plan = await create_payment(session, user, body.plan)
    title, description = invoice_text(plan)
    return {"payload": payment.payload, "title": title, "description": description, "stars": payment.stars_amount}


class ValidateBody(BaseModel):
    payload: str = Field(max_length=128)
    telegram_id: int
    total_amount: int
    currency: str = Field(max_length=8)


@router.post("/payments/validate")
async def validate(body: ValidateBody, session: SessionDep):
    await validate_payment(session, body.payload, body.telegram_id, body.total_amount, body.currency)
    return {"ok": True}


class ConfirmBody(ValidateBody):
    telegram_payment_charge_id: str = Field(min_length=1, max_length=128)
    provider_payment_charge_id: str | None = Field(default=None, max_length=128)


@router.post("/payments/confirm")
async def confirm(body: ConfirmBody, session: SessionDep):
    payment, subscription = await confirm_payment(
        session,
        body.payload,
        body.telegram_id,
        body.total_amount,
        body.currency,
        body.telegram_payment_charge_id,
        body.provider_payment_charge_id,
    )
    log.info("Payment %s confirmed: plan=%s user=%s", payment.id, payment.plan, payment.user_id)
    return {
        "ok": True,
        "plan": subscription.plan,
        "starts_at": subscription.starts_at.isoformat(),
        "expires_at": subscription.expires_at.isoformat(),
    }
