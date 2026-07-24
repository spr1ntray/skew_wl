from __future__ import annotations

from skew_bot.accounts import ensure_input_files, load_accounts
from skew_bot.config import load_config
from skew_bot.interactive import choose
from skew_bot.runner import run_registration

BANNER = r"""
        _.---.._             _.---...__
     .-'   /\   \          .'  /\     /
     `.   (  )   \        /   (  )   /
       `.  \/   .'\      /`.   \/  .'
         ``---''   )    (   ``---''
                 .'-.--.;`.
               .' /_...._\ `.
             .'   `.a  a.'   `.
            (        \/        )
             `.___..-'`-..___.`
                \          /
 BY SPRINTRAY    `-.____.-'    MADE WITH LOVE
"""


def print_banner() -> None:
    print(BANNER)


def main() -> int:
    print_banner()
    ensure_input_files()

    selected = choose(
        "SKEW WAITLIST REG",
        [
            ("Зарегистрировать", {"action": "register"}),
            ("Выход", {"action": "exit"}),
        ],
    )

    if selected.get("action") == "exit":
        print("  Выход.")
        return 0

    accounts, warnings = load_accounts()
    for msg in warnings:
        print(f"  ! {msg}")

    if not accounts:
        print()
        print("  Нет аккаунтов для регистрации.")
        print("  Нужны input/emails.txt и input/proxies.txt (1 к 1 по строкам).")
        print("  Опционально: input/twitter.txt и input/telegram.txt.")
        return 1

    cfg = load_config()
    with_social = sum(1 for a in accounts if a.twitter or a.telegram)
    print(f"  Аккаунтов: {len(accounts)} | потоков: {cfg.max_workers}")
    print(f"  Полные (email+proxy+X/TG): {with_social} | email+proxy: {len(accounts) - with_social}")
    return run_registration(cfg, accounts)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\n  Прервано пользователем.")
