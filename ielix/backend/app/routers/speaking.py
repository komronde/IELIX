import logging
from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile

from ..config import get_settings
from ..content.speaking import SPEAKING_PROMPTS
from ..deps import CurrentUser, SessionDep
from ..serializers import attempt_detail
from ..services import audio as audio_service
from ..services.access import access_summary, api_error, complete_attempt, fail_attempt, require_access, reserve_attempt
from ..services.gemini import GeminiError, evaluate_speaking
from .writing import count_words

log = logging.getLogger("ielix.speaking")
router = APIRouter(prefix="/api/speaking", tags=["speaking"])


@router.get("/prompts")
async def list_prompts(user: CurrentUser, session: SessionDep):
    await require_access(session, user)
    return {"prompts": SPEAKING_PROMPTS, "audio_supported": audio_service.ffmpeg_available()}


def _prompt_text(prompt: dict) -> str:
    if "cue_card" in prompt:
        card = prompt["cue_card"]
        return card["title"] + "\nYou should say:\n" + "\n".join(f"- {b}" for b in card["bullets"])
    return "\n".join(f"{i + 1}. {q}" for i, q in enumerate(prompt["questions"]))


@router.post("/evaluate")
async def evaluate(
    user: CurrentUser,
    session: SessionDep,
    prompt_id: Annotated[str, Form(max_length=64)],
    transcript: Annotated[str | None, Form(max_length=12000)] = None,
    audio: Annotated[UploadFile | None, File()] = None,
):
    settings = get_settings()
    access = await require_access(session, user)

    prompt = next((p for p in SPEAKING_PROMPTS if p["id"] == prompt_id), None)
    if prompt is None:
        raise api_error(404, "prompt_not_found", "Unknown speaking prompt.")

    transcript = (transcript or "").strip() or None
    audio_bytes: bytes | None = None
    if audio is not None and audio.filename is not None:
        raw = await audio.read(settings.max_audio_bytes + 1)
        if len(raw) > settings.max_audio_bytes:
            raise api_error(413, "audio_too_large", "Recording is too large. Keep answers under 3 minutes.")
        if len(raw) < 2000:
            raise api_error(400, "audio_too_short", "The recording is empty or too short.")
        if not audio_service.ffmpeg_available():
            raise api_error(503, "audio_unavailable", "Audio processing is unavailable. Type your answer instead.")
        try:
            audio_bytes = await audio_service.to_mp3(raw)
        except RuntimeError as exc:
            log.warning("Audio conversion failed: %s", exc)
            raise api_error(400, "audio_invalid", "Could not read the recording. Please record again.") from exc

    if audio_bytes is None:
        if not transcript:
            raise api_error(400, "answer_required", "Record your answer or type it.")
        words = count_words(transcript)
        if words < 15:
            raise api_error(400, "too_short", f"Your answer is too short to evaluate ({words} words).")

    attempt, access = await reserve_attempt(
        session,
        user,
        "speaking",
        prompt["part"],
        f"{prompt['part'].replace('part', 'Part ')} · {prompt['topic']}",
        {
            "prompt_id": prompt_id,
            "prompt": _prompt_text(prompt),
            "mode": "audio" if audio_bytes else "text",
            "typed_transcript": transcript if not audio_bytes else None,
        },
    )
    attempt_id = attempt.id
    try:
        result = await evaluate_speaking(
            part=prompt["part"],
            prompt_text=_prompt_text(prompt),
            audio=audio_bytes,
            audio_mime="audio/mp3",
            transcript=transcript,
            target_band=user.target_band,
            include_model_answer=access.model_answer,
            vip_model=access.vip_model,
        )
    except GeminiError as exc:
        log.error("Speaking evaluation failed for attempt %s: %s", attempt_id, exc)
        await fail_attempt(session, attempt_id, str(exc))
        raise api_error(502, "ai_unavailable", "The AI examiner is temporarily unavailable. This attempt was not counted.") from exc

    await complete_attempt(session, attempt, result, result["overall_band"])
    return {"attempt": attempt_detail(attempt), "access": await access_summary(session, user)}
