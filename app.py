import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, jsonify
from werkzeug.utils import secure_filename
import config
import database as db
from services import alerts as alert_service, automations, assistant

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)

# ── Jinja2 filters for status badges ──

def _badge(text, css_class):
    return f'<span class="badge badge-{css_class}">{text}</span>'

@app.template_filter('badge_cliente')
def badge_cliente(v):
    m = {'prospecto': 'gray', 'activo': 'green', 'inactivo': 'red'}
    return _badge(v, m.get(v, 'gray'))

@app.template_filter('badge_unidad')
def badge_unidad(v):
    m = {'disponible': 'green', 'en viaje': 'blue', 'mantenimiento': 'yellow', 'fuera de servicio': 'red'}
    return _badge(v, m.get(v, 'gray'))

@app.template_filter('badge_operador')
def badge_operador(v):
    m = {'disponible': 'green', 'en viaje': 'blue', 'descanso': 'yellow', 'no disponible': 'red'}
    return _badge(v, m.get(v, 'gray'))

@app.template_filter('badge_viaje')
def badge_viaje(v):
    m = {
        'cotizado': 'gray', 'confirmado': 'blue', 'unidad asignada': 'purple',
        'en carga': 'yellow', 'en ruta': 'blue', 'en descarga': 'orange',
        'entregado': 'green', 'facturado': 'teal', 'pagado': 'green',
        'cerrado': 'gray', 'cancelado': 'red'
    }
    return _badge(v, m.get(v, 'gray'))

@app.template_filter('badge_factura')
def badge_factura(v):
    m = {'pendiente': 'yellow', 'vencida': 'red', 'pagada': 'green', 'cancelada': 'gray'}
    return _badge(v, m.get(v, 'gray'))

@app.template_filter('badge_prioridad')
def badge_prioridad(v):
    m = {'baja': 'green', 'media': 'yellow', 'alta': 'orange', 'critica': 'red'}
    return _badge(v, m.get(v, 'gray'))

@app.template_filter('badge_estatus_inc')
def badge_estatus_inc(v):
    m = {'abierta': 'red', 'en proceso': 'yellow', 'resuelta': 'green', 'cerrada': 'gray'}
    return _badge(v, m.get(v, 'gray'))

@app.template_filter('badge_tarea')
def badge_tarea(v):
    m = {'pendiente': 'yellow', 'en proceso': 'blue', 'completada': 'green', 'cancelada': 'gray'}
    return _badge(v, m.get(v, 'gray'))

# ── Context processor for templates ──
@app.context_processor
def inject_globals():
    from datetime import datetime, timedelta
    today = datetime.today().strftime('%Y-%m-%d')
    today_7 = (datetime.today() + timedelta(days=7)).strftime('%Y-%m-%d')
    today_15 = (datetime.today() + timedelta(days=15)).strftime('%Y-%m-%d')
    return dict(today=today, today_7=today_7, today_15=today_15)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS


def get_form(key, default=''):
    return request.form.get(key, default).strip()


# ──────────────────────────── DASHBOARD ────────────────────────────

