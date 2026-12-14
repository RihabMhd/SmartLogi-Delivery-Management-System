from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

#connection to PostgreSQL (pool_pre_ping checks the connection is alive before using it)
engine = create_engine(settings.database_url, pool_pre_ping=True)

#factory that creates database sessions (one session = one unit of work)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

#parent class of all models; Alembic reads Base.metadata to know the tables
Base = declarative_base()


#FastAPI dependency: opens a session per request and always closes it
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()