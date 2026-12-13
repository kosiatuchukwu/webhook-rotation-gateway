import hashlib
import hmac
from fastapi.testclient import TestClient
from app.config import settings
from app.main import app
from app.rate_limit import reset_rate_limits

client = TestClient(app)


def test_health_endpoint() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_valid_active_signature() -> None:
    reset_rate_limits()
    body = b'{"event_id":"evt_test_001","type":"payment.succeeded","amount":2500,"currency":"GBP"}'
    sig = hmac.new(settings.active_secret.encode("utf-8"), body, hashlib.sha256).hexdigest()

    resp = client.post(
        "/webhooks/payments",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-Tenant-ID": "tenant-checkout",
            "X-Webhook-Signature": f"sha256={sig}",
        },
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "accepted"
