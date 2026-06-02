import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "smart-city-secret-key")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "smart-city-jwt-secret")

    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///" + str(PROJECT_DIR / "database" / "city_tracker.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = str(
        PROJECT_DIR / "frontend" / "static" / "uploads" / "issue_images"
    )