# Download Video

Aplicación Android experimental con interfaz Kivy y motor yt-dlp.

## Compilación

El workflow de GitHub Actions compila el APK al hacer push a `main`/`master`, o manualmente desde Actions > Build Android APK > Run workflow.

El APK aparece como artefacto `Download-Video-APK`.

## Notas

- Requiere conexión a Internet.
- Los archivos se guardan en el directorio privado de la aplicación.
- El modo MP3 necesita FFmpeg disponible en el entorno Android; la conversión puede no funcionar en todas las compilaciones.
- Utiliza la aplicación únicamente con contenido que tengas derecho a descargar y respetando las condiciones de la plataforma.
- Este proyecto es una base inicial; algunos sitios pueden requerir actualizaciones del yt-dlp o componentes adicionales.
