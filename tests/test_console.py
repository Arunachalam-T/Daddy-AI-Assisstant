import sys
import unittest
from unittest.mock import MagicMock, patch

from core.memory import ConversationMemory


class ConsoleTests(unittest.TestCase):
    def setUp(self):
        services = ("core.speech_input", "core.speech_output", "core.wakeword", "core.rag")
        with patch.dict(sys.modules, {name: MagicMock() for name in services}), patch("loguru.logger"):
            import main
        self.app = main
        self.enterContext(patch.object(main, "console"))

    def test_clear_removes_session_context_too(self):
        for command in ("clear conversations", "clear all memory"):
            memory = ConversationMemory()
            memory.add_user_message("private")
            self.app.handleSpecialCommands(command, "text", memory, MagicMock(), None, None, None)
            self.assertEqual(memory.getHistory(), [])
