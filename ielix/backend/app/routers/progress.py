from datetime import timedelta
from typing import Literal

from fastapi import APIRouter, Query
from sqlalchemy import func, select

from ..deps import CurrentUser, SessionDep
from ..models import Attempt, utcnow
from ..serializers import attempt_detail, attempt_summary
from ..services.access import api_error
from ..services.plans import MODULES

router = APIRouter(prefix="/api", tags=["progress"])


@router.get("/progress")
async def progress(user: CurrentUser, session: SessionDep):
    done = (Attempt.user_id == user.id) & (Attempt.status == "completed")

    rows = await session.execute(
        select(Attempt.module, func.count(Attempt.id), func.avg(Attempt.band), func.max(Attempt.band))
        .where(done)
        .group_by(Attempt.module)
    )
    stats = {m: {"attempts": 0, "average": None, "best": None, "latest": None} for m in MODULES}
    for module, count, avg, best in rows.all():
        if module in stats:
            stats[module].update(attempts=count, average=round(float(avg) * 2) / 2 if avg is not None else None, best=best)

    latest_rows = await session.execute(
        select(Attempt.module, Attempt.band, Attempt.created_at)
        .where(done)
        .order_by(Attempt.created_at.desc())
        .limit(200)
    )
    seen: set[str] = set()
    for module, band, _ in latest_rows.all():
        if module not in seen and module in stats:
            stats[module]["latest"] = band
            seen.add(module)

    trend_rows = (
        await session.execute(
            select(Attempt.id, Attempt.module, Attempt.band, Attempt.created_at)
            .where(done)
            .order_by(Attempt.created_at.desc())
            .limit(30)
        )
    ).all()
    trend = [
        {"id": i, "module": m, "band": b, "created_at": c.isoformat()} for i, m, b, c in reversed(trend_rows)
    ]

    # Activity: last 14 days and current streak (consecutive days with at least one attempt).
    since = utcnow() - timedelta(days=60)
    day_rows = await session.execute(
        select(func.date(Attempt.created_at), func.count(Attempt.id))
        .where(done, Attempt.created_at >= since)
        .group_by(func.date(Attempt.created_at))
    )
    per_day = {d: c for d, c in day_rows.all()}
    today = utcnow().date()
    streak = 0
    cursor = today if per_day.get(today) else today - timedelta(days=1)
    while per_day.get(cursor):
        streak += 1
        cursor -= timedelta(days=1)
    activity = [
        {"date": (today - timedelta(days=i)).isoformat(), "count": per_day.get(today - timedelta(days=i), 0)}
        for i in range(13, -1, -1)
    ]

    total = sum(s["attempts"] for s in stats.values())
    bands = [t["band"] for t in trend if t["band"] is not None]
    overall = round(sum(bands[-10:]) / len(bands[-10:]) * 2) / 2 if bands else None
    return {
        "total_attempts": total,
        "overall_recent_band": overall,
        "target_band": user.target_band,
        "streak_days": streak,
        "modules": stats,
        "trend": trend,
        "activity": activity,
    }


@router.get("/attempts")
async def list_attempts(
    user: CurrentUser,
    session: SessionDep,
    module: Literal["writing", "speaking", "reading", "listening"] | None = None,
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0, le=10000),
):
    cond = (Attempt.user_id == user.id) & (Attempt.status == "completed")
    if module:
        cond = cond & (Attempt.module == module)
    total = (await session.execute(select(func.count(Attempt.id)).where(cond))).scalar_one()
    rows = (
        await session.execute(select(Attempt).where(cond).order_by(Attempt.created_at.desc()).limit(limit).offset(offset))
    ).scalars().all()
    return {"total": total, "items": [attempt_summary(a) for a in rows]}


@router.get("/attempts/{attempt_id}")
async def get_attempt(attempt_id: int, user: CurrentUser, session: SessionDep):
    attempt = await session.get(Attempt, attempt_id)
    if attempt is None or attempt.user_id != user.id or attempt.status != "completed":
        raise api_error(404, "attempt_not_found", "Attempt not found.")
    return {"attempt": attempt_detail(attempt)}
