import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agents.filesystem_agent import FileSystemAgent
from agents.word_agent import WordAgent


class AgentTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        with patch("agents.filesystem_agent.ChatOllama"), patch("agents.word_agent.ChatOllama"):
            self.files = FileSystemAgent()
            self.word = WordAgent()

    def test_alias_requires_a_complete_path_component(self):
        for agent in (self.files, self.word):
            self.assertEqual(agent.resolve_path("homework"), Path.home() / "homework")
            self.assertEqual(agent.resolve_path("HOME/MyWork").name, "MyWork")

    def test_create_preserves_existing_files(self):
        data = {"path": str(self.root), "name": "notes.txt", "content": "original"}
        self.files.create_file(data)
        data["content"] = "new"
        self.assertIn("already exists", self.files.create_file(data))
        self.files.create_files(dict(data, files=["notes.txt", "other.txt"]))
        self.assertEqual((self.root / "notes.txt").read_text(), "original")
        self.assertEqual((self.root / "other.txt").read_text(), "new")

    def test_duplicate_document_keeps_original_title(self):
        data = {"path": str(self.root), "name": "report.docx", "title": "Original"}
        self.word.create(data)
        data["title"] = "Replacement"
        self.assertIn("already exists", self.word.create(data))
        self.assertIn("Original", self.word.read(data))
