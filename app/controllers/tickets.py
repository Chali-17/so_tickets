"""
Controlador de Tickets
RF2: Gestión de tickets lado cliente
RF3: Gestión de tickets lado admin/soporte
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models import Ticket, Seguimiento, AdjuntoTicket, AdjuntoSeguimiento, Usuario, Rol
from app.forms import TicketForm, SeguimientoForm, CambiarEstadoForm
from app.utils import verificar_acceso_ticket, admin_required, guardar_archivo, eliminar_archivo, archivo_permitido
from app.utils.email_handler import (
    send_ticket_created_email,
    send_ticket_created_admin_email,
    send_ticket_updated_email,
    send_seguimiento_email,
)
from werkzeug.utils import secure_filename
import os
import time
from datetime import datetime

tickets_bp = Blueprint('tickets', __name__, url_prefix='/tickets')


@tickets_bp.route('/crear', methods=['GET', 'POST'])
@login_required
def crear_ticket():
    """
    RF2.1: Creación de tickets
    Permite a cualquier usuario crear un ticket con múltiples imágenes
    """
    form = TicketForm()
    
    if form.validate_on_submit():
        # Crear el ticket
        nuevo_ticket = Ticket(
            fk_id_usuario=current_user.id_usuario,
            titulo=form.titulo.data,
            descripcion_inicial=form.descripcion.data,
            estado='Sin Iniciar'
        )
        
        try:
            db.session.add(nuevo_ticket)
            db.session.flush()
            
            # Procesar múltiples archivos adjuntos del formulario
            archivos = form.adjuntos.data
            errores_archivos = []
            archivos_guardados = 0
            
            for archivo in archivos:
                if archivo and archivo.filename:
                    try:
                        # Verificar tipo de archivo
                        if not archivo_permitido(archivo.filename):
                            errores_archivos.append(f"Formato no permitido: {archivo.filename}")
                            continue
                        
                        # Generar nombre seguro y único
                        filename = secure_filename(archivo.filename)
                        timestamp = int(time.time())
                        unique_filename = f"ticket_{nuevo_ticket.id_ticket}_{timestamp}_{filename}"
                        
                        # Guardar archivo en la carpeta correcta
                        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads')
                        if not os.path.exists(upload_folder):
                            os.makedirs(upload_folder, exist_ok=True)
                        
                        filepath = os.path.join(upload_folder, unique_filename)
                        archivo.save(filepath)
                        
                        # Obtener tamaño del archivo
                        archivo.seek(0, os.SEEK_END)
                        tamaño_bytes = archivo.tell()
                        archivo.seek(0)
                        
                        # Crear registro en base de datos
                        adjunto = AdjuntoTicket(
                            fk_id_ticket=nuevo_ticket.id_ticket,
                            nombre_archivo=filename,
                            ruta_archivo=unique_filename,  # Solo el nombre del archivo
                            tipo_archivo=archivo.content_type,
                            tamaño_bytes=tamaño_bytes
                        )
                        db.session.add(adjunto)
                        archivos_guardados += 1
                        
                    except Exception as e:
                        errores_archivos.append(f"Error con {archivo.filename}: {str(e)}")
            
            # Mostrar resumen de archivos guardados
            if archivos_guardados > 0:
                flash(f'{archivos_guardados} archivo(s) adjuntado(s) exitosamente.', 'success')
            if errores_archivos:
                for error in errores_archivos:
                    flash(error, 'warning')
            
            db.session.commit()
            
            # Correo de confirmación al cliente
            try:
                send_ticket_created_email(
                    usuario_email=current_user.email,
                    usuario_nombre=current_user.nombre,
                    ticket_id=nuevo_ticket.id_ticket,
                    titulo=form.titulo.data
                )
            except Exception as e:
                current_app.logger.error(f"No se pudo enviar correo de ticket creado (cliente): {str(e)}")

            # Correo a todos los Admin/Soporte
            try:
                admins = Usuario.query.join(Rol).filter(
                    Rol.nombre_rol == 'Admin/Soporte', 
                    Usuario.activo.is_(True)
                ).all()
                
                admin_emails = [admin.email for admin in admins]
                if admin_emails:
                    send_ticket_created_admin_email(
                        admin_emails=admin_emails,
                        ticket_id=nuevo_ticket.id_ticket,
                        titulo=form.titulo.data,
                        creador_nombre=current_user.nombre,
                        creador_email=current_user.email
                    )
            except Exception as e:
                current_app.logger.error(f"No se pudo enviar correo de ticket creado (admins): {str(e)}")
            
            flash(f'¡Ticket #{nuevo_ticket.id_ticket} creado exitosamente!', 'success')
            return redirect(url_for('tickets.ver_ticket', ticket_id=nuevo_ticket.id_ticket))
        
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error al crear ticket: {str(e)}")
            flash('Error al crear el ticket. Intenta nuevamente.', 'danger')
    
    return render_template('tickets/crear_ticket.html', form=form)


@tickets_bp.route('/mis-tickets')
@login_required
def mis_tickets():
    """
    RF2.2: Visualización de tickets propios
    RF2.3: Historial de tickets
    Muestra los tickets del usuario actual
    """
    page = request.args.get('page', 1, type=int)
    estado_filtro = request.args.get('estado', None)
    
    # Construir query
    query = Ticket.query.filter_by(fk_id_usuario=current_user.id_usuario)
    
    # Filtrar por estado si se especifica
    if estado_filtro and estado_filtro in ['Sin Iniciar', 'En Proceso', 'Finalizado', 'Cancelado']:
        query = query.filter_by(estado=estado_filtro)
    
    # Ordenar por fecha de actualización (más recientes primero)
    query = query.order_by(Ticket.fecha_actualizacion.desc())
    
    # Paginar
    tickets = query.paginate(
        page=page,
        per_page=current_app.config.get('TICKETS_PER_PAGE', 10),
        error_out=False
    )
    
    # Calcular estadísticas
    estadisticas = {
        'total': Ticket.query.filter_by(fk_id_usuario=current_user.id_usuario).count(),
        'sin_iniciar': Ticket.query.filter_by(fk_id_usuario=current_user.id_usuario, estado='Sin Iniciar').count(),
        'en_proceso': Ticket.query.filter_by(fk_id_usuario=current_user.id_usuario, estado='En Proceso').count(),
        'finalizados': Ticket.query.filter_by(fk_id_usuario=current_user.id_usuario, estado='Finalizado').count(),
    }
    
    return render_template('tickets/mis_tickets.html',
                           tickets=tickets,
                           estadisticas=estadisticas,
                           estado_filtro=estado_filtro)

@tickets_bp.route('/<int:ticket_id>')
@login_required
@verificar_acceso_ticket
def ver_ticket(ticket_id):
    """
    RF2.2: Ver detalle de un ticket
    RF3.1: Admin puede ver todos los tickets
    Vista detallada del ticket con seguimientos y adjuntos
    """
    ticket = Ticket.query.get_or_404(ticket_id)
    
    # Obtener todos los seguimientos ordenados por fecha (más recientes primero)
    seguimientos = Seguimiento.query.filter_by(
        fk_id_ticket=ticket_id
    ).order_by(Seguimiento.fecha_creacion.desc()).all()
    
    # No necesitas adjuntos_ticket y adjuntos_por_seguimiento por separado
    # porque los adjuntos se obtienen a través de las relaciones en los modelos
    # Los adjuntos del ticket están en ticket.adjuntos.all()
    # Los adjuntos de seguimiento están en seguimiento.adjuntos.all()
    
    # Formularios para admin
    form_seguimiento = SeguimientoForm() if current_user.es_admin() else None
    form_estado = CambiarEstadoForm() if current_user.es_admin() else None
    
    # Pre-llenar el estado actual
    if form_estado:
        form_estado.estado.data = ticket.estado
    
    return render_template('tickets/ver_ticket.html',
                           ticket=ticket,
                           seguimientos=seguimientos,
                           form_seguimiento=form_seguimiento,
                           form_estado=form_estado)

@tickets_bp.route('/<int:ticket_id>/seguimiento', methods=['POST'])
@login_required
@admin_required
def agregar_seguimiento(ticket_id):
    """
    RF3.2: Agregar seguimiento
    Solo Admin/Soporte puede agregar seguimientos con múltiples archivos
    """
    ticket = Ticket.query.get_or_404(ticket_id)
    form = SeguimientoForm()
    
    if form.validate_on_submit():
        nuevo_seguimiento = Seguimiento(
            fk_id_ticket=ticket.id_ticket,
            fk_id_usuario_soporte=current_user.id_usuario,
            titulo_nota=form.titulo_nota.data,
            descripcion_nota=form.descripcion_nota.data
        )
        
        try:
            db.session.add(nuevo_seguimiento)
            db.session.flush()
            
            # Procesar múltiples archivos del formulario
            archivos = form.adjuntos.data
            errores_archivos = []
            archivos_guardados = 0
            
            for archivo in archivos:
                if archivo and archivo.filename:
                    try:
                        # Verificar tipo de archivo
                        if not archivo_permitido(archivo.filename):
                            errores_archivos.append(f"Formato no permitido: {archivo.filename}")
                            continue
                        
                        # Generar nombre seguro y único
                        filename = secure_filename(archivo.filename)
                        timestamp = int(time.time())
                        unique_filename = f"seguimiento_{nuevo_seguimiento.id_seguimiento}_{timestamp}_{filename}"
                        
                        # Guardar archivo en la carpeta correcta
                        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads')
                        if not os.path.exists(upload_folder):
                            os.makedirs(upload_folder, exist_ok=True)
                        
                        filepath = os.path.join(upload_folder, unique_filename)
                        archivo.save(filepath)
                        
                        # Obtener tamaño del archivo
                        archivo.seek(0, os.SEEK_END)
                        tamaño_bytes = archivo.tell()
                        archivo.seek(0)
                        
                        # Crear registro en base de datos
                        adjunto = AdjuntoSeguimiento(
                            fk_id_seguimiento=nuevo_seguimiento.id_seguimiento,
                            nombre_archivo=filename,
                            ruta_archivo=unique_filename,  # Solo el nombre del archivo
                            tipo_archivo=archivo.content_type,
                            tamaño_bytes=tamaño_bytes
                        )
                        db.session.add(adjunto)
                        archivos_guardados += 1
                        
                    except Exception as e:
                        errores_archivos.append(f"Error con {archivo.filename}: {str(e)}")
            
            # Actualizar fecha del ticket
            ticket.fecha_actualizacion = datetime.utcnow()
            db.session.commit()
            
            # Mostrar mensajes
            if archivos_guardados > 0:
                flash(f'{archivos_guardados} archivo(s) adjuntado(s) al seguimiento.', 'success')
            
            if errores_archivos:
                for error in errores_archivos:
                    flash(error, 'warning')
            
            flash('Seguimiento agregado exitosamente.', 'success')
            
            # Enviar correo de notificación
            try:
                send_seguimiento_email(
                    usuario_email=ticket.creador.email,
                    usuario_nombre=ticket.creador.nombre,
                    ticket_id=ticket.id_ticket,
                    titulo_nota=form.titulo_nota.data
                )
            except Exception as e:
                current_app.logger.warning(f"No se pudo enviar correo de seguimiento: {str(e)}")
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error al agregar seguimiento: {str(e)}")
            flash('Error al agregar el seguimiento.', 'danger')
    else:
        # Mostrar errores de validación del formulario
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'danger')
    
    return redirect(url_for('tickets.ver_ticket', ticket_id=ticket_id))


@tickets_bp.route('/<int:ticket_id>/cambiar-estado', methods=['POST'])
@login_required
@admin_required
def cambiar_estado(ticket_id):
    """
    RF3.3: Cambiar estado del ticket
    Solo Admin/Soporte puede cambiar el estado
    """
    ticket = Ticket.query.get_or_404(ticket_id)
    form = CambiarEstadoForm()
    
    if form.validate_on_submit():
        nuevo_estado = form.estado.data
        
        try:
            # Cambiar estado del ticket
            ticket.estado = nuevo_estado
            ticket.fecha_actualizacion = datetime.utcnow()
            db.session.commit()
            
            # Notificar cambio de estado
            try:
                send_ticket_updated_email(
                    usuario_email=ticket.creador.email,
                    usuario_nombre=ticket.creador.nombre,
                    ticket_id=ticket.id_ticket,
                    nuevo_estado=nuevo_estado
                )
            except Exception as e:
                current_app.logger.error(f"No se pudo enviar correo de estado: {str(e)}")
            
            flash(f'Estado del ticket cambiado a "{nuevo_estado}".', 'success')
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error al cambiar estado: {str(e)}")
            flash('Error al cambiar el estado.', 'danger')
    
    return redirect(url_for('tickets.ver_ticket', ticket_id=ticket_id))


@tickets_bp.route('/todos')
@login_required
@admin_required
def todos_tickets():
    """
    RF3.1: Ver todos los tickets (solo Admin)
    Vista de todos los tickets en el sistema
    """
    page = request.args.get('page', 1, type=int)
    estado_filtro = request.args.get('estado', None)
    orden = request.args.get('orden', 'fecha_desc')  # Nuevo: parámetro de orden
    
    # Construir query
    query = Ticket.query
    
    # Filtrar por estado - CORREGIR: "Sin meta" → "Sin Iniciar"
    if estado_filtro and estado_filtro in ['Sin Iniciar', 'En Proceso', 'Finalizado', 'Cancelado']:
        query = query.filter_by(estado=estado_filtro)
    elif estado_filtro == 'Sin meta':  # Manejar el viejo nombre si existe
        query = query.filter_by(estado='Sin Iniciar')
    
    # Aplicar orden - AGREGADO
    if orden == 'fecha_asc':
        query = query.order_by(Ticket.fecha_creacion.asc())
    elif orden == 'estado':
        query = query.order_by(Ticket.estado.asc())
    elif orden == 'id_desc':
        query = query.order_by(Ticket.id_ticket.desc())
    else:  # fecha_desc por defecto
        query = query.order_by(Ticket.fecha_actualizacion.desc())
    
    # Paginar
    tickets = query.paginate(
        page=page,
        per_page=current_app.config.get('TICKETS_PER_PAGE', 10),
        error_out=False
    )
    
    # Calcular estadísticas
    estadisticas = {
        'total': Ticket.query.count(),
        'sin_iniciar': Ticket.query.filter_by(estado='Sin Iniciar').count(),
        'en_proceso': Ticket.query.filter_by(estado='En Proceso').count(),
        'finalizados': Ticket.query.filter_by(estado='Finalizado').count(),
        'cancelados': Ticket.query.filter_by(estado='Cancelado').count(),
    }
    
    return render_template('tickets/todos_tickets.html',
                           tickets=tickets,
                           estadisticas=estadisticas,
                           estado_filtro=estado_filtro,
                           orden_actual=orden)  # AGREGADO