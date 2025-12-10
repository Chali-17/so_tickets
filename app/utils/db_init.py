"""
Utilidades de inicialización de base de datos
Creación de roles y usuarios por defecto
"""
from app import db
from app.models import Rol, Usuario


def init_database():
    """
    Inicializa la base de datos con datos predeterminados
    - Crea las tablas
    - Inserta los roles
    """
    # Crear todas las tablas
    db.create_all()
    
    # Insertar roles predeterminados
    Rol.insert_roles()
    
    print('✅ Tablas creadas')
    print('✅ Roles insertados: Cliente, Admin/Soporte')


def create_admin_user(email, password, nombre='Administrador'):
    """
    Crea un usuario con rol de Admin/Soporte
    
    Args:
        email: Email del administrador
        password: Contraseña
        nombre: Nombre completo
    
    Returns:
        Usuario creado o None si falla
    """
    # Verificar si ya existe
    if Usuario.query.filter_by(email=email).first():
        print(f'❌ El usuario {email} ya existe')
        return None
    
    # Obtener rol de Admin/Soporte
    rol_admin = Rol.query.filter_by(nombre_rol='Admin/Soporte').first()
    
    if not rol_admin:
        print('❌ No se encontró el rol Admin/Soporte. Ejecuta init_db primero.')
        return None
    
    # Crear usuario
    admin = Usuario(
        nombre=nombre,
        email=email.lower(),
        fk_id_rol=rol_admin.id_rol
    )
    admin.set_password(password)
    
    db.session.add(admin)
    db.session.commit()
    
    return admin


def create_cliente_user(email, password, nombre):
    """
    Crea un usuario con rol de Cliente
    
    Args:
        email: Email del cliente
        password: Contraseña
        nombre: Nombre completo
    
    Returns:
        Usuario creado o None si falla
    """
    # Verificar si ya existe
    if Usuario.query.filter_by(email=email).first():
        return None
    
    # Obtener rol de Cliente
    rol_cliente = Rol.query.filter_by(nombre_rol='Cliente').first()
    
    if not rol_cliente:
        return None
    
    # Crear usuario
    cliente = Usuario(
        nombre=nombre,
        email=email.lower(),
        fk_id_rol=rol_cliente.id_rol
    )
    cliente.set_password(password)
    
    db.session.add(cliente)
    db.session.commit()
    
    return cliente
