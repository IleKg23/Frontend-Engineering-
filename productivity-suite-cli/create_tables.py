
import sys
from pathlib import Path

src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from sqlalchemy import inspect
from src.database import engine, Base
from src.config import DB_PATH

from src.models import Note, Task, TimerSession, Project

def main():
    print("🔄 Creating database tables...")
    print(f"📍 Database: {DB_PATH}")
    
    try:
        Base.metadata.create_all(engine)
        print("✅ Tables created successfully!")
        
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"📊 Tables in database: {tables}")
        
        if not tables:
            print("❌ No tables were created!")
            return
        
        for table in tables:
            columns = inspector.get_columns(table)
            print(f"  📋 {table}: {len(columns)} columns")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()