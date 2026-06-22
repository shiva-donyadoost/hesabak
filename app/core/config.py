import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")
SECRET_KEY = os.getenv("SECRET_KEY", "default-secret-key-change-in-production")
SESSION_MAX_AGE = 60 * 60 * 24 * 7  # 7 days
