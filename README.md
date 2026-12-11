# ServiGo!! — Documentación general del proyecto
## Versión final V11 · Etapa 4 y actualizaciones posteriores

---

# 1. Descripción del proyecto

ServiGo es una aplicación web desarrollada con Django 5.2 para conectar clientes con profesionales de servicios técnicos y domésticos.

El sistema integra gestión de usuarios, perfiles profesionales, catálogo de servicios, solicitudes, cotizaciones, calendario, reservas, pagos demostrativos, suscripciones Premium, chat, soporte, administración, mapas y herramientas de gestión técnica.

Esta documentación reúne las funcionalidades y actualizaciones del proyecto en un único archivo.

## Tecnologías principales

- Python 3.11 o superior (recomendado Python 3.12).
- Django 5.2.
- SQLite en la configuración de desarrollo incluida.
- Tailwind CSS.
- JavaScript.
- MapLibre GL JS.
- OpenFreeMap.
- HTML y CSS.

---

# 2. Requisitos del sistema

Para ejecutar ServiGo necesitas:

- Python 3.11 o superior.
- pip.
- Entorno virtual de Python.
- Conexión a Internet para cargar recursos externos, como Tailwind CDN y los recursos cartográficos.
- Certificado `cert.crt` y clave `cert.key` incluidos en el paquete para el servidor HTTPS local.

El certificado es autofirmado y se utiliza únicamente en desarrollo. El navegador puede mostrar una advertencia de seguridad la primera vez que se accede al sitio.

---

# 3. Instalación y ejecución en Windows

Abre PowerShell dentro de la carpeta `AppServiGo`.

### 3.1. Crear el entorno virtual

```powershell
python -m venv .venv
```

### 3.2. Activar el entorno virtual

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell impide la activación por la política de ejecución, puedes abrir una terminal de CMD y activar el entorno con:

```cmd
.venv\Scripts\activate.bat
```

### 3.3. Actualizar pip

```powershell
python -m pip install --upgrade pip
```

### 3.4. Configurar el entorno

El paquete incluye el archivo `.env` original con la configuración del proyecto. Para el desarrollo local, `DJANGO_DEBUG` debe estar establecido en `1`.

- Conserva los valores existentes de `PAYPAL_MODE` y las credenciales de PayPal.
- No reemplaces el `.env` por `.env.example` si ya tienes tu configuración.
- No publiques ni compartas el archivo `.env`, la clave secreta de Django ni las credenciales de PayPal.
- No compartas la clave privada `cert.key`.

### 3.5. Instalar las dependencias

Con el entorno virtual activado y desde la carpeta raíz del proyecto, ejecuta:

```powershell
python -m pip install -r requirements.txt
```

Este paso se realiza una vez, o nuevamente cuando cambien las dependencias del proyecto.

### 3.6. Aplicar migraciones

```powershell
python manage.py migrate
```

No elimines ni regeneres las migraciones existentes. La corrección del lanzador HTTP/HTTPS no requiere borrar ni recrear la base de datos.

### 3.7. Comprobar el proyecto

```powershell
python manage.py check
```

### 3.8. Iniciar los servidores HTTP y HTTPS

**La configuración local está preparada para que el comando habitual `python manage.py runserver` inicie HTTPS**, no HTTP. Esto corrige el problema en el que el navegador intentaba negociar HTTPS/TLS contra un servidor que solamente hablaba HTTP, lo que provocaba `ERR_SSL_PROTOCOL_ERROR` y el mensaje `You're accessing ... over HTTPS, but it only supports HTTP`.

Hay dos formas de iniciar los servidores:

**Opción recomendada: iniciar ambos con un solo clic**

Haz doble clic en:

`INICIAR_SERVIGO_HTTP_HTTPS.bat`

El archivo inicia los dos servidores:

| Protocolo | Dirección |
|---|---|
| HTTPS | `https://127.0.0.1:8000/` |
| HTTP | `http://127.0.0.1:8001/` |

