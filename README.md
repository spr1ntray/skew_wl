# Skew Waitlist Registration

Регистрация почт в waitlist **skew.trade**. Один режим — регистрация.

## Установка (venv)

```bash
cd skewWL

# создать виртуальное окружение
python3 -m venv venv

# активировать (macOS / Linux)
source venv/bin/activate

# активировать (Windows)
# venv\Scripts\activate

# поставить зависимости
pip install -r requirements.txt
```

При каждом новом терминале снова активируй venv:

```bash
source venv/bin/activate   # macOS / Linux
```

## Запуск

```bash
# venv должен быть активен
python main.py
```

## Input (4 файла, связка по строкам)

| Файл | Обязательно | Назначение |
|------|-------------|------------|
| `input/emails.txt` | да | Почты, 1 на строку |
| `input/proxies.txt` | да | Прокси, 1 на строку (к той же почте) |
| `input/twitter.txt` | нет | X / Twitter |
| `input/telegram.txt` | нет | Telegram |

**Минимум на аккаунт: email + proxy.**  
Строка `i` во всех файлах — один профиль.  
Если twitter/telegram короче — оставшиеся идут только с email+proxy.  
Почта без прокси на своей строке пропускается.

### Формат proxy

```
ip:port:login:password
1.2.3.4:8000:login:password
```

## Настройки

`parameters.py` — потоки, задержки, ретраи.

## Результаты

- Логи: `logs/skew_*.log`
- CSV: `results/registrations_*.csv`
