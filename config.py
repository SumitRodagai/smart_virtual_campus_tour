import os

class Config:
    SECRET_KEY = 'your-secret-key-here-change-this-in-production'
    DATABASE = 'campus_navigator.db'
    UPLOAD_FOLDER = 'static/uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size