"""Заглушка интеграции с MultiCraft до подтверждения API/протокола."""
class MultiCraftAdapter:
    async def connect(self, username: str, password: str) -> str:
        # Пароль используется только в памяти этого вызова.
        raise NotImplementedError("MultiCraft API/protocol is not verified; connection is disabled.")
    async def disconnect(self) -> str:
        raise NotImplementedError("MultiCraft adapter is not implemented.")
    async def status(self) -> dict:
        return {"configured": False, "connected": False, "reason": "adapter_not_implemented"}
