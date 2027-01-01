# film3d: el estudio 3D bueno (22 dic)

Películas cortas hechas a mano, plano a plano, en vez de con los motores de `render_engines/`.

- `lib/kit.py`: materiales (escaneados de Poly Haven + procedurales), modelado redondeado, `clay()` (esculpir uniendo formas), animación.
- `lib/people.py`: personajes con cara (iris, párpados, cejas, bocas), ropa y brazos/piernas con IK. `KID`, `DAD`, `BOY`. Uno nuevo = otro diccionario.
- `escondite/`: la película "el escondite perfecto". `house.py` (decorado), `shots.py` (qué pasa en cada fotograma), `voice.py`, `audio.py`, `edit.py`.
- `lib/studio.py`: cámara, Cycles, color y bucle de fotogramas para todos los `render.py` nuevos.
- `lib/socks.py`: calcetines vivos de lana de verdad (punto a punto). `Sock(nombre, color, dibujo...)`.
- `calcetines/`: la ciudad de los calcetines perdidos. La foto del banco sale de `render.py -- OUT --photo`.
- `melodia/`: Satisfy. Una bola toca Jingle Bells por una hélice de láminas; `score.py` manda en imagen y sonido. Montaje: `edit.sh`.
- `bunker/`: ES. Cien días en un búnker con un sargento y un ratón; la misma sala cambia con los días (`marks`, latas, dibujos, barba, planta) y la trinchera pasa de guerra a flores (`war`/`peace`). `Soldier` = persona con casco, cinturón, bufanda y barba por longitudes.
- `tanques/`: ES. Un ejército inventado entra en tu ciudad y te ganas el pan escondiéndote (48 s, 15 escenas). `city.py` = calle, panadería, campanario, tejados, tanques con orugas, aviones, paracaídas, bombas, alambrada y harina.
- `submarino/`: ES. Cien días en un submarino en el fondo del mar con el sargento y el ratón (39 s, 12 escenas), hecho por el tirón del búnker. `boat.py` (sala de máquinas por dentro), `sea.py` (submarino por fuera, fondo, barco, bancos de peces, burbujas y el grupo de nodos "SEA" que da color y niebla de agua a todo), `octopus.py` (pulpo gigante: `set_arms` con `curl`, `through` o el abrazo `hug` de `shots.py`), `water.py` (inundación, escapes, salpicaduras, superficie con olas). Cada decorado va en su colección y `before()` enseña solo el que toca.
- `perlas/`: Satisfy. Un mar de 34 812 cuentas en hilos con delfines y una ballena; `sea.py` (numpy) manda en imagen y sonido.
- `libro/`: Satisfy. Un libro pop-up en un escritorio: bosque, mar, castillo y un dragón de papel que sale y vuelve; `folio.py` (numpy) manda en imagen y sonido.
- `latido/`: Satisfy. Bucle perfecto de 8 s a 60 fps: a un corazón de puzzle siempre le falta una pieza; encaja, late una vez y esa pieza estalla en otro puzzle igual. `cut.py` corta el puzzle una vez (`pieces.json`, `heart.png`; necesita shapely), `score.py` (numpy) es el reloj de imagen y sonido, `audio.py` es circular (lo que suena al final se oye al principio). Pruebas sueltas: `--beats 14.7,0.3,4.6`.
- `casa/`: Satisfy. Bucle perfecto de 8,53 s a 60 fps: una fila de dominó sale de una casita, cruza un cuarto a oscuras, un ramal cae en el botón de la luz y, al alejarse, el cuarto resulta ser la casita del mismo cuarto. `plan.py` (numpy) es el reloj y la física de contacto entre fichas (`fall.npz`), `room.py` la habitación (muebles CC0 en `props.blend`, hechos con `pack.py`), `audio.py` el sonido.
- Subir a mano: Autopilot (ES) o Satisfy con `command=publish-file` y la carpeta de `productions/`.
- Render: cambiar `film3d/render.json` y subirlo lanza `.github/workflows/film3d.yml` (20 máquinas). Borrador: scale 34, samples 10. Final: scale 100, samples 40.
- Prueba en local: `blender -b --python film3d/escondite/render.py -- OUT --frames 4.t1.5 --shots 4 --samples 12 --scale 30` (plano.segundo).
- Montaje: bajar el artefacto `film-frames`, `python audio.py OUT` y `python edit.py FRAMES OUT`.

