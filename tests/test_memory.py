import unittest

from config import MAX_HISTORY
from core.memory import ConversationMemory


class ConversationTests(unittest.TestCase):
    def test_snapshot_is_independent(self):
        memory = ConversationMemory()
        memory.add_user_message("hello")
        memory.getHistory()[0]["content"] = "changed"
        self.assertEqual(memory.getHistory()[0]["content"], "hello")

    def test_history_keeps_recent_pairs(self):
        memory = ConversationMemory()
        for i in range(MAX_HISTORY + 1):
            memory.add_user_message(str(i))
            memory.add_agent_message("ok")
        history = memory.getHistory()
        self.assertEqual(len(history), MAX_HISTORY * 2)
        self.assertEqual(history[0], {"role": "user", "content": "1"})
        self.assertEqual(history[-1]["role"], "agent")