@app.route('/')
def dashboard():
    automations.run_all_automations()
    kpis = {
        'viajes_activos': db.query("SELECT COUNT(*) c FROM viajes WHERE estatus NOT IN ('cerrado','cancelado','pagado')", one=True)['c'],
        'viajes_sin_factura': db.query("SELECT COUNT(*) c FROM viajes v WHERE v.estatus='entregado' AND NOT EXISTS (SELECT 1 FROM facturas f WHERE f.viaje_id=v.id)", one=True)['c'],
        'unidades_disponibles': db.query("SELECT COUNT(*) c FROM unidades WHERE estado='disponible'", one=True)['c'],
        'unidades_mantenimiento': db.query("SELECT COUNT(*) c FROM unidades WHERE estado='mantenimiento'", one=True)['c'],
        'facturas_vencidas': db.query("SELECT COUNT(*) c FROM facturas WHERE estatus='vencida'", one=True)['c'],
        'incidencias_abiertas': db.query("SELECT COUNT(*) c FROM incidencias WHERE estatus='abierta'", one=True)['c'],
        'tareas_pendientes': db.query("SELECT COUNT(*) c FROM tareas WHERE estatus IN ('pendiente','en proceso')", one=True)['c'],
    }
    ultimos_viajes = db.query("""
        SELECT v.*, c.empresa cliente_nombre FROM viajes v
        LEFT JOIN clientes c ON v.cliente_id=c.id
        ORDER BY v.created_at DESC LIMIT 8
    """)
    facturas_vencidas_list = db.query("""
        SELECT f.*, c.empresa cliente_nombre FROM facturas f
        LEFT JOIN clientes c ON f.cliente_id=c.id
        WHERE f.estatus='vencida' ORDER BY f.fecha_limite_pago LIMIT 5
    """)
    tareas_urgentes = db.query("""
        SELECT * FROM tareas WHERE estatus IN ('pendiente','en proceso')
          AND prioridad IN ('alta','critica')
        ORDER BY CASE prioridad WHEN 'critica' THEN 1 ELSE 2 END, fecha_limite LIMIT 5
    """)
    incidencias_list = db.query("""
        SELECT i.*, v.origen, v.destino FROM incidencias i
        LEFT JOIN viajes v ON i.viaje_id=v.id
        WHERE i.estatus='abierta'
        ORDER BY CASE i.prioridad WHEN 'critica' THEN 1 WHEN 'alta' THEN 2 WHEN 'media' THEN 3 ELSE 4 END LIMIT 5
    """)
    alertas = alert_service.get_all_alerts()
    return render_template('dashboard.html', kpis=kpis, ultimos_viajes=ultimos_viajes,
        facturas_vencidas_list=facturas_vencidas_list, tareas_urgentes=tareas_urgentes,
        incidencias_list=incidencias_list, alertas=alertas)


# ──────────────────────────── CLIENTES ────────────────────────────

@app.route('/clientes')
def clientes():
    buscar = request.args.get('q', '')
    if buscar:
        rows = db.query("SELECT * FROM clientes WHERE empresa LIKE ? OR contacto LIKE ? OR rfc LIKE ? ORDER BY empresa",
                        (f'%{buscar}%', f'%{buscar}%', f'%{buscar}%'))
    else:
        rows = db.query("SELECT * FROM clientes ORDER BY empresa")
    return render_template('clientes.html', clientes=rows, buscar=buscar)


@app.route('/clientes/nuevo', methods=['GET', 'POST'])
def clientes_nuevo():
    if request.method == 'POST':
        empresa = get_form('empresa')
        if not empresa:
            flash('El nombre de empresa es obligatorio.', 'danger')
            return render_template('clientes_form.html', cliente=None, titulo='Nuevo cliente')
        db.execute("""INSERT INTO clientes (empresa,contacto,telefono,correo,rfc,direccion,rutas_frecuentes,observaciones,estatus)
            VALUES (?,?,?,?,?,?,?,?,?)""",
            (empresa, get_form('contacto'), get_form('telefono'), get_form('correo'),
             get_form('rfc'), get_form('direccion'), get_form('rutas_frecuentes'),
             get_form('observaciones'), get_form('estatus') or 'prospecto'))
        flash('Cliente creado correctamente.', 'success')
        return redirect(url_for('clientes'))
    return render_template('clientes_form.html', cliente=None, titulo='Nuevo cliente')


@app.route('/clientes/<int:id>/editar', methods=['GET', 'POST'])
def clientes_editar(id):
    cliente = db.query("SELECT * FROM clientes WHERE id=?", (id,), one=True)
    if not cliente:
        flash('Cliente no encontrado.', 'danger')
        return redirect(url_for('clientes'))
    if request.method == 'POST':
        empresa = get_form('empresa')
        if not empresa:
            flash('El nombre de empresa es obligatorio.', 'danger')
            return render_template('clientes_form.html', cliente=cliente, titulo='Editar cliente')
        db.execute("""UPDATE clientes SET empresa=?,contacto=?,telefono=?,correo=?,rfc=?,
            direccion=?,rutas_frecuentes=?,observaciones=?,estatus=?,
            updated_at=datetime('now','localtime') WHERE id=?""",
            (empresa, get_form('contacto'), get_form('telefono'), get_form('correo'),
             get_form('rfc'), get_form('direccion'), get_form('rutas_frecuentes'),
             get_form('observaciones'), get_form('estatus'), id))
        flash('Cliente actualizado.', 'success')
        return redirect(url_for('clientes'))
    return render_template('clientes_form.html', cliente=cliente, titulo='Editar cliente')


