from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys
from typing import Any


try:
    from loguru import logger as _logger
except Exception:  # pragma: no cover
    _logger = None


_CONFIGURED = False


def setup_console_logger() -> None:
    global _CONFIGURED
    if _CONFIGURED:
        return
    _CONFIGURED = True

    if _logger is None:
        return

    Path("logs").mkdir(parents=True, exist_ok=True)
    _logger.remove()
    _logger.configure(extra={"account": "SYSTEM"})
    _logger.add(
        sys.stdout,
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{extra[account]}</cyan> | "
            "<level>{message}</level>"
        ),
        level="INFO",
        colorize=True,
    )
    _logger.add(
        "logs/skew_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {extra[account]} | {message}",
        level="DEBUG",
        rotation="1 day",
        retention="14 days",
        encoding="utf-8",
    )


def get_logger(account: str = "SYSTEM") -> Any:
    setup_console_logger()
    label = _account_label(account)
    if _logger is not None:
        return _logger.bind(account=label)
    return _FallbackLogger(label)


def _account_label(account: str) -> str:
    if not account:
        return "SYSTEM"
    if "@" in account and len(account) > 22:
        local, _, domain = account.partition("@")
        if len(local) > 8:
            local = f"{local[:4]}…{local[-2:]}"
        return f"{local}@{domain}"
    return account


class _FallbackLogger:
    COLORS = {
        "INFO": "\033[36m",
        "SUCCESS": "\033[32m",
        "WARNING": "\033[33m",
        "ERROR": "\033[31m",
        "DEBUG": "\033[90m",
    }
    RESET = "\033[0m"

    def __init__(self, account: str) -> None:
        self.account = account

    def info(self, message: str) -> None:
        self._write("INFO", message)

    def success(self, message: str) -> None:
        self._write("SUCCESS", message)

    def warning(self, message: str) -> None:
        self._write("WARNING", message)

    def error(self, message: str) -> None:
        self._write("ERROR", message)

    def debug(self, message: str) -> None:
        self._write("DEBUG", message)

    def _write(self, level: str, message: str) -> None:
        color = self.COLORS.get(level, "")
        now = datetime.now().strftime("%H:%M:%S")
        print(
            f"\033[32m{now}\033[0m | {color}{level:<8}{self.RESET} | "
            f"\033[36m{self.account}\033[0m | {color}{message}{self.RESET}"
        )
