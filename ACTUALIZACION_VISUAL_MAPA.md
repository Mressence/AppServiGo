# Actualización visual y mapa ServiGo

## Cambios incluidos

- Sustitución de Leaflet/CARTO por **MapLibre GL JS 5.6.2**.
- Mapa base **OpenFreeMap – estilo Liberty** (`https://tiles.openfreemap.org/styles/liberty`). No se configura token, API Key ni credencial de pago.
- Se conserva el origen de datos de técnicos aprobados, sus coordenadas (incluidos los puntos aproximados de demostración ya existentes), marcadores, ventanas emergentes y enlaces a perfiles públicos.
- Controles de zoom, brújula, escala métrica, ajuste de vista a los marcadores y redimensionado adaptable.
- Rediseño de la pantalla del mapa y tarjetas de profesionales, con ajustes para pantallas pequeñas.
- Renovación de estilos globales de navegación, superficies, formularios, sombras, botones y acceso a soporte.
- Actualización de colores del chat para integrarlo con los temas claro y oscuro y mejora de su distribución en móviles.

## Para probar

1. Descomprime el ZIP.
2. Instala las dependencias: `pip install -r requirements.txt`.
3. Ejecuta `python manage.py migrate` si es una instalación nueva o la base de datos necesita migraciones.
4. Inicia el servidor con el archivo `INICIAR_SERVIGO_HTTP_HTTPS.bat` o `python manage.py runserver`.
5. Inicia sesión y abre **Explorar → Mapa de técnicos**. Para probar el mapa y sus recursos externos necesitas conexión a Internet.

## Dependencia externa del mapa

El mapa no necesita una clave privada ni una cuenta de facturación. MapLibre GL JS se carga desde un CDN y el estilo/teselas desde OpenFreeMap; por tanto, la visualización requiere conexión a Internet y está sujeta a la disponibilidad y condiciones de uso del servicio público OpenFreeMap.
