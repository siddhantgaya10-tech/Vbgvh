import io
import json
import unittest

import ai


class AiTest(unittest.TestCase):
    def test_reply(self):
        def fake(request, timeout):
            self.assertIn(ai.DEFAULT_MODEL, request.full_url)
            return io.BytesIO(json.dumps({"candidates": [{"content": {"parts": [{"text": "hi"}]}}]}).encode())
        self.assertEqual(ai.ask("k", [("user", "yo")], opener=fake), "hi")

    def test_offline(self):
        def fake(request, timeout):
            raise OSError
        with self.assertRaises(RuntimeError):
            ai.ask("k", [("user", "yo")], opener=fake)
