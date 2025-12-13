"""
Package de utilidades
"""
from app.utils.decorators import admin_required, cliente_required, verificar_acceso_ticket
from app.utils.file_handler import guardar_archivo, eliminar_archivo, archivo_permitido
from app.utils.email_handler import mail

__all__ = [
    'admin_required',
    'cliente_required',
    'verificar_acceso_ticket',
    'guardar_archivo',
    'eliminar_archivo',
    'archivo_permitido',
    'mail'  # ✅ Incluir mail si tu email_handler.py lo necesita
]

# También puedes agregar una función de archivo_permitido si no existe en file_handler.py
import os

# Si archivo_permitido no existe en file_handler.py, agrégalo aquí
if 'archivo_permitido' not in locals():
    def archivo_permitido(filename):
        """Verifica si la extensión del archivo está permitida"""
        from flask import current_app
        if not filename:
            return False
        
        ALLOWED_EXTENSIONS = current_app.config.get('ALLOWED_EXTENSIONS', 
                                                    {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'mp4', 'avi', 'mov', 'webm'})
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS