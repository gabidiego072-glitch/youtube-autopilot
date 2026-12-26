# Primer vídeo largo (ES): "¿Qué pasaría si todo el mundo desapareciera menos tú?"

Pedido por el usuario el 16 dic. Reglas del usuario:
- Hecho DESDE CERO (no reutilizar vídeos ni planos de los Shorts), renderizado en GitHub (más máquinas).
- "Haz cosas épicas": cuando GitHub termine, EDITARLO a mano antes de subir (zooms, ritmo, música,
  efectos, títulos de capítulo) para que se vea mejor incluso que los Shorts.
- Subir en PRIVADO al canal español; avisar al usuario y mandarle el vídeo.
- Pregunta elegida por el usuario (opción 1). Nicho: "¿Qué pasaría si…?" épico a escala del mundo,
  no "escolar".

Plan:
1. Guion de ~8 min en capítulos (1 segundo, 1 hora, 1 día, 1 semana, 1 mes, 1 año, 10 años, giro final).
   Solo datos ciertos (apagones de la red, mascotas, naturaleza que vuelve, presas, satélites…).
2. Escenas 3D nuevas 16:9 en mundos variados (ciudad vacía, autopista, puerto, granja, nieve, espacio).
3. Workflow: vídeos largos fuera de la cola diaria de Shorts; ~20 shards para el render.
4. Edición final local: zooms, capítulos, música por actos, sonido, miniatura propia.
5. Subida privada con metadata en español; avisar al usuario.

Sin prisa (usuario, 16 dic: "después, tranqui"), pero AUTOMATIZADO y a prueba de fallos:
- Cada paso guarda su resultado en el repo o como artifact (guion, escenas, fotogramas por tramo),
  así un fallo solo repite el tramo que falló (resume por shard, nunca desde cero).
- Render en tramos cortos (<2 h por máquina) con reintento automático de los tramos fallidos.
- El estado del proyecto (qué está hecho, qué falta, enlaces a los runs) se apunta aquí cada día.
- Nada se sube hasta que el vídeo final pase el QA; se sube en privado.

## Estado (17 dic): SUBIDO EN PRIVADO
- 56 escenas renderizadas en GitHub (run 49925998643; la 019 repetida por un fallo de apt).
- Editado y subido por `long-video.yml` step=publish (run 50017274040): vídeo final como artifact
  `long-desaparecen-final` (30 días), YouTube id `DFUZpPPkStg`, PRIVADO en el canal español.
- La miniatura no se pudo poner por API (el canal no está verificado por teléfono); se le pasó al
  usuario `long/desaparecen/thumbnail.png` para subirla a mano en Studio.
- Siguiente largo: solo cuando el usuario lo pida (reutiliza `scripts/long_video.py` + `long/edit.py`).

# Segundo largo (ES): "100 días en un búnker: la película"

Pedido por el usuario el 25 dic ("vale hazlo en paralelo a todo"), como prueba de vídeos largos dentro del canal español
(no un cuarto canal). Historia nueva, decorados nuevos (dos búnkeres con una pared en medio, nieve, trinchera, prado,
cuarto), nada reutilizado del Short. Todo en `film3d/bunker_largo/`:
- `story.py` (84 planos, 93 frases, sellos de "DÍA N"), `act0.py` a `act10.py`, `audio.py`, `edit.py`, `thumb.py`.
- Render: Film 3D por actos, 1612 x 907, 16 muestras, y montaje a 1920 x 1080.
- Montaje y subida PRIVADA: `long-video.yml` step=film3d, project=bunker_largo, runs=las tandas del render.
- Subido PRIVADO el 26 dic: `wy_VmTRia6E` (6:49, 1080p, montaje 51888432467, con las tandas 51786486428, 51802330901,
  51819432741, 51834895329, 51880745034 y 51885230165, en ese orden).
- La miniatura se sube a mano en Studio (`film3d/bunker_largo/thumbnail.png`).
- Al publicarlo: ponerlo de «vídeo relacionado» en el Short del búnker (jRBWdTtGw2I) y de vídeo de pantalla final.
- Después: medir 1 o 2 semanas (retención y suscriptores) antes de decidir si se hacen más.

