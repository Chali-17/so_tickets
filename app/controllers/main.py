"""
Controlador Principal
Vistas públicas y página de inicio
"""
from flask import Blueprint, render_template
from flask_login import current_user

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """
    Página de inicio
    Si no está autenticado ➜ enviar al login
    Si está autenticado     ➜ enviar a dashboard según su rol
    """
    if current_user.is_authenticated:
        if current_user.es_admin():
            return render_template('main/index.html', es_admin=True)
        else:
            return render_template('main/index.html', es_admin=False)
    
    # Si NO está autenticado, envía al login
    from flask import redirect, url_for
    return redirect(url_for('auth.login'))
