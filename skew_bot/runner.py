from __future__ import annotations

import csv
import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .accounts import Account
from .client import RegisterResult, SkewClient
from .config import AppConfig
from .console import get_logger, setup_console_logger


def run_registration(cfg: AppConfig, accounts: list[Account]) -> int:
    setup_console_logger()
    system = get_logger("SYSTEM")

    if not accounts:
        system.warning("Нет аккаунтов для регистрации")
        return 1

    work = list(accounts)
    if cfg.shuffle:
        random.shuffle(work)

    results_dir = Path("results")
    results_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    out_path = results_dir / f"registrations_{stamp}.csv"

    with_social = sum(1 for a in work if a.twitter or a.telegram)
    system.info(
        f"Регистрация | аккаунтов: {len(work)} | с X/TG: {with_social} | "
        f"только email+proxy: {len(work) - with_social} | потоков: {cfg.max_workers}"
    )

    stats = {"ok": 0, "fail": 0}
    rows: list[dict[str, Any]] = []

    def handle(acc: Account) -> RegisterResult:
        delay = random.uniform(cfg.delay_min, cfg.delay_max)
        time.sleep(delay)
        client = SkewClient(cfg, acc)
        log = get_logger(acc.email)
        try:
            socials = []
            if acc.twitter:
                socials.append(f"x=@{acc.twitter}")
            if acc.telegram:
                socials.append(f"tg=@{acc.telegram}")
            social_s = f" | {', '.join(socials)}" if socials else " | email-only"
            log.info(f"отправка{social_s}")
            result = client.register()
            if result.ok:
                log.success(
                    f"зарегистрирован | contact={result.contact_id} | "
                    f"airtable={result.airtable_id} | welcomed={result.welcomed}"
                )
            else:
                log.error(f"ошибка HTTP {result.status_code}: {result.error}")
            return result
        finally:
            client.close()

    max_workers = max(1, min(cfg.max_workers, len(work)))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(handle, acc): acc for acc in work}
        for future in as_completed(futures):
            acc = futures[future]
            try:
                result = future.result()
            except Exception as exc:
                stats["fail"] += 1
                get_logger(acc.email).error(f"исключение: {exc}")
                rows.append(
                    {
                        "email": acc.email,
                        "twitter": acc.twitter,
                        "telegram": acc.telegram,
                        "status": "error",
                        "http": "",
                        "contact_id": "",
                        "airtable_id": "",
                        "welcomed": "",
                        "error": str(exc),
                    }
                )
                continue

            if result.ok:
                stats["ok"] += 1
                status = "ok"
            else:
                stats["fail"] += 1
                status = "fail"

            rows.append(
                {
                    "email": acc.email,
                    "twitter": acc.twitter,
                    "telegram": acc.telegram,
                    "status": status,
                    "http": result.status_code,
                    "contact_id": result.contact_id or "",
                    "airtable_id": result.airtable_id or "",
                    "welcomed": result.welcomed if result.welcomed is not None else "",
                    "error": result.error or "",
                }
            )

    _write_csv(out_path, rows)
    system.info(f"Готово: ok={stats['ok']} fail={stats['fail']} | результат: {out_path}")
    if stats["ok"]:
        system.success(f"Успешно зарегистрировано: {stats['ok']}")
    if stats["fail"]:
        system.warning(f"С ошибками: {stats['fail']}")
    return 0 if stats["fail"] == 0 else 1


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    fields = [
        "email",
        "twitter",
        "telegram",
        "status",
        "http",
        "contact_id",
        "airtable_id",
        "welcomed",
        "error",
    ]
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
