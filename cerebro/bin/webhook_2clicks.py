#!/usr/bin/env python3
"""Receptor de webhooks de 2Clicks: guarda cada evento como nota en el cerebro.

Uso:
    python3 ~/cerebro/bin/webhook_2clicks.py

Variables de entorno:
    CEREBRO_2CLICKS_PUERTO   puerto donde escuchar (default 8765)
    CEREBRO_2CLICKS_TOKEN    token secreto que 2Clicks debe mandar, como
                             ?token=... en la URL o en el header
                             X-2Clicks-Token. Sin token el servidor acepta
                             cualquier POST -- solo úsalo así en pruebas
                             locales, nunca si expones el puerto a internet.

2Clicks necesita una URL pública para poder pegarle. Corre esto en tu compu
y expónlo con una herramienta como cloudflared o ngrok, por ejemplo:
    cloudflared tunnel --url http://localhost:8765
y pon esa URL (con ?token=... si configuraste uno) como "Webhook URL" en
2Clicks, en el evento que quieras capturar (contacto nuevo, formulario
enviado, oportunidad creada, etc.).

No hay documentación oficial de 2Clicks a la mano, así que este script
adivina nombres de campo comunes y, si no los encuentra, igual guarda el
JSON crudo completo para no perder nada. Ver detalles en
~/cerebro/2clicks/como-conectar-2clicks.md.

## Avisos de pago por email
Si el evento parece un pago (el nombre del evento incluye "payment"/"pago"/
"invoice"/"purchase"/"sale"/"charge"/"compra"/"venta", o el payload trae un
monto), además de la nota se manda un correo -- si configuraste SMTP:

    CEREBRO_EMAIL_SMTP_HOST         ej. smtp.gmail.com
    CEREBRO_EMAIL_SMTP_PUERTO       default 587
    CEREBRO_EMAIL_USUARIO           la cuenta que manda el correo
    CEREBRO_EMAIL_PASSWORD          su contraseña de aplicación (no la normal)
    CEREBRO_EMAIL_DESTINATARIO      a dónde avisar (default: el mismo USUARIO)

Sin esas variables, el pago se guarda igual (nota + `2clicks/pagos.md`) pero
no se manda el correo -- lo avisa por stderr. Ver
~/cerebro/2clicks/como-conectar-2clicks.md para cómo sacar una contraseña de
aplicación de Gmail (u otro proveedor).
"""
import json
import os
import smtplib
import subprocess
import sys
from datetime import datetime, timezone
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

CEREBRO = Path.home() / "cerebro"
CARPETA = CEREBRO / "2clicks"
PUERTO = int(os.environ.get("CEREBRO_2CLICKS_PUERTO", "8765"))
TOKEN = os.environ.get("CEREBRO_2CLICKS_TOKEN", "")

EMAIL_HOST = os.environ.get("CEREBRO_EMAIL_SMTP_HOST", "")
EMAIL_PUERTO = int(os.environ.get("CEREBRO_EMAIL_SMTP_PUERTO", "587"))
EMAIL_USUARIO = os.environ.get("CEREBRO_EMAIL_USUARIO", "")
EMAIL_PASSWORD = os.environ.get("CEREBRO_EMAIL_PASSWORD", "")
EMAIL_DESTINATARIO = os.environ.get("CEREBRO_EMAIL_DESTINATARIO", "") or EMAIL_USUARIO

PALABRAS_PAGO = ("payment", "pago", "invoice", "purchase", "sale", "charge", "compra", "venta")


def slug(texto: str) -> str:
    texto = "".join(c if c.isalnum() else "-" for c in texto.lower())
    while "--" in texto:
        texto = texto.replace("--", "-")
    return texto.strip("-")[:60] or "evento"


def primero(d: dict, *llaves):
    for llave in llaves:
        cur = d
        ok = True
        for parte in llave.split("."):
            if isinstance(cur, dict) and parte in cur:
                cur = cur[parte]
            else:
                ok = False
                break
        if ok and cur not in (None, ""):
            return cur
    return None


