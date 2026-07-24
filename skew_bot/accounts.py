from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

INPUT_DIR = Path("input")
EMAILS_FILE = INPUT_DIR / "emails.txt"
TWITTER_FILE = INPUT_DIR / "twitter.txt"
TELEGRAM_FILE = INPUT_DIR / "telegram.txt"
PROXIES_FILE = INPUT_DIR / "proxies.txt"

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class Account:
    email: str
    proxy: str
    twitter: str = ""
    telegram: str = ""
    label: str = ""

    def __post_init__(self) -> None:
        if not self.label:
            object.__setattr__(self, "label", self.email)


def ensure_input_files() -> None:
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    for path in (EMAILS_FILE, TWITTER_FILE, TELEGRAM_FILE, PROXIES_FILE):
        path.touch(exist_ok=True)


def read_lines(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [
        line.strip()
        for line in path.read_text("utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def normalize_handle(value: str) -> str:
    """Strip @ / urls, keep username only. Empty string stays empty."""
    value = (value or "").strip()
    if not value:
        return ""
    value = value.replace("https://", "").replace("http://", "")
    for prefix in (
        "x.com/",
        "twitter.com/",
        "t.me/",
        "telegram.me/",
        "telegram.dog/",
    ):
        if prefix in value.lower():
            value = value.split(prefix, 1)[-1]
    value = value.strip().strip("/")
    if value.startswith("@"):
        value = value[1:]
    return value.strip()


def normalize_proxy(raw: str) -> str:
    """
    Основной формат: ip:port:user:pass
      1.2.3.4:8000:login:password
    → http://login:password@1.2.3.4:8000
    """
    raw = (raw or "").strip()
    if not raw:
        return ""
    if "://" in raw:
        return raw
    if "@" in raw:
        return f"http://{raw}"
    parts = raw.split(":")
    # ip:port:user:pass  (password may not contain ':')
    if len(parts) >= 4:
        host, port, user = parts[0], parts[1], parts[2]
        password = ":".join(parts[3:])
        return f"http://{user}:{password}@{host}:{port}"
    if len(parts) == 2:
        return f"http://{raw}"
    return f"http://{raw}"


def load_accounts() -> tuple[list[Account], list[str]]:
    """
    Связка по номеру строки:
      emails.txt[i]  +  proxies.txt[i]  +  twitter.txt[i]  +  telegram.txt[i]

    Минимум на аккаунт: email + proxy (оба обязательны).
    Twitter / Telegram — опционально; если строк меньше, соцсети пустые.
    Лишние twitter/telegram/proxy (без почты) игнорируются.

    Returns:
      (accounts, warnings)
    """
    ensure_input_files()

    emails_raw = read_lines(EMAILS_FILE)
    proxies_raw = read_lines(PROXIES_FILE)
    twitters = [normalize_handle(x) for x in read_lines(TWITTER_FILE)]
    telegrams = [normalize_handle(x) for x in read_lines(TELEGRAM_FILE)]

    accounts: list[Account] = []
    warnings: list[str] = []
    seen: set[str] = set()

    if not emails_raw:
        warnings.append("emails.txt пустой — добавь почты, 1 на строку")
    if not proxies_raw:
        warnings.append("proxies.txt пустой — прокси обязательны, 1 на строку")

    if len(proxies_raw) < len(emails_raw):
        warnings.append(
            f"прокси меньше почт ({len(proxies_raw)} < {len(emails_raw)}) — "
            f"строки без прокси будут пропущены"
        )

    for i, raw_email in enumerate(emails_raw):
        email = raw_email.strip().lower()
        if not EMAIL_RE.match(email):
            warnings.append(f"строка {i + 1}: невалидный email «{raw_email}» — пропуск")
            continue
        if email in seen:
            warnings.append(f"строка {i + 1}: дубликат {email} — пропуск")
            continue

        if i >= len(proxies_raw):
            warnings.append(f"строка {i + 1}: {email} без прокси — пропуск")
            continue

        proxy = normalize_proxy(proxies_raw[i])
        if not proxy:
            warnings.append(f"строка {i + 1}: {email} — пустой прокси — пропуск")
            continue

        seen.add(email)
        twitter = twitters[i] if i < len(twitters) else ""
        telegram = telegrams[i] if i < len(telegrams) else ""

        accounts.append(
            Account(
                email=email,
                proxy=proxy,
                twitter=twitter,
                telegram=telegram,
            )
        )

    return accounts, warnings
