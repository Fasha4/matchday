import unittest

from common.dates import is_next_day


class TestIsNextDay(unittest.TestCase):

    def test_normal_time(self):
        result = is_next_day("18:30", "2026-12-02")
        self.assertEqual(result, (False, ""))

    def test_midnight(self):
        result = is_next_day("00:00", "2026-12-02")
        self.assertEqual(
            result,
            (True, "środy na czwartek")
        )

    def test_early_morning(self):
        result = is_next_day("05:59", "2026-12-02")
        self.assertEqual(
            result,
            (True, "środy na czwartek")
        )

    def test_six_oclock(self):
        result = is_next_day("06:00", "2026-12-02")
        self.assertEqual(result, (False, ""))

    def test_year_change(self):
        result = is_next_day("01:30", "2026-12-31")
        self.assertEqual(
            result,
            (True, "czwartku na piątek")
        )


if __name__ == "__main__":
    unittest.main()