import os
from openai import AsyncOpenAI

class ChatGPT:
    def __init__(self):
        key = os.getenv("OPENAI_API_KEY")
        self.client = AsyncOpenAI(api_key=key) if key else None
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    async def answer(self, message: str) -> str:
        if not self.client:
            return "ИИ не настроен: добавьте OPENAI_API_KEY в локальный .env."
        response = await self.client.responses.create(model=self.model, input=message)
        return response.output_text
