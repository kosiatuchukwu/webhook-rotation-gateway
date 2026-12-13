# Acme Payment Webhook Gateway

Internal FastAPI service receiving signed payment notifications from partner gateways.

## Local Run Profiles

Start the **grace-window** instance (active + retiring keys on port `8000`):

~~~bash
ENV_FILE=.env.grace uvicorn app.main:app --port 8000
~~~

Start the **post-cutoff** instance (active key only on port `8001`):

~~~bash
ENV_FILE=.env.post_cutoff uvicorn app.main:app --port 8001
~~~

## Pre-Rotation Checklist
- Support zero-downtime key rotation across active and retiring signing secrets during the grace window.
- Block replayed payloads and handle malformed/tampered signatures cleanly with `4xx` responses.
- Isolate per-tenant rate-limit quotas so noisy tenants cannot exhaust other tenants' allowances.
- Gate pull requests with automated Bruno contract checks (`bru run`).
