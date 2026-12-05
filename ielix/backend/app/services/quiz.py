"""Deterministic grading for Reading and Listening tests."""
import re

from .bands import raw_to_band


def _norm(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^\w\s£$%.-]", "", value)
    return re.sub(r"\s+", " ", value).strip(" .")


def public_question(q: dict) -> dict:
    out = {"id": q["id"], "type": q["type"], "text": q["text"]}
    if q["type"] == "mcq":
        out["options"] = q["options"]
    return out


def is_correct(q: dict, given: str | None) -> bool:
    if not given:
        return False
    if q["type"] == "tfng":
        return _norm(given).replace(" ", "") == _norm(q["answer"]).replace(" ", "")
    if q["type"] == "mcq":
        return given.strip().upper() == q["answer"].upper()
    accepted = q["answer"] if isinstance(q["answer"], list) else [q["answer"]]
    return _norm(given) in {_norm(a) for a in accepted}


def display_answer(q: dict) -> str:
    ans = q["answer"]
    return ans[0] if isinstance(ans, list) else ans


def grade(questions: list[dict], answers: dict[str, str]) -> dict:
    details = []
    correct = 0
    for q in questions:
        given = answers.get(q["id"])
        ok = is_correct(q, given)
        correct += ok
        details.append(
            {
                "id": q["id"],
                "text": q["text"],
                "type": q["type"],
                "options": q.get("options"),
                "your_answer": given or "",
                "correct_answer": display_answer(q),
                "correct": ok,
                "explanation": q.get("explanation", ""),
            }
        )
    total = len(questions)
    return {
        "correct": correct,
        "total": total,
        "overall_band": raw_to_band(correct, total),
        "details": details,
    }