def construir_nota(payload: dict):
    evento = primero(payload, "event", "event_type", "type", "trigger", "action") or "evento"
    contacto = primero(payload, "contact.name", "contact.full_name", "name", "full_name",
                        "first_name")
    email = primero(payload, "contact.email", "email")
    telefono = primero(payload, "contact.phone", "phone", "contact.telefono")
    embudo = primero(payload, "funnel.name", "funnel_name", "pipeline.name", "pipeline_name",
                      "campaign", "campaign_name")

    ahora = datetime.now(timezone.utc)
    titulo = "2Clicks — %s%s" % (evento, (" — %s" % contacto) if contacto else "")
    nombre_archivo = "%s-%s.md" % (ahora.strftime("%Y-%m-%d-%H%M%S"), slug(str(evento)))

    lineas = [
        "# %s" % titulo,
        "",
        "Vuelve a [[INICIO]] · Enlaza con [[2clicks-indice]]",
        "",
        "- **Recibido:** %s UTC" % ahora.strftime("%Y-%m-%d %H:%M"),
        "- **Evento:** %s" % evento,
    ]
    if contacto:
        lineas.append("- **Contacto:** %s" % contacto)
    if email:
        lineas.append("- **Email:** %s" % email)
    if telefono:
        lineas.append("- **Teléfono:** %s" % telefono)
    if embudo:
        lineas.append("- **Embudo/pipeline:** %s" % embudo)

    lineas += [
        "",
        "## Payload crudo",
        "```json",
        json.dumps(payload, indent=2, ensure_ascii=False),
        "```",
    ]
    return nombre_archivo, "\n".join(lineas), str(evento)


def actualizar_indice(nombre_archivo: str, evento: str) -> None:
    indice = CARPETA / "2clicks-indice.md"
    if not indice.exists():
        indice.write_text(
            "# Índice — eventos de 2Clicks\n\n"
            "Vuelve a [[INICIO]] · Ver también [[como-conectar-2clicks]]\n\n"
            "Cada vez que 2Clicks manda un webhook aparece una fila nueva aquí "
            "y una nota propia con el detalle.\n\n"
            "## Últimos eventos\n",
            encoding="utf-8",
        )
    with indice.open("a", encoding="utf-8") as f:
        ahora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        f.write("- %s — %s — [[%s]]\n" % (ahora, evento, nombre_archivo[:-3]))


def es_pago(evento: str, payload: dict) -> bool:
    if any(p in evento.lower() for p in PALABRAS_PAGO):
        return True
    monto = primero(payload, "amount", "monto", "total", "price", "payment.amount",
                     "invoice.amount")
    return monto is not None


def registrar_pago(nombre_archivo: str, evento: str, payload: dict) -> dict:
    monto = primero(payload, "amount", "monto", "total", "price", "payment.amount",
                     "invoice.amount")
    moneda = primero(payload, "currency", "moneda", "payment.currency") or ""
    contacto = primero(payload, "contact.name", "contact.full_name", "name", "full_name") \
        or "sin nombre"

    pagos = CARPETA / "pagos.md"
    if not pagos.exists():
        pagos.write_text(
            "# Pagos recibidos vía 2Clicks\n\n"
            "Vuelve a [[INICIO]] · Ver también [[2clicks-indice]]\n\n"
            "## Registro\n",
            encoding="utf-8",
        )
    ahora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    with pagos.open("a", encoding="utf-8") as f:
        f.write("- %s — %s — %s %s — [[%s]]\n" %
                (ahora, contacto, monto if monto is not None else "?", moneda,
                 nombre_archivo[:-3]))

    return {"monto": monto, "moneda": moneda, "contacto": contacto}


