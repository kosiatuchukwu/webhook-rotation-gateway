# Webhook Rotation Gateway

A hardened FastAPI payment webhook gateway supporting zero-downtime HMAC-SHA256 secret rotation, replay protection, per-tenant rate-limit isolation, and automated Bruno contract testing across both rotation stages.

## Key Features

- **Zero-Downtime Secret Rotation:** Verifies incoming webhooks against an `active` key and an optional `retiring` key during the grace window, cleanly rejecting retired keys post-cutoff (`401 Unauthorized`).
- **Constant-Time HMAC & Replay Protection:** Validates `sha256=` signatures over `{timestamp}.{raw_body}` using `hmac.compare_digest`, enforces a 300-second timestamp window, and rejects duplicate replays (`409 Conflict`).
- **Strict Input Validation:** Returns clean `400 Bad Request` responses for malformed signature headers, invalid timestamps, or broken JSON payloads with zero `5xx` errors.
- **Tenant-Isolated Rate Limiting:** Scopes sliding-window rate limits per `{tenant_id}:{route}` bucket so one tenant's traffic burst (`429 Too Many Requests`) never throttles another.
- **Dual-Environment Contract Suite & CI:** Includes 8 automated Bruno scenarios covering health checks, active/retiring keys, replays, malformed headers, tampered payloads, and tenant burst isolation, gated in GitHub Actions alongside `pytest`.

## Project Structure

```text
.
├── webhook-gateway-service/
│   ├── app/
│   │   ├── auth.py              # Dual-key HMAC verification & replay guard
│   │   ├── main.py              # FastAPI routes (/health, /webhooks/payments)
│   │   ├── rate_limit.py        # Per-tenant, per-route rate limiter
│   │   └── config.py            # Environment-driven secret configuration
│   ├── tests/test_webhook.py    # Pytest unit tests
│   ├── .env.grace               # Active + retiring secrets enabled (port 8000)
│   ├── .env.post_cutoff         # Active secret only (port 8001)
│   └── .github/workflows/ci.yml # Pytest + dual-environment Bruno CLI pipeline
└── webhook-rotation-bruno/
    ├── collection.bru           # Collection-level HMAC signer & SLA assertions
    ├── environments/            # rotation-grace & post-cutoff environments
    └── 01–08*.bru               # Automated contract test requests
```

## Quick Start & Verification

### 1. Run Unit Tests
```bash
cd webhook-gateway-service
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -v
```

### 2. Run Both Rotation Environments & Bruno CLI
Start both local servers (grace window on `8000`, post-cutoff on `8001`):
```bash
ENV_FILE=.env.grace uvicorn app.main:app --port 8000 &
ENV_FILE=.env.post_cutoff uvicorn app.main:app --port 8001 &
```

Execute the contract test suite against both stages (requires `@usebruno/cli`):
```bash
cd ../webhook-rotation-bruno
bru run --env rotation-grace
bru run --env post-cutoff
```
