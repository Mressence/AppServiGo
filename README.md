# ServiGo · Proyecto de demostración

Aplicación web de servicios técnicos y domésticos desarrollada con Django 5.2. Incluye cuentas y perfiles, catálogo, solicitudes, cotizaciones, agenda, técnicos, mapa, chat, reseñas, soporte, tickets, preguntas frecuentes, facturación y pagos de prueba.

## Requisitos

- Python 3.11 o superior (recomendado: Python 3.12).
- `pip` y entorno virtual.
- Conexión a Internet para cargar Tailwind CDN, MapLibre GL JS, el estilo Liberty de OpenFreeMap y sus recursos cartográficos.
- Para el arranque HTTPS local: `cert.crt` y `cert.key` incluidos. El certificado es de desarrollo y el navegador puede mostrar una advertencia.

## Instalación en Windows

Abre PowerShell dentro de la carpeta `AppServiGo` y ejecuta:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py check
```

Configura `.env` a partir de `.env.example`. No publiques secretos, `.env` ni `cert.key`.

Para iniciar con HTTPS local:

```powershell
python manage.py runserver_plus 127.0.0.1:8000 --cert-file cert.crt --key-file cert.key
```

También puedes ejecutar `INICIAR_SERVIGO_HTTP_HTTPS.bat`. Abre `https://127.0.0.1:8000/`.

## Mapa de técnicos

- El mapa utiliza **MapLibre GL JS** y el estilo **Liberty de OpenFreeMap** (`https://tiles.openfreemap.org/styles/liberty`).
- No requiere Google Maps, token, API Key, cuenta de facturación ni suscripción.
- Cada técnico aprobado y activo aparece con un pin que abre su perfil público.
- Se respetan las coordenadas válidas guardadas en el perfil. Si el técnico no tiene coordenadas, se asigna una posición aproximada de demostración en David, Chiriquí, identificada como tal en la ficha del pin.
- Las posiciones de demostración no son seguimiento GPS ni ubicación real. Para mostrar la posición real, el técnico debe registrar sus coordenadas desde un flujo autorizado.
- El mapa necesita Internet para descargar el estilo, las fuentes y los mosaicos. El uso del servicio público está sujeto a las políticas y límites del proveedor.

## Datos de demostración y aprobación de técnicos

La pantalla de Operaciones muestra solicitudes reales pendientes de revisión. Un perfil con estado **Pendiente** no aparece en el catálogo ni en el mapa: esto es intencional para no publicar técnicos que todavía no han sido verificados. La aprobación manual exige asignar una categoría activa y tener cargados el documento de identidad y la certificación.

Para poblar la demostración con técnicos ficticios que ya quedan **Aprobados**, con coordenadas aproximadas en David, agendas, servicios completados, reseñas y preguntas frecuentes, ejecuta desde esta carpeta (donde está `manage.py`):

```powershell
python manage.py seed_stage4
```

El comando crea cuentas reservadas `tecnico_demo1` a `tecnico_demo12` y `cliente_demo1` a `cliente_demo3`; solo ajusta el rol de esas cuentas demo y no aprueba ni modifica solicitudes de técnicos reales. Conserva las contraseñas de cuentas existentes. Solo las cuentas demo creadas por primera vez reciben la contraseña inicial `DemoServiGo!2026`; cámbiala antes de compartir el entorno. Los datos creados son ficticios y deben identificarse como demostración.

## Apariencia y temas

La hoja `static/css/servigo-polish.css` unifica colores, superficies, contraste, botones, formularios, tarjetas y estados en modo claro y oscuro. La preferencia de tema del usuario sigue siendo respetada. La pantalla de Operaciones separa visualmente aprobar y solicitar correcciones y explica por qué los perfiles pendientes no se publican.

## Funcionalidades

- Registro, autenticación, perfiles y roles de usuario, técnico, administrador y desarrollador.
- Catálogo por categorías, solicitudes, cotizaciones, agenda y disponibilidad.
- Perfiles públicos de técnicos, mapa con pines y reseñas.
- Chat privado entre cliente y técnico según el estado de la solicitud.
- Centro de ayuda, preguntas frecuentes, tickets, adjuntos y contador del tiempo estimado para cierre automático.
- Panel de operaciones para revisión de técnicos y soporte.
- Preferencias de tema, notificaciones y accesibilidad.
- Facturas PDF y planes Premium de demostración.
- PayPal Sandbox; los flujos locales de tarjeta/Yappy son simulaciones y no capturan pagos reales.

## Tickets y soporte

Los tickets se cierran automáticamente después de 72 horas sin actividad. Al abrir un ticket se muestra el tiempo restante estimado. Para cerrar tickets vencidos por tarea programada:

```powershell
python manage.py close_stale_tickets
```

En un servidor real programa el comando periódicamente mediante el Programador de tareas de Windows o cron.

## Verificación

```powershell
python manage.py check
python manage.py showmigrations
python manage.py test
```

Prueba manualmente: acceso y cierre de sesión, navegación móvil, mapa y pines, perfil de técnico, solicitud/cotización, chat, reseña, ticket y adjunto, contador de cierre, operaciones administrativas y facturas. Para PayPal utiliza únicamente credenciales Sandbox.

## Estructura y archivos de dependencias

- `README.md`: esta guía única del proyecto.
- `requirements.txt`: manifiesto único de dependencias Python.
- `db.sqlite3` y `media/`: datos y archivos de trabajo incluidos en esta copia; haz una copia de seguridad antes de reemplazarlos.

No elimines `db.sqlite3`, `media/` ni las migraciones para actualizar la aplicación. Ejecuta `python manage.py migrate` después de actualizar el código.

## Seguridad y producción

Esta entrega está preparada para pruebas locales. Antes de producción configura `DJANGO_DEBUG=0`, una clave secreta segura, hosts permitidos, HTTPS con certificado válido, almacenamiento y copias de seguridad, correo, políticas de privacidad y credenciales reales protegidas. No uses cuentas de demostración ni pagos Sandbox en producción. Las facturas de prueba no son comprobantes fiscales autorizados.
