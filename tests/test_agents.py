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
