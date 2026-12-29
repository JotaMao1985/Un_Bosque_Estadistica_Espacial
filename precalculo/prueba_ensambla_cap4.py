#!/usr/bin/env python3
"""
prueba_ensambla_cap4.py — las guardas de «Describir el mapa», de la crónica y de las
autoevaluaciones saben parar el ensamblado

Material de Estadística Espacial 2026-II (20929). 2026-11-02.

POR QUÉ EXISTE. Desde esa fecha cada mapa del capítulo 4 lleva una
descripción larga —lo que se VE en él, para quien no lo ve—, y
`ensambla_cap4.py` comprueba contra el dato lo que esas frases afirman: que
las sedes se apiñan más en unas zonas del dibujo que en otras, que en el
D.C. casi todas caen en el tercio norte, que las células se reparten casi
como una rejilla, que las secuoyas guardan poco más de la mitad de la
distancia que daría el azar, que la rebaraja conserva las cuentas por celda.
Un `MAL` que nadie ha visto salir puede estar bien escrito o puede ser
incapaz de dispararse, y desde fuera se ven igual: es la lección de T0.5.
Aquí cada guarda se rompe a propósito y tiene que parar.

CÓMO. El ensamblador se ejecuta en COPIA, en un directorio temporal, con
`CAP4_DESTINO` fuera de lo publicado (escribe el HTML antes de correr sus
guardas) y con UNA sustitución cada vez. Unos mutantes rompen el texto o el
cableado; otros, el dato que una frase afirma, inyectado justo después de que
el ensamblador lo lea: las dos cosas son lo que la guarda vigila. Cada copia
tiene que salir con error y nombrar el defecto. Un mutante cuya cadena no
aparece exactamente una vez es INERTE y también falla: no estaría probando
nada. Y antes de los mutantes, una copia SIN mutar tiene que salir limpia;
si no, un «cazado» no diría nada.

Uso:  python3 precalculo/prueba_ensambla_cap4.py
      (sale con 0 solo si todo está en verde; no toca lo publicado)
`audita_todo.sh` la recoge sola: busca `prueba_ensambla_cap${N}.py`.
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ENSAMBLADOR = RAIZ / "precalculo" / "ensambla_cap4.py"
CAPITULO = RAIZ / "Htmls_Espacial" / "capitulo-4-patrones-puntuales.html"

# Donde se inyecta un dato: con todas las descripciones ya escritas y antes de
# las guardas, que corren en `main()`. La guarda ve el dato roto; el texto se
# escribió con el bueno, que es justo el desajuste que tiene que cazar.
ANTES_DE_LA_TABLA = "DESCRIPCIONES = {\n"

# (nombre, texto que aparece UNA vez en `ensambla_cap4.py`, su sustituto, lo
# que la salida tiene que decir).
MUTANTES = [
    ("el mapa urbano sin `descripcion` en el registro",
     '''            + ", descripcion: " + json.dumps(DESC_URBANO, ensure_ascii=False))''', "            )",
     "no trae `descripcion`"),
    ("la descripción del D.C., corta",
     ANTES_DE_LA_TABLA, 'DESC_DC = "Corto."\n' + ANTES_DE_LA_TABLA, "caracteres"),
    ("la de las células, igual a su etiqueta",
     ANTES_DE_LA_TABLA,
     'DESC_CELLS = "Patrón regular: 42 células biológicas, más separadas entre sí de lo que daría el azar."\n'
     + ANTES_DE_LA_TABLA, "repite la etiqueta"),
    ("las zonas del urbano, de menos densa a más",
     ANTES_DE_LA_TABLA, "_zu.reverse()\n" + ANTES_DE_LA_TABLA, "urbano:"),
    ("el D.C. con sus sedes repartidas",
     ANTES_DE_LA_TABLA, '_fr["norte"] = (1500, _fr["norte"][1])\n' + ANTES_DE_LA_TABLA, "D.C.:"),
    ("las células dejan de ser casi una rejilla",
     ANTES_DE_LA_TABLA, '_C["clark_evans"] = 1.1\n' + ANTES_DE_LA_TABLA, "células:"),
    ("los pinos se apartan del azar",
     ANTES_DE_LA_TABLA, '_J["clark_evans"] = 1.3\n' + ANTES_DE_LA_TABLA, "pinos:"),
    ("las secuoyas dejan de estar en grumos",
     ANTES_DE_LA_TABLA, '_R["clark_evans"] = 0.9\n' + ANTES_DE_LA_TABLA, "secuoyas:"),
    ("los claros del urbano, desordenados",
     ANTES_DE_LA_TABLA, "_cr.reverse()\n" + ANTES_DE_LA_TABLA, "los claros"),
    ("la rebaraja cambia las cuentas por celda",
     ANTES_DE_LA_TABLA, '_RB["vacios"] = 4\n' + ANTES_DE_LA_TABLA, "ceguera:"),
    # R3: crónica de producción y duraciones.
    ("R3 · vuelve la crónica de producción a una frase",
     "Los pasos de la solución, calculados en R.", "Los pasos de la solución, verificados por el auditor.",
     "crónica de producción"),
    ("R3 · una duración declarada deja de ser la medida",
     '"La ventana forma parte del estimador", "12 min"', '"La ventana forma parte del estimador", "31 min"',
     "se sale de ±15 %"),
    # R5 · T5.1: las guardas de las autoevaluaciones, una inyección por guarda.
    ("T5.1 · una pregunta declara otro módulo", "tipo: 'opcion', modulo: 4,", "tipo: 'opcion', modulo: 3,",
     "declara `modulo: 3`"),
    ("T5.1 · una pregunta sin pista", "pista: 'La ventana no es un rectángulo.',", "", "no trae `pista`"),
    ("T5.1 · la marca de correcta se mueve",
     "{ texto: 'Se conservan en el patrón y cuentan para la intensidad',",
     "{ texto: 'Se conservan en el patrón y cuentan para la intensidad', correcta: true,", "se movió"),
    ("T5.1 · la clave de una numérica cambia", "respuesta: D4.quiz.lambda.por_m2,",
     "respuesta: D4.quiz.lambda.por_dm2,", "responde `D4.quiz.lambda.por_dm2`"),
    ("T5.1 · el enunciado cambia de caso", "pregunta: 'Se llama a ppp() con", "pregunta: 'Se usa ppp() con",
     "ya no dice «Se llama a ppp()»"),
    ("T5.1 · el tema no está en el módulo", '(6, "esperanza",', '(6, "zanahoria",', "no trata «zanahoria»"),
    ("T5.1 · se pregunta antes de leer", '"cap4-trampas": 6, "cap4-curvas"', '"cap4-trampas": 4, "cap4-curvas"',
     "antes de que se haya leído"),
    ("T5.1 · un gráfico sin dibujar", "dibujar: gfQuiz4, alto: 320,", "alto: 320,", "no trae `dibujar`"),
    ("T5.1 · un gráfico sin texto alternativo", "descripcionGrafico: descripcionGfQuiz4(),", "",
     "no trae `descripcionGrafico`"),
    ("T5.1 · una de varias respuestas con una sola cierta",
     "regla_esperada + ', y ahí el χ² es discutible', correcta: true,", "regla_esperada + ', y ahí el χ² es discutible',",
     "hacen falta al menos dos de cada"),
    ("T5.1 · la correcta delata por larga",
     "'Quedan fuera del patrón, y R lo avisa con una advertencia'",
     "'Quedan fuera del patrón, y R lo avisa con una advertencia que sale en la consola al construirlo'",
     "delata por su longitud"),
    ("T5.1 · la correcta es la más larga en demasiadas",
     "'Agregado: vecinos más cerca y huecos mayores que bajo el azar'",
     "'Agregado: vecinos más cerca y huecos mayores que bajo el azar visto'", "opción más larga en"),
    ("T5.1 · los absolutos solo en las falsas",
     "{ texto: 'Que los dos colocan sus puntos de una manera muy parecida',",
     "{ texto: 'Que los dos colocan sus puntos siempre de manera parecida',", "llevan un absoluto"),
    ("T5.1 · una cifra pegada a su unidad", "las de fuera se rechazan.'",
     "las de fuera, a 16km, se rechazan.'", "cifra escrita a mano"),
    ("T5.1 · una cifra con unidad", "las de fuera se rechazan.'",
     "las de fuera, a 2 puntos, se rechazan.'", "cifra escrita a mano"),
    ("T5.1 · una cifra en letra", "las de fuera se rechazan.'",
     "las treinta de fuera se rechazan.'", "la cifra en letra «treinta»"),
    ("T5.1 · un número fuera de los textos", "respuesta: D4.quiz.lambda.por_m2, tolerancia: 0.005,",
     "respuesta: D4.quiz.lambda.por_m2, tolerancia: 0.005, margen: 7,", "fuera de un texto"),
    ("T5.1 · una expresión que no se sabe pintar", "{ texto: 'No cambia, porque la fijan el patrón observado y su ventana',",
     "{ texto: 'No cambia, porque la fijan el patrón observado y su ventana' + String(D4.m1.sedes_total),",
     "no sé pintar"),
    ("T5.1 · las claves sin barajar",
     'doc = baraja_repartida(doc, "cap4", semilla_conocida=SEMILLA_CONOCIDA, donde="ensambla_cap4.py",\n                           reparte=_buen_reparto)',
     "doc = doc", "marcar siempre esa letra"),
    ("T5.1 · la entradilla cuenta mal", '_EN_LETRA.get(_N_Q["cap4-curvas"])', "_EN_LETRA.get(5)", "anuncia"),
    ("T5.1 · la entradilla dice otros módulos",
     '"@@M_CURVAS@@": _tramos(f[0] for f in TEMAS_QUIZ["cap4-curvas"])', '"@@M_CURVAS@@": "1 a 11"',
     "no dice qué módulos cubre"),
    ("T5.1 · el menú cuenta mal", "Once preguntas y once ejercicios", "Doce preguntas y once ejercicios",
     "el menú anuncia"),
    ("T5.1 · falta un módulo en el cuestionario final", "_N_CONTENIDO = 11", "_N_CONTENIDO = 12", "cubre los módulos"),
    ("T5.1 · el repaso apunta a otro módulo", "retroFallo: 'Módulo 7: son '", "retroFallo: 'Módulo 9: son '",
     "apuntaría mal"),
    ("T5.1 · la frase de fallo no nombra su módulo", "'Módulo 10: el borde quita", "'El borde quita",
     "no nombra el módulo 10"),
    ("T5.1 · sobran preguntas sin tema declarado", '        (1, "ventana", "Se llama a ppp()"',
     '        (1, "ventana", "x", ()),\n        (1, "ventana", "Se llama a ppp()"', "declara el tema de"),
    ("T5.1 · el dato de L − r y g cambia", ANTES_DE_LA_TABLA,
     'D["quiz"]["lr"]["g"] = 1.5\n' + ANTES_DE_LA_TABLA, "no sobran parejas"),
    ("T5.1 · el dato de la banda cambia", ANTES_DE_LA_TABLA,
     'D["quiz"]["envolvente"]["nodos"] = 20\n' + ANTES_DE_LA_TABLA, "se sale en un tramo corto"),
    ("T5.1 · el dato de las rejillas cambia", ANTES_DE_LA_TABLA,
     'D["m6"]["bogota"]["celdas_esperanza_baja"][3] = 1\n' + ANTES_DE_LA_TABLA, "la más gruesa rompe la regla"),
    # R5 · T5.2: los once ejercicios, una inyección por guarda.
    ("T5.1 · una retro repite la etiqueta de la frase de fallo", "y la ventana la elige quien analiza.'",
     "y la ventana la elige quien analiza. Módulo 1.'", "repite la etiqueta"),
    ("T5.2 · los ejercicios sin pista", """<p style="margin:0;">{_codigo(e['pista'])}</p>""",
     """<p style="margin:0;"></p>""", "no tiene pista"),
    ("T5.2 · los ejercicios sin módulo", """<span class="ejercicio-modulo text-sm">({de}.)</span>""", "",
     "no dice de qué módulo es"),
    ("T5.2 · un anuncio de salida desaparece", "#> sitios de las tres rejillas: «rej»\n", "", "líneas de salida"),
    ("T5.2 · la lectura del 2 pierde una de las dos explicaciones", """<p class="ejercicio-lectura">{_codigo(e['lectura'])}</p>""",
     """<p class="ejercicio-lectura">{_codigo(e['lectura'].replace('se agrupen', 'se junten'))}</p>""",
     "no nombra las dos explicaciones"),
    ("T5.2 · la banda de Python del 11 pasa a mínimo y máximo", "lo, hi = orden[24], orden[-25]                          # rango",
     "lo, hi = orden[0], orden[-1]                            # rango", "no es la del rango 25"),
    ("T5.2 · la figura de R del 11 dibuja K", 'plot(L, . - r ~ r, main', 'plot(K, . - r ~ r, main',
     "no dibuja L(r)"),
    ("T5.2 · un apartado sin su fila", 'for p in e["pasos"])\n    mods',
     'for p in e["pasos"] if not p["paso"].startswith("(c)"))\n    mods', "apartados sin fila"),
    ("T5.2 · vuelve la cifra con la que el módulo contesta", """<p class="ejercicio-lectura">{_codigo(e['lectura'])}</p>""",
     """<p class="ejercicio-lectura">{_codigo(e['lectura'])} {n(D["m1"]["factor_lambda"]) if k == 1 else ""}</p>""",
     "ya lo contesta"),
    ("T5.2 · el código arma la ruta por trozos",
     'd <- reg[reg$patron == "japanesepines", ]\na <- ppp', 'd <- reg[reg$patron == "japanesepines", ]\nfile.path("x")\na <- ppp',
     "arma rutas por trozos"),
    ("T5.2 · el código lee un archivo fuera del extracto",
     'd <- reg[reg$patron == "japanesepines", ]\na <- ppp',
     'd <- reg[reg$patron == "japanesepines", ]\notro <- read.csv("datos/crudo/x.csv")\na <- ppp',
     "no está en el extracto"),
    ("T5.2 · el 8 lee un archivo", "# Seis puntos (metros) en una ventana de 10 m x 6 m\na <- 10; b <- 6\ncurva",
     '# Seis puntos\nz <- read.csv("entrega/datos/cap4_regimenes.csv")\na <- 10; b <- 6\ncurva', "solo el ejercicio 8"),
    ("T5.2 · un ejercicio no declara sus datos", '4: ("regimenes",),', "4: (),", "declara []"),
    ("T5.1 · la fuente de «Dónde se evalúa» cambia", "_EV = lee_evaluacion(_EV_TEXTOS)",
     '_EV_TEXTOS["taller3"] = ""\n_EV = lee_evaluacion(_EV_TEXTOS)', "el recuadro «Dónde se evalúa» lo repite"),
    ("T5.1 · el simulacro vuelve a decir Carya", "# El archivo del simulacro lo escribe un generador",
     'SIM["preguntas"][0]["enunciado"] += " Carya"\n# El archivo del simulacro lo escribe un generador',
     "vuelve a decir «Carya»"),
    # R5 · T5.1, verificación: lo que se pinta y lo que la clave da por cierto.
    ("T5.1 · los cuadros B y C se permutan",
     "{ letra: 'B', dx: 1.15, dy: 1.2, x: rw.x, y: rw.y.map(v => v + 1) },",
     "{ letra: 'B', dx: 1.15, dy: 1.2, x: ce.x, y: ce.y.map(v => v + 1) },", "el código de la figura `MAPAS_QUIZ4`"),
    ("T5.1 · la figura de G y F pinta otro patrón", "const m = D4.m7.redwood;", "const m = D4.m7.cells;",
     "la figura `gfQuiz4` lee"),
    ("T5.1 · la figura de L − r pinta otro patrón", "const m = D4.m8.redwood;", "const m = D4.m8.cells;",
     "la figura `lrQuiz4` lee"),
    ("T5.1 · la figura de g pinta otro patrón", "const gAnilloQuiz4 = canvas => {\n      const m = D4.m9.cells;",
     "const gAnilloQuiz4 = canvas => {\n      const m = D4.m9.redwood;",
     "la figura `gAnilloQuiz4` lee"),
    ("T5.1 · la figura de la banda pinta otra realización", "s = E.sims[D4.quiz.envolvente.sim - 1];",
     "s = E.sims[D4.quiz.envolvente.sim];", "el código de la figura `bandaQuiz4`"),
    ("T5.1 · una retro correcta atribuye la causa",
     "'Eso es exactamente lo que dice el test, ni más ni menos: la nula es el Poisson homogéneo, y se rechaza.'",
     "'Eso es: rechazar demuestra que las sedes se atraen.'", "atribuye una causa"),
    ("T5.1 · el dato de G en el origen cambia", ANTES_DE_LA_TABLA,
     'D["quiz"]["gf"]["g_desde"] = 0.001\n' + ANTES_DE_LA_TABLA, "desde qué r deja de valer cero"),
    ("T5.1 · los dos juegos de conteos dejan de empatar", ANTES_DE_LA_TABLA,
     'D["quiz"]["empate"]["b"] = [1, 1, 3, 1]\n' + ANTES_DE_LA_TABLA, "dos juegos de conteos distintos"),
]

# La copia vive en un directorio temporal: sus dos rutas relativas a
# `__file__` se fijan al árbol de verdad, y la salida va a `CAP4_DESTINO`.
RUTAS_DE_LA_COPIA = [
    ("RAIZ = pathlib.Path(__file__).resolve().parent.parent",
     f"RAIZ = pathlib.Path({str(RAIZ)!r})"),
]


def ensambla_en_copia(fuente: str, tmp: pathlib.Path) -> tuple[int, str]:
    for viejo, nuevo in RUTAS_DE_LA_COPIA:
        fuente = fuente.replace(viejo, nuevo)
    copia = tmp / "ensambla_cap4.py"
    copia.write_text(fuente, encoding="utf-8")
    entorno = dict(os.environ, CAP4_DESTINO=str(tmp / "salida.html"),
                   PYTHONPATH=str(RAIZ / "precalculo"))
    r = subprocess.run([sys.executable, str(copia)], cwd=RAIZ, env=entorno,
                       capture_output=True, text=True, timeout=600)
    return r.returncode, r.stdout + r.stderr


def main() -> int:
    if not CAPITULO.exists():
        sys.exit(f"PARADO: no existe {CAPITULO.relative_to(RAIZ)}; ensámblalo con ensambla_cap4.py")
    fuente = ENSAMBLADOR.read_text(encoding="utf-8")
    publicado_antes = CAPITULO.read_bytes()
    print("=== prueba_ensambla_cap4.py — las guardas del ensamblador ===")
    for viejo, _ in RUTAS_DE_LA_COPIA:
        if fuente.count(viejo) != 1:
            print(f"  MAL  la copia del ensamblador no se puede fijar al árbol: «{viejo}» "
                  f"aparece {fuente.count(viejo)} veces")
            return 1

    cazados, colados, inertes = 0, [], []
    with tempfile.TemporaryDirectory(prefix="prueba_ensambla_cap4_") as d:
        tmp = pathlib.Path(d)
        cod, sal = ensambla_en_copia(fuente, tmp)
        if cod != 0:
            print("  MAL  la copia del ensamblador SIN mutar no sale limpia; los mutantes no medirían nada")
            print("       " + sal[-400:].replace("\n", "\n       "))
            return 1
        print("  OK   control: la copia sin mutar ensambla limpia fuera de lo publicado")
        for nombre, viejo, nuevo, espera in MUTANTES:
            if fuente.count(viejo) != 1:
                inertes.append(nombre)
                print(f"  INERTE  «{nombre}»: la cadena a mutar aparece {fuente.count(viejo)} veces y debía ser 1")
                continue
            cod, sal = ensambla_en_copia(fuente.replace(viejo, nuevo), tmp)
            linea = next((l.strip() for l in sal.splitlines() if espera in l), None)
            if cod != 0 and linea:
                cazados += 1
                print(f"  OK   mutante «{nombre}» para el ensamblado: {linea[:90]}")
            else:
                colados.append(nombre)
                print(f"  MAL  mutante «{nombre}» NO para el ensamblado (código {cod}; "
                      f"la salida no dice «{espera}»)")
                print("       " + sal[-300:].replace("\n", "\n       "))

    # La escalera (claves a, b, c, d en orden) no sale de una mutación de texto: se prueba la función.
    sys.path.insert(0, str(RAIZ / "precalculo"))
    import ensambla_cap4 as E
    escalera = {"x": [{"tipo": "opcion", "opciones": [("", j == k) for j in range(4)]} for k in (0, 1, 2)]}
    salteada = {"x": [{"tipo": "opcion", "opciones": [("", j == k) for j in range(4)]} for k in (0, 2, 1)]}
    if E._en_escalera(escalera) != ["x"] or E._en_escalera(salteada):
        colados.append("T5.1 · claves en escalera")
        print("  MAL  la guarda de la escalera no distingue una escalera de una tanda salteada")
    else:
        print("  OK   la guarda de la escalera caza la escalera y deja pasar la tanda salteada")

    intacto = CAPITULO.read_bytes() == publicado_antes
    if not intacto:
        print("  MAL  el capítulo publicado cambió durante los mutantes: CAP4_DESTINO no lo protegió")
    print("\n" + "=" * 70)
    print(f"  {cazados} de {len(MUTANTES)} mutantes paran el ensamblado"
          + (f" · {len(inertes)} inerte(s)" if inertes else "")
          + (f" · {len(colados)} colado(s)" if colados else ""))
    print("=" * 70)
    return 0 if (intacto and not colados and not inertes) else 1


if __name__ == "__main__":
    sys.exit(main())
