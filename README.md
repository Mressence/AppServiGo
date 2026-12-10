# ServiGo!! — V4 / Etapa 4

Aplicación web desarrollada con Django para conectar clientes con profesionales, facilitar la contratación de servicios y ofrecer un espacio comunitario para compartir preguntas y consejos sobre mantenimiento, reparaciones y mejoras del hogar.

La aplicación utiliza SQLite para la persistencia de datos y una interfaz web con Tailwind CSS.

## Funcionalidades

### Cuentas y perfiles
- Registro de usuarios e inicio y cierre de sesión.
- Perfil personal con nombre, correo electrónico, teléfono, dirección y fotografía.
- Cambio de contraseña.
- Roles de usuario, técnico y administrador.

### Técnicos profesionales
- Solicitud para convertirse en técnico.
- Envío de documentos PDF e imágenes.
- Revisión administrativa de las solicitudes.
- Estados de revisión, aprobación y rechazo.
- Retroalimentación para corregir y reenviar solicitudes.
- Restricción de las funciones profesionales hasta obtener la aprobación.

### Catálogo de servicios
- Exploración de los servicios disponibles.
- Búsqueda por texto.
- Filtros por categoría.
- Consulta de perfiles de técnicos aprobados.

### Solicitudes y cotizaciones
- Creación de solicitudes con descripción, dirección y fecha preferida.
- Adjuntos y evidencias de la solicitud.
- Envío de cotizaciones por técnicos aprobados.
- Revisión y aceptación de cotizaciones por parte del cliente.
- Asignación del técnico seleccionado.
- Seguimiento del estado del servicio.
- Reseñas y calificaciones de técnicos después de completar un servicio.

### Comunidad ServiGo!!
- Publicaciones organizadas por categorías.
- Búsqueda y filtrado de publicaciones.
- Creación de preguntas y consejos por parte de los usuarios.
- Respuestas a las publicaciones.
- Votos para identificar contenido útil.
- Reportes de contenido que requiere revisión.
- Moderación de publicaciones, respuestas y reportes.
- Publicaciones iniciales de demostración identificadas como tales.

Las publicaciones y respuestas nuevas pueden quedar pendientes de aprobación antes de hacerse visibles, según las reglas de moderación implementadas.

### Administración
- Gestión de usuarios y roles.
- Revisión de solicitudes para convertirse en técnico.
- Gestión de servicios y solicitudes.
- Administración y moderación de la comunidad.

## Tecnologías

- Python 3.12+
- Django 5.2
- SQLite
- Pillow
- ReportLab (PDF)
- Requests (PayPal REST API)
- python-dotenv (carga de variables desde `.env`)
- HTML, CSS y Tailwind CSS

## Requisitos previos

- Python compatible con Django 5.2.
- pip.
- Git, si se desea clonar el repositorio.

El proyecto carga las variables de `.env` automáticamente mediante `python-dotenv`. Para producción también puedes definirlas en el entorno del servidor:

```powershell
$env:DJANGO_SECRET_KEY = "una-clave-aleatoria-larga"
$env:DJANGO_DEBUG = "0"
$env:DJANGO_ALLOWED_HOSTS = "tu-dominio.com"
```

No uses la clave de desarrollo como fallback en producción.

## Instalación limpia en Windows PowerShell

Desde la carpeta del proyecto que contiene `manage.py`, ejecuta:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Aplica las migraciones del proyecto:

```powershell
python manage.py migrate
```

Crea una cuenta de administrador:

```powershell
python manage.py createsuperuser
```

Comprueba la configuración e inicia el servidor:

```powershell
python manage.py check
python manage.py runserver
```

Abre la aplicación en:

- Inicio: http://127.0.0.1:8000/
- Catálogo: http://127.0.0.1:8000/catalog/
- Comunidad: http://127.0.0.1:8000/comunidad/
- Solicitudes: http://127.0.0.1:8000/solicitudes/
- Administración: http://127.0.0.1:8000/admin/

