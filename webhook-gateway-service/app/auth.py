import hashlib
import hmac
import time
from fastapi import HTTPException
from app.config import settings

_SEEN: set[str] = set()


def verify_webhook_signature(raw_body: bytes, sig: str | None, ts: str | None) -> str:
    if not ts or not ts.strip().isdigit():
        raise HTTPException(400, "Invalid X-Webhook-Timestamp")
    if abs(time.time() - int(ts.strip())) > 300:
        raise HTTPException(401, "Timestamp outside replay window")
    if not sig or not sig.startswith("sha256="):
        raise HTTPException(400, "Malformed X-Webhook-Signature")

    provided = sig.split("=", 1)[1].strip().lower()
    payload = f"{ts.strip()}.".encode() + raw_body

    keys = [("active", settings.active_secret)]
    if settings.retiring_secret.strip():
        keys.append(("retiring", settings.retiring_secret.strip()))

    for name, secret in keys:
        expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
        if hmac.compare_digest(provided, expected):
            if provided in _SEEN:
                raise HTTPException(409, "Replayed webhook")
            _SEEN.add(provided)
            return name

    raise HTTPException(401, "Invalid webhook signature")
