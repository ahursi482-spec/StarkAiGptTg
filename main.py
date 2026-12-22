import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.enums import ChatAction

from config import BOT_TOKEN, DAILY_LIMIT, validate_config
from stark_ai.database import (
    init_db, add_message, get_history, clear_history,
    get_usage, increment_usage
)
from stark_ai.gemini import generate_answer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger("stark_ai")

dp = Dispatcher()

def split_message(text: str, limit: int = 4000):
    chunks = []
    while text:
        if len(text) <= limit:
            chunks.append(text)
            break
        cut = text.rfind("\n", 0, limit)
        if cut < limit // 2:
            cut = limit
        chunks.append(text[:cut])
        text = text[cut:].lstrip()
    return chunks

@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "⚡ <b>STARK AI</b> на связи!\n\n"
        "Я универсальный ИИ-ассистент. Просто отправь мне сообщение.\n\n"
        "Команды:\n"
        "/help — помощь\n"
        "/history — последние сообщения\n"
        "/clear — очистить историю\n"
        "/usage — дневной лимит",
        parse_mode="HTML"
    )

@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "Напиши вопрос обычным сообщением — я отвечу. "
        "Контекст последних сообщений сохраняется автоматически.\n\n"
        "Для очистки контекста используй /clear."
    )

@dp.message(Command("history"))
async def history_command(message: Message):
    if not message.from_user:
        return
    history = await get_history(message.from_user.id, limit=10)
    if not history:
        await message.answer("История пока пустая.")
        return
    lines = []
    for item in history:
        label = "Ты" if item["role"] == "user" else "STARK AI"
        snippet = item["content"].replace("\n", " ")
        if len(snippet) > 180:
            snippet = snippet[:177] + "..."
        lines.append(f"{label}: {snippet}")
    result = "\n\n".join(lines)
    for chunk in split_message(result):
        await message.answer(chunk)

@dp.message(Command("clear"))
async def clear_command(message: Message):
    if not message.from_user:
        return
    await clear_history(message.from_user.id)
    await message.answer("История диалога очищена.")

@dp.message(Command("usage"))
async def usage_command(message: Message):
    if not message.from_user:
        return
    used = await get_usage(message.from_user.id)
    await message.answer(f"Использовано сегодня: {used}/{DAILY_LIMIT} запросов.")

@dp.message(F.text)
async def chat(message: Message, bot: Bot):
    if not message.from_user or not message.text:
        return

    user_id = message.from_user.id
    used = await get_usage(user_id)
    if used >= DAILY_LIMIT:
        await message.answer(
            f"На сегодня лимит исчерпан ({DAILY_LIMIT} запросов). Попробуй завтра."
        )
        return

    prompt = message.text.strip()
    if not prompt:
        return

    await bot.send_chat_action(message.chat.id, ChatAction.TYPING)
    await add_message(user_id, "user", prompt)

    try:
        history = await get_history(user_id, limit=12)
        answer = await generate_answer(history)
        await add_message(user_id, "assistant", answer)
        await increment_usage(user_id)
        for chunk in split_message(answer):
            await message.answer(chunk, parse_mode=None)
    except httpx_error_types() as exc:
        logger.exception("Network error while contacting Gemini")
        await message.answer("Не удалось связаться с AI-сервисом. Проверь интернет и попробуй позже.")
    except Exception as exc:
        logger.exception("Chat request failed: %s", exc)
        await message.answer(f"Не получилось получить ответ: {exc}")

def httpx_error_types():
    import httpx
    return (httpx.TimeoutException, httpx.NetworkError)

async def main():
    validate_config()
    await init_db()
    bot = Bot(token=BOT_TOKEN)
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