## Instalación en un entorno existente

Si ya tienes una instalación con datos, activa el entorno virtual correspondiente e instala las dependencias:

```powershell
python -m pip install -r requirements.txt
# En desarrollo local usa DJANGO_DEBUG=1 en .env
# Copia .env.example como .env y completa las variables privadas
python manage.py check
python manage.py makemigrations
python manage.py migrate
```

Antes de actualizar, realiza una copia de seguridad de `db.sqlite3`, `media/` y de los archivos de migración relevantes.

No elimines la base de datos ni las migraciones existentes para resolver errores. Revisa primero el estado de las migraciones.

## Preparar la comunidad

La aplicación incluye un comando para crear categorías y publicaciones iniciales de demostración:

```powershell
python manage.py seed_community
```

Ejecuta este comando después de aplicar las migraciones y crear al menos una cuenta administradora.

El comando puede ejecutarse nuevamente para comprobar si existen publicaciones iniciales; las publicaciones que ya existen no deberían duplicarse.



## Etapa 4 — herramientas de operación, comunidad y pagos demo

### Incluye
- Panel de indicadores limitado a usuarios staff, superusuario y roles ADMINISTRADOR/DESARROLLADOR. El rol desarrollador se agrega sin sustituir los roles existentes.
- Chat privado cliente–técnico asociado a solicitud, disponible durante Aceptada, Programada y En ejecución; se cierra al completar/cancelar. Adjuntos PDF/imágenes (5 MB).
- Centro de soporte con tickets, respuestas y FAQ administrables desde Django Admin.
- Pagos demostrativos para Yappy, tarjeta, efectivo y PayPal Sandbox mediante la API REST oficial Orders v2 (OAuth 2.0, creación de orden, checkout alojado y captura verificada por servidor). No se almacena número de tarjeta ni se realiza cobro real.
- Planes Premium simulados por 30 días: $6 y $11, con badge 👑 en navegación y catálogo cuando hay suscripción activa.
- Preferencias: tema, vista compacta, reducción de movimiento, recordatorios, privacidad del teléfono, contacto preferido y avisos.
- Checkout diferenciado: PayPal redirige al checkout oficial Sandbox por API REST; Yappy, tarjeta y efectivo permanecen como métodos demostrativos locales. No se guardan credenciales ni datos de tarjeta.
- Mapa de Panamá embebido y enlaces de Google Maps a ubicaciones aproximadas de técnicos; no requiere API Key.
- Datos demo: seis perfiles en David, Ciudad de Panamá, Chitré, Santiago, Colón y La Chorrera, con agenda semanal lunes-viernes 8:00–17:00 y sábado 9:00–13:00.
- Privacidad de citas: solo superusuario consulta citas de terceros completas; clientes y técnicos ajenos no ven la identidad de las partes.
- Solo superusuario puede elevar cuentas a ADMINISTRADOR/DESARROLLADOR o conceder privilegios staff/superuser desde Django Admin.

### Datos de demostración
Tras migrar, ejecuta:

```powershell
python manage.py seed_stage4
```

Cuentas de muestra: `tecnico_demo1` ... `tecnico_demo6`, `cliente_demo1` ... `cliente_demo3`.
Contraseña inicial para todas: `DemoServiGo!2026`. Cambia estas contraseñas y elimina los usuarios de demo antes de exponer el sitio en Internet.

### PayPal
PayPal Sandbox utiliza la API REST oficial de PayPal (OAuth 2.0 + Orders v2): ServiGo crea la orden, redirige al checkout alojado por PayPal, recibe el retorno y captura la orden desde el servidor. Se valida estado COMPLETED, moneda USD e importe antes de marcar el pago aprobado. Requiere credenciales propias en .env.

### Instalación/actualización Etapa 4