**Opción manual: iniciar un solo servidor**

Para iniciar HTTPS en el puerto 8000, utiliza el comando habitual:

```powershell
python manage.py runserver
```

Para iniciar HTTP en paralelo o por separado, abre otra terminal y ejecuta:

```powershell
python manage.py runserver_http
```

Este segundo comando utiliza el puerto 8001.

**Importante:**

- Antes de iniciar la nueva configuración, cierra los servidores anteriores con `CTRL+C`.
- No ejecutes `python manage.py runserver` en una segunda terminal mientras el lanzador ya esté utilizando el puerto 8000.
- No inicies dos procesos que intenten ocupar el mismo puerto.
- La primera vez, Chrome puede mostrar una advertencia porque el certificado local es autofirmado. El certificado incluye los nombres `127.0.0.1` y `localhost`, pero no está emitido por una autoridad certificadora pública. Es una advertencia esperada en este entorno de desarrollo.
- El certificado y la clave incluidos se utilizan únicamente para desarrollo local. Esta configuración no debe utilizarse en producción.

Puedes abrir la aplicación desde cualquiera de estas direcciones, según el protocolo que necesites:

- HTTPS: `https://127.0.0.1:8000/`
- HTTP: `http://127.0.0.1:8001/`

---

# 4. Usuarios, perfiles y administración

ServiGo incorpora distintos niveles de acceso:

- Cliente.
- Técnico.
- Administrador.
- Desarrollador.
- Superusuario.

## 4.1. Roles y permisos

Se incorpora el rol `DESARROLLADOR` al modelo `accounts.User`.

El panel `/etapa4/panel/` está restringido a:

- Personal staff autorizado.
- Superusuarios.
- Usuarios con rol Administrador.
- Usuarios con rol Desarrollador.

### Administrador

Dispone de indicadores de:

- Usuarios registrados.
- Profesionales.
- Solicitudes.
- Trabajos activos y completados.
- Promedio de calificaciones.
- Solicitudes recientes.
- Desempeño de técnicos.

### Desarrollador

Dispone de una pantalla independiente para el diagnóstico del entorno y revisión técnica.

### Django Admin

Se incorporan herramientas de administración para:

- Preguntas frecuentes.
- Pagos.
- Suscripciones.
- Tickets de soporte.
- Usuarios.
- Profesionales.
- Configuraciones y módulos del sistema.

La asignación de roles Administrador y Desarrollador, así como la modificación de privilegios `staff` y `superuser`, queda reservada al superusuario.

El personal staff que no sea superusuario no puede elevar sus propios privilegios.

---

# 5. Catálogo y gestión de servicios

El sistema permite:

- Consultar categorías y servicios.
- Visualizar perfiles profesionales.
- Consultar especialidades.
- Crear solicitudes de servicio.
- Recibir cotizaciones.
- Aceptar o rechazar cotizaciones.
- Consultar el estado de los trabajos.
- Acceder al historial de servicios.
- Consultar las reseñas de profesionales.

Los perfiles pendientes de aprobación no aparecen públicamente en el catálogo ni en el mapa.

La aprobación de un profesional requiere:

- Categoría activa asignada.
- Documento de identidad cargado.
- Certificación correspondiente.
- Revisión administrativa.

---

# 6. Calendario, disponibilidad y reservas (V3)

Se incorpora un sistema de calendario conectado con los perfiles profesionales y las solicitudes.

## 6.1. Calendario público del técnico

El cliente puede acceder al calendario desde el perfil público de un profesional aprobado.

Los colores identifican:

- Verde: existe al menos un horario disponible.
- Rojo: horario ocupado.
- Naranja: solicitud con horario provisional.

Al seleccionar una fecha se abre el formulario de solicitud con el técnico y la fecha seleccionados.

Cuando el cliente comienza desde el formulario general, puede seleccionar un técnico y consultar dinámicamente sus horarios disponibles.

## 6.2. Reserva provisional

Cuando un cliente envía una solicitud indicando día y hora:

- El horario queda reservado provisionalmente.
- Se refleja en el calendario del cliente y del técnico.
- No se ofrece a otros clientes mientras la solicitud esté pendiente de cotización o aceptación.
- El servidor vuelve a comprobar la disponibilidad antes de crear la solicitud y confirmar la cita.

## 6.3. Cotización y programación

- Solo el técnico asignado puede consultar y cotizar la solicitud.
- Al aceptar una cotización, si existe una fecha y hora solicitadas, se crea automáticamente la cita.
- Si no se indicó una fecha, el cliente puede acceder al calendario del técnico.
- La selección de una fecha permite crear una cita real.

## 6.4. Disponibilidad

Se comprueban:

- Horarios semanales.
- Bloqueos de disponibilidad.
- Citas existentes.
- Horarios provisionales.
- Cambios y reprogramaciones.

Las validaciones se realizan en el servidor y no dependen únicamente de los colores del calendario.

Al reprogramar una cita también se actualiza la fecha solicitada para evitar que el horario anterior permanezca bloqueado.

## 6.5. Cancelaciones e historial

Las cancelaciones solicitan un motivo y lo registran en el historial.

Los cambios de cita y las cancelaciones generan notificaciones a los participantes correspondientes.

Los calendarios no muestran información privada de otros clientes.

---

# 7. Chat de servicio

Se incorpora un chat privado asociado a cada solicitud.

## Características

- Conversación vinculada a una solicitud de servicio.
- Acceso limitado al cliente y al técnico asignado.
- Acceso autorizado para personal administrativo.
- Disponible después de aceptar la cotización.
- Disponible durante los estados Programada y En ejecución.
- Se cierra al completar o cancelar el servicio.

## Archivos adjuntos

Se permiten los siguientes formatos:

- PDF.
- JPG.
- PNG.
- WEBP.

Tamaño máximo: 5 MB.

Las descargas requieren autenticación y validación de participación en la conversación.

Al enviar mensajes se generan notificaciones para la otra parte.

---

# 8. Soporte técnico y preguntas frecuentes

El sistema incorpora un centro de soporte con tickets y preguntas frecuentes.

## 8.1. Tickets

Cada ticket permite:

- Crear una consulta.
- Mantener un hilo de respuestas.
- Consultar su estado.
- Recibir respuestas del personal de soporte.

Estados disponibles:

- Abierto.
- En atención.
- Cerrado.

Se generan notificaciones al personal staff cuando un usuario crea un ticket o escribe una respuesta.

El usuario recibe notificaciones cuando soporte responde.

## 8.2. Preguntas frecuentes

Las preguntas frecuentes pueden editarse desde Django Admin.

Se cargan mediante el comando de datos de demostración.

## 8.3. Cierre automático

Los tickets se cierran automáticamente después de 72 horas sin actividad.

Para ejecutar el cierre:

```powershell
python manage.py close_stale_tickets
```

En un entorno de servidor se recomienda programar este comando mediante el Programador de tareas de Windows o cron.

---

# 9. Pagos y facturación

ServiGo incorpora una interfaz de selección de métodos de pago tipo carrusel.

Métodos disponibles:

1. Yappy.
2. Tarjeta.
3. Efectivo.
4. PayPal Sandbox.

## 9.1. Información registrada

El sistema registra:

- Referencia.
- Monto.
- Método de pago.
- Estado.
- Fecha de operación.

Se evita registrar una segunda aprobación de pago para la misma solicitud.

## 9.2. Pagos demostrativos

Los pagos locales de tarjeta y Yappy son simulaciones.

No se realizan débitos reales ni se guardan datos de tarjetas.

PayPal utiliza un flujo Sandbox de demostración y no representa una integración de cobro en producción.

La opción de tarjeta no almacena ni envía datos bancarios.

## 9.3. Checkout

El checkout permite realizar operaciones demostrativas para:

- Servicios.
- Suscripciones.
- Tarjeta.
- Yappy.
- Efectivo.
- PayPal Sandbox.

