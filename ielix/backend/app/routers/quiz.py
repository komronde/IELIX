"""Reading and Listening tests (server-side grading) plus Gemini-TTS listening audio."""
import asyncio
import logging
import os
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from ..config import get_settings
from ..content.listening import LISTENING_TESTS
from ..content.reading import READING_TESTS
from ..deps import CurrentUser, SessionDep
from ..serializers import attempt_detail
from ..services import audio as audio_service
from ..services.access import access_summary, api_error, complete_attempt, require_access, reserve_attempt
from ..services.gemini import GeminiError, synthesize_speech
from ..services.quiz import grade, public_question

log = logging.getLogger("ielix.quiz")
router = APIRouter(prefix="/api", tags=["quiz"])

Module = Literal["reading", "listening"]
_BANK = {"reading": READING_TESTS, "listening": LISTENING_TESTS}


def _find(module: str, test_id: str) -> dict:
    test = next((t for t in _BANK[module] if t["id"] == test_id), None)
    if test is None:
        raise api_error(404, "test_not_found", "Test not found.")
    return test


@router.get("/{module}/tests")
async def list_tests(module: Module, user: CurrentUser, session: SessionDep):
    await require_access(session, user)
    items = []
    for t in _BANK[module]:
        items.append(
            {
                "id": t["id"],
                "title": t["title"],
                "level": t["level"],
                "questions": len(t["questions"]),
                "minutes": t.get("minutes"),
                "section": t.get("section"),
            }
        )
    return {"tests": items}


@router.get("/{module}/tests/{test_id}")
async def get_test(module: Module, test_id: str, user: CurrentUser, session: SessionDep):
    await require_access(session, user)
    t = _find(module, test_id)
    data = {
        "id": t["id"],
        "title": t["title"],
        "level": t["level"],
        "instructions": t["instructions"],
        "questions": [public_question(q) for q in t["questions"]],
        "minutes": t.get("minutes"),
        "section": t.get("section"),
    }
    if module == "reading":
        data["passage"] = t["passage"]
    return data


class SubmitBody(BaseModel):
    answers: dict[str, str] = Field(default_factory=dict, max_length=60)


@router.post("/{module}/tests/{test_id}/submit")
async def submit_test(module: Module, test_id: str, body: SubmitBody, user: CurrentUser, session: SessionDep):
    t = _find(module, test_id)
    answers = {k[:16]: v[:120] for k, v in body.answers.items()}
    attempt, _ = await reserve_attempt(
        session, user, module, t["id"], t["title"], {"answers": answers}
    )
    result = grade(t["questions"], answers)
    if module == "listening":
        result["script"] = t["script"]
    await complete_attempt(session, attempt, result, result["overall_band"])
    return {"attempt": attempt_detail(attempt), "access": await access_summary(session, user)}


# ---------------------------------------------------------------- listening audio

_locks: dict[str, asyncio.Lock] = {}


def _cache_paths(test_id: str) -> tuple[Path, Path]:
    base = Path(get_settings().audio_cache_dir)
    return base / f"{test_id}.mp3", base / f"{test_id}.wav"


@router.get("/listening/tests/{test_id}/audio")
async def listening_audio(test_id: str, user: CurrentUser, session: SessionDep):
    await require_access(session, user)
    t = _find("listening", test_id)
    headers = {"Cache-Control": "private, max-age=86400"}

    mp3_path, wav_path = _cache_paths(t["id"])
    for path, media in ((mp3_path, "audio/mpeg"), (wav_path, "audio/wav")):
        if path.exists():
            return FileResponse(path, media_type=media, headers=headers)

    lock = _locks.setdefault(t["id"], asyncio.Lock())
    async with lock:
        for path, media in ((mp3_path, "audio/mpeg"), (wav_path, "audio/wav")):
            if path.exists():
                return FileResponse(path, media_type=media, headers=headers)
        try:
            wav = await synthesize_speech(t["script"], t["speakers"])
        except GeminiError as exc:
            log.error("Listening TTS failed for %s: %s", t["id"], exc)
            raise api_error(502, "tts_unavailable", "Could not prepare the audio. Please try again shortly.") from exc

        data, media, target = wav, "audio/wav", wav_path
        if audio_service.ffmpeg_available():
            try:
                data = await audio_service.to_mp3(wav, sample_rate=24000, bitrate="48k")
                media, target = "audio/mpeg", mp3_path
            except RuntimeError as exc:
                log.warning("mp3 conversion failed, serving wav: %s", exc)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = target.with_suffix(target.suffix + ".tmp")
            tmp.write_bytes(data)
            os.replace(tmp, target)
        except OSError as exc:
            log.warning("Could not cache audio: %s", exc)
    return Response(content=data, media_type=media, headers=headers)
