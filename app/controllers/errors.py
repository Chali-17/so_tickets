"""
Manejadores de errores HTTP
RS2.1: Manejo profesional de errores
"""
from flask import render_template


def register_error_handlers(app):
    """
    Registra los manejadores de errores personalizados
    
    Args:
        app: Instancia de Flask
    """
    
    @app.errorhandler(403)
    def forbidden(error):
        """Error 403: Acceso prohibido"""
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(404)
    def not_found(error):
        """Error 404: Página no encontrada"""
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Error 500: Error interno del servidor"""
        from app import db
        db.session.rollback()  # Revertir cualquier transacción pendiente
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(413)
    def request_entity_too_large(error):
        """Error 413: Archivo demasiado grande"""
        return render_template('errors/413.html'), 413
