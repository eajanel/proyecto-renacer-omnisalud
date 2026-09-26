# Embudo de venta — Renacer OmniSalud

## Las 4 páginas (y el recorrido del cliente)

```
index.html (landing)  →  gracias.html (registro)  →  clase en vivo por Zoom
                                                          ↓
            gracias.html?compra=1  ←  pasarela de pago  ←  compra.html  ←  ventas.html
```

| Página | Para qué sirve |
|---|---|
| `index.html` | **Landing page.** Registro gratis a tu clase en vivo por Zoom. |
| `gracias.html` | **Thank you page.** Tiene 2 modos: después de registrarse (normal) y después de pagar (`?compra=1`). |
| `ventas.html` | **Sales page.** Tu historia, los 4 pilares, las 12 semanas, precio y preguntas frecuentes. |
| `compra.html` | **Purchase page.** Pide datos del cliente y lo manda a tu link de pago. |

## Lo único que tienes que editar: `config.js`
Todo lo que falte aparece en **amarillo como [PENDIENTE]** en las páginas. Faltan:

- [ ] `precio` (y si quieres `precioAntes`, `pagosPlazos`)
- [ ] `linkPago` — crea un link de cobro en Stripe, Mercado Pago, Hotmart o PayPal.
      En la pasarela configura que al pagar regrese a `https://TU-DOMINIO/gracias.html?compra=1`
- [ ] `fechaClase` y `linkZoom`
- [ ] `linkWhatsapp` — grupo de recordatorios
- [ ] `formEndpoint` — dónde se guardan los registros (ej. Formspree gratis). Sin esto, los datos NO se guardan.
- [ ] `emailContacto`
- [ ] `garantiaDias` — opcional; si lo dejas vacío, no se muestra garantía.

## Fotos
- `img/edgar.jpg` — tu foto actual (vertical, de preferencia).
- `img/edgar-antes.jpg` — opcional, foto de antes.

## Antes de publicar
- Escribe tu **aviso de privacidad** y **términos y condiciones** (los links del footer están en `#`).
- No agregues testimonios hasta tenerlos reales y con permiso.
- Mantén el aviso médico: protege a tus clientes (sobre todo con ayuno + medicamentos) y a ti.

## Cómo publicarlo
Son archivos estáticos: súbelos tal cual a Netlify, Vercel, GitHub Pages o tu hosting.
