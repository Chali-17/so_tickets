"""
Filtros personalizados para Jinja2 templates
Utilidades de formateo para las vistas
"""
from datetime import datetime
import pytz


def register_filters(app):
    """
    Registra los filtros personalizados en la aplicación Flask
    
    Args:
        app: Instancia de Flask
    """
    
    @app.template_filter('datetime')
    def format_datetime(value, format='%d/%m/%Y %H:%M'):
        """
        Formatea un datetime
        
        Usage en template:
            {{ ticket.fecha_creacion|datetime }}
            {{ ticket.fecha_creacion|datetime('%d de %B, %Y') }}
        """
        if value is None:
            return ''
        
        if isinstance(value, str):
            return value
        
        return value.strftime(format)
    
    @app.template_filter('fecha_relativa')
    def fecha_relativa(value):
        """
        Convierte una fecha a formato relativo (hace X tiempo)
        
        Usage:
            {{ ticket.fecha_creacion|fecha_relativa }}
        """
        if value is None:
            return ''
        
        ahora = datetime.utcnow()
        delta = ahora - value
        
        if delta.days > 365:
            años = delta.days // 365
            return f'hace {años} año(s)'
        elif delta.days > 30:
            meses = delta.days // 30
            return f'hace {meses} mes(es)'
        elif delta.days > 0:
            return f'hace {delta.days} día(s)'
        elif delta.seconds >= 3600:
            horas = delta.seconds // 3600
            return f'hace {horas} hora(s)'
        elif delta.seconds >= 60:
            minutos = delta.seconds // 60
            return f'hace {minutos} minuto(s)'
        else:
            return 'hace unos segundos'
    
    @app.template_filter('truncar')
    def truncar(texto, longitud=50, sufijo='...'):
        """
        Trunca un texto a una longitud específica
        
        Usage:
            {{ ticket.descripcion|truncar(100) }}
        """
        if not texto:
            return ''
        
        if len(texto) <= longitud:
            return texto
        
        return texto[:longitud].rsplit(' ', 1)[0] + sufijo
    
    @app.template_filter('estado_badge')
    def estado_badge(estado):
        """
        Retorna la clase CSS de Bootstrap para el badge según el estado
        
        Usage:
            <span class="badge bg-{{ ticket.estado|estado_badge }}">{{ ticket.estado }}</span>
        """
        badges = {
            'Sin Iniciar': 'secondary',
            'En Proceso': 'primary',
            'Finalizado': 'success',
            'Cancelado': 'danger'
        }
        return badges.get(estado, 'secondary')
    
    @app.template_filter('iniciales')
    def obtener_iniciales(nombre):
        """
        Obtiene las iniciales de un nombre
        
        Usage:
            {{ usuario.nombre|iniciales }}
        """
        if not nombre:
            return '??'
        
        palabras = nombre.split()
        if len(palabras) >= 2:
            return f"{palabras[0][0]}{palabras[1][0]}".upper()
        else:
            return palabras[0][:2].upper()
