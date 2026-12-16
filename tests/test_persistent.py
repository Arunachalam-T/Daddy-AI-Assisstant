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
