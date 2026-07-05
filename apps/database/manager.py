import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

logger = logging.getLogger("uvicorn.error")

# Setup safe data repository path on your project drive
DB_DIR = os.path.join("D:\\voice-to-insight-platform", "data")
os.makedirs(DB_DIR, exist_ok=True)
DATABASE_URL = f"sqlite:///{os.path.join(DB_DIR, 'clinical_records.db')}"

# Initialize SQLite database structural engine
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db():
    """
    Creates structural data tables inside the localized database instance if they do not exist.
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("[DATABASE] Local relational SQLite storage system initialized successfully.")
    except Exception as e:
        logger.error(f"[DATABASE] Critical error initializing storage repository schema: {e}")
        raise e

def get_db():
    """
    Contextual dependency provider for handling safe transactional session lifecycles.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()