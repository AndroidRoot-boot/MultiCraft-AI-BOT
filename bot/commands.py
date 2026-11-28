"""Разбор команд. Не записывайте исходный текст сообщения в логи."""
from dataclasses import dataclass


@dataclass
class Command:
    name: str
    args: list[str]


def parse_command(text: str) -> Command | None:
    parts = text.strip().split()
    if not parts or not parts[0].startswith("/"):
        return None

    name = parts[0][1:].split("@", 1)[0].lower()
    if not name:
        return None

    return Command(name, parts[1:])
