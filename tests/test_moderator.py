import os
import unittest
from unittest.mock import patch

from bot.moderator import Moderator


class ModeratorTests(unittest.TestCase):
    def test_disabled_moderator_allows_message(self):
        with patch.dict(os.environ, {"MODERATOR_BLOCKED_WORDS": "spam"}):
            moderator = Moderator()
        self.assertEqual(moderator.check("spam message"), (True, "moderation_off"))

    def test_enabled_moderator_blocks_configured_word(self):
        with patch.dict(os.environ, {"MODERATOR_BLOCKED_WORDS": "spam, рекламa"}):
            moderator = Moderator()
        moderator.enabled = True
        self.assertEqual(moderator.check("This is SPAM"), (False, "blocked_word"))

    def test_enabled_moderator_allows_other_messages(self):
        with patch.dict(os.environ, {"MODERATOR_BLOCKED_WORDS": "spam"}):
            moderator = Moderator()
        moderator.enabled = True
        self.assertEqual(moderator.check("hello"), (True, "allowed"))


if __name__ == "__main__":
    unittest.main()
