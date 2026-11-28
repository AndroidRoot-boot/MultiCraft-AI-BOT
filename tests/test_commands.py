import unittest

from bot.commands import parse_command


class ParseCommandTests(unittest.TestCase):
    def test_command_and_arguments(self):
        command = parse_command("/join MyServer secret")
        self.assertIsNotNone(command)
        self.assertEqual(command.name, "join")
        self.assertEqual(command.args, ["MyServer", "secret"])

    def test_command_is_case_insensitive(self):
        command = parse_command("/STATUS")
        self.assertEqual(command.name, "status")

    def test_regular_message_is_not_a_command(self):
        self.assertIsNone(parse_command("hello"))

    def test_empty_input_is_not_a_command(self):
        self.assertIsNone(parse_command("   "))

    def test_slash_only_is_not_a_command(self):
        self.assertIsNone(parse_command("/"))

    def test_bot_mention_suffix_is_ignored(self):
        command = parse_command("/status@my_bot")
        self.assertEqual(command.name, "status")


if __name__ == "__main__":
    unittest.main()
