from openai import OpenAI
import json
import sys
import os

def _load_config():
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
        base = os.path.join(base, "..")

    config_path = os.path.join(base, "config.json")

    with open(config_path) as f:
        return json.load(f)

config = _load_config()

client = OpenAI(
    api_key=config["api_key"],
    base_url=config.get("base_url")
)