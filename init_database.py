"""
Script para inicializar la base de datos manualmente
"""
from app import create_app, db
from app.models import Rol, Usuario, Ticket, Seguimiento

# Crear la aplicación
app = create_app('development')

with app.app_context():
    # Eliminar todas las tablas (si existen)
    print('🗑️  Eliminando tablas antiguas...')
    db.drop_all()
    
    # Crear todas las tablas
    print('📦 Creando tablas...')
    db.create_all()
    
    # Insertar roles
    print('👥 Insertando roles...')
    Rol.insert_roles()
    
    print('✅ Base de datos inicializada correctamente!')
    print('\nAhora ejecuta: python run.py create-admin')
