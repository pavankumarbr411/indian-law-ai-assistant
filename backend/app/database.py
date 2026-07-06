# app/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.orm.session import Session
from app.config import DATABASE_URL  # keep config separate

# ------------------------
# SQLAlchemy Engine
# ------------------------
# pool_pre_ping avoids stale connections with MySQL/Postgres
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    future=True  # SQLAlchemy 1.4+ style
)

# ------------------------
# Session factory
# ------------------------
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
    future=True  # SQLAlchemy 1.4+ style
)

# ------------------------
# Declarative base for models
# ------------------------
Base = declarative_base()

# ------------------------
# FastAPI dependency to get DB session per request
# Usage in routes: db: Session = Depends(get_db)
# ------------------------
def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
