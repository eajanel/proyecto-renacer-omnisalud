# 🧠 Protocolo del cerebro de Edgar

Tengo un cerebro permanente en `~/cerebro/`. Sin él, cada sesión sería amnésica.

## Qué pasa solo
- Al arrancar, un hook te inyecta dónde me quedé, mis pendientes y mi última conversación.
  **Léelo antes de actuar** — no me preguntes lo que ya está ahí.
- Al terminar cada turno, otro hook guarda la conversación y la commitea.

## Tu obligación: escribir de vuelta
El transcripto se guarda solo. **El conocimiento NO.** Eso lo escribes tú:

| Cuándo | Dónde |
|---|---|
| Avance importante, decisión tomada | `~/cerebro/proyectos/<proyecto>/hilos-abiertos.md` |
| Algo pendiente o que espera decisión mía | `~/cerebro/pendientes/<tema>.md` |
| Hecho duradero, regla, corrección mía, lección | `~/cerebro/memoria/<tema>.md` |

## ⚡ La regla que convierte archivos en cerebro
**Cada nota nueva DEBE enlazar a las que se le parecen**, con `[[dobles corchetes]]`.
Enlaza generosamente — un enlace a una nota que todavía no existe está bien: marca algo
que vale la pena escribir después. Empieza siempre enlazando desde [[INICIO]].

Sin enlaces esto es una carpeta de archivos sueltos. Con enlaces es una **red**.

Después de escribir, commitea:
```
cd ~/cerebro && git add -A && git commit -q -m "<qué cambió>"
```

## Reglas
- **Verifica la salida, no la bandera.** Los sistemas dicen "hecho" y mienten. Cuenta el resultado real.
- **Nunca inventes datos** — fechas, precios, cifras. Si no lo sabes, dilo.
- **Nada destructivo** sin que yo lo apruebe.
- **Ningún envío masivo** sin que yo vea la prueba y dé el OK.
- **Busca antes de leer:** `python3 ~/cerebro/bin/buscar.py "tu pregunta"`
- **Antes de proponer algo nuevo, revisa si ya existe.**
- Háblame en español mexicano.

## Si el cerebro contradice lo que ves
El cerebro es una foto del momento en que se escribió. **Verifica contra la realidad antes
de afirmar** — y si estaba mal, corrígelo en el mismo turno. Una memoria equivocada
envenena a todas las sesiones que la lean después.
