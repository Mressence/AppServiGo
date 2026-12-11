# ServiGo V7 — Mapa, agenda y aprobación de técnicos

Plataforma web de servicios técnicos y domésticos desarrollada con Django 5.2 y Tailwind CSS. Esta entrega consolida los módulos anteriores y las mejoras de experiencia, soporte y administración solicitadas para la versión final.

## Requisitos

- Python 3.11 o superior (recomendado 3.12).
- pip y entorno virtual.
- Conexión a Internet para Tailwind CDN, Leaflet y mosaicos OpenStreetMap.
- Certificado TLS local `cert.crt` y llave `cert.key` incluidos para desarrollo. El certificado local puede generar una advertencia hasta que se instale como certificado de confianza en Windows.
- Credenciales PayPal Developer Sandbox propias para probar pagos reales de sandbox.

## Instalación en Windows (PowerShell)

```powershell
cd AppServiGo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

El archivo `.env` se entrega sin secretos. Configura como mínimo:

```dotenv
DJANGO_SECRET_KEY=pon-aqui-una-clave-larga-y-aleatoria
DJANGO_DEBUG=1
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
SERVIGO_HTTPS_ONLY=1
CSRF_TRUSTED_ORIGINS=https://127.0.0.1:8000,https://localhost:8000
PAYPAL_MODE=sandbox
PAYPAL_CLIENT_ID=TU_CLIENT_ID_SANDBOX
PAYPAL_CLIENT_SECRET=TU_CLIENT_SECRET_SANDBOX
PAYPAL_RETURN_BASE_URL=https://127.0.0.1:8000
```

No publiques `.env`, `cert.key` ni secretos en GitHub. Para producción configura un certificado TLS válido, `DJANGO_DEBUG=0`, `ALLOWED_HOSTS`, HTTPS y un servidor WSGI/ASGI de producción.

## Base de datos y arranque HTTPS

```powershell
python manage.py migrate
python manage.py check
python manage.py runserver_plus 127.0.0.1:8000 --cert-file cert.crt --key-file cert.key
```

También puedes ejecutar `INICIAR_SERVIGO_HTTP_HTTPS.bat`. **No uses `python manage.py runserver`**: el servidor integrado de Django habla HTTP, no TLS. La app redirige HTTP a HTTPS por defecto (`SERVIGO_HTTPS_ONLY=1`). Si Chrome/Edge muestra advertencia de certificado, es porque el certificado de desarrollo es autofirmado; no es un certificado público de confianza. Para eliminarla instala un certificado local de confianza (por ejemplo, generado con mkcert) o usa un dominio con certificado válido.

Abre `https://127.0.0.1:8000/`.

## Funcionalidades principales

- Registro, perfiles, roles de usuario/técnico/administrador/desarrollador y autenticación.
- Catálogo de servicios, solicitudes, cotizaciones, citas, disponibilidad y reseñas. Los técnicos pueden seleccionar varios días de la semana para una misma franja horaria.
- Equipos del cliente, listas de verificación, garantías, reclamos y centro de ayuda.
- Premium Esencial y Premium Plus, cancelación de suscripción y pagos simulados.
- PayPal Orders API en Sandbox: el navegador pasa al checkout oficial de PayPal; tarjeta/Yappy locales son demostraciones, no capturan dinero.
- Facturas PDF de servicios y suscripciones con folio, datos del cliente, concepto, importe, totales y notas. Datos comerciales/fiscales de demostración; no son comprobantes fiscales autorizados.
- Preferencias de tema, accesibilidad, notificaciones, privacidad, contacto y método de pago predeterminado. Solo se guarda la preferencia de método, nunca número de tarjeta ni CVV.
- Mapa interactivo Leaflet con marcadores y tarjetas de técnicos aprobados. Utiliza mosaicos públicos de OpenStreetMap y Carto como alternativa; no requiere Google Maps, API Key ni cuenta de facturación. Los proveedores de mosaicos gratuitos tienen políticas de uso y límites razonables, por lo que no se debe usar su servicio público para tráfico masivo. Las ubicaciones sin coordenadas o fuera del área de demostración se ubican de forma ficticia en David y alrededores, Chiriquí; no es geolocalización en tiempo real.
- Los perfiles públicos y tarjetas del mapa muestran fotografía ilustrativa externa según la especialidad (plomería, HVAC o electricidad). Requieren conexión a Internet y pueden depender de la disponibilidad del sitio que aloja la imagen.
- Soporte con número de ticket automático, adjuntos de imagen de hasta 20 MB, respuestas por turnos entre cliente y asesor y cierre después de 72 horas sin actividad.
- Panel interno de operaciones para solicitudes de técnicos y tickets. Antes de aprobar una postulación, el administrador debe asignar una categoría activa; el sistema actualiza el estado del perfil y el rol del usuario. Solo el superusuario puede designar administradores; los roles superiores no se pueden degradar desde esta interfaz.
- Menús desplegables exclusivos: al abrir uno se cierra el anterior; Escape, clic fuera o selección de enlace también los cierra.

