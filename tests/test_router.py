import unittest
from unittest.mock import patch

from core.router import Router


class RouterTests(unittest.TestCase):
    @patch("core.router.ChatOllama")
    def test_only_known_routes_dispatch_tools(self, model):
        router = Router()
        invoke = model.return_value.invoke
        invoke.return_value.content = " Word "
        self.assertEqual(router.route("request"), "word")
        invoke.return_value.content = "probably filesystem"
        self.assertEqual(router.route("request"), "general")
        invoke.side_effect = ConnectionError()
        self.assertEqual(router.route("request"), "general")