## Lo aprendido
- Los personajes cerca y con luz cálida + un toque azul frío: si todo es naranja, se ve plano.
- La niebla cuesta un tercio del render: solo en planos con un haz de luz.
- Prohibido repetir idea: escondite tras la estantería con periscopio y foto del padre, ya usado (23 dic).
- Lo que se esculpe (`clay`) va ANTES de llenar la escena: con miles de objetos cada modificador tarda mucho más.
- Una luz pequeña que sigue a quien mira la cámara (`charL`) salva las caras en decorados oscuros.
- `batalla/`: fuera de los canales (solo para el chat). Batalla medieval realista en 16:9: `cast/` son seis hombres ya hechos por `make_actors.py` (MPFB2 + recursos CC0), `mocap/` movimiento real (CMU), `puppet.py` los mueve, `score.py` manda en imagen y sonido.
- Ya usados: ciudad de calcetines tras una puerta diminuta (24 dic); árbol-xilófono con Jingle Bells (Satisfy, 22 dic); mar de cuentas con ballena (Satisfy, 23 dic); libro pop-up con dragón de papel (Satisfy, 24 dic); corazón de puzzle al que le falta una pieza que es otro puzzle (Satisfy, 24 dic, vtB9EUCvAjU).

- 23 dic, el usuario: "quita lo del motor antiguo, ya no me gusta". Español y Satisfy ya no tienen ejecución diaria del motor viejo (ni se lanza a mano): el vídeo de cada día es una película de `film3d/`, que hay que dejar hecha.

- `futbol/`: una foto (no película): dos futbolistas de equipaciones inventadas disputan un balón. `make_players.py` (usa las piezas de `batalla/make_actors.py`), `kit_art.py` (dibujos de las camisetas) y `scene.py` (`pose` simula la tela, `shot` hace la foto). Las mallas de tela sin triángulos casi vacíos: si no, la simulación explota.

