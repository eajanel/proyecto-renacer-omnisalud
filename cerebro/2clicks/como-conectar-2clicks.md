# Cómo conectar 2Clicks a tu cerebro

Vuelve a [[INICIO]] · Ver también [[como-funciona-mi-cerebro]] · [[2clicks-indice]] · [[mi-negocio]]

2Clicks (tu plataforma de embudos/CRM, parecida a GoHighLevel) puede avisarle
a otras herramientas cada vez que pasa algo — contacto nuevo, formulario
enviado, oportunidad creada — mandando un **webhook**: un POST con los datos
en JSON a una URL que tú le des. `cerebro/bin/webhook_2clicks.py` es esa URL:
recibe el webhook y guarda una nota nueva en `cerebro/2clicks/`, enlazada a
[[2clicks-indice]] y commiteada, igual que hace el resto del cerebro.

## 1. Prende el receptor

```bash
python3 ~/cerebro/bin/webhook_2clicks.py
```

Sin dependencias que instalar — usa solo Python estándar. Por default
escucha en el puerto `8765`.

Antes de exponerlo a internet, define un token secreto (cualquier cosa que
2Clicks y tú compartan) para que nadie más pueda mandarle datos falsos a tu
cerebro:

```bash
export CEREBRO_2CLICKS_TOKEN="pon-aqui-algo-largo-y-al-azar"
python3 ~/cerebro/bin/webhook_2clicks.py
```

## 2. Dale una URL pública

2Clicks necesita poder pegarle a tu receptor desde internet, y tu compu
normalmente no tiene una IP pública fija. La forma más simple es un túnel:

```bash
cloudflared tunnel --url http://localhost:8765
```

(o `ngrok http 8765` si prefieres ngrok). Eso te da una URL tipo
`https://algo-al-azar.trycloudflare.com` mientras el túnel esté corriendo.

Si quieres que quede prendido todo el tiempo (no solo cuando tu compu está
encendida), la alternativa es correr este mismo script en un servidor
pequeño siempre activo — eso es una decisión aparte, ver [[2clicks]] en
pendientes.

## 3. Configura el webhook en 2Clicks

Dentro de tu cuenta de 2Clicks, busca la sección de **Automatizaciones /
Webhooks** (o "Integraciones") y agrega la URL del paso anterior como
destino del evento que quieras capturar, agregando el token si configuraste
uno:

```
https://tu-url-del-tunel/?token=pon-aqui-algo-largo-y-al-azar
```

No tengo la documentación oficial de 2Clicks a la mano, así que los nombres
exactos de menú pueden variar. Si no encuentras la sección, busca "webhook"
en la configuración o pregúntale a soporte de 2Clicks.

## 4. Qué hace con cada evento

El receptor no conoce el formato exacto del payload de 2Clicks, así que:

- Intenta leer campos comunes (`event`/`type`, `contact.name`/`email`/
  `phone`, `funnel`/`pipeline`) y los muestra ordenados arriba de la nota.
- **Siempre** guarda el JSON crudo completo abajo, para no perder nada
  aunque la extracción falle.

La primera vez que llegue un webhook real, revisa la nota que se generó en
`cerebro/2clicks/`. Si los datos no salen legibles, mándamelos (a Claude) y
ajusto `construir_nota()` en `webhook_2clicks.py` a los nombres de campo
reales.

## 5. Aviso por email cuando hay un pago

Si el evento que llega parece un pago (el nombre incluye "payment"/"pago"/
"invoice"/"purchase"/"sale"/"charge"/"compra"/"venta", o trae un monto), el
receptor además guarda el pago en `cerebro/2clicks/pagos.md` y **manda un
correo** — si configuraste SMTP:

```bash
export CEREBRO_EMAIL_SMTP_HOST="smtp.gmail.com"
export CEREBRO_EMAIL_SMTP_PUERTO="587"
export CEREBRO_EMAIL_USUARIO="tu-correo@gmail.com"
export CEREBRO_EMAIL_PASSWORD="tu-contraseña-de-aplicación"
export CEREBRO_EMAIL_DESTINATARIO="edgarajanel@gmail.com"   # a dónde llega el aviso
```

Con Gmail no sirve tu contraseña normal — necesitas una **contraseña de
aplicación**:
1. Activa la verificación en 2 pasos en tu cuenta de Google (si no la
   tienes).
2. Ve a [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords),
   crea una para "Correo", y usa esos 16 caracteres como
   `CEREBRO_EMAIL_PASSWORD`.

Si usas otro proveedor de correo, el mismo patrón aplica — solo cambia
`CEREBRO_EMAIL_SMTP_HOST`/`PUERTO` por los de tu proveedor.

Sin esas variables, el pago se sigue guardando en `pagos.md` y en su nota
propia — solo que no llega el correo, y el receptor lo avisa por su propia
consola.

## Ver también
- [[2clicks-indice]] — lista de todos los eventos recibidos.
- [[como-funciona-mi-cerebro]] — la regla general de cómo se guarda el
  conocimiento en este cerebro.
- [[como-conectar-redes]] — el mismo patrón, para publicar en redes
  sociales.
