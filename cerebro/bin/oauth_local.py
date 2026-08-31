#!/usr/bin/env python3
"""Ayudante genérico de OAuth2 (flujo "installed app"): abre el navegador,
captura el código en un servidor local, y lo cambia por tokens.

Corre esto UNA VEZ por plataforma, en tu propia compu (necesita navegador),
para sacar el refresh_token que luego guardas como variable de entorno.

Uso (YouTube):
    python3 ~/cerebro/bin/oauth_local.py google \\
        --client-id TU_CLIENT_ID --client-secret TU_CLIENT_SECRET \\
        --scope "https://www.googleapis.com/auth/youtube.upload"

Uso (TikTok):
    python3 ~/cerebro/bin/oauth_local.py tiktok \\
        --client-id TU_CLIENT_KEY --client-secret TU_CLIENT_SECRET \\
        --scope "video.publish,video.upload"

OJO con TikTok: su consola de desarrolladores normalmente exige que el
"redirect URI" esté registrado exacto, y muchas apps solo aceptan HTTPS (no
`http://localhost`). Si el paso de TikTok falla por eso, registra
`http://localhost:8766/callback` en la consola si te lo permite, o expón
este puerto con un túnel (cloudflared/ngrok) solo mientras autorizas, y
pásale esa URL https con `--redirect-uri`.

Al final imprime el JSON completo de tokens -- el que te importa guardar es
`refresh_token`. El `code` que capturó es de un solo uso, no sirve después.
"""
import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

PROVEEDORES = {
    "google": {
        "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "extra_auth": {"access_type": "offline", "prompt": "consent"},
    },
    "tiktok": {
        "auth_url": "https://www.tiktok.com/v2/auth/authorize/",
        "token_url": "https://open.tiktokapis.com/v2/oauth/token/",
        "extra_auth": {},
    },
}

capturado = {}


class Callback(BaseHTTPRequestHandler):
    def do_GET(self):
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        capturado["code"] = qs.get("code", [None])[0]
        capturado["error"] = qs.get("error", [None])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(
            "<html><body>Listo, ya puedes cerrar esta pestaña y volver a la "
            "terminal.</body></html>".encode())

    def log_message(self, *a):
        pass


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proveedor", choices=list(PROVEEDORES))
    ap.add_argument("--client-id", required=True)
    ap.add_argument("--client-secret", required=True)
    ap.add_argument("--scope", required=True)
    ap.add_argument("--puerto", type=int, default=8766)
    ap.add_argument("--redirect-uri", default=None,
                     help="Por si necesitas una URL https registrada (ej. TikTok) "
                          "en vez de http://localhost:<puerto>/callback")
    args = ap.parse_args()

    p = PROVEEDORES[args.proveedor]
    redirect_uri = args.redirect_uri or ("http://localhost:%d/callback" % args.puerto)

    params = {
        "client_id": args.client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": args.scope,
    }
    params.update(p["extra_auth"])
    url = p["auth_url"] + "?" + urllib.parse.urlencode(params)

    print("Abre esta URL, autoriza, y vuelve aquí:\n%s\n" % url)
    try:
        webbrowser.open(url)
    except Exception:
        pass

    servidor = HTTPServer(("localhost", args.puerto), Callback)
    print("Esperando el redirect en %s ..." % redirect_uri)
    while "code" not in capturado:
        servidor.handle_request()

    if capturado.get("error"):
        print("Error de autorización: %s" % capturado["error"], file=sys.stderr)
        sys.exit(1)

    datos = urllib.parse.urlencode({
        "client_id": args.client_id,
        "client_secret": args.client_secret,
        "code": capturado["code"],
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri,
    }).encode()
    req = urllib.request.Request(p["token_url"], data=datos)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            tokens = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print("Error cambiando el código por tokens: %s" %
              e.read().decode("utf-8", errors="replace"), file=sys.stderr)
        sys.exit(1)

    print("\nTokens recibidos:")
    print(json.dumps(tokens, indent=2, ensure_ascii=False))
    print("\nGuarda el refresh_token en la variable de entorno correspondiente "
          "-- ver ~/cerebro/redes/como-conectar-redes.md.")


if __name__ == "__main__":
    main()