- `cocina/`: EN. "What if you were the size of an apple?": Max y Zoe en 3D (`lib/stick.py`: muñecos de palo con manos, cara, pelo que se mueve y harina) en una cocina real de 1 unidad = 10 cm. `pack.py` junta los objetos escaneados en `props.blend`; `phys.py` calcula con física real el dominó de galletas, el limón y la cuchara (`phys.npz`). `shots.py` manda en imagen; `audio.py` y `edit.py` leen de ahí PAD, SAY, TIP y TH9. Invitado nuevo: el pastelero gigante. Voces: `cartoon2d/lib/voices.py` dentro de la carpeta.
- Ya usados (EN, 24 dic): diminutos en la cocina, cuchara catapulta, dominó de galletas, muñecos de tarta; oficio: pastelero.
- Azulejos de color detrás de los muñecos blancos: con pared blanca las caras se pierden.
- Bucles infinitos: todo se escala alrededor de un punto fijo con cámara y luces quietas; comprobar que el tiempo 16 coincide con el 0 (`python score.py`) y que nada salta entre fotogramas. Empezar el vídeo en un momento callado, justo antes del clic.
- Rojos vivos: `Khronos PBR Neutral` en vez de AgX (AgX los deja salmón). Lo plano y brillante refleja oscuro si las luces esperan justo fuera del ángulo de reflejo.
- Color al montar: los fotogramas JPEG son BT.601 y el vídeo BT.709; sin cambiar la matriz en `scale` los rojos salen anaranjados. Copiar la línea `-vf` de `latido/edit.sh`.
- `lib/ring.py`: estudio de sonido circular para bucles (instrumentos, salas, mezcla y máster a -14 LUFS). Usarlo en los próximos en vez de copiar `latido/audio.py`.
- Mundo dentro de sí mismo: la energía de las luces va con la escala al cuadrado; lo que se elige por número de ficha (color, puntos) tiene que repetirse en cada vuelta. Prueba buena: hacer el fotograma 1 y el FINAL+1 y restarlos.
- Una luz de foco que entra por una ventana pinta un óvalo en la pared de fuera: `only_window` en `casa/room.py` la recorta.
- Con muchas luces a la vez, `use_light_tree = False`: el árbol de luces de Cycles perdía luz (71 de 85) y daba saltos de brillo entre fotogramas y en la costura del bucle.
- Antes de renderizar un camino de fichas, comprobar en planta que ninguna pisa un escalón o una pared: tres salían incrustadas en el umbral de la casa.
- Ya usado (Satisfy, 24 dic, 2L_VK-kBtXU): dominó que enciende la luz de la casa dentro de la casa.
- Un material con emisión en muchos triángulos necesita `m.cycles.emission_sampling = "NONE"` (`sea.quiet`): si no, Cycles trata cada triángulo como una lámpara y el fotograma no acaba nunca. El Voronoi suave en 4D es unas 4 veces más lento que en 3D con el tiempo como eje z.
- `np.sin(np.pi * tt / fin) ** 0.6` da NaN si el último punto pasa de pi por redondeo y deja muda toda la mezcla: usar `np.abs`.
- Reglas de guion por datos (28 dic, `docs/PLAN_CRECIMIENTO.md`): ES, 28-36 s y sitio y problema nuevos antes del segundo 5; Satisfy, el primer fotograma ya se mueve. Ideas del 1 al 7 de enero en el mismo documento.
- Datos del canal ES (25 dic): lo mejor hasta ahora es el búnker de 100 días (17.102 visitas en día y medio, 142 me gusta). Funciona contar los días, un compañero gracioso y un golpe en la puerta al final.
- Ya usado (ES, 24 dic): cien días en un submarino, pulpo que llama a la escotilla, queso por el tubo de los torpedos.
- Ya usados (ES, semana del 25 de diciembre): 27, cien días en la cárcel más segura (Ia-Tc40UI5k); 28, cien días en la luna (2bvdT2U6WaU); 29, asedio en un castillo con una gallina general (DHVJyQ0iSvo; el YKiiqmtW6-M está roto, se subió a medio escribir); 30, isla desierta que resulta ser una tortuga que ronca (vVVc7QcuMJ0); 31, tren que no puede parar con una cabra de maquinista, que es de juguete (JSBGs-mmjfY).
- Ya usados (ES, semana del 1 de enero): 1, cien días escondido en un centro comercial; el guarda también vive allí y los maniquíes piden postre (g0e3l0hsMH0); 2, 100 días solo en un faro, el pez linterna enamorado (ozTL67oS7SU); 3, polizón en un barco pirata: el capitán es un loro, todos son polizones y nunca salieron del puerto (GUondjLM9ZU). Pirámide (4 ene): una momia que solo quiere su mantita, puerta de tirar, ratón en la anilla, dormir en el sarcófago, camello (MpVRZyBT_cE).
- Ya usados (Satisfy, misma semana): 27, canicas que forman un tigre (Z08q1niWOcI); 28, una roca en el torno que esconde Saturno (YHPVP5avfJA); 29, gato detrás de una pantalla de alfileres (1UtHzrG8miM); 30, bebé elefante bajo el barro con agua a presión (16xTWebcBBo); 31, un año de fieltro detrás de cuatro cremalleras (bIBrFi0jKTM).
- Piezas comunes nuevas: `lib/build.py` (paredes, sillares, tablones), `lib/score.py` (música de película), `lib/cut.py` (montaje con subtítulos de la narración), `lib/loop.sh FOTOGRAMAS SALIDA FPS SEGUNDOS` (montaje de un bucle con su `mix.wav`).
- Un vídeo se copia a `publish/` cuando ffmpeg ha terminado: comprobar antes que se lee entero (`ffmpeg -v error -xerror -i video.mp4 -f null -`), no solo que el fichero existe. `publish-file` ya se niega a subir un MP4 a medias (`app/services/youtube/mp4_check.py`).
- `satisfy.yml` recibe la carpeta en `folder`; `autopilot.yml` y `autopilot-en.yml`, en `run_id`. Con la entrada equivocada GitHub contesta 422 y no se sube nada.
- `K.ball` lleva su tamaño en la escala del objeto: animar `scale` encima lo deforma; ponerlo dentro de un `K.empty` y animar el vacío. `K.tube` hace curvas, no mallas: para esconder un personaje, esconder todos los hijos que no sean vacíos.
- En un bucle, la edad de lo que se repite (gotas, anillos, humo) va en módulo de la duración.
- Tela que se abre (`cremallera/`): cada punto guarda de qué lado de la cremallera está; lo que se mueve pertenece entero a un lado, si no la tela se estira de lado a lado.
- `studio.render(frames, ...)` recibe CUÁNTOS fotogramas hay (un número), no un `range`. Con el `range` la cremallera falló en las 20 máquinas y la tanda salió verde y vacía: ahora un fallo de Blender pone la tanda en rojo.
- Película larga (`bunker_largo/`, 16:9, 409 s, 9.813 fotogramas; YouTube `wy_VmTRia6E`): se renderiza por actos (`"acts": "0,1,2"` en `render.json`, `"shards"` = en cuántos trozos: unos 150 fotogramas por trozo; `"frames": {"4": "372-772"}` repite solo esos de un acto) y se monta en la nube con `long-video.yml` step=film3d (`project`, `runs`, `upload`), porque el vídeo final no cabe en el repo. `audio.py OUT mix` rehace solo la mezcla y `audio.py OUT 3,4` solo esos actos.
- Para medir si se entiende la voz: transcribir la mezcla con faster-whisper frase a frase y comparar con el guion. La mezcla larga deja cada frase 9 dB por encima de lo que tapa.
- Las transformadas de Fourier de longitud rara pueden tardar muchísimo: `score.smooth(n)` da la siguiente longitud rápida.
- Un ratón que se inclina hacia atrás mete la cola en el suelo: girar la cola lo mismo en contra.
- Nada de luces que se encienden y apagan de un fotograma al siguiente: es un estroboscopio (molesta y puede ser peligroso para personas con epilepsia fotosensible). Una bombilla que duda = `story.doubt(t)`, un bajón suave por segundo. Para cazarlo: brillo medio de cada fotograma frente a sus vecinos.
- Antes de montar: `lib/glitch.py OUT.jpg CARPETA_DE_FOTOGRAMAS` busca fotogramas sueltos raros (26 dic: en la película larga la pared se ponía negra un fotograma al romperse, más 4 iguales). Vienen de algo que salta de sitio y el desenfoque pinta el salto: ese fotograma, sin desenfoque.
- Un antebrazo que rodea una tubería la atraviesa: poner el puño por delante y el codo hacia la cámara.
