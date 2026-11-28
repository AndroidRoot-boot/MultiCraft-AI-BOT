"""Граница транспорта MAX. Используйте только официальный Bot API."""
class MaxAdapter:
    async def send_message(self, chat_id: str, text: str) -> None:
        raise NotImplementedError("Configure the official MAX Bot API adapter first.")
