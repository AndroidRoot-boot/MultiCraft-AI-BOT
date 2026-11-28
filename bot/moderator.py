"""Простая модерация по списку запрещённых слов из переменной окружения."""
import os


class Moderator:
    def __init__(self):
        self.enabled = False
        self.blocked_words = {
            word.strip().casefold()
            for word in os.getenv("MODERATOR_BLOCKED_WORDS", "").split(",")
            if word.strip()
        }

    def check(self, message: str) -> tuple[bool, str]:
        if not self.enabled:
            return True, "moderation_off"
        normalized = message.casefold()
        for word in self.blocked_words:
            if word in normalized:
                return False, "blocked_word"
        return True, "allowed"
