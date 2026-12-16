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

    def test_text_to_wake_and_back_then_quit(self):
        app = self.app
        for name in ("LLMCore", "PersistentMemory", "FileSystemAgent", "WordAgent",
                     "Router", "RAGAgent", "goForWakeWord"):
            self.enterContext(patch.object(app, name))
        app.console.input.side_effect = ["1", "switch", "quit"]
        app.SpeechInput.return_value.listen.side_effect = ["switch"]
        with self.assertRaises(SystemExit):
            app.main()
        app.goForWakeWord.assert_called_once()
        app.SpeechInput.return_value.listen.assert_called_once()
        app.PersistentMemory.return_value.save.assert_called_once()
