# Pendientes — conector de 2Clicks

Vuelve a [[INICIO]] · Enlaza con [[2clicks-indice]] · [[como-conectar-2clicks]] · [[mi-negocio]]

## Decisiones que esperan a Edgar
- **Qué eventos capturar.** 2Clicks puede mandar varios tipos de webhook
  (contacto nuevo, formulario enviado, oportunidad creada, etc.) — falta
  entrar a la cuenta de 2Clicks, en Automatizaciones/Webhooks, y decidir
  cuáles activar apuntando al receptor.
- **Confirmar el formato real del payload.** No hay documentación oficial de
  2Clicks a la mano — el receptor (`cerebro/bin/webhook_2clicks.py`) adivina
  nombres de campo comunes y guarda el JSON crudo como respaldo. En cuanto
  llegue el primer webhook real hay que revisar la nota generada y, si los
  datos no salen legibles, pedirle a Claude que ajuste la extracción.
- **Dónde va a correr el receptor.** Necesita estar prendido y con una URL
  pública (vía `cloudflared`/`ngrok`, o un servidor pequeño siempre
  encendido) para que 2Clicks le pueda pegar. Falta decidir cuál.
- **Configurar el correo para avisos de pago.** Edgar pidió que le avisen
  por email cuando 2Clicks reporte un pago — falta sacar una contraseña de
  aplicación (Gmail u otro proveedor) y definir las variables
  `CEREBRO_EMAIL_*`. Ver [[como-conectar-2clicks]] sección 5.
- **Confirmar cómo se ve un pago real en 2Clicks.** El receptor adivina que
  algo es un pago por el nombre del evento o por si trae un campo de monto
  — falta ver un webhook de pago real para confirmar que sí lo detecta y
  que los datos (monto, moneda, contacto) salen bien.

_Última actualización: 2026-08-31._
