# Plan de crecimiento (28 nov 2026)

Objetivo: salir del techo de ~1.000 vistas por vídeo y llegar a la monetización. Hoy: 25 suscriptores
(español) y 4 (inglés). El Programa de Socios pide 1.000 suscriptores y además 10 millones de vistas de
Shorts en 90 días o 4.000 horas de vídeos largos en un año. Con ~1.000 vistas por vídeo no se llega: solo los
vídeos que YouTube amplía (decenas o cientos de miles de vistas) cambian la cuenta. Todo el plan va a
conseguir esos vídeos, midiendo cada cambio con datos reales (`channel-report`).

## 1. Un vídeo cada día, sin huecos (lo que más pesa)

- Las vistas llegan solo el día de publicación (ver ANALISIS_CANAL, 27 nov). Cada día sin vídeo es un día a
  cero.
- Hace falta una tanda de guiones a mano cada semana: 7 por canal, temas distintos en cada idioma. Sin cola,
  el sistema no hace vídeo (`HAND_SCRIPTS_ONLY`).
- Publicar cada día más o menos a la misma hora. Hay dos vídeos en privado listos para días sin vídeo nuevo:
  «la gravedad fuera el DOBLE» (ES) y "gravity turned off for 10 seconds" (EN).

## 2. Los primeros 2 segundos (el freno principal)

- Hecho: el clímax con la pregunta en grande, y la voz desde el segundo 0,28.
- Siguiente, si no mejora: probar una pregunta más corta en la tarjeta (4–6 palabras) y que el clímax llene
  la pantalla (personaje grande, no una figura lejana).
- Objetivo medible: que se quede más del 45 % (hoy ~36–40 %).

## 3. Más cortos y en bucle

- 9–10 escenas (~30 s) en vez de 12–13 (~40 s).
- Final en bucle: la última frase lleva a la primera (el de los pasos dobles llegó al 108 % de media vista).
- Objetivo: más del 80 % de media vista.

## 4. Temas

- Estilo del dueño: hipotéticos absurdos con escalada (rampa, globos, cama elástica, bolas).
- Regla de los datos: que la idea se entienda en UN fotograma y que escale a algo enorme (la ciudad, el
  cielo).
- Nada abstracto ni de porcentajes pequeños.
- Cada canal, su idea.
- Cada vídeo, su mundo, para no parecer «contenido repetitivo», que YouTube no monetiza.

## 5. Datos que faltan

- Países y edad del público: ya se piden en `channel-report`. Si el español viene sobre todo de
  Latinoamérica, conviene un vocabulario neutro (coche/carro, ascensor/elevador) y probar otra voz.
- Revisión semanal con los números de cada vídeo nuevo frente a la línea base de este informe.

## Seguimiento 7 dic 2026 (channel-report, datos reales de la API)

| Canal | Suscriptores | Vistas totales | engaged_ratio mediano (vídeos con dato) | Mejor |
|---|---|---|---|---|
| Español | 36 (25 el 28 nov) | 34.403 | 0,39 (30 vídeos) | 1,0 |
| Inglés | 10 (4 el 28 nov) | 19.732 | 0,36 (23) | 0,51 |
| Satisfy | 7 | 21.789 | 0,44 (5) | 0,46 |

- Suben los tres canales, pero ninguno llega aún al objetivo de 0,55: el gancho de los 2 primeros segundos
  sigue siendo el freno. Satisfy (ya en acción en el fotograma 1) es el que mejor retiene.
- Hecho esta semana: mundos nuevos (playa, granja, nieve, desierto), gráficos mejorados en todos los mundos y
  materiales reales en Satisfy. Medir el lunes 14 dic si sube el engaged_ratio de los vídeos nuevos.

## Seguimiento 12 dic 2026 (channel-report, datos reales de la API)

| Canal | Suscriptores | Vistas totales | engaged_ratio de los vídeos nuevos (7-9 dic) |
|---|---|---|---|
| Español | 41 (36 el 7 dic) | 51.078 (34.403) | 0,47 / 0,42 / 0,44 (antes ~0,39) |
| Inglés | 14 (10) | 25.416 (19.732) | 0,47 / 0,46 / 0,33 (antes ~0,36) |
| Satisfy | 13 (7) | 31.814 (21.789) | — |

- Semana claramente mejor: +16.700 vistas en español, el tapón del mar ya va por 8.589 y el algodón de azúcar
  por 3.741 en un día. Satisfy casi duplica sus suscriptores.
- Todavía lejos de 0,55 de engaged_ratio: seguir con la escena 2 en movimiento y el final en bucle.

### Estudio 13 dic: qué tienen los vídeos que funcionan (retención real de la API)

- Español, los 3 mejores (tapón del mar 8.589, casa con ruedas 3.634, bola de bolos 1.743): al 25 % del vídeo
  siguen viéndolo ~1,0 (la gente lo vuelve a ver) y al final quedan 0,53-0,59. Los normales caen a ~0,85 al 25 %
  y ~0,35-0,38 al final. La clave es aguantar el primer cuarto y que el final enganche con el principio (bucle).
- El mejor con diferencia (tapón del mar) no es un objeto de casa: es un cambio a escala del PLANETA contado con un
  objeto sencillo (un tapón). Repetir esa fórmula: objeto cotidiano + consecuencia gigante en el mundo.
- Inglés: casi todos se quedan en ~1.000 vistas; la caída grande está entre el 25 % y el 50 % (de ~0,65-0,8 a
  ~0,31-0,37). Mejora: poner el plano más espectacular hacia la mitad (no solo en el gancho) y un giro a mitad de
  vídeo; mantener 24-27 s.
- El 95 % de las vistas viene del feed de Shorts; la búsqueda aporta 40-150 por vídeo.

## Decisiones del dueño

1. Una sesión semanal para escribir y montar los 7 + 7 guiones de la semana siguiente.
2. Publicación programada a hora fija (`publishAt`). Necesita activar las variables de publicación pública.
3. Subir también los mismos vídeos a TikTok e Instagram Reels, a mano.
