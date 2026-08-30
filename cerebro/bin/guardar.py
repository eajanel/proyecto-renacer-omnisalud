#!/usr/bin/env python3
"""Hook de guardado: al terminar cada turno, guarda la conversación y la commitea."""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

CEREBRO = Path.home() / "cerebro"
MAX_TURNOS = 24
MAX_TEXTO = 3000


def proyecto_actual(cwd: str) -> str:
    try:
        r = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True, timeout=3)
        if r.returncode == 0 and r.stdout.strip():
            return Path(r.stdout.strip()).name
    except Exception:
        pass
    return Path(cwd).name if cwd else "sin-proyecto"


def sacar_turnos(ruta: str) -> list:
    p = Path(ruta) if ruta else None
    if not p or not p.exists():
        return []
    turnos = []
    with open(p, encoding="utf-8", errors="replace") as f:
        for linea in f:
            try:
                e = json.loads(linea)
            except json.JSONDecodeError:
                continue
            if e.get("type") not in ("user", "assistant"):
                continue
            msg = e.get("message") or {}
            contenido = msg.get("content", "")
            textos, tools = [], []
            if isinstance(contenido, str):
                textos.append(contenido)
            elif isinstance(contenido, list):
                for c in contenido:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "text":
                        textos.append(c.get("text", ""))
                    elif c.get("type") == "tool_use":
                        tools.append(c.get("name", "?"))
            texto = "\n".join(t for t in textos if t.strip())
            if not texto and not tools:
                continue
            turnos.append({"rol": msg.get("role", e.get("type")),
                           "texto": texto[:MAX_TEXTO], "tools": tools})
    return turnos[-MAX_TURNOS * 2:]


def main() -> None:
    try:
        entrada = json.load(sys.stdin)
    except Exception:
        entrada = {}

    turnos = sacar_turnos(entrada.get("transcript_path", ""))
    if not turnos:
        return

    proy = proyecto_actual(entrada.get("cwd", ""))
    sid = entrada.get("session_id", "sesion")
    carpeta = CEREBRO / "proyectos" / proy / "sesiones"
    carpeta.mkdir(parents=True, exist_ok=True)

    ahora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lineas = ["# Sesión `%s` — %s" % (sid[:8], proy),
              "_Última actualización: %s_" % ahora, ""]
    for t in turnos:
        quien = "🧑 Tú" if t["rol"] == "user" else "🤖 Claude"
        lineas.append("### %s" % quien)
        if t["texto"]:
            lineas.append(t["texto"])
        if t["tools"]:
            lineas.append("_(herramientas: %s)_" % ", ".join(t["tools"]))
        lineas.append("")

    (carpeta / ("%s.md" % sid)).write_text("\n".join(lineas), encoding="utf-8")

    try:
        subprocess.run(["git", "-C", str(CEREBRO), "add", "-A"], capture_output=True, timeout=5)
        subprocess.run(["git", "-C", str(CEREBRO), "commit", "-q", "-m",
                        "sesión %s · %s" % (sid[:8], proy)], capture_output=True, timeout=5)
    except Exception:
        pass


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("[cerebro] no pude guardar: %s" % e, file=sys.stderr)
    sys.exit(0)
