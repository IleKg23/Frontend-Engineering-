import sys
from pathlib import Path

src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from src.database import init_db, engine, Base
from src.config import DB_PATH, BASE_DIR
from src import models 

def main():
    print(f"📦 Initializing database...")
    print(f"📍 Database location: {DB_PATH}")
    print(f"📁 Data directory: {BASE_DIR}")
    
    BASE_DIR.mkdir(exist_ok=True)
    
    try:
        print("🔄 Creating database tables...")
        Base.metadata.create_all(engine)
        print("✅ Database tables created successfully!")
        
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"📊 Tables created: {tables}")
        
        if DB_PATH.exists():
            print(f"✅ Database file: {DB_PATH}")
            print(f"📊 File size: {DB_PATH.stat().st_size} bytes")
            
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()