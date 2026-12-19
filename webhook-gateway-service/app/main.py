import json
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from app.auth import verify_webhook_signature
from app.config import settings
from app.rate_limit import check_rate_limit

app = FastAPI(title="Acme Payment Webhook Gateway", version="1.2.0")


@app.get("/health")
async def health_check() -> dict:
    return {
        "status": "ok",
        "environment": settings.environment_name,
        "retiring_key_enabled": bool(settings.retiring_secret),
    }


@app.post("/webhooks/payments")
async def receive_payment_webhook(request: Request) -> JSONResponse:
    tenant_id = request.headers.get("X-Tenant-ID", "unknown")
    allowed, remaining, limit, scope = check_rate_limit(tenant_id, request.url.path)

    rate_headers = {
        "X-RateLimit-Limit": str(limit),
        "X-RateLimit-Remaining": str(remaining),
        "X-RateLimit-Scope": scope,
    }

    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded", "tenant_id": tenant_id},
            headers=rate_headers,
        )

    raw_body = await request.body()
    key_used = verify_webhook_signature(raw_body, request.headers.get("X-Webhook-Signature"), request.headers.get("X-Webhook-Timestamp"))

    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except Exception as exc:
        raise HTTPException(400, "Invalid JSON") from exc
    return JSONResponse(
        status_code=200,
        content={
            "status": "accepted",
            "event_id": payload.get("event_id"),
            "tenant_id": tenant_id,
            "verified_with": key_used,
        },
        headers=rate_headers,
    )
