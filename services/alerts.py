import database as db
from datetime import datetime, timedelta


def get_all_alerts():
    alerts = []
    today = datetime.today().strftime('%Y-%m-%d')
    next7 = (datetime.today() + timedelta(days=7)).strftime('%Y-%m-%d')
    next15 = (datetime.today() + timedelta(days=15)).strftime('%Y-%m-%d')

    # 1. Viajes confirmados sin unidad asignada
    rows = db.query("""
        SELECT v.id, c.empresa FROM viajes v
        LEFT JOIN clientes c ON v.cliente_id=c.id
        WHERE v.estatus='confirmado' AND v.unidad_id IS NULL
    """)
    for r in rows:
        alerts.append({
            'tipo': 'warning',
            'icono': '🚛',
            'mensaje': f'Viaje #{r["id"]} ({r["empresa"]}) confirmado sin unidad asignada.',
            'link': f'/viajes/{r["id"]}/editar'
        })

    # 2. Viajes con unidad asignada pero sin operador
    rows = db.query("""
        SELECT v.id, c.empresa FROM viajes v
        LEFT JOIN clientes c ON v.cliente_id=c.id
        WHERE v.estatus IN ('confirmado','unidad asignada') AND v.unidad_id IS NOT NULL AND v.operador_id IS NULL
    """)
    for r in rows:
        alerts.append({
            'tipo': 'warning',
            'icono': '👤',
            'mensaje': f'Viaje #{r["id"]} ({r["empresa"]}) tiene unidad pero sin operador asignado.',
            'link': f'/viajes/{r["id"]}/editar'
        })

    # 3. Facturas vencidas
    rows = db.query("""
        SELECT f.id, f.numero_factura, c.empresa, f.monto FROM facturas f
        LEFT JOIN clientes c ON f.cliente_id=c.id
        WHERE f.estatus='vencida'
    """)
    for r in rows:
        alerts.append({
            'tipo': 'danger',
            'icono': '💰',
            'mensaje': f'Factura {r["numero_factura"]} de {r["empresa"]} VENCIDA — ${r["monto"]:,.2f}',
            'link': f'/facturacion/{r["id"]}/editar'
        })

    # 4. Unidades con mantenimiento en los próximos 7 días
    rows = db.query("""
        SELECT id, numero_economico, proximo_mantenimiento FROM unidades
        WHERE proximo_mantenimiento IS NOT NULL
          AND proximo_mantenimiento <= ? AND proximo_mantenimiento >= ?
    """, (next7, today))
    for r in rows:
        alerts.append({
            'tipo': 'warning',
            'icono': '🔧',
            'mensaje': f'Unidad {r["numero_economico"]} tiene mantenimiento el {r["proximo_mantenimiento"]}.',
            'link': f'/unidades/{r["id"]}/editar'
        })

    # 5. Operadores con licencia por vencer en 15 días
    rows = db.query("""
        SELECT id, nombre, vigencia_licencia FROM operadores
        WHERE vigencia_licencia IS NOT NULL
          AND vigencia_licencia <= ? AND vigencia_licencia >= ?
    """, (next15, today))
    for r in rows:
        alerts.append({
            'tipo': 'warning',
            'icono': '📋',
            'mensaje': f'Licencia de {r["nombre"]} vence el {r["vigencia_licencia"]}.',
            'link': f'/operadores/{r["id"]}/editar'
        })

    # 6. Incidencias críticas abiertas
    rows = db.query("""
        SELECT i.id, i.tipo_incidencia, v.id as viaje_id FROM incidencias i
        LEFT JOIN viajes v ON i.viaje_id=v.id
        WHERE i.prioridad='critica' AND i.estatus='abierta'
    """)
    for r in rows:
        alerts.append({
            'tipo': 'danger',
            'icono': '🚨',
            'mensaje': f'Incidencia CRÍTICA #{r["id"]} ({r["tipo_incidencia"]}) abierta en viaje #{r["viaje_id"]}.',
            'link': f'/incidencias/{r["id"]}/editar'
        })

    # 7. Viajes entregados sin facturar
    rows = db.query("""
        SELECT v.id, c.empresa FROM viajes v
        LEFT JOIN clientes c ON v.cliente_id=c.id
        WHERE v.estatus='entregado'
          AND NOT EXISTS (SELECT 1 FROM facturas f WHERE f.viaje_id=v.id)
    """)
    for r in rows:
        alerts.append({
            'tipo': 'info',
            'icono': '📄',
            'mensaje': f'Viaje #{r["id"]} ({r["empresa"]}) entregado sin factura emitida.',
            'link': f'/facturacion/nuevo?viaje_id={r["id"]}'
        })

    return alerts
