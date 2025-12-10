"""
Utilidades para manejo de archivos
RF2.1, RF3.2: Carga segura de imágenes
RS2.1: Seguridad en uploads
"""
import os
import secrets
from pathlib import Path
from PIL import Image
from flask import current_app
from werkzeug.utils import secure_filename


def archivo_permitido(filename):
    """
    Verifica si el archivo tiene una extensión permitida
    
    Args:
        filename: Nombre del archivo
    
    Returns:
        bool: True si la extensión está permitida
    """
    if not filename:
        return False
    
    extensiones_permitidas = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif'})
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in extensiones_permitidas


def generar_nombre_unico(filename):
    """
    Genera un nombre de archivo único y seguro
    
    Args:
        filename: Nombre original del archivo
    
    Returns:
        str: Nombre único y seguro
    """
    # Obtener extensión
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    
    # Generar token aleatorio
    random_name = secrets.token_hex(16)
    
    return f"{random_name}.{ext}"


def guardar_archivo(file, carpeta='tickets'):
    """
    Guarda un archivo de forma segura en el sistema
    
    Args:
        file: Objeto FileStorage de Flask
        carpeta: Subcarpeta dentro de UPLOAD_FOLDER
    
    Returns:
        str: Ruta relativa del archivo guardado o None si falla
    """
    if not file or file.filename == '':
        return None
    
    # Verificar que el archivo sea permitido
    if not archivo_permitido(file.filename):
        return None
    
    try:
        # Generar nombre único
        filename = generar_nombre_unico(file.filename)
        
        # Crear ruta completa
        upload_folder = Path(current_app.config['UPLOAD_FOLDER']) / carpeta
        upload_folder.mkdir(parents=True, exist_ok=True)
        
        filepath = upload_folder / filename
        
        # Guardar el archivo
        file.save(str(filepath))
        
        # Optimizar imagen (reducir tamaño si es muy grande)
        optimizar_imagen(str(filepath))
        
        # Retornar ruta relativa para almacenar en BD
        return f"uploads/{carpeta}/{filename}"
    
    except Exception as e:
        current_app.logger.error(f"Error al guardar archivo: {str(e)}")
        return None


def optimizar_imagen(filepath, max_size=(1920, 1080)):
    """
    Optimiza una imagen reduciendo su tamaño si es muy grande
    
    Args:
        filepath: Ruta completa al archivo
        max_size: Tamaño máximo (ancho, alto)
    """
    try:
        with Image.open(filepath) as img:
            # Verificar si la imagen necesita ser redimensionada
            if img.width > max_size[0] or img.height > max_size[1]:
                # Redimensionar manteniendo la proporción
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Guardar con optimización
                img.save(filepath, optimize=True, quality=85)
    
    except Exception as e:
        current_app.logger.error(f"Error al optimizar imagen: {str(e)}")


def eliminar_archivo(ruta_relativa):
    """
    Elimina un archivo del sistema
    
    Args:
        ruta_relativa: Ruta relativa del archivo (ej: 'uploads/tickets/xxx.jpg')
    
    Returns:
        bool: True si se eliminó correctamente
    """
    if not ruta_relativa:
        return False
    
    try:
        filepath = Path(current_app.root_path) / 'static' / ruta_relativa
        
        if filepath.exists() and filepath.is_file():
            filepath.unlink()
            return True
        
        return False
    
    except Exception as e:
        current_app.logger.error(f"Error al eliminar archivo: {str(e)}")
        return False
