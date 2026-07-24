from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import requests

from .accounts import Account
from .config import AppConfig


@dataclass
class RegisterResult:
    ok: bool
    status_code: int
    email: str
    contact_id: str | None = None
    airtable_id: str | None = None
    welcomed: bool | None = None
    error: str | None = None
    raw: dict[str, Any] | None = None
    already_exists: bool = False


class SkewClient:
    def __init__(self, cfg: AppConfig, account: Account) -> None:
        self.cfg = cfg
        self.account = account
        self.session = requests.Session()
        self.session.headers.update(
            {
                "accept": "*/*",
                "content-type": "application/json",
                "origin": cfg.base_url,
                "referer": f"{cfg.base_url}/",
                "user-agent": cfg.user_agent,
            }
        )
        self.session.proxies.update(
            {
                "http": account.proxy,
                "https": account.proxy,
            }
        )

    def close(self) -> None:
        self.session.close()

    def register(self) -> RegisterResult:
        payload = {
            "email": self.account.email,
            "twitter": self.account.twitter or "",
            "telegram": self.account.telegram or "",
        }

        last_error: str | None = None
        for attempt in range(1, self.cfg.retries + 1):
            try:
                resp = self.session.post(
                    self.cfg.api_url,
                    json=payload,
                    timeout=self.cfg.timeout,
                )
                return self._parse(resp)
            except requests.RequestException as exc:
                last_error = str(exc)
                if attempt < self.cfg.retries:
                    time.sleep(self.cfg.retry_delay * attempt)

        return RegisterResult(
            ok=False,
            status_code=0,
            email=self.account.email,
            error=last_error or "network error",
        )

    def _parse(self, resp: requests.Response) -> RegisterResult:
        email = self.account.email
        try:
            data = resp.json()
        except ValueError:
            return RegisterResult(
                ok=False,
                status_code=resp.status_code,
                email=email,
                error=f"non-json response: {resp.text[:200]}",
            )

        if not isinstance(data, dict):
            return RegisterResult(
                ok=False,
                status_code=resp.status_code,
                email=email,
                error=f"unexpected body: {data!r}",
                raw={"body": data},
            )

        if resp.status_code in (200, 201) and data.get("ok") is True:
            return RegisterResult(
                ok=True,
                status_code=resp.status_code,
                email=email,
                contact_id=data.get("contactId"),
                airtable_id=data.get("airtableId"),
                welcomed=bool(data.get("welcomed")),
                raw=data,
            )

        error = data.get("error") or data.get("message") or resp.text[:200]
        return RegisterResult(
            ok=False,
            status_code=resp.status_code,
            email=email,
            error=str(error),
            raw=data,
        )
