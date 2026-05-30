import database as db
from datetime import datetime, timedelta


def consultar(pregunta: str) -> str:
    q = pregunta.lower().strip()
    today = datetime.today().strftime('%Y-%m-%d')
    next15 = (datetime.today() + timedelta(days=15)).strftime('%Y-%m-%d')

    # Viajes pendientes de facturar
    if any(k in q for k in ['facturar', 'sin factura', 'pendiente de factura']):
        rows = db.query("""
            SELECT v.id, c.empresa, v.origen, v.destino, v.precio_pactado, v.estatus
            FROM viajes v LEFT JOIN clientes c ON v.cliente_id=c.id
            WHERE v.estatus='entregado'
              AND NOT EXISTS (SELECT 1 FROM facturas f WHERE f.viaje_id=v.id)
            ORDER BY v.fecha_entrega
        """)
        if not rows:
            return "✅ No hay viajes pendientes de facturar."
        lines = [f"📄 **{len(rows)} viaje(s) entregado(s) sin factura:**\n"]
        for r in rows:
            lines.append(f"• Viaje #{r['id']} — {r['empresa']} | {r['origen']} → {r['destino']} | ${r['precio_pactado']:,.2f}")
        return "\n".join(lines)

    # Unidades disponibles
    if any(k in q for k in ['unidad', 'unidades', 'trailer', 'trailers', 'disponible']):
        rows = db.query("""
            SELECT id, numero_economico, placas, tipo_unidad, capacidad
            FROM unidades WHERE estado='disponible' ORDER BY numero_economico
        """)
        if not rows:
            return "⚠️ No hay unidades disponibles en este momento."
        lines = [f"🚛 **{len(rows)} unidad(es) disponible(s):**\n"]
        for r in rows:
            lines.append(f"• {r['numero_economico']} — {r['tipo_unidad']} | Placas: {r['placas']} | Cap: {r['capacidad']}")
        return "\n".join(lines)

    # Facturas vencidas
    if any(k in q for k in ['vencida', 'vencidas', 'cobrar', 'deuda', 'pendiente de pago']):
        rows = db.query("""
            SELECT f.id, f.numero_factura, c.empresa, f.monto, f.fecha_limite_pago
            FROM facturas f LEFT JOIN clientes c ON f.cliente_id=c.id
            WHERE f.estatus='vencida' ORDER BY f.fecha_limite_pago
        """)
        if not rows:
            return "✅ No hay facturas vencidas."
        total = sum(r['monto'] for r in rows)
        lines = [f"💰 **{len(rows)} factura(s) vencida(s) — Total: ${total:,.2f}:**\n"]
        for r in rows:
            lines.append(f"• {r['numero_factura']} — {r['empresa']} | ${r['monto']:,.2f} | Límite: {r['fecha_limite_pago']}")
        return "\n".join(lines)

    # Operadores con licencia por vencer
    if any(k in q for k in ['licencia', 'licencias', 'vencer', 'operador', 'operadores']):
        rows = db.query("""
            SELECT id, nombre, licencia, vigencia_licencia, disponibilidad
            FROM operadores
            WHERE vigencia_licencia IS NOT NULL AND vigencia_licencia <= ?
            ORDER BY vigencia_licencia
        """, (next15,))
        if not rows:
            rows_all = db.query("SELECT id, nombre, licencia, vigencia_licencia, disponibilidad FROM operadores ORDER BY nombre")
            lines = ["👤 **Todos los operadores:**\n"]
            for r in rows_all:
                lines.append(f"• {r['nombre']} — Licencia: {r['licencia']} | Vigencia: {r['vigencia_licencia']} | {r['disponibilidad']}")
            return "\n".join(lines)
        lines = [f"⚠️ **{len(rows)} operador(es) con licencia próxima a vencer (15 días):**\n"]
        for r in rows:
            lines.append(f"• {r['nombre']} — Licencia: {r['licencia']} | Vence: {r['vigencia_licencia']}")
        return "\n".join(lines)

    # Incidencias abiertas
    if any(k in q for k in ['incidencia', 'incidencias', 'problema', 'problemas', 'reporte']):
        rows = db.query("""
            SELECT i.id, i.tipo_incidencia, i.prioridad, i.descripcion, v.id as viaje_id
            FROM incidencias i LEFT JOIN viajes v ON i.viaje_id=v.id
            WHERE i.estatus='abierta' ORDER BY
              CASE i.prioridad WHEN 'critica' THEN 1 WHEN 'alta' THEN 2 WHEN 'media' THEN 3 ELSE 4 END
        """)
        if not rows:
            return "✅ No hay incidencias abiertas."
        lines = [f"🚨 **{len(rows)} incidencia(s) abierta(s):**\n"]
        for r in rows:
            lines.append(f"• #{r['id']} [{r['prioridad'].upper()}] {r['tipo_incidencia']} — Viaje #{r['viaje_id']}: {r['descripcion'][:80]}...")
        return "\n".join(lines)

    # Viajes sin unidad asignada
    if any(k in q for k in ['sin unidad', 'sin asignar', 'no tienen unidad']):
        rows = db.query("""
            SELECT v.id, c.empresa, v.origen, v.destino, v.estatus
            FROM viajes v LEFT JOIN clientes c ON v.cliente_id=c.id
            WHERE v.unidad_id IS NULL AND v.estatus NOT IN ('cotizado','cerrado','cancelado')
            ORDER BY v.fecha_carga
        """)
        if not rows:
            return "✅ Todos los viajes activos tienen unidad asignada."
        lines = [f"🚛 **{len(rows)} viaje(s) sin unidad asignada:**\n"]
        for r in rows:
            lines.append(f"• Viaje #{r['id']} — {r['empresa']} | {r['origen']} → {r['destino']} | Estado: {r['estatus']}")
        return "\n".join(lines)

    # Viajes activos
    if any(k in q for k in ['viaje activo', 'viajes activos', 'en ruta', 'activos', 'en curso']):
        rows = db.query("""
            SELECT v.id, c.empresa, v.origen, v.destino, v.estatus, v.fecha_entrega
            FROM viajes v LEFT JOIN clientes c ON v.cliente_id=c.id
            WHERE v.estatus NOT IN ('cerrado','cancelado','pagado')
            ORDER BY v.fecha_carga DESC
        """)
        if not rows:
            return "No hay viajes activos actualmente."
        lines = [f"🗺️ **{len(rows)} viaje(s) activo(s):**\n"]
        for r in rows:
            lines.append(f"• #{r['id']} [{r['estatus']}] {r['empresa']} | {r['origen']} → {r['destino']} | Entrega: {r['fecha_entrega']}")
        return "\n".join(lines)

    # Tareas por área
    for area in ['administracion', 'administración', 'mantenimiento', 'operacion', 'operación', 'ventas', 'cobranza', 'direccion', 'dirección']:
        area_norm = area.replace('ó', 'o').replace('ó', 'o').replace('ión', 'ion')
        if area_norm in q or area in q:
            rows = db.query("""
                SELECT titulo, prioridad, estatus, fecha_limite, responsable
                FROM tareas WHERE area=? AND estatus IN ('pendiente','en proceso')
                ORDER BY CASE prioridad WHEN 'critica' THEN 1 WHEN 'alta' THEN 2 WHEN 'media' THEN 3 ELSE 4 END
            """, (area_norm,))
            if not rows:
                return f"✅ No hay tareas pendientes para {area_norm}."
            lines = [f"✅ **Tareas de {area_norm} ({len(rows)}):**\n"]
            for r in rows:
                lines.append(f"• [{r['prioridad']}] {r['titulo']} — {r['estatus']} | Límite: {r['fecha_limite']}")
            return "\n".join(lines)

    # Clientes activos
    if any(k in q for k in ['cliente', 'clientes', 'activo']):
        rows = db.query("""
            SELECT empresa, contacto, telefono, estatus FROM clientes
            WHERE estatus='activo' ORDER BY empresa
        """)
        if not rows:
            return "No hay clientes activos registrados."
        lines = [f"🏢 **{len(rows)} cliente(s) activo(s):**\n"]
        for r in rows:
            lines.append(f"• {r['empresa']} — {r['contacto']} | {r['telefono']}")
        return "\n".join(lines)

    # Resumen general
    if any(k in q for k in ['resumen', 'estado', 'situacion', 'situación', 'hola', 'ayuda', 'que puedo']):
        v_activos = db.query("SELECT COUNT(*) as c FROM viajes WHERE estatus NOT IN ('cerrado','cancelado','pagado')", one=True)['c']
        u_disponibles = db.query("SELECT COUNT(*) as c FROM unidades WHERE estado='disponible'", one=True)['c']
        f_vencidas = db.query("SELECT COUNT(*) as c FROM facturas WHERE estatus='vencida'", one=True)['c']
        i_abiertas = db.query("SELECT COUNT(*) as c FROM incidencias WHERE estatus='abierta'", one=True)['c']
        t_pendientes = db.query("SELECT COUNT(*) as c FROM tareas WHERE estatus IN ('pendiente','en proceso')", one=True)['c']
        return (
            f"📊 **Resumen operativo al {today}:**\n\n"
            f"• 🗺️ Viajes activos: {v_activos}\n"
            f"• 🚛 Unidades disponibles: {u_disponibles}\n"
            f"• 💰 Facturas vencidas: {f_vencidas}\n"
            f"• 🚨 Incidencias abiertas: {i_abiertas}\n"
            f"• ✅ Tareas pendientes: {t_pendientes}\n\n"
            "Puedes preguntar sobre viajes, unidades, facturas, operadores, incidencias o tareas."
        )

    return (
        "🤖 No entendí tu pregunta. Puedes preguntarme:\n\n"
        "• ¿Qué viajes están pendientes de facturar?\n"
        "• ¿Qué unidades están disponibles?\n"
        "• ¿Qué facturas están vencidas?\n"
        "• ¿Qué operadores tienen licencia próxima a vencer?\n"
        "• ¿Qué incidencias están abiertas?\n"
        "• ¿Qué viajes no tienen unidad asignada?\n"
        "• ¿Qué viajes están activos?\n"
        "• ¿Qué tareas tiene administración?\n"
        "• ¿Qué tareas tiene mantenimiento?\n"
        "• Dame un resumen del sistema"
    )
