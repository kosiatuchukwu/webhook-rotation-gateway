import time
from collections import deque
from app.config import settings

_REQUEST_LOG: dict[str, deque[float]] = {}


def reset_rate_limits() -> None:
    _REQUEST_LOG.clear()


def check_rate_limit(tenant_id: str, route: str) -> tuple[bool, int, int, str]:
    now = time.monotonic()
    window = settings.rate_limit_window_seconds
    limit = settings.rate_limit_max_requests

    bucket_key = f"{tenant_id}:{route}"
    bucket = _REQUEST_LOG.setdefault(bucket_key, deque())

    while bucket and (now - bucket[0]) >= window:
        bucket.popleft()

    if len(bucket) >= limit:
        return False, 0, limit, bucket_key

    bucket.append(now)
    remaining = max(0, limit - len(bucket))
    return True, remaining, limit, bucket_key
