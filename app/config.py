import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB_DIR = ROOT / "knowledge-base"
ORDERS_FILE = ROOT / "data" / "orders.json"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_LLM = os.getenv("USE_LLM", "0") == "1"
DEBUG = os.getenv("DEBUG", "0") == "1"
