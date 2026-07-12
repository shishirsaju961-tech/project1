import tempfile
import unittest
from pathlib import Path

from jarvis.assistant import Assistant
from jarvis.cli import main


class TestAssistant(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.assistant = Assistant(data_dir=Path(self.tmp.name))

    def test_dispatches_to_calculator(self):
        self.assertEqual(self.assistant.respond("what is 6 * 7"), "6 * 7 = 42")

    def test_dispatches_to_notes(self):
        self.assertEqual(self.assistant.respond("Note buy milk"), "Noted: buy milk")
        self.assertIn("buy milk", self.assistant.respond("show my notes"))

    def test_help_lists_skills(self):
        reply = self.assistant.respond("help")
        for name in ("notes", "reminders", "clock", "calculator", "system", "help"):
            self.assertIn(name, reply)

    def test_unknown_input_gets_fallback_reply(self):
        self.assertIn("help", self.assistant.respond("flibbertigibbet"))

    def test_empty_input(self):
        self.assertIn("help", self.assistant.respond("   "))

    def test_llm_fallback_used_when_no_skill_matches(self):
        assistant = Assistant(
            data_dir=Path(self.tmp.name), fallback=lambda text: f"LLM says: {text}"
        )
        self.assertEqual(
            assistant.respond("what is the capital of France"),
            "LLM says: what is the capital of France",
        )
        # Skills still win over the fallback.
        self.assertEqual(assistant.respond("2 + 2"), "2 + 2 = 4")

    def test_llm_fallback_errors_are_contained(self):
        def boom(text):
            raise RuntimeError("api down")

        assistant = Assistant(data_dir=Path(self.tmp.name), fallback=boom)
        reply = assistant.respond("something open ended")
        self.assertIn("api down", reply)

    def test_due_reminder_announced_on_next_interaction(self):
        self.assistant.respond("remind me to stretch in 1 second")
        import time

        time.sleep(1.1)
        reply = self.assistant.respond("what is 1 + 1")
        self.assertIn("Reminder: stretch", reply)
        self.assertIn("1 + 1 = 2", reply)


class TestCli(unittest.TestCase):
    def test_one_shot_query(self):
        import contextlib
        import io

        with tempfile.TemporaryDirectory() as tmp:
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = main(["--data-dir", tmp, "--no-llm", "what", "is", "2", "+", "2"])
            self.assertEqual(code, 0)
            self.assertIn("2 + 2 = 4", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
