"""
Decoradores de seguridad y utilidades
RS1: Control de permisos por rol
RS2.1: Seguridad profesional
"""
from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user


def admin_required(f):
    """
    Decorador que requiere que el usuario sea Admin/Soporte
    RS1: Control de acceso basado en roles
    
    Usage:
        @admin_required
        def vista_protegida():
            pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Debes iniciar sesión para acceder a esta página.', 'warning')
            return redirect(url_for('auth.login'))
        
        if not current_user.es_admin():
            flash('No tienes permisos para acceder a esta página.', 'danger')
            abort(403)
        
        return f(*args, **kwargs)
    return decorated_function


def cliente_required(f):
    """
    Decorador que requiere que el usuario sea Cliente
    
    Usage:
        @cliente_required
        def vista_cliente():
            pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Debes iniciar sesión para acceder a esta página.', 'warning')
            return redirect(url_for('auth.login'))
        
        if not current_user.es_cliente():
            flash('No tienes permisos para acceder a esta página.', 'danger')
            abort(403)
        
        return f(*args, **kwargs)
    return decorated_function


def verificar_acceso_ticket(f):
    """
    Decorador que verifica si el usuario puede acceder a un ticket específico
    RS1: Los clientes solo pueden ver sus propios tickets
    
    El ticket_id debe ser un parámetro de la función decorada
    
    Usage:
        @verificar_acceso_ticket
        def ver_ticket(ticket_id):
            pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        from app.models import Ticket
        
        ticket_id = kwargs.get('ticket_id')
        if not ticket_id:
            abort(404)
        
        ticket = Ticket.query.get_or_404(ticket_id)
        
        # Admin puede ver todos los tickets
        if current_user.es_admin():
            return f(*args, **kwargs)
        
        # Cliente solo puede ver sus propios tickets
        if ticket.fk_id_usuario != current_user.id_usuario:
            flash('No tienes permiso para ver este ticket.', 'danger')
            abort(403)
        
        return f(*args, **kwargs)
    return decorated_function
