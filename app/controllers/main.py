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
    Redirige según el tipo de usuario
    """
    if current_user.is_authenticated:
        if current_user.es_admin():
            return render_template('main/index.html', es_admin=True)
        else:
            return render_template('main/index.html', es_admin=False)
    
    return render_template('main/index.html', es_admin=False)


@main_bp.route('/acerca')
def acerca():
    """Página informativa sobre el sistema"""
    return render_template('main/acerca.html')
