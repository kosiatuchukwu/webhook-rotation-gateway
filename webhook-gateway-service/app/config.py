import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv(os.getenv("ENV_FILE", ".env.grace"))


@dataclass
class Settings:
    environment_name: str = os.getenv("ENVIRONMENT_NAME", "rotation-grace")
    active_secret: str = os.getenv("WEBHOOK_ACTIVE_SECRET", "whsec_active_v2_9f8e7d6c5b4a3210")
    retiring_secret: str = os.getenv("WEBHOOK_RETIRING_SECRET", "")
    rate_limit_max_requests: int = int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "5"))
    rate_limit_window_seconds: int = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "15"))


settings = Settings()
