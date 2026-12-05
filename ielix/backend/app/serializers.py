from .models import Attempt, User


def user_public(user: User) -> dict:
    return {
        "id": user.id,
        "telegram_id": user.telegram_id,
        "username": user.username,
        "first_name": user.first_name,
        "full_name": user.full_name,
        "photo_url": user.photo_url,
        "target_band": user.target_band,
        "exam_type": user.exam_type,
        "exam_date": user.exam_date.isoformat() if user.exam_date else None,
        "native_language": user.native_language,
        "onboarded": user.onboarded,
        "trial_started_at": user.trial_started_at.isoformat() if user.trial_started_at else None,
        "created_at": user.created_at.isoformat(),
    }


def attempt_summary(a: Attempt) -> dict:
    return {
        "id": a.id,
        "module": a.module,
        "variant": a.variant,
        "title": a.title,
        "status": a.status,
        "band": a.band,
        "access_source": a.access_source,
        "created_at": a.created_at.isoformat(),
        "completed_at": a.completed_at.isoformat() if a.completed_at else None,
    }


def attempt_detail(a: Attempt) -> dict:
    return {**attempt_summary(a), "input": a.input, "result": a.result}
