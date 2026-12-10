# ServiGo!! — Etapa 4

## Cambios incluidos en esta entrega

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
- El proceso es simulado: no cobra, no guarda tarjeta y PayPal no se conecta al servicio externo.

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

## Comprobaciones efectuadas
- Sintaxis de archivos Python revisada con `py_compile`.
- Inventario de migraciones y dependencias revisado.
- No fue posible ejecutar `manage.py check`, migraciones o pruebas Django en el entorno de generación: Django no estaba instalado y el entorno no pudo acceder a Internet para instalarlo. Ejecutar los comandos del README en tu Windows con tu entorno virtual.

## Ajustes de revisión (Etapa 4.1)
- Navegación superior organizada en desplegables Explorar / Mi ServiGo / Cuenta; Atención al cliente como botón flotante de soporte.
- Checkout de demostración separado para todos los métodos, incluidas suscripciones. PayPal pide correo y nombre demo, no contraseña ni credenciales; tarjeta no envía ni persiste datos de tarjeta.
- Preferencias adicionales: vista compacta, reducción de movimiento, recordatorios, privacidad del teléfono y contacto preferido. Los avisos internos respetan el control de notificaciones de servicio.
- Comando `send_appointment_reminders`: genera avisos internos para citas en las próximas 24 horas respetando preferencias. Puede programarse en el Programador de tareas de Windows.
- Datos demo actualizados: agenda semanal lunes-viernes 08:00–17:00 y sábado 09:00–13:00; ubicaciones aproximadas en David, Ciudad de Panamá, Chitré, Santiago, Colón y La Chorrera.
- Mapa de Google Maps embebido sin API key y enlaces individuales de ubicación. No se fija la ubicación del usuario ni se muestra dirección exacta.
- Solo superusuario ve las citas completas de terceros; clientes y técnicos no participantes reciben títulos genéricos de ocupación en calendarios. Detalles de citas se restringen al superusuario y a sus participantes.
- En Django Admin, solo superusuario puede asignar roles ADMINISTRADOR/DESARROLLADOR o modificar privilegios staff/superuser. Staff no superusuario no puede elevar privilegios.

Migraciones nuevas en esta revisión: `stage4/0003_payment_checkout_and_preferences.py` y `service_requests/0005_appointment_reminder_sent.py`.

Para enviar recordatorios (opcional, recomendado programar una vez cada hora en Windows):
```powershell
python manage.py send_appointment_reminders
```
El comando notifica citas programadas/confirmadas que ocurren dentro de las próximas 24 horas, una sola vez por cita. El canal es notificación interna; el envío de correo aún requiere configurar un backend de email.

## Actualización adicional — módulos del proyecto final

Se incorpora la app `fieldservice` con cuatro módulos conectados a la base de datos:

1. **Equipos del cliente:** alta y edición de tipo, marca, modelo y descripción; desactivación lógica sin borrar el registro; bitácora de cambios; vinculación a solicitudes. La consulta de equipos vinculados está limitada al propietario, técnico asignado y personal administrativo autorizado.
2. **Listas de verificación:** el personal administrativo crea plantillas por tipo de servicio desde `Modulos → Configurar listas técnicas`; las tareas se copian como una lista independiente al iniciar el trabajo. El técnico asignado marca tareas y el backend impide completar una solicitud mientras existan tareas obligatorias pendientes. Se conserva el estado y quién marcó cada tarea.
3. **Garantías y reclamos:** el técnico asignado registra el alcance y vencimiento después de completar el servicio; el cliente propietario puede reclamar mientras la garantía está vigente; administración cambia el reclamo entre Pendiente, En revisión y Resuelto sin alterar la solicitud original.
4. **Centro de ayuda:** administración crea y publica artículos por categoría desde `Modulos → Administrar artículos`; usuarios autenticados buscan por título, palabras clave, categoría o contenido y pueden votar una sola vez por artículo (restricción única en base de datos).

Rutas principales: `/modulos/equipos/`, `/modulos/solicitud/<id>/checklist/`, `/modulos/reclamos/` y `/modulos/ayuda/`.

Migración nueva: `fieldservice.0001_initial`. Ejecutar `python manage.py migrate` después de actualizar el código.


## Integración PayPal Sandbox (Orders API v2)

PayPal ahora usa el flujo oficial de órdenes: ServiGo solicita un token OAuth2 al servidor Sandbox, crea una orden CAPTURE, redirige al comprador al enlace `approve` de PayPal y captura la orden al regresar. La suscripción Premium y el pago de servicios usan el mismo flujo. La aplicación no recibe ni almacena contraseñas o tarjetas.

Configuración local: copia `.env.example` como `.env` y configura `PAYPAL_MODE=sandbox`, `PAYPAL_CLIENT_ID` y `PAYPAL_CLIENT_SECRET` con los valores de una app Sandbox de PayPal Developer. Crea una cuenta de comprador Sandbox en el panel de PayPal para aprobar las pruebas. Luego ejecuta `python manage.py migrate` y reinicia Django. No subas `.env` a GitHub. Para callbacks desde un entorno remoto, la URL pública debe ser accesible desde el navegador del comprador.

Si no hay credenciales, ServiGo muestra una pantalla de configuración y no simula una aprobación.
