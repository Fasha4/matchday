import unittest
from contextlib import redirect_stdout
from io import StringIO

from common.renderer import render_matches


class TestRenderer(unittest.TestCase):

    def setUp(self):
        self.config = {
            "leagues": [
                {
                    "name_dazn": "Premier League",
                    "name_tvp": "Premier League",
                    "name_teleman": "Premier League",
                    "name_matchday": "Premier League",
                    "show": True,
                    "wp_img": 123,
                    "img": "https://example.com/logo.png",
                    "img_w": 100,
                    "img_h": 100,
                    "lang": "polski",
                    "comm": ""
                },
                {
                    "name_dazn": "La Liga",
                    "name_tvp": "La Liga",
                    "name_teleman": "La Liga",
                    "name_matchday": "La Liga",
                    "show": False,
                    "wp_img": 456,
                    "img": "https://example.com/laliga.png",
                    "img_w": 100,
                    "img_h": 100,
                    "lang": "polski",
                    "comm": ""
                }
            ]
        }

        self.matches = [
            {
                "name": "Premier League",
                "matches": [
                    {
                        "home": "Arsenal",
                        "away": "Chelsea",
                        "time": "18:30",
                        "link": "https://example.com/match",
                        "channel": "TVP Sport"
                    }
                ]
            }
        ]

        self.date = "2026-12-02"

    def test_dazn_link(self):
        html = render_matches(
            self.matches,
            self.date,
            self.config,
            "name_dazn",
            channel_name="DAZN"
        )

        self.assertIn(
            '<a href="https://example.com/match" '
            'target="_blank" rel="noopener">DAZN</a>',
            html
        )

    def test_tvp_link(self):
        html = render_matches(
            self.matches,
            self.date,
            self.config,
            "name_tvp",
            channel_name="sport.tvp.pl"
        )

        self.assertIn(
            ">sport.tvp.pl</a>",
            html
        )

    def test_teleman_channel(self):
        html = render_matches(
            self.matches,
            self.date,
            self.config,
            "name_teleman",
            use_match_channel=True
        )

        self.assertIn("TVP Sport", html)
        self.assertNotIn(
            '<a href="https://example.com/match"',
            html
        )

    def test_hidden_league(self):
        matches = [
            {
                "name": "La Liga",
                "matches": [
                    {
                        "home": "Real Madrid",
                        "away": "Barcelona",
                        "time": "21:00",
                        "link": "https://example.com/match2"
                    }
                ]
            }
        ]

        html = render_matches(
            matches,
            self.date,
            self.config,
            "name_dazn",
            channel_name="DAZN"
        )

        self.assertEqual(html, "")

    def test_night_match(self):
        matches = [
            {
                "name": "Premier League",
                "matches": [
                    {
                        "home": "Arsenal",
                        "away": "Chelsea",
                        "time": "02:30",
                        "link": "https://example.com/match"
                    }
                ]
            }
        ]

        html = render_matches(
            matches,
            self.date,
            self.config,
            "name_dazn",
            channel_name="DAZN"
        )

        self.assertIn("02:30*", html)
        self.assertIn(
            "*W nocy z środy na czwartek",
            html
        )

    def test_unknown_league(self):
        matches = [
            {
                "name": "Unknown League",
                "matches": []
            }
        ]

        output = StringIO()

        with redirect_stdout(output):
            render_matches(
                matches,
                self.date,
                self.config,
                "name_dazn",
                channel_name="DAZN"
            )

        self.assertIn(
            "Dodaj Unknown League do configa",
            output.getvalue()
        )


if __name__ == "__main__":
    unittest.main()