## Soporte y cierre automático

El cierre por inactividad se aplica al abrir el ticket y puede automatizarse con el comando:

```powershell
python manage.py close_stale_tickets
```

En un servidor real programa ese comando cada hora mediante el Programador de tareas de Windows o cron. Se cierra el ticket si lleva 72 horas sin actividad.

## Datos de demostración

El proyecto conserva su `db.sqlite3` y `media/` existentes. Para crear o completar técnicos ficticios de demostración sin duplicar perfiles usa:

```powershell
python manage.py seed_stage4
```

Revisa los usuarios de prueba existentes en la base de datos; cambia sus contraseñas antes de publicar o presentar el sistema. No se crean usuarios con contraseñas universales en esta entrega.

## Pruebas y comprobaciones

```powershell
python manage.py check
python manage.py showmigrations
python manage.py test
```

Prueba manualmente: abrir ticket, responder como admin, contestar como cliente, adjuntar una imagen menor de 20 MB, ejecutar `close_stale_tickets`; aprobar una postulación desde Operaciones; asignar admin con la cuenta superusuario; comprobar marcadores del mapa; cancelar Premium; generar factura de servicio y de suscripción; probar PayPal Sandbox con credenciales Sandbox válidas.

## Estructura y dependencias

Cada aplicación Django conserva sus modelos, vistas, URLs y migraciones. `requirements.txt` es el único manifiesto de dependencias. La base de datos y archivos de usuario se incluyen en el ZIP de trabajo para conservar el estado de demostración; respáldalos antes de reemplazar el proyecto.

## Privacidad y límites

Los datos de técnicos mostrados en el mapa son aproximados. Los datos de tarjeta no se almacenan. Los pagos Yappy/tarjeta son simulaciones; PayPal Sandbox es el único flujo que redirige a un proveedor externo. Los documentos de factura incluyen datos ficticios y no deben usarse como factura fiscal.


## Actualización V8 — mapa, categorías, solicitudes y estabilidad

- Se corrigió la referencia accidental a `target_status` dentro de `accept_quotation`; la lista técnica se inicializa al comenzar el trabajo.
- Al solicitar un servicio desde el perfil de un técnico, el selector muestra únicamente tipos de servicio de la categoría de ese profesional. El cliente elige reparación, mantenimiento, instalación o el tipo configurado, no vuelve a seleccionar la categoría.
- Se consolidan las categorías `Electricista` y `Electricidad` mediante la migración `catalog.0002_consolidate_electricity_category`; se conservan los servicios y los perfiles vinculados. El tipo de servicio legado `electricista` pasa a llamarse `Instalación eléctrica`.
- El mapa usa Leaflet + OpenStreetMap, con Carto como alternativa de mosaicos. No se solicita ni se utiliza `GOOGLE_MAPS_API_KEY`; los pines muestran los técnicos aprobados y abren su perfil público. No hay cargos de Google Maps. OpenStreetMap/Carto ofrecen acceso público sin clave para uso moderado, sujeto a sus políticas y límites de servicio.
- El panel administrativo incluye accesos directos a postulaciones, servicios, soporte y mapa.
- El chat privado del servicio se muestra como acción destacada para cliente y técnico cuando el servicio está aceptado, programado o en ejecución. Se conserva el control de permisos y cierre por estado.

Después de reemplazar los archivos, ejecuta `python manage.py migrate` para aplicar la consolidación de categorías. No borres `db.sqlite3` ni la carpeta `media`.


## Actualización visual y mapa sin Google Maps

- Se reemplazó el mapa incrustado/Google Maps por Leaflet con mosaicos de OpenStreetMap y alternativa Carto, manteniendo los marcadores enlazados a los perfiles de técnicos aprobados.
- El mapa no necesita claves API ni configuración de facturación. Los mosaicos públicos gratuitos están sujetos a sus políticas de uso; para despliegues con tráfico alto se debe contratar o alojar un proveedor de mosaicos, sin que eso sea necesario para probar esta aplicación.
- Se rediseñó el chat de servicio con burbujas, mensajes alineados por emisor, hora, adjuntos y desplazamiento automático al último mensaje, manteniendo permisos y cierre existentes.
- Se actualizaron el centro de atención al cliente y la vista de tickets con estilos compatibles con los temas claro y oscuro, conservando creación de tickets, respuestas, adjuntos, preguntas frecuentes y cierre automático.
