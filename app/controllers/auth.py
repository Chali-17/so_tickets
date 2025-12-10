"""
Controlador de Autenticación
RF1.1: Registro de usuarios
RF1.2: Login/Logout
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import Usuario, Rol
from app.forms import LoginForm, RegistroForm

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    RF1.2: Inicio de sesión
    Vista de login con validación de credenciales
    """
    # Si ya está autenticado, redirigir al dashboard
    if current_user.is_authenticated:
        if current_user.es_admin():
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('tickets.mis_tickets'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        # Buscar usuario por email
        usuario = Usuario.query.filter_by(email=form.email.data.lower()).first()
        
        # Verificar credenciales
        if usuario is None or not usuario.check_password(form.password.data):
            flash('Email o contraseña incorrectos.', 'danger')
            return redirect(url_for('auth.login'))
        
        # Verificar si el usuario está activo
        if not usuario.activo:
            flash('Tu cuenta ha sido desactivada. Contacta al administrador.', 'warning')
            return redirect(url_for('auth.login'))
        
        # Iniciar sesión
        login_user(usuario, remember=form.remember_me.data)
        
        # Redirigir a la página solicitada o al dashboard
        next_page = request.args.get('next')
        if not next_page or not next_page.startswith('/'):
            if usuario.es_admin():
                next_page = url_for('admin.dashboard')
            else:
                next_page = url_for('tickets.mis_tickets')
        
        flash(f'¡Bienvenido de nuevo, {usuario.nombre}!', 'success')
        return redirect(next_page)
    
    return render_template('auth/login.html', form=form)


@auth_bp.route('/registro', methods=['GET', 'POST'])
def registro():
    """
    RF1.1: Registro de nuevos usuarios (Clientes)
    Los usuarios se registran automáticamente como Clientes
    """
    # Si ya está autenticado, redirigir
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistroForm()
    
    if form.validate_on_submit():
        # Obtener el rol de Cliente
        rol_cliente = Rol.query.filter_by(nombre_rol='Cliente').first()
        
        if not rol_cliente:
            flash('Error en el sistema. Contacta al administrador.', 'danger')
            return redirect(url_for('auth.registro'))
        
        # Crear nuevo usuario
        nuevo_usuario = Usuario(
            nombre=form.nombre.data,
            email=form.email.data.lower(),
            fk_id_rol=rol_cliente.id_rol
        )
        nuevo_usuario.set_password(form.password.data)
        
        try:
            db.session.add(nuevo_usuario)
            db.session.commit()
            
            flash('¡Registro exitoso! Ahora puedes iniciar sesión.', 'success')
            return redirect(url_for('auth.login'))
        
        except Exception as e:
            db.session.rollback()
            flash('Error al crear la cuenta. Intenta nuevamente.', 'danger')
            return redirect(url_for('auth.registro'))
    
    return render_template('auth/registro.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    """
    Cierre de sesión
    """
    logout_user()
    flash('Has cerrado sesión exitosamente.', 'info')
    return redirect(url_for('main.index'))
