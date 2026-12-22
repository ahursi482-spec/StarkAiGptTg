import httpx
from config import GEMINI_API_KEY, GEMINI_MODEL, SYSTEM_PROMPT

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

async def generate_answer(history: list[dict]) -> str:
    contents = []
    for item in history:
        role = "model" if item["role"] == "assistant" else "user"
        contents.append({
            "role": role,
            "parts": [{"text": item["content"]}]
        })

    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 2048
        }
    }
    headers = {"x-goog-api-key": GEMINI_API_KEY}
    url = API_URL.format(model=GEMINI_MODEL)

    timeout = httpx.Timeout(45.0, connect=15.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(url, headers=headers, json=payload)

    if response.status_code == 429:
        raise RuntimeError("Сейчас превышен лимит запросов AI-провайдера. Попробуй позже.")
    if response.status_code in (401, 403):
        raise RuntimeError("Gemini отклонил API-ключ. Проверь GEMINI_API_KEY.")
    if response.status_code >= 500:
        raise RuntimeError("Сервис Gemini временно недоступен. Попробуй позже.")
    response.raise_for_status()

    data = response.json()
    candidates = data.get("candidates", [])
    if not candidates:
        raise RuntimeError("Модель не вернула ответ. Попробуй переформулировать запрос.")
    parts = candidates[0].get("content", {}).get("parts", [])
    answer = "".join(part.get("text", "") for part in parts).strip()
    if not answer:
        raise RuntimeError("Модель вернула пустой ответ.")
    return answer
