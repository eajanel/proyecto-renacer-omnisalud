# Cómo funciona el flujo de contenido para redes

Vuelve a [[INICIO]] · Ver también [[criterios-de-contenido]] · [[como-conectar-redes]] · [[redes-indice]]

Esto conecta dos cosas: revisión de contenido (siempre, la hace Claude Code
conversando contigo) y publicación automática (solo en las redes que
conectes con su API — ver [[como-conectar-redes]]).

## El flujo

1. **Escribes o subes tu borrador** a `cerebro/redes/borradores/` — un texto,
   guion, o el archivo de imagen/video que quieras publicar.
2. **Le pides a Claude Code que lo revise**: "revisa este contenido para
   Instagram". Claude lo lee contra [[criterios-de-contenido]] (tu negocio,
   tu audiencia, tus reglas) y te dice qué funciona, qué no, y cómo
   mejorarlo — usando siempre tu criterio, nunca inventando datos que no
   tiene.
3. **La versión mejorada queda en** `cerebro/redes/revisado/`, con la nota de
   por qué se cambió lo que se cambió.
4. **Cuando digas "publícalo"**, si esa red está conectada (ver
   [[como-conectar-redes]]), Claude Code corre:
   ```
   python3 ~/cerebro/bin/publicar.py <plataforma> ...
   ```
   y mueve el resultado a `cerebro/redes/publicado/`, con una fila nueva en
   [[redes-indice]] (fecha, red, liga, y espacio para que anotes después
   cómo le fue — para que la próxima revisión aprenda de eso).
5. Si la red **no** está conectada todavía (por ejemplo TikTok mientras
   esperas la aprobación de su API), Claude Code te entrega el contenido
   listo para que tú lo subas a mano, y de todos modos queda registrado en
   [[redes-indice]].

## Por qué importa registrar cómo le fue
[[redes-indice]] no es solo un log de publicaciones — es la memoria que hace
que la próxima revisión sea mejor que la anterior. Si un formato de post
funcionó bien (o mal), anótalo ahí; la próxima vez que pidas revisión,
dile a Claude Code que lo consulte primero.
