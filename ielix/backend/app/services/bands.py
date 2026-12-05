import math


def round_band(value: float) -> float:
    """Round to the nearest half band using the IELTS convention (x.25 -> x.5, x.75 -> next whole)."""
    value = max(0.0, min(9.0, value))
    return math.floor(value * 2 + 0.5) / 2


def overall_band(scores: list[float]) -> float:
    if not scores:
        return 0.0
    return round_band(sum(scores) / len(scores))


# Approximate raw (out of 40) -> band conversion based on the Academic Reading scale.
_RAW_TO_BAND = [
    (39, 9.0), (37, 8.5), (35, 8.0), (33, 7.5), (30, 7.0), (27, 6.5), (23, 6.0),
    (19, 5.5), (15, 5.0), (13, 4.5), (10, 4.0), (8, 3.5), (6, 3.0), (4, 2.5), (2, 2.0), (1, 1.0),
]


def raw_to_band(correct: int, total: int) -> float:
    if total <= 0:
        return 0.0
    scaled = round(correct / total * 40)
    for threshold, band in _RAW_TO_BAND:
        if scaled >= threshold:
            return band
    return 0.0