@app.route('/clientes/<int:id>/eliminar', methods=['POST'])
def clientes_eliminar(id):
    db.execute("DELETE FROM clientes WHERE id=?", (id,))
    flash('Cliente eliminado.', 'success')
    return redirect(url_for('clientes'))


# ──────────────────────────── UNIDADES ────────────────────────────

@app.route('/unidades')
def unidades():
    rows = db.query("SELECT * FROM unidades ORDER BY numero_economico")
    return render_template('unidades.html', unidades=rows)


@app.route('/unidades/nuevo', methods=['GET', 'POST'])
def unidades_nuevo():
    if request.method == 'POST':
        numero = get_form('numero_economico')
        if not numero:
            flash('El número económico es obligatorio.', 'danger')
            return render_template('unidades_form.html', unidad=None, titulo='Nueva unidad')
        db.execute("""INSERT INTO unidades (numero_economico,placas,tipo_unidad,capacidad,kilometraje,
            ultimo_mantenimiento,proximo_mantenimiento,seguro_vigente_hasta,verificacion_vigente_hasta,estado)
            VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (numero, get_form('placas'), get_form('tipo_unidad'), get_form('capacidad'),
             get_form('kilometraje') or 0, get_form('ultimo_mantenimiento') or None,
             get_form('proximo_mantenimiento') or None, get_form('seguro_vigente_hasta') or None,
             get_form('verificacion_vigente_hasta') or None, get_form('estado') or 'disponible'))
        flash('Unidad registrada.', 'success')
        return redirect(url_for('unidades'))
    return render_template('unidades_form.html', unidad=None, titulo='Nueva unidad')


@app.route('/unidades/<int:id>/editar', methods=['GET', 'POST'])
def unidades_editar(id):
    unidad = db.query("SELECT * FROM unidades WHERE id=?", (id,), one=True)
    if not unidad:
        flash('Unidad no encontrada.', 'danger')
        return redirect(url_for('unidades'))
    if request.method == 'POST':
        db.execute("""UPDATE unidades SET numero_economico=?,placas=?,tipo_unidad=?,capacidad=?,
            kilometraje=?,ultimo_mantenimiento=?,proximo_mantenimiento=?,seguro_vigente_hasta=?,
            verificacion_vigente_hasta=?,estado=?,updated_at=datetime('now','localtime') WHERE id=?""",
            (get_form('numero_economico'), get_form('placas'), get_form('tipo_unidad'),
             get_form('capacidad'), get_form('kilometraje') or 0,
             get_form('ultimo_mantenimiento') or None, get_form('proximo_mantenimiento') or None,
             get_form('seguro_vigente_hasta') or None, get_form('verificacion_vigente_hasta') or None,
             get_form('estado'), id))
        flash('Unidad actualizada.', 'success')
        return redirect(url_for('unidades'))
    return render_template('unidades_form.html', unidad=unidad, titulo='Editar unidad')


@app.route('/unidades/<int:id>/eliminar', methods=['POST'])
def unidades_eliminar(id):
    db.execute("DELETE FROM unidades WHERE id=?", (id,))
    flash('Unidad eliminada.', 'success')
    return redirect(url_for('unidades'))


# ──────────────────────────── OPERADORES ────────────────────────────

@app.route('/operadores')
def operadores():
    rows = db.query("""
        SELECT o.*, u.numero_economico unidad_nombre FROM operadores o
        LEFT JOIN unidades u ON o.unidad_asignada_id=u.id ORDER BY o.nombre
    """)
    return render_template('operadores.html', operadores=rows)


@app.route('/operadores/nuevo', methods=['GET', 'POST'])
def operadores_nuevo():
    unidades_list = db.query("SELECT id, numero_economico FROM unidades WHERE estado='disponible' ORDER BY numero_economico")
    if request.method == 'POST':
        nombre = get_form('nombre')
        if not nombre:
            flash('El nombre es obligatorio.', 'danger')
            return render_template('operadores_form.html', operador=None, unidades=unidades_list, titulo='Nuevo operador')
        uid = get_form('unidad_asignada_id') or None
        db.execute("""INSERT INTO operadores (nombre,telefono,licencia,vigencia_licencia,unidad_asignada_id,disponibilidad,observaciones)
            VALUES (?,?,?,?,?,?,?)""",
            (nombre, get_form('telefono'), get_form('licencia'), get_form('vigencia_licencia') or None,
             uid, get_form('disponibilidad') or 'disponible', get_form('observaciones')))
        flash('Operador registrado.', 'success')
        return redirect(url_for('operadores'))
    return render_template('operadores_form.html', operador=None, unidades=unidades_list, titulo='Nuevo operador')


@app.route('/operadores/<int:id>/editar', methods=['GET', 'POST'])
def operadores_editar(id):
    operador = db.query("SELECT * FROM operadores WHERE id=?", (id,), one=True)
    if not operador:
        flash('Operador no encontrado.', 'danger')
        return redirect(url_for('operadores'))
    unidades_list = db.query("SELECT id, numero_economico FROM unidades ORDER BY numero_economico")
    if request.method == 'POST':
        uid = get_form('unidad_asignada_id') or None
        db.execute("""UPDATE operadores SET nombre=?,telefono=?,licencia=?,vigencia_licencia=?,
            unidad_asignada_id=?,disponibilidad=?,observaciones=?,updated_at=datetime('now','localtime') WHERE id=?""",
            (get_form('nombre'), get_form('telefono'), get_form('licencia'),
             get_form('vigencia_licencia') or None, uid,
             get_form('disponibilidad'), get_form('observaciones'), id))
        flash('Operador actualizado.', 'success')
        return redirect(url_for('operadores'))
    return render_template('operadores_form.html', operador=operador, unidades=unidades_list, titulo='Editar operador')


@app.route('/operadores/<int:id>/eliminar', methods=['POST'])
def operadores_eliminar(id):
    db.execute("DELETE FROM operadores WHERE id=?", (id,))
    flash('Operador eliminado.', 'success')
    return redirect(url_for('operadores'))


# ──────────────────────────── VIAJES ────────────────────────────

@app.route('/viajes')
def viajes():
    estatus_filter = request.args.get('estatus', '')
    buscar = request.args.get('q', '')
    sql = """SELECT v.*, c.empresa cliente_nombre, u.numero_economico unidad_nombre,
             o.nombre operador_nombre FROM viajes v
             LEFT JOIN clientes c ON v.cliente_id=c.id
             LEFT JOIN unidades u ON v.unidad_id=u.id
             LEFT JOIN operadores o ON v.operador_id=o.id
             WHERE 1=1"""
    params = []
    if estatus_filter:
        sql += " AND v.estatus=?"
        params.append(estatus_filter)
    if buscar:
        sql += " AND (c.empresa LIKE ? OR v.origen LIKE ? OR v.destino LIKE ?)"
        params += [f'%{buscar}%', f'%{buscar}%', f'%{buscar}%']
    sql += " ORDER BY v.created_at DESC"
    rows = db.query(sql, params)
    estatuses = ['cotizado','confirmado','unidad asignada','en carga','en ruta','en descarga',
                 'entregado','facturado','pagado','cerrado','cancelado']
    return render_template('viajes.html', viajes=rows, estatuses=estatuses,
                           estatus_filter=estatus_filter, buscar=buscar)


@app.route('/viajes/nuevo', methods=['GET', 'POST'])
def viajes_nuevo():
    clientes_list = db.query("SELECT id, empresa FROM clientes WHERE estatus='activo' ORDER BY empresa")
    unidades_list = db.query("SELECT id, numero_economico, tipo_unidad FROM unidades ORDER BY numero_economico")
    operadores_list = db.query("SELECT id, nombre FROM operadores ORDER BY nombre")
    if request.method == 'POST':
        cid = get_form('cliente_id')
        if not cid:
            flash('El cliente es obligatorio.', 'danger')
            return render_template('viajes_form.html', viaje=None, clientes=clientes_list,
                                   unidades=unidades_list, operadores=operadores_list, titulo='Nuevo viaje')
        uid = get_form('unidad_id') or None
        oid = get_form('operador_id') or None
        precio = get_form('precio_pactado') or None
        viaje_id = db.execute("""INSERT INTO viajes (cliente_id,origen,destino,fecha_carga,fecha_entrega,
            tipo_carga,peso_aproximado,tipo_unidad_requerida,unidad_id,operador_id,precio_pactado,estatus,observaciones)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (cid, get_form('origen'), get_form('destino'), get_form('fecha_carga') or None,
             get_form('fecha_entrega') or None, get_form('tipo_carga'), get_form('peso_aproximado'),
             get_form('tipo_unidad_requerida'), uid, oid, precio,
             get_form('estatus') or 'cotizado', get_form('observaciones')))
        flash('Viaje creado.', 'success')
        return redirect(url_for('viajes'))
    return render_template('viajes_form.html', viaje=None, clientes=clientes_list,
                           unidades=unidades_list, operadores=operadores_list, titulo='Nuevo viaje')


