# Cómo activar tu cerebro en tu computadora

Esta carpeta `cerebro/` ya está completa y viviendo dentro del repo
`proyecto-renacer-omnisalud`. Lo que falta son unos pasos que solo tienen
sentido en TU máquina (donde sí hay pantalla y donde vive tu Claude Code de
verdad). Hazlos en orden, uno a la vez.

## 1. Clona el repo en tu compu

```bash
git clone <url-de-tu-repo> proyecto-renacer-omnisalud
cd proyecto-renacer-omnisalud
git checkout claude/obsidian-brain-setup-0zihhm
```

## 2. Conecta `~/cerebro` a la carpeta del repo

Los hooks buscan tu cerebro siempre en `~/cerebro`. Para que eso apunte a la
carpeta que ya está en el repo (y así cada guardado quede versionado con
git), crea un enlace:

**Mac / Linux:**
```bash
ln -s "$(pwd)/cerebro" ~/cerebro
```

**Windows (PowerShell, como administrador):**
```powershell
New-Item -ItemType SymbolicLink -Path "$HOME\cerebro" -Target "$(Get-Location)\cerebro"
```

Si ya tenías un `~/cerebro` de antes (por ejemplo, siguiendo el CEREBRO.md
original), **no lo borres**: dime y vemos cómo fusionar las dos memorias.

## 3. Instala Obsidian (si no lo tienes)

Es una app gratis que dibuja tus notas como una red. ~100 MB.

- **Mac con Homebrew:** `brew install --cask obsidian`
- **Windows con winget:** `winget install Obsidian.Obsidian`
- **Cualquier otro caso:** bájalo de https://obsidian.md

## 4. Ábrelo y conéctale el cerebro

1. Abre Obsidian.
2. En la pantalla de bienvenida, dale a **"Open folder as vault"**.
3. Navega a `~/cerebro` (o a `proyecto-renacer-omnisalud/cerebro` si no
   hiciste el symlink) y selecciónala.
4. Si pregunta si confías en la carpeta, dile que sí — es tuya.
5. Dale clic al ícono de **Graph view** (tres puntos conectados) en la
   barra izquierda. Ahí está tu red.

## 5. Conecta los hooks a tu Claude Code

Corre esto con Python (usa `python3` en Mac/Linux, `python` en Windows):

```python
import json
from pathlib import Path
import shutil
import sys

home = Path.home()
f = home / ".claude" / "settings.json"
BIN = home / "cerebro" / "bin"
py = sys.executable

d = {}
if f.exists():
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        shutil.copy(f, f.with_suffix(".json.respaldo"))
    except Exception:
        d = {}

hooks = d.setdefault("hooks", {})

def ya_esta(evento, fragmento):
    return any(fragmento in json.dumps(m) for m in hooks.get(evento, []))

if not ya_esta("SessionStart", "inicio.py"):
    hooks.setdefault("SessionStart", []).append(
        {"hooks": [{"type": "command",
                    "command": '"%s" "%s"' % (py, BIN / "inicio.py"),
                    "timeout": 20}]})

if not ya_esta("Stop", "guardar.py"):
    hooks.setdefault("Stop", []).append(
        {"hooks": [{"type": "command",
                    "command": '"%s" "%s"' % (py, BIN / "guardar.py"),
                    "timeout": 20}]})

f.parent.mkdir(parents=True, exist_ok=True)
f.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
json.loads(f.read_text(encoding="utf-8"))
print("✅ 2 hooks conectados (arranque · guardado)")
```

Si ya existía un `~/.claude/settings.json`, este script lo respalda solo
(`settings.json.respaldo`) antes de tocarlo. Se puede correr dos veces sin
romper nada.

## 6. Activa tu protocolo (`CLAUDE.md`)

```bash
mkdir -p ~/.claude
[ -f ~/.claude/CLAUDE.md ] && cp ~/.claude/CLAUDE.md ~/.claude/CLAUDE.md.respaldo
cp ~/cerebro/CLAUDE.md ~/.claude/CLAUDE.md
```

Si ya tenías un `CLAUDE.md` con reglas tuyas, se respaldó — pégame las dos
versiones y te ayudo a fusionarlas en vez de perder ninguna.

## 7. La prueba

1. Dile a tu Claude Code un dato de tu negocio que quieras que recuerde
   para siempre (un precio, una regla, cómo funciona algo tuyo).
2. Pídele que lo guarde en `~/cerebro/memoria/` con un `[[enlace]]` a
   `[[INICIO]]` y a `[[mi-negocio]]`, y que lo commitee.
3. Cierra la sesión de Claude Code por completo.
4. Ábrela otra vez y pregúntale por ese dato.

Si te lo dice de vuelta sin que se lo repitas, tu cerebro ya está vivo.

## Para no perder lo que guardes

Cada vez que el hook de guardado commitee dentro de `cerebro/`, esos
cambios quedan en tu clon local. Para que no se pierdan y para que puedan
verse desde aquí también, de vez en cuando:

```bash
cd proyecto-renacer-omnisalud
git push origin claude/obsidian-brain-setup-0zihhm
```
