"""Telegram Mini App initData verification.

Implements https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
"""
import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl


class InitDataError(Exception):
    pass


def verify_init_data(init_data: str, bot_token: str, max_age: int) -> dict:
    """Validate the signature and freshness of initData and return the parsed user.

    Raises InitDataError on any problem. The returned dict contains the Telegram
    `user` object plus `auth_date`.
    """
    if not init_data or len(init_data) > 8192:
        raise InitDataError("missing or oversized init data")

    try:
        pairs = parse_qsl(init_data, keep_blank_values=True, strict_parsing=True)
    except ValueError as exc:
        raise InitDataError("malformed init data") from exc

    fields: dict[str, str] = {}
    for key, value in pairs:
        if key in fields:
            raise InitDataError("duplicate field")
        fields[key] = value

    received_hash = fields.pop("hash", None)
    if not received_hash:
        raise InitDataError("hash missing")

    data_check_string = "\n".join(f"{k}={fields[k]}" for k in sorted(fields))
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received_hash):
        raise InitDataError("signature mismatch")

    try:
        auth_date = int(fields.get("auth_date", "0"))
    except ValueError as exc:
        raise InitDataError("bad auth_date") from exc
    now = time.time()
    if auth_date <= 0 or now - auth_date > max_age or auth_date - now > 300:
        raise InitDataError("init data expired")

    raw_user = fields.get("user")
    if not raw_user:
        raise InitDataError("user missing")
    try:
        user = json.loads(raw_user)
    except json.JSONDecodeError as exc:
        raise InitDataError("bad user json") from exc
    if not isinstance(user, dict) or not isinstance(user.get("id"), int):
        raise InitDataError("bad user object")

    user["auth_date"] = auth_date
    return user
