import hashlib
import hmac
import time
from fastapi.testclient import TestClient
from app.config import settings
from app.main import app

client = TestClient(app)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert "retiring_key_enabled" in res.json()


def test_valid_active_signature():
    body = b'{"event_id":"evt_unit_1","type":"payment.succeeded","amount":1000}'
    ts = str(int(time.time()))
    sig = hmac.new(
        settings.active_secret.encode(),
        f"{ts}.".encode() + body,
        hashlib.sha256,
    ).hexdigest()
    headers = {
        "Content-Type": "application/json",
        "X-Tenant-ID": "tenant-unit",
        "X-Webhook-Timestamp": ts,
        "X-Webhook-Signature": f"sha256={sig}",
    }
    res = client.post("/webhooks/payments", content=body, headers=headers)
    assert res.status_code == 200
    assert res.json()["verified_with"] == "active"

    replay = client.post("/webhooks/payments", content=body, headers=headers)
    assert replay.status_code == 409
