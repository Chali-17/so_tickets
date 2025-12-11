"""
Módulo para manejo de correos electrónicos
Utiliza Flask-Mail para enviar notificaciones por correo
"""
from flask import current_app
from flask_mail import Mail, Message
from threading import Thread

# Inicializar Mail globalmente
mail = Mail()


def send_async_email(app, msg):
    """
    Envía correos de forma asincrónica
    
    Args:
        app: Instancia de Flask
        msg: Objeto Message de Flask-Mail
    """
    with app.app_context():
        try:
            mail.send(msg)
            current_app.logger.info(
                f"Correo enviado | Remitente: {msg.sender} -> Destinatarios: {msg.recipients}"
            )
        except Exception as e:
            current_app.logger.error(f"Error al enviar correo: {str(e)}")


def send_email(subject, recipients, text_body=None, html_body=None, attachments=None):
    """
    Función auxiliar para enviar correos
    
    Args:
        subject (str): Asunto del correo
        recipients (list): Lista de destinatarios
        text_body (str): Cuerpo en texto plano
        html_body (str): Cuerpo en HTML
        attachments (list): Lista de adjuntos
    
    Returns:
        bool: True si se envió correctamente, False en caso contrario
    """
    try:
        msg = Message(
            subject=subject,
            recipients=recipients,
            body=text_body,
            html=html_body
        )
        # Log de intención de envío con remitente y destinatarios
        current_app.logger.info(
            f"Preparando envío de correo | Remitente: {msg.sender} -> Destinatarios: {recipients} | Asunto: {subject}"
        )
        
        # Agregar adjuntos si existen
        if attachments:
            for attachment in attachments:
                msg.attach(
                    attachment['filename'],
                    attachment['content_type'],
                    attachment['data']
                )
        
        # Enviar de forma asincrónica
        Thread(
            target=send_async_email,
            args=(current_app._get_current_object(), msg)
        ).start()
        
        return True
    
    except Exception as e:
        current_app.logger.error(f"Error al enviar correo: {str(e)}")
        return False


def send_ticket_created_email(usuario_email, usuario_nombre, ticket_id, titulo):
    """
    Envía correo de confirmación cuando se crea un ticket
    
    Args:
        usuario_email (str): Email del usuario
        usuario_nombre (str): Nombre del usuario
        ticket_id (int): ID del ticket
        titulo (str): Título del ticket
    """
    subject = f'✓ Ticket #{ticket_id} creado exitosamente'
    
    html_body = f"""
    <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #003366; color: white; padding: 20px; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f8f9fa; padding: 20px; border-radius: 0 0 5px 5px; }}
                .ticket-info {{ background-color: white; padding: 15px; border-left: 4px solid #FF6600; margin: 15px 0; }}
                .ticket-id {{ font-weight: bold; color: #003366; font-size: 18px; }}
                .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
                a {{ color: #003366; text-decoration: none; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>¡Bienvenido!</h2>
                </div>
                <div class="content">
                    <p>Hola <strong>{usuario_nombre}</strong>,</p>
                    <p>Tu ticket ha sido creado exitosamente en nuestro sistema de soporte.</p>
                    
                    <div class="ticket-info">
                        <p><strong>Número de Ticket:</strong> <span class="ticket-id">#{ticket_id}</span></p>
                        <p><strong>Título:</strong> {titulo}</p>
                        <p><strong>Estado:</strong> Sin Iniciar</p>
                    </div>
                    
                    <p>Nuestro equipo de soporte revisará tu solicitud pronto y te contactaremos con una actualización.</p>
                    <p>Puedes ver el estado de tu ticket en cualquier momento en nuestro portal.</p>
                    
                    <p>Saludos,<br><strong>Equipo de Soporte</strong></p>
                </div>
                <div class="footer">
                    <p>Este es un correo automático. Por favor no respondas a este mensaje.</p>
                </div>
            </div>
        </body>
    </html>
    """
    
    text_body = f"""
    Hola {usuario_nombre},
    
    Tu ticket #{ticket_id} ha sido creado exitosamente.
    Título: {titulo}
    Estado: Sin Iniciar
    
    Nuestro equipo de soporte revisará tu solicitud pronto.
    
    Equipo de Soporte
    """
    
    return send_email(subject, [usuario_email], text_body, html_body)


