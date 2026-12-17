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
