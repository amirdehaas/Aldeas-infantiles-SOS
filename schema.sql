CREATE DATABASE IF NOT EXISTS aldeas_donaciones
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE aldeas_donaciones;
SET NAMES utf8mb4;

-- ==========================================
-- 0. TABLAS: ROLES Y PERMISOS
-- ==========================================

CREATE TABLE IF NOT EXISTS roles (
    idrol INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(40) NOT NULL UNIQUE,
    descripcion VARCHAR(200) NOT NULL DEFAULT '',
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS rol_permisos (
    rol_idrol INT NOT NULL,
    permiso ENUM('ver_reportes',
        'registrar_donacion',
        'ver_donaciones',
        'editar_donacion',
        'cambiar_estado',
        'eliminar_donacion',
        'ver_donantes',
        'editar_donante',
        'eliminar_donante',
        'ver_movimientos',
        'exportar',
        'configuracion') NOT NULL,

    PRIMARY KEY (rol_idrol, permiso),

    FOREIGN KEY (rol_idrol)
    REFERENCES roles(idrol)
    ON DELETE CASCADE
) ENGINE=InnoDB;

INSERT IGNORE INTO roles (idrol, nombre, descripcion) VALUES
(1, 'Administrador', 'Control total del sistema'),
(2, 'Coordinador de sede', 'Supervisa las donaciones de su sede'),
(3, 'Recepcionista', 'Registra donaciones y atiende en recepción'),
(4, 'Encargado de almacén', 'Controla lo recibido y su estado'),
(5, 'Responsable de despacho', 'Despacha las donaciones a su destino'),
(6, 'Atención al donante', 'Mantiene los datos de los donantes'),
(7, 'Auditor', 'Consulta y exporta sin modificar datos');

-- Los permisos iniciales solo se cargan si la tabla esta vacia, para no
-- deshacer los cambios hechos desde la pantalla de Configuracion.
SET @sin_permisos = (SELECT COUNT(*) = 0 FROM rol_permisos);

INSERT INTO rol_permisos (rol_idrol, permiso)
SELECT p.rol, p.permiso FROM (
    SELECT 1 AS rol, 'ver_reportes' AS permiso
    UNION ALL SELECT 1, 'registrar_donacion'
    UNION ALL SELECT 1, 'ver_donaciones'
    UNION ALL SELECT 1, 'editar_donacion'
    UNION ALL SELECT 1, 'cambiar_estado'
    UNION ALL SELECT 1, 'eliminar_donacion'
    UNION ALL SELECT 1, 'ver_donantes'
    UNION ALL SELECT 1, 'editar_donante'
    UNION ALL SELECT 1, 'eliminar_donante'
    UNION ALL SELECT 1, 'ver_movimientos'
    UNION ALL SELECT 1, 'exportar'
    UNION ALL SELECT 1, 'configuracion'
    UNION ALL SELECT 2, 'ver_reportes'
    UNION ALL SELECT 2, 'registrar_donacion'
    UNION ALL SELECT 2, 'ver_donaciones'
    UNION ALL SELECT 2, 'editar_donacion'
    UNION ALL SELECT 2, 'cambiar_estado'
    UNION ALL SELECT 2, 'ver_donantes'
    UNION ALL SELECT 2, 'editar_donante'
    UNION ALL SELECT 2, 'ver_movimientos'
    UNION ALL SELECT 2, 'exportar'
    UNION ALL SELECT 3, 'registrar_donacion'
    UNION ALL SELECT 3, 'ver_donaciones'
    UNION ALL SELECT 3, 'ver_donantes'
    UNION ALL SELECT 4, 'ver_donaciones'
    UNION ALL SELECT 4, 'editar_donacion'
    UNION ALL SELECT 4, 'cambiar_estado'
    UNION ALL SELECT 4, 'ver_movimientos'
    UNION ALL SELECT 5, 'ver_donaciones'
    UNION ALL SELECT 5, 'cambiar_estado'
    UNION ALL SELECT 5, 'ver_movimientos'
    UNION ALL SELECT 5, 'exportar'
    UNION ALL SELECT 6, 'ver_donaciones'
    UNION ALL SELECT 6, 'ver_donantes'
    UNION ALL SELECT 6, 'editar_donante'
    UNION ALL SELECT 6, 'exportar'
    UNION ALL SELECT 7, 'ver_reportes'
    UNION ALL SELECT 7, 'ver_donaciones'
    UNION ALL SELECT 7, 'ver_donantes'
    UNION ALL SELECT 7, 'ver_movimientos'
    UNION ALL SELECT 7, 'exportar'
) AS p
WHERE @sin_permisos = 1;

-- ==========================================
-- 1. TABLA: USUARIOS
-- ==========================================

CREATE TABLE IF NOT EXISTS usuarios (
    idusuario INT PRIMARY KEY AUTO_INCREMENT,
    usuario VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    clave VARCHAR(100) NOT NULL,
    rol_idrol INT NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (rol_idrol)
    REFERENCES roles(idrol)
) ENGINE=InnoDB;


-- ==========================================
-- 2. TABLA: SEDES
-- ==========================================

CREATE TABLE IF NOT EXISTS sedes (
    idsedes INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(20) NOT NULL UNIQUE,
    habilitada TINYINT(1) NOT NULL DEFAULT 1,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ==========================================
-- 3. TABLA: DONANTES
-- ==========================================

CREATE TABLE IF NOT EXISTS donante (
    idtabla_donante INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(30) NOT NULL,
    apellido_paterno VARCHAR(30) NOT NULL DEFAULT '',
    apellido_materno VARCHAR(30) NOT NULL DEFAULT '',
    tipo_donante ENUM('Persona natural', 'Empresa privada', 'Institución pública') NOT NULL,
    telefono VARCHAR(20) NOT NULL DEFAULT '',
    correo VARCHAR(120) NOT NULL UNIQUE,
    direccion VARCHAR(200) NOT NULL DEFAULT '',
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;


-- ==========================================
-- 4. TABLA: DONACIONES
-- ==========================================

CREATE TABLE IF NOT EXISTS donaciones (
    iddonacion INT PRIMARY KEY AUTO_INCREMENT,
    donante_idtabla_donante INT NOT NULL,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    tipo_donacion ENUM('Dinero', 'Artículos') NOT NULL,
    descripcion VARCHAR(500) NOT NULL DEFAULT '',
    estado ENUM('En curso', 'En sucursal', 'Despachada') NOT NULL DEFAULT 'En curso',
    registrado_por VARCHAR(120) NOT NULL DEFAULT '',

    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (donante_idtabla_donante)
    REFERENCES donante(idtabla_donante)
) ENGINE=InnoDB;


-- ==========================================
-- 5. TABLA: DONACIONES DE DINERO
-- ==========================================

CREATE TABLE IF NOT EXISTS donaciones_dinero (
    iddonacion_dinero INT PRIMARY KEY AUTO_INCREMENT,
    donaciones_iddonacion INT NOT NULL,
    nombre VARCHAR(500) NOT NULL DEFAULT '',
    monto DECIMAL(14,2) NOT NULL,
    moneda VARCHAR(40) NOT NULL,
    metodo_pago ENUM('QR', 'Efectivo') NOT NULL,

    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (donaciones_iddonacion)
    REFERENCES donaciones(iddonacion)
    ON DELETE CASCADE,

    UNIQUE KEY uq_dinero_donacion (donaciones_iddonacion),
    CONSTRAINT chk_dinero_monto CHECK (monto >= 0.01),
    CONSTRAINT chk_dinero_qr CHECK (metodo_pago <> 'QR' OR moneda = 'Bolivianos')
) ENGINE=InnoDB;


-- ==========================================
-- 6. TABLA: DONACIONES DE ARTICULOS
-- ==========================================

CREATE TABLE IF NOT EXISTS donaciones_articulos (
    iddonacion_articulo INT PRIMARY KEY AUTO_INCREMENT,
    donaciones_iddonacion INT NOT NULL,
    producto VARCHAR(120) NOT NULL,
    categoria ENUM('Víveres', 'Ropa', 'Medicamentos', 'Juguetes',
        'Útiles escolares', 'OTROS') NOT NULL,
    cantidad INT UNSIGNED NOT NULL,
    unidad ENUM('Unidad', 'Docena', 'Caja', 'Bolsa', 'Paquete',
        'Kg', 'Gramo', 'Libra', 'Arroba (11.5 kg)', 'Quintal (46 kg)',
        'Litro', 'Mililitro', 'Galón', 'Botellón (20 L)') NOT NULL,
    observacion VARCHAR(500) NOT NULL DEFAULT '',

    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (donaciones_iddonacion)
    REFERENCES donaciones(iddonacion)
    ON DELETE CASCADE,

    UNIQUE KEY uq_articulo_donacion (donaciones_iddonacion),
    CONSTRAINT chk_articulo_cantidad CHECK (cantidad >= 1)
) ENGINE=InnoDB;


-- ==========================================
-- 7. TABLA: COMPROBANTES
-- ==========================================

CREATE TABLE IF NOT EXISTS comprobantes (
    idcomprobante INT PRIMARY KEY AUTO_INCREMENT,
    donacion_iddonacion INT NOT NULL,
    numero_comprobante VARCHAR(20) NOT NULL UNIQUE,

    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (donacion_iddonacion)
    REFERENCES donaciones(iddonacion)
    ON DELETE CASCADE,

    UNIQUE KEY uq_comprobante_donacion (donacion_iddonacion)
) ENGINE=InnoDB;


-- ==========================================
-- 8. TABLA: SEDES Y DONACIONES
-- ==========================================

CREATE TABLE IF NOT EXISTS sedes_has_donaciones (
    id_sede_donacion INT PRIMARY KEY AUTO_INCREMENT,
    sedes_idsedes INT NOT NULL,
    donaciones_iddonacion INT NOT NULL,

    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uq_sede_donacion (donaciones_iddonacion),

    FOREIGN KEY (sedes_idsedes)
    REFERENCES sedes(idsedes),

    FOREIGN KEY (donaciones_iddonacion)
    REFERENCES donaciones(iddonacion)
    ON DELETE CASCADE
) ENGINE=InnoDB;


-- ==========================================
-- 9. TABLA: SALIDAS DE DONACIONES
-- ==========================================

CREATE TABLE IF NOT EXISTS salidas_donaciones (
    idsalida_donaciones INT PRIMARY KEY AUTO_INCREMENT,
    donacion_iddonacion INT NOT NULL,
    sedes_idsedes INT NULL,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    cantidad INT UNSIGNED NOT NULL DEFAULT 1,
    observacion VARCHAR(500) NOT NULL DEFAULT '',

    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (donacion_iddonacion)
    REFERENCES donaciones(iddonacion)
    ON DELETE CASCADE,

    FOREIGN KEY (sedes_idsedes)
    REFERENCES sedes(idsedes)
    ON DELETE SET NULL,

    UNIQUE KEY uq_salida_donacion (donacion_iddonacion),
    CONSTRAINT chk_salida_cantidad CHECK (cantidad >= 1)
) ENGINE=InnoDB;


-- ==========================================
-- 10. TABLA: EDICIONES (HISTORIAL)
-- ==========================================

CREATE TABLE IF NOT EXISTS ediciones (
    idedicion INT PRIMARY KEY AUTO_INCREMENT,
    entidad ENUM('Donante', 'Donación', 'Rol', 'Usuario') NOT NULL,
    id_registro INT NOT NULL,
    referencia VARCHAR(200) NOT NULL DEFAULT '',
    accion ENUM('Edición', 'Edición automática', 'Eliminación',
        'Cambio de estado', 'Creación') NOT NULL,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    admin VARCHAR(120) NOT NULL DEFAULT '',
    cambios TEXT NOT NULL,
    motivo VARCHAR(500) NOT NULL,

    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP

) ENGINE=InnoDB;


-- ==========================================
-- DATOS INICIALES: SEDES
-- ==========================================

INSERT IGNORE INTO sedes (nombre, habilitada) VALUES
('La Paz', 1),
('Santa Cruz', 1),
('Cochabamba', 1),
('Oruro', 1),
('Sucre', 1),
('Tarija', 1),
('Potosí', 1),
('El Alto', 1);


-- ==========================================
-- 11. TABLA: AUDITORIA (solo la ve el administrador)
-- ==========================================

CREATE TABLE IF NOT EXISTS auditoria (
    idauditoria INT PRIMARY KEY AUTO_INCREMENT,
    usuario VARCHAR(20) NOT NULL DEFAULT '',
    nombre VARCHAR(120) NOT NULL DEFAULT '',
    rol VARCHAR(40) NOT NULL DEFAULT '',
    accion ENUM('Inicio de sesión', 'Intento fallido', 'Cierre de sesión',
        'Creación', 'Edición', 'Cambio de estado', 'Eliminación',
        'Exportación') NOT NULL,
    modulo VARCHAR(40) NOT NULL DEFAULT '',
    detalle TEXT NOT NULL,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_auditoria_fecha (fecha, hora),
    INDEX idx_auditoria_usuario (usuario)
) ENGINE=InnoDB;
