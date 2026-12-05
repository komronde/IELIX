import logging
import re
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from ..content.writing import WRITING_PROMPTS, chart_to_text
from ..deps import CurrentUser, SessionDep
from ..serializers import attempt_detail
from ..services.access import access_summary, api_error, complete_attempt, fail_attempt, require_access, reserve_attempt
from ..services.gemini import GeminiError, evaluate_writing

log = logging.getLogger("ielix.writing")
router = APIRouter(prefix="/api/writing", tags=["writing"])

MIN_WORDS = 50
MAX_WORDS = 700
_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['’\-][A-Za-z0-9]+)*")


def count_words(text: str) -> int:
    return len(_WORD_RE.findall(text))


@router.get("/prompts")
async def list_prompts(user: CurrentUser, session: SessionDep):
    await require_access(session, user)
    return {"prompts": WRITING_PROMPTS}


class WritingRequest(BaseModel):
    task: Literal["task1", "task2"]
    prompt_id: str | None = Field(default=None, max_length=64)
    custom_prompt: str | None = Field(default=None, max_length=1500)
    essay: str = Field(min_length=1, max_length=8000)


@router.post("/evaluate")
async def evaluate(body: WritingRequest, user: CurrentUser, session: SessionDep):
    access = await require_access(session, user)

    prompt = None
    if body.prompt_id:
        prompt = next((p for p in WRITING_PROMPTS if p["id"] == body.prompt_id and p["task"] == body.task), None)
        if prompt is None:
            raise api_error(404, "prompt_not_found", "Unknown writing prompt.")
        prompt_text, title, chart = prompt["prompt"], prompt["title"], prompt.get("chart")
    elif body.custom_prompt and len(body.custom_prompt.strip()) >= 20:
        prompt_text, title, chart = body.custom_prompt.strip(), "Custom prompt", None
    else:
        raise api_error(400, "prompt_required", "Choose a prompt or enter your own (at least 20 characters).")

    essay = body.essay.strip()
    words = count_words(essay)
    if words < MIN_WORDS:
        raise api_error(400, "too_short", f"Write at least {MIN_WORDS} words to get an evaluation (you wrote {words}).")
    if words > MAX_WORDS:
        raise api_error(400, "too_long", f"Please keep your answer under {MAX_WORDS} words (you wrote {words}).")

    attempt, access = await reserve_attempt(
        session,
        user,
        "writing",
        body.task,
        f"{'Task 1' if body.task == 'task1' else 'Task 2'} · {title}",
        {"prompt": prompt_text, "prompt_id": body.prompt_id, "essay": essay, "word_count": words},
    )
    attempt_id = attempt.id
    try:
        result = await evaluate_writing(
            task=body.task,
            exam_type=user.exam_type,
            prompt_text=prompt_text,
            chart_text=chart_to_text(chart),
            essay=essay,
            word_count=words,
            target_band=user.target_band,
            include_model_answer=access.model_answer,
            vip_model=access.vip_model,
        )
    except GeminiError as exc:
        log.error("Writing evaluation failed for attempt %s: %s", attempt_id, exc)
        await fail_attempt(session, attempt_id, str(exc))
        raise api_error(502, "ai_unavailable", "The AI examiner is temporarily unavailable. This attempt was not counted.") from exc

    result["word_count"] = words
    await complete_attempt(session, attempt, result, result["overall_band"])
    return {"attempt": attempt_detail(attempt), "access": await access_summary(session, user)}
