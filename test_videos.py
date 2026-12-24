import sqlite3
import unittest
from datetime import date

import videos


class VideoTest(unittest.TestCase):
    def test_save_and_alerts(self):
        db = sqlite3.connect(":memory:")
        videos.setup(db)
        v = {"title": "A", "stage": "Editing", "publish": "2027-01-01", "amount": "500", "invoice": "Sent"}
        videos.save(db, v)
        text = videos.alerts(db, date(2027, 1, 2))
        self.assertIn("Late video: A", text)
        self.assertIn("500", text)
        videos.save(db, dict(v, stage="Published", invoice="Paid"), 1)
        self.assertEqual(videos.alerts(db, date(2027, 1, 2)), "")
