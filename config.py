import os

class Config:
    SECRET_KEY = 'your-secret-key-here-change-this-in-production'
    DATABASE = 'campus_navigator.db'
    
    # Updated upload folder to use images instead of uploads
    UPLOAD_FOLDER = 'static/images'
    
    # Allowed image extensions
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # Maximum file size: 16MB
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    # Image subfolder paths (for reference)
    LOCATIONS_FOLDER = os.path.join(UPLOAD_FOLDER, 'locations')
    STEPS_FOLDER = os.path.join(UPLOAD_FOLDER, 'steps')
    EXPLORE_FOLDER = os.path.join(UPLOAD_FOLDER, 'explore')
    
    # HTTP settings for local development
    PREFERRED_URL_SCHEME = 'http'
    SESSION_COOKIE_SECURE = False
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = 3600
    SESSION_TYPE = 'filesystem'
    
    # Database settings
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Email Configuration
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = 'campusnavigator474@gmail.com'
    MAIL_PASSWORD = 'jmvooapntfnxezbi'  # Your app password (spaces removed)
    MAIL_DEFAULT_SENDER = 'campusnavigator474@gmail.com'
    SUPPORT_CONTACT_NUMBER = '1234567891'
