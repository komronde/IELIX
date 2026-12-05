"""Profile, access status, free trial and Stars checkout."""
from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select

from ..config import get_settings
from ..deps import CurrentUser, SessionDep
from ..models import User, utcnow
from ..serializers import user_public
from ..services.access import access_summary, api_error, get_access
from ..services.payments import create_invoice_link, create_payment
from ..services.plans import get_plans, plan_public

router = APIRouter(prefix="/api", tags=["account"])


class ProfileUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=80)
    target_band: float = Field(ge=4.0, le=9.0)
    exam_type: Literal["academic", "general"]
    exam_date: date | None = None
    native_language: str | None = Field(default=None, max_length=40)

    @field_validator("full_name", "native_language")
    @classmethod
    def _strip(cls, v: str | None) -> str | None:
        return v.strip() if isinstance(v, str) else v

    @field_validator("target_band")
    @classmethod
    def _half_steps(cls, v: float) -> float:
        if round(v * 2) != v * 2:
            raise ValueError("target band must use 0.5 steps")
        return v

    @field_validator("exam_date")
    @classmethod
    def _future(cls, v: date | None) -> date | None:
        if v is not None and (v < date.today() or v > date.today() + timedelta(days=900)):
            raise ValueError("exam date must be in the future (within ~2.5 years)")
        return v


async def _me_payload(session, user: User) -> dict:
    return {
        "user": user_public(user),
        "access": await access_summary(session, user),
        "plans": [plan_public(p) for p in get_plans().values()],
    }


@router.get("/me")
async def me(user: CurrentUser, session: SessionDep):
    return await _me_payload(session, user)


@router.put("/profile")
async def update_profile(body: ProfileUpdate, user: CurrentUser, session: SessionDep):
    user.full_name = body.full_name
    user.target_band = body.target_band
    user.exam_type = body.exam_type
    user.exam_date = body.exam_date
    user.native_language = body.native_language or None
    user.onboarded = True
    session.add(user)
    await session.commit()
    return await _me_payload(session, user)


@router.post("/billing/trial")
async def start_trial(user: CurrentUser, session: SessionDep):
    """Start the one-time free trial. Row-locked so it can never be started twice."""
    row = (await session.execute(select(User).where(User.id == user.id).with_for_update())).scalar_one()
    if row.trial_started_at is not None:
        await session.rollback()
        raise api_error(409, "trial_already_used", "The free trial can only be used once per account.")
    if (await get_access(session, row)).active:
        await session.rollback()
        raise api_error(409, "already_subscribed", "You already have an active subscription.")
    now = utcnow()
    row.trial_started_at = now
    row.trial_ends_at = now + timedelta(hours=get_settings().trial_hours)
    await session.commit()
    return await _me_payload(session, row)


class InvoiceRequest(BaseModel):
    plan: Literal["start", "pro", "vip"]


@router.post("/billing/invoice")
async def create_invoice(body: InvoiceRequest, user: CurrentUser, session: SessionDep):
    payment, plan = await create_payment(session, user, body.plan)
    link = await create_invoice_link(payment, plan)
    return {"invoice_link": link, "plan": plan.code, "stars": payment.stars_amount}


@router.get("/billing/plans")
async def plans(user: CurrentUser):
    return {"plans": [plan_public(p) for p in get_plans().values()]}
