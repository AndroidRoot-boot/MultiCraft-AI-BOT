"""Минимальный клиент официального MAX Bot API."""
import os
import httpx

BASE_URL = "https://platform-api2.max.ru"

class MaxAdapter:
    def __init__(self):
        self.token = os.getenv("MAX_BOT_TOKEN", "").strip()

    @property
    def configured(self) -> bool:
        return bool(self.token)

    async def send_message(self, text: str, *, user_id: int | None = None,
                           chat_id: int | None = None) -> None:
        if not self.token:
            raise RuntimeError("MAX_BOT_TOKEN is not configured")
        if (user_id is None) == (chat_id is None):
            raise ValueError("Provide exactly one of user_id or chat_id")
        params = {"user_id": user_id} if user_id is not None else {"chat_id": chat_id}
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                f"{BASE_URL}/messages",
                params=params,
                headers={"Authorization": self.token},
                json={"text": text[:4000]},
            )
            response.raise_for_status()

    async def subscribe_webhook(self, webhook_url: str, secret: str) -> dict:
        if not self.token:
            raise RuntimeError("MAX_BOT_TOKEN is not configured")
        if not webhook_url.startswith("https://"):
            raise ValueError("MAX webhook URL must use HTTPS")
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                f"{BASE_URL}/subscriptions",
                headers={"Authorization": self.token},
                json={
                    "url": webhook_url,
                    "update_types": ["message_created", "bot_started"],
                    "secret": secret,
                },
            )
            response.raise_for_status()
            return response.json()

    async def get_me(self) -> dict:
        if not self.token:
            raise RuntimeError("MAX_BOT_TOKEN is not configured")
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(
                f"{BASE_URL}/me",
                headers={"Authorization": self.token},
            )
            response.raise_for_status()
            return response.json()
