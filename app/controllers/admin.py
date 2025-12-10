"""
Controlador de Administración
RF1.1: Creación de usuarios por Admin
RF4.1: Dashboard con estadísticas
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models import Usuario, Rol, Ticket
from app.forms import CrearUsuarioForm
from app.utils import admin_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """
    RF4.1: Dashboard principal para Admin/Soporte
    Muestra estadísticas de tickets agrupados por estado
    """
    # Obtener estadísticas de tickets
    estadisticas = Ticket.obtener_estadisticas()
    
    # Tickets recientes (últimos 10)
    tickets_recientes = Ticket.query.order_by(Ticket.fecha_actualizacion.desc()).limit(10).all()
    
    # Tickets sin iniciar
    tickets_sin_iniciar = Ticket.query.filter_by(estado='Sin Iniciar').order_by(Ticket.fecha_creacion.desc()).limit(5).all()
    
    # Tickets en proceso
    tickets_en_proceso = Ticket.query.filter_by(estado='En Proceso').order_by(Ticket.fecha_actualizacion.desc()).limit(5).all()
    
    # Estadísticas de usuarios
    total_usuarios = Usuario.query.count()
    total_clientes = Usuario.query.join(Rol).filter(Rol.nombre_rol == 'Cliente').count()
    total_admins = Usuario.query.join(Rol).filter(Rol.nombre_rol == 'Admin/Soporte').count()
    
    return render_template('admin/dashboard.html',
                         estadisticas=estadisticas,
                         tickets_recientes=tickets_recientes,
                         tickets_sin_iniciar=tickets_sin_iniciar,
                         tickets_en_proceso=tickets_en_proceso,
                         total_usuarios=total_usuarios,
                         total_clientes=total_clientes,
                         total_admins=total_admins)


@admin_bp.route('/usuarios')
@login_required
@admin_required
def usuarios():
    """
    Lista de todos los usuarios del sistema
    """
    page = request.args.get('page', 1, type=int)
    
    usuarios = Usuario.query.order_by(Usuario.fecha_creacion.desc()).paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    return render_template('admin/usuarios.html', usuarios=usuarios)


@admin_bp.route('/usuarios/crear', methods=['GET', 'POST'])
@login_required
@admin_required
def crear_usuario():
    """
    RF1.1: Crear usuario con asignación de rol
    Solo Admin puede crear usuarios
    """
    form = CrearUsuarioForm()
    
    # Cargar opciones de roles
    roles = Rol.query.all()
    form.rol.choices = [(r.id_rol, r.nombre_rol) for r in roles]
    
    if form.validate_on_submit():
        # Crear nuevo usuario
        nuevo_usuario = Usuario(
            nombre=form.nombre.data,
            email=form.email.data.lower(),
            fk_id_rol=form.rol.data
        )
        nuevo_usuario.set_password(form.password.data)
        
        try:
            db.session.add(nuevo_usuario)
            db.session.commit()
            
            flash(f'Usuario {nuevo_usuario.email} creado exitosamente.', 'success')
            return redirect(url_for('admin.usuarios'))
        
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error al crear usuario: {str(e)}")
            flash('Error al crear el usuario. Intenta nuevamente.', 'danger')
    
    return render_template('admin/crear_usuario.html', form=form)


@admin_bp.route('/usuarios/<int:usuario_id>/toggle-activo', methods=['POST'])
@login_required
@admin_required
def toggle_usuario_activo(usuario_id):
    """
    Activar/Desactivar un usuario
    RS1: Solo admin puede cambiar el estado de usuarios
    """
    usuario = Usuario.query.get_or_404(usuario_id)
    
    # No permitir desactivarse a sí mismo
    if usuario.id_usuario == current_user.id_usuario:
        flash('No puedes cambiar tu propio estado.', 'warning')
        return redirect(url_for('admin.usuarios'))
    
    # Cambiar estado
    usuario.activo = not usuario.activo
    
    try:
        db.session.commit()
        estado = 'activado' if usuario.activo else 'desactivado'
        flash(f'Usuario {usuario.email} {estado} exitosamente.', 'success')
    
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error al cambiar estado de usuario: {str(e)}")
        flash('Error al cambiar el estado del usuario.', 'danger')
    
    return redirect(url_for('admin.usuarios'))


@admin_bp.route('/reportes')
@login_required
@admin_required
def reportes():
    """
    Vista de reportes y estadísticas detalladas
    """
    # Estadísticas generales
    estadisticas = Ticket.obtener_estadisticas()
    
    # Tickets por mes (últimos 6 meses)
    from datetime import datetime, timedelta
    from sqlalchemy import func, extract
    
    hace_6_meses = datetime.utcnow() - timedelta(days=180)
    
    tickets_por_mes = db.session.query(
        extract('year', Ticket.fecha_creacion).label('año'),
        extract('month', Ticket.fecha_creacion).label('mes'),
        func.count(Ticket.id_ticket).label('total')
    ).filter(
        Ticket.fecha_creacion >= hace_6_meses
    ).group_by('año', 'mes').order_by('año', 'mes').all()
    
    # Top usuarios con más tickets
    usuarios_top = db.session.query(
        Usuario.nombre,
        Usuario.email,
        func.count(Ticket.id_ticket).label('total_tickets')
    ).join(Ticket).group_by(Usuario.id_usuario).order_by(func.count(Ticket.id_ticket).desc()).limit(10).all()
    
    return render_template('admin/reportes.html',
                         estadisticas=estadisticas,
                         tickets_por_mes=tickets_por_mes,
                         usuarios_top=usuarios_top)
