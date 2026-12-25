import unittest

from aurix.desktop.chat_model import ChatModel, MAX_INPUT, MAX_OUTPUT, MAX_MESSAGES, MAX_TRANSCRIPT


class ChatModelTests(unittest.TestCase):
    def test_multilingual_turn(self):
        model = ChatModel()
        req = model.submit("  मुझे algorithm समझना है।  ")
        self.assertEqual(model.messages[0].text, "मुझे algorithm समझना है।")
        self.assertTrue(model.complete(req, "Ask me which part."))
        self.assertEqual([m.role for m in model.messages], ["user", "assistant"])
        self.assertIsNone(model.active)

    def test_invalid_inputs(self):
        for value in ("", "  ", None, 1, "x" * (MAX_INPUT + 1), "x\x00"):
            with self.subTest(value=type(value)):
                model = ChatModel()
                self.assertIsNone(model.submit(value))
                self.assertFalse(model.messages)

    def test_single_active_request(self):
        model = ChatModel()
        req = model.submit("First")
        self.assertIsNone(model.submit("Second"))
        self.assertFalse(model.clear())
        self.assertTrue(model.complete(req, "Done"))

    def test_stale_request(self):
        model = ChatModel()
        one = model.submit("First")
        self.assertFalse(model.complete(one+1, "Unexpected"))
        self.assertTrue(model.complete(one, "Done"))
        self.assertTrue(model.clear())
        two = model.submit("Next")
        self.assertGreater(two, one)
        self.assertFalse(model.complete(one, "Late"))
        self.assertEqual(model.active, two)

    def test_failure(self):
        model = ChatModel()
        req = model.submit("Hello")
        self.assertFalse(model.fail(req+1))
        self.assertTrue(model.fail(req))
        self.assertEqual(model.messages[-1].role, "notice")
        self.assertIsNone(model.active)

    def test_preview_label(self):
        model = ChatModel()
        req = model.submit("Hello")
        self.assertTrue(model.complete(req, "Hello", preview=True))
        self.assertEqual(model.messages[-1].role, "preview")

    def test_bad_output(self):
        model = ChatModel()
        req = model.submit("Hello")
        self.assertTrue(model.complete(req, ""))
        self.assertEqual(model.messages[-1].role, "notice")

    def test_bounded_output(self):
        model = ChatModel()
        req = model.submit("Hello")
        model.complete(req, "x" * (MAX_OUTPUT + 50))
        self.assertIn("truncated", model.messages[-1].text)

    def test_bounded_history(self):
        model = ChatModel()
        for i in range(100):
            req = model.submit("x" * MAX_INPUT)
            model.complete(req, "a" * MAX_OUTPUT)
        self.assertLessEqual(len(model.messages), MAX_MESSAGES)
        self.assertLessEqual(sum(len(m.text) for m in model.messages), MAX_TRANSCRIPT)
        self.assertGreater(model.omitted, 0)
        self.assertTrue(model.clear())
        self.assertEqual(model.omitted, 0)

    def test_bool_not_request_id(self):
        model = ChatModel()
        req = model.submit("Hello")
        self.assertFalse(model.complete(True, "Bad"))
        self.assertEqual(model.active, req)
