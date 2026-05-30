# TransportCRM — Sistema de Gestión para Empresas de Transporte de Tráileres

CRM operativo interno para controlar clientes, viajes, unidades, operadores, facturación, incidencias, tareas y documentos. Diseñado para correr en Raspberry Pi 5 o cualquier servidor Linux.

## Stack

- **Backend:** Python 3 + Flask
- **Base de datos:** SQLite (archivo local)
- **Frontend:** HTML + CSS + JavaScript vanilla
- **Servidor:** Flask en red local (`0.0.0.0:5000`)

---

## Instalación en Raspberry Pi 5 / Ubuntu / Debian

### 1. Dependencias del sistema

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip -y
```

### 2. Clonar o copiar el proyecto

```bash
cd ~
# Si tienes git:
git clone <url-del-repo> transport_crm
# O copia la carpeta manualmente y:
cd transport_crm
```

### 3. Crear entorno virtual e instalar dependencias

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Inicializar la base de datos

```bash
python3 init_db.py
```

### 5. Cargar datos de prueba (opcional)

```bash
python3 seed_data.py
```

### 6. Ejecutar el servidor

```bash
python3 app.py
```

El sistema queda disponible en:
- **Esta máquina:** `http://localhost:5000`
- **Red local:** `http://<IP_DEL_SERVIDOR>:5000`

Para conocer la IP del servidor:
```bash
hostname -I
```

---

## Acceso desde otra computadora o celular

1. Ambos dispositivos deben estar en la misma red WiFi o LAN.
2. Abre el navegador y entra a `http://<IP_DEL_SERVIDOR>:5000`
3. No se requiere instalación en el dispositivo cliente.

---

## Ejecutar como servicio (Raspberry Pi / Ubuntu)

Para que el sistema arranque automáticamente al encender:

```bash
sudo nano /etc/systemd/system/transportcrm.service
```

Contenido:
```ini
[Unit]
Description=TransportCRM
After=network.target

[Service]
Type=simple
User=admin
WorkingDirectory=/home/admin/transport_crm
ExecStart=/home/admin/transport_crm/venv/bin/python app.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable transportcrm
sudo systemctl start transportcrm
sudo systemctl status transportcrm
```

---

## Respaldo de la base de datos

La base de datos es un archivo SQLite en la raíz del proyecto:

```bash
# Copia simple
cp crm.db crm_backup_$(date +%Y%m%d).db

# O comprimida
sqlite3 crm.db ".backup crm_backup_$(date +%Y%m%d).db"
```

Automatizar respaldo diario:
```bash
# Agregar al crontab: crontab -e
0 2 * * * cp /home/admin/transport_crm/crm.db /home/admin/backups/crm_$(date +\%Y\%m\%d).db
```

---

## Módulos del sistema

| Módulo | Descripción |
|---|---|
| Dashboard | KPIs, alertas, tablas resumen |
| Clientes | CRUD de clientes con estatus |
| Viajes | CRUD completo con cambios de estatus y automatizaciones |
| Unidades | Control de trailers, mantenimientos y documentos |
| Operadores | Control de conductores y vigencia de licencias |
| Facturación | Emisión y seguimiento de facturas |
| Incidencias | Registro y seguimiento de problemas |
| Tareas | Gestión de tareas por área |
| Documentos | Subida y descarga de archivos |
| Asistente IA | Consultas en lenguaje natural sobre datos del sistema |

---

## Roadmap de migración a servidor

### Fase 1 — Servidor Linux dedicado (Ubuntu 24.04 LTS)

```bash
# Mismo proceso de instalación
# Agregar nginx como proxy reverso para HTTPS
sudo apt install nginx certbot python3-certbot-nginx
```

Configuración Nginx:
```nginx
server {
    listen 80;
    server_name tu-dominio.com;
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Fase 2 — PostgreSQL (reemplazar SQLite)

1. Instalar `psycopg2-binary`
2. Cambiar `database.py` para conectar a PostgreSQL
3. Migrar el esquema con `pg_dump` o herramienta de migración
4. Las consultas SQL son compatibles en su mayoría

### Fase 3 — Autenticación y roles

1. Agregar tabla `usuarios` con hash de contraseñas (`bcrypt`)
2. Implementar sesiones con `flask-login`
3. Roles: administrador, operador, ventas, solo lectura

### Fase 4 — API REST + integraciones

1. Separar backend como API REST con Flask-RESTX o FastAPI
2. Integrar WhatsApp Business API para notificaciones
3. Conectar asistente a Claude / GPT para respuestas más inteligentes
4. Webhooks para eventos del sistema

### Fase 5 — Docker y CI/CD

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

### Fase 6 — Frontend avanzado

- Migrar a React o Vue para dashboards interactivos
- Gráficas con Recharts o Chart.js
- Exportación a PDF/Excel
- App móvil PWA
