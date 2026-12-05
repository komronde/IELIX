"""Telegram Stars (XTR) payment lifecycle: create -> validate (pre-checkout) -> confirm (successful_payment)."""
import logging
import secrets
from datetime import timedelta

import httpx
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import get_settings
from ..models import Payment, Subscription, User, utcnow
from .access import api_error
from .plans import Plan, get_plans

log = logging.getLogger("ielix.payments")

CURRENCY = "XTR"


def invoice_text(plan: Plan) -> tuple[str, str]:
    days = get_settings().plan_duration_days
    title = f"IELIX {plan.name}"
    description = f"{plan.name} plan for {days} days. {plan.tagline}. " + ", ".join(plan.highlights[:3]) + "."
    return title[:32], description[:255]


async def create_payment(session: AsyncSession, user: User, plan_code: str) -> tuple[Payment, Plan]:
    plan = get_plans().get(plan_code)
    if plan is None:
        raise api_error(400, "unknown_plan", "Unknown plan.")
    payment = Payment(
        user_id=user.id,
        plan=plan.code,
        payload="ix_" + secrets.token_urlsafe(18),
        stars_amount=plan.stars,
        currency=CURRENCY,
        status="pending",
    )
    session.add(payment)
    await session.commit()
    return payment, plan


async def create_invoice_link(payment: Payment, plan: Plan) -> str:
    """Create a Stars invoice link through the Bot API (used by the Mini App via WebApp.openInvoice)."""
    settings = get_settings()
    title, description = invoice_text(plan)
    body = {
        "title": title,
        "description": description,
        "payload": payment.payload,
        "provider_token": "",
        "currency": CURRENCY,
        "prices": [{"label": title, "amount": payment.stars_amount}],
    }
    url = f"https://api.telegram.org/bot{settings.bot_token}/createInvoiceLink"
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(url, json=body)
        data = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        log.error("createInvoiceLink transport error: %r", exc)
        raise api_error(502, "invoice_failed", "Could not create the invoice. Please try again.") from exc
    if not data.get("ok") or not data.get("result"):
        log.error("createInvoiceLink rejected: %s", data)
        raise api_error(502, "invoice_failed", "Could not create the invoice. Please try again.")
    return data["result"]


async def _load_payment(session: AsyncSession, payload: str, telegram_id: int, lock: bool) -> tuple[Payment, User]:
    stmt = select(Payment).where(Payment.payload == payload)
    if lock:
        stmt = stmt.with_for_update()
    payment = (await session.execute(stmt)).scalar_one_or_none()
    if payment is None:
        raise api_error(404, "payment_not_found", "Unknown payment.")
    user = await session.get(User, payment.user_id)
    if user is None or user.telegram_id != telegram_id:
        raise api_error(403, "payment_user_mismatch", "Payment does not belong to this user.")
    return payment, user


async def validate_payment(session: AsyncSession, payload: str, telegram_id: int, amount: int, currency: str) -> Payment:
    payment, _ = await _load_payment(session, payload, telegram_id, lock=False)
    if payment.status == "paid":
        raise api_error(409, "already_paid", "This invoice has already been paid.")
    if currency != CURRENCY or amount != payment.stars_amount:
        raise api_error(400, "amount_mismatch", "Invoice amount mismatch.")
    return payment


async def confirm_payment(
    session: AsyncSession,
    payload: str,
    telegram_id: int,
    amount: int,
    currency: str,
    charge_id: str,
    provider_charge_id: str | None,
) -> tuple[Payment, Subscription]:
    """Idempotently mark a payment as paid and activate the subscription."""
    payment, user = await _load_payment(session, payload, telegram_id, lock=True)

    existing = (
        await session.execute(select(Subscription).where(Subscription.payment_id == payment.id))
    ).scalar_one_or_none()
    if payment.status == "paid" and existing is not None:
        if payment.telegram_payment_charge_id != charge_id:
            raise api_error(409, "already_paid", "This invoice has already been paid.")
        return payment, existing

    if currency != CURRENCY or amount != payment.stars_amount:
        log.error("Amount mismatch on confirm: payment=%s amount=%s currency=%s", payment.id, amount, currency)
        raise api_error(400, "amount_mismatch", "Invoice amount mismatch.")

    plan = get_plans().get(payment.plan)
    if plan is None:
        raise api_error(400, "unknown_plan", "Unknown plan.")

    await session.execute(select(func.pg_advisory_xact_lock(user.id)))
    now = utcnow()
    days = get_settings().plan_duration_days

    current = (
        await session.execute(
            select(Subscription).where(
                Subscription.user_id == user.id, Subscription.status == "active", Subscription.expires_at > now
            )
        )
    ).scalars().all()

    if current and all(s.plan == plan.code for s in current):
        starts_at = max(s.expires_at for s in current)  # renewal: queue after the current period
    else:
        for sub in current:  # plan change: the new plan takes effect immediately
            sub.status = "replaced"
            sub.expires_at = min(sub.expires_at, now)
        starts_at = now

    subscription = Subscription(
        user_id=user.id,
        plan=plan.code,
        status="active",
        starts_at=starts_at,
        expires_at=starts_at + timedelta(days=days),
        payment_id=payment.id,
    )
    payment.status = "paid"
    payment.paid_at = now
    payment.telegram_payment_charge_id = charge_id
    payment.provider_payment_charge_id = provider_charge_id
    session.add(subscription)
    try:
        await session.commit()
    except Exception as exc:  # unique violation on charge id etc.
        await session.rollback()
        log.exception("confirm_payment commit failed")
        raise HTTPException(status_code=409, detail={"code": "payment_conflict", "message": "Payment already processed."}) from exc
    return payment, subscription
