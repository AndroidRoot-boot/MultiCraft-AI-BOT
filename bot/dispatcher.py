"""Обработка команд MAX и обычных сообщений."""
import os
from .commands import parse_command
from .chatgpt import ChatGPT
from .moderator import Moderator
from .multicraft_adapter import MultiCraftAdapter

class Dispatcher:
    def __init__(self):
        self.admin_ids = {
            item.strip() for item in os.getenv("BOT_ADMIN_IDS", "").split(",")
            if item.strip()
        }
        self.ai_enabled = False
        self.moderator = Moderator()
        self.ai = ChatGPT()
        self.game = MultiCraftAdapter()

    async def handle(self, text: str, sender_id: int, reply) -> None:
        command = parse_command(text)
        is_admin = str(sender_id) in self.admin_ids

        if command:
            name, args = command.name, command.args
            if name in {"start", "help"}:
                await reply("MultiCraft AI Bot\nКоманды: /status, /ai on|off, /moderator on|off, /join, /leave")
                return
            if name == "status":
                state = await self.game.status()
                await reply(
                    f"ИИ: {'вкл' if self.ai_enabled else 'выкл'}; "
                    f"модератор: {'вкл' if self.moderator.enabled else 'выкл'}; "
                    f"игровой адаптер: {'готов' if state.get('connected') else 'не подключён'}."
                )
                return
            if name in {"ai", "moderator"}:
                if not is_admin:
                    await reply("Эта команда доступна только администратору.")
                    return
                if len(args) != 1 or args[0].lower() not in {"on", "off"}:
                    await reply(f"Использование: /{name} on или /{name} off")
                    return
                enabled = args[0].lower() == "on"
                if name == "ai":
                    self.ai_enabled = enabled
                else:
                    self.moderator.enabled = enabled
                await reply(f"{name}: {'включено' if enabled else 'выключено'}.")
                return
            if name == "join":
                if not is_admin:
                    await reply("Подключение может запрашивать только администратор.")
                    return
                await reply("Подключение MultiCraft пока не реализовано: нет подтверждённого серверного API. Не отправляй пароль в чат.")
                return
            if name == "leave":
                if not is_admin:
                    await reply("Эта команда доступна только администратору.")
                    return
                await reply("Игровой адаптер пока не подключён, отключать нечего.")
                return
            await reply("Неизвестная команда. Напиши /help.")
            return

        if self.moderator.enabled:
            allowed, _reason = self.moderator.check(text)
            if not allowed:
                await reply("Сообщение не прошло проверку модерации.")
                return
        if self.ai_enabled:
            answer = await self.ai.answer(text)
            await reply(answer)