Para tarjeta se utilizan exclusivamente datos ficticios de prueba.

Para PayPal se solicita correo y nombre de demostración, sin pedir contraseñas ni credenciales bancarias.

## 9.4. Efectivo

Se informa al cliente que el técnico no lleva más de B/. 50.00 en cambio.

El cliente debe confirmar que ha leído el aviso antes de continuar.

---

# 10. Suscripciones Premium

Se incorporan dos modalidades de suscripción:

| Plan | Precio | Duración |
|---|---:|---|
| Premium | $6 | 30 días |
| Premium destacado | $11 | 30 días |

## Plan de $6

Incluye:

- Insignia Premium.
- Preferencias de cuenta.

## Plan de $11

Incluye:

- Insignia Premium.
- Prioridad en el catálogo.
- Aparición destacada.

La corona Premium se muestra en:

- Navegación.
- Catálogo.
- Perfil del profesional.

La insignia se muestra mientras la suscripción no haya vencido.

Se conserva el historial de suscripciones y pagos demostrativos.

---

# 11. Ubicación y mapa de técnicos

El sistema incorpora un mapa de profesionales aprobados.

## 11.1. Coordenadas

Se añaden campos de latitud y longitud al perfil profesional.

Estas coordenadas pueden ser editadas por personal autorizado.

El sistema utiliza ubicaciones aproximadas y evita mostrar direcciones residenciales exactas.

## 11.2. Tecnología cartográfica final

La implementación final utiliza:

- MapLibre GL JS 5.6.2.
- OpenFreeMap.
- Estilo Liberty.

Dirección del estilo:

`https://tiles.openfreemap.org/styles/liberty`

No requiere:

- Google Maps.
- API Key.
- Token privado.
- Cuenta de facturación.
- Suscripción de pago.

## 11.3. Funcionalidades del mapa

- Pines de técnicos aprobados.
- Ventanas emergentes.
- Enlaces a perfiles públicos.
- Controles de zoom.
- Brújula.
- Escala métrica.
- Ajuste de vista a los marcadores.
- Diseño adaptable a móviles.

Se conserva el origen de datos de profesionales aprobados y sus coordenadas.

Si un técnico no tiene coordenadas, puede mostrarse una ubicación aproximada de demostración en David, Chiriquí, identificada como tal.

Estas posiciones no representan seguimiento GPS ni ubicación real.

## 11.4. Recursos externos

El mapa necesita conexión a Internet para descargar:

- Estilo cartográfico.
- Fuentes.
- Teselas.

El uso está sujeto a las condiciones y disponibilidad de OpenFreeMap.

---

# 12. Preferencias y accesibilidad

Se incorporan preferencias de usuario guardadas en la base de datos.

## 12.1. Temas

- Sistema.
- Claro.
- Oscuro.

La preferencia se sincroniza con la configuración del navegador.

## 12.2. Otras preferencias

- Vista compacta.
- Reducción de movimiento.
- Recordatorios.
- Privacidad del teléfono.
- Contacto preferido.
- Avisos por correo.
- Notificaciones de solicitudes.
- Avisos de marketing.

Las notificaciones internas respetan las preferencias de notificaciones de servicio.

## 12.3. Estilos globales

La hoja:

`static/css/servigo-polish.css`

unifica:

- Colores.
- Superficies.
- Contraste.
- Botones.
- Formularios.
- Tarjetas.
- Estados.
- Sombras.
- Navegación.
- Modo claro y oscuro.

Se conserva la preferencia de tema seleccionada por el usuario.

---

# 13. Módulos adicionales del proyecto final

Se incorpora la aplicación `fieldservice`, conectada con la base de datos.

Esta aplicación contiene cuatro módulos principales.

## 13.1. Equipos del cliente

Permite:

- Registrar equipos.
- Editar tipo.
- Editar marca.
- Editar modelo.
- Añadir descripciones.
- Desactivar equipos sin eliminar sus registros.
- Consultar la bitácora de cambios.
- Vincular equipos con solicitudes.

