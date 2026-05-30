import sqlite3
from datetime import datetime, timedelta
import config

def seed():
    conn = sqlite3.connect(config.DATABASE)
    conn.execute("PRAGMA foreign_keys=ON")
    today = datetime.today()
    fmt = lambda d: d.strftime('%Y-%m-%d')

    # Clientes
    clientes = [
        ('Grupo Industrial Monterrey SA de CV', 'Ing. Carlos Ramírez', '8181234567', 'c.ramirez@gimsa.mx', 'GIM901015AB3', 'Av. Morones Prieto 1500, Monterrey NL', 'Monterrey-CDMX, Monterrey-Guadalajara', 'Cliente frecuente, buen pagador', 'activo'),
        ('Distribuidora Nacional del Norte SA', 'Lic. Ana Flores', '8683456789', 'a.flores@dnn.mx', 'DNN850320CD5', 'Blvd. Independencia 2300, Torreón Coah', 'Torreón-CDMX, Torreón-Monterrey', 'Requiere carta porte siempre', 'activo'),
        ('Exportaciones del Golfo SC', 'Sr. Miguel Torres', '2291234890', 'm.torres@edg.mx', 'EDG780512EF7', 'Puerto Industrial s/n, Veracruz Ver', 'Veracruz-CDMX, Veracruz-Puebla', 'Carga refrigerada principalmente', 'activo'),
        ('Comercializadora Bajío SPR', 'Sra. Laura Mendoza', '4772345678', 'l.mendoza@cbajio.mx', 'CBA920708GH9', 'Blvd. Torres Landa 890, León Gto', 'León-Guadalajara, León-CDMX', 'En proceso de activación', 'prospecto'),
        ('Logística del Centro SA de CV', 'Lic. Roberto Sánchez', '7221987654', 'r.sanchez@logcentro.mx', 'LCE110304IJ1', 'Av. Constituyentes 450, Toluca EdoMx', 'Toluca-CDMX, Toluca-Puebla', 'Pagos con retraso frecuente', 'inactivo'),
    ]
    conn.executemany("""INSERT INTO clientes (empresa,contacto,telefono,correo,rfc,direccion,rutas_frecuentes,observaciones,estatus)
        VALUES (?,?,?,?,?,?,?,?,?)""", clientes)

    # Unidades
    unidades = [
        ('T-001', 'NLE-1234-A', 'Trailer Caja Seca', '48 toneladas', 245000, fmt(today - timedelta(days=45)), fmt(today + timedelta(days=45)), fmt(today + timedelta(days=180)), fmt(today + timedelta(days=90)), 'disponible'),
        ('T-002', 'NLE-5678-B', 'Trailer Plataforma', '35 toneladas', 312000, fmt(today - timedelta(days=20)), fmt(today + timedelta(days=10)), fmt(today + timedelta(days=200)), fmt(today + timedelta(days=120)), 'en viaje'),
        ('T-003', 'COA-9012-C', 'Trailer Refrigerado', '28 toneladas', 178000, fmt(today - timedelta(days=90)), fmt(today + timedelta(days=5)), fmt(today + timedelta(days=150)), fmt(today + timedelta(days=60)), 'disponible'),
        ('T-004', 'NLE-3456-D', 'Trailer Caja Seca', '48 toneladas', 425000, fmt(today - timedelta(days=5)), fmt(today + timedelta(days=25)), fmt(today + timedelta(days=30)), fmt(today - timedelta(days=10)), 'mantenimiento'),
        ('T-005', 'JAL-7890-E', 'Trailer Plataforma', '40 toneladas', 198000, fmt(today - timedelta(days=60)), fmt(today + timedelta(days=60)), fmt(today + timedelta(days=250)), fmt(today + timedelta(days=180)), 'disponible'),
    ]
    conn.executemany("""INSERT INTO unidades (numero_economico,placas,tipo_unidad,capacidad,kilometraje,ultimo_mantenimiento,proximo_mantenimiento,seguro_vigente_hasta,verificacion_vigente_hasta,estado)
        VALUES (?,?,?,?,?,?,?,?,?,?)""", unidades)

    # Operadores
    operadores = [
        ('Juan Pérez Garza', '8181112233', 'FED-123456-A', fmt(today + timedelta(days=300)), 2, 'en viaje', 'Operador experimentado, 15 años'),
        ('Carlos Morales Vega', '8182223344', 'FED-234567-B', fmt(today + timedelta(days=10)), None, 'disponible', 'Licencia por vencer pronto'),
        ('Roberto Fuentes Cruz', '8183334455', 'FED-345678-C', fmt(today + timedelta(days=180)), None, 'disponible', 'Especialista en carga refrigerada'),
        ('Alejandro Torres Ríos', '8184445566', 'FED-456789-D', fmt(today + timedelta(days=400)), None, 'descanso', 'Terminó viaje ayer'),
        ('Ernesto Villanueva López', '8185556677', 'FED-567890-E', fmt(today + timedelta(days=250)), None, 'disponible', 'Nuevo ingreso, buenas referencias'),
    ]
    conn.executemany("""INSERT INTO operadores (nombre,telefono,licencia,vigencia_licencia,unidad_asignada_id,disponibilidad,observaciones)
        VALUES (?,?,?,?,?,?,?)""", operadores)

    # Viajes
    viajes = [
        (1, 'Monterrey, NL', 'CDMX, CDMX', fmt(today - timedelta(days=5)), fmt(today + timedelta(days=1)), 'Electrónica', '15 tons', 'Trailer Caja Seca', 2, 1, 28500.00, 'en ruta', 'Cliente solicita entrega antes de las 10am'),
        (2, 'Torreón, Coah', 'Guadalajara, Jal', fmt(today - timedelta(days=2)), fmt(today + timedelta(days=3)), 'Alimentos secos', '22 tons', 'Trailer Caja Seca', None, None, 18000.00, 'confirmado', 'Pendiente asignar unidad'),
        (3, 'Veracruz, Ver', 'CDMX, CDMX', fmt(today - timedelta(days=10)), fmt(today - timedelta(days=3)), 'Productos refrigerados', '18 tons', 'Trailer Refrigerado', 3, 3, 32000.00, 'entregado', 'Entregado sin novedad'),
        (1, 'CDMX, CDMX', 'Monterrey, NL', fmt(today + timedelta(days=3)), fmt(today + timedelta(days=5)), 'Maquinaria industrial', '30 tons', 'Trailer Plataforma', None, None, 45000.00, 'cotizado', 'Esperando confirmación del cliente'),
        (2, 'Torreón, Coah', 'CDMX, CDMX', fmt(today - timedelta(days=15)), fmt(today - timedelta(days=10)), 'Materiales de construcción', '25 tons', 'Trailer Plataforma', 5, 4, 22000.00, 'facturado', 'Factura emitida, pendiente pago'),
        (3, 'Veracruz, Ver', 'Puebla, Pue', fmt(today - timedelta(days=20)), fmt(today - timedelta(days=15)), 'Textiles', '12 tons', 'Trailer Caja Seca', None, 2, 16500.00, 'unidad asignada', 'Sin unidad asignada aún'),
        (1, 'Monterrey, NL', 'Guadalajara, Jal', fmt(today - timedelta(days=30)), fmt(today - timedelta(days=25)), 'Autopartes', '20 tons', 'Trailer Caja Seca', 1, 1, 26000.00, 'pagado', 'Pago recibido completo'),
        (2, 'León, Gto', 'CDMX, CDMX', fmt(today + timedelta(days=7)), fmt(today + timedelta(days=10)), 'Calzado', '8 tons', 'Trailer Caja Seca', None, None, 14000.00, 'cotizado', 'Cotización enviada al cliente'),
        (3, 'CDMX, CDMX', 'Veracruz, Ver', fmt(today - timedelta(days=8)), fmt(today - timedelta(days=4)), 'Químicos industriales', '16 tons', 'Trailer Plataforma', 2, 1, 19500.00, 'en descarga', 'En proceso de descarga en almacén'),
        (1, 'Monterrey, NL', 'Torreón, Coah', fmt(today - timedelta(days=45)), fmt(today - timedelta(days=40)), 'Bebidas', '24 tons', 'Trailer Caja Seca', 3, 3, 12000.00, 'cerrado', 'Viaje finalizado y liquidado'),
    ]
    conn.executemany("""INSERT INTO viajes (cliente_id,origen,destino,fecha_carga,fecha_entrega,tipo_carga,peso_aproximado,tipo_unidad_requerida,unidad_id,operador_id,precio_pactado,estatus,observaciones)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""", viajes)

    # Facturas
    facturas = [
        (3, 3, 32000.00, 'FAC-2026-001', fmt(today - timedelta(days=8)), fmt(today - timedelta(days=1)), 'vencida', None, 'Cliente no ha respondido'),
        (5, 2, 22000.00, 'FAC-2026-002', fmt(today - timedelta(days=12)), fmt(today - timedelta(days=5)), 'vencida', None, 'Enviado recordatorio x2'),
        (7, 1, 26000.00, 'FAC-2026-003', fmt(today - timedelta(days=26)), fmt(today - timedelta(days=6)), 'pagada', fmt(today - timedelta(days=8)), 'Pago recibido por transferencia'),
        (9, 3, 19500.00, 'FAC-2026-004', fmt(today - timedelta(days=3)), fmt(today + timedelta(days=27)), 'pendiente', None, 'Factura reciente'),
        (1, 1, 28500.00, 'FAC-2026-005', fmt(today), fmt(today + timedelta(days=30)), 'pendiente', None, 'Por emitir al finalizar viaje'),
    ]
    conn.executemany("""INSERT INTO facturas (viaje_id,cliente_id,monto,numero_factura,fecha_emision,fecha_limite_pago,estatus,fecha_pago,observaciones)
        VALUES (?,?,?,?,?,?,?,?,?)""", facturas)

    # Incidencias
    incidencias = [
        (1, 'retraso', 'Cierre de autopista por accidente en Saltillo. Retraso estimado 4 horas.', 'Juan Pérez Garza', fmt(today - timedelta(days=1)), 'media', 'abierta', None),
        (3, 'falla mecanica', 'Falla en sistema de refrigeración durante el trayecto. Se requirió asistencia técnica.', 'Roberto Fuentes Cruz', fmt(today - timedelta(days=9)), 'alta', 'resuelta', None),
        (5, 'diferencia de pago', 'Cliente reporta diferencia de $500 en factura. En revisión por administración.', 'Lic. Ana Flores', fmt(today - timedelta(days=11)), 'media', 'en proceso', None),
        (9, 'cliente no recibio', 'Almacén cerrado al llegar. Operador esperó 2 horas. Reprogramado para mañana.', 'Alejandro Torres Ríos', fmt(today - timedelta(days=4)), 'alta', 'abierta', None),
        (2, 'falta de documento', 'Falta carta porte para salir de origen. Trámite urgente requerido.', 'Administración', fmt(today), 'critica', 'abierta', None),
    ]
    conn.executemany("""INSERT INTO incidencias (viaje_id,tipo_incidencia,descripcion,responsable,fecha,prioridad,estatus,evidencia)
        VALUES (?,?,?,?,?,?,?,?)""", incidencias)

    # Tareas
    tareas = [
        ('Facturar viaje VJ-003', 'Emitir factura para viaje Veracruz-CDMX entregado', 'administracion', 'Contabilidad', fmt(today + timedelta(days=2)), 'alta', 'pendiente', 'viaje', 3),
        ('Dar seguimiento pago FAC-2026-001', 'Contactar a cliente Exportaciones del Golfo para cobro de factura vencida', 'cobranza', 'Lic. García', fmt(today), 'alta', 'en proceso', 'factura', 1),
        ('Dar seguimiento pago FAC-2026-002', 'Llamar a Distribuidora Nacional, factura vencida hace 5 días', 'cobranza', 'Lic. García', fmt(today - timedelta(days=2)), 'alta', 'pendiente', 'factura', 2),
        ('Mantenimiento T-004', 'Revisión preventiva de motor y frenos de unidad T-004', 'mantenimiento', 'Taller Interno', fmt(today + timedelta(days=3)), 'media', 'en proceso', 'unidad', 4),
        ('Tramitar carta porte VJ-006', 'Urgente: gestionar carta porte faltante para viaje 6', 'administracion', 'Depto. Documentación', fmt(today), 'critica', 'pendiente', 'viaje', 6),
        ('Renovar seguro T-004', 'El seguro de T-004 vence en 30 días. Contactar aseguradora.', 'administracion', 'Administrador', fmt(today + timedelta(days=25)), 'media', 'pendiente', 'unidad', 4),
        ('Revisión de ruta VJ-001', 'Monitorear entrega en CDMX. Coordinar con operador Juan Pérez.', 'operacion', 'Coordinador Ops', fmt(today + timedelta(days=1)), 'alta', 'en proceso', 'viaje', 1),
        ('Cotización cliente Logística del Centro', 'Preparar cotización para reactivar cuenta de cliente inactivo', 'ventas', 'Ejecutivo de Cuenta', fmt(today + timedelta(days=7)), 'baja', 'pendiente', 'cliente', 5),
        ('Verificación T-004 vencida', 'Gestionar verificación de unidad T-004 (vencida hace 10 días)', 'mantenimiento', 'Taller Interno', fmt(today + timedelta(days=1)), 'alta', 'pendiente', 'unidad', 4),
        ('Reunión de operaciones semanal', 'Revisar estado de viajes activos y asignación de unidades', 'operacion', 'Gerente Ops', fmt(today + timedelta(days=2)), 'media', 'pendiente', None, None),
    ]
    conn.executemany("""INSERT INTO tareas (titulo,descripcion,area,responsable,fecha_limite,prioridad,estatus,entidad_tipo,entidad_id)
        VALUES (?,?,?,?,?,?,?,?,?)""", tareas)

    try:
        # Tarifas de ruta
        tarifas = [
            ('Monterrey', 'CDMX', 'Trailer Caja Seca', 5000, 12.5, 940),
            ('Torreón', 'CDMX', 'Trailer Caja Seca', 4000, 10.0, 1100),
            ('Veracruz', 'CDMX', 'Trailer Refrigerado', 3500, 9.0, 450),
            ('León', 'CDMX', 'Trailer Caja Seca', 3000, 8.5, 390),
            ('Monterrey', 'Guadalajara', 'Trailer Plataforma', 4500, 11.0, 780),
        ]
        conn.executemany("INSERT INTO tarifas_ruta (origen,destino,tipo_unidad,precio_base,precio_por_km,distancia_km) VALUES (?,?,?,?,?,?)", tarifas)

        # Gastos por viaje
        gastos = [
            (1, 'caseta', 'Casetas autopista MTY-CDMX', 1850.00, '2026-05-24', 'Juan Pérez'),
            (1, 'combustible', 'Carga combustible en Saltillo', 4200.00, '2026-05-24', 'Juan Pérez'),
            (1, 'viatico', 'Viáticos operador 2 días', 800.00, '2026-05-25', 'Juan Pérez'),
            (3, 'caseta', 'Casetas Veracruz-CDMX', 1200.00, '2026-05-20', 'Roberto Fuentes'),
            (5, 'reparacion', 'Reparación llanta en carretera', 650.00, '2026-05-14', 'Alejandro Torres'),
        ]
        conn.executemany("INSERT INTO gastos_viaje (viaje_id,tipo,concepto,monto,fecha,responsable) VALUES (?,?,?,?,?,?)", gastos)

        # Liquidaciones
        liquidaciones = [
            (1, 1, 4500.00, 1500.00, 0.00, 3000.00, 'pendiente', None, 'Viaje MTY-CDMX'),
            (3, 3, 3800.00, 1000.00, 200.00, 2600.00, 'pagada', '2026-05-20', 'Pago transferencia'),
            (4, 5, 2800.00, 800.00, 0.00, 2000.00, 'pendiente', None, 'Viaje en ruta'),
        ]
        conn.executemany("INSERT INTO liquidaciones (operador_id,viaje_id,monto_acordado,anticipo,deducciones,finiquito,estatus,fecha_pago,observaciones) VALUES (?,?,?,?,?,?,?,?,?)", liquidaciones)

        # Combustible
        combustible_data = [
            (2, 1, 350.0, 22.50, 7875.0, 312500, None, '2026-05-24', 'Pemex Saltillo'),
            (3, 3, 280.0, 22.80, 6384.0, 178450, 4.2, '2026-05-20', 'Pemex Veracruz'),
            (1, 7, 320.0, 23.00, 7360.0, 245800, 3.8, '2026-04-25', 'Pemex Guadalajara'),
            (5, 5, 290.0, 22.60, 6554.0, 198500, 4.5, '2026-05-14', 'Pemex Torreón'),
            (2, 9, 310.0, 22.90, 7099.0, 312900, 4.1, '2026-05-21', 'Pemex Puebla'),
        ]
        conn.executemany("INSERT INTO combustible_reg (unidad_id,viaje_id,litros,precio_litro,monto_total,kilometraje,rendimiento,fecha,lugar) VALUES (?,?,?,?,?,?,?,?,?)", combustible_data)

        # Taller
        taller_data = [
            (4, 'correctivo', 'Cambio de aceite y filtros', 'Taller Montes', 2800.00, 425000, '2026-05-25', None, 'en proceso', 'Aceite 15W-40, filtro aceite, filtro aire', 'Unidad en taller desde hace 4 días'),
            (1, 'preventivo', 'Revisión de frenos y ajuste', 'Taller Especializado NL', 1500.00, 245200, '2026-05-01', '2026-05-02', 'terminado', 'Balatas delanteras', ''),
            (3, 'correctivo', 'Reparación sistema refrigeración', 'Taller Frío Express', 4200.00, 178200, '2026-05-09', '2026-05-10', 'terminado', 'Compresor, mangueras', 'Falla detectada durante viaje'),
        ]
        conn.executemany("INSERT INTO taller (unidad_id,tipo,descripcion,taller_nombre,costo,kilometraje,fecha_entrada,fecha_salida,estatus,refacciones,observaciones) VALUES (?,?,?,?,?,?,?,?,?,?,?)", taller_data)

        # Llantas (unidad 1)
        llantas_data = [
            (1, 'Delantera Izquierda', 'Bridgestone', 'R22.5', 'BS-001-2024', 220000, 245000, 150000, '2024-01-15', 'activa', ''),
            (1, 'Delantera Derecha', 'Bridgestone', 'R22.5', 'BS-002-2024', 220000, 245000, 150000, '2024-01-15', 'activa', ''),
            (1, 'Tracción Izq. Ext.', 'Michelin', 'X Multi', 'MI-003-2023', 160000, 245000, 200000, '2023-06-10', 'activa', 'Revisar desgaste'),
            (1, 'Tracción Izq. Int.', 'Michelin', 'X Multi', 'MI-004-2023', 160000, 245000, 200000, '2023-06-10', 'activa', ''),
            (1, 'Carreta Der. Ext.', 'Hankook', 'TH22', 'HK-005-2022', 80000, 245000, 180000, '2022-03-20', 'desgastada', 'Cambio urgente requerido'),
        ]
        conn.executemany("INSERT INTO llantas (unidad_id,posicion,marca,modelo,serie,km_instalacion,km_actual,vida_util_km,fecha_instalacion,estatus,observaciones) VALUES (?,?,?,?,?,?,?,?,?,?,?)", llantas_data)

        # Cotizaciones
        cotizaciones_data = [
            (1, 'Monterrey, NL', 'CDMX, CDMX', 'Electrónica', '18 tons', 'Trailer Caja Seca', 940, '2026-06-05', 16750.0, 16000.0, 'aceptada', 'Cliente confirma por correo'),
            (2, 'Torreón, Coah', 'Guadalajara, Jal', 'Alimentos', '22 tons', 'Trailer Caja Seca', 780, '2026-06-10', 12580.0, None, 'pendiente', 'Esperando confirmación'),
            (3, 'Veracruz, Ver', 'Puebla, Pue', 'Textiles', '10 tons', 'Trailer Caja Seca', 320, '2026-06-03', 6230.0, 6000.0, 'convertida', 'Convertida a viaje #6'),
        ]
        conn.executemany("INSERT INTO cotizaciones (cliente_id,origen,destino,tipo_carga,peso_aproximado,tipo_unidad,distancia_km,fecha_requerida,precio_sugerido,precio_final,estatus,observaciones) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", cotizaciones_data)

        # Cartas Porte
        cartas = [
            (1, 'CP-2026-001', 'Grupo Industrial Monterrey SA de CV', 'Destinatario CDMX SA', 'Equipo electrónico empacado', 15000.0, 'KGM', 285000.0, 'MXN', 'generada'),
            (3, 'CP-2026-002', 'Exportaciones del Golfo SC', 'Comercializadora CDMX', 'Productos refrigerados varios', 18000.0, 'KGM', 320000.0, 'MXN', 'borrador'),
        ]
        conn.executemany("INSERT INTO carta_porte (viaje_id,numero_folio,remitente,destinatario,descripcion_mercancia,peso_bruto,unidad_peso,valor_mercancia,moneda,estatus) VALUES (?,?,?,?,?,?,?,?,?,?)", cartas)

        conn.commit()
        print("  → Tarifas, gastos, liquidaciones, combustible, taller, llantas, cotizaciones, cartas porte cargados")
    except Exception as e:
        print(f"  → Datos adicionales omitidos (pueden ya existir): {e}")

    conn.commit()
    conn.close()
    print("Datos de prueba cargados correctamente.")
    print("  → 5 clientes, 5 unidades, 5 operadores")
    print("  → 10 viajes, 5 facturas, 5 incidencias, 10 tareas")

if __name__ == '__main__':
    seed()
