from app.database import engine  # NOT backend.app.database
from sqlalchemy import text

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("Database connected! Result:", result.fetchone())
except Exception as e:
    print("Database connection failed:", e)
