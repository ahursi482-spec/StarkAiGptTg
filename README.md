# STARK AI — Telegram AI Assistant

MVP универсального Telegram-ассистента на Python, aiogram 3, Gemini API и SQLite.

## Возможности
- Ответы на текстовые сообщения через Gemini.
- Контекст последних 12 сообщений.
- История диалога в SQLite.
- Команды `/start`, `/help`, `/history`, `/clear`, `/usage`.
- Дневной лимит запросов на пользователя.
- Конфигурация через `.env`; секреты не хранятся в Git.

## 1. Что понадобится
- Python 3.11 или новее.
- Telegram-бот, созданный через [@BotFather](https://t.me/BotFather).
- API-ключ Google AI Studio: https://aistudio.google.com/

Проверь возрастные условия и доступность API в своём регионе. Если для получения API-ключа требуется совершеннолетие, попроси родителя или опекуна помочь с аккаунтом и настройкой.

## 2. Установка
```bash
python -m venv .venv
```
Windows:
```bash
.venv\Scripts\activate
```
macOS/Linux:
```bash
source .venv/bin/activate
```
Установи зависимости:
```bash
pip install -r requirements.txt
```

## 3. Настройка
Скопируй `.env.example` в файл `.env` и заполни:
- `BOT_TOKEN` — токен Telegram-бота.
- `GEMINI_API_KEY` — ключ Gemini API.
- `GEMINI_MODEL` — доступная модель Gemini.
- `DAILY_LIMIT` — дневной лимит запросов.

**Никогда не отправляй `.env` другим людям и не загружай его в GitHub.**

## 4. Запуск
```bash
python main.py
```
Открой своего бота в Telegram и отправь `/start`.

## Структура
```text
STARK-AI/
├── main.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── stark_ai/
    ├── __init__.py
    ├── database.py
    └── gemini.py
```

## Важные ограничения MVP
- SQLite подходит для первого запуска на одном постоянно работающем экземпляре.
- На бесплатном хостинге файлы могут удаляться при перезапуске или пересоздании контейнера. Для постоянной истории потребуется постоянный диск или внешняя база данных.
- Бесплатные квоты Gemini могут меняться и иметь ограничения.
- Лимит считается по календарной дате сервера.
- Это стартовая версия: перед публичным запуском добавь защиту от спама, мониторинг и резервное копирование базы.
