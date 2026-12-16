# ruff: noqa  (a hand-written script table: long lines read better)
# fmt: off
"""Writes script.json: the long video '¿Qué pasaría si todo el mundo desapareciera menos tú?' (Dec 16).
Each line: chapter, narration (Spanish, true facts only), the 3D scene (module 'alone', stage + params), claims."""
import json
from pathlib import Path

C = []
def ch(title, hud):
    C.append({"chapter": title, "hud": hud, "lines": []})
def L(text, stage, claim="", **params):
    C[-1]["lines"].append({"narration": text, "stage": stage, "params": params, "claim": claim})

ch("", "")
L("Te despiertas. Y hay algo raro… no se oye NADA.", "wake")
L("Ni coches, ni pitidos, ni gente. La calle está completamente vacía.", "street", view="window", era=0)
L("No es domingo. No es fiesta. Es que todo el mundo, en todo el planeta… ha desaparecido.", "street", view="low", era=0)
L("Ocho mil millones de personas. Menos una. Tú.", "earth", lights=1.0,
  claim="En la Tierra viven unos 8.000 millones de personas (ONU, 2022).")
L("¿Qué pasaría en la primera hora? ¿Y en un año? ¿Y dentro de mil años? Vamos a verlo.", "street", view="crane", era=0)

ch("LA PRIMERA HORA", "HORA 1")
L("Los semáforos siguen cambiando de color… para nadie.", "street", view="lights", era=0)
L("Las pantallas de la ciudad siguen encendidas, anunciando cosas que nadie va a comprar.", "street", view="signs", era=0)
L("Y si lo piensas… ahora todo es tuyo.", "street", view="you", era=0)
L("El parque de atracciones entero, sin colas, mientras aún hay electricidad.", "fair", era=0)
L("La playa, para ti solo.", "beach")
L("Pero hay algo que nadie está vigilando: las centrales eléctricas.", "plant", on=1)
L("Casi toda la electricidad se fabrica en centrales que necesitan personas en la sala de control.", "plant", on=1, view="close",
  claim="Las centrales y la red eléctrica se vigilan y se ajustan de forma continua por operadores.")
L("Sin nadie a los mandos, los sistemas de seguridad las van apagando, una detrás de otra.", "plant", on=0,
  claim="Sin ajustes humanos, los fallos y los sistemas automáticos de protección desconectarían las centrales en horas.")
L("En pocas horas, la red eléctrica se viene abajo.", "blackout",
  claim="Los expertos estiman que la mayor parte de la red caería en horas sin operadores.")

ch("LA PRIMERA NOCHE", "DÍA 1")
L("Y llega la primera noche. Le das al interruptor… y no pasa nada.", "room_dark")
L("Toda la ciudad, a oscuras.", "street", view="crane", era=1, night=1)
L("Pero entonces miras arriba.", "stars", reveal=0)
L("Sin las luces de la ciudad, aparecen miles de estrellas. Hasta la Vía Láctea, en mitad de la ciudad.", "stars", reveal=1,
  claim="La contaminación lumínica oculta la Vía Láctea a la mayoría de la gente que vive en ciudades.")
L("Desde el espacio, por primera vez en más de cien años, la Tierra de noche se ve casi negra.", "earth", lights=0.0,
  claim="El alumbrado eléctrico se extendió por el mundo durante el siglo XX.")

ch("LA PRIMERA SEMANA", "DÍA 3")
L("Las antenas de móvil tienen baterías, pero duran unas horas, como mucho unos días.", "street", view="antenna", era=1,
  claim="Muchas antenas tienen baterías o generadores de respaldo de horas a pocos días.")
L("Cuando se acaban, tu móvil se queda sin cobertura. Internet se apaga, poco a poco.", "street", view="you", era=1,
  claim="Los centros de datos usan generadores de respaldo que dependen del combustible.")
L("Bajo Nueva York, cientos de bombas sacan cada día millones de litros de agua de los túneles del metro.", "subway", water=0,
  claim="El metro de Nueva York usa unas 700 bombas para sacar unos 50 millones de litros de agua al día.")
L("Sin electricidad, se paran. En un par de días, los túneles estarían inundados.", "subway", water=1,
  claim="Según el libro 'El mundo sin nosotros', los túneles se inundarían en unos dos días.")
L("Y los animales empiezan a notar que algo ha cambiado.", "street", view="low", era=1, pets=1)
L("Los perros y los gatos salen a buscarse la vida. Los gatos lo tienen más fácil: son grandes cazadores.", "pets")
L("En las granjas, las vacas, las ovejas y los caballos se quedan solos, pastando a su aire.", "farm")

ch("EL PRIMER MES", "MES 1")
L("Las neveras llevan días apagadas. La comida fresca de todo el mundo… se estropea.", "kitchen")
L("Te toca comer de latas. Por suerte, la comida en lata puede aguantar años.", "kitchen", cans=1,
  claim="La comida en conserva se mantiene comestible durante años si la lata no se daña.")
