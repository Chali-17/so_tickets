-- ---------------------------------------------------
-- SCRIPT DE INICIALIZACIÓN DE BASE DE DATOS
-- Sistema de Gestión de Tickets
-- PostgreSQL
-- ---------------------------------------------------

-- Crear la base de datos
-- CREATE DATABASE tickets_db;

-- Conectarse a la base de datos
-- \c tickets_db;

-- 1. TABLA ROLES
CREATE TABLE IF NOT EXISTS roles (
    id_rol SERIAL PRIMARY KEY,
    nombre_rol VARCHAR(50) NOT NULL UNIQUE
);

-- Insertar roles predeterminados
INSERT INTO roles (nombre_rol) VALUES
('Cliente'),
('Admin/Soporte')
ON CONFLICT (nombre_rol) DO NOTHING;

-- 2. TABLA USUARIOS
CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    fk_id_rol INTEGER NOT NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    
    FOREIGN KEY (fk_id_rol) REFERENCES roles (id_rol)
);

-- Índice para mejorar búsquedas por email
CREATE INDEX IF NOT EXISTS idx_usuarios_email ON usuarios(email);

-- 3. TABLA TICKETS
CREATE TABLE IF NOT EXISTS tickets (
    id_ticket SERIAL PRIMARY KEY,
    fk_id_usuario INTEGER NOT NULL,
    titulo VARCHAR(255) NOT NULL,
    descripcion_inicial TEXT NOT NULL,
    estado VARCHAR(50) NOT NULL DEFAULT 'Sin Iniciar',
    adjunto_inicial_url VARCHAR(255) NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (fk_id_usuario) REFERENCES usuarios (id_usuario)
);

-- Índices para mejorar rendimiento
CREATE INDEX IF NOT EXISTS idx_tickets_usuario ON tickets(fk_id_usuario);
CREATE INDEX IF NOT EXISTS idx_tickets_estado ON tickets(estado);
CREATE INDEX IF NOT EXISTS idx_tickets_fecha_creacion ON tickets(fecha_creacion);

-- 4. TABLA SEGUIMIENTOS
CREATE TABLE IF NOT EXISTS seguimientos (
    id_seguimiento SERIAL PRIMARY KEY,
    fk_id_ticket INTEGER NOT NULL,
    fk_id_usuario_soporte INTEGER NOT NULL,
    titulo_nota VARCHAR(255) NOT NULL,
    descripcion_nota TEXT NOT NULL,
    adjunto_nota_url VARCHAR(255) NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (fk_id_ticket) REFERENCES tickets (id_ticket) ON DELETE CASCADE,
    FOREIGN KEY (fk_id_usuario_soporte) REFERENCES usuarios (id_usuario)
);

-- Índice para mejorar búsquedas de seguimientos por ticket
CREATE INDEX IF NOT EXISTS idx_seguimientos_ticket ON seguimientos(fk_id_ticket);

-- 5. TRIGGER PARA ACTUALIZAR FECHA DE ACTUALIZACIÓN
CREATE OR REPLACE FUNCTION actualizar_fecha_actualizacion()
RETURNS TRIGGER AS $$
BEGIN
   NEW.fecha_actualizacion = CURRENT_TIMESTAMP;
   RETURN NEW;
END;
$$ language 'plpgsql';

-- Aplicar el trigger a la tabla tickets
DROP TRIGGER IF EXISTS trigger_actualizar_fecha_ticket ON tickets;
CREATE TRIGGER trigger_actualizar_fecha_ticket
BEFORE UPDATE ON tickets
FOR EACH ROW
EXECUTE PROCEDURE actualizar_fecha_actualizacion();

-- ---------------------------------------------------
-- DATOS DE EJEMPLO (OPCIONAL - COMENTAR EN PRODUCCIÓN)
-- ---------------------------------------------------

-- Usuario Administrador de ejemplo
-- Password: admin123 (hasheado)
-- INSERT INTO usuarios (nombre, email, password_hash, fk_id_rol) 
-- VALUES (
--     'Administrador Sistema',
--     'admin@tickets.com',
--     'pbkdf2:sha256:600000$...',  -- Generar con: flask create-admin
--     2
-- );

-- Usuario Cliente de ejemplo
-- INSERT INTO usuarios (nombre, email, password_hash, fk_id_rol) 
-- VALUES (
--     'Juan Cliente',
--     'cliente@example.com',
--     'pbkdf2:sha256:600000$...',  -- Generar con registro
--     1
-- );

-- Ticket de ejemplo
-- INSERT INTO tickets (fk_id_usuario, titulo, descripcion_inicial, estado) 
-- VALUES (
--     2,
--     'Problema con acceso al sistema',
--     'No puedo acceder a mi cuenta desde esta mañana.',
--     'Sin Iniciar'
-- );

-- ---------------------------------------------------
-- CONSULTAS ÚTILES
-- ---------------------------------------------------

-- Ver todos los usuarios
-- SELECT u.id_usuario, u.nombre, u.email, r.nombre_rol 
-- FROM usuarios u 
-- JOIN roles r ON u.fk_id_rol = r.id_rol;

-- Ver tickets con información del creador
-- SELECT t.id_ticket, t.titulo, t.estado, u.nombre as creador, t.fecha_creacion
-- FROM tickets t
-- JOIN usuarios u ON t.fk_id_usuario = u.id_usuario
-- ORDER BY t.fecha_creacion DESC;

-- Estadísticas de tickets por estado
-- SELECT estado, COUNT(*) as total
-- FROM tickets
-- GROUP BY estado;

-- Ver seguimientos de un ticket específico
-- SELECT s.titulo_nota, s.descripcion_nota, u.nombre as soporte, s.fecha_creacion
-- FROM seguimientos s
-- JOIN usuarios u ON s.fk_id_usuario_soporte = u.id_usuario
-- WHERE s.fk_id_ticket = 1
-- ORDER BY s.fecha_creacion DESC;


-- 6. TABLA ADJUNTOS DE SEGUIMIENTOS
CREATE TABLE IF NOT EXISTS adjuntos_seguimientos (
    id_adjunto SERIAL PRIMARY KEY,
    fk_id_seguimiento INTEGER NOT NULL,
    nombre_archivo VARCHAR(255) NOT NULL,
    ruta_archivo TEXT NOT NULL,
    tipo_archivo VARCHAR(100),
    tamaño_bytes BIGINT,
    fecha_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_adjuntos_seguimiento
        FOREIGN KEY (fk_id_seguimiento)
        REFERENCES seguimientos (id_seguimiento)
        ON DELETE CASCADE
);

-- Índice para mejorar búsquedas de adjuntos por seguimiento
CREATE INDEX IF NOT EXISTS idx_adjuntos_seguimiento
ON adjuntos_seguimientos(fk_id_seguimiento);