def avisar_pago_por_email(evento: str, nombre_archivo: str, datos: dict) -> None:
    asunto = "💰 2Clicks: pago de %s%s — %s" % (
        datos["monto"] if datos["monto"] is not None else "monto sin identificar",
        (" %s" % datos["moneda"]) if datos["moneda"] else "",
        datos["contacto"],
    )
    cuerpo = (
        "Evento: %s\nContacto: %s\nMonto: %s %s\n\n"
        "Detalle completo: cerebro/2clicks/%s\n"
        "Registro de pagos: cerebro/2clicks/pagos.md"
    ) % (evento, datos["contacto"], datos["monto"], datos["moneda"], nombre_archivo)

    if not (EMAIL_HOST and EMAIL_USUARIO and EMAIL_PASSWORD and EMAIL_DESTINATARIO):
        print("[2clicks] pago detectado pero el email no está configurado "
              "(ver cerebro/2clicks/como-conectar-2clicks.md) -- queda igual en "
              "cerebro/2clicks/pagos.md", file=sys.stderr)
        return

    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = EMAIL_USUARIO
    msg["To"] = EMAIL_DESTINATARIO
    msg.set_content(cuerpo)
    try:
        with smtplib.SMTP(EMAIL_HOST, EMAIL_PUERTO, timeout=10) as s:
            s.starttls()
            s.login(EMAIL_USUARIO, EMAIL_PASSWORD)
            s.send_message(msg)
        print("[2clicks] aviso de pago mandado a %s" % EMAIL_DESTINATARIO, file=sys.stderr)
    except Exception as e:
        print("[2clicks] no pude mandar el aviso de pago por email: %s" % e, file=sys.stderr)


def guardar(payload: dict) -> str:
    CARPETA.mkdir(parents=True, exist_ok=True)
    nombre_archivo, contenido, evento = construir_nota(payload)
    (CARPETA / nombre_archivo).write_text(contenido, encoding="utf-8")
    actualizar_indice(nombre_archivo, evento)

    if es_pago(evento, payload):
        datos = registrar_pago(nombre_archivo, evento, payload)
        avisar_pago_por_email(evento, nombre_archivo, datos)

    try:
        subprocess.run(["git", "-C", str(CEREBRO), "add", "-A"], capture_output=True, timeout=5)
        subprocess.run(["git", "-C", str(CEREBRO), "commit", "-q", "-m",
                        "2clicks: %s" % evento], capture_output=True, timeout=5)
    except Exception:
        pass
    return nombre_archivo


class Receptor(BaseHTTPRequestHandler):
    def log_message(self, formato, *args):
        sys.stderr.write("[2clicks] " + (formato % args) + "\n")

    def _token_valido(self) -> bool:
        if not TOKEN:
            return True
        qs = parse_qs(urlparse(self.path).query)
        if qs.get("token", [""])[0] == TOKEN:
            return True
        return self.headers.get("X-2Clicks-Token", "") == TOKEN

    def do_POST(self):
        if not self._token_valido():
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b'{"ok": false, "error": "token invalido"}')
            return

        largo = int(self.headers.get("Content-Length", 0))
        crudo = self.rfile.read(largo) if largo else b""
        try:
            payload = json.loads(crudo) if crudo else {}
            if not isinstance(payload, dict):
                payload = {"data": payload}
        except json.JSONDecodeError:
            payload = {"raw": crudo.decode("utf-8", errors="replace")}

        try:
            nombre = guardar(payload)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "nota": nombre}).encode())
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"ok": False, "error": str(e)}).encode())

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"2Clicks -> cerebro: escuchando. Manda un POST con el webhook.")


def main() -> None:
    servidor = ThreadingHTTPServer(("0.0.0.0", PUERTO), Receptor)
    print("[2clicks] escuchando en http://0.0.0.0:%d (token %s)" %
          (PUERTO, "activado" if TOKEN else "DESACTIVADO -- no lo expongas a internet así"))
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
