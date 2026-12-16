import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from core import persistent_memory as storage


class MemoryTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "memory.json"
        self.enterContext(patch.object(storage, "MEMORY_FILE", self.path))
        self.enterContext(patch.object(storage, "ChatOllama"))
        self.memory = storage.PersistentMemory()

    def test_round_trip_and_selective_clear(self):
        self.memory.addConversation("user", "hello")
        self.memory.addPreference("name", "Sam")
        self.memory.addTask("submit report")
        restored = storage.PersistentMemory()
        self.assertIn("hello", restored.buildContextBlock())
        restored.clearConversations()
        saved = storage.PersistentMemory()
        self.assertEqual(saved.getRecentConversations(), [])
        self.assertEqual(saved.getPreference("NAME"), "Sam")
        self.assertEqual(saved.getPendingTasks()[0]["task"], "submit report")

    def test_name_requires_a_value_and_preserves_case(self):
        self.memory.extract_and_save_preference("call me   ")
        self.assertEqual(self.memory.getEveryPreferences(), [])
        self.memory.extract_and_save_preference("Please CALL ME JoAnn!")
        self.assertEqual(self.memory.getPreference("user_name"), "JoAnn")

    def test_task_boundaries_and_completion(self):
        self.memory.extract_and_save_task("remember tomorrow")
        self.memory.extract_and_save_task("  remind me to Call Sam")
        self.memory.completeTask(" ")
        self.assertEqual([t["task"] for t in self.memory.getPendingTasks()], ["Call Sam"])
        self.memory.completeTask("sam")
        self.assertEqual(self.memory.getPendingTasks(), [])

    def test_partial_memory_gets_defaults(self):
        self.path.write_text('{"summary": "older notes"}')
        restored = storage.PersistentMemory()
        self.assertEqual(restored.getSummary(), "older notes")
        self.assertEqual(restored.getPendingTasks(), [])

    def test_invalid_memory_is_preserved(self):
        for invalid in ("{", "[]", '{"tasks": [{}]}'):
            self.path.write_text(invalid)
            with self.assertRaisesRegex(RuntimeError, "repair"):
                storage.PersistentMemory()
            self.assertEqual(self.path.read_text(), invalid)
