"""Flask application configuration."""
import os
from pathlib import Path


class Config:
    """Base configuration."""
    
    # Base directory
    BASE_DIR = Path(__file__).resolve().parent.parent
    
    # Secret key for CSRF protection
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # SQLAlchemy settings - handle Render's postgres URL format
    database_url = os.environ.get('DATABASE_URL', f'sqlite:///{BASE_DIR}/app.db')
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_DATABASE_URI = database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Database path for raw SQLite operations
    DATABASE = str(BASE_DIR / 'app.db')
    
    # WTForms settings
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600  # 1 hour
    
    # Session settings - secure in production
    SESSION_COOKIE_SECURE = os.environ.get('SECRET_KEY') is not None  # True in production
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_PERMANENT = False
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour
    
    # App settings
    APP_NAME = 'NYC Family Benefits'
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'