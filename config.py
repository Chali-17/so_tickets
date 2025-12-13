"""
Configuración de la aplicación Flask
Maneja diferentes entornos (desarrollo, producción, testing)
"""
import os
from datetime import timedelta
from dotenv import load_dotenv

# Cargar variables de entorno
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))


class Config:
    """Configuración base"""
    
    # Seguridad
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://postgres:password@localhost:5432/tickets_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # Upload Configuration - CORREGIDO
    UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads')
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'mp4', 'avi', 'mov', 'webm'}
    
    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', 'True') == 'True'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # Email Configuration (Flask-Mail)
    MAIL_SERVER = os.environ.get('MAIL_HOST', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_ENCRYPTION', 'tls') == 'tls'
    MAIL_USE_SSL = os.environ.get('MAIL_ENCRYPTION', 'tls') == 'ssl'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', '')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
    MAIL_FROM_NAME = os.environ.get('MAIL_FROM_NAME', 'Sistema de Tickets')
    MAIL_FROM_ADDRESS = os.environ.get('MAIL_FROM_ADDRESS', 'sistema@ejemplo.com')
    MAIL_DEFAULT_SENDER = (MAIL_FROM_NAME, MAIL_FROM_ADDRESS)
    
    # CSRF Protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None
    
    # Pagination
    TICKETS_PER_PAGE = 10
    
    # Timezone
    TIMEZONE = 'America/Mexico_City'
    
    @classmethod
    def init_app(cls, app):
        """Inicialización específica de la configuración"""
        pass


class DevelopmentConfig(Config):
    """Configuración para desarrollo"""
    DEBUG = True
    SQLALCHEMY_ECHO = False
    # En desarrollo usamos HTTP, desactivar cookie segura
    SESSION_COOKIE_SECURE = False
    
    @classmethod
    def init_app(cls, app):
        """Inicialización para desarrollo"""
        Config.init_app(app)
        print(f"[DEV] Upload folder: {cls.UPLOAD_FOLDER}")
        print(f"[DEV] Static folder: {app.static_folder}")
        print(f"[DEV] Allowed extensions: {cls.ALLOWED_EXTENSIONS}")


class ProductionConfig(Config):
    """Configuración para producción"""
    DEBUG = False
    TESTING = False
    
    @classmethod
    def init_app(cls, app):
        """Inicialización para producción"""
        Config.init_app(app)
        # En producción, asegurar que SECRET_KEY esté definida
        if not os.environ.get('SECRET_KEY'):
            raise ValueError('SECRET_KEY must be set in production')
        
        # Asegurar que la carpeta de uploads existe
        if not os.path.exists(cls.UPLOAD_FOLDER):
            os.makedirs(cls.UPLOAD_FOLDER, exist_ok=True)


class TestingConfig(Config):
    """Configuración para testing"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    UPLOAD_FOLDER = os.path.join(basedir, 'tests', 'test_uploads')


# Diccionario de configuraciones
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}