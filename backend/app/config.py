import os
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

# ------------------------
# Database configuration
# ------------------------
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "root")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "ai_legal_assistant")

# Full DATABASE_URL (takes priority if provided)
DATABASE_URL = os.getenv("DATABASE_URL") or f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ------------------------
# JWT configuration
# ------------------------
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
SECRET_KEY = os.getenv("SECRET_KEY", "change_this_secret_key")  # default if not set
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

# ------------------------
# Optional: Debug info
# ------------------------
if os.getenv("DEBUG", "True") == "True":
    print(f"[DEBUG] Using DATABASE_URL: {DATABASE_URL}")
    print(f"[DEBUG] JWT Algorithm: {ALGORITHM}, Expire: {ACCESS_TOKEN_EXPIRE_MINUTES} mins")