```powershell
python -m pip install -r requirements.txt
# En desarrollo local usa DJANGO_DEBUG=1 en .env
# Copia .env.example como .env y completa las variables privadas
python manage.py check
python manage.py migrate
python manage.py seed_stage4
python manage.py runserver
```

Migrations nuevas: `accounts/0004_user_developer_role.py`, `technicians/0006_technicianprofile_coordinates.py` y `stage4/0001_initial.py`, `stage4/0004_paypal_order_fields.py` y `billing/0002_invoice_payment_link.py`.
Backup antes de migrar una base existente: copia `db.sqlite3` y `media/`.

## URLs principales

| Ruta | Función |
|---|---|
| `/` | Página de inicio |
| `/accounts/registro/` | Registro |
| `/accounts/login/` | Inicio de sesión |
| `/accounts/perfil/` | Perfil personal |
| `/accounts/cambiar-password/` | Cambio de contraseña |
| `/technicians/solicitud/` | Solicitud para ser técnico |
| `/technicians/solicitud/estado/` | Estado de la solicitud técnica |
| `/catalog/` | Catálogo de servicios |
| `/solicitudes/` | Listado de solicitudes |
| `/solicitudes/nueva/` | Crear una solicitud de servicio |
| `/comunidad/` | Comunidad ServiGo!! |
| `/comunidad/nueva/` | Crear una publicación |
| `/comunidad/moderacion/` | Moderación de la comunidad |
| `/admin/` | Administración de Django |
| `/etapa4/panel/` | Panel de indicadores |
| `/etapa4/premium/` | Planes Premium |
| `/etapa4/mapa-tecnicos/` | Mapa de técnicos |
| `/etapa4/soporte/` | Tickets de soporte |
| `/etapa4/faq/` | Preguntas frecuentes |
| `/etapa4/preferencias/` | Preferencias de usuario |

Las rutas pueden variar si se modifican las configuraciones de URL del proyecto.

## Flujo de los servicios

1. Una persona se registra con el rol de usuario.
2. Desde su perfil puede solicitar convertirse en técnico.
3. La solicitud técnica pasa por revisión administrativa.
4. Los técnicos aprobados pueden acceder a las funciones profesionales disponibles.
5. El cliente crea una solicitud de servicio y proporciona la información necesaria.
6. Los técnicos aprobados presentan sus cotizaciones.
7. El cliente selecciona una cotización y se asigna el técnico correspondiente.
8. El servicio avanza por los estados permitidos hasta su finalización.
9. El cliente puede calificar al técnico una vez completado el servicio.

## Flujo de la comunidad

1. Los usuarios consultan las publicaciones aprobadas.
2. Los usuarios autenticados pueden crear publicaciones y responder.
3. Las publicaciones y respuestas nuevas se someten a revisión cuando así lo establece la aplicación.
4. Los usuarios pueden votar por contenido útil y reportar publicaciones.
5. Los moderadores revisan el contenido pendiente y los reportes.
6. Las publicaciones iniciales de demostración se identifican mediante el campo `is_seed`.

## Archivos y almacenamiento

- `db.sqlite3`: base de datos local de desarrollo.
- `media/`: archivos subidos por los usuarios.
- `static/`: recursos estáticos del proyecto, si corresponde.
- `requirements.txt`: dependencias de Python.
- `manage.py`: herramienta de administración de Django.

Las carpetas de migraciones de cada aplicación deben conservarse en el repositorio.

## Seguridad y despliegue

La configuración local está destinada al desarrollo y las pruebas.

Antes de publicar la aplicación en internet:

- Configura `DEBUG = False`.
- Establece `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` según el dominio utilizado.
- Guarda `SECRET_KEY` y otras credenciales en variables de entorno.
- Configura HTTPS y un servidor de despliegue adecuado.
- Revisa los permisos de acceso a documentos, evidencias y fotografías.
- Configura almacenamiento persistente y copias de seguridad.
- No publiques bases de datos con información personal ni documentos privados.

El servidor de desarrollo de Django no debe utilizarse como servidor de producción.

## Estado del proyecto

ServiGo!! V3 integra cuentas, perfiles profesionales, catálogo de servicios, solicitudes individuales, cotizaciones, agenda, disponibilidad, cancelaciones, trazabilidad, notificaciones y facturación PDF, además de la comunidad con herramientas de moderación.

## ServiGo V3 — agenda, disponibilidad y notificaciones

La versión V3 conserva las aplicaciones existentes y añade:

- Solicitudes vinculadas a un único técnico seleccionado por el cliente.
- Calendario público de disponibilidad del técnico; los días libres aparecen en verde y las citas ocupadas se muestran sin exponer datos de otros clientes.
- Selección de fecha y horario desde el calendario público del técnico. El cliente pasa directamente al formulario para explicar el trabajo y enviar la solicitud al profesional elegido. En el formulario general, los horarios también se cargan al elegir técnico y fecha.
- Los horarios seleccionados se muestran como reservas provisionales en naranja mientras se cotiza; las citas confirmadas se muestran como ocupadas. No se exponen los datos de otros clientes.
- Horarios semanales, bloqueos por ausencias y validación de conflictos tanto al solicitar como al aceptar/programar una cita.
- Al aceptar una cotización con fecha y hora solicitadas, la cita se crea automáticamente. Si todavía no hay fecha, el cliente puede abrir el calendario del mismo técnico desde el detalle del servicio y seleccionar el día.
- Citas, confirmación, reprogramación, cancelación con motivo e historial de cambios.
- Notificaciones separadas para cliente y técnico sobre solicitudes, cotizaciones, aceptación, citas, reprogramaciones, cancelaciones y estados del trabajo.
- El calendario personal muestra tanto las citas como las solicitudes con un horario provisional, para que cliente y técnico puedan seguir el proceso.
- Facturas PDF generadas en memoria al pulsar descargar mediante ReportLab. El archivo PDF no se guarda en `media/`.

### Migraciones nuevas

- `technicians/0005_availability.py`
- `service_requests/0003_appointments_requested_times_history.py`
- `billing/0001_initial.py`
- `notifications/0001_initial.py`

Instala las dependencias y aplica las migraciones con `pip install -r requirements.txt` y `python manage.py migrate`.

### Módulos adicionales del proyecto final

La aplicación `fieldservice` agrega registro histórico de equipos, checklists técnicos configurables por servicio, garantías y reclamos, y un centro de ayuda con artículos y votos únicos. Las operaciones se controlan en vistas y modelos; las nuevas tablas se crean mediante migraciones Django (no editar SQLite manualmente). Para usar las herramientas administrativas, inicia sesión con un usuario que tenga rol Administrador/Desarrollador o sea superusuario. Los checklists se crean en **Modulos → Configurar listas técnicas**; los artículos en **Modulos → Administrar artículos**.


## Historial consolidado V3 y V4



1. **Calendario público del técnico**
   - El cliente abre el perfil del profesional aprobado y entra a su calendario.
   - Los días verdes indican que queda al menos un horario disponible.
   - Las citas ocupadas se muestran en rojo y las solicitudes con horario provisional en naranja.
   - Al seleccionar una fecha se abre el formulario de solicitud con el técnico y la fecha ya seleccionados.
   - Si el cliente inicia la solicitud desde el formulario general, al seleccionar técnico y fecha se cargan dinámicamente los horarios disponibles.

2. **Reserva provisional de horario**
   - Cuando el cliente envía una solicitud con día y hora, ese bloque queda reservado provisionalmente para ese técnico.
   - El bloque se refleja en el calendario del técnico y del cliente.
   - No se ofrece a otro cliente mientras la solicitud esté pendiente de cotización/aceptación.
   - Se valida nuevamente en el servidor antes de crear la solicitud y al confirmar/programar la cita.

