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
