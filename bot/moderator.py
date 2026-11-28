"""Минимальная точка расширения модерации."""
class Moderator:
    def __init__(self):
        self.enabled = False
    def check(self, message: str) -> tuple[bool, str]:
        if not self.enabled:
            return True, "moderation_off"
        # Автоматических наказаний пока нет; сначала согласуйте правила сервера.
        return True, "review_required"
