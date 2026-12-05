"""Unit tests for the security-critical and scoring logic. Run: `pytest` from the backend folder."""
import hashlib
import hmac
import json
import os
import time
from urllib.parse import urlencode

import pytest

os.environ.setdefault("BOT_TOKEN", "123:TEST")
os.environ.setdefault("INTERNAL_API_KEY", "k" * 32)
os.environ.setdefault("GEMINI_API_KEY", "test")

from app.content.listening import LISTENING_TESTS  # noqa: E402
from app.content.reading import READING_TESTS  # noqa: E402
from app.security import InitDataError, verify_init_data  # noqa: E402
from app.services.bands import overall_band, raw_to_band, round_band  # noqa: E402
from app.services.quiz import grade  # noqa: E402

TOKEN = "123:TEST"


def sign(fields: dict, token: str = TOKEN) -> str:
    check = "\n".join(f"{k}={fields[k]}" for k in sorted(fields))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    return urlencode({**fields, "hash": hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()})


def fields(age: int = 0) -> dict:
    return {"auth_date": str(int(time.time()) - age), "user": json.dumps({"id": 7, "first_name": "T"})}


def test_valid_init_data():
    user = verify_init_data(sign(fields()), TOKEN, 3600)
    assert user["id"] == 7


def test_wrong_token_rejected():
    with pytest.raises(InitDataError):
        verify_init_data(sign(fields(), "999:OTHER"), TOKEN, 3600)


def test_tampered_payload_rejected():
    signed = sign(fields())
    tampered = signed.replace("%22id%22%3A+7", "%22id%22%3A+8")
    assert tampered != signed
    with pytest.raises(InitDataError):
        verify_init_data(tampered, TOKEN, 3600)


def test_expired_rejected():
    with pytest.raises(InitDataError):
        verify_init_data(sign(fields(age=7200)), TOKEN, 3600)


def test_missing_hash_rejected():
    with pytest.raises(InitDataError):
        verify_init_data(urlencode(fields()), TOKEN, 3600)


def test_band_rounding():
    assert round_band(6.25) == 6.5
    assert round_band(6.75) == 7.0
    assert round_band(6.125) == 6.0
    assert overall_band([6.0, 6.5, 7.0, 6.5]) == 6.5
    assert overall_band([]) == 0.0


def test_raw_to_band():
    assert raw_to_band(40, 40) == 9.0
    assert raw_to_band(8, 8) == 9.0
    assert raw_to_band(0, 8) == 0.0
    assert raw_to_band(4, 8) == 5.5  # 20/40 -> band 5.5
    assert raw_to_band(6, 8) == 7.0  # 30/40 -> band 7.0


@pytest.mark.parametrize("bank", [READING_TESTS, LISTENING_TESTS])
def test_content_is_gradable(bank):
    for test in bank:
        ids = [q["id"] for q in test["questions"]]
        assert len(ids) == len(set(ids))
        perfect = {q["id"]: (q["answer"][0] if isinstance(q["answer"], list) else q["answer"]) for q in test["questions"]}
        result = grade(test["questions"], perfect)
        assert result["correct"] == result["total"]
        assert grade(test["questions"], {})["correct"] == 0


def test_grading_is_forgiving_but_strict():
    questions = READING_TESTS[0]["questions"]
    answers = {"q1": " true ", "q2": "False", "q3": "not  given", "q4": "FALSE", "q7": "Sewage.", "q8": "Wetlands"}
    result = grade(questions, answers)
    by_id = {d["id"]: d["correct"] for d in result["details"]}
    assert by_id["q1"] and by_id["q2"] and by_id["q3"] and by_id["q7"] and by_id["q8"]
    assert not by_id["q4"] and not by_id["q5"]
