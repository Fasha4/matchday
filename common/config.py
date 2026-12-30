import json
from pathlib import Path


def load_config(script_file):
    config_path = Path(script_file).resolve().parent / "config.json"

    with open(config_path, encoding="utf-8") as file:
        return json.load(file)