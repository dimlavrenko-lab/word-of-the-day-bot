# Word of the Day Bot

Асинхронний Telegram-бот для вивчення англійської лексики.
Бот генерує англійське слово за допомогою AI, показує український переклад та приклад використання. Історія слів зберігається окремо для кожного користувача, а вже отримані слова не повторюються.

## Функціональність
- `/start` — реєстрація користувача
- `/word` — отримання нового англійського слова
- `/history` — історія отриманих слів
- захист від повторення слів
- обробка помилок AI API
- запуск через Docker

## Технології
- Python 3.11+
- Aiogram 3.x
- SQLAlchemy 2.0 Async
- SQLite + aiosqlite
- OpenRouter API
- Pydantic
- Docker

## Налаштування
Створіть `.env` на основі `.env.example`:

```env
BOT_TOKEN=your_telegram_bot_token
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=openrouter/free
DATABASE_URL=sqlite+aiosqlite:///./database.db
```

## Запуск через Docker
Переконайтеся, що Docker запущений, та виконайте:

```bash
docker compose up --build
```

Для зупинки:

```bash
docker compose down
```

## Локальний запуск
Створіть та активуйте віртуальне середовище:

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

Встановіть залежності:
```bash
pip install -r requirements.txt
```

Запустіть бота:
```bash
python -m app.main
```

## Структура проєкту
```text
app/
├── database/    # моделі та робота з БД
├── handlers/    # Telegram handlers
├── services/    # інтеграція з AI
├── config.py
└── main.py
```

Секретні ключі зберігаються у `.env` та не додаються до Git-репозиторію