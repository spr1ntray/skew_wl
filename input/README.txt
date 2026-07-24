Четыре файла (связка по номеру строки):

  emails.txt     — почты (обязательно)
  proxies.txt    — прокси (обязательно, 1 к 1 с почтой)
  twitter.txt    — X / Twitter (опционально)
  telegram.txt   — Telegram (опционально)

Минимум на аккаунт: email + proxy.
Строка 1 emails + строка 1 proxies + строка 1 twitter + строка 1 telegram = один профиль.

Формат proxy (обязательно так):
  ip:port:login:password
  1.2.3.4:8000:login:password

Пример:
  emails.txt        proxies.txt                                    twitter.txt    telegram.txt
  a@mail.com        1.2.3.4:8000:login:password      user_a         tg_a
  b@mail.com        1.2.3.4:8000:login:password                    user_b         tg_b
  c@mail.com        5.6.7.8:8000:login:password
