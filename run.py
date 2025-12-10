"""
Punto de entrada de la aplicación
Ejecuta el servidor Flask
"""
import os
from app import create_app, db
from app.models import Usuario, Rol, Ticket, Seguimiento

# Crear instancia de la aplicación
app = create_app(os.getenv('FLASK_ENV') or 'default')


@app.shell_context_processor
def make_shell_context():
    """
    Hace que las entidades estén disponibles automáticamente en el shell de Flask
    """
    return {
        'db': db,
        'Usuario': Usuario,
        'Rol': Rol,
        'Ticket': Ticket,
        'Seguimiento': Seguimiento
    }


@app.cli.command()
def init_db():
    """Inicializa la base de datos con datos predeterminados"""
    from app.utils.db_init import init_database
    init_database()
    print('✅ Base de datos inicializada correctamente')


@app.cli.command()
def create_admin():
    """Crea un usuario administrador"""
    from app.utils.db_init import create_admin_user
    email = input('Email del administrador: ')
    password = input('Password: ')
    nombre = input('Nombre completo: ')
    
    user = create_admin_user(email, password, nombre)
    if user:
        print(f'✅ Usuario administrador creado: {user.email}')
    else:
        print('❌ Error al crear usuario administrador')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
