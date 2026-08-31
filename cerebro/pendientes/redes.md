# Pendientes — publicar y automatizar redes sociales

Vuelve a [[INICIO]] · Enlaza con [[como-conectar-redes]] · [[como-funciona-redes]] · [[mi-negocio]]

Edgar quiere: Instagram, Facebook, TikTok y YouTube conectados — revisión y
mejora de contenido siempre por Claude Code, y publicación automática en las
redes que queden conectadas con su API.

## Decisiones/trámites que le tocan a Edgar
- **Facebook + Instagram.** Crear la app en developers.facebook.com,
  vincular la cuenta de Instagram (Business/Creator) a la página de
  Facebook, y sacar el token de página de larga duración. Paso a paso en
  [[como-conectar-redes]].
- **YouTube.** Crear el proyecto en Google Cloud, activar la YouTube Data
  API v3, crear el OAuth client, y correr `oauth_local.py` una vez para
  sacar el refresh_token.
- **TikTok.** Crear la app en developers.tiktok.com y **pedir la
  aprobación** de la Content Posting API — esta es la que más tiempo puede
  tardar (revisión de TikTok). Mientras no esté aprobada, solo puede
  publicar en modo privado (solo Edgar lo ve).
- **Probar `publicar.py tiktok` contra una cuenta real.** Se escribió según
  la documentación pública de TikTok pero nunca contra una cuenta real —
  falta correr una prueba real y ajustar si algo no cuadra.
- **Decidir dónde alojar imágenes/videos para Instagram.** La API de
  Instagram exige una URL pública (no admite subir un archivo local) — falta
  elegir dónde van a vivir esas URLs (hosting propio, 2Clicks, u otro).

_Última actualización: 2026-08-31._