La consulta de equipos vinculados está limitada al propietario, al técnico asignado y al personal administrativo autorizado.

## 13.2. Listas de verificación técnicas

El personal administrativo puede crear plantillas por tipo de servicio desde:

`Módulos → Configurar listas técnicas`

Las tareas se copian como una lista independiente cuando comienza el trabajo.

El técnico asignado puede marcar las tareas realizadas.

El backend impide completar una solicitud mientras existan tareas obligatorias pendientes.

Se conserva:

- Estado de cada tarea.
- Usuario que la marcó.
- Registro de cambios.

## 13.3. Garantías y reclamos

El técnico asignado puede registrar el alcance y vencimiento de la garantía después de completar un servicio.

El cliente propietario puede realizar reclamaciones mientras la garantía esté vigente.

Administración puede cambiar el estado del reclamo entre:

- Pendiente.
- En revisión.
- Resuelto.

La gestión del reclamo no modifica la solicitud original.

## 13.4. Centro de ayuda

Administración puede crear y publicar artículos por categoría desde:

`Módulos → Administrar artículos`

Los usuarios autenticados pueden buscar por:

- Título.
- Palabras clave.
- Categoría.
- Contenido.

También pueden votar una sola vez por artículo.

La restricción de voto único se aplica mediante una restricción en la base de datos.

## 13.5. Rutas principales

- `/modulos/equipos/`
- `/modulos/solicitud/<id>/checklist/`
- `/modulos/reclamos/`
- `/modulos/ayuda/`

---

# 14. Datos de demostración

El proyecto incorpora el comando:

```powershell
python manage.py seed_stage4
```

Este comando prepara información ficticia para probar las funcionalidades.

## 14.1. Profesionales

Se crean cuentas reservadas:

- `tecnico_demo1` a `tecnico_demo12`.

Los perfiles de demostración incluyen:

- Especialidades.
- Categorías.
- Ubicaciones aproximadas.
- Horarios.
- Servicios completados.
- Reseñas.
- Calificaciones.

Los profesionales ficticios quedan aprobados para facilitar las pruebas del catálogo y del mapa.

## 14.2. Clientes

Se crean:

- `cliente_demo1`
- `cliente_demo2`
- `cliente_demo3`

## 14.3. Horarios de demostración

La agenda se configura de la siguiente manera:

- Lunes a viernes: 08:00–17:00.
- Sábado: 09:00–13:00.

Se incluyen ubicaciones aproximadas en:

- David.
- Ciudad de Panamá.
- Chitré.
- Santiago.
- Colón.
- La Chorrera.

También se crean categorías, servicios, preguntas frecuentes y reseñas ficticias.

## 14.4. Contraseñas

Las cuentas demo creadas por primera vez reciben la contraseña inicial:

`DemoServiGo!2026`

Las cuentas demo existentes conservan sus contraseñas.

El comando únicamente ajusta los roles de las cuentas reservadas de demostración. No aprueba ni modifica solicitudes de técnicos reales.

**Importante:** cambia las contraseñas y elimina las cuentas de demostración antes de publicar el sistema.

Todos los datos creados deben identificarse como ficticios.

---

# 15. Recordatorios de citas

Se incorpora el comando:

```powershell
python manage.py send_appointment_reminders
```

Este comando genera notificaciones internas para citas:

- Programadas.
- Confirmadas.
- Previstas dentro de las próximas 24 horas.

Cada cita se notifica una sola vez.

El comando respeta las preferencias de notificaciones del usuario.

Se recomienda programarlo una vez cada hora mediante el Programador de tareas de Windows.

El envío de correo requiere configurar previamente un backend de email.

---

# 16. Migraciones del proyecto

Las migraciones incorporadas durante las diferentes etapas incluyen:

### Accounts

- `accounts/0004_user_developer_role.py`

### Technicians

- `technicians/0006_technicianprofile_coordinates.py`

### Stage4

