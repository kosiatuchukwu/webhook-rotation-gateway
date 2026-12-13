import hashlib
import hmac
from fastapi import HTTPException
from app.config import settings


def verify_webhook_signature(raw_body: bytes, signature_header: str | None) -> str:
    provided_sig = signature_header.split("=", 1)[1].strip()
    expected_sig = hmac.new(
        settings.active_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    if provided_sig == expected_sig:
        return "active"

    raise HTTPException(status_code=401, detail="Invalid webhook signature")
