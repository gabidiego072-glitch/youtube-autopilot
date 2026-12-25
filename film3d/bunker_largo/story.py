"""The story of "100 días en un búnker: la película": every shot with its words, in order. Pure data and timing.
S(name, act, lines, post): lines = [(pause before, who, text)]; who: n narrator, s sergeant, g girl, b Nilo."""

import json
import math
from pathlib import Path

FPS = 24
SHOTS = []


def doubt(t, low=0.35, seed=0.0):
    """A lamp that does not make up its mind: soft dips, about one a second. (On and off from one frame to the next was
    a strobe: it hurts the eyes and can harm people with photosensitive epilepsy.)"""
    q = 0.62 * math.sin(7.3 * t + seed) + 0.38 * math.sin(11.9 * t + 2.1 * seed + 1.0)
    return 1 - (1 - low) * max(0.0, min(1.0, (q - 0.05) / 0.55)) ** 1.5


def S(name, act, lines, post=0.5):
    SHOTS.append(dict(name=name, act=act, lines=lines, post=post))


# 0. day one hundred, before anything is known
S("knock", 0, [(2.1, "n", "Llevas cien días bajo tierra… y alguien acaba de llamar a la puerta.")], 0.3)
S("nobody", 0, [(0.25, "n", "Nadie en el mundo sabe que estás aquí.")], 0.7)
S("wheel", 0, [(0.2, "n", "¿Abres… o te quedas callado?")], 0.5)
S("wall", 0, [(0.2, "n", "Antes de decidir, tienes que saber qué pasó… al otro lado de esa pared.")], 0.9)
# 1. day one
S("title", 1, [], 4.2)
S("run", 1, [(0.2, "s", "¡Corre, corre, corre!"), (0.15, "n", "Día uno. El cielo se pone rojo, y solo hay una puerta.")], 0.5)
S("slam", 1, [(0.9, "n", "Un segundo más… y no lo cuentas.")], 1.0)
S("dust", 1, [(0.3, "n", "Silencio. Polvo. Y una bombilla que no sabe si quedarse encendida.")], 0.5)
S("stock", 1, [(0.2, "n", "Tenéis dos camas, una radio rota… y quince latas.")], 0.4)
S("sum", 1, [(0.2, "n", "Haces la cuenta en la pared: dos personas, quince latas. Quince días. Ni uno más.")], 0.7)
# 2. day five: the thief
S("count", 2, [(0.3, "n", "Día cinco. Cuentas las latas otra vez… y falta una.")], 0.5)
S("stare", 2, [(0.2, "n", "Miras al sargento. El sargento te mira a ti.")], 1.3)
S("sleep", 2, [(0.3, "n", "Esa noche, los dos hacéis como que dormís.")], 1.2)
S("cangoes", 2, [(0.6, "n", "Y a las tres de la mañana… la lata echa a andar.")], 0.9)
S("thief", 2, [(0.5, "n", "El ladrón mide diez centímetros. Y tiene bigotes.")], 0.7)
S("trap", 2, [(0.2, "n", "El sargento prepara una trampa infalible."), (1.5, "n", "Bueno… casi infalible.")], 0.9)
S("corporal", 2, [(0.2, "n", "Así que le haces un casco. Desde hoy es de los vuestros: el cabo Miga.")], 0.8)
S("hole", 2, [(0.3, "n", "Pero fíjate bien por dónde se va. Luego será importante.")], 0.8)
# 3. day fourteen: the water
S("drip", 3, [(0.3, "n", "Día catorce. Solo queda una lata. Y entonces…")], 1.5)
S("burst", 3, [(0.55, "n", "¡Revienta una tubería!")], 0.8)
S("rise", 3, [(0.2, "n", "En un minuto, el agua os llega a las rodillas. En tres… a la cintura.")], 0.4)
S("wires", 3, [(0.2, "n", "Si toca los cables, os quedáis a oscuras. Para siempre.")], 0.4)
S("plug", 3, [(0.3, "n", "Piensa… piensa… ¡El casco!")], 1.9)
S("drain", 3, [(0.2, "n", "El agua baja… y arranca unas tablas que llevaban años sin moverse.")], 0.9)
S("pantry", 3, [(0.3, "n", "¡Una despensa olvidada! ¡Doscientas latas! ¡Estáis salvados!")], 0.7)
S("open", 3, [(0.3, "n", "Abres la primera… remolacha. Abres la segunda… remolacha.")], 0.4)
S("beets", 3, [(0.2, "n", "Son todas… de remolacha.")], 1.5)
# 4. day twenty-three: somebody knocks
S("night", 4, [(0.5, "n", "Día veintitrés. En mitad de la noche, la tubería empieza a hablar.")], 1.8)
S("ear", 4, [(0.2, "n", "No es el agua. No es la guerra. Son golpes.")], 0.8)
S("answer", 4, [(0.2, "n", "Coges una cuchara… y respondes."), (1.5, "n", "Y al otro lado…")], 2.0)
S("reveal", 4, [(0.3, "n", "Hay alguien detrás de la pared."), (0.6, "n", "Lo que tú no sabes… es de qué color es su uniforme.")], 1.2)
S("code", 4, [(0.2, "n", "Le pones nombre: Toc. Un golpe es sí. Dos golpes, no. Y tres… buenas noches.")], 1.2)
S("friends", 4, [(0.3, "n", "En una semana, Toc es tu mejor amigo. Y nunca le has visto la cara.")], 1.1)
# 5. day thirty-one: the surface
S("candle", 5, [(0.3, "n", "Día treinta y uno. La vela se apaga sola. Y eso solo significa una cosa: se acaba el aire.")], 0.5)
S("youdraw", 5, [(0.2, "n", "La nieve ha tapado el respiradero. Alguien tiene que salir… y te toca a ti.")], 0.6)
S("hatch", 5, [(0.9, "n", "Un mes después… vuelves a ver el cielo.")], 1.3)
S("beam", 5, [(0.2, "n", "Pero un foco busca soldados por todo el campo. Si te ve, se acabó.")], 0.8)
S("statue", 5, [(0.2, "n", "Un paso… ¡Quieto!"), (0.9, "n", "Otro paso… ¡Quieto!")], 1.2)
S("air", 5, [(0.5, "n", "Destapas el respiradero. ¡Aire!"), (0.5, "n", "Y entonces, a pocos metros, se abre otra trampilla.")], 1.3)
S("blue", 5, [(0.5, "n", "Un casco azul. El uniforme… del enemigo.")], 1.1)
S("choice", 5, [(0.2, "n", "Él no ve el foco. Va directo hacia él. Y tú… solo tienes que no hacer nada.")], 0.7)
S("duck", 5, [(0.15, "n", "Pero levantas la mano… ¡y le dices que se agache!")], 1.6)
S("helmet", 5, [(0.4, "n", "Él te mira. Y antes de desaparecer… se da dos golpes en el casco.")], 1.7)
S("itshim", 5, [(0.4, "n", "Toc… es el enemigo.")], 1.6)
# 6. days thirty-two to forty-five
S("order", 6, [(0.2, "n", "El sargento lo tiene claro."), (0.1, "s", "¡Ni un golpe más! ¡Es una orden!")], 0.5)
S("noanswer", 6, [(1.5, "n", "Esa noche suenan tres golpes. Buenas noches. Y tú… no contestas.")], 0.9)
S("nights", 6, [(0.6, "n", "La noche siguiente, otra vez. Y la otra. Y la otra.")], 1.1)
S("parcel", 6, [(0.3, "n", "Hasta que el cabo Miga vuelve por su agujero… arrastrando algo.")], 0.9)
S("peach", 6, [(0.3, "n", "Melocotón en almíbar. Con un lazo azul.")], 0.7)
S("sarge", 6, [(0.2, "n", "El sargento mira el melocotón. Mira la remolacha. Vuelve a mirar el melocotón.")], 0.7)
S("bow", 6, [(0.2, "n", "Dos minutos después, Miga cruza la pared con una lata de remolacha… y un lazo rojo.")], 0.8)
S("trade", 6, [(0.3, "n", "Y así, en plena guerra, empieza el comercio internacional.")], 1.4)
# 7. day fifty-two: the harmonica
S("harmonica", 7, [(1.2, "n", "Día cincuenta y dos. Al otro lado suena una armónica.")], 0.7)
S("tap", 7, [(0.2, "n", "El sargento dice que el enemigo desafina. Muchísimo.")], 1.0)
S("dance", 7, [(0.2, "n", "Cinco minutos después…")], 7.4)
# 8. day seventy-five: the ceiling
S("tremble", 8, [(0.3, "n", "Día setenta y cinco. Vas a morder tu melocotón… cuando el suelo empieza a temblar.")], 0.7)
S("fall", 8, [(0.2, "n", "Y esta vez no es como las otras.")], 2.4)
S("dark", 8, [(1.2, "n", "La puerta está enterrada. Y el sargento… no puede salir de debajo de la viga.")], 0.6)
S("push", 8, [(0.3, "n", "Empujas. No se mueve. Empujas otra vez. Nada.")], 0.6)
S("sos", 8, [(0.2, "n", "Solo te queda una cosa: la tubería.")], 2.6)
S("silence", 8, [(1.0, "n", "Nadie contesta."), (0.7, "n", "Claro. ¿Por qué iba a ayudarte? Para él… el enemigo eres tú.")], 1.3)
S("crack", 8, [(0.8, "n", "Y entonces… la pared tiembla.")], 1.8)
S("break", 8, [(0.2, "n", "Un golpe. Otro. ¡Y otro! Y por el agujero asoma… un casco azul.")], 1.0)
S("lift", 8, [(0.2, "n", "No dice nada. Se remanga… y empuja contigo. Una… dos… ¡y tres!")], 1.3)
S("eyes", 8, [(0.3, "n", "El sargento se levanta. Mira al enemigo a los ojos…"), (1.3, "n", "Y le da una lata de remolacha.")], 1.5)
# 9. days seventy-six to ninety-nine
S("one", 9, [(0.3, "n", "Desde ese día hay un solo búnker. Y sois cuatro.")], 1.0)
S("cards", 9, [(0.2, "n", "Toc se llama Nilo. Odia madrugar, y hace trampas a las cartas.")], 0.8)
S("drawing", 9, [(0.2, "n", "Y lleva en el bolsillo un dibujo de su casa. Igual que tú.")], 1.1)
S("football", 9, [(0.2, "n", "Jugáis la final del mundo… con un calcetín.")], 2.2)
S("confetti", 9, [(0.2, "n", "Una mañana, Miga aparece lleno de papelitos de colores. Nadie sabe de dónde salen.")], 0.6)
S("flower", 9, [(0.2, "n", "Y el día noventa y cinco trae una flor. Una flor… recién cortada.")], 1.2)
# 10. day one hundred
S("again", 10, [(0.3, "n", "Y así llegamos al día cien.")], 2.0)
S("both", 10, [(0.2, "n", "Si son los tuyos, se llevarán a Nilo. Si son los suyos… os llevarán a vosotros.")], 0.6)
S("swap", 10, [(0.2, "n", "Así que os cambiáis los cascos. Si vienen a por uno… que se lleven a los tres.")], 1.1)
S("light", 10, [(0.3, "n", "Giras la rueda. La puerta cruje… y la luz os da en la cara.")], 0.9)
S("girl", 10, [(0.6, "n", "No es un ejército. Es una niña. Y está muy enfadada.")], 0.5)
S("mouse", 10, [(0.2, "g", "¡Por fin! ¿Me devolvéis a mi ratón?")], 0.6)
S("warwhat", 10, [(1.4, "s", "¿Y… la guerra?")], 0.6)
S("over", 10, [(0.3, "g", "¿Qué guerra? ¡Se acabó hace veinticinco días!")], 0.8)
S("fireworks", 10, [(0.4, "n", "Hace veinticinco días. El día que tembló todo. No eran bombas…"), (0.5, "n", "¡Eran los fuegos artificiales de la paz!")], 1.6)
S("clues", 10, [(0.2, "n", "Por eso Miga volvía lleno de papelitos. ¡Llevaba un mes trayéndoos pistas!")], 0.8)
S("out", 10, [(0.4, "n", "Salís los tres juntos. El sol pica. La hierba huele a verano. Y nadie sabe quién es de qué bando… porque lleváis los cascos cambiados.")], 1.8)
S("home", 10, [(0.8, "n", "Hoy, en la pared de tu cuarto hay una tubería vieja. Y cada noche, antes de dormir, alguien da tres golpes.")], 4.2)
S("end", 10, [(0.2, "n", "Y tú… ¿habrías contestado?")], 9.0)