L("Llueve, y nadie limpia los desagües. Las hojas los tapan y se forman charcos enormes.", "street", view="low", era=2)
L("Allá arriba, la Estación Espacial Internacional va perdiendo altura poco a poco.", "iss",
  claim="La EEI necesita impulsos periódicos de motores para no ir perdiendo altura.")
L("Nadie la empuja ya para mantenerla en órbita. Y los satélites siguen girando… sin nadie que les mande órdenes.", "iss", sats=1)

ch("EL PRIMER AÑO", "AÑO 1")
L("En invierno, el agua se cuela en las grietas del asfalto, se congela… y las abre un poco más.", "street", view="crack", era=3,
  claim="El ciclo de hielo y deshielo agranda las grietas del pavimento.")
L("Y en primavera, por esas grietas asoman las primeras plantas.", "street", view="crack", era=3, sprout=1)
L("Los ciervos, los zorros y los jabalíes bajan a pasear por las calles.", "street", view="low", era=3, deer=1,
  claim="En 2020, con la gente en casa, se vieron animales salvajes en muchas ciudades.")
L("No es inventado: ya pasó en 2020, cuando todos nos quedamos en casa unas semanas.", "street", view="crane", era=3, deer=1)
L("Sin coches ni fábricas, el aire se limpia. Y se ven montañas que la contaminación tapaba.", "mountains",
  claim="En 2020, en el norte de la India, se vio el Himalaya desde ciudades a más de 150 km por primera vez en décadas.")

ch("DIEZ AÑOS DESPUÉS", "AÑO 10")
L("Diez años después… las calles parecen un bosque joven.", "street", view="crane", era=4)
L("Los coches, oxidados, con las ruedas desinfladas y llenos de hojas.", "street", view="car", era=4)
L("La noria del parque se ha oxidado. Ya solo la mueve el viento.", "fair", era=4)
L("En los puertos, los barcos siguen amarrados, cubiertos de óxido y de algas.", "port")
L("Las casas de madera empiezan a pudrirse. Y los tejados se hunden.", "houses",
  claim="La madera sin mantenimiento se pudre con la humedad en pocas décadas.")

ch("CIEN AÑOS DESPUÉS", "AÑO 100")
L("Cien años después, los árboles crecen dentro de los edificios y salen por las ventanas.", "street", view="crane", era=5)
L("Sin pintura, el acero se oxida. Muchos puentes de hierro acabarían cayendo al río.", "bridge",
  claim="Los puentes de acero necesitan pintura y mantenimiento constantes para no corroerse.")
L("La Torre Eiffel, que hoy se pinta cada siete años, se iría llenando de óxido.", "eiffel",
  claim="La Torre Eiffel se repinta aproximadamente cada siete años.")
L("Y los rascacielos, sin nadie que los cuide, empiezan a caer uno a uno.", "street", view="far", era=5)

ch("MIL AÑOS DESPUÉS", "AÑO 1.000")
L("Mil años después, la ciudad es un bosque. Solo quedan colinas cubiertas de árboles.", "street", view="far", era=6)
L("Pero algunas cosas resisten. Las pirámides de Egipto ya llevan más de cuatro mil quinientos años en pie.", "pyramids",
  claim="La Gran Pirámide de Guiza se construyó hace unos 4.500 años.")
L("Y seguirían ahí, mirando al desierto, durante muchísimo tiempo más.", "pyramids", view="sun")
L("En la Luna, las huellas de los astronautas siguen intactas. Allí no hay viento ni lluvia que las borre.", "moon",
  claim="Sin atmósfera, las huellas del Apolo pueden durar millones de años.")
L("Y mucho más lejos, dos naves, las Voyager, siguen viajando por el espacio.", "voyager",
  claim="Las sondas Voyager 1 y 2 se lanzaron en 1977 y ya están en el espacio interestelar.")
L("Llevan un disco de oro con saludos en 55 idiomas, música… y el sonido de una risa.", "voyager", disc=1,
  claim="El Disco de Oro de las Voyager incluye saludos en 55 idiomas, música y sonidos de la Tierra.")

ch("", "")
L("Pero volvamos a ti. A aquel primer día.", "street", view="window", era=0)
L("El planeta seguiría adelante sin nosotros. La naturaleza volvería a ocupar cada calle.", "earth", lights=0.0, green=1)
L("Lo único que no volvería nunca… es que alguien te diga: hola.", "street", view="you", era=0)
L("Así que la próxima vez que la calle esté llena de gente y de ruido… sonríe.", "street", view="busy", era=0)
L("Y tú, ¿qué harías el primer día, si el mundo entero fuera solo tuyo? Te leo en los comentarios.", "street", view="crane", era=0)

out = {"title": "¿Qué pasaría si todo el mundo desapareciera menos tú?", "language": "es", "chapters": C}
Path(__file__).with_name("script.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
n = sum(len(c["lines"]) for c in C); w = sum(len(l["narration"].split()) for c in C for l in c["lines"])
print(n, "lines", w, "words", round(w / 2.4), "s approx")
