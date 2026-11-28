"""Ответы ChatGPT для сообщений MAX."""
import logging
import os

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


class ChatGPT:
    def __init__(self):
        key = os.getenv("OPENAI_API_KEY", "").strip()
        self.client = AsyncOpenAI(api_key=key) if key else None
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    async def answer(self, message: str) -> str:
        if not self.client:
            return "ИИ пока не настроен: администратору нужно добавить OPENAI_API_KEY в настройки хостинга."

        try:
            response = await self.client.responses.create(
                model=self.model,
                instructions=(
                    "Ты помощник игрового сообщества MultiCraft. "
                    "Отвечай по-русски, дружелюбно, кратко и безопасно. "
                    "Не проси пользователей отправлять пароли, токены или личные данные."
                ),
                input=message[:12000],
                max_output_tokens=500,
            )
            answer = (response.output_text or "").strip()
            return answer[:3900] if answer else "Не получилось сформировать ответ. Попробуй ещё раз."
        except Exception:
            logger.exception("ChatGPT request failed")
            return "Сейчас не удалось получить ответ от ИИ. Попробуй немного позже."