3. **Cotización y programación**
   - Solo el técnico individual asignado puede consultar y cotizar esa solicitud.
   - Al aceptar la cotización, si ya había una fecha y hora solicitadas, se crea automáticamente la cita.
   - Si no se había indicado fecha, el cliente puede abrir el calendario del mismo técnico desde el detalle de la solicitud y seleccionar un día y horario.
   - La selección desde el calendario lleva al formulario de programación y crea una cita real.

4. **Disponibilidad**
   - Se respetan los horarios semanales, bloqueos de disponibilidad, citas existentes y horarios provisionales solicitados.
   - Las validaciones se ejecutan en el servidor; no se confía solamente en los colores del calendario.
   - Al reprogramar se actualiza también la fecha solicitada de la solicitud para evitar que el horario anterior quede bloqueado.

5. **Cancelaciones, historial y avisos**
   - La cancelación de una solicitud pide un motivo y lo registra en el historial.
   - Las cancelaciones y cambios de cita notifican a los participantes correspondientes.
   - Las vistas de calendario muestran eventos propios del cliente/técnico, sin mostrar información privada de otros clientes.

6. **Documentación**
   - README actualizado con el flujo V3.
   - Este archivo resume las funciones y propone mensajes de commit.





### Administración / roles
- Rol `DESARROLLADOR` añadido a `accounts.User`.
- Panel `/etapa4/panel/` restringido a staff, superusuario y roles Administrador/Desarrollador.
- Administrador: indicadores de usuarios, profesionales, solicitudes, trabajos activos/completados, promedio de calificaciones, solicitudes recientes y desempeño de técnicos.
- Desarrollador: pantalla de diagnóstico de entorno separada de la vista administrativa.
- FAQ, pagos, suscripciones y tickets disponibles en Django Admin.

### Chat de servicio
- Conversación ligada a la solicitud y limitada a cliente + técnico asignado (staff autorizado).
- Disponible después de aceptar la cotización y durante Programada/En ejecución.
- Se cierra en Completada/Cancelada.
- Mensajes con adjunto PDF/JPG/PNG/WEBP de máximo 5 MB.
- Descarga de adjuntos autenticada y validada como participante.
- Notificación a la otra parte al enviar mensajes.

### Soporte y FAQ
- Tickets por usuario, hilo de respuestas, estado abierto/en atención/cerrado.
- Avisos al personal staff cuando se crea un ticket o el usuario escribe.
- Avisos al usuario cuando soporte responde.
- FAQ editables desde Administración y cargadas por el comando demo.

### Pagos
- Métodos en interfaz tipo carrusel: Yappy, tarjeta, efectivo y PayPal Sandbox.
- Registra referencia, monto, método, estado y fecha.
- Evita registrar una segunda aprobación de pago para la misma solicitud.
- Yappy, tarjeta y efectivo son simulaciones; PayPal se conecta al entorno Sandbox oficial mediante Orders REST API.

### Premium
- $6 / 30 días: insignia Premium y preferencias de cuenta.
- $11 / 30 días: insignia y prioridad/featured en el catálogo.
- Se muestra corona en navegación, catálogo y perfil si la suscripción no venció.
- Historial de suscripciones y pagos demo.

### Ubicación
- Campos de latitud/longitud para el perfil profesional, editables por staff.
- Mapa Leaflet con pines de técnicos aprobados y enlace al perfil.
- Ubicación aproximada; no mostrar ubicación residencial exacta.

### Preferencias
- Tema Sistema/Claro/Oscuro guardado en la base de datos y sincronizado con la preferencia del navegador.
- Ajustes de avisos de correo, solicitudes y marketing.

### Datos demo
- `seed_stage4`: crea categorías/servicios, 6 profesionales ficticios con especialidades, ubicaciones aproximadas, horarios y reseñas 4–5 estrellas, 3 clientes de demostración y FAQ.
- Usuarios demo comparten contraseña inicial; cambiar/eliminar antes de publicar.