@app.route('/viajes/<int:id>/editar', methods=['GET', 'POST'])
def viajes_editar(id):
    viaje = db.query("SELECT * FROM viajes WHERE id=?", (id,), one=True)
    if not viaje:
        flash('Viaje no encontrado.', 'danger')
        return redirect(url_for('viajes'))
    clientes_list = db.query("SELECT id, empresa FROM clientes ORDER BY empresa")
    unidades_list = db.query("SELECT id, numero_economico, tipo_unidad FROM unidades ORDER BY numero_economico")
    operadores_list = db.query("SELECT id, nombre FROM operadores ORDER BY nombre")
    if request.method == 'POST':
        nuevo_estatus = get_form('estatus')
        uid = get_form('unidad_id') or None
        oid = get_form('operador_id') or None
        precio = get_form('precio_pactado') or None
        db.execute("""UPDATE viajes SET cliente_id=?,origen=?,destino=?,fecha_carga=?,fecha_entrega=?,
            tipo_carga=?,peso_aproximado=?,tipo_unidad_requerida=?,unidad_id=?,operador_id=?,
            precio_pactado=?,estatus=?,observaciones=?,updated_at=datetime('now','localtime') WHERE id=?""",
            (get_form('cliente_id'), get_form('origen'), get_form('destino'),
             get_form('fecha_carga') or None, get_form('fecha_entrega') or None,
             get_form('tipo_carga'), get_form('peso_aproximado'), get_form('tipo_unidad_requerida'),
             uid, oid, precio, nuevo_estatus, get_form('observaciones'), id))
        # Automatizaciones al cambiar estatus
        if nuevo_estatus == 'entregado':
            automations.on_viaje_entregado(id)
        elif nuevo_estatus == 'facturado':
            automations.on_viaje_facturado(id)
        flash('Viaje actualizado.', 'success')
        return redirect(url_for('viajes'))
    return render_template('viajes_form.html', viaje=viaje, clientes=clientes_list,
                           unidades=unidades_list, operadores=operadores_list, titulo='Editar viaje')