def send_ticket_created_admin_email(admin_emails, ticket_id, titulo, creador_nombre, creador_email):
    """
    Notifica a todos los administradores/soporte sobre un ticket nuevo creado por un cliente.
    """
    if not admin_emails:
        return False

    subject = f'📩 Nuevo ticket #{ticket_id} creado'

    html_body = f"""
    <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #003366; color: white; padding: 16px; border-radius: 6px 6px 0 0; }}
                .content {{ background-color: #f8f9fa; padding: 16px; border-radius: 0 0 6px 6px; }}
                .ticket {{ background: white; padding: 14px; border-left: 4px solid #FF6600; margin-top: 10px; }}
                .meta {{ color: #555; font-size: 14px; }}
                .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 14px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h3>Nuevo ticket creado</h3>
                </div>
                <div class="content">
                    <p>Se ha creado un nuevo ticket por parte del cliente:</p>
                    <div class="ticket">
                        <p><strong>Ticket:</strong> #{ticket_id}</p>
                        <p><strong>Título:</strong> {titulo}</p>
                        <p class="meta"><strong>Cliente:</strong> {creador_nombre} &lt;{creador_email}&gt;</p>
                    </div>
                    <p>Ingresa al panel para asignarlo o darle seguimiento.</p>
                </div>
                <div class="footer">Este es un aviso automático.</div>
            </div>
        </body>
    </html>
    """

    text_body = f"""
    Nuevo ticket creado
    Ticket: #{ticket_id}
    Título: {titulo}
    Cliente: {creador_nombre} <{creador_email}>

    Ingresa al panel para gestionarlo.
    """

    return send_email(subject, admin_emails, text_body, html_body)


def send_ticket_updated_email(usuario_email, usuario_nombre, ticket_id, nuevo_estado):
    """
    Envía correo cuando se actualiza el estado de un ticket
    
    Args:
        usuario_email (str): Email del usuario
        usuario_nombre (str): Nombre del usuario
        ticket_id (int): ID del ticket
        nuevo_estado (str): Nuevo estado del ticket
    """
    subject = f'📋 Ticket #{ticket_id} - Estado actualizado a: {nuevo_estado}'
    
    estado_color = {
        'Sin Iniciar': '#6c757d',
        'En Proceso': '#0d6efd',
        'Finalizado': '#198754',
        'Cancelado': '#dc3545'
    }.get(nuevo_estado, '#6c757d')
    
    html_body = f"""
    <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #003366; color: white; padding: 20px; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f8f9fa; padding: 20px; border-radius: 0 0 5px 5px; }}
                .status-badge {{ 
                    background-color: {estado_color};
                    color: white;
                    padding: 10px 15px;
                    border-radius: 5px;
                    display: inline-block;
                    margin: 15px 0;
                    font-weight: bold;
                }}
                .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>Actualización de Ticket</h2>
                </div>
                <div class="content">
                    <p>Hola <strong>{usuario_nombre}</strong>,</p>
                    <p>El estado de tu ticket ha sido actualizado:</p>
                    
                    <div class="status-badge">{nuevo_estado}</div>
                    
                    <p><strong>ID del Ticket:</strong> #{ticket_id}</p>
                    <p>Por favor visita nuestro portal para ver más detalles sobre tu ticket.</p>
                    
                    <p>Saludos,<br><strong>Equipo de Soporte</strong></p>
                </div>
                <div class="footer">
                    <p>Este es un correo automático. Por favor no respondas a este mensaje.</p>
                </div>
            </div>
        </body>
    </html>
    """
    
    text_body = f"""
    Hola {usuario_nombre},
    
    El estado de tu ticket #{ticket_id} ha sido actualizado a: {nuevo_estado}
    
    Visita nuestro portal para más detalles.
    
    Equipo de Soporte
    """
    
    return send_email(subject, [usuario_email], text_body, html_body)


def send_seguimiento_email(usuario_email, usuario_nombre, ticket_id, titulo_nota):
    """
    Envía correo cuando se agrega un seguimiento a un ticket
    
    Args:
        usuario_email (str): Email del usuario
        usuario_nombre (str): Nombre del usuario
        ticket_id (int): ID del ticket
        titulo_nota (str): Título del seguimiento
    """
    subject = f'💬 Nuevo comentario en Ticket #{ticket_id}'
    
    html_body = f"""
    <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #003366; color: white; padding: 20px; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f8f9fa; padding: 20px; border-radius: 0 0 5px 5px; }}
                .note {{ background-color: white; padding: 15px; border-left: 4px solid #FF6600; margin: 15px 0; }}
                .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>Nuevo Comentario</h2>
                </div>
                <div class="content">
                    <p>Hola <strong>{usuario_nombre}</strong>,</p>
                    <p>Se ha agregado un nuevo comentario a tu ticket:</p>
                    
                    <div class="note">
                        <p><strong>Ticket:</strong> #{ticket_id}</p>
                        <p><strong>Comentario:</strong> {titulo_nota}</p>
                    </div>
                    
                    <p>Visita nuestro portal para ver el comentario completo.</p>
                    
                    <p>Saludos,<br><strong>Equipo de Soporte</strong></p>
                </div>
                <div class="footer">
                    <p>Este es un correo automático. Por favor no respondas a este mensaje.</p>
                </div>
            </div>
        </body>
    </html>
    """
    
    text_body = f"""
    Hola {usuario_nombre},
    
    Se ha agregado un nuevo comentario a tu ticket #{ticket_id}:
    
    "{titulo_nota}"
    
    Visita nuestro portal para más detalles.
    
    Equipo de Soporte
    """
    
    return send_email(subject, [usuario_email], text_body, html_body)
