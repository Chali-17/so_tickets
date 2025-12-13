"""
Utilidades para manejo de archivos
RF2.1, RF3.2: Carga segura de archivos (imágenes, PDF, videos)
RS2.1: Seguridad en uploads
"""
import os
import secrets
from pathlib import Path
from flask import current_app
from werkzeug.utils import secure_filename


def archivo_permitido(filename):
    """
    Verifica si el archivo tiene una extensión permitida
    Usa la configuración de ALLOWED_EXTENSIONS de Flask
    """
    if not filename or '.' not in filename:
        return False

    extension = filename.rsplit('.', 1)[1].lower()
    
    # Obtener extensiones permitidas desde la configuración de Flask
    allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', 
                                                {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'mp4', 'webm', 'mov', 'avi'})
    
    return extension in allowed_extensions


def generar_nombre_unico(filename):
    """
    Genera un nombre de archivo único y seguro
    """
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    random_name = secrets.token_hex(16)
    return f"{random_name}.{ext}" if ext else random_name


def guardar_archivo(file, prefix='ticket', ticket_id=None, seguimiento_id=None):
    """
    Guarda un archivo de forma segura en el sistema
    Retorna (nombre_archivo, ruta_completa)
    
    Args:
        file: Archivo de Flask
        prefix: 'ticket' o 'seguimiento'
        ticket_id: ID del ticket (opcional)
        seguimiento_id: ID del seguimiento (opcional)
    """
    if not file or not file.filename:
        return None, None

    filename_original = secure_filename(file.filename)

    if not archivo_permitido(filename_original):
        return None, None

    try:
        # Generar timestamp único
        import time
        timestamp = int(time.time())
        
        # Construir nombre del archivo
        safe_name = secure_filename(filename_original)
        
        if prefix == 'ticket' and ticket_id:
            filename = f"ticket_{ticket_id}_{timestamp}_{safe_name}"
        elif prefix == 'seguimiento' and seguimiento_id:
            filename = f"seguimiento_{seguimiento_id}_{timestamp}_{safe_name}"
        else:
            filename = f"{timestamp}_{safe_name}"

        # Ruta de uploads (directamente en static/uploads/)
        upload_folder = current_app.config['UPLOAD_FOLDER']
        if not upload_folder:
            # Fallback si no hay configuración
            upload_folder = os.path.join(current_app.root_path, 'static', 'uploads')
        
        # Crear carpeta si no existe
        os.makedirs(upload_folder, exist_ok=True)

        # Ruta completa del archivo
        filepath = os.path.join(upload_folder, filename)

        # Guardar archivo
        file.save(filepath)
        
        # Devolver solo el nombre del archivo (no la ruta completa)
        # La plantilla construirá la URL como /static/uploads/filename
        return filename, filename

    except Exception as e:
        current_app.logger.error(f"Error al guardar archivo: {str(e)}")
        return None, None


def eliminar_archivo(filename):
    """
    Elimina un archivo del sistema
    """
    if not filename:
        return False

    try:
        upload_folder = current_app.config['UPLOAD_FOLDER']
        if not upload_folder:
            upload_folder = os.path.join(current_app.root_path, 'static', 'uploads')
        
        filepath = os.path.join(upload_folder, filename)
        
        if os.path.exists(filepath) and os.path.isfile(filepath):
            os.remove(filepath)
            return True
        return False

    except Exception as e:
        current_app.logger.error(f"Error al eliminar archivo {filename}: {str(e)}")
        return False


def get_file_url(filename):
    """
    Genera la URL pública para un archivo guardado
    """
    if not filename:
        return None
    
    # Asume que los archivos están en /static/uploads/
    return f"/static/uploads/{filename}"