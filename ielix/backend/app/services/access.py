"""Server-side enforcement of trial, subscription and quota rules.

Every endpoint that serves paid content or consumes AI/quiz attempts must go through
`require_access` (read access) or `reserve_attempt` (consumption). The client is never trusted.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import get_settings
from ..models import Attempt, Subscription, User, utcnow
from .plans import MODULES, TRIAL_LIMITS, TRIAL_MODEL_ANSWER, get_plans

PENDING_GRACE = timedelta(minutes=5)  # pending attempts older than this stop counting


@dataclass
class Access:
    source: str  # "none" | "trial" | "start" | "pro" | "vip"
    expires_at: datetime | None
    period_start: datetime | None
    limits: dict[str, int | None]
    model_answer: bool
    vip_model: bool

    @property
    def active(self) -> bool:
        return self.source != "none"

    @property
    def is_trial(self) -> bool:
        return self.source == "trial"


NO_ACCESS = Access("none", None, None, {m: 0 for m in MODULES}, False, False)


def api_error(status: int, code: str, message: str, **extra) -> HTTPException:
    return HTTPException(status_code=status, detail={"code": code, "message": message, **extra})


async def get_access(session: AsyncSession, user: User, now: datetime | None = None) -> Access:
    now = now or utcnow()
    sub = (
        await session.execute(
            select(Subscription)
            .where(
                Subscription.user_id == user.id,
                Subscription.status == "active",
                Subscription.starts_at <= now,
                Subscription.expires_at > now,
            )
            .order_by(Subscription.starts_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if sub is not None:
        plan = get_plans().get(sub.plan)
        if plan is not None:
            return Access(plan.code, sub.expires_at, sub.starts_at, dict(plan.limits), plan.model_answer, plan.vip_model)

    if user.trial_started_at and user.trial_ends_at and user.trial_ends_at > now:
        return Access("trial", user.trial_ends_at, user.trial_started_at, dict(TRIAL_LIMITS), TRIAL_MODEL_ANSWER, False)

    return NO_ACCESS


def _counted_filter(now: datetime):
    return or_(
        Attempt.status == "completed",
        (Attempt.status == "pending") & (Attempt.created_at > now - PENDING_GRACE),
    )


async def usage_counts(session: AsyncSession, user: User, access: Access, now: datetime | None = None) -> dict[str, int]:
    now = now or utcnow()
    counts = {m: 0 for m in MODULES}
    if access.period_start is None:
        return counts
    rows = await session.execute(
        select(Attempt.module, func.count(Attempt.id))
        .where(Attempt.user_id == user.id, Attempt.created_at >= access.period_start, _counted_filter(now))
        .group_by(Attempt.module)
    )
    for module, count in rows.all():
        if module in counts:
            counts[module] = count
    return counts


async def access_summary(session: AsyncSession, user: User) -> dict:
    now = utcnow()
    access = await get_access(session, user, now)
    used = await usage_counts(session, user, access, now)
    settings = get_settings()
    trial_available = user.trial_started_at is None
    paid_until = (
        await session.execute(
            select(func.max(Subscription.expires_at)).where(
                Subscription.user_id == user.id, Subscription.status == "active", Subscription.expires_at > now
            )
        )
    ).scalar_one_or_none()
    return {
        "state": access.source,  # none | trial | start | pro | vip
        "active": access.active,
        "expires_at": access.expires_at.isoformat() if access.expires_at else None,
        # End of the last paid period, including renewals queued behind the current one.
        "paid_until": paid_until.isoformat() if paid_until else None,
        "seconds_left": max(0, int((access.expires_at - now).total_seconds())) if access.expires_at else 0,
        "trial_available": trial_available,
        "trial_used": not trial_available,
        "trial_hours": settings.trial_hours,
        "limits": access.limits,
        "used": used,
        "model_answer": access.model_answer,
    }


async def require_access(session: AsyncSession, user: User) -> Access:
    access = await get_access(session, user)
    if not access.active:
        if user.trial_started_at is None:
            raise api_error(402, "trial_available", "Start your free 24-hour trial or choose a plan to continue.")
        raise api_error(402, "subscription_required", "Your access has expired. Choose a plan to continue.")
    return access


async def reserve_attempt(
    session: AsyncSession,
    user: User,
    module: str,
    variant: str,
    title: str,
    input_data: dict,
) -> tuple[Attempt, Access]:
    """Atomically check access + quota and insert a pending attempt.

    A per-user advisory lock serialises concurrent requests so quotas cannot be bypassed
    by firing parallel requests. The lock is released on commit.
    """
    await session.execute(select(func.pg_advisory_xact_lock(user.id)))
    now = utcnow()
    access = await get_access(session, user, now)
    if not access.active:
        await session.rollback()
        if user.trial_started_at is None:
            raise api_error(402, "trial_available", "Start your free 24-hour trial or choose a plan to continue.")
        raise api_error(402, "subscription_required", "Your access has expired. Choose a plan to continue.")

    limit = access.limits.get(module)
    if limit is not None:
        used = (await usage_counts(session, user, access, now)).get(module, 0)
        if used >= limit:
            await session.rollback()
            raise api_error(
                402,
                "quota_exceeded",
                f"You have used all {limit} {module} attempts included in your current access.",
                module=module,
                limit=limit,
            )

    attempt = Attempt(
        user_id=user.id,
        module=module,
        variant=variant,
        title=title[:200],
        status="pending",
        access_source=access.source,
        input=input_data,
        created_at=now,
    )
    session.add(attempt)
    await session.commit()
    return attempt, access


async def complete_attempt(session: AsyncSession, attempt: Attempt, result: dict, band: float | None) -> None:
    attempt.status = "completed"
    attempt.result = result
    attempt.band = band
    attempt.completed_at = datetime.now(timezone.utc)
    await session.commit()


async def fail_attempt(session: AsyncSession, attempt_id: int, error: str) -> None:
    """Mark an attempt as failed. Failed attempts do not count against the quota."""
    await session.rollback()
    await session.execute(
        update(Attempt)
        .where(Attempt.id == attempt_id)
        .values(status="failed", error=error[:1000], completed_at=datetime.now(timezone.utc))
    )
    await session.commit()
