# 📦 INSTRUCCIONES PARA BACKUP Y COMPARTIR EL PROYECTO

## Paso 1: Hacer Backup de la Base de Datos

### Opción A: Backup Completo (Recomendado)

Abre PowerShell en la carpeta del proyecto y ejecuta:

```powershell
# Exportar la base de datos a un archivo SQL
pg_dump -U asm -h localhost -d tickets_db2 > backup_tickets.sql

# Verificar que se creó el archivo
ls backup_tickets.sql
```

Esto creará un archivo `backup_tickets.sql` que contiene toda la estructura y datos de la BD.

### Opción B: Backup en Formato PostgreSQL Nativo

```powershell
# Formato más comprimido
pg_dump -U asm -h localhost -d tickets_db2 -F c > backup_tickets.backup
```

---

## Paso 2: Comprimir el Proyecto Completo

```powershell
# Crear un archivo ZIP con todo el proyecto
Compress-Archive -Path C:\GIT\SO.TICKETS -DestinationPath C:\SO.TICKETS_BACKUP.zip -Force

# Esto crea: C:\SO.TICKETS_BACKUP.zip
```

---

## Paso 3: Compartir los Archivos

Tu compañera necesitará:

1. **El proyecto completo:**
   - `SO.TICKETS_BACKUP.zip` (o toda la carpeta)

2. **El backup de la BD:**
   - `backup_tickets.sql`

3. **La guía de instalación:**
   - `GUIA_DESARROLLO.md`

---

## Paso 4: Tu Compañera Deberá Restaurar

### En la computadora de tu compañera:

```powershell
# 1. Descomprimir el proyecto
Expand-Archive -Path C:\SO.TICKETS_BACKUP.zip -DestinationPath C:\GIT\

# 2. Navegar a la carpeta
cd C:\GIT\SO.TICKETS

# 3. Crear la base de datos (en PostgreSQL)
psql -U asm -h localhost
# Dentro de psql:
CREATE DATABASE tickets_db2;
\q

# 4. Restaurar el backup
psql -U asm -h localhost -d tickets_db2 < backup_tickets.sql

# 5. Crear entorno virtual
python -m venv venv
.\venv\Scripts\Activate.ps1

# 6. Instalar dependencias
pip install -r requirements.txt

# 7. Ejecutar el servidor
python run.py
```

---

## ✅ Checklist Antes de Entregar

Asegúrate de:

- [ ] El proyecto funciona perfectamente en tu computadora
- [ ] Todas las tablas de BD se crean correctamente
- [ ] El admin puede iniciar sesión
- [ ] Se pueden crear clientes
- [ ] Se pueden crear tickets
- [ ] Se pueden agregar seguimientos
- [ ] El backup se puede restaurar

---

## 📂 Archivos Importantes a Compartir

```
C:\GIT\SO.TICKETS\
├── app/                    ✅ Compartir
├── config.py              ✅ Compartir
├── run.py                 ✅ Compartir
├── requirements.txt       ✅ Compartir
├── .env.example           ✅ Compartir (.env NO)
├── README.md              ✅ Compartir
├── GUIA_DESARROLLO.md     ✅ Compartir
├── database_schema.sql    ✅ Compartir (referencia)
├── backup_tickets.sql     ✅ Compartir (backup actual)
└── venv/                  ❌ NO compartir
```

---

## 🔐 Seguridad

### NO Compartas:

- ❌ Carpeta `venv/`
- ❌ Archivo `.env` (solo `.env.example`)
- ❌ Carpeta `__pycache__/`
- ❌ Archivo `.git` (si usas git)

### Tu compañera debe:

1. Crear su propio `.env` copiando de `.env.example`
2. Generar una nueva `SECRET_KEY` en `.env`

```python
# Para generar una clave segura:
import secrets
secrets.token_urlsafe(32)
```

---

## 🆘 Si Algo Falla

### Error: "Password authentication failed"

Verifica que:
- Usuario de PostgreSQL es: `asm`
- Contraseña es: `1234`
- Host es: `localhost`
- Puerto es: `5432`

### Error: "Database tickets_db2 does not exist"

```powershell
# Asegúrate de que la BD existe
psql -U asm -h localhost -l

# Si no existe, crearla:
psql -U asm -h localhost
CREATE DATABASE tickets_db2;
\q
```

### Error: "could not translate host name"

```powershell
# PostgreSQL no está corriendo
# En Windows: Services > PostgreSQL
# Reinicia PostgreSQL y vuelve a intentar
```

---

## 📋 Información que tu Compañera Necesita

**Credenciales de Base de Datos:**
- Usuario: `asm`
- Contraseña: `1234`
- Host: `localhost`
- Puerto: `5432`
- Base de datos: `tickets_db2`

**Credenciales de Admin del Sistema:**
- Email: `admin@tickets.com`
- Contraseña: `admin123`

---

## 📝 Notas Importantes

1. **Python:** Usar versión 3.11 o 3.12 (NO 3.13)
2. **PostgreSQL:** Debe estar instalado y corriendo
3. **Virtual Environment:** Cada computadora crea el suyo
4. **Base de Datos:** El backup restaura toda la BD con datos
5. **Git:** Añade `venv/`, `.env` y `__pycache__/` a `.gitignore`

---

## 🎯 Siguientes Pasos de Tu Compañera

1. Leer completamente `GUIA_DESARROLLO.md`
2. Ejecutar el proyecto con éxito
3. Probar todas las funcionalidades
4. Identificar qué mejorar
5. Implementar las mejoras del listado
6. Hacer commits regulares en git
7. Crear documentación adicional si es necesario

---

**Preparado:** 9 de Diciembre de 2024
**Por:** Equipo de Desarrollo
**Proyecto:** Sistema de Gestión de Tickets v1.0.0

