#!/usr/bin/env python3
"""Busca dentro de tu cerebro: python3 ~/cerebro/bin/buscar.py "tu pregunta" """
import re
import sys
from pathlib import Path

CEREBRO = Path.home() / "cerebro"
VACIAS = {"de", "la", "el", "los", "las", "que", "y", "a", "en", "un", "una",
          "con", "por", "para", "del", "se", "es", "lo", "al", "como", "mi", "tu"}


def main() -> None:
    if len(sys.argv) < 2:
        print('Uso: python3 ~/cerebro/bin/buscar.py "tu pregunta"')
        sys.exit(0)

    pregunta = " ".join(sys.argv[1:]).lower()
    palabras = [p for p in re.findall(r"\w+", pregunta) if p not in VACIAS and len(p) > 2]
    if not palabras:
        print("Dame una pregunta con un poco más de sustancia.")
        sys.exit(0)

    resultados = []
    for archivo in CEREBRO.rglob("*.md"):
        if ".git" in archivo.parts:
            continue
        try:
            texto = archivo.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for parrafo in texto.split("\n\n"):
            bajo = parrafo.lower()
            puntos = sum(bajo.count(p) for p in palabras)
            distintas = sum(1 for p in palabras if p in bajo)
            if distintas == 0:
                continue
            resultados.append((distintas * 10 + puntos, archivo, parrafo.strip()))

    resultados.sort(key=lambda r: r[0], reverse=True)
    if not resultados:
        print("No encontré nada en tu cerebro sobre eso todavía.")
        sys.exit(0)

    for _, archivo, parrafo in resultados[:6]:
        try:
            fuente = "~/%s" % archivo.relative_to(Path.home())
        except ValueError:
            fuente = str(archivo)
        print("\n━━━ %s" % fuente)
        print(parrafo[:900])


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("[cerebro] error buscando: %s" % e, file=sys.stderr)
    sys.exit(0)
