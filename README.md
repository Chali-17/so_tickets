# Sistema de Gestión de Tickets

Sistema profesional de gestión de tickets desarrollado con Python, Flask, PostgreSQL siguiendo la arquitectura MVC.

## 🚀 Características

- ✅ **Autenticación segura** con bcrypt y Flask-Login
- ✅ **Control de acceso basado en roles** (Cliente / Admin-Soporte)
- ✅ **Gestión completa de tickets** con seguimientos
- ✅ **Carga de imágenes** con validación y optimización
- ✅ **Dashboard administrativo** con estadísticas en tiempo real
- ✅ **Arquitectura MVC** profesional y escalable
- ✅ **Protección CSRF** y validación de formularios
- ✅ **Base de datos PostgreSQL** con SQLAlchemy ORM
- ✅ **Interfaz responsive** con Bootstrap 5

## 📋 Requisitos

- Python 3.8+
- PostgreSQL 12+
- pip (gestor de paquetes de Python)

## 🔧 Instalación

### 1. Clonar el repositorio
```powershell
cd c:\GIT\SO.TICKETS
```

### 2. Crear entorno virtual
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias
```powershell
pip install -r requirements.txt
```

### 4. Configurar base de datos PostgreSQL

Crear la base de datos en PostgreSQL:
```sql
CREATE DATABASE tickets_db;
CREATE USER tickets_user WITH PASSWORD 'tu_password_seguro';
GRANT ALL PRIVILEGES ON DATABASE tickets_db TO tickets_user;
```

### 5. Configurar variables de entorno

Copiar el archivo de ejemplo y configurar:
```powershell
copy .env.example .env
```

Editar `.env` con tus configuraciones:
```
SECRET_KEY=tu_clave_secreta_super_segura_cambiar_en_produccion
DATABASE_URL=postgresql://tickets_user:tu_password_seguro@localhost:5432/tickets_db
```

### 6. Inicializar la base de datos
```powershell
flask init-db
```

### 7. Crear usuario administrador
```powershell
flask create-admin
```
Ingresa los datos del administrador cuando se soliciten.

### 8. Ejecutar el servidor
```powershell
python run.py
```

La aplicación estará disponible en: `http://localhost:5000`

## 👥 Roles y Permisos

### Cliente
- ✅ Crear tickets con título, descripción e imágenes
- ✅ Ver sus propios tickets
- ✅ Consultar historial de tickets
- ✅ Ver seguimientos de soporte

### Admin/Soporte
- ✅ Ver todos los tickets del sistema
- ✅ Agregar notas de seguimiento
- ✅ Cambiar estado de tickets
- ✅ Dashboard con estadísticas
- ✅ Gestión de usuarios
- ✅ Crear usuarios con roles
- ✅ Generar reportes

## 📁 Estructura del Proyecto

```
SO.TICKETS/
├── app/
│   ├── __init__.py              # Factory de la aplicación
│   ├── models.py                # Modelos de BD (ORM)
│   ├── forms.py                 # Formularios WTForms
│   ├── controllers/             # Controladores (Rutas)
│   │   ├── __init__.py
│   │   ├── auth.py             # Autenticación
│   │   ├── main.py             # Rutas principales
│   │   ├── tickets.py          # Gestión de tickets
│   │   ├── admin.py            # Panel administrativo
│   │   └── errors.py           # Manejo de errores
│   ├── templates/              # Vistas (HTML)
│   │   ├── base.html
│   │   ├── auth/
│   │   ├── tickets/
│   │   ├── admin/
│   │   ├── main/
│   │   └── errors/
│   ├── static/                 # Archivos estáticos
│   │   ├── css/
│   │   └── uploads/
│   └── utils/                  # Utilidades
│       ├── decorators.py       # Decoradores de seguridad
│       ├── file_handler.py     # Manejo de archivos
│       ├── filters.py          # Filtros Jinja2
│       └── db_init.py          # Inicialización de BD
├── config.py                   # Configuración
├── run.py                      # Punto de entrada
├── requirements.txt            # Dependencias
└── .env                        # Variables de entorno
```

## 🔒 Seguridad

- ✅ Passwords hasheados con bcrypt
- ✅ Protección CSRF en formularios
- ✅ Validación de entrada de datos
- ✅ Control de acceso basado en roles
- ✅ Sesiones seguras con cookies HTTPOnly
- ✅ Validación de tipos de archivo
- ✅ Protección contra SQL Injection (ORM)
- ✅ Límite de tamaño de archivos

## 🗄️ Base de Datos

El sistema utiliza 4 tablas principales:

1. **roles** - Tipos de usuarios (Cliente, Admin/Soporte)
2. **usuarios** - Información de usuarios y autenticación
3. **tickets** - Tickets de soporte con estado
4. **seguimientos** - Notas de seguimiento de soporte

## 📊 Estados de Tickets

- 🔘 **Sin Iniciar** - Ticket recién creado
- 🔵 **En Proceso** - Siendo atendido por soporte
- ✅ **Finalizado** - Ticket resuelto
- ❌ **Cancelado** - Ticket cancelado

## 🛠️ Comandos Útiles

```powershell
# Activar entorno virtual
.\venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r requirements.txt

# Inicializar base de datos
flask init-db

# Crear usuario administrador
flask create-admin

# Ejecutar servidor de desarrollo
python run.py

# Ejecutar en modo producción
$env:FLASK_ENV="production"; python run.py
```

## 📝 Notas de Desarrollo

- El sistema usa arquitectura **MVC** para separación de responsabilidades
- **Flask-Login** maneja las sesiones de usuario
- **Flask-WTF** proporciona formularios seguros con validación
- **SQLAlchemy** como ORM para interactuar con PostgreSQL
- **Bootstrap 5** para interfaz responsive
- **Flask-Migrate** para migraciones de base de datos

## 🐛 Solución de Problemas

### Error de conexión a PostgreSQL
Verificar que PostgreSQL esté ejecutándose y las credenciales en `.env` sean correctas.

### Error "Module not found"
Asegurarse de que el entorno virtual esté activado y las dependencias instaladas.

### Problemas con carga de archivos
Verificar que la carpeta `app/static/uploads/` exista y tenga permisos de escritura.

## 📄 Licencia

Sistema desarrollado profesionalmente para gestión de tickets de soporte.

## 👨‍💻 Autor

Sistema de Tickets - Desarrollo Profesional 2024
