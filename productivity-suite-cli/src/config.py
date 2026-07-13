
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path.home() / ".productivity_suite"
DB_PATH = BASE_DIR / "data.db"
CONFIG_PATH = BASE_DIR / "config.json"

BASE_DIR.mkdir(exist_ok=True)

DATABASE_URL = f"sqlite:///{DB_PATH}"

TIMER_WORK_MINUTES = int(os.getenv("TIMER_WORK", "25"))
TIMER_BREAK_MINUTES = int(os.getenv("TIMER_BREAK", "5"))
TIMER_LONG_BREAK_MINUTES = int(os.getenv("TIMER_LONG_BREAK", "15"))
TIMER_SESSIONS_BEFORE_LONG = int(os.getenv("TIMER_SESSIONS", "4"))

DEFAULT_TAGS = ["urgent", "important", "study", "work", "personal", "admin"]

MARKDOWN_EXTENSIONS = ["extra", "codehilite", "toc"]

PROJECT_STATUSES = ["planning", "active", "on-hold", "completed", "archived"]
TASK_PRIORITIES = ["low", "medium", "high", "critical"]

COLORS = {
    "primary": "cyan",
    "success": "green",
    "warning": "yellow",
    "error": "red",
    "info": "blue",
    "dim": "grey70",
}