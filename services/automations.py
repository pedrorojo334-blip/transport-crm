import database as db
from datetime import datetime, timedelta


def _tarea_existe(titulo_like, entidad_tipo, entidad_id):
    row = db.query("""
        SELECT id FROM tareas
        WHERE titulo LIKE ? AND entidad_tipo=? AND entidad_id=?
          AND estatus IN ('pendiente','en proceso')
        LIMIT 1
    """, (f'%{titulo_like}%', entidad_tipo, entidad_id), one=True)
    return row is not None


def on_viaje_entregado(viaje_id):
    """Crea tarea de facturación cuando un viaje pasa a 'entregado'."""
    if _tarea_existe('Facturar viaje', 'viaje', viaje_id):
        return
    fecha_limite = (datetime.today() + timedelta(days=2)).strftime('%Y-%m-%d')
    db.execute("""
        INSERT INTO tareas (titulo, descripcion, area, prioridad, estatus, entidad_tipo, entidad_id, fecha_limite)
        VALUES (?, ?, 'administracion', 'alta', 'pendiente', 'viaje', ?, ?)
    """, (f'Facturar viaje #{viaje_id}', f'El viaje #{viaje_id} fue entregado. Emitir factura al cliente.', viaje_id, fecha_limite))


def on_viaje_facturado(viaje_id):
    """Crea tarea de cobranza cuando un viaje pasa a 'facturado'."""
    if _tarea_existe('Dar seguimiento al pago', 'viaje', viaje_id):
        return
    fecha_limite = (datetime.today() + timedelta(days=5)).strftime('%Y-%m-%d')
    db.execute("""
        INSERT INTO tareas (titulo, descripcion, area, prioridad, estatus, entidad_tipo, entidad_id, fecha_limite)
        VALUES (?, ?, 'cobranza', 'media', 'pendiente', 'viaje', ?, ?)
    """, (f'Dar seguimiento al pago — viaje #{viaje_id}', f'El viaje #{viaje_id} fue facturado. Confirmar recepción y dar seguimiento al pago.', viaje_id, fecha_limite))


def on_incidencia_critica(incidencia_id, viaje_id):
    """Crea tarea para dirección cuando hay incidencia crítica abierta."""
    if _tarea_existe('Atender incidencia crítica', 'incidencia', incidencia_id):
        return
    fecha_limite = datetime.today().strftime('%Y-%m-%d')
    db.execute("""
        INSERT INTO tareas (titulo, descripcion, area, prioridad, estatus, entidad_tipo, entidad_id, fecha_limite)
        VALUES (?, ?, 'direccion', 'critica', 'pendiente', 'incidencia', ?, ?)
    """, (f'Atender incidencia crítica #{incidencia_id}', f'Incidencia crítica detectada en viaje #{viaje_id}. Revisión inmediata requerida.', incidencia_id, fecha_limite))


def on_mantenimiento_proximo(unidad_id, numero_economico, fecha_mantenimiento):
    """Crea tarea de mantenimiento cuando una unidad tiene mantenimiento próximo."""
    if _tarea_existe('Mantenimiento preventivo', 'unidad', unidad_id):
        return
    db.execute("""
        INSERT INTO tareas (titulo, descripcion, area, prioridad, estatus, entidad_tipo, entidad_id, fecha_limite)
        VALUES (?, ?, 'mantenimiento', 'alta', 'pendiente', 'unidad', ?, ?)
    """, (f'Mantenimiento preventivo — {numero_economico}', f'La unidad {numero_economico} tiene mantenimiento programado para {fecha_mantenimiento}.', unidad_id, fecha_mantenimiento))


def actualizar_facturas_vencidas():
    """Marca facturas como vencidas si la fecha límite de pago ya pasó."""
    today = datetime.today().strftime('%Y-%m-%d')
    db.execute("""
        UPDATE facturas SET estatus='vencida', updated_at=datetime('now','localtime')
        WHERE estatus='pendiente' AND fecha_limite_pago < ?
    """, (today,))


def run_all_automations():
    """Ejecuta todas las automatizaciones periódicas."""
    actualizar_facturas_vencidas()
    today = datetime.today().strftime('%Y-%m-%d')
    next7 = (datetime.today() + timedelta(days=7)).strftime('%Y-%m-%d')

    # Mantenimientos próximos
    unidades = db.query("""
        SELECT id, numero_economico, proximo_mantenimiento FROM unidades
        WHERE proximo_mantenimiento IS NOT NULL
          AND proximo_mantenimiento <= ? AND proximo_mantenimiento >= ?
    """, (next7, today))
    for u in unidades:
        on_mantenimiento_proximo(u['id'], u['numero_economico'], u['proximo_mantenimiento'])

    # Incidencias críticas abiertas
    incidencias = db.query("""
        SELECT id, viaje_id FROM incidencias
        WHERE prioridad='critica' AND estatus='abierta'
    """)
    for i in incidencias:
        on_incidencia_critica(i['id'], i['viaje_id'])
