import sqlite3
import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    empresa TEXT NOT NULL,
    contacto TEXT,
    telefono TEXT,
    correo TEXT,
    rfc TEXT,
    direccion TEXT,
    rutas_frecuentes TEXT,
    observaciones TEXT,
    estatus TEXT DEFAULT 'prospecto',
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS unidades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_economico TEXT NOT NULL,
    placas TEXT,
    tipo_unidad TEXT,
    capacidad TEXT,
    kilometraje INTEGER DEFAULT 0,
    ultimo_mantenimiento TEXT,
    proximo_mantenimiento TEXT,
    seguro_vigente_hasta TEXT,
    verificacion_vigente_hasta TEXT,
    estado TEXT DEFAULT 'disponible',
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS operadores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    telefono TEXT,
    licencia TEXT,
    vigencia_licencia TEXT,
    unidad_asignada_id INTEGER,
    disponibilidad TEXT DEFAULT 'disponible',
    observaciones TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (unidad_asignada_id) REFERENCES unidades(id)
);

CREATE TABLE IF NOT EXISTS viajes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    origen TEXT,
    destino TEXT,
    fecha_carga TEXT,
    fecha_entrega TEXT,
    tipo_carga TEXT,
    peso_aproximado TEXT,
    tipo_unidad_requerida TEXT,
    unidad_id INTEGER,
    operador_id INTEGER,
    precio_pactado REAL,
    estatus TEXT DEFAULT 'cotizado',
    observaciones TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    FOREIGN KEY (unidad_id) REFERENCES unidades(id),
    FOREIGN KEY (operador_id) REFERENCES operadores(id)
);

CREATE TABLE IF NOT EXISTS documentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo_documento TEXT,
    entidad_tipo TEXT,
    entidad_id INTEGER,
    nombre_archivo TEXT,
    ruta_archivo TEXT,
    fecha_carga TEXT,
    observaciones TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS incidencias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    viaje_id INTEGER,
    tipo_incidencia TEXT,
    descripcion TEXT,
    responsable TEXT,
    fecha TEXT,
    prioridad TEXT DEFAULT 'media',
    estatus TEXT DEFAULT 'abierta',
    evidencia TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (viaje_id) REFERENCES viajes(id)
);

CREATE TABLE IF NOT EXISTS facturas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    viaje_id INTEGER,
    cliente_id INTEGER NOT NULL,
    monto REAL,
    numero_factura TEXT,
    fecha_emision TEXT,
    fecha_limite_pago TEXT,
    estatus TEXT DEFAULT 'pendiente',
    fecha_pago TEXT,
    observaciones TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (viaje_id) REFERENCES viajes(id),
    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

CREATE TABLE IF NOT EXISTS tareas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    descripcion TEXT,
    area TEXT,
    responsable TEXT,
    fecha_limite TEXT,
    prioridad TEXT DEFAULT 'media',
    estatus TEXT DEFAULT 'pendiente',
    entidad_tipo TEXT,
    entidad_id INTEGER,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS gastos_viaje (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    viaje_id INTEGER,
    tipo TEXT,
    concepto TEXT,
    monto REAL,
    fecha TEXT,
    responsable TEXT,
    comprobante TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (viaje_id) REFERENCES viajes(id)
);

CREATE TABLE IF NOT EXISTS liquidaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    operador_id INTEGER NOT NULL,
    viaje_id INTEGER,
    monto_acordado REAL DEFAULT 0,
    anticipo REAL DEFAULT 0,
    deducciones REAL DEFAULT 0,
    finiquito REAL,
    estatus TEXT DEFAULT 'pendiente',
    fecha_pago TEXT,
    observaciones TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (operador_id) REFERENCES operadores(id)
);

CREATE TABLE IF NOT EXISTS combustible_reg (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    unidad_id INTEGER NOT NULL,
    viaje_id INTEGER,
    litros REAL,
    precio_litro REAL,
    monto_total REAL,
    kilometraje INTEGER,
    rendimiento REAL,
    fecha TEXT,
    lugar TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (unidad_id) REFERENCES unidades(id)
);

CREATE TABLE IF NOT EXISTS taller (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    unidad_id INTEGER NOT NULL,
    tipo TEXT DEFAULT 'preventivo',
    descripcion TEXT,
    taller_nombre TEXT,
    costo REAL,
    kilometraje INTEGER,
    fecha_entrada TEXT,
    fecha_salida TEXT,
    estatus TEXT DEFAULT 'en proceso',
    refacciones TEXT,
    observaciones TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (unidad_id) REFERENCES unidades(id)
);

CREATE TABLE IF NOT EXISTS llantas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    unidad_id INTEGER NOT NULL,
    posicion TEXT,
    marca TEXT,
    modelo TEXT,
    serie TEXT,
    km_instalacion INTEGER DEFAULT 0,
    km_actual INTEGER DEFAULT 0,
    vida_util_km INTEGER DEFAULT 100000,
    fecha_instalacion TEXT,
    estatus TEXT DEFAULT 'activa',
    observaciones TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (unidad_id) REFERENCES unidades(id)
);

CREATE TABLE IF NOT EXISTS cotizaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER,
    origen TEXT,
    destino TEXT,
    tipo_carga TEXT,
    peso_aproximado TEXT,
    tipo_unidad TEXT,
    distancia_km INTEGER,
    fecha_requerida TEXT,
    precio_sugerido REAL,
    precio_final REAL,
    estatus TEXT DEFAULT 'pendiente',
    observaciones TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS tarifas_ruta (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    origen TEXT,
    destino TEXT,
    tipo_unidad TEXT,
    precio_base REAL DEFAULT 0,
    precio_por_km REAL DEFAULT 0,
    distancia_km INTEGER DEFAULT 0,
    activa INTEGER DEFAULT 1,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS carta_porte (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    viaje_id INTEGER,
    numero_folio TEXT,
    remitente TEXT,
    destinatario TEXT,
    descripcion_mercancia TEXT,
    peso_bruto REAL,
    unidad_peso TEXT DEFAULT 'KGM',
    valor_mercancia REAL,
    moneda TEXT DEFAULT 'MXN',
    estatus TEXT DEFAULT 'borrador',
    created_at TEXT DEFAULT (datetime('now','localtime'))
);
"""

if __name__ == '__main__':
    conn = sqlite3.connect(config.DATABASE)
    conn.executescript(SCHEMA)
    conn.commit()
    # Agregar columnas GPS a unidades si no existen
    for col_sql in [
        "ALTER TABLE unidades ADD COLUMN ultima_ubicacion TEXT",
        "ALTER TABLE unidades ADD COLUMN ultima_lat REAL",
        "ALTER TABLE unidades ADD COLUMN ultima_lon REAL",
    ]:
        try:
            conn.execute(col_sql)
            conn.commit()
        except:
            pass
    conn.close()
    print(f"Base de datos inicializada: {config.DATABASE}")
    print("Migración completada.")
