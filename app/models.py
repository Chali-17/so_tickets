"""
Modelos de Base de Datos (ORM con SQLAlchemy)
Implementación del esquema de BD siguiendo el patrón MVC
"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager


class Rol(db.Model):
    """
    Modelo de Roles - Define los tipos de usuarios
    RF1.1: Gestión de roles (Cliente, Admin/Soporte)
    """
    __tablename__ = 'roles'
    
    id_rol = db.Column(db.Integer, primary_key=True)
    nombre_rol = db.Column(db.String(50), unique=True, nullable=False)
    
    # Relación con usuarios
    usuarios = db.relationship('Usuario', backref='rol', lazy='dynamic')
    
    def __repr__(self):
        return f'<Rol {self.nombre_rol}>'
    
    @staticmethod
    def insert_roles():
        """Insertar roles predeterminados"""
        roles = ['Cliente', 'Admin/Soporte']
        for nombre in roles:
            rol = Rol.query.filter_by(nombre_rol=nombre).first()
            if rol is None:
                rol = Rol(nombre_rol=nombre)
                db.session.add(rol)
        db.session.commit()


class Usuario(UserMixin, db.Model):
    """
    Modelo de Usuarios
    RF1.1: Creación de usuarios con roles
    RF1.2: Sistema de autenticación
    """
    __tablename__ = 'usuarios'
    
    id_usuario = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    fk_id_rol = db.Column(db.Integer, db.ForeignKey('roles.id_rol'), nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    tickets = db.relationship('Ticket', foreign_keys='Ticket.fk_id_usuario',
                             backref='creador', lazy='dynamic')
    seguimientos = db.relationship('Seguimiento', backref='usuario_soporte', lazy='dynamic')
    
    def __repr__(self):
        return f'<Usuario {self.email}>'
    
    # Implementación de Flask-Login
    def get_id(self):
        """Requerido por Flask-Login"""
        return str(self.id_usuario)
    
    @property
    def is_active(self):
        """Verifica si el usuario está activo"""
        return self.activo
    
    # Gestión de contraseñas con seguridad
    def set_password(self, password):
        """
        Hashea la contraseña usando bcrypt
        RS2.1: Seguridad - Passwords hasheados
        """
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """Verifica la contraseña"""
        return check_password_hash(self.password_hash, password)
    
    # Verificación de roles
    def es_admin(self):
        """Verifica si el usuario es Admin/Soporte"""
        return self.rol.nombre_rol == 'Admin/Soporte'
    
    def es_cliente(self):
        """Verifica si el usuario es Cliente"""
        return self.rol.nombre_rol == 'Cliente'
    
    def puede_ver_ticket(self, ticket):
        """
        Verifica si el usuario puede ver un ticket específico
        RS1: Control de permisos por rol
        """
        return self.es_admin() or ticket.fk_id_usuario == self.id_usuario
    
    def puede_editar_ticket(self, ticket):
        """Verifica si el usuario puede editar un ticket"""
        return self.es_admin()


@login_manager.user_loader
def load_user(user_id):
    """
    Callback para Flask-Login
    Carga el usuario desde la base de datos
    """
    return Usuario.query.get(int(user_id))


class Ticket(db.Model):
    """
    Modelo de Tickets
    RF2.1: Creación de tickets con título, descripción e imágenes
    RF2.2: Visualización de estado
    RF2.3: Historial de tickets
    """
    __tablename__ = 'tickets'
    
    id_ticket = db.Column(db.Integer, primary_key=True)
    fk_id_usuario = db.Column(db.Integer, db.ForeignKey('usuarios.id_usuario'), nullable=False)
    titulo = db.Column(db.String(255), nullable=False)
    descripcion_inicial = db.Column(db.Text, nullable=False)
    estado = db.Column(db.String(50), nullable=False, default='Sin Iniciar', index=True)
    adjunto_inicial_url = db.Column(db.String(255), nullable=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    seguimientos = db.relationship('Seguimiento', backref='ticket',
                                   lazy='dynamic', cascade='all, delete-orphan',
                                   order_by='Seguimiento.fecha_creacion.desc()')
    adjuntos = db.relationship('AdjuntoTicket', backref='ticket',
                              lazy='dynamic', cascade='all, delete-orphan',
                              order_by='AdjuntoTicket.fecha_carga.desc()')
    
    # Estados válidos
    ESTADOS_VALIDOS = ['Sin Iniciar', 'En Proceso', 'Finalizado', 'Cancelado']
    
    def __repr__(self):
        return f'<Ticket {self.id_ticket}: {self.titulo[:30]}>'
    
    def cambiar_estado(self, nuevo_estado):
        """
        RF3.3: Cambio de estado del ticket
        Valida que el estado sea válido
        """
        if nuevo_estado in self.ESTADOS_VALIDOS:
            self.estado = nuevo_estado
            self.fecha_actualizacion = datetime.utcnow()
            return True
        return False
    
    def obtener_ultimo_seguimiento(self):
        """Obtiene el seguimiento más reciente"""
        return self.seguimientos.first()
    
    def contar_seguimientos(self):
        """Cuenta el número de seguimientos"""
        return self.seguimientos.count()
    
    @property
    def estado_color(self):
        """Retorna un color CSS basado en el estado"""
        colores = {
            'Sin Iniciar': 'secondary',
            'En Proceso': 'primary',
            'Finalizado': 'success',
            'Cancelado': 'danger'
        }
        return colores.get(self.estado, 'secondary')
    
    @staticmethod
    def obtener_por_estado(estado, usuario=None):
        """
        RF4.1: Obtener tickets filtrados por estado
        Si se proporciona usuario y no es admin, filtra por sus tickets
        """
        query = Ticket.query.filter_by(estado=estado)
        if usuario and not usuario.es_admin():
            query = query.filter_by(fk_id_usuario=usuario.id_usuario)
        return query.order_by(Ticket.fecha_actualizacion.desc()).all()
    
    @staticmethod
    def obtener_estadisticas():
        """
        RF4.1: Dashboard - Estadísticas de tickets por estado
        """
        estadisticas = {}
        for estado in Ticket.ESTADOS_VALIDOS:
            estadisticas[estado] = Ticket.query.filter_by(estado=estado).count()
        estadisticas['Total'] = Ticket.query.count()
        return estadisticas


class Seguimiento(db.Model):
    """
    Modelo de Seguimientos
    RF3.2: Notas de seguimiento con título, descripción e imágenes
    """
    __tablename__ = 'seguimientos'
    
    id_seguimiento = db.Column(db.Integer, primary_key=True)
    fk_id_ticket = db.Column(db.Integer, db.ForeignKey('tickets.id_ticket'), nullable=False)
    fk_id_usuario_soporte = db.Column(db.Integer, db.ForeignKey('usuarios.id_usuario'), nullable=False)
    titulo_nota = db.Column(db.String(255), nullable=False)
    descripcion_nota = db.Column(db.Text, nullable=False)
    adjunto_nota_url = db.Column(db.String(255), nullable=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación con adjuntos
    adjuntos = db.relationship('AdjuntoSeguimiento', backref='seguimiento',
                              lazy='dynamic', cascade='all, delete-orphan',
                              order_by='AdjuntoSeguimiento.fecha_carga.desc()')
    
    def __repr__(self):
        return f'<Seguimiento {self.id_seguimiento}: {self.titulo_nota[:30]}>'
    
    @property
    def tiempo_transcurrido(self):
        """Calcula el tiempo transcurrido desde la creación"""
        delta = datetime.utcnow() - self.fecha_creacion
        
        if delta.days > 0:
            return f'hace {delta.days} día(s)'
        elif delta.seconds >= 3600:
            horas = delta.seconds // 3600
            return f'hace {horas} hora(s)'
        elif delta.seconds >= 60:
            minutos = delta.seconds // 60
            return f'hace {minutos} minuto(s)'
        else:
            return 'hace unos segundos'


class AdjuntoTicket(db.Model):
    """
    Modelo para adjuntos múltiples de tickets
    RF2.1: Carga de múltiples imágenes en tickets
    """
    __tablename__ = 'adjuntos_tickets'
    
    id_adjunto = db.Column(db.Integer, primary_key=True)
    fk_id_ticket = db.Column(db.Integer, db.ForeignKey('tickets.id_ticket'), nullable=False)
    nombre_archivo = db.Column(db.String(255), nullable=False)
    ruta_archivo = db.Column(db.String(255), nullable=False)
    tipo_archivo = db.Column(db.String(50), nullable=False)  # image/png, image/jpeg, etc
    tamaño_bytes = db.Column(db.Integer, nullable=False)
    fecha_carga = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<AdjuntoTicket {self.id_adjunto}: {self.nombre_archivo}>'
    
    @property
    def tamaño_legible(self):
        """Convierte bytes a formato legible"""
        for unidad in ['B', 'KB', 'MB']:
            if self.tamaño_bytes < 1024:
                return f'{self.tamaño_bytes:.1f}{unidad}'
            self.tamaño_bytes /= 1024
        return f'{self.tamaño_bytes:.1f}GB'


class AdjuntoSeguimiento(db.Model):
    """
    Modelo para adjuntos múltiples de seguimientos
    RF3.2: Carga de múltiples imágenes en seguimientos
    """
    __tablename__ = 'adjuntos_seguimientos'
    
    id_adjunto = db.Column(db.Integer, primary_key=True)
    fk_id_seguimiento = db.Column(db.Integer, db.ForeignKey('seguimientos.id_seguimiento'), nullable=False)
    nombre_archivo = db.Column(db.String(255), nullable=False)
    ruta_archivo = db.Column(db.String(255), nullable=False)
    tipo_archivo = db.Column(db.String(50), nullable=False)
    tamaño_bytes = db.Column(db.Integer, nullable=False)
    fecha_carga = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<AdjuntoSeguimiento {self.id_adjunto}: {self.nombre_archivo}>'
    
    @property
    def tamaño_legible(self):
        """Convierte bytes a formato legible"""
        for unidad in ['B', 'KB', 'MB']:
            if self.tamaño_bytes < 1024:
                return f'{self.tamaño_bytes:.1f}{unidad}'
            self.tamaño_bytes /= 1024
        return f'{self.tamaño_bytes:.1f}GB'
