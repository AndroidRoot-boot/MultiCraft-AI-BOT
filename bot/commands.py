"""Разбор команд MAX. Не логируйте исходный текст: он может содержать пароль."""
from dataclasses import dataclass

@dataclass
class Command:
    name: str
    args: list[str]

def parse_command(text: str) -> Command | None:
    parts = text.strip().split()
    if not parts or not parts[0].startswith("/"):
        return None
    return Command(parts[0][1:].lower(), parts[1:])
