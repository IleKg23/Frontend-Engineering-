from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from contextlib import contextmanager
from typing import Generator
import logging

from .config import DATABASE_URL

logger = logging.getLogger(__name__)

Base = declarative_base()

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  
    poolclass=StaticPool, 
    echo=False,  
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@contextmanager
def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        session.close()

def init_db():
    from . import models  
    
    Base.metadata.create_all(engine)
    logger.info("Database initialized at %s", DATABASE_URL)

def drop_db():
    Base.metadata.drop_all(engine)
    logger.warning("Database dropped!")

def get_session() -> Session:
    return SessionLocal()