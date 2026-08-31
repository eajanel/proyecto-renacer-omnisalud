#!/usr/bin/env python3
"""Publica contenido en redes sociales y lo registra en el cerebro.

Uso:
    python3 ~/cerebro/bin/publicar.py facebook --caption "texto" --archivo foto.jpg
    python3 ~/cerebro/bin/publicar.py facebook --caption "texto" --url https://.../foto.jpg
    python3 ~/cerebro/bin/publicar.py instagram --caption "texto" --url https://.../foto.jpg
    python3 ~/cerebro/bin/publicar.py instagram --caption "texto" --url https://.../video.mp4 --video
    python3 ~/cerebro/bin/publicar.py youtube --titulo "..." --descripcion "..." --archivo video.mp4
    python3 ~/cerebro/bin/publicar.py tiktok --caption "texto" --url https://.../video.mp4

Requiere variables de entorno según la red (ver
~/cerebro/redes/como-conectar-redes.md para cómo conseguirlas):

    Facebook/Instagram (Meta Graph API):
        CEREBRO_META_ACCESS_TOKEN   token de página, de larga duración
        CEREBRO_META_PAGE_ID        id de tu página de Facebook
        CEREBRO_META_IG_USER_ID     id de tu cuenta de Instagram (solo instagram)

    YouTube (YouTube Data API v3):
        CEREBRO_YOUTUBE_CLIENT_ID
        CEREBRO_YOUTUBE_CLIENT_SECRET
        CEREBRO_YOUTUBE_REFRESH_TOKEN

    TikTok (Content Posting API):
        CEREBRO_TIKTOK_ACCESS_TOKEN

IMPORTANTE sobre Instagram: la API de Meta exige que la imagen/video esté en
una URL pública (no puede subir un archivo local directo) -- por eso
`instagram` solo acepta `--url`, nunca `--archivo`.

IMPORTANTE sobre TikTok: implementado según la documentación pública de su
Content Posting API v2, pero sin poder probarlo contra una cuenta real --
no hay credenciales de TikTok disponibles en este entorno. Si tu app de
TikTok no pasó su revisión, TikTok fuerza `privacy_level=SELF_ONLY` (solo tú
lo ves) sin importar qué le pidas. Antes de confiar en esto, haz una prueba
y revisa la respuesta con cuidado -- y si algo no cuadra con lo que dice la
documentación actual de TikTok, avísame para ajustarlo.
"""
import argparse
import json
import mimetypes
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path

CEREBRO = Path.home() / "cerebro"
META_API_VERSION = "v21.0"


def _env(nombre: str) -> str:
    valor = os.environ.get(nombre, "")
    if not valor:
        raise RuntimeError(
            "Falta la variable de entorno %s -- ver "
            "cerebro/redes/como-conectar-redes.md" % nombre)
    return valor


def _leer(req, timeout=30):
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", errors="replace")
        raise RuntimeError("HTTP %d: %s" % (e.code, cuerpo))


def _get(url: str):
    return _leer(urllib.request.Request(url))


def _post_form(url: str, campos: dict):
    datos = urllib.parse.urlencode(campos).encode()
    return _leer(urllib.request.Request(url, data=datos))


def _multipart_body(campos: dict, archivo_campo: str, archivo: Path):
    boundary = uuid.uuid4().hex
    partes = []
    for k, v in campos.items():
        partes.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" %
                        (boundary, k, v)).encode())
    tipo = mimetypes.guess_type(str(archivo))[0] or "application/octet-stream"
    encabezado = ("--%s\r\nContent-Disposition: form-data; name=\"%s\"; filename=\"%s\"\r\n"
                  "Content-Type: %s\r\n\r\n" % (boundary, archivo_campo, archivo.name, tipo)).encode()
    cierre = ("\r\n--%s--\r\n" % boundary).encode()
    cuerpo = b"".join(partes) + encabezado + archivo.read_bytes() + cierre
    return cuerpo, "multipart/form-data; boundary=%s" % boundary


def _post_multipart(url: str, campos: dict, archivo_campo: str, archivo: Path):
    cuerpo, content_type = _multipart_body(campos, archivo_campo, archivo)
    req = urllib.request.Request(url, data=cuerpo, headers={"Content-Type": content_type})
    return _leer(req, timeout=120)


# ---- Facebook / Instagram (Meta Graph API) ---------------------------------

def publicar_facebook(caption: str, archivo: str = None, url: str = None):
    token = _env("CEREBRO_META_ACCESS_TOKEN")
    page_id = _env("CEREBRO_META_PAGE_ID")
    if archivo:
        campos = {"caption": caption, "access_token": token}
        return _post_multipart(
            "https://graph.facebook.com/%s/%s/photos" % (META_API_VERSION, page_id),
            campos, "source", Path(archivo))
    if url:
        campos = {"url": url, "caption": caption, "access_token": token}
        return _post_form("https://graph.facebook.com/%s/%s/photos" % (META_API_VERSION, page_id),
                           campos)
    campos = {"message": caption, "access_token": token}
    return _post_form("https://graph.facebook.com/%s/%s/feed" % (META_API_VERSION, page_id), campos)


def _esperar_media_listo(creation_id: str, token: str, intentos=15, espera=3) -> None:
    for _ in range(intentos):
        estado = _get("https://graph.facebook.com/%s/%s?fields=status_code&access_token=%s" %
                       (META_API_VERSION, creation_id, token))
        codigo = estado.get("status_code")
        if codigo == "FINISHED":
            return
        if codigo == "ERROR":
            raise RuntimeError("Meta no pudo procesar el media: %s" % estado)
        time.sleep(espera)
    raise RuntimeError("El media sigue procesándose después de %d intentos -- "
                        "vuelve a intentar la publicación en un rato" % intentos)


