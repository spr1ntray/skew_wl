from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    max_workers: int
    shuffle: bool
    delay_min: float
    delay_max: float
    retries: int
    retry_delay: float
    timeout: float
    base_url: str
    endpoint: str
    user_agent: str

    @property
    def api_url(self) -> str:
        return f"{self.base_url.rstrip('/')}{self.endpoint}"


def load_config() -> AppConfig:
    import parameters as p

    return AppConfig(
        max_workers=max(1, int(getattr(p, "MAX_WORKERS", 5))),
        shuffle=bool(getattr(p, "SHUFFLE", True)),
        delay_min=float(getattr(p, "DELAY_MIN", 1.0)),
        delay_max=float(getattr(p, "DELAY_MAX", 3.0)),
        retries=max(1, int(getattr(p, "RETRIES", 3))),
        retry_delay=float(getattr(p, "RETRY_DELAY", 2.0)),
        timeout=float(getattr(p, "TIMEOUT", 30)),
        base_url=str(getattr(p, "BASE_URL", "https://skew.trade")).rstrip("/"),
        endpoint=str(getattr(p, "ENDPOINT", "/api/reach-out")),
        user_agent=str(
            getattr(
                p,
                "USER_AGENT",
                (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/143.0.0.0 Safari/537.36"
                ),
            )
        ),
    )
