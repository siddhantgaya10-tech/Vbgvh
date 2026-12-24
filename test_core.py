import unittest
from datetime import date

import core


class CoreTest(unittest.TestCase):
    def test_tasks_and_briefing(self):
        s = core.Store(":memory:")
        a = s.add("Old", "2027-01-01", "High")
        s.add("Now", "2027-01-05")
        s.add("Someday")
        text = core.briefing(s.open_tasks(), date(2027, 1, 5))
        self.assertIn("Overdue\n  - Old", text)
        self.assertIn("Due today\n  - Now", text)
        s.complete(a)
        self.assertEqual(len(s.open_tasks()), 2)

    def test_bad_input(self):
        s = core.Store(":memory:")
        for args in (("",), ("x", "31-01-2027")):
            with self.assertRaises(ValueError):
                s.add(*args)
        with self.assertRaises(ValueError):
            core.parse_time("25:00")


if __name__ == "__main__":
    unittest.main()
