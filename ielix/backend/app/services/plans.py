"""Static plan catalogue. Prices come from settings so they can be tuned without code changes."""
from dataclasses import dataclass, field

from ..config import get_settings

MODULES = ("writing", "speaking", "reading", "listening")


@dataclass(frozen=True)
class Plan:
    code: str
    name: str
    tagline: str
    stars: int
    limits: dict[str, int | None]  # per period; None = unlimited
    model_answer: bool
    vip_model: bool
    highlights: list[str] = field(default_factory=list)


# Quotas available during the one-time free trial.
TRIAL_LIMITS: dict[str, int | None] = {"writing": 2, "speaking": 2, "reading": 3, "listening": 3}
TRIAL_MODEL_ANSWER = False


def get_plans() -> dict[str, Plan]:
    s = get_settings()
    return {
        "start": Plan(
            code="start",
            name="Start",
            tagline="Build a solid routine",
            stars=s.price_start_stars,
            limits={"writing": 8, "speaking": 4, "reading": 10, "listening": 10},
            model_answer=False,
            vip_model=False,
            highlights=[
                "8 Writing evaluations / month",
                "4 Speaking evaluations / month",
                "10 Reading & 10 Listening tests",
                "Band scores for all 4 criteria",
            ],
        ),
        "pro": Plan(
            code="pro",
            name="Pro",
            tagline="Most popular for exam prep",
            stars=s.price_pro_stars,
            limits={"writing": 30, "speaking": 15, "reading": 40, "listening": 40},
            model_answer=True,
            vip_model=False,
            highlights=[
                "30 Writing evaluations / month",
                "15 Speaking evaluations / month",
                "40 Reading & 40 Listening tests",
                "Sentence-level corrections",
                "Band 8+ model answers",
            ],
        ),
        "vip": Plan(
            code="vip",
            name="VIP",
            tagline="Maximum score, zero limits",
            stars=s.price_vip_stars,
            limits={"writing": 100, "speaking": 50, "reading": None, "listening": None},
            model_answer=True,
            vip_model=True,
            highlights=[
                "100 Writing evaluations / month",
                "50 Speaking evaluations / month",
                "Unlimited Reading & Listening",
                "Band 8+ model answers",
                "Strongest Gemini model for grading",
            ],
        ),
    }


def plan_public(plan: Plan) -> dict:
    s = get_settings()
    return {
        "code": plan.code,
        "name": plan.name,
        "tagline": plan.tagline,
        "stars": plan.stars,
        "days": s.plan_duration_days,
        "limits": plan.limits,
        "model_answer": plan.model_answer,
        "highlights": plan.highlights,
    }
