"""
Package de controladores (Blueprints)
Centraliza la importación de los blueprints de la aplicación
"""

from app.controllers.auth import auth_bp
from app.controllers.main import main_bp
from app.controllers.tickets import tickets_bp
from app.controllers.admin import admin_bp

__all__ = (
    'auth_bp',
    'main_bp',
    'tickets_bp',
    'admin_bp',
)