@app.route('/viajes/<int:id>/eliminar', methods=['POST'])
def viajes_eliminar(id):
    db.execute("DELETE FROM viajes WHERE id=?", (id,))
    flash('Viaje eliminado.', 'success')
    return redirect(url_for('viajes'))


# ──────────────────────────── DOCUMENTOS ────────────────────────────

@app.route('/documentos')
def documentos():
    rows = db.query("SELECT * FROM documentos ORDER BY created_at DESC")
    return render_template('documentos.html', documentos=rows)


@app.route('/documentos/nuevo', methods=['GET', 'POST'])
def documentos_nuevo():
    viajes_list = db.query("SELECT id, origen, destino FROM viajes ORDER BY id DESC")
    if request.method == 'POST':
        if 'archivo' not in request.files:
            flash('Debes seleccionar un archivo.', 'danger')
            return render_template('documentos_form.html', viajes=viajes_list)
        file = request.files['archivo']
        if file.filename == '':
            flash('No se seleccionó archivo.', 'danger')
            return render_template('documentos_form.html', viajes=viajes_list)
        if not allowed_file(file.filename):
            flash('Tipo de archivo no permitido. Usa: pdf, jpg, jpeg, png, docx, xlsx', 'danger')
            return render_template('documentos_form.html', viajes=viajes_list)
        filename = secure_filename(file.filename)
        file.save(os.path.join(config.UPLOAD_FOLDER, filename))
        db.execute("""INSERT INTO documentos (tipo_documento,entidad_tipo,entidad_id,nombre_archivo,
            ruta_archivo,fecha_carga,observaciones) VALUES (?,?,?,?,?,date('now'),?)""",
            (get_form('tipo_documento'), get_form('entidad_tipo'),
             get_form('entidad_id') or None, filename, filename, get_form('observaciones')))
        flash('Documento cargado.', 'success')
        return redirect(url_for('documentos'))
    return render_template('documentos_form.html', viajes=viajes_list)


