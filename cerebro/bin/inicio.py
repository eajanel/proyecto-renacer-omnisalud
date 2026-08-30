#!/usr/bin/env python3
"""Hook de arranque: le inyecta memoria a cada sesión nueva de Claude Code."""
import subprocess
import sys
from pathlib import Path

CEREBRO = Path.home() / "cerebro"
MAX_HILOS = 4000
MAX_SESION = 2500


def proyecto_actual() -> str:
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True, timeout=3)
        if r.returncode == 0 and r.stdout.strip():
            return Path(r.stdout.strip()).name
    except Exception:
        pass
    return Path.cwd().name


def leer(p: Path, limite: int) -> str:
    try:
        t = p.read_text(encoding="utf-8", errors="replace").strip()
        return t[:limite] + ("\n\n…(recortado)" if len(t) > limite else "")
    except Exception:
        return ""


def ultima_sesion(carpeta: Path) -> str:
    try:
        archivos = sorted(carpeta.glob("*.md"), key=lambda f: f.stat().st_mtime, reverse=True)
        return leer(archivos[0], MAX_SESION) if archivos else ""
    except Exception:
        return ""


def main() -> None:
    proy = proyecto_actual()
    base = CEREBRO / "proyectos" / proy
    partes = ["# 🧠 TU CEREBRO — memoria cargada",
              "**Proyecto actual: `%s`**" % proy]

    hilos = leer(base / "hilos-abiertos.md", MAX_HILOS)
    if hilos:
        partes.append("## 🧵 Dónde te quedaste\n" + hilos)
    else:
        partes.append("## 🧵 Dónde te quedaste\n_Nada anotado de este proyecto todavía. "
                      "Cuando avancen en algo importante, escríbelo en "
                      "`~/cerebro/proyectos/%s/hilos-abiertos.md`._" % proy)

    try:
        pend = sorted((CEREBRO / "pendientes").glob("*.md"))
    except Exception:
        pend = []
    if pend:
        lineas = []
        for f in pend[:5]:
            primera = ""
            try:
                for l in f.read_text(encoding="utf-8", errors="replace").splitlines():
                    if l.strip():
                        primera = l.strip().lstrip("# ").strip()
                        break
            except Exception:
                pass
            lineas.append("- **`%s`** — %s" % (f.name, primera[:110]))
        extra = "\n- _…y %d más_" % (len(pend) - 5) if len(pend) > 5 else ""
        partes.append("## 📥 Pendientes\n" + "\n".join(lineas) + extra)

    ses = ultima_sesion(base / "sesiones")
    if ses:
        partes.append("## 🕒 Tu última conversación en este proyecto\n" + ses)

    try:
        mems = sorted((CEREBRO / "memoria").glob("*.md"))
    except Exception:
        mems = []
    if mems:
        partes.append("## 📔 Lo que aprendiste (memoria permanente)\n" +
                      "\n".join("- `%s`" % m.name for m in mems[:15]))

    partes.append(
        "## 📋 Tu protocolo\n"
        "Antes de cerrar un avance importante:\n"
        "1. Actualiza `~/cerebro/proyectos/%s/hilos-abiertos.md` con el estado nuevo.\n"
        "2. Si aprendiste algo que sirve para siempre, guárdalo en `~/cerebro/memoria/`.\n"
        "3. Enlaza cada nota nueva con `[[dobles corchetes]]` a las que se le parecen.\n"
        "4. Commitea: `cd ~/cerebro && git add -A && git commit -q -m \"<qué cambió>\"`\n\n"
        "_Si el cerebro contradice lo que ves, **verifica primero** y corrígelo en el mismo turno._" % proy
    )
    print("\n\n".join(partes))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("[cerebro] no pude cargar la memoria: %s" % e, file=sys.stderr)
    sys.exit(0)
