# film3d: el estudio 3D bueno (22 dic)

Películas cortas hechas a mano, plano a plano, en vez de con los motores de `render_engines/`.

- `lib/kit.py`: materiales (escaneados de Poly Haven + procedurales), modelado redondeado, `clay()` (esculpir uniendo formas), animación.
- `lib/people.py`: personajes con cara (iris, párpados, cejas, bocas), ropa y brazos/piernas con IK. `KID`, `DAD`, `BOY`. Uno nuevo = otro diccionario.
- `escondite/`: la película "el escondite perfecto". `house.py` (decorado), `shots.py` (qué pasa en cada fotograma), `voice.py`, `audio.py`, `edit.py`.
- Render: cambiar `film3d/render.json` y subirlo lanza `.github/workflows/film3d.yml` (20 máquinas). Borrador: scale 34, samples 10. Final: scale 100, samples 40.
- Prueba en local: `blender -b --python film3d/escondite/render.py -- OUT --frames 4.t1.5 --shots 4 --samples 12 --scale 30` (plano.segundo).
- Montaje: bajar el artefacto `film-frames`, `python audio.py OUT` y `python edit.py FRAMES OUT`.

## Lo aprendido
- Los personajes cerca y con luz cálida + un toque azul frío: si todo es naranja, se ve plano.
- La niebla cuesta un tercio del render: solo en planos con un haz de luz.
- Prohibido repetir idea: escondite tras la estantería con periscopio y foto del padre, ya usado (23 dic).