@app.route('/documentos/<int:id>/eliminar', methods=['POST'])
def documentos_eliminar(id):
    doc = db.query("SELECT * FROM documentos WHERE id=?", (id,), one=True)
    if doc:
        ruta = os.path.join(config.UPLOAD_FOLDER, doc['ruta_archivo'])
        if os.path.exists(ruta):
            os.remove(ruta)
        db.execute("DELETE FROM documentos WHERE id=?", (id,))
    flash('Documento eliminado.', 'success')
    return redirect(url_for('documentos'))


@app.route('/documentos/<int:id>/descargar')
def documentos_descargar(id):
    doc = db.query("SELECT * FROM documentos WHERE id=?", (id,), one=True)
    if not doc:
        flash('Documento no encontrado.', 'danger')
        return redirect(url_for('documentos'))
    return send_from_directory(config.UPLOAD_FOLDER, doc['ruta_archivo'], as_attachment=True)


# ──────────────────────────── INCIDENCIAS ────────────────────────────

@app.route('/incidencias')
def incidencias():
    rows = db.query("""
        SELECT i.*, v.origen, v.destino FROM incidencias i
        LEFT JOIN viajes v ON i.viaje_id=v.id
        ORDER BY CASE i.prioridad WHEN 'critica' THEN 1 WHEN 'alta' THEN 2 WHEN 'media' THEN 3 ELSE 4 END,
                 i.created_at DESC
    """)
    return render_template('incidencias.html', incidencias=rows)


@app.route('/incidencias/nuevo', methods=['GET', 'POST'])
def incidencias_nuevo():
    viajes_list = db.query("SELECT id, origen, destino, estatus FROM viajes WHERE estatus NOT IN ('cerrado','cancelado') ORDER BY id DESC")
    if request.method == 'POST':
        vid = get_form('viaje_id') or None
        prioridad = get_form('prioridad') or 'media'
        inc_id = db.execute("""INSERT INTO incidencias (viaje_id,tipo_incidencia,descripcion,responsable,
            fecha,prioridad,estatus,evidencia) VALUES (?,?,?,?,?,?,?,?)""",
            (vid, get_form('tipo_incidencia'), get_form('descripcion'), get_form('responsable'),
             get_form('fecha') or None, prioridad, get_form('estatus') or 'abierta',
             get_form('evidencia') or None))
        if prioridad == 'critica' and get_form('estatus') == 'abierta' and vid:
            automations.on_incidencia_critica(inc_id, vid)
        flash('Incidencia registrada.', 'success')
        return redirect(url_for('incidencias'))
    return render_template('incidencias_form.html', incidencia=None, viajes=viajes_list, titulo='Nueva incidencia')


@app.route('/incidencias/<int:id>/editar', methods=['GET', 'POST'])
def incidencias_editar(id):
    incidencia = db.query("SELECT * FROM incidencias WHERE id=?", (id,), one=True)
    if not incidencia:
        flash('Incidencia no encontrada.', 'danger')
        return redirect(url_for('incidencias'))
    viajes_list = db.query("SELECT id, origen, destino FROM viajes ORDER BY id DESC")
    if request.method == 'POST':
        vid = get_form('viaje_id') or None
        db.execute("""UPDATE incidencias SET viaje_id=?,tipo_incidencia=?,descripcion=?,responsable=?,
            fecha=?,prioridad=?,estatus=?,evidencia=?,updated_at=datetime('now','localtime') WHERE id=?""",
            (vid, get_form('tipo_incidencia'), get_form('descripcion'), get_form('responsable'),
             get_form('fecha') or None, get_form('prioridad'), get_form('estatus'),
             get_form('evidencia') or None, id))
        flash('Incidencia actualizada.', 'success')
        return redirect(url_for('incidencias'))
    return render_template('incidencias_form.html', incidencia=incidencia, viajes=viajes_list, titulo='Editar incidencia')