LINES = [(i, k, q[1], q[2]) for i, s in enumerate(SHOTS) for k, q in enumerate(s["lines"])]
ACTS = sorted({s["act"] for s in SHOTS})

# the day stamps: shot, second of the shot, the counter goes from... to..., and the name of the chapter
CARDS = [
    ("knock", 1.75, 1, 100, "ALGUIEN LLAMA"),
    ("run", 1.60, 0, 1, "SOLO HAY UNA PUERTA"),
    ("count", 0.25, 1, 5, "FALTA UNA LATA"),
    ("drip", 0.25, 5, 14, "LA ÚLTIMA LATA"),
    ("night", 0.45, 14, 23, "TRES GOLPES"),
    ("candle", 0.25, 23, 31, "SIN AIRE"),
    ("order", 0.20, 31, 32, "NI UN GOLPE MÁS"),
    ("parcel", 0.25, 32, 45, "EL LAZO AZUL"),
    ("harmonica", 1.05, 45, 52, "LA ARMÓNICA"),
    ("tremble", 0.25, 52, 75, "EL TECHO"),
    ("one", 0.25, 75, 76, "UN SOLO BÚNKER"),
    ("flower", 0.25, 76, 95, "LA FLOR"),
    ("again", 0.25, 95, 100, "LLAMAN A LA PUERTA"),
]


def ticks(a, b):
    """The seconds after the stamp starts at which its counter changes, slowing down, and the number shown from then on."""
    n = min(b - a, 14)
    return [(0.10 + 0.62 * (i / max(1, n)) ** 1.35, round(a + (b - a) * i / n)) for i in range(n + 1)]


def timing():
    """Adds to every shot: n (frames), at (first frame of the film), a (first frame inside its act), say = [(start,
    length, who, text, number of the voice file)] in seconds of the shot."""
    LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
    q, film, act = 0, 0, {}
    for s in SHOTS:
        t, s["say"] = 0.0, []
        for pre, who, text in s["lines"]:
            t += pre
            s["say"].append((t, LEN[q], who, text, q))
            t += LEN[q]
            q += 1
        s["n"] = round((t + s["post"]) * FPS)
        s["at"], s["a"] = film, act.get(s["act"], 0)
        film += s["n"]
        act[s["act"]] = s["a"] + s["n"]
    return film, act