- `stage4/0001_initial.py`
- `stage4/0003_payment_checkout_and_preferences.py`

### Service Requests

- `service_requests/0005_appointment_reminder_sent.py`

### Fieldservice

- `fieldservice/0001_initial.py`

Las actualizaciones V3 de agenda reutilizan los modelos y migraciones existentes y no requieren migraciones adicionales.

Para aplicar las migraciones:

```powershell
python manage.py migrate
```

No elimines las migraciones existentes ni regeneres innecesariamente el historial de migraciones.

---

# 17. Estructura y archivos importantes

Los archivos importantes del proyecto incluyen:

| Archivo o carpeta | Función |
|---|---|
| `manage.py` | Administración de Django |
| `README.md` | Documentación general única |
| `requirements.txt` | Dependencias Python |
| `.env.example` | Ejemplo de configuración |
| `db.sqlite3` | Base de datos incluida |
| `media/` | Archivos multimedia |
| `static/css/servigo-polish.css` | Estilos globales |
| `cert.crt` | Certificado de desarrollo |
| `cert.key` | Clave privada de desarrollo |
| `INICIAR_SERVIGO_HTTP_HTTPS.bat` | Inicio del servidor |

No elimines `db.sqlite3`, `media/`, `.git` ni las migraciones al actualizar el proyecto. La corrección del lanzador HTTP/HTTPS no requiere recrear la base de datos ni borrar archivos multimedia.

Haz una copia de seguridad antes de reemplazar archivos o actualizar la base de datos.

---

# 18. Verificación y pruebas

Para comprobar el funcionamiento general ejecuta:

```powershell
python manage.py check
```

Para revisar las migraciones:

```powershell
python manage.py showmigrations
```

Para ejecutar las pruebas:

```powershell
python manage.py test
```

Para aplicar cambios de base de datos:

```powershell
python manage.py migrate
```

## Pruebas funcionales recomendadas

### Usuarios y administración

- Registrar un cliente.
- Registrar un técnico.
- Comprobar los permisos de cada rol.
- Revisar el acceso al panel administrativo.
- Comprobar los permisos del superusuario.

### Catálogo y mapa

- Aprobar un profesional.
- Comprobar su aparición en el catálogo.
- Comprobar su pin en el mapa.
- Abrir su perfil público.
- Comprobar la ubicación aproximada.

### Solicitudes y agenda

- Crear una solicitud.
- Seleccionar técnico y horario.
- Comprobar la reserva provisional.
- Entrar con otro cliente y verificar que el horario no esté disponible.
- Enviar una cotización.
- Aceptar la cotización.
- Comprobar la creación de la cita.
- Reprogramar una cita.
- Verificar que el horario anterior quede libre.
- Cancelar con motivo y comprobar el historial.

### Chat

- Abrir una conversación entre cliente y técnico.
- Enviar mensajes.
- Adjuntar un archivo permitido.
- Comprobar que los usuarios no participantes no puedan acceder.
- Verificar las notificaciones.

### Soporte

- Crear un ticket.
- Responder desde administración.
- Comprobar las notificaciones.
- Verificar el estado del ticket.
- Ejecutar el comando de cierre automático.

### Pagos

- Probar Yappy.
- Probar tarjeta con datos ficticios.
- Probar efectivo.
- Probar PayPal Sandbox.
- Comprobar el registro de referencias y estados.
- Verificar que no se dupliquen aprobaciones.

### Premium

- Contratar el plan de $6.
- Contratar el plan de $11.
- Comprobar la insignia.
- Verificar el destacado en catálogo.
- Consultar el historial.

### Módulos adicionales

- Registrar un equipo.
- Modificar sus datos.
- Crear una lista técnica.
- Completar tareas.
- Comprobar que no se finalice un trabajo con tareas obligatorias pendientes.
- Registrar una garantía.
- Crear un reclamo.
- Publicar un artículo de ayuda.
- Votar por un artículo y comprobar que no se pueda votar nuevamente.

