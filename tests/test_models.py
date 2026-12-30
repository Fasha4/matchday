import unittest

from common.models import create_match


class TestCreateMatch(unittest.TestCase):

    def test_required_fields(self):
        match = create_match(
            "Arsenal",
            "Chelsea",
            "18:30",
            "Premier League"
        )

        self.assertEqual(
            match,
            {
                "home": "Arsenal",
                "away": "Chelsea",
                "time": "18:30",
                "league": "Premier League"
            }
        )

    def test_optional_link(self):
        match = create_match(
            "Arsenal",
            "Chelsea",
            "18:30",
            "Premier League",
            link="https://example.com"
        )

        self.assertEqual(
            match["link"],
            "https://example.com"
        )

    def test_optional_fields_absent(self):
        match = create_match(
            "Arsenal",
            "Chelsea",
            "18:30",
            "Premier League"
        )

        self.assertNotIn("link", match)
        self.assertNotIn("comm", match)
        self.assertNotIn("channel", match)


if __name__ == "__main__":
    unittest.main()