@app.route('/incidencias/<int:id>/eliminar', methods=['POST'])
def incidencias_eliminar(id):
    db.execute("DELETE FROM incidencias WHERE id=?", (id,))
    flash('Incidencia eliminada.', 'success')
    return redirect(url_for('incidencias'))


# ──────────────────────────── FACTURACIÓN ────────────────────────────

@app.route('/facturacion')
def facturacion():
    rows = db.query("""
        SELECT f.*, c.empresa cliente_nombre, v.origen, v.destino FROM facturas f
        LEFT JOIN clientes c ON f.cliente_id=c.id
        LEFT JOIN viajes v ON f.viaje_id=v.id
        ORDER BY f.created_at DESC
    """)
    return render_template('facturacion.html', facturas=rows)


@app.route('/facturacion/nuevo', methods=['GET', 'POST'])
def facturacion_nuevo():
    clientes_list = db.query("SELECT id, empresa FROM clientes WHERE estatus='activo' ORDER BY empresa")
    viajes_list = db.query("SELECT id, origen, destino, precio_pactado, cliente_id FROM viajes WHERE estatus IN ('entregado','facturado') ORDER BY id DESC")
    viaje_id_pre = request.args.get('viaje_id')
    if request.method == 'POST':
        cid = get_form('cliente_id')
        if not cid:
            flash('El cliente es obligatorio.', 'danger')
            return render_template('facturacion_form.html', factura=None, clientes=clientes_list, viajes=viajes_list, titulo='Nueva factura')
        vid = get_form('viaje_id') or None
        monto = get_form('monto') or None
        db.execute("""INSERT INTO facturas (viaje_id,cliente_id,monto,numero_factura,fecha_emision,
            fecha_limite_pago,estatus,observaciones) VALUES (?,?,?,?,?,?,?,?)""",
            (vid, cid, monto, get_form('numero_factura'), get_form('fecha_emision') or None,
             get_form('fecha_limite_pago') or None, get_form('estatus') or 'pendiente',
             get_form('observaciones')))
        if vid:
            db.execute("UPDATE viajes SET estatus='facturado', updated_at=datetime('now','localtime') WHERE id=? AND estatus='entregado'", (vid,))
            automations.on_viaje_facturado(vid)
        flash('Factura creada.', 'success')
        return redirect(url_for('facturacion'))
    return render_template('facturacion_form.html', factura=None, clientes=clientes_list,
                           viajes=viajes_list, titulo='Nueva factura', viaje_id_pre=viaje_id_pre)


@app.route('/facturacion/<int:id>/editar', methods=['GET', 'POST'])
def facturacion_editar(id):
    factura = db.query("SELECT * FROM facturas WHERE id=?", (id,), one=True)
    if not factura:
        flash('Factura no encontrada.', 'danger')
        return redirect(url_for('facturacion'))
    clientes_list = db.query("SELECT id, empresa FROM clientes ORDER BY empresa")
    viajes_list = db.query("SELECT id, origen, destino FROM viajes ORDER BY id DESC")
    if request.method == 'POST':
        nuevo_estatus = get_form('estatus')
        fecha_pago = get_form('fecha_pago') or None
        if nuevo_estatus == 'pagada' and not fecha_pago:
            from datetime import datetime
            fecha_pago = datetime.today().strftime('%Y-%m-%d')
        db.execute("""UPDATE facturas SET viaje_id=?,cliente_id=?,monto=?,numero_factura=?,
            fecha_emision=?,fecha_limite_pago=?,estatus=?,fecha_pago=?,observaciones=?,
            updated_at=datetime('now','localtime') WHERE id=?""",
            (get_form('viaje_id') or None, get_form('cliente_id'), get_form('monto') or None,
             get_form('numero_factura'), get_form('fecha_emision') or None,
             get_form('fecha_limite_pago') or None, nuevo_estatus, fecha_pago,
             get_form('observaciones'), id))
        if nuevo_estatus == 'pagada' and factura['viaje_id']:
            db.execute("UPDATE viajes SET estatus='pagado', updated_at=datetime('now','localtime') WHERE id=?",
                       (factura['viaje_id'],))
        flash('Factura actualizada.', 'success')
        return redirect(url_for('facturacion'))
    return render_template('facturacion_form.html', factura=factura, clientes=clientes_list,
                           viajes=viajes_list, titulo='Editar factura', viaje_id_pre=None)


