import json
import tempfile
import unittest
from pathlib import Path

from common.config import load_config


class TestLoadConfig(unittest.TestCase):

    def test_load_config(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)

            config_path = directory / "config.json"
            script_path = directory / "scraper.py"

            expected = {
                "name": "DAZN",
                "enabled": True
            }

            with open(config_path, "w", encoding="utf-8") as file:
                json.dump(expected, file)

            result = load_config(script_path)

            self.assertEqual(result, expected)

    def test_missing_config(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            script_path = Path(temp_dir) / "scraper.py"

            with self.assertRaises(FileNotFoundError):
                load_config(script_path)


if __name__ == "__main__":
    unittest.main()