"""
Formularios con WTForms
RS2.1: Validación y protección CSRF
"""
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, TextAreaField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from app.models import Usuario


class LoginForm(FlaskForm):
    """
    Formulario de inicio de sesión
    RF1.2: Login de usuarios
    """
    email = StringField('Email', validators=[
        DataRequired(message='El email es requerido'),
        Email(message='Ingresa un email válido')
    ])
    password = PasswordField('Contraseña', validators=[
        DataRequired(message='La contraseña es requerida')
    ])
    remember_me = BooleanField('Recordarme')
    submit = SubmitField('Iniciar Sesión')


class RegistroForm(FlaskForm):
    """
    Formulario de registro de usuarios
    RF1.1: Creación de usuarios
    """
    nombre = StringField('Nombre Completo', validators=[
        DataRequired(message='El nombre es requerido'),
        Length(min=3, max=100, message='El nombre debe tener entre 3 y 100 caracteres')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='El email es requerido'),
        Email(message='Ingresa un email válido')
    ])
    password = PasswordField('Contraseña', validators=[
        DataRequired(message='La contraseña es requerida'),
        Length(min=6, message='La contraseña debe tener al menos 6 caracteres')
    ])
    password2 = PasswordField('Confirmar Contraseña', validators=[
        DataRequired(message='Confirma tu contraseña'),
        EqualTo('password', message='Las contraseñas deben coincidir')
    ])
    submit = SubmitField('Registrarse')
    
    def validate_email(self, email):
        """Validación personalizada: email único"""
        usuario = Usuario.query.filter_by(email=email.data.lower()).first()
        if usuario:
            raise ValidationError('Este email ya está registrado. Por favor usa otro.')


class CrearUsuarioForm(FlaskForm):
    """
    Formulario para que Admin cree usuarios
    RF1.1: Creación de usuarios con roles
    """
    nombre = StringField('Nombre Completo', validators=[
        DataRequired(message='El nombre es requerido'),
        Length(min=3, max=100, message='El nombre debe tener entre 3 y 100 caracteres')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='El email es requerido'),
        Email(message='Ingresa un email válido')
    ])
    password = PasswordField('Contraseña', validators=[
        DataRequired(message='La contraseña es requerida'),
        Length(min=6, message='La contraseña debe tener al menos 6 caracteres')
    ])
    rol = SelectField('Rol', coerce=int, validators=[
        DataRequired(message='Selecciona un rol')
    ])
    submit = SubmitField('Crear Usuario')
    
    def validate_email(self, email):
        """Validación personalizada: email único"""
        usuario = Usuario.query.filter_by(email=email.data.lower()).first()
        if usuario:
            raise ValidationError('Este email ya está registrado.')


class TicketForm(FlaskForm):
    """
    Formulario para crear tickets
    RF2.1: Creación de tickets con título, descripción e imágenes múltiples
    """
    titulo = StringField('Título del Inconveniente', validators=[
        DataRequired(message='El título es requerido'),
        Length(min=5, max=255, message='El título debe tener entre 5 y 255 caracteres')
    ])
    descripcion = TextAreaField('Descripción Detallada', validators=[
        DataRequired(message='La descripción es requerida'),
        Length(min=10, message='La descripción debe tener al menos 10 caracteres')
    ], render_kw={'rows': 5})
    adjuntos = FileField('Adjuntar Imágenes (Opcional - Múltiples)', 
                         render_kw={'multiple': True},
                         validators=[
        FileAllowed(['png', 'jpg', 'jpeg', 'gif'], 'Solo se permiten imágenes (PNG, JPG, JPEG, GIF)')
    ])
    submit = SubmitField('Crear Ticket')


class SeguimientoForm(FlaskForm):
    """
    Formulario para crear seguimientos
    RF3.2: Notas de seguimiento con título, descripción e imágenes múltiples
    """
    titulo_nota = StringField('Título de la Nota', validators=[
        DataRequired(message='El título es requerido'),
        Length(min=5, max=255, message='El título debe tener entre 5 y 255 caracteres')
    ])
    descripcion_nota = TextAreaField('Descripción del Seguimiento', validators=[
        DataRequired(message='La descripción es requerida'),
        Length(min=10, message='La descripción debe tener al menos 10 caracteres')
    ], render_kw={'rows': 4})
    adjuntos = FileField('Adjuntar Imágenes (Opcional - Múltiples)', 
                         render_kw={'multiple': True},
                         validators=[
        FileAllowed(['png', 'jpg', 'jpeg', 'gif'], 'Solo se permiten imágenes (PNG, JPG, JPEG, GIF)')
    ])
    submit = SubmitField('Agregar Seguimiento')


class CambiarEstadoForm(FlaskForm):
    """
    Formulario para cambiar el estado de un ticket
    RF3.3: Actualización de estado
    """
    estado = SelectField('Nuevo Estado', choices=[
        ('Sin Iniciar', 'Sin Iniciar'),
        ('En Proceso', 'En Proceso'),
        ('Finalizado', 'Finalizado'),
        ('Cancelado', 'Cancelado')
    ], validators=[DataRequired()])
    submit = SubmitField('Cambiar Estado')
