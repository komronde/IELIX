"""Thin async client for the backend's /internal API."""
import asyncio
import logging

import httpx

from config import get_settings

log = logging.getLogger("ielix.bot.backend")


class BackendError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(f"{status} {code}: {message}")
        self.status = status
        self.code = code
        self.message = message

    @property
    def retryable(self) -> bool:
        return self.status == 0 or self.status >= 500


class Backend:
    def __init__(self) -> None:
        s = get_settings()
        self._client = httpx.AsyncClient(
            base_url=s.backend_url.rstrip("/"),
            headers={"X-Internal-Key": s.internal_api_key},
            timeout=httpx.Timeout(15.0, connect=5.0),
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def _request(self, method: str, path: str, **kwargs) -> dict:
        try:
            response = await self._client.request(method, path, **kwargs)
        except httpx.HTTPError as exc:
            raise BackendError(0, "network", f"backend unreachable: {exc!r}") from exc
        if response.status_code >= 400:
            code, message = "error", response.text[:200]
            try:
                detail = response.json().get("detail")
                if isinstance(detail, dict):
                    code, message = detail.get("code", code), detail.get("message", message)
            except ValueError:
                pass
            raise BackendError(response.status_code, code, message)
        return response.json()

    async def _with_retry(self, method: str, path: str, attempts: int = 4, **kwargs) -> dict:
        delay = 1.0
        for i in range(attempts):
            try:
                return await self._request(method, path, **kwargs)
            except BackendError as exc:
                if not exc.retryable or i == attempts - 1:
                    raise
                log.warning("Backend call %s failed (%s), retrying in %.0fs", path, exc, delay)
                await asyncio.sleep(delay)
                delay *= 2
        raise RuntimeError("unreachable")

    async def register(self, telegram_id: int, username: str | None, first_name: str | None,
                       last_name: str | None, language_code: str | None) -> dict:
        return await self._request(
            "POST",
            "/internal/users/register",
            json={
                "telegram_id": telegram_id,
                "username": username,
                "first_name": first_name,
                "last_name": last_name,
                "language_code": language_code,
            },
        )

    async def status(self, telegram_id: int) -> dict:
        return await self._request("GET", f"/internal/users/{telegram_id}/status")

    async def plans(self) -> list[dict]:
        return (await self._request("GET", "/internal/plans"))["plans"]

    async def create_invoice(self, telegram_id: int, plan: str) -> dict:
        return await self._request("POST", "/internal/invoices", json={"telegram_id": telegram_id, "plan": plan})

    async def validate_payment(self, payload: str, telegram_id: int, amount: int, currency: str) -> dict:
        return await self._request(
            "POST",
            "/internal/payments/validate",
            json={"payload": payload, "telegram_id": telegram_id, "total_amount": amount, "currency": currency},
        )

    async def confirm_payment(self, payload: str, telegram_id: int, amount: int, currency: str,
                              charge_id: str, provider_charge_id: str | None) -> dict:
        # Retried with backoff: the confirm endpoint is idempotent on the charge id.
        return await self._with_retry(
            "POST",
            "/internal/payments/confirm",
            json={
                "payload": payload,
                "telegram_id": telegram_id,
                "total_amount": amount,
                "currency": currency,
                "telegram_payment_charge_id": charge_id,
                "provider_payment_charge_id": provider_charge_id or None,
            },
        )


_instance: Backend | None = None


def get_backend() -> Backend:
    """Process-wide backend client (created lazily inside the running event loop)."""
    global _instance
    if _instance is None:
        _instance = Backend()
    return _instance
