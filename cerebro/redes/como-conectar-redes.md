# Cómo conectar tus redes sociales

Vuelve a [[INICIO]] · Ver también [[como-funciona-redes]] · [[como-conectar-2clicks]]

`cerebro/bin/publicar.py` es el que publica de verdad, pero necesita que
cada red te dé permiso primero. Cada plataforma tiene su propio proceso de
autorización — no lo puedo hacer yo por ti porque exige tu cuenta, tu
negocio y a veces tu teléfono. Aquí está el paso a paso.

## Facebook + Instagram (Meta Graph API)

Instagram se publica *a través de* tu página de Facebook, así que necesitas
las dos conectadas.

1. Tu cuenta de Instagram tiene que ser **Business o Creator**, y estar
   **vinculada a una página de Facebook** que administres (en Instagram:
   Configuración → Cuenta → Cambiar a cuenta profesional; y ahí mismo
   vincular la página).
2. Entra a [developers.facebook.com](https://developers.facebook.com/) →
   crea una app tipo "Business".
3. En la app, ve a **Herramientas → Graph API Explorer**, selecciona tu app
   y tu página, y pide los permisos: `pages_manage_posts`,
   `pages_read_engagement`, `instagram_basic`, `instagram_content_publish`.
4. Genera un **token de página** ahí mismo (el Explorer te deja elegir "Page
   Access Token"). Ese token dura poco — para uno de larga duración
   (~60 días, y renovable), sigue la guía de Meta de "Long-Lived Page
   Access Tokens" o pídele a Claude Code que te ayude con el intercambio
   (es una sola llamada a `/oauth/access_token`).
5. Con ese token, pide `GET /me/accounts` para confirmar tu **Page ID**, y
   `GET /{page-id}?fields=instagram_business_account` para tu **IG User
   ID**.
6. Guarda:
   ```bash
   export CEREBRO_META_ACCESS_TOKEN="..."
   export CEREBRO_META_PAGE_ID="..."
   export CEREBRO_META_IG_USER_ID="..."
   ```

**Ojo con Instagram:** la API solo publica desde una **URL pública** de la
imagen/video (no acepta subir un archivo de tu compu directo). Si tu
contenido vive solo en tu compu, primero necesitas subirlo a algún lado
público (tu propio hosting, 2Clicks si te da URLs de assets, etc.) y usar
esa URL con `--url`.

## YouTube (YouTube Data API v3)

1. Entra a [Google Cloud Console](https://console.cloud.google.com/) → crea
   un proyecto → activa la **YouTube Data API v3**.
2. En **Credenciales**, crea un **OAuth client ID** de tipo **Desktop app**
   (así puedes usar `http://localhost` como redirect sin más trámite).
3. Con el `client_id` y `client_secret` que te dio, corre en tu compu:
   ```bash
   python3 ~/cerebro/bin/oauth_local.py google \
     --client-id TU_CLIENT_ID --client-secret TU_CLIENT_SECRET \
     --scope "https://www.googleapis.com/auth/youtube.upload"
   ```
   Se abre el navegador, inicias sesión con la cuenta de YouTube donde
   quieres publicar, autorizas, y el script te imprime los tokens.
4. Guarda:
   ```bash
   export CEREBRO_YOUTUBE_CLIENT_ID="..."
   export CEREBRO_YOUTUBE_CLIENT_SECRET="..."
   export CEREBRO_YOUTUBE_REFRESH_TOKEN="..."   # del resultado del paso 3
   ```

Nota: mientras tu proyecto de Google Cloud esté en modo "Testing" (no
publicado/verificado), el refresh_token puede caducar cada 7 días. Si
`publicar.py youtube` empieza a fallar de repente, probablemente es eso —
vuelve a correr `oauth_local.py`.

## TikTok (Content Posting API)

Esta es la más lenta de las cuatro: TikTok exige que tu app pase su
**revisión** antes de dejarte publicar en público, y mientras tanto solo
publica en modo privado (solo tú lo ves).

1. Crea una cuenta en [developers.tiktok.com](https://developers.tiktok.com/)
   y una app nueva.
2. Pide el scope **Content Posting API** (`video.publish`/`video.upload`) —
   esto normalmente requiere que llenes un formulario explicando el uso y
   esperes la aprobación de TikTok (puede tardar días o semanas).
3. Mientras no esté aprobada, tu app queda "sin auditar": puede publicar,
   pero siempre en `privacy_level=SELF_ONLY` (solo lo ves tú), sin importar
   qué le pidas al script.
4. Cuando tengas `client_id`/`client_secret`, corre:
   ```bash
   python3 ~/cerebro/bin/oauth_local.py tiktok \
     --client-id TU_CLIENT_KEY --client-secret TU_CLIENT_SECRET \
     --scope "video.publish,video.upload"
   ```
   Si TikTok rechaza `http://localhost` como redirect (algunas apps solo
   aceptan HTTPS), registra la URL exacta que te pida en su consola y
   pásasela a `oauth_local.py` con `--redirect-uri`.
5. Guarda:
   ```bash
   export CEREBRO_TIKTOK_ACCESS_TOKEN="..."
   ```

**Importante:** no probé `publicar.py tiktok` contra una cuenta real porque
no hay credenciales de TikTok disponibles en este entorno — está escrito
según la documentación pública de su API, pero la primera vez que lo uses,
revisa la respuesta con cuidado y avísame si algo no cuadra para
ajustarlo.

## Email para avisos de pago

Esto no es una red social, pero usa el mismo patrón de variables de
entorno — está documentado en
[[como-conectar-2clicks]].

## Una vez conectada una red

No hace falta tocar nada más: en cuanto las variables de entorno de esa red
estén definidas, `python3 ~/cerebro/bin/publicar.py <esa-red> ...` va a
funcionar, y Claude Code puede correrlo por ti cuando le digas "publícalo".
