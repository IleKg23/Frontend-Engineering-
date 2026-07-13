import sys
from pathlib import Path

src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from src.cli import cli
from src.database import init_db
from src.config import DB_PATH

if __name__ == "__main__":
   
    if not DB_PATH.exists():
        print("📦 Initializing database...")
        init_db()
        print("Database initialized at:", DB_PATH)
    
    cli()