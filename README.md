# ServiGo — V5 Final

Aplicación web de servicios locales desarrollada con Django. Conecta clientes con técnicos aprobados, permite solicitar y cotizar trabajos, coordinar citas, conversar durante el servicio, realizar pagos de demostración y consultar comprobantes PDF.

> **Importante:** esta entrega es un entorno académico/de demostración. Las opciones Tarjeta, Yappy y Efectivo locales no procesan dinero real. PayPal usa el entorno Sandbox oficial. El RUC y los datos comerciales impresos en la factura son ficticios; el PDF indica expresamente que no es una factura fiscal.

## Novedades de V5

- Checkout reorganizado para mostrar resumen, importe y referencia antes de confirmar.
- Tarjeta demo: formulario con titular, número, vencimiento y CVV. Los campos se validan en el servidor y **no se almacenan**. Utiliza exclusivamente datos de prueba; nunca introduzcas una tarjeta real en este formulario.
- Efectivo: aviso visible y confirmación obligatoria indicando que el técnico no lleva más de B/. 50.00 en cambio.
- Premium de $6 y $11 por 30 días: solo PayPal Sandbox, tarjeta demo y Yappy demo. El efectivo está bloqueado tanto en la interfaz como en el servidor.
- Identidad visual renovada con isotipo ServiGo (S + herramienta) en el checkout, Premium y facturas.
- Mapa interactivo con pines Leaflet/OpenStreetMap para técnicos aprobados que tengan latitud y longitud registradas. Los pines representan ubicaciones aproximadas, no seguimiento en tiempo real.
- Facturas PDF con imagen de marca, folio, fecha, cliente, detalle, referencia, dirección comercial de Ciudad de David, Chiriquí, Panamá, y RUC claramente marcado como ficticio.
- Desarrollo local por HTTP normal (`http://127.0.0.1:8000/`). Las llamadas de servidor a PayPal continúan usando HTTPS. No se utiliza certificado autofirmado local.
- Dependencias declaradas en `requirements.txt`; configuración de ejemplo en `.env.example`.

## Funcionalidades incluidas

### Cuentas y técnicos
- Registro, inicio/cierre de sesión, perfil, foto, teléfono, dirección y cambio de contraseña.
- Solicitud de cuenta técnica con documentos y revisión administrativa.
- Estados de revisión y retroalimentación para correcciones.
- Categorías y perfiles públicos de técnicos aprobados.
- Coordenadas para mostrar ubicaciones aproximadas en el mapa.

### Servicios y agenda
- Catálogo con búsqueda y filtros.
- Solicitudes con descripción, dirección, fecha preferida y adjuntos.
- Cotizaciones de técnicos aprobados y aceptación por el cliente.
- Estados del servicio, agenda/disponibilidad, cancelaciones e historial.
- Reseñas y calificaciones después de completar el trabajo.

### Comunidad y comunicación
- Publicaciones, preguntas, consejos, respuestas, votos y moderación.
- Chat privado cliente–técnico asociado a la solicitud y disponible durante el ciclo activo del servicio.
- Centro de soporte con tickets y preguntas frecuentes.
- Notificaciones asociadas a eventos del servicio y pagos.

### Operación, pagos y facturación
- Panel de indicadores y administración con permisos según roles.
- Pagos locales simulados para tarjeta, Yappy y efectivo.
- Integración PayPal Sandbox mediante API REST (OAuth 2.0, Orders v2 y captura en servidor).
- Suscripciones Premium de 30 días por $6 y $11.
- Facturas PDF generadas al solicitarlas; no se guarda un PDF estático.

## Requisitos

- Windows 10/11 (instrucciones PowerShell incluidas).
- Python 3.12 recomendado.
- pip.
- Conexión a Internet para Tailwind CDN, mapa Leaflet/OpenStreetMap y PayPal Sandbox.

Dependencias Python: Django 5.2, Pillow, ReportLab, Requests, python-dotenv y django-extensions. Las versiones están declaradas en `requirements.txt`.

## Instalación en Windows (PowerShell)

Abre PowerShell dentro de la carpeta que contiene `manage.py` y ejecuta:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si PowerShell bloquea la activación del entorno, ejecuta solo para esa ventana:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Configuración de `.env`

Copia `.env.example` con el nombre `.env` en la misma carpeta que `manage.py`. Completa las variables:

```env
DJANGO_SECRET_KEY=una-clave-larga-y-aleatoria
DJANGO_DEBUG=1
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

PAYPAL_MODE=sandbox
PAYPAL_CLIENT_ID=TU_CLIENT_ID_SANDBOX
PAYPAL_CLIENT_SECRET=TU_CLIENT_SECRET_SANDBOX
PAYPAL_RETURN_BASE_URL=
```

Las credenciales se obtienen en el panel de desarrolladores de PayPal, dentro de la aplicación Sandbox. No compartas `PAYPAL_CLIENT_SECRET`, no lo publiques en Git y no lo envíes por chat. Si alguna credencial real o Sandbox se compartió en un ZIP, repositorio o conversación, revócala y genera otra desde PayPal.

`PAYPAL_RETURN_BASE_URL` se deja vacío para que Django construya el retorno desde la dirección local utilizada. Para desarrollo, utiliza `http://127.0.0.1:8000/`. PayPal utiliza HTTPS en sus propios endpoints y checkout; eso no obliga a servir el sitio Django local mediante HTTPS.

## Base de datos y migraciones

La entrega conserva `db.sqlite3`, las migraciones existentes y la carpeta `media/` del ZIP de origen. Antes de actualizar un proyecto que ya contiene datos, realiza una copia de seguridad de `db.sqlite3` y `media/`.

Ejecuta:

```powershell
python manage.py check
python manage.py migrate
```

No borres la base de datos ni las migraciones para actualizar la aplicación. Si Django informa de una migración pendiente, revisa el estado antes de modificar nada:

```powershell
python manage.py showmigrations
```

## Datos de demostración (opcional)

Si deseas crear los registros de ejemplo incluidos por los comandos de la aplicación:

```powershell
python manage.py seed_community
python manage.py seed_stage4
```

Los comandos son opcionales y deben ejecutarse solo si quieres datos de demostración en esa base. Revisa el propio comando y las cuentas que crea antes de ejecutarlo en una base que ya utilizas.

## Ejecutar la aplicación

```powershell
python manage.py runserver
```

Abre exactamente esta dirección (con `http`, no `https`):

- Inicio: http://127.0.0.1:8000/
- Catálogo: http://127.0.0.1:8000/catalog/
- Comunidad: http://127.0.0.1:8000/comunidad/
- Solicitudes: http://127.0.0.1:8000/solicitudes/
- Premium: http://127.0.0.1:8000/etapa4/premium/
- Mapa: http://127.0.0.1:8000/etapa4/mapa-tecnicos/
- Administración: http://127.0.0.1:8000/admin/

Para crear un administrador nuevo:

```powershell
python manage.py createsuperuser
```

## Registrar coordenadas para el mapa

El mapa dibuja un pin por cada técnico que esté aprobado y tenga latitud y longitud dentro del territorio panameño. Si un técnico no tiene coordenadas, no se inventa una ubicación. El administrador puede registrar coordenadas aproximadas en el perfil del técnico desde el panel de administración. No se expone la dirección residencial ni se presenta como ubicación GPS en tiempo real.

## Pagos: alcance y funcionamiento

- **PayPal Sandbox:** inicia una orden en la API oficial de PayPal, redirige al checkout alojado por PayPal y confirma/captura la orden en el servidor. Usa cuentas Sandbox de comprador para probar.
- **Tarjeta local:** formulario demostrativo. No es una pasarela bancaria y no cobra. No introduzcas datos reales; los campos no se guardan.
- **Yappy local:** identificador de prueba, sin débito real.
- **Efectivo:** se registra como demostración y exige aceptar el aviso de cambio máximo de B/. 50.00.
- **Premium:** efectivo no disponible. PayPal Sandbox, tarjeta demo y Yappy demo.

Para una operación real con tarjeta se requiere contratar/configurar un proveedor de pagos que tokenice y procese los datos de forma certificada. No se deben manejar números reales de tarjeta o CVV en una aplicación de demostración.

## Facturas

Los PDF se generan al momento de la descarga. Incluyen identidad visual ServiGo, dirección comercial de demostración en Ciudad de David, Chiriquí, Panamá, y un RUC ficticio. No son documentos fiscales ni sustituyen una factura autorizada por la autoridad tributaria.

## Producción

No publiques el servidor de desarrollo. En producción configura `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS` con tu dominio, una `DJANGO_SECRET_KEY` privada, HTTPS válido, cookies seguras, servidor WSGI/ASGI, base de datos y almacenamiento adecuados. Configura `PAYPAL_MODE=live` únicamente con credenciales Live cuando exista un despliegue real y revisado. No uses el servidor `runserver` como servidor público.