@app.route('/facturacion/<int:id>/eliminar', methods=['POST'])
def facturacion_eliminar(id):
    db.execute("DELETE FROM facturas WHERE id=?", (id,))
    flash('Factura eliminada.', 'success')
    return redirect(url_for('facturacion'))


# ──────────────────────────── TAREAS ────────────────────────────

@app.route('/tareas')
def tareas():
    area_filter = request.args.get('area', '')
    sql = "SELECT * FROM tareas WHERE 1=1"
    params = []
    if area_filter:
        sql += " AND area=?"
        params.append(area_filter)
    sql += """ ORDER BY CASE estatus WHEN 'en proceso' THEN 1 WHEN 'pendiente' THEN 2 ELSE 3 END,
               CASE prioridad WHEN 'critica' THEN 1 WHEN 'alta' THEN 2 WHEN 'media' THEN 3 ELSE 4 END,
               fecha_limite"""
    rows = db.query(sql, params)
    areas = ['operacion','administracion','mantenimiento','ventas','cobranza','direccion']
    return render_template('tareas.html', tareas=rows, areas=areas, area_filter=area_filter)


@app.route('/tareas/nuevo', methods=['GET', 'POST'])
def tareas_nuevo():
    if request.method == 'POST':
        titulo = get_form('titulo')
        if not titulo:
            flash('El título es obligatorio.', 'danger')
            return render_template('tareas_form.html', tarea=None, titulo='Nueva tarea')
        db.execute("""INSERT INTO tareas (titulo,descripcion,area,responsable,fecha_limite,
            prioridad,estatus,entidad_tipo,entidad_id) VALUES (?,?,?,?,?,?,?,?,?)""",
            (titulo, get_form('descripcion'), get_form('area'), get_form('responsable'),
             get_form('fecha_limite') or None, get_form('prioridad') or 'media',
             get_form('estatus') or 'pendiente',
             get_form('entidad_tipo') or None, get_form('entidad_id') or None))
        flash('Tarea creada.', 'success')
        return redirect(url_for('tareas'))
    return render_template('tareas_form.html', tarea=None, titulo='Nueva tarea')


@app.route('/tareas/<int:id>/editar', methods=['GET', 'POST'])
def tareas_editar(id):
    tarea = db.query("SELECT * FROM tareas WHERE id=?", (id,), one=True)
    if not tarea:
        flash('Tarea no encontrada.', 'danger')
        return redirect(url_for('tareas'))
    if request.method == 'POST':
        db.execute("""UPDATE tareas SET titulo=?,descripcion=?,area=?,responsable=?,fecha_limite=?,
            prioridad=?,estatus=?,entidad_tipo=?,entidad_id=?,updated_at=datetime('now','localtime') WHERE id=?""",
            (get_form('titulo'), get_form('descripcion'), get_form('area'), get_form('responsable'),
             get_form('fecha_limite') or None, get_form('prioridad'), get_form('estatus'),
             get_form('entidad_tipo') or None, get_form('entidad_id') or None, id))
        flash('Tarea actualizada.', 'success')
        return redirect(url_for('tareas'))
    return render_template('tareas_form.html', tarea=tarea, titulo='Editar tarea')


@app.route('/tareas/<int:id>/eliminar', methods=['POST'])
def tareas_eliminar(id):
    db.execute("DELETE FROM tareas WHERE id=?", (id,))
    flash('Tarea eliminada.', 'success')
    return redirect(url_for('tareas'))


# ──────────────────────────── ASISTENTE ────────────────────────────

@app.route('/asistente')
def asistente():
    return render_template('asistente.html')


@app.route('/asistente/consultar', methods=['POST'])
def asistente_consultar():
    pregunta = request.json.get('pregunta', '').strip()
    if not pregunta:
        return jsonify({'respuesta': 'Escribe una pregunta.'})
    respuesta = assistant.consultar(pregunta)
    return jsonify({'respuesta': respuesta})


# ──────────────────────────── API ────────────────────────────

@app.route('/api/alertas')
def api_alertas():
    return jsonify(alert_service.get_all_alerts())


if __name__ == '__main__':
    import init_db
    init_db  # ensure tables exist at startup
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
