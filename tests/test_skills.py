import datetime
import random
import tempfile
import unittest
from pathlib import Path

from jarvis.skills.calculator import CalculatorSkill, safe_eval
from jarvis.skills.clock import ClockSkill
from jarvis.skills.notes import NotesSkill
from jarvis.skills.reminders import RemindersSkill
from jarvis.skills.smalltalk import SmallTalkSkill
from jarvis.skills.system_info import SystemInfoSkill


class TestCalculator(unittest.TestCase):
    def setUp(self):
        self.skill = CalculatorSkill()

    def test_safe_eval_arithmetic(self):
        self.assertEqual(safe_eval("2 + 3 * 4"), 14)
        self.assertEqual(safe_eval("(2 + 3) * 4"), 20)
        self.assertEqual(safe_eval("2 ** 10"), 1024)
        self.assertEqual(safe_eval("-5 + 2"), -3)
        self.assertEqual(safe_eval("7 // 2"), 3)
        self.assertEqual(safe_eval("7 % 2"), 1)

    def test_safe_eval_rejects_code(self):
        for evil in ("__import__('os')", "abs(1)", "x", "'a' * 3", "[1,2]"):
            with self.assertRaises((ValueError, SyntaxError)):
                safe_eval(evil)

    def test_handles_plain_expression(self):
        self.assertTrue(self.skill.can_handle("2 + 2"))
        self.assertEqual(self.skill.handle("2 + 2"), "2 + 2 = 4")

    def test_handles_prefixed_question(self):
        self.assertTrue(self.skill.can_handle("what is 12 * (3 + 4)?"))
        self.assertEqual(self.skill.handle("what is 12 * (3 + 4)?"), "12 * (3 + 4) = 84")

    def test_caret_means_power(self):
        self.assertEqual(self.skill.handle("2^10"), "2^10 = 1024")

    def test_division_by_zero(self):
        self.assertIn("zero", self.skill.handle("1 / 0"))

    def test_ignores_non_math(self):
        self.assertFalse(self.skill.can_handle("what is love"))
        self.assertFalse(self.skill.can_handle("hello"))


class TestClock(unittest.TestCase):
    def setUp(self):
        self.now = datetime.datetime(2026, 7, 12, 15, 4)
        self.skill = ClockSkill(now=self.now)

    def test_time(self):
        self.assertTrue(self.skill.can_handle("what time is it"))
        self.assertEqual(self.skill.handle("what time is it"), "It is 3:04 PM.")

    def test_date(self):
        self.assertTrue(self.skill.can_handle("what's today's date"))
        self.assertEqual(
            self.skill.handle("today's date"), "Today is Sunday, July 12, 2026."
        )


class TestNotes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.skill = NotesSkill(Path(self.tmp.name) / "notes.json")

    def test_add_and_list(self):
        self.assertEqual(self.skill.handle("note buy milk"), "Noted: buy milk")
        self.skill.handle("remember that the wifi password is hunter2")
        listing = self.skill.handle("show my notes")
        self.assertIn("1. buy milk", listing)
        self.assertIn("2. the wifi password is hunter2", listing)

    def test_empty_list(self):
        self.assertEqual(self.skill.handle("show my notes"), "You have no notes.")

    def test_clear(self):
        self.skill.handle("note something")
        self.skill.handle("clear notes")
        self.assertEqual(self.skill.handle("show my notes"), "You have no notes.")

    def test_note_without_body_prompts(self):
        self.assertIn("What should the note say", self.skill.handle("note "))


class TestReminders(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.current = [1000.0]
        self.skill = RemindersSkill(
            Path(self.tmp.name) / "reminders.json", clock=lambda: self.current[0]
        )

    def test_set_and_trigger(self):
        reply = self.skill.handle("remind me to stretch in 20 minutes")
        self.assertIn("stretch", reply)
        self.assertEqual(self.skill.pop_due(), [])
        self.current[0] += 20 * 60
        self.assertEqual(self.skill.pop_due(), ["stretch"])
        # Popped reminders don't fire twice.
        self.assertEqual(self.skill.pop_due(), [])

    def test_list_pending(self):
        self.skill.handle("remind me to call mom in 2 hours")
        listing = self.skill.handle("show reminders")
        self.assertIn("call mom", listing)

    def test_no_reminders(self):
        self.assertEqual(
            self.skill.handle("show reminders"), "You have no pending reminders."
        )


class TestSmallTalkAndSystem(unittest.TestCase):
    def test_greeting(self):
        skill = SmallTalkSkill()
        self.assertTrue(skill.can_handle("hello"))
        self.assertIn("Hello", skill.handle("hello"))

    def test_identity(self):
        skill = SmallTalkSkill()
        self.assertIn("Jarvis", skill.handle("who are you?"))

    def test_joke_deterministic(self):
        skill = SmallTalkSkill(rng=random.Random(0))
        self.assertTrue(skill.handle("tell me a joke"))

    def test_system_info(self):
        skill = SystemInfoSkill()
        self.assertTrue(skill.can_handle("system info"))
        report = skill.handle("system info")
        self.assertIn("OS:", report)
        self.assertIn("CPUs:", report)


if __name__ == "__main__":
    unittest.main()
