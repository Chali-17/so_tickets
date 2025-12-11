"""
Inicialización del paquete de la aplicación
Factory pattern para crear instancias de Flask
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import config
from app.utils.email_handler import mail

# Inicializar extensiones
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()


def create_app(config_name='default'):
    """
    Factory para crear la aplicación Flask
    
    Args:
        config_name: Nombre de la configuración a usar (development, production, testing)
    
    Returns:
        Flask app instance
    """
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Inicializar extensiones con la app
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    
    # Configurar Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'
    login_manager.login_message_category = 'warning'
    
    # Registrar blueprints (rutas)
    from app.controllers import auth_bp, main_bp, tickets_bp, admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(tickets_bp)
    app.register_blueprint(admin_bp)
    
    # Crear directorio de uploads si no existe
    import os
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Registrar manejadores de errores
    from app.controllers.errors import register_error_handlers
    register_error_handlers(app)
    
    # Registrar filtros personalizados para templates
    from app.utils.filters import register_filters
    register_filters(app)
    
    return app


# Importar modelos para que SQLAlchemy los reconozca
from app import models
