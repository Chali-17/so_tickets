# 📚 GUÍA COMPLETA - SISTEMA DE GESTIÓN DE TICKETS

## 📋 Tabla de Contenidos
1. [Introducción](#introducción)
2. [Estructura del Proyecto](#estructura-del-proyecto)
3. [Configuración Inicial](#configuración-inicial)
4. [Ejecución del Proyecto](#ejecución-del-proyecto)
5. [Funcionalidades Implementadas](#funcionalidades-implementadas)
6. [Mejoras Pendientes](#mejoras-pendientes)
7. [Guía de Desarrollo](#guía-de-desarrollo)
8. [Solución de Problemas](#solución-de-problemas)

---

## 🎯 Introducción

Este es un **Sistema Profesional de Gestión de Tickets** desarrollado con:
- **Backend**: Python + Flask
- **Base de Datos**: PostgreSQL
- **Frontend**: HTML5 + Bootstrap 5
- **Arquitectura**: Patrón MVC

### Características Principales
✅ Autenticación segura con bcrypt
✅ Control de acceso por roles (Cliente / Admin-Soporte)
✅ Gestión completa de tickets
✅ Sistema de seguimientos
✅ Dashboard administrativo
✅ Carga de imágenes
✅ Reportes y estadísticas

---

## 📁 Estructura del Proyecto

```
SO.TICKETS/
├── app/
│   ├── __init__.py              # Factory de la aplicación Flask
│   ├── models.py                # Modelos ORM (Usuarios, Roles, Tickets, Seguimientos)
│   ├── forms.py                 # Formularios WTForms con validación
│   │
│   ├── controllers/             # Controladores (Rutas/Vistas)
│   │   ├── __init__.py
│   │   ├── auth.py              # Login, Registro, Logout
│   │   ├── main.py              # Página de inicio
│   │   ├── tickets.py           # Gestión de tickets
│   │   ├── admin.py             # Panel administrativo
│   │   └── errors.py            # Manejo de errores HTTP
│   │
│   ├── templates/               # Vistas HTML (Jinja2)
│   │   ├── base.html            # Plantilla base
│   │   ├── auth/                # Formularios de autenticación
│   │   │   ├── login.html
│   │   │   └── registro.html
│   │   ├── tickets/             # Vistas de tickets
│   │   │   ├── crear_ticket.html
│   │   │   ├── mis_tickets.html
│   │   │   ├── todos_tickets.html
│   │   │   └── ver_ticket.html
│   │   ├── admin/               # Vistas administrativas
│   │   │   ├── dashboard.html
│   │   │   ├── usuarios.html
│   │   │   ├── crear_usuario.html
│   │   │   └── reportes.html
│   │   ├── main/
│   │   │   └── index.html
│   │   └── errors/              # Páginas de error
│   │       ├── 403.html
│   │       ├── 404.html
│   │       ├── 500.html
│   │       └── 413.html
│   │
│   ├── static/                  # Archivos estáticos
│   │   ├── css/
│   │   │   └── style.css        # Estilos personalizados
│   │   └── uploads/             # Imágenes subidas por usuarios
│   │
│   └── utils/                   # Utilidades
│       ├── __init__.py
│       ├── decorators.py        # Decoradores de seguridad (@admin_required)
│       ├── file_handler.py      # Manejo de archivos/imágenes
│       ├── filters.py           # Filtros Jinja2 personalizados
│       └── db_init.py           # Inicialización de base de datos
│
├── config.py                    # Configuración (desarrollo/producción)
├── run.py                       # Punto de entrada de la aplicación
├── init_database.py             # Script para inicializar BD
├── requirements.txt             # Dependencias de Python
├── .env                         # Variables de entorno (NO VERSIONAR)
├── .env.example                 # Ejemplo de .env
├── .gitignore                   # Archivos a ignorar en git
├── database_schema.sql          # SQL para crear tablas manualmente
└── README.md                    # Este archivo
```

---

## ⚙️ Configuración Inicial

### Requisitos Previos
- **Python 3.11+** (preferiblemente 3.11 o 3.12, NO 3.13)
- **PostgreSQL 12+**
- **pip** (gestor de paquetes Python)
- **Git** (opcional)

### Paso 1: Clonar/Descargar el Proyecto

```powershell
# Si tienes git
git clone <url-del-repositorio>
cd SO.TICKETS

# O simplemente abre la carpeta del proyecto
cd c:\ruta\del\proyecto\SO.TICKETS
```

### Paso 2: Crear Base de Datos en PostgreSQL

Abre **pgAdmin** o **psql** y ejecuta:

```sql
-- Crear la base de datos
CREATE DATABASE tickets_db2;

-- Verificar que se creó
\l  -- En psql
```

**O desde la terminal:**

```powershell
psql -U asm -h localhost
# Ingresa la contraseña: 1234
CREATE DATABASE tickets_db2;
\q
```

### Paso 3: Crear Entorno Virtual

```powershell
# En la carpeta del proyecto
python -m venv venv

# Activar entorno virtual
.\venv\Scripts\Activate.ps1

# Si te da error, ejecuta esto primero:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Paso 4: Instalar Dependencias

```powershell
# Asegúrate de estar en el entorno virtual (debe mostrar "(venv)" en la terminal)
pip install -r requirements.txt

# Si da error con Pillow, instala solo lo esencial:
pip install Flask Flask-SQLAlchemy Flask-Login Flask-WTF Flask-Migrate psycopg2-binary SQLAlchemy Werkzeug email-validator python-dotenv bcrypt WTForms pytz click
```

### Paso 5: Configurar Variables de Entorno

```powershell
# Copiar archivo de ejemplo
copy .env.example .env
```

Editar `.env` y verificar que esté correcto:

```
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=mi_clave_secreta_super_segura_2024_tickets
DATABASE_URL=postgresql://asm:1234@localhost:5432/tickets_db2
UPLOAD_FOLDER=app/static/uploads
MAX_CONTENT_LENGTH=16777216
ALLOWED_EXTENSIONS=png,jpg,jpeg,gif
SESSION_COOKIE_SECURE=False
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax
```

⚠️ **Importante**: 
- En desarrollo: `SESSION_COOKIE_SECURE=False`
- En producción: `SESSION_COOKIE_SECURE=True`

### Paso 6: Inicializar Base de Datos

```powershell
# Crear todas las tablas automáticamente
python init_database.py

# Debe mostrar:
# 🗑️  Eliminando tablas antiguas...
# 📦 Creando tablas...
# 👥 Insertando roles...
# ✅ Base de datos inicializada correctamente!
```

### Paso 7: Crear Usuario Administrador

```powershell
python run.py create-admin

# Te pedirá:
# Email del administrador: admin@tickets.com
# Password: admin123
# Nombre completo: Administrador
```

---

## 🚀 Ejecución del Proyecto

### Iniciar el Servidor

```powershell
# Asegúrate de estar en el entorno virtual
.\venv\Scripts\Activate.ps1

# Ejecutar el servidor
python run.py

# Debe mostrar algo como:
# * Serving Flask app 'run'
# * Debug mode: off
# * Running on http://127.0.0.1:5000
```

### Acceder a la Aplicación

Abre tu navegador y ve a:
```
http://localhost:5000
```

**Credenciales de Administrador:**
- Email: `admin@tickets.com`
- Password: `admin123`

---

## ✨ Funcionalidades Implementadas

### 1️⃣ AUTENTICACIÓN Y SEGURIDAD

**Formularios:**
- ✅ Login
- ✅ Registro (solo para clientes)
- ✅ Logout

**Seguridad:**
- ✅ Passwords hasheados con bcrypt
- ✅ Protección CSRF en formularios
- ✅ Control de acceso por roles
- ✅ Sesiones seguras (HTTPOnly cookies)

### 2️⃣ GESTIÓN DE USUARIOS (Admin)

**Funcionalidades:**
- ✅ Ver lista de todos los usuarios
- ✅ Crear usuarios con roles asignados
- ✅ Activar/Desactivar usuarios
- ✅ Paginación

**Roles:**
- Cliente: Puede crear tickets y ver los suyos
- Admin/Soporte: Acceso total al sistema

### 3️⃣ GESTIÓN DE TICKETS (Cliente)

**Crear Ticket:**
- Título (5-255 caracteres)
- Descripción (mínimo 10 caracteres)
- Adjuntar imagen (PNG, JPG, GIF - máx 16MB)

**Ver Tickets:**
- Mis Tickets: Ver solo tus tickets
- Filtrar por estado (Sin Iniciar, En Proceso, Finalizado, Cancelado)
- Historial completo
- Paginación

### 4️⃣ GESTIÓN DE TICKETS (Admin/Soporte)

**Funcionalidades:**
- ✅ Ver TODOS los tickets del sistema
- ✅ Agregar notas de seguimiento
- ✅ Cambiar estado de tickets
- ✅ Filtrar por estado
- ✅ Ver historial de seguimientos

**Estados de Tickets:**
- 🔘 Sin Iniciar (nuevo ticket)
- 🔵 En Proceso (siendo atendido)
- ✅ Finalizado (resuelto)
- ❌ Cancelado (descartado)

### 5️⃣ DASHBOARD ADMINISTRATIVO

**Estadísticas:**
- Total de tickets
- Tickets por estado
- Total de usuarios (clientes y admins)
- Tickets recientes
- Top usuarios con más tickets

**Accesos Rápidos:**
- Ver todos los tickets
- Gestionar usuarios
- Crear nuevo usuario
- Ver reportes

### 6️⃣ REPORTES

**Datos Disponibles:**
- Estadísticas generales
- Tickets por mes (últimos 6 meses)
- Top 10 usuarios con más tickets

---

## 🔧 Mejoras Pendientes

### 🟡 PRIORIDAD ALTA

#### 1. Mejorar Carga de Imágenes
- [ ] Validación más estricta de tipos de archivo
- [ ] Límite de tamaño más flexible
- [ ] Visualización en miniatura en listados
- [ ] Galería de imágenes en seguimientos
- [ ] Opción de descargar adjuntos

#### 2. Notificaciones por Email
- [ ] Email al crear ticket
- [ ] Email al agregar seguimiento
- [ ] Email al cambiar estado
- [ ] Template de emails profesionales
- [ ] Configuración SMTP en .env

#### 3. Búsqueda y Filtros Avanzados
- [ ] Búsqueda de tickets por título/descripción
- [ ] Filtrar por fecha de creación
- [ ] Filtrar por usuario
- [ ] Búsqueda en tiempo real
- [ ] Filtros combinados

#### 4. Mejoras en Tickets
- [ ] Asignar ticket a un admin específico
- [ ] Prioridad de tickets (Alta/Media/Baja)
- [ ] Categorías/Etiquetas de tickets
- [ ] Tiempo estimado de resolución
- [ ] SLA (Service Level Agreement)

### 🟠 PRIORIDAD MEDIA

#### 5. Mejoras de Interfaz
- [ ] Tema oscuro
- [ ] Interfaz más moderna
- [ ] Gráficos interactivos en dashboard
- [ ] Mobile app responsivo mejorado
- [ ] Animaciones y transiciones

#### 6. Exportación de Datos
- [ ] Exportar tickets a PDF
- [ ] Exportar reportes a Excel
- [ ] Generar reportes automáticos
- [ ] Programación de reportes

#### 7. Auditoría y Seguridad
- [ ] Log de cambios en tickets
- [ ] Historial de modificaciones de usuarios
- [ ] Auditoría de accesos
- [ ] Backup automático de BD
- [ ] 2FA (autenticación de dos factores)

### 🟢 PRIORIDAD BAJA

#### 8. Características Adicionales
- [ ] Comentarios en tickets
- [ ] @menciones entre usuarios
- [ ] Notificaciones en tiempo real
- [ ] Chat integrado
- [ ] Calificación de soporte (ratings)
- [ ] Base de conocimiento (KB)
- [ ] Preguntas frecuentes

#### 9. Integración de Terceros
- [ ] Integración con Slack
- [ ] Integración con Teams
- [ ] Webhooks personalizados
- [ ] API REST para terceros
- [ ] Integración con sistemas de tickets externos

#### 10. Performance y Escalabilidad
- [ ] Caché de consultas (Redis)
- [ ] Paginación mejorada
- [ ] Índices de BD optimizados
- [ ] CDN para imágenes
- [ ] Compresión de respuestas

---

## 👨‍💻 Guía de Desarrollo

### Añadir una Nueva Funcionalidad

#### 1. Crear el Modelo (en `app/models.py`)

```python
class MiNuevoModelo(db.Model):
    __tablename__ = 'mi_tabla'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    # ... más campos
```

#### 2. Crear el Formulario (en `app/forms.py`)

```python
class MiFormulario(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired()])
    submit = SubmitField('Enviar')
```

#### 3. Crear la Ruta (en `app/controllers/`)

```python
@mi_bp.route('/nueva-ruta', methods=['GET', 'POST'])
@login_required
def mi_funcion():
    form = MiFormulario()
    if form.validate_on_submit():
        # Lógica aquí
        pass
    return render_template('mi_template.html', form=form)
```

#### 4. Crear la Vista (en `app/templates/`)

```html
{% extends "base.html" %}
{% block content %}
    <!-- Tu HTML aquí -->
{% endblock %}
```

#### 5. Registrar el Blueprint (en `app/__init__.py`)

```python
from app.controllers import mi_bp
app.register_blueprint(mi_bp)
```

### Estructura de una Ruta Segura

```python
from flask import Blueprint, render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app.utils import admin_required  # Para rutas solo admin

mi_bp = Blueprint('mi_modulo', __name__, url_prefix='/mi-ruta')

@mi_bp.route('/admin-only')
@login_required
@admin_required  # Solo admins
def ruta_solo_admin():
    return "Solo admin puede verlo"

@mi_bp.route('/usuario')
@login_required  # Requiere estar logueado
def ruta_usuario():
    if current_user.es_admin():
        # Lógica para admin
    else:
        # Lógica para cliente
```

### Comandos Útiles de Flask

```powershell
# Ver todas las rutas
python run.py routes

# Crear migración de BD
flask db init
flask db migrate -m "Descripción del cambio"
flask db upgrade

# Abrir shell interactivo
python run.py shell
# Dentro del shell:
# >>> from app.models import Usuario
# >>> usuarios = Usuario.query.all()
```

### Debug Mode

Para desarrollo con auto-recarga:

```powershell
$env:FLASK_ENV = "development"
$env:FLASK_DEBUG = "1"
python run.py
```

---

## 🐛 Solución de Problemas

### Error: "ModuleNotFoundError: No module named 'flask'"

**Solución:**
```powershell
# Verificar que el entorno virtual esté activado
.\venv\Scripts\Activate.ps1

# Reinstalar dependencias
pip install -r requirements.txt
```

### Error: "could not connect to server: Connection refused"

**Solución:**
```powershell
# Verificar que PostgreSQL esté corriendo
# En Windows: Services > PostgreSQL Server
# En terminal, probar conexión:
psql -U asm -h localhost

# Si no funciona, revisar .env:
# DATABASE_URL debe ser: postgresql://asm:1234@localhost:5432/tickets_db2
```

### Error: "UndefinedTable: no existe la relación"

**Solución:**
```powershell
# Reinicializar la base de datos
python init_database.py
```

### Error: "csrf_token is undefined"

**Solución:**
- Asegurarse que el formulario tiene `{{ form.hidden_tag() }}`
- O usar: `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`

### Las imágenes no se guardan

**Solución:**
```powershell
# Verificar que la carpeta existe
mkdir app/static/uploads

# Verificar permisos de escritura
# El usuario debe tener permisos en esa carpeta
```

### Contraseña olvidada

```powershell
# Cambiar contraseña de usuario en BD
python run.py shell
# >>> from app.models import Usuario
# >>> u = Usuario.query.filter_by(email='admin@tickets.com').first()
# >>> u.set_password('nueva_password')
# >>> from app import db
# >>> db.session.commit()
```

---

## 📊 Respaldo y Recuperación de Base de Datos

### Hacer Backup de PostgreSQL

```powershell
# Exportar BD a archivo SQL
pg_dump -U asm -h localhost -d tickets_db2 > backup_tickets.sql

# O exportar en formato personalizado
pg_dump -U asm -h localhost -d tickets_db2 -F c > backup_tickets.backup
```

### Restaurar Backup

```powershell
# Restaurar desde SQL
psql -U asm -h localhost tickets_db2 < backup_tickets.sql

# O desde archivo personalizado
pg_restore -U asm -h localhost -d tickets_db2 backup_tickets.backup
```

---

## 📝 Convenciones de Código

### Nombres de Variables
- `snake_case` para variables: `user_name`, `ticket_id`
- `UPPER_CASE` para constantes: `MAX_FILE_SIZE`, `DB_TIMEOUT`
- `PascalCase` para clases: `Usuario`, `Ticket`, `Seguimiento`

### Docstrings

```python
def mi_funcion(parametro1, parametro2):
    """
    Descripción breve de la función
    
    RF1.2: Referencia al requerimiento (si aplica)
    RS2.1: Referencia a seguridad (si aplica)
    
    Args:
        parametro1: Descripción
        parametro2: Descripción
    
    Returns:
        Tipo: Descripción
    """
    pass
```

### Comentarios en Templates

```html
<!-- Título del formulario -->
<!-- Sección de filtros -->
<!-- Tabla de resultados -->
```

---

## 🚢 Desplegar a Producción

### Cambios Necesarios

1. **En `.env`:**
```
FLASK_ENV=production
SECRET_KEY=UNA_CLAVE_MUY_SEGURA_Y_LARGA_AQUI
SESSION_COOKIE_SECURE=True
DEBUG=False
```

2. **En `config.py`:**
- Usar `ProductionConfig`
- Configurar base de datos en servidor remoto

3. **Usar un servidor WSGI (no Flask development server):**
```powershell
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

4. **Usar un reverse proxy (nginx o Apache)**

5. **Configurar SSL/HTTPS**

6. **Backups automáticos de BD**

---

## 📞 Soporte y Contacto

Si necesitas ayuda o tienes preguntas sobre el código:

1. Revisa primero la sección "Solución de Problemas"
2. Busca en Google: "Flask [tu error]"
3. Consulta la documentación oficial:
   - Flask: https://flask.palletsprojects.com/
   - SQLAlchemy: https://docs.sqlalchemy.org/
   - PostgreSQL: https://www.postgresql.org/docs/

---

## ✅ Checklist de Desarrollo Futuro

### Antes de cada Feature Nueva

- [ ] Crear rama en git: `git checkout -b feature/nombre-feature`
- [ ] Escribir tests
- [ ] Actualizar documentación
- [ ] Revisar seguridad (SQL injection, XSS, etc.)
- [ ] Probar en navegadores diferentes
- [ ] Hacer commit descriptivo: `git commit -m "feat: Descripción del cambio"`
- [ ] Crear Pull Request para revisión

### Antes de Deployar a Producción

- [ ] Ejecutar todas las pruebas
- [ ] Hacer backup de BD
- [ ] Revisar logs
- [ ] Probar URLs importantes
- [ ] Verificar seguridad
- [ ] Documentar cambios
- [ ] Tener plan de rollback

---

## 📄 Licencia

Proyecto desarrollado profesionalmente para Sistema de Gestión de Tickets - 2024

---

**Última actualización:** 9 de Diciembre de 2024
**Versión:** 1.0.0
**Estado:** ✅ Funcional en Desarrollo