### Apariencia

- Probar el tema claro.
- Probar el tema oscuro.
- Revisar los formularios.
- Revisar el checkout.
- Comprobar la legibilidad de los importes.
- Comprobar la navegación móvil.
- Verificar botones, tarjetas y colores.

---

# 19. Commits sugeridos

Los cambios pueden registrarse en uno o varios commits.

### Administración

```text
feat: panel de control con roles administrador y desarrollador
```

### Chat

```text
feat: chat privado asociado al servicio y adjuntos protegidos
```

### Soporte

```text
feat: centro de soporte con tickets y FAQ
```

### Pagos

```text
feat: pagos simulados y métodos de pago
```

### Premium

```text
feat: suscripciones premium de 6 y 11 dolares
```

### Mapa

```text
feat: mapa de técnicos y ubicación aproximada
```

### Preferencias

```text
feat: preferencias y sincronización de tema
```

### Datos de demostración

```text
feat: perfiles demo con reseñas y especialidades
```

### Agenda

```text
feat: calendario interactivo de reservas por tecnico
feat: reserva provisional y validacion de disponibilidad
feat: programacion de citas desde el calendario
fix: evitar cruces de horarios entre solicitudes y citas
feat: cancelaciones con motivo e historial
feat: eventos de agenda para clientes y tecnicos
```

### Módulos adicionales

```text
feat: gestión de equipos de clientes
feat: listas de verificación técnicas
feat: garantías y reclamos
feat: centro de ayuda con artículos y votaciones
```

### Documentación

```text
docs: consolidar documentación general de ServiGo
```

---

# 20. Seguridad y preparación para producción

Esta entrega está preparada principalmente para pruebas y desarrollo local.

Antes de publicar ServiGo en un servidor real debes configurar:

- `DJANGO_DEBUG=0`.
- Clave secreta segura.
- Hosts permitidos.
- HTTPS con certificado válido.
- Almacenamiento adecuado.
- Copias de seguridad.
- Backend de correo.
- Políticas de privacidad.
- Credenciales reales protegidas.
- Revisión de permisos y accesos.

No utilices cuentas de demostración ni pagos Sandbox en producción.

Las facturas de prueba no constituyen comprobantes fiscales autorizados.

Las ubicaciones aproximadas no deben presentarse como seguimiento GPS.

Los pagos locales de tarjeta y Yappy no son procesamientos bancarios reales.

---

# 21. Observaciones sobre la verificación de la entrega

En una de las revisiones de Etapa 4 se realizó lo siguiente:

- Revisión sintáctica de archivos Python mediante `py_compile`.
- Revisión del inventario de migraciones.
- Revisión de dependencias.

En aquel entorno de generación no fue posible ejecutar `manage.py check`, las migraciones ni las pruebas Django porque Django no estaba instalado y no se pudo acceder a Internet para instalarlo.

Por ello, la verificación integral debe realizarse en el entorno local del proyecto siguiendo los comandos de este documento.

---

# 22. Resumen de la entrega

ServiGo integra en una única aplicación:

1. Gestión de usuarios y roles.
2. Administración y panel de operaciones.
3. Catálogo de servicios.
4. Perfiles profesionales.
5. Calendario y disponibilidad.
6. Reservas provisionales.
7. Cotizaciones y programación.
8. Historial y cancelaciones.
9. Chat privado y archivos adjuntos.
10. Soporte, tickets y FAQ.
11. Pagos demostrativos.
12. Suscripciones Premium.
13. Mapa de profesionales.
14. Preferencias y accesibilidad.
15. Equipos de clientes.
16. Listas de verificación.
17. Garantías y reclamos.
18. Centro de ayuda.
19. Recordatorios automáticos.
20. Documentación y configuración de instalación.

**Fin de la documentación general de ServiGo!!**

Este README consolida las etapas y actualizaciones documentadas del proyecto en un único archivo de referencia. No sustituye las migraciones, configuraciones ni archivos de código necesarios para ejecutar la aplicación.