## Migraciones
- `accounts/0004_user_developer_role.py`
- `technicians/0006_technicianprofile_coordinates.py`
- `stage4/0001_initial.py`

## Commits sugeridos
- `feat: panel de control con roles administrador y desarrollador`
- `feat: chat privado asociado al servicio y adjuntos protegidos`
- `feat: centro de soporte con tickets y FAQ`
- `feat: pagos simulados y métodos de pago`
- `feat: suscripciones premium de 6 y 11 dolares`
- `feat: mapa de técnicos y ubicación aproximada`
- `feat: preferencias y sincronización de tema`
- `feat: perfiles demo con reseñas y especialidades`
- `docs: documentar Etapa 4 e instalación`



## PayPal Sandbox mediante API oficial

- OAuth 2.0 Client Credentials desde el servidor.
- Creación de órdenes con PayPal Orders REST API v2, intención CAPTURE y moneda USD.
- Redirección al checkout oficial de PayPal Sandbox; ServiGo nunca solicita la contraseña de PayPal.
- Captura server-side al regresar, comprobando estado COMPLETED, importe y moneda.
- Se conservan los identificadores de orden y captura para auditoría.
- Yappy, tarjeta y efectivo continúan como simulaciones locales.

Configura `.env` en la raíz del proyecto (no lo subas a Git):

```env
PAYPAL_MODE=sandbox
PAYPAL_CLIENT_ID=TU_SANDBOX_CLIENT_ID
PAYPAL_CLIENT_SECRET=TU_SANDBOX_CLIENT_SECRET
PAYPAL_RETURN_BASE_URL=https://tu-url-https-de-pruebas
```

Para probar en Windows local, usa `DJANGO_DEBUG=1` y deja `PAYPAL_RETURN_BASE_URL` vacío: ServiGo construye la URL de retorno con el host desde el que abriste la aplicación (por ejemplo, `http://127.0.0.1:8000`). Si pruebas desde otro dispositivo o PayPal rechaza la URL local, usa un túnel HTTPS y configura su URL en `PAYPAL_RETURN_BASE_URL`; en ese caso añade también el hostname a `DJANGO_ALLOWED_HOSTS`.

## Facturación de servicios y suscripciones

Los pagos aprobados de servicios y de Premium generan una factura consultable desde el menú Facturas. El PDF se construye bajo demanda con ReportLab, logo, folio, cliente, concepto, referencia e importe. El RUC se identifica expresamente como ficticio y el PDF indica que no es comprobante fiscal.

## Instalación y actualización

```powershell
python -m pip install -r requirements.txt
# En desarrollo local usa DJANGO_DEBUG=1 en .env
# Copia .env.example como .env y completa las variables privadas
python manage.py check
python manage.py migrate
python manage.py runserver
```

Conserva `db.sqlite3`, `media/` y todas las migraciones existentes. Haz copia de seguridad antes de actualizar. Si tu carpeta local todavía contiene `stage4/migrations/0004_paypal_order_identifiers.py` junto con `0004_paypal_order_fields.py`, elimina únicamente el archivo `0004_paypal_order_identifiers.py`: ambos crean los mismos campos y se debe conservar `0004_paypal_order_fields.py`.

### Verificación manual recomendada

1. Pagar Premium $6 y $11 con una cuenta Sandbox Personal y comprobar la activación solo después de la captura confirmada.
2. Pagar una cotización aceptada con PayPal Sandbox y comprobar la factura PDF.
3. Cancelar en PayPal y comprobar que no se activa la suscripción ni se aprueba el pago.
4. Probar importe/moneda distintos y comprobar que no se aprueba.
5. Probar Yappy, tarjeta y efectivo demo sin introducir datos bancarios reales.
6. Probar equipos, listas técnicas, garantías/reclamos y centro de ayuda con los roles correspondientes.