def publicar_instagram(caption: str, url: str, es_video: bool = False):
    token = _env("CEREBRO_META_ACCESS_TOKEN")
    ig_id = _env("CEREBRO_META_IG_USER_ID")
    campo_media = "video_url" if es_video else "image_url"
    campos = {campo_media: url, "caption": caption, "access_token": token}
    if es_video:
        campos["media_type"] = "REELS"
    creado = _post_form("https://graph.facebook.com/%s/%s/media" % (META_API_VERSION, ig_id), campos)
    creation_id = creado["id"]
    _esperar_media_listo(creation_id, token)
    return _post_form("https://graph.facebook.com/%s/%s/media_publish" % (META_API_VERSION, ig_id),
                       {"creation_id": creation_id, "access_token": token})


# ---- YouTube (YouTube Data API v3) -----------------------------------------

def _youtube_access_token() -> str:
    datos = urllib.parse.urlencode({
        "client_id": _env("CEREBRO_YOUTUBE_CLIENT_ID"),
        "client_secret": _env("CEREBRO_YOUTUBE_CLIENT_SECRET"),
        "refresh_token": _env("CEREBRO_YOUTUBE_REFRESH_TOKEN"),
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=datos)
    return _leer(req)["access_token"]


def publicar_youtube(archivo: str, titulo: str, descripcion: str, privacidad: str = "private"):
    token = _youtube_access_token()
    ruta = Path(archivo)
    metadata = json.dumps({
        "snippet": {"title": titulo, "description": descripcion},
        "status": {"privacyStatus": privacidad},
    }).encode()
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=metadata,
        headers={
            "Authorization": "Bearer %s" % token,
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/*",
            "X-Upload-Content-Length": str(ruta.stat().st_size),
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        upload_url = r.headers.get("Location")
    if not upload_url:
        raise RuntimeError("YouTube no devolvió una URL de subida")

    video_bytes = ruta.read_bytes()
    req2 = urllib.request.Request(
        upload_url, data=video_bytes, method="PUT",
        headers={"Content-Type": "video/*", "Content-Length": str(len(video_bytes))})
    return _leer(req2, timeout=900)


# ---- TikTok (Content Posting API v2) ---------------------------------------

def publicar_tiktok(caption: str, url: str, publico: bool = False):
    token = _env("CEREBRO_TIKTOK_ACCESS_TOKEN")
    cuerpo = json.dumps({
        "post_info": {
            "title": caption,
            "privacy_level": "PUBLIC_TO_EVERYONE" if publico else "SELF_ONLY",
        },
        "source_info": {"source": "PULL_FROM_URL", "video_url": url},
    }).encode()
    req = urllib.request.Request(
        "https://open.tiktokapis.com/v2/post/publish/video/init/",
        data=cuerpo,
        headers={"Authorization": "Bearer %s" % token,
                 "Content-Type": "application/json; charset=UTF-8"})
    return _leer(req, timeout=30)


# ---- registro en el cerebro -------------------------------------------------

def registrar_en_indice(plataforma: str, resultado: dict, detalle: str) -> None:
    indice = CEREBRO / "redes" / "redes-indice.md"
    referencia = (resultado.get("id")
                  or (resultado.get("data") or {}).get("publish_id")
                  or "?")
    ahora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    indice.parent.mkdir(parents=True, exist_ok=True)
    with indice.open("a", encoding="utf-8") as f:
        f.write("- %s — %s — `%s` — %s\n" % (ahora, plataforma, referencia, detalle[:80]))
    try:
        subprocess.run(["git", "-C", str(CEREBRO), "add", "-A"], capture_output=True, timeout=5)
        subprocess.run(["git", "-C", str(CEREBRO), "commit", "-q", "-m",
                        "redes: publicado en %s" % plataforma], capture_output=True, timeout=5)
    except Exception:
        pass


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="plataforma", required=True)

    p_fb = sub.add_parser("facebook")
    p_fb.add_argument("--caption", default="")
    grupo = p_fb.add_mutually_exclusive_group()
    grupo.add_argument("--archivo")
    grupo.add_argument("--url")

    p_ig = sub.add_parser("instagram")
    p_ig.add_argument("--url", required=True)
    p_ig.add_argument("--caption", default="")
    p_ig.add_argument("--video", action="store_true")

    p_yt = sub.add_parser("youtube")
    p_yt.add_argument("--archivo", required=True)
    p_yt.add_argument("--titulo", required=True)
    p_yt.add_argument("--descripcion", default="")
    p_yt.add_argument("--privacidad", choices=["private", "unlisted", "public"], default="private")

    p_tt = sub.add_parser("tiktok")
    p_tt.add_argument("--url", required=True)
    p_tt.add_argument("--caption", default="")
    p_tt.add_argument("--publico", action="store_true")

    args = ap.parse_args()

    try:
        if args.plataforma == "facebook":
            resultado = publicar_facebook(args.caption, archivo=args.archivo, url=args.url)
            detalle = args.caption
        elif args.plataforma == "instagram":
            resultado = publicar_instagram(args.caption, args.url, es_video=args.video)
            detalle = args.caption
        elif args.plataforma == "youtube":
            resultado = publicar_youtube(args.archivo, args.titulo, args.descripcion, args.privacidad)
            detalle = args.titulo
        else:
            resultado = publicar_tiktok(args.caption, args.url, publico=args.publico)
            detalle = args.caption
    except Exception as e:
        print("[publicar] error: %s" % e, file=sys.stderr)
        sys.exit(1)

    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    registrar_en_indice(args.plataforma, resultado, detalle)


if __name__ == "__main__":
    main()
