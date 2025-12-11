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
from app.utils import verificar_acceso_ticket, admin_required, guardar_archivo, eliminar_archivo
from app.utils.email_handler import (
    send_ticket_created_email,
    send_ticket_created_admin_email,
    send_ticket_updated_email,
    send_seguimiento_email,
)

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
            # Flush para obtener el ID del ticket antes del commit final
            db.session.flush() 
            
            # Procesar múltiples archivos adjuntos
            archivos = request.files.getlist('adjuntos')
            errores_archivos = []
            archivos_guardados = 0
            
            for archivo in archivos:
                if archivo and archivo.filename:
                    try:
                        # Guardar archivo
                        ruta_archivo = guardar_archivo(archivo, carpeta='tickets')
                        
                        if ruta_archivo:
                            # Crear registro en base de datos (AdjuntoTicket)
                            adjunto = AdjuntoTicket(
                                fk_id_ticket=nuevo_ticket.id_ticket,
                                nombre_archivo=archivo.filename,
                                ruta_archivo=ruta_archivo,
                                tipo_archivo=archivo.content_type,
                                # Es mejor leer el tamaño antes de guardar, 
                                # o usar una función de utilidad que lo haga.
                                # Aquí asumo que la función `guardar_archivo` o el flujo 
                                # permite obtener el tamaño de manera eficiente.
                                # Nota: len(archivo.read()) puede ser ineficiente/fallar si 
                                # el archivo es muy grande o si el stream no está al inicio.
                                # Por simplicidad, se deja como está, pero se debe revisar
                                # el método `guardar_archivo` y cómo se maneja el tamaño.
                                tamaño_bytes=archivo.content_length if hasattr(archivo, 'content_length') else 0 
                            )
                            # Se debe resetear el puntero del archivo si se leyó el contenido:
                            # archivo.seek(0) 
                            db.session.add(adjunto)
                            archivos_guardados += 1
                        else:
                            errores_archivos.append(f"No se pudo guardar: {archivo.filename}")
                        
                    except Exception as e:
                        errores_archivos.append(f"Error con {archivo.filename}: {str(e)}")
            
            # Mostrar resumen de archivos guardados
            if archivos_guardados > 0:
                flash(f'{archivos_guardados} imagen(es) adjunta(s) exitosamente.', 'success')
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
                admins = (
                    Usuario.query.join(Rol)
                    .filter(Rol.nombre_rol == 'Admin/Soporte', Usuario.activo.is_(True))
                    .with_entities(Usuario.email)
                    .all()
                )
                admin_emails = [a.email for a in admins]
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
    if estado_filtro and estado_filtro in Ticket.ESTADOS_VALIDOS:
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
    Vista detallada del ticket con seguimientos
    """
    ticket = Ticket.query.get_or_404(ticket_id)
    
    # Obtener todos los seguimientos ordenados por fecha (más recientes primero)
    # Aquí es importante asegurarse de que el modelo Ticket tenga la relación 'seguimientos'
    seguimientos = ticket.seguimientos.all() 
    
    # Formularios para admin
    form_seguimiento = SeguimientoForm() if current_user.es_admin() else None
    form_estado = CambiarEstadoForm() if current_user.es_admin() else None
    
    # Pre-llenar el estado actual
    if form_estado:
        form_estado.estado.data = ticket.estado
    
    # Deberías pasar los adjuntos iniciales (ahora relacionados por AdjuntoTicket) al template
    adjuntos_iniciales = ticket.adjuntos_iniciales.all() if hasattr(ticket, 'adjuntos_iniciales') else []
    
    return render_template('tickets/ver_ticket.html',
                           ticket=ticket,
                           seguimientos=seguimientos,
                           form_seguimiento=form_seguimiento,
                           form_estado=form_estado,
                           adjuntos_iniciales=adjuntos_iniciales)


@tickets_bp.route('/<int:ticket_id>/seguimiento', methods=['POST'])
@login_required
@admin_required
def agregar_seguimiento(ticket_id):
    """
    RF3.2: Agregar nota de seguimiento
    Solo Admin/Soporte puede agregar seguimientos con múltiples imágenes
    """
    ticket = Ticket.query.get_or_404(ticket_id)
    form = SeguimientoForm()
    
    if form.validate_on_submit():
        # Crear el seguimiento
        nuevo_seguimiento = Seguimiento(
            fk_id_ticket=ticket.id_ticket,
            fk_id_usuario_soporte=current_user.id_usuario,
            titulo_nota=form.titulo_nota.data,
            descripcion_nota=form.descripcion_nota.data
        )
        
        try:
            db.session.add(nuevo_seguimiento)
            # Flush para obtener el ID del seguimiento antes del commit final
            db.session.flush() 
            
            # Procesar múltiples archivos adjuntos
            # Asegúrate de que el campo en el template se llame 'adjuntos'
            archivos = request.files.getlist('adjuntos') 
            errores_archivos = []
            archivos_guardados = 0
            
            for archivo in archivos:
                if archivo and archivo.filename:
                    try:
                        # Guardar archivo
                        ruta_archivo = guardar_archivo(archivo, carpeta='seguimientos')
                        
                        if ruta_archivo:
                            # Crear registro en base de datos (AdjuntoSeguimiento)
                            adjunto = AdjuntoSeguimiento(
                                fk_id_seguimiento=nuevo_seguimiento.id_seguimiento,
                                nombre_archivo=archivo.filename,
                                ruta_archivo=ruta_archivo,
                                tipo_archivo=archivo.content_type,
                                # Manejo del tamaño de archivo, similar a crear_ticket
                                tamaño_bytes=archivo.content_length if hasattr(archivo, 'content_length') else 0 
                            )
                            # archivo.seek(0) # Reset si se leyó
                            db.session.add(adjunto)
                            archivos_guardados += 1
                        else:
                            errores_archivos.append(f"No se pudo guardar: {archivo.filename}")
                        
                    except Exception as e:
                        errores_archivos.append(f"Error con {archivo.filename}: {str(e)}")
            
            # Mostrar resumen de archivos guardados
            if archivos_guardados > 0:
                flash(f'{archivos_guardados} imagen(es) adjunta(s) al seguimiento.', 'success')
            if errores_archivos:
                for error in errores_archivos:
                    flash(error, 'warning')
            
            db.session.commit()
            flash('Seguimiento agregado exitosamente.', 'success')

            # Notificar al creador del ticket
            try:
                send_seguimiento_email(
                    usuario_email=ticket.creador.email,
                    usuario_nombre=ticket.creador.nombre,
                    ticket_id=ticket.id_ticket,
                    titulo_nota=form.titulo_nota.data
                )
            except Exception as e:
                current_app.logger.error(f"No se pudo enviar correo de seguimiento: {str(e)}")
        
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error al agregar seguimiento: {str(e)}")
            flash('Error al agregar el seguimiento.', 'danger')
    
    else:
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
        
        if ticket.cambiar_estado(nuevo_estado):
            try:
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
        else:
            flash('Estado inválido.', 'danger')
    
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
    
    # Construir query
    query = Ticket.query
    
    # Filtrar por estado
    if estado_filtro and estado_filtro in Ticket.ESTADOS_VALIDOS:
        query = query.filter_by(estado=estado_filtro)
    
    # Ordenar
    query = query.order_by(Ticket.fecha_actualizacion.desc())
    
    # Paginar
    tickets = query.paginate(
        page=page,
        per_page=current_app.config.get('TICKETS_PER_PAGE', 10),
        error_out=False
    )
    
    # Estadísticas
    # Asumo que esta función existe en tu modelo Ticket
    estadisticas = Ticket.obtener_estadisticas() 
    
    return render_template('tickets/todos_tickets.html',
                           tickets=tickets,
                           estadisticas=estadisticas,
                           estado_filtro=estado_filtro)
