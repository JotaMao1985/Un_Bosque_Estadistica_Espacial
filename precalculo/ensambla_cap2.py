#!/usr/bin/env python3
"""
ensambla_cap2.py — construye el capítulo 2 del material (T2.2b)

Material de Estadística Espacial 2026-II (20929).
«SIG, sistemas de referencia y georreferenciación con sf» · semanas 2-3

MISMO REPARTO QUE EL CAPÍTULO 1, y es deliberado (Checkpoint 1: el
capítulo 1 es el molde):

  · La **prosa** vive en f-strings y se interpola aquí desde el JSON. Es
    lo que audita `audita_texto_cap2.py`.
  · El **JavaScript** NO se interpola: recibe el JSON entero como
    `DATOS_CAP2` y saca de ahí sus cifras con `n5()`. Así una pregunta
    del quiz no puede quedarse con un número viejo, porque no tiene
    ninguno escrito.
  · Los **mapas** se registran con su JSON LITERAL, no con una función:
    `audita_texto_base.geomapas()` solo puede comprobar los cortes, el n
    y el peso de un mapa cuya fuente sea un objeto.

LAS DOS DESVIACIONES DEL MOLDE, decididas por Javier el 2026-08-04 y
declaradas aquí porque el Checkpoint 1 exige declararlas:

  1. **12 preguntas en vez de 8.** El quiz de 8 del módulo 12 más un
     bloque de 4 «trampas de CRS» a mitad de capítulo, después del
     módulo 6. Motivo: este capítulo cubre DOS semanas de clase y sus
     errores son los que de verdad se cometen en la práctica.
  2. **5 ejercicios guiados en vez de 4.** Desde R5 · T5.2 (2026-12-11), once: el plan
     pidió práctica para los módulos que no la tenían.

Y LA REGLA DEL RITMO (§9.1 del plan), que aquí rige entera: ningún módulo
abre pidiendo trabajo · todo componente interactivo va con dos párrafos,
el que lo motiva y **el que lo cierra** · el encabezado del módulo es un
contrato. Esa regla no la caza ninguna comprobación automática.

Uso:  python3 precalculo/ensambla_cap2.py
      (desde la carpeta `Estadistica espacial/`)
"""
from __future__ import annotations

import html as _html
import json
import os
import re
import pathlib
import sys
from baraja_opciones import baraja_documento, baraja_repartida, posiciones_cargadas
from baraja_opciones import _bloques as _bloques_js, _fin as _fin_js
import genera_referencias  # noqa: E402  (R4: las citas y las listas, generadas)

RAIZ = pathlib.Path(__file__).resolve().parent.parent
from pon_boton_indice import aplica as aplica_boton
import mide_duraciones_cap1  # noqa: E402
import subprocess  # noqa: E402
PLANTILLA = RAIZ / "plantilla" / "plantilla-capitulo.html"
SALIDAS = RAIZ / "precalculo" / "salidas"
PUBLICADO = RAIZ / "Htmls_Espacial" / "capitulo-2-crs-georreferenciacion.html"
# `CAP2_DESTINO` manda la salida a otra parte, como en los capítulos 1 y 5: el
# ensamblador escribe el HTML ANTES de correr sus guardas, y
# `prueba_ensambla_cap2.py` lo ejecuta con guardas rotas a propósito. Sin
# esto, cada mutante dejaría lo publicado construido con el defecto. El
# botón al índice se calcula siempre para la ruta publicada.
DESTINO = pathlib.Path(os.environ.get("CAP2_DESTINO") or PUBLICADO)

D = json.loads((SALIDAS / "cap2_datos.json").read_text(encoding="utf-8"))
M = json.loads((SALIDAS / "cap2_mapas.json").read_text(encoding="utf-8"))
S = json.loads((SALIDAS / "cap2_soluciones.json").read_text(encoding="utf-8"))
# Los vectores que solo dibujan las gráficas (R2 del capítulo 2): van aparte de
# `cap2_datos.json` para no ensanchar el índice de cifras del auditor de la prosa.
G = json.loads((SALIDAS / "cap2_graficos.json").read_text(encoding="utf-8"))

el, gr, pr = D["elipsoide"], D["grados"], D["proyecciones"]
ep, et, md = D["epsg"], D["etiquetar"], D["medir"]
fo, cs, po = D["formatos"], D["csv_sf"], D["posicional"]
tp, ig = D["topologia"], D["ingenieria"]
PT = pr["tabla"]


def n(x, d=5):
    """Cinco decimales por defecto: la regla de publicación de T0.5."""
    return f"{float(x):.{d}f}"


def n_signo(x, d=5):
    """Como `n`, con el signo menos tipográfico (U+2212): una longitud oeste en la prosa."""
    return n(x, d).replace("-", "\u2212")


def ent(x):
    """Entero con espacio fino U+202F. NO usar dentro de KaTeX."""
    return f"{int(round(float(x))):,}".replace(",", "\u202f")


def ent_mate(x):
    """El mismo entero para DENTRO de una fórmula: KaTeX no entiende U+202F."""
    return f"{int(round(float(x))):,}".replace(",", r"\,")


def enumera(xs):
    """«a, b y c»: para las listas de las descripciones de los lienzos."""
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]


def firma(valor, unidad=""):
    return f"<strong>{valor}</strong>{unidad}"


def cabecera(num, titulo, ingles, objetivo):
    return f"""
  <!-- ============================================================ -->
  <!-- MÓDULO {num} · {titulo[:52]:<52} -->
  <!-- ============================================================ -->
  <template id="module-{num}">
    <div class="animate-fade-in">
      <div class="border-b border-gray-100 pb-6 mb-6">
        <div class="flex items-center space-x-2 text-sm text-secondary font-semibold mb-2 uppercase tracking-wide">
          <span>Módulo {num}</span>
        </div>
        <h2 class="text-3xl font-bold text-gray-900 mb-4" style="border:none; padding:0;">{titulo}
          <span class="text-gray-400 font-normal text-2xl">/ {ingles}</span></h2>
        <div class="bg-gray-50 rounded-lg p-4 border border-gray-200 flex items-start gap-3">
          <span class="text-xl">🎯</span>
          <div>
            <h3 class="font-bold text-gray-800 text-sm" style="margin:0;">Objetivo</h3>
            <p class="text-gray-600 text-sm" style="margin:0;">{objetivo}</p>
          </div>
        </div>
      </div>
"""


CIERRE = """    </div>
  </template>
"""

# R4 · T4.2 (2026-12-09), el molde del capítulo 1. La lista de fuentes de cada
# módulo que cita: la escribe `genera_referencias.genera()` entre los dos
# marcadores, con las obras de las <cite class="cita"> de ESE módulo, y cada
# cita enlaza a su entrada (`#ref-mN-clave`), porque solo el módulo abierto
# está en el DOM. Va en los módulos que citan y no en `CIERRE`: un módulo sin
# citas se quedaría con el título y la lista vacía.
FUENTES_MODULO = """
      <aside class="fuentes-modulo" style="margin-top:1.5rem; border-top:1px solid #d9e2dd; padding-top:0.75rem;">
        <h4 style="margin:0;">Fuentes citadas en este módulo</h4>
        <!--FUENTES-MODULO:inicio--><!--FUENTES-MODULO:fin-->
      </aside>
"""
CIERRE_FUENTES = FUENTES_MODULO + CIERRE


def tabs(etiqueta, r_code, py_code):
    return f"""      <div class="code-tabs">
        <div class="code-tabs-nav" role="tablist" aria-label="{etiqueta}">
          <button class="code-tab-btn active" data-lang="r" role="tab" aria-selected="true">R</button>
          <button class="code-tab-btn" data-lang="python" role="tab" aria-selected="false">Python</button>
        </div>
        <div class="code-tab-panel" data-lang="r">
          <pre><code class="language-r">{r_code}</code></pre>
        </div>
        <div class="code-tab-panel" data-lang="python" hidden>
          <pre><code class="language-python">{py_code}</code></pre>
        </div>
      </div>
"""


# =====================================================================
# R3 · T3.3 (D3; lec:C2-04, C2-05, C2-27; par:C2-20): el extracto de datos
# =====================================================================
# Los bloques leían `datos/procesado/…` y `precalculo/salidas/…`, llamaban a
# `carga_municipios()` y a `source("precalculo/fuentes.R")`, y varios usaban
# objetos o un `sf_use_s2(FALSE)` que dejaba otro módulo. Ahora cada bloque se
# ejecuta solo y lee `entrega/datos/`, que escribe `genera_datos_cap2.R` (lo
# llama genera_cap2.R) y que sí viaja al sitio; los tamaños y los conteos que
# se publican junto a cada enlace vienen de `D["extracto"]`. Cada módulo que lee
# datos lleva UNA nota, delante de su primer bloque, con los enlaces y la frase
# de la ruta, como el capítulo 1. `guardas_de_t33()` lo comprueba.
EX = D["extracto"]
CARPETA_DATOS = EX["carpeta"]
# La atribución, con la frase que el material ya usa (el módulo 1 del Taller 1)
# y las licencias de `datos/procesado/procedencia.json`.
ATRIB_DANE = ("del <strong>DANE</strong> (Marco Geoestadístico Nacional) por vía de "
              "geoBoundaries (CC BY 4.0)")
ATRIB_IDEAM = ("las estaciones son del <strong>IDEAM</strong> (normales climatológicas, "
               "CC BY-SA 4.0)")
ATRIB_SED = ("las sedes, de la <strong>Secretaría de Educación del Distrito</strong> "
             "(CC BY-SA 4.0)")
ATRIB_SDP = ("las localidades, de la <strong>Secretaría Distrital de Planeación</strong> "
             "(CC BY 4.0)")
FRASE_TERCEROS = "Son datos de terceros que se redistribuyen <strong>con atribución</strong>:"


def tam_archivo(f):
    """El tamaño de un archivo del extracto, en KB o en MB, tal como lo midió R."""
    return f"{f['mb']}&nbsp;MB" if f["bytes"] >= 1e6 else f"{f['kb']}&nbsp;KB"


def enlace_datos(clave):
    f = EX[clave]
    return (f'<a href="../{f["ruta"]}" download target="_blank" rel="noopener">'
            f'<code>{f["archivo"]}</code></a> ({tam_archivo(f)})')


def nota_datos(texto, varios=True, cola=""):
    """La nota de descarga de un módulo: los enlaces y la frase de la ruta."""
    ruta = ("los busca en <code>{c}/</code>: esa ruta se cambia por la del lugar donde se hayan "
            "guardado." if varios else
            "lo busca en <code>{c}/</code>: esa ruta se cambia por la del lugar donde se haya "
            "guardado.").format(c=CARPETA_DATOS)
    return f"""      <p class="text-sm nota-datos" style="margin:0 0 0.5rem;">{texto} El código
        {ruta}{(' ' + cola) if cola else ''}</p>

"""


def sim(ident, titulo, pie="", alto=260, mandos=True, *, aria):
    """Un simulador con su lienzo de Chart.js.

    `aria` ES OBLIGATORIO, y es lo que oye quien no ve el gráfico (M9 de la
    segunda revisión del capítulo 5, llevado aquí el 2026-10-27). Hasta
    entonces el lienzo llevaba el título como `aria-label`: «Cuánto mide un
    grado, según la latitud», sin ejes, sin series y sin datos. Ahora dice qué
    se dibuja —los ejes, las series con su color, qué cambian los botones—, y
    la lectura, que es donde están las cifras, es su descripción
    (`aria-describedby`) y se anuncia cuando cambia (`aria-live`). El
    ensamblado para si un lienzo vuelve a repetir su título.

    El envoltorio es `.grafico-wrapper` CON ALTURA EXPLÍCITA, que es el
    contrato de la plantilla. La primera versión de esto inventó una
    clase `.simulador-lienzo` que no existe en el CSS: el canvas medía
    cero de alto, Chart.js creaba el gráfico sin quejarse y los diez
    simuladores salían en blanco. Consola limpia, cero errores, cero
    píxeles — solo se ve midiendo la tinta del lienzo, que es para lo que
    existe el recorrido instrumentado de T*n*.3.
    `mandos=False` es para los que no tienen ninguno (2026-10-27, el patrón del capítulo 4): hasta
    entonces todos publicaban un `.simulador-controles` vacío —el hueco de su margen— y el icono de
    los deslizadores. La guarda de `main()` ata el marcado al JS: un simulador con contenedor de
    mandos tiene que llenarlo, y uno que construye mandos tiene que tener dónde.
    """
    icono = "fa-sliders" if mandos else "fa-chart-column"
    return f"""      <div class="simulador" data-simulador="{ident}">
        <h4><i class="fas {icono}" aria-hidden="true"></i> {titulo}</h4>
        {f'<p class="simulador-intro">{pie}</p>' if pie else ''}
{'        <div class="simulador-controles"></div>' + chr(10) if mandos else ''}        <div class="grafico-wrapper" style="height:{alto}px;">
          <canvas role="img" aria-label="{_html.escape(aria)}" aria-describedby="lectura-{ident}"></canvas>
        </div>
        <div class="simulador-lectura" id="lectura-{ident}" aria-live="polite"></div>
      </div>
"""


def fila(*celdas):
    """Una fila de tabla, con la primera celda como encabezado.

    Existe para poder construir las tablas FUERA de los f-strings de la
    prosa: en Python 3.10 la parte de expresión de un f-string no admite
    una contrabarra, así que un `\\"` dentro del `{...}` es un
    SyntaxError. Sacarlo aquí también deja la prosa legible.
    """
    cab, resto = celdas[0], celdas[1:]
    return ('            <tr><th scope="row">' + str(cab) + '</th>'
            + ''.join('<td>' + str(c) + '</td>' for c in resto) + '</tr>\n')


def quiz_html(ident, titulo, bajada):
    """El marcado que el motor de autoevaluaciones espera, entero.

    Un `<div class="quiz-container">` a secas no basta: `renderAutoevaluacion`
    busca `.quiz-preguntas`, `.quiz-resumen`, `.quiz-progreso-barra` y
    `.quiz-conteo`, y si falta el primero revienta con un TypeError que
    tumba `iniciarAutoevaluaciones()` — y con él todo lo que `loadModule()`
    llama después, que es exactamente el defecto nº 2 de A.12.
    """
    return f"""      <div class="quiz" data-quiz="{ident}">
        <h4><i class="fas fa-circle-question" aria-hidden="true"></i> {titulo}</h4>
        <p class="text-sm" style="margin-bottom:0;">{bajada}</p>
        <div class="quiz-progreso" role="presentation"><div class="quiz-progreso-barra"></div></div>
        <div class="quiz-preguntas"></div>
        <div class="quiz-resumen" role="status" hidden></div>
        <div class="quiz-marcador">
          <span class="quiz-conteo"></span>
          <button type="button" class="quiz-reiniciar">Reiniciar</button>
        </div>
      </div>
"""


# =====================================================================
# R5 · T5.1: de qué trata cada pregunta de las dos autoevaluaciones
#
# Una fila por pregunta, en el orden de QUIZ_JS: el módulo al que remite, el
# tema que tiene que aparecer en lo que se pregunta (enunciado y opciones) y
# en la prosa de ese módulo, y una frase del enunciado que lo ancla al caso.
# Las entradillas de los dos cuestionarios —cuántas preguntas, de qué
# módulos— se escriben desde aquí, y `guardas_del_quiz()` comprueba que esta
# tabla y QUIZ_JS cuentan lo mismo. Revisión C5 (C2-21): el cuestionario final
# decía «sobre los once módulos anteriores» y no tocaba el 8, el 10 ni el 11.
# =====================================================================
TEMAS_QUIZ = {
    "cap2-trampas": [
        (3, "conforme", "proyección nueva"),
        (4, "factor de escala", "transversa de Mercator"),
        (5, "st_set_crs", "declara EPSG:4326"),
        (6, "sf_use_s2", "st_area()"),
    ],
    "cap2-final": [
        (1, "datum", "Bogotá 1975"),
        (2, "correlación", "fórmula euclídea"),
        (3, "equal earth", "densidad de población"),
        (7, "shapefile", "st_write"),
        (8, "st_as_sf", 'coords = c("lat", "lon")'),
        (8, "coma decimal", "as.numeric"),
        (9, "redondeo", "decimales"),
        (9, "borde", "cambian de localidad"),
        (10, "inválida", "suma de sus áreas"),
        (10, "st_relate", "st_touches"),
        (11, "geohash", "están cerca"),
        (11, "filtro de cajas", "fuerza bruta"),
    ],
}
_EN_LETRA = {1: "una", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho",
             9: "nueve", 10: "diez", 11: "once", 12: "doce", 13: "trece", 14: "catorce", 15: "quince"}


def _en_letra(k: int) -> str:
    return _EN_LETRA[k]


def _tramos(modulos) -> str:
    """«1 a 3 y 7 a 11»: los módulos, en tramos seguidos."""
    ms, tramos = sorted(set(modulos)), []
    for m in ms:
        if tramos and m == tramos[-1][1] + 1:
            tramos[-1][1] = m
        else:
            tramos.append([m, m])
    piezas = [f"{a}" if a == b else f"{a} y {b}" if b == a + 1 else f"{a} a {b}" for a, b in tramos]
    return piezas[0] if len(piezas) == 1 else ", ".join(piezas[:-1]) + " y " + piezas[-1]


def _cubre(clave: str) -> list[int]:
    return [m for m, _, _ in TEMAS_QUIZ[clave]]


N_TRAMPAS, N_FINAL = len(TEMAS_QUIZ["cap2-trampas"]), len(TEMAS_QUIZ["cap2-final"])
CUBRE_TRAMPAS, CUBRE_FINAL = _tramos(_cubre("cap2-trampas")), _tramos(_cubre("cap2-final"))
_solo_t = sorted(set(_cubre("cap2-trampas")) - set(_cubre("cap2-final")))
_comun_t = sorted(set(_cubre("cap2-trampas")) & set(_cubre("cap2-final")))
# Revisión de la T5.1: «los del 3 al 6 tienen además las suyas» sugería que el 4, el 5 y el 6 salen
# también en el cuestionario final, y no salen.
SOLO_TRAMPAS = ("los del " + _tramos(_solo_t).replace(" a ", " al ") + " se preguntan en las trampas del módulo 6"
                + ((", que traen además " + _en_letra(len(_comun_t)) + " del " + _tramos(_comun_t))
                   if _comun_t else ""))
if len(set(_cubre("cap2-trampas"))) != N_TRAMPAS:
    sys.exit("PARADO: T5.1 · el bloque de trampas ya no lleva una pregunta por módulo, y su entradilla lo dice")


def mapa_html(ident, titulo=None, controles=False):
    """El div de un `.geomapa`, y sus botones FUERA de él.

    Hasta el 2026-11-02 este div llevaba dentro un `.geomapa-controles`, y
    `iniciarGeomapas()` REESCRIBE el innerHTML del mapa para montar su marco,
    su leyenda y sus desplegables: los botones de las proyecciones no
    existieron nunca. La prosa del módulo 3 decía «cambia de proyección con
    los botones» y el mapa enseñaba Mercator y nada más, sin un error en
    consola. Van como HERMANO del mapa, como en el capítulo 3, y los pone
    `cablearCap2()`.
    """
    titulo = titulo or TITULOS_MAPA[ident]
    if titulo != TITULOS_MAPA[ident]:
        sys.exit(f"PARADO: {ident} · el título del marcado no es el del registro, y el motor pinta el del registro")
    ctrl = (f'      <div class="geomapa-controles" id="ctrl-{ident}" role="group" '
            f'aria-label="Elige la proyección del mapa"></div>\n' if controles else "")
    return ctrl + f"""      <div class="geomapa" data-geomapa="{ident}">
        <p class="geomapa-titulo">{titulo}</p>
        <div class="geomapa-marco">
          <canvas class="geomapa-lienzo" role="img" aria-label="{titulo}"></canvas>
        </div>
      </div>
"""


# LOS TÍTULOS DE LOS MAPAS, UNA SOLA VEZ (C2-29, 2026-12-07). El del marcado lo
# sustituía el motor al pintar por el `titulo` que trae el JSON de R, así que
# el título que se leía no era el que escribía el ensamblador. Ahora el
# registro lleva el mismo (`titulo` manda sobre el del dato) y las cifras que
# llevan salen del JSON.
_EN0, _N5G = po["encuadre"], ig["geohash"]["niveles"][1]
# El geohash usa el encuadre del redondeo (V-12): la misma localidad fuera, y
# lo que queda fuera, contado por R.
_GHF = D["visto"]["geohash"]["fuera"]
if _GHF["localidad_fuera"] != _EN0["localidad_fuera"] or not 0 < _GHF["n_celdas"] < _N5G["n_celdas"]:
    sys.exit("PARADO: el mapa del geohash ya no deja fuera lo mismo que el del redondeo")
if not (len(M["proyecciones_mundo"]["vistas"]) == 7 and len(M["proyecciones_colombia"]["vistas"]) == 3
        and M["proyecciones_mundo"]["vistas"][0]["nombre"] == "Equirrectangular (lon/lat tal cual)"):
    sys.exit("PARADO: los títulos dicen «la equirrectangular y seis proyecciones» y «tres sistemas», y ya no son")
TITULOS_MAPA = {
    "cap2-proyecciones": ("El mundo con la longitud y la latitud tal cual (equirrectangular) y bajo seis "
                          "proyecciones, con la distorsión medida"),
    "cap2-proyecciones-co": "Colombia bajo tres sistemas de referencia",
    "cap2-error-3116": "Exceso de área de EPSG:3116, por departamento",
    "cap2-invertidos": "Las estaciones del IDEAM con la longitud y la latitud intercambiadas",
    "cap2-degradado": (f"Bogotá sin {_EN0['localidad_fuera']}: {ent(po['n_muestra_mapa'])} posiciones reales y "
                       f"las {ent(_EN0['n_posiciones_dentro'])} que quedan al redondear a dos decimales"),
    "cap2-sesgo": (f"Sedes que cambian de localidad con {ent(po['sesgo']['sigma_m'])} m de error posicional, "
                   f"sin {_EN0['localidad_fuera']}"),
    "cap2-geohash": f"Celdas de geohash de longitud {ent(_N5G['longitud'])} sobre las sedes de Bogotá, sin {_EN0['localidad_fuera']}",
}


# =====================================================================
# MÓDULO 1 · La Tierra no es plana ni una esfera
# =====================================================================
# Regla del ritmo, primera: el módulo NO abre pidiendo trabajo. Abre
# situando, y el primer componente llega cuando ya hay algo que mirar.
#
# LA ENTRADA SOBRE EL SIG (2026-08-14). El §6 del plan no le daba módulo
# propio y el capítulo entraba directo al elipsoide, así que la sigla del
# título —«SIG, sistemas de referencia y georreferenciación»— era lo único
# que la nombraba: el temario del syllabus pide «exposición de SIG y
# sistemas de referencia» y el material la daba por sabida. Va AQUÍ y no en
# un módulo 13 porque renumerar arrastraría el `modulo:` de las doce
# preguntas del quiz y las tres decenas de remisiones «Módulo N» de la
# prosa, a cambio de nada: lo que faltaba eran cinco párrafos de encuadre,
# no una unidad de trabajo. El encabezado del módulo es un contrato (§9.1),
# así que su objetivo se amplía en la misma edición.
_dt = el["datum"]
_t3 = _dt["tres_parametros"]
_OPS_DATUM = list(dict.fromkeys(_dt["operacion"]))       # las distintas, en su orden
if _t3["nombre"] in _OPS_DATUM or not all(x < _t3["exactitud_m"] for x in _dt["transformaciones"]["exactitud_m"]
                                          if x != _t3["exactitud_m"]):
    sys.exit("PARADO: la de tres parámetros ya es la que PROJ pone primero en alguna ciudad, o ya no es la menos exacta")
# Lo que la prosa del datum afirma de las transformaciones, contra el dato (R1 del capítulo 2).
if len(set(_dt["operacion_exactitud_m"])) != 1 or _dt["operacion_exactitud_m"][0] >= _t3["exactitud_m"]:
    sys.exit("PARADO: las transformaciones regionales del datum ya no comparten una exactitud mejor que la de tres parámetros")
if not (400 < _dt["desp_min_m"] and _dt["desp_max_m"] < 600 and 400 < _t3["rango_m"][0] and _t3["rango_m"][1] < 600):
    sys.exit("PARADO: «del orden de medio kilómetro» ya no describe el desplazamiento del datum")
# Son DOS de tres parámetros, y la prosa nombra cada una (segunda pasada de la ronda 1, V-03).
_d3 = _dt["de_tres_parametros"]
_ex_datum = _dt["transformaciones"]["exactitud_m"]
if not (_d3["n"] == 2 and _d3["otra"] not in _OPS_DATUM and _d3["otra"] != _t3["nombre"]
        and _d3["otra_exactitud_m"] == min(_ex_datum) and _t3["exactitud_m"] == max(_ex_datum)
        and _ex_datum.count(min(_ex_datum)) == 1 and _ex_datum.count(max(_ex_datum)) == 1):
    sys.exit("PARADO: módulo 1 · ya no hay dos transformaciones de tres parámetros, la menos exacta y la más exacta")
# Lo que oye quien no ve los gráficos (M9): qué dibujan, con qué ejes y qué da
# la lectura. Las cifras salen del JSON, como las de la prosa, y tampoco aquí
# se calcula ninguna: `sin_aritmetica.py` lee también estos formateadores.
_r = el["radios"]
_GR = G["radios"]
if not (all(b > a for a, b in zip(_GR["N_km"], _GR["N_km"][1:])) and all(b > a for a, b in zip(_GR["M_km"], _GR["M_km"][1:]))
        and all(m < nn for m, nn in zip(_GR["M_km"][:-1], _GR["N_km"][:-1]))):
    sys.exit("PARADO: módulo 1 · «los dos crecen hacia el polo y N va por encima de M» ya no vale en la curva")
_ARIA_RADIOS = (
    f"Gráfico de línea: los dos radios de curvatura del elipsoide, en km, de {ent(_GR['lat'][0])}° a "
    f"{ent(_GR['lat'][-1])}° de latitud, sobre un eje de latitud proporcional. "
    f"N, el del primer vertical, va en verde, y M, el del meridiano, en naranja; {enumera(_GR['ciudades']['nombre'])} "
    "van marcadas sobre las dos curvas, con su nombre junto al punto de N. Los dos crecen "
    f"hacia el polo y M más deprisa, así que su razón N/M baja de {n(_r['razon_N_M'][0])} en el ecuador a "
    f"{n(_r['razon_N_M'][-1])} a {n(_r['lat'][-1], 0)}°. La lectura da cuánto le saca N a M en el ecuador y "
    "esas dos razones.")
_GG = G["grados"]
_ARIA_GRADOS = (
    f"Gráfico de línea: cuántos metros mide un grado sobre el elipsoide WGS84, de {ent(_GG['lat'][0])}° a "
    f"{ent(_GG['lat'][-1])}° de latitud, sobre un eje de latitud proporcional. Hay dos "
    "botones. Con «Los dos grados», el eje vertical va desde cero; el grado "
    f"de longitud, en naranja, cae de {ent(gr['lon_m_elipsoide'][0])} m en el ecuador a "
    f"{ent(gr['lon_m_elipsoide'][-1])} m a {n(gr['lat'][-1], 0)}°; el de latitud, en verde, apenas se mueve "
    f"—crece {ent(gr['lat_elipsoide_recorrido_m'])} m en todo el tramo—, y en marrón discontinuo va el de "
    f"latitud sobre la esfera, que es constante; {enumera(G['radios']['ciudades']['nombre'])} van marcadas sobre la "
    "curva de longitud. Con «El de latitud, de cerca», solo los dos grados de latitud, con un eje vertical "
    "ajustado a ellos: el del elipsoide sube y el de la esfera es una recta horizontal. La lectura da, en la "
    "primera vista, el grado de longitud en el ecuador y en el extremo y cuántas veces mide el de Bogotá el de "
    "Oslo; en la segunda, el de latitud en el ecuador y en el extremo, lo que recorre y lo que mide sobre la esfera.")

MOD1 = cabecera(
    1, "La Tierra no es plana ni una esfera", "Geoid, ellipsoid, datum",
    "Situar el curso dentro de un SIG, y distinguir geoide, elipsoide y datum "
    "midiendo qué cuesta confundirlos."
) + f"""
      <p>El capítulo 1 trató la posición como un dato dado: dos números por fila, o un polígono
      por municipio, listos para medir distancias y contar vecinos. Este capítulo pregunta qué
      significan esos números, y qué pasa cuando se leen con un significado que no es el suyo.
      Es el paso que el capítulo 1 daba por hecho, <strong>poner un dato en su sitio</strong>, y
      aquí se mide lo que cuesta cada equivocación al darlo.</p>

      <h3>Primera parte · Qué es un SIG</h3>

      <p>La palabra que encuadra todo lo demás es <strong>sistema de información geográfica</strong>,
      SIG. Si se define por lo que hace —un sistema para capturar, almacenar, consultar, analizar
      y representar datos referidos a la superficie terrestre—, la definición es correcta y sirve
      de poco, porque describe igual de bien a una hoja de cálculo con una columna de direcciones. Lo que de
      verdad separa a un SIG de una tabla es más estrecho y más útil: en un SIG <strong>la
      posición es un atributo de primera clase</strong>. No es un dato que acompaña a la fila, es
      un dato sobre el que se pregunta, y las preguntas que admite —qué contiene a qué, qué toca a
      qué, qué queda a menos de quinientos metros de qué— no se responden ordenando ni filtrando
      las demás columnas.</p>

      <div class="definition">
        <h3>Qué convierte una tabla en una capa</h3>
        <p>Tres piezas, y si falta una no hay SIG. La primera es una <strong>geometría</strong>
        por fila, con tipo propio —punto, línea, polígono— y no dos columnas numéricas: las
        {ent(et['n_localidades'])} localidades de Bogotá con las que trabaja este capítulo suman
        {firma(ent(et['n_vertices']), ' vértices')}, y eso no cabe en un par de columnas. La
        segunda es un <strong>sistema de referencia declarado</strong>, que dice qué significan
        esos números; sin él la geometría es aritmética sin unidades. La tercera es un juego de
        <strong>operaciones que respetan la geometría</strong> —intersecar, unir, medir, contar
        lo que cae dentro—, que ninguna base de datos corriente ofrece. La tercera es la que se
        ve, la segunda es la que se olvida, y este capítulo trata sobre todo de la segunda.</p>
      </div>

      <div class="definition">
        <h3>Las dos palabras del título</h3>
        <p>Un <strong>sistema de referencia de coordenadas</strong> —<strong>CRS</strong>, por
        sus siglas en inglés— es lo que convierte dos números en un sitio del suelo: dice sobre
        qué superficie se mide, dónde está anclada y en qué unidades van las cifras. Los hay de
        dos clases. Uno <strong>geográfico</strong> da longitud y latitud, en grados, sobre un
        elipsoide anclado con un datum (las tres palabras se explican más abajo); uno
        <strong>proyectado</strong> da este y norte, en metros, sobre un plano al que se ha
        llevado ese elipsoide con una proyección (módulo 3). <span data-afirma="c2-m1-01">La más
        conocida de las bases de sistemas de referencia registrados es el registro
        <strong>EPSG</strong>: en él cada sistema lleva un código, y su editor, la IOGP
        (<em>International Association of Oil and Gas Producers</em>), lo publica sin costo
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§2.4"></cite>
        <cite class="cita" data-ref="iogp-epsg-dataset"></cite></span>. El módulo 4 lo
        presenta; de momento bastan dos códigos: EPSG:4326 es el geográfico del GPS, y
        EPSG:9377 el proyectado con que trabaja este curso.</p>
        <p style="margin-bottom:0;"><strong>Georreferenciar</strong> es dar a cada registro su
        posición en un CRS: a partir de unas coordenadas que ya traía, o a partir de una
        dirección postal, y entonces se llama <strong>geocodificar</strong>. Las dos cosas se
        pueden hacer mal sin que nada se detenga, y el módulo 9 mide lo que cuesta un error de
        geocodificación.</p>
      </div>

      <p>Que esas tres piezas signifiquen lo mismo en R, en Python, en PostGIS y en QGIS no es
      casualidad: hay un estándar debajo. <span data-afirma="c2-m1-02"><strong>Simple
      Features</strong>, del Open Geospatial Consortium (OGC) y recogido también como norma ISO, es
      el estándar que describe las geometrías: los siete tipos más corrientes, cómo se escriben y
      qué operaciones admiten, entre ellas las que dicen si dos geometrías se tocan
      <cite class="cita" data-ref="pebesma2023spatial" data-loc="§3.1; §3.2"></cite></span>. <span
      data-afirma="c2-m1-03">El paquete <code>sf</code> se llama así por él —<em>simple
      features</em>— <cite class="cita" data-ref="pebesma2016sf"></cite></span>, y una capa escrita
      desde R se abre en GeoPandas o en QGIS porque los tres comparten ese modelo y leen y escriben
      los archivos con la misma biblioteca, GDAL, de la que se habla más abajo. Ese es el modelo
      <strong>vectorial</strong>: objetos discretos con frontera. Hay un segundo modelo, el
      <strong>ráster</strong>: <span data-afirma="c2-m1-04">una rejilla regular de celdas, que es
      como se guardan las imágenes de satélite y los modelos digitales de elevación
      <cite class="cita" data-ref="pebesma2023spatial" data-loc="§1.3; §1.6"></cite></span>; este
      curso lo usa poco: del variograma
      a la econometría espacial, casi todo lo que viene después ocurre sobre datos
      vectoriales.</p>

      <p>Falta decir por qué el SIG de este curso se escribe en vez de pulsarse. No es que QGIS
      sea peor —para mirar una capa, componer un mapa o corregir una geometría a mano es mejor,
      y conviene tenerlo instalado—: es que <strong>un clic no deja rastro</strong>. Un análisis
      hecho con el ratón no se vuelve a ejecutar sobre los datos del año siguiente, no lo puede
      revisar otra persona y no se sostiene en un informe. Así que aquí el SIG es <code>sf</code>
      sobre R, con GeoPandas al lado, y <span data-afirma="c2-m1-05">por debajo corren GDAL, GEOS
      y PROJ, las tres bibliotecas que el capítulo 1 presentó en su módulo 8: GDAL lee y escribe
      los formatos, GEOS hace las operaciones geométricas en el plano y PROJ convierte coordenadas
      de un sistema de referencia a otro
      <cite class="cita" data-ref="pebesma2023spatial" data-loc="§1.7; §7.1; §7.3"></cite></span>. <span
      data-afirma="c2-m1-06">No son de R: GDAL, por ejemplo, la usan también Python y QGIS
      <cite class="cita" data-ref="pebesma2023spatial" data-loc="§1.7"></cite></span>. De las
      tres, PROJ es la que más trabaja en este capítulo.</p>

      <p>Con eso ya se puede repartir el capítulo. Los módulos 1 a 6 son la segunda pieza de la
      lista: qué es un sistema de referencia, qué destruye una proyección, cuál elegir y qué
      pasa si se etiqueta mal. Los módulos 7 a 11 son la primera y la tercera: en qué formato
      vive una capa, cómo se construye desde un CSV, cuánto se equivoca una posición, cómo se
      valida una geometría y cómo se opera sobre ella cuando las filas se cuentan por millones.
      Y la advertencia que los cose: <strong>una capa sin sistema de referencia declarado no es
      una capa</strong>, es una tabla de números que se parecen a coordenadas. El módulo 4 elige,
      con sus razones, el sistema en que trabaja el curso desde ahí: <strong>EPSG:9377</strong>.</p>

      <p>La idea que sostiene el capítulo entero es esta: <strong>un sistema de referencia mal
      puesto no da error, da un resultado equivocado con buena cara</strong>. Ponerlo mal no
      detiene nada: como mucho hay un aviso —el módulo 5 enseña cuál, y lo fácil que es no
      verlo—. Lo que se detiene después, cuando se detiene, lo hace con un mensaje que no
      nombra el sistema de referencia; y mientras tanto el número que sale tiene todo el
      aspecto de un número correcto. Es una familia entera de fallos, y conviene tenerle nombre
      desde ya: <strong>la operación que devuelve un valor plausible en vez de fallar</strong>.
      Por eso los once módulos que siguen no discuten cuál es el sistema correcto en abstracto:
      <em>miden</em> lo que cuesta cada equivocación concreta.</p>

      <h3>Segunda parte · Sobre qué superficie se mide</h3>

      <p>Todo lo que este curso va a hacer —contar puntos, comparar áreas, ajustar un
      variograma— empieza por una pregunta que parece de otra asignatura: <em>¿sobre qué
      superficie se está midiendo?</em> La respuesta corta es que sobre ninguna sola. <span
      data-afirma="c2-m1-07">La Tierra tiene una forma física irregular, el <strong>geoide</strong>
      —la que tendría si toda ella estuviera al nivel medio del mar—, que se aproxima con una
      superficie matemática manejable, el <strong>elipsoide</strong>, y las proyecciones de los
      mapas a gran escala se construyen sobre el elipsoide, no sobre el geoide
      <cite class="cita" data-ref="snyder1987map" data-loc="p. 11"></cite></span>. Esa
      aproximación hay que anclarla al terreno con un <strong>datum</strong>. Tres cosas distintas
      que en el lenguaje corriente se llaman «el sistema de coordenadas». Del geoide este capítulo
      solo necesita saber que existe y que no es lo que se usa para medir; los dos siguientes se
      miden aquí.</p>

      <div class="definition">
        <h3>El elipsoide WGS84, en números</h3>
        <p><span data-afirma="c2-m1-08">WGS84, el datum global que el GPS popularizó, tiene por
        elipsoide de referencia uno de revolución achatado por los polos
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§2.2; §2.3; §2.4"></cite>
        <cite class="cita" data-ref="snyder1987map" data-loc="pp. 11–13"></cite></span>. <span
        data-afirma="c2-m1-09">Bastan dos parámetros para definirlo, y se adoptan por convención:
        en GRS 80, en el que se basa WGS84, el semieje mayor se toma como valor exacto y el
        aplanamiento es un valor adoptado
        <cite class="cita" data-ref="snyder1987map" data-loc="pp. 11–13"></cite></span>. En WGS84,
        el semieje mayor, \\(a\\), vale exactamente {firma(ent(el['a']), ' m')}, y el
        aplanamiento —cuánto más corto es el semieje menor \\(b\\), en proporción:
        \\(f = (a-b)/a\\)— se fija por su inverso, \\(1/f\\), que vale exactamente
        {firma(n(el['aplanamiento_inv'], 9))}. De ahí sale
        todo lo demás: el semieje menor, {firma(n(el['b'], 4), ' m')}, y con él un
        abultamiento ecuatorial de {firma(n(el['a_menos_b'], 4), ' m')} — algo más de
        veintiún kilómetros de diferencia entre el radio del ecuador y el del polo.</p>
      </div>

      <p>Ese achatamiento no es un adorno: cambia el tamaño de las cosas según dónde estén. <span
      data-afirma="c2-m1-10">La curvatura del elipsoide se describe con dos radios que no
      coinciden —el del meridiano, \\(M\\), y el del primer vertical, \\(N\\), perpendicular al
      meridiano— <cite class="cita" data-ref="snyder1987map" data-loc="pp. 24–25"></cite></span>, y
      su cociente mide cuánto se aparta la
      superficie de una esfera en cada latitud. Los dos dependen de la latitud, \\(\\varphi\\), y de
      la <strong>primera excentricidad al cuadrado</strong>, \\(e^2 = 2f - f^2\\), que es cero en una
      esfera y crece con el achatamiento. El simulador siguiente los recorre: en el
      ecuador \\(N\\) supera a \\(M\\) en {n(_r['n_menos_m_km'][0], 2)}&nbsp;km y
      la diferencia se cierra según se sube hacia el polo.</p>

      <p>\\( M(\\varphi) = \\dfrac{{a\\,(1-e^2)}}{{(1-e^2\\sin^2\\varphi)^{{3/2}}}}
      \\qquad N(\\varphi) = \\dfrac{{a}}{{(1-e^2\\sin^2\\varphi)^{{1/2}}}} \\)</p>

{sim('radios', 'Los dos radios de curvatura del elipsoide, por latitud',
     'Con la primera excentricidad al cuadrado e² = ' + n(el['e2'], 8) + '.', mandos=False, aria=_ARIA_RADIOS)}
      <p>Lo que el simulador enseña es que la Tierra no tiene «un radio». En cuanto una
      fórmula pide uno —y toda fórmula sobre la esfera lo pide, porque la esfera tiene uno solo,
      el mismo en todas las direcciones— hay que decir cuál, y esa elección se paga. El módulo 6 pondrá cifra a ese pago sobre el área de Colombia; aquí
      basta con una distancia larga.</p>

      <div class="warning-box">
        <h3>La esfera contra el elipsoide, sobre {el['esfera_vs_elipsoide']['origen']}–{el['esfera_vs_elipsoide']['destino']}</h3>
        <p>La geodésica sobre el elipsoide mide
        {firma(ent(el['esfera_vs_elipsoide']['d_elipsoide_m']), ' m')} y la de la esfera que
        usa <code>s2</code> (de {n(el['esfera_vs_elipsoide']['radio_s2_km'], 2)}&nbsp;km de radio),
        {firma(ent(el['esfera_vs_elipsoide']['d_esfera_m']), ' m')}. La
        diferencia es de {firma(n(el['esfera_vs_elipsoide']['dif_m'], 3), ' m')}, un
        {firma(n(el['esfera_vs_elipsoide']['dif_pct']) + ' %')} del total. Es poco, y conviene
        no concluir de ahí que la esfera sea una buena aproximación: en esta ruta sus errores
        se compensan. El módulo 6 mide lo que pasa cuando no se compensan.</p>
      </div>

      <p>Falta la tercera pieza, y es la que más silencio hace. <span data-afirma="c2-m1-11">El
      <strong>datum</strong> es lo que ata el elipsoide al terreno: dice dónde está su centro y
      cómo está orientado <cite class="cita" data-ref="pebesma2023spatial" data-loc="§2.3"></cite></span>.
      <span data-afirma="c2-m1-12">Unas cifras de latitud y longitud solo señalan un punto del
      suelo si se sabe en qué datum están
      <cite class="cita" data-ref="pebesma2023spatial" data-loc="§2.3"></cite></span>, y cambiar
      de datum sin cambiar las cifras no produce ningún error —siguen siendo latitudes y
      longitudes válidas— pero señala otro punto. <span data-afirma="c2-m1-13">Colombia usó el
      datum <em>Bogotá 1975</em> —en el registro, el datum {_dt['datum_codigo']}—, cuyo punto
      fundamental es el observatorio de Bogotá, hasta que lo sustituyó MAGNA-SIRGAS, cuyo sistema
      geográfico es EPSG:{D['registro']['e4686']['codigo']}
      <cite class="cita" data-ref="iogp-epsg-dataset"></cite></span>; el de Bogotá 1975 es
      EPSG:{_dt['destino_epsg']}. Para pasar de él a WGS84 el registro EPSG no trae una transformación sino
      {ent(_dt['n_transformaciones'])}. Dos son de tres parámetros, es decir, solo desplazan
      el centro del elipsoide: «{_t3['nombre']}», que lo mueve
      ({n(_t3['terna']['dx_m'], 0)}, {n(_t3['terna']['dy_m'], 0)}, {n(_t3['terna']['dz_m'], 0)})&nbsp;m
      —en los ejes cartesianos con origen en el centro de la Tierra, X, Y y Z, que no son el este,
      el norte y la altura de ningún sitio— y
      declara una exactitud de {n(_t3['exactitud_m'], 0)}&nbsp;m, la peor de todas, y
      «{_d3['otra']}», que declara {n(_d3['otra_exactitud_m'], 1)}&nbsp;m, la mejor, pero solo para
      un rincón del Casanare: su área de uso es la que el registro describe como
      «{_d3['otra_area_uso']}». Las demás
      añaden rotaciones y un factor de escala. PROJ, la biblioteca que hace la cuenta por
      debajo de <code>st_transform</code>, las ordena según la zona que se le pida, y <span
      data-afirma="c2-m1-14"><code>st_transform</code> usa la de mayor exactitud entre las
      que le ofrece <cite class="cita" data-ref="pebesma2023spatial" data-loc="§7.7"></cite></span>. Para las
      cinco ciudades de la tabla PROJ no pone primero ninguna de esas dos sino otras
      ({enumera('«' + o + '»' for o in _OPS_DATUM)}), todas con
      {n(_dt['operacion_exactitud_m'][0], 0)}&nbsp;m de exactitud declarada. De ellas sale la
      tabla.</p>

      <div class="tabla-caja">
        <table>
          <caption>Cuánto se mueve un punto si sus coordenadas de {_dt['destino_nombre']} se
            leen como si fueran WGS84.</caption>
          <thead><tr><th scope="col">Ciudad</th><th scope="col">Desplazamiento (m)</th></tr></thead>
          <tbody>
{''.join(f'            <tr><th scope="row">{c}</th><td>{n(v, 2)}</td></tr>' + chr(10) for c, v in zip(_dt['ciudad'], _dt['desplazamiento_m']))}          </tbody>
        </table>
      </div>

      <p>Entre {firma(n(_dt['desp_min_m'], 2), ' m')} y {firma(n(_dt['desp_max_m'], 2), ' m')},
      con una media de {firma(n(_dt['desp_medio_m'], 2), ' m')}. Medio kilómetro de error
      sistemático, sin un solo mensaje en consola: unas coordenadas geográficas tomadas en
      Bogotá 1975 y leídas como si fueran WGS84 se descolocan eso. La cifra exacta depende de
      la transformación que se use —con «{_t3['nombre']}» saldría entre
      {n(_t3['rango_m'][0], 2)} y {n(_t3['rango_m'][1], 2)}&nbsp;m, hasta
      {n(_t3['dif_max_con_la_tabla_m'], 2)}&nbsp;m de diferencia con la tabla—; el orden
      de magnitud, no.</p>

      <div class="definition" id="entorno-cap2">
        <h3>Lo que este capítulo añade al entorno</h3>
        <p>El entorno es el del capítulo 1: el recuadro «Prepara tu entorno» del módulo 8 del
          <a href="capitulo-1-datos-espaciales.html">capítulo 1</a> instala R, Python y los paquetes
          que usan sus bloques. Este capítulo añade un paquete en R y nombra uno en Python. En R,
          <code>lwgeom</code>: con s2 apagado, <code>sf</code> mide las áreas y las distancias sobre
          longitud y latitud con funciones de <code>lwgeom</code>, <span data-afirma="c2-m1-15">que
          <code>sf</code> solo sugiere, no exige, y por eso no se instala con <code>sf</code>
          <cite class="cita" data-ref="pebesma2016sf"></cite></span>, y sin él <code>st_area</code>
          se detiene pidiéndolo. En Python, <code>pyproj</code>, la interfaz de PROJ que los bloques
          importan para leer los sistemas de referencia y medir sobre el elipsoide. <span
          data-afirma="c2-m1-16">Llega ya con <code>geopandas</code>, que lo instala como dependencia,
          así que la orden de abajo suele responder que ya está
          <cite class="cita" data-ref="geopandas-install"></cite></span>; se escribe porque los
          bloques lo importan por su nombre.</p>
        <pre><code class="language-r arranque"># Windows y macOS:
install.packages("lwgeom",
  type = "binary")

# Linux:
install.packages("lwgeom")</code></pre>
        <pre><code class="language-bash">pip install pyproj</code></pre>
      </div>

{tabs('El elipsoide desde el código',
      '''library(sf)
cr &lt;- st_crs(4326)
round(as.numeric(cr$SemiMajor), 1)
#&gt; [1] ''' + ent(el['a']).replace(chr(0x202f), '') + '''

# El datum viejo: mismas cifras, otro punto del suelo
p &lt;- st_sfc(st_point(c(-74.0721, 4.7110)), crs = 4326)
q &lt;- st_transform(p, 4218)
sf_use_s2(FALSE)   # distancia sobre el elipsoide, no sobre una esfera (módulo 6)
qq &lt;- st_sfc(st_point(st_coordinates(q)[1, ]), crs = 4326)
round(as.numeric(st_distance(p, qq)), 2)
#&gt; [1] ''' + n(_dt['desplazamiento_m'][0], 2),
      '''import pyproj
eli = pyproj.CRS(4326).ellipsoid
print(round(eli.semi_major_metre, 1))
#&gt; ''' + n(el['a'], 1) + '''

g = pyproj.Geod(ellps="WGS84")
tr = pyproj.Transformer.from_crs(4326, 4218, always_xy=True)
lo, la = tr.transform(-74.0721, 4.7110)
print(round(g.inv(-74.0721, 4.7110, lo, la)[2], 2))
#&gt; ''' + n(_dt['desplazamiento_m'][0], 2))}
      <p>Con el elipsoide y el datum en su sitio, la pregunta siguiente es la que separa a
      quien sabe usar coordenadas de quien cree que las sabe usar: <em>¿son la latitud y la
      longitud unas coordenadas cartesianas cualesquiera?</em> El módulo 2 la contesta con un
      metro en la mano.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 2 · Latitud y longitud no son coordenadas cartesianas
# =====================================================================
_eu = gr["euclidea"]
if not 1.9 <= gr["bogota_vs_oslo"] < 2:
    sys.exit("PARADO: «casi el doble» ya no describe la razón Bogotá/Oslo del grado de longitud")
MOD2 = cabecera(
    2, "Latitud y longitud no son coordenadas cartesianas", "Degrees are not metres",
    "Medir cuánto vale un grado según dónde se esté, y qué le hace eso a una distancia."
) + f"""
      <p>Un par de columnas llamadas <code>lon</code> y <code>lat</code> tiene todo el aspecto
      de un par de coordenadas cartesianas: dos números reales, uno por eje. Casi cualquier
      biblioteca las tratará como tales si se le pide, y ninguna se quejará. El problema es
      que <strong>un grado no mide lo mismo en los dos ejes, ni lo mismo en todas partes</strong>,
      y una resta entre grados no es una distancia.</p>

      <p>El grado de <em>longitud</em> separa dos puntos del mismo paralelo, y los paralelos se
      encogen hacia los polos: su longitud va con el coseno de la latitud. Lo que mide el
      capítulo es la distancia más corta entre esos dos puntos, la geodésica, que no sigue el
      paralelo sino que se curva un poco hacia el polo; el arco a lo largo del paralelo,
      \\((\\pi/180)\\,N(\\varphi)\\cos\\varphi\\) con la \\(N\\) del módulo 1, es algo más largo
      —en el ecuador coinciden, y a la latitud de Oslo el arco le saca
      {n(gr['paralelo']['dif_m'][1], 2)}&nbsp;m—. <span data-afirma="c2-m2-01">El grado de
      <em>latitud</em> se mide sobre el meridiano, de una latitud a la siguiente, y sería
      constante sobre una esfera; sobre el elipsoide crece un poco hacia el polo
      <cite class="cita" data-ref="snyder1987map" data-loc="pp. 24–25"></cite></span>, porque allí la
      curvatura es menor (es la \\(M\\) del módulo 1 la que manda). El
      simulador enseña las dos: la primera en su vista inicial, y la segunda con el botón «El de
      latitud, de cerca», que pone los dos grados de latitud en su propia escala.</p>

{sim('grados', 'Cuánto mide un grado, según la latitud',
     'Distancias geodésicas sobre el elipsoide WGS84.', aria=_ARIA_GRADOS)}
      <p>En el ecuador un grado de longitud mide {firma(n(gr['lon_m_elipsoide'][0], 2), ' m')}
      y uno de latitud {firma(n(gr['lat_m_elipsoide'][0], 2), ' m')}; a 80° el de longitud ha
      caído a {firma(n(gr['lon_m_elipsoide'][-1], 2), ' m')}, un
      {firma(n(gr['lon_pct_del_ecuador'][-1]) + ' %')} de lo que medía. Y hay un detalle que
      conviene no pasar por alto: <strong>sobre la esfera el grado de latitud es constante</strong>
      —entre el ecuador y los {n(gr['lat'][-1], 0)}° no varía: mide lo mismo a cualquier latitud— mientras que
      sobre el elipsoide recorre {firma(n(gr['lat_elipsoide_recorrido_m'], 2), ' m')}. La
      constancia es el artefacto, no el dato: la pone la esfera, que no tiene achatamiento,
      y no la Tierra.</p>

      <div class="insight-box">
        <h3>Bogotá contra Oslo</h3>
        <p>A la latitud de Bogotá un grado de longitud mide
        {firma(n(gr['bogota_vs_oslo'], 4), ' veces')} lo que mide a la de Oslo. El mismo
        código, la misma unidad, el mismo número escrito en el CSV — y casi el doble de
        terreno. Colombia está tan cerca del ecuador que aquí casi todo el mundo se libra de
        este error; por eso el código que se escribe aquí y se reutiliza en otra latitud es
        justamente el que lo sufre.</p>
      </div>

      <p>La consecuencia práctica se mide sobre dato real. Tomando
      {ent(_eu['n_pares'])} pares de las {ent(_eu['n_estaciones'])} estaciones del IDEAM y
      comparando la distancia euclídea en grados con la geodésica, la razón kilómetros por
      grado va de {firma(n(_eu['km_por_grado_min'], 4))} a
      {firma(n(_eu['km_por_grado_max'], 4))}: un recorrido del
      {firma(n(_eu['recorrido_pct']) + ' %')}. Si los grados fueran proporcionales a los
      metros, esa razón sería constante.</p>

      <p>Y sin embargo la correlación entre las dos es {firma(n(_eu['corr']))}. Las dos cosas
      son ciertas al mismo tiempo, y no se contradicen: la correlación dice que la distancia en
      grados ordena los pares casi igual que la de verdad; el recorrido de la razón dice que,
      par a par, la escala cambia. Esa tensión vuelve una y otra vez en el capítulo:
      <strong>una medida puede ser buenísima en promedio y romper igualmente la decisión que
      se toma con ella</strong>. El ejercicio 4 del módulo 12 lo lleva hasta el final con los
      grafos de vecindad del capítulo 6.</p>

{tabs('Un grado, medido',
      '''library(sf)
sf_use_s2(FALSE)   # sobre el elipsoide; con s2 mediría sobre una esfera (módulo 6)
p1 &lt;- st_sfc(st_point(c(0, 0)), crs = 4326)
p2 &lt;- st_sfc(st_point(c(1, 0)), crs = 4326)
cat(sprintf("%.2f", as.numeric(st_distance(p1, p2))), fill = TRUE)
#&gt; ''' + n(gr['lon_m_elipsoide'][0], 2) + '''

q1 &lt;- st_sfc(st_point(c(0, 59.9139)), crs = 4326)
q2 &lt;- st_sfc(st_point(c(1, 59.9139)), crs = 4326)
cat(sprintf("%.2f", as.numeric(st_distance(q1, q2))), fill = TRUE)
#&gt; ''' + n(gr['lon_m_elipsoide'][8], 2) + '''''',
      '''import pyproj
g = pyproj.Geod(ellps="WGS84")     # geodésicas sobre el elipsoide WGS84
print(f"{g.inv(0, 0, 1, 0)[2]:.2f}")
#&gt; ''' + n(gr['lon_m_elipsoide'][0], 2) + '''
print(f"{g.inv(0, 59.9139, 1, 59.9139)[2]:.2f}")
#&gt; ''' + n(gr['lon_m_elipsoide'][8], 2))}
      <p>Si los grados no son metros, la salida obvia es convertirlos: aplanar la Tierra sobre
      un plano y trabajar allí. Eso es proyectar, y tiene un precio que el módulo 3 no
      describe sino que mide.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 3 · Proyectar es elegir qué destruir
# =====================================================================
# R3 · T3.2 (lec:C2-29): LA CABECERA DE FILA SE QUEDA FIJA AL DESPLAZAR, con la
# receta de tabla ancha de los capítulos 1 y 4. A 375 px la primera columna
# («Azimutal equidistante (Bogotá)», en un solo renglón) se comía 253 de los 303 px
# de la caja y para leer las cifras de una fila había que desplazarse 700 px con
# el nombre perdido por la izquierda. Ahora la tabla va a `width:100%` con un
# mínimo —el texto parte dentro de su celda— y el nombre se queda fijo.
FIJA = "position:sticky; left:0; z-index:1;"


def _fila_proy(i):
    return (f"            <tr><th scope=\"row\" style=\"{FIJA}\">{PT['nombre'][i]}</th>"
            f"<td>{PT['familia'][i]}</td>"
            # CINCO decimales, no tres: de esta tabla argumenta el texto
            # —«tres lecturas, y las tres se sostienen en la tabla»— y la
            # regla de publicación de T0.5 es >= 5 para toda cifra de la
            # que se argumente. Con tres, una perturbación del último
            # dígito la absorbe el índice del auditor.
            f"<td>{n(PT['omega_max_grados'][i])}°</td>"
            f"<td>{n(PT['s_min'][i])} – {n(PT['s_max'][i])}</td>"
            f"<td>{n(PT['razon_med'][i])}</td>"
            f"<td>{n(PT['estiramiento'][i])}</td></tr>\n")


_i_merc, _i_3857 = 0, 1
_i_ee = PT["nombre"].index("Equal Earth")
_i_moll = PT["nombre"].index("Mollweide")
# Lo que la explicación de la columna «Familia» afirma, contra el dato (R3 · T3.2).
if not (PT["omega_max_grados"][_i_3857] > 0.1 > PT["omega_max_grados"][_i_merc]
        and PT["s_min"][_i_moll] < 1 < PT["s_max"][_i_moll]
        and max(1 - PT["s_min"][_i_moll], PT["s_max"][_i_moll] - 1) < 0.01 and not PT["equivalente"][_i_moll] and PT["familia"][_i_moll].startswith("equivalente sobre la esfera")
        and PT["familia"][_i_3857].startswith("ni conforme ni equivalente")):
    sys.exit("PARADO: módulo 3 · Web Mercator ya no deforma ángulos sobre el elipsoide, o Mollweide ya no se "
             "aparta de s = 1 medida contra él")
MOD3 = cabecera(
    3, "Proyectar es elegir qué destruir", "There is no perfect projection",
    "Medir la distorsión de área y de ángulo de seis proyecciones, y comprobar que ninguna es "
    "conforme y equivalente a la vez."
) + f"""
      <p><span data-afirma="c2-m3-01">Una superficie que se curva en todas direcciones, como la de
      la Tierra, no se puede desplegar sobre un plano sin deformarla <cite class="cita" data-ref="snyder1987map" data-loc="p. 3"></cite></span>. No es una
      limitación de las herramientas: es un teorema, y sus consecuencias son las que hacen que
      no exista «el mapa correcto». Toda proyección conserva algunas propiedades y destruye
      otras, y la pregunta profesional nunca es cuál es la buena sino <em>qué estoy dispuesto
      a perder para esto que estoy haciendo</em>.</p>

      <p><span data-afirma="c2-m3-02">Las tres familias clásicas se nombran por lo que salvan.
      Una proyección <strong>conforme</strong> conserva los ángulos en cada punto —y por tanto las
      formas locales— a cambio de deformar las áreas. Una <strong>equivalente</strong> conserva
      las áreas y deforma las formas. Una <strong>equidistante</strong> conserva las distancias,
      pero solo desde un punto o a lo largo de unas líneas concretas. Ninguna conserva las
      tres cosas, y ninguna conserva las dos primeras a la vez
      <cite class="cita" data-ref="snyder1987map" data-loc="p. 4"></cite></span>.</p>

      <div class="definition">
        <h3>La indicatriz de Tissot</h3>
        <p><span data-afirma="c2-m3-03">Nicolas Auguste Tissot publicó en 1859 y en 1881 un
        análisis de la deformación de las proyecciones, y con él una forma de <em>verla</em>:
        un círculo infinitesimal del terreno se proyecta en el mapa como una elipse, que es un
        círculo si la proyección es conforme
        <cite class="cita" data-ref="snyder1987map" data-loc="p. 20"></cite></span>. Basta
        dibujar esa elipse sobre el mapa y mirarla. Si sale un círculo, en ese punto no hay deformación angular. Si sale una elipse muy
        alargada, la hay mucha. Y si sale grande, es que el área se está inflando. Los dos
        semiejes de esa elipse, \\(a'\\) el mayor y \\(b'\\) el menor, son la mayor y la menor
        <strong>escala lineal</strong> en ese punto —cuántos metros del mapa corresponden a un
        metro del terreno, según la dirección—, y lo dicen todo: <span data-afirma="c2-m3-04">la
        deformación angular máxima es \\(\\omega = 2\\arcsin\\frac{{a'-b'}}{{a'+b'}}\\) y la
        <strong>escala de área</strong> es el producto \\(s = a'\\,b'\\)
        <cite class="cita" data-ref="snyder1987map" data-loc="p. 21; p. 24"></cite></span>. <strong>Conforme</strong> equivale a \\(\\omega = 0\\);
        <strong>equivalente</strong>, a \\(s = 1\\). (Las primas distinguen estos semiejes de los
        del elipsoide, \\(a\\) y \\(b\\), del módulo 1. Quien vaya a la fuente encontrará otra
        notación: allí los semiejes de la indicatriz se llaman \\(a\\) y \\(b\\), y
        \\(a'\\) y \\(b'\\) son su suma y su diferencia.)</p>
      </div>

      <p>En el mapa siguiente las elipses naranjas son indicatrices: cada una es la elipse en
      que la proyección convierte un círculo infinitesimal de ese punto, dibujada al tamaño que
      tendría un círculo de {firma(ent(pr['radio_km']), ' km')}. No es el círculo de
      {ent(pr['radio_km'])}&nbsp;km proyectado entero, que en Mercator, a latitudes altas, ya no
      saldría elíptico: la escala cambia demasiado de un borde al otro. Al cambiar de
      proyección con los botones hay que mirar dos cosas a la vez: si las elipses siguen siendo
      redondas y si cambian de tamaño de un sitio a otro. La primera vista trata la longitud y
      la latitud como si fueran coordenadas planas, que es lo que hace cualquier programa al
      que no se le dice nada. Eso ya es una proyección, <span data-afirma="c2-m3-05">la
      <strong>equirrectangular</strong> (o <em>plate carrée</em>)
      <cite class="cita" data-ref="snyder1987map" data-loc="p. 90"></cite></span>: no hay mapa
      plano sin proyección, y esta se mide como las demás.</p>

{mapa_html('cap2-proyecciones', controles=True)}
      <p>Mercator mantiene todas las elipses redondas y las hincha hacia los polos; Mollweide
      y Equal Earth las mantienen del mismo tamaño y las aplastan; Robinson no hace ni una
      cosa ni la otra. La azimutal equidistante, centrada en Bogotá, dibuja cada punto a su
      distancia de Bogotá: <span data-afirma="c2-m3-06">el círculo exterior es el antípoda de
      Bogotá <cite class="cita" data-ref="snyder1987map" data-loc="p. 191"></cite></span>, a
      {firma(ent(D['visto']['proyecciones_mundo']['antipoda_km']), ' km')}, y lo que queda cerca de él se
      estira a lo largo del borde, en cuñas. Eso que se ve, medido sobre las {ent(pr['n_indicatrices'])}
      indicatrices de la rejilla y sobre los {ent(pr['n_paises'])} países del conjunto
      <code>world</code> del paquete <code>spData</code> de R, es esta tabla.</p>

      <p>Cómo se lee. Las dos primeras columnas numéricas miden sobre la rejilla de
      indicatrices: <strong>ω máx.</strong> es la mayor deformación angular que aparece en ella,
      y <strong>escala de área</strong> da la menor y la mayor \\(s\\). Las dos últimas miden sobre
      los países, y usan la <strong>razón de área</strong> de cada uno: su área en el mapa
      dividida por su área sobre el elipsoide. La escala de área es de un punto; la razón de
      área, de un polígono entero, y por eso promedia la escala de todos sus puntos. La
      <strong>razón mediana</strong> es la mediana de esas razones, y el
      <strong>estiramiento</strong>, la razón del país más inflado dividida por la del menos
      inflado: cuántas veces se agranda un país frente a otro en el mismo mapa, 1 si ninguno se
      agranda más que otro.</p>

      <p>La columna «Familia» trae, además de las tres clásicas, tres etiquetas que piden una
      frase. <span data-afirma="c2-m3-07">Robinson es una proyección <strong>de
      compromiso</strong> <cite class="cita" data-ref="snyder1987map" data-loc="p. 34"></cite></span>:
      no conserva ni los ángulos ni las áreas, y reparte las dos deformaciones para que ninguna se
      dispare. <span data-afirma="c2-m3-08">Web Mercator aplica las fórmulas de Mercator sobre
      una esfera a coordenadas tomadas sobre el elipsoide
      <cite class="cita" data-ref="iogp-epsg-dataset"></cite></span>. Esa esfera es la del radio
      del ecuador, y sobre ella la proyección sería conforme, pero la mezcla le
      deja una deformación angular de {n(PT['omega_max_grados'][_i_3857])}° y por eso no es
      <strong>ni conforme ni equivalente</strong>. Y <span data-afirma="c2-m3-09">Mollweide es
      <strong>equivalente sobre la esfera</strong>
      <cite class="cita" data-ref="snyder1987map" data-loc="p. 249; p. 251"></cite></span>: PROJ la calcula sobre una esfera del radio del ecuador, la misma de Web
      Mercator, y no sobre el elipsoide. Medida contra el elipsoide, su escala de área es la
      razón entre las dos superficies, \(a^2/(MN)\), y queda entre {n(PT['s_min'][_i_moll])} y
      {n(PT['s_max'][_i_moll])}: la huella de haber cambiado de superficie, no un defecto de la
      proyección.</p>

      <div class="tabla-caja">
        <table style="position:relative; overflow:visible; width:100%;">
          <caption>Distorsión medida de las seis proyecciones. La razón de área es la del área
            proyectada de cada país frente a su área geodésica sobre el elipsoide.</caption>
          <thead><tr><th scope="col" style="{FIJA}">Proyección</th><th scope="col">Familia</th>
            <th scope="col">ω máx.</th><th scope="col">Escala de área</th>
            <th scope="col">Razón mediana</th><th scope="col">Estiramiento</th></tr></thead>
          <tbody>
{''.join(_fila_proy(i) for i in range(len(PT['nombre'])))}          </tbody>
        </table>
      </div>

      <p>Tres lecturas, y las tres se sostienen en la tabla. La primera:
      <strong>Mercator es conforme de verdad</strong> —su ω máxima es
      {n(PT['omega_max_grados'][_i_merc])}°, cero hasta donde el cálculo llega— y por eso
      infla las áreas sin límite: su escala de área llega a
      {firma(n(PT['s_max'][_i_merc]))} en la rejilla, y sobre los países reales el peor
      sale {firma(n(PT['razon_max'][_i_merc], 2), ' veces')} más grande de lo que es.</p>

      <p>La segunda: <strong>Equal Earth es equivalente exacta</strong>, con la escala de área
      pegada a {n(PT['s_min'][_i_ee])}–{n(PT['s_max'][_i_ee])} y una deformación angular
      que llega a {firma(n(PT['omega_max_grados'][_i_ee]) + '°')}. Ese es el intercambio,
      y está en la misma fila.</p>

      <p>Y la tercera, que es el teorema: <strong>ninguna de las seis es conforme y
      equivalente a la vez</strong>. No es una casualidad de la muestra. <span
      data-afirma="c2-m3-10">Una proyección conforme tiene \\(a' = b'\\) en todo punto —una sola
      escala lineal, que se llama \\(k\\)—, así que su escala de área es \\(s = k^2\\)
      <cite class="cita" data-ref="snyder1987map" data-loc="p. 44"></cite></span>; para que además fuera equivalente
      haría falta \\(k^2 = 1\\), es decir escala 1 en todas partes y en todas las direcciones,
      y eso es una isometría — que es justo lo que la curvatura prohíbe. En la tabla se ve
      cumplirse: ninguna fila tiene a la vez la ω máxima en cero y la escala de área pegada
      a 1.</p>

{tabs('Proyectar y medir la distorsión',
      '''library(sf)
# Mercator sobre el elipsoide: la escala lineal a la latitud phi es
# k = sqrt(1 - e2 sin^2 phi) / cos(phi), con e2 leido del propio CRS
cr &lt;- st_crs(4326)
e2 &lt;- 1 - (as.numeric(cr$SemiMinor) / as.numeric(cr$SemiMajor))^2
phi &lt;- 45 * pi / 180
k &lt;- sqrt(1 - e2 * sin(phi)^2) / cos(phi)
round(k, 5)
#&gt; [1] ''' + n(pr['mercator']['escala'][2]) + '''
# es conforme: su escala de AREA es el cuadrado de la lineal
round(k^2, 5)
#&gt; [1] ''' + n(pr['mercator']['area'][2]),
      '''import numpy as np
import pyproj
# sobre la esfera, sec(45 grados) al cuadrado es 2
print(f"{1 / np.cos(np.radians(45)) ** 2:.5f}")
#&gt; 2.00000
# sobre el elipsoide WGS84, PROJ mide la escala lineal y la de area
f = pyproj.Proj(proj="merc", ellps="WGS84").get_factors(0, 45)
print(f"{f.meridional_scale:.5f} {f.areal_scale:.5f}")
#&gt; ''' + n(pr['mercator']['escala'][2]) + ' ' + n(pr['mercator']['area'][2]))}
      <p>Con la teoría medida, el paso siguiente es operativo: en el trabajo real no se elige
      «una proyección conforme» sino un <strong>código EPSG</strong>, y hay cuatro que este
      curso usa todo el rato. El módulo 4 los pone a prueba sobre los
      {ent(ep['n_municipios'])} municipios de Colombia.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 4 · EPSG en la práctica
# =====================================================================
_f = {x["codigo"]: x for x in ep["filas"]}
_co, _ar = ep["continente"], ep["archipielago"]
_z3, _zm, _pt = ep["zona_3116"], ep["zonas_magna"], ep["pais_total"]
_rg = D["registro"]
_tm = ep["panel_tm"]
_k0 = _tm["k0"]
_cx = EX["cifras"]["extracto"]
_cc = EX["cifras"]["completo"]
# EL EXTRACTO COMPARADO CON LO PUBLICADO: lo que la nota del módulo 4 dice de la razón mínima.
if not (round(_cx["razon_min_9377"], 6) == round(_cc["razon_min_9377"], 6) == round(_f[9377]["razon_min"], 6)
        and _cx["razon_min_9377"] < _k0["e9377_al_cuadrado"] <= _cc["razon_min_9377"]):
    sys.exit("PARADO: módulo 4 · la razón mínima del extracto ya no coincide a la sexta cifra con la del "
             "completo, o ya no cae por debajo de k₀² en la séptima")
# LO QUE EL MÓDULO AFIRMA DE 3116 COMO ZONA Y DE 9377 COMO SISTEMA DEL CURSO, contra el dato (R1 del
# capítulo 2, decisión D2 de Javier: el CRS de trabajo del curso es EPSG:9377).
_m4 = []
if not (len(_zm["codigo"]) == 5 and 3116 in _zm["codigo"] and _z3["archipielago_dentro"] is False
        and all(lo < min(_zm["lon_min"]) for lo in _ar["lon_centroide"])):
    _m4.append("3116 ya no es una de cinco zonas, o el archipiélago ya cae dentro de alguna")
if not (_ar["cada_uno_invierte"] is True and min(_ar["err_3116_pct"]) > _co["max_3116_pct"]
        and min(_ar["err_9377_pct"]) > _co["max_9377_pct"]):
    _m4.append("«cualquiera de los dos municipios basta» o «los dos sistemas fallan allí más que en el continente» ya no valen")
if not (abs(_pt["err_9377_pct"]) < abs(_pt["err_3116_pct"]) and _z3["dentro"]["med_3116_pct"] < _z3["dentro"]["med_9377_pct"]
        and _z3["dentro"]["max_3116_pct"] < _z3["dentro"]["max_9377_pct"]):
    _m4.append("«9377 gana en el área total del país y 3116 dentro de su franja» ya no vale")
if _m4:
    sys.exit("PARADO: módulo 4 · " + "; ".join(_m4))
_GE = G["error_municipios"]
if not (len(_GE["lon"]) == ep["n_municipios"] == len(_GE["err_3116_pct"]) == len(_GE["err_9377_pct"])
        and len(_GE["insular"]) == _ar["n"] == len(_ar["municipios"])
        and all(_GE["lon"][i] < min(_zm["lon_min"]) for i in _GE["insular"])):
    sys.exit("PARADO: módulo 4 · la nube de municipios no es la del módulo, o el archipiélago no son sus puntos sueltos")
# QUIÉN GANA, POR LADOS (verificación de R2, V-01). La prosa situaba «el cruce» en una banda de
# distancia por la mediana de la banda, que junta el este y el oeste del meridiano de 3116. Lo que
# dice ahora —más allá de N°, todos para 9377 al este y todos para 3116 al oeste; más cerca, 3116,
# salvo la franja occidental de 1-2°— se comprueba contra las cuentas por lado que publica R, y
# contra la nube que el lector tiene delante.
_ld = ep["lados"]
_lj = list(range(_ld["desde_grados"], len(_ld["banda"])))
_mc3 = _ld["meridiano_3116"]
_gana_nube = lambda este, b: sum(1 for x, a3, a9 in zip(_GE["lon"], _GE["err_3116_pct"], _GE["err_9377_pct"])
                                 if (x > _mc3) == este and min(int(abs(x - _mc3)), len(_ld["banda"]) - 1) == b and a9 < a3)
_n_nube = lambda este, b: sum(1 for x in _GE["lon"]
                              if (x > _mc3) == este and min(int(abs(x - _mc3)), len(_ld["banda"]) - 1) == b)
if not (all(_ld["este"]["gana_9377"][i] == _ld["este"]["n"][i] for i in _lj)
        and all(_ld["oeste"]["gana_9377"][i] == 0 for i in _lj)
        and all(_ld["este"]["gana_9377"][i] == 0 for i in range(_ld["desde_grados"]))
        and _ld["lejos"]["este_n"] == sum(_ld["este"]["n"][i] for i in _lj)
        and _ld["lejos"]["oeste_n"] == sum(_ld["oeste"]["n"][i] for i in _lj)
        and _ld["cerca"]["este_n"] == sum(_ld["este"]["n"][:_ld["desde_grados"]])
        and _ld["franja_oeste"]["gana_9377"] > 0.9 * _ld["franja_oeste"]["n"]
        and _ld["cerca"]["oeste_primera_gana_9377"] < 0.1 * _ld["cerca"]["oeste_primera_n"]
        and 1 < _ld["escala1_9377"]["dist_3116_oeste_grados"] < 2
        and _ld["escala1_9377"]["lon"][1] - _mc3 > _ld["desde_grados"]
        and sum(_ld["este"]["n"]) + sum(_ld["oeste"]["n"]) == ep["n_municipios"]
        and all(_gana_nube(True, b) == _ld["este"]["gana_9377"][b] and _gana_nube(False, b) == _ld["oeste"]["gana_9377"][b]
                and _n_nube(True, b) == _ld["este"]["n"][b] and _n_nube(False, b) == _ld["oeste"]["n"][b]
                for b in range(len(_ld["banda"])))):
    sys.exit("PARADO: módulo 4 · «quien gana depende del lado y no de la distancia» ya no vale, o las cuentas "
             "por lado no son las de la nube")
_ARIA_ERRMUN = (
    f"Gráfico de dispersión: los {ent(ep['n_municipios'])} municipios, dos veces cada uno —en círculos "
    "naranjas el error de área en EPSG:3116 y en cuadrados verdes el de EPSG:9377, en % y en valor absoluto: "
    f"9377 encoge el área de {ent(_ld['n_9377_encoge'])} y agranda la de los demás— frente a la "
    "longitud de su centroide, con dos líneas verticales discontinuas en los meridianos centrales, "
    f"{n(_GE['meridianos']['e3116'], 2)}° el de 3116 y {n(_GE['meridianos']['e9377'], 0)}° el de 9377. Hay dos "
    f"botones. «El continente» deja fuera los {ent(_ar['n'])} municipios del archipiélago, y «Con el "
    "archipiélago» los añade: son los dos puntos sueltos al occidente, que estiran el eje vertical. La lectura "
    "da, en el continente, la mediana y el peor caso de cada sistema y, con el archipiélago, el error de "
    "cada sistema en sus dos municipios.")
# La nota y el bloque van fuera del f-string: llevan barras invertidas (KaTeX, la regex de R).
_M4_CODIGO = nota_datos(
    f"Este bloque lee la capa municipal del capítulo, {enlace_datos('municipios')}: los "
    f"{ent(EX['municipios']['filas'])} municipios en EPSG:{EX['municipios']['crs_epsg']}, con los polígonos "
    f"simplificados para que la descarga pese {tam_archivo(EX['municipios'])} y no "
    f"{n(EX['simplificacion']['completo_mb'], 1)}&nbsp;MB: conserva el "
    f"{n(EX['simplificacion']['pct_vertices'], 1)} % de los vértices. La razón mínima que imprime coincide "
    f"a la sexta cifra con la del polígono completo; en la séptima, la del extracto, "
    f"{n(_cx['razon_min_9377'], 7)}, queda un poco por debajo de \\(k_0^2\\), porque simplificar alarga "
    "los lados, y un lado recto en el plano y uno geodésico sobre el elipsoide ya no encierran la misma "
    f"superficie. {FRASE_TERCEROS} los límites municipales son {ATRIB_DANE}.", varios=False) + tabs('Comparar sistemas sobre el mismo dato',
      '''library(sf)
sf_use_s2(FALSE)    # st_area sobre lon/lat: elipsoide (lwgeom), no la esfera de s2
mun &lt;- st_transform(st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE), 4326)
verdad &lt;- as.numeric(st_area(mun))
razon9377 &lt;- as.numeric(st_area(st_transform(mun, 9377))) / verdad
round(min(razon9377), 6)
#&gt; [1] ''' + n(_cx['razon_min_9377'], 6) + '''
# el factor de escala k0, leido del registro y no escrito a mano
k0 &lt;- as.numeric(sub(".*\\\\+k=([0-9.]+) .*", "\\\\1", st_crs(9377)$proj4string))
round(k0^2, 6)
#&gt; [1] ''' + n(_k0['e9377_al_cuadrado'], 6),
      '''import geopandas as gpd
import numpy as np
import pyproj
g = pyproj.Geod(ellps="WGS84")
mun = gpd.read_file("entrega/datos/cap2_municipios.gpkg").to_crs(4326)
verdad = np.array([abs(g.geometry_area_perimeter(x)[0]) for x in mun.geometry])
razon = mun.to_crs(9377).area.values / verdad
# el factor de escala k0, leido del registro
k0 = [p.value for p in pyproj.CRS(9377).coordinate_operation.params
      if p.name.startswith("Scale factor")][0]
print(round(razon.min(), 6), round(k0 ** 2, 6))
#&gt; ''' + n(_cx['razon_min_9377'], 6) + ' ' + n(_k0['e9377_al_cuadrado'], 6))
MOD4 = cabecera(
    4, "EPSG en la práctica: 4326, 3857, 3116 y 9377", "Picking a CRS for Colombia",
    "Comparar EPSG:3116 y EPSG:9377 con una cifra y no con una costumbre, y fijar el sistema en que trabaja el curso."
) + f"""
      <p><span data-afirma="c2-m4-01">El registro EPSG es un catálogo de sistemas de referencia,
      cada uno con un número <cite class="cita" data-ref="pebesma2023spatial" data-loc="§2.4; §7.7"></cite></span>.
      En el trabajo diario aparecen siempre los mismos cuatro, y conviene tener claro qué es cada
      uno antes de teclearlo. <span data-afirma="c2-m4-02"><strong>EPSG:4326</strong> no es una
      proyección: es el sistema geográfico WGS84, en grados de latitud y longitud.
      <strong>EPSG:3857</strong> es el Web&nbsp;Mercator, que el registro destina a los mapas
      web <cite class="cita" data-ref="iogp-epsg-dataset"></cite></span>. Y para Colombia este capítulo compara dos
      proyectados: <strong>EPSG:3116</strong>, que el registro llama «{_z3['nombre']}», y
      <strong>EPSG:9377</strong>, «{ep['nacional_9377']['nombre']}».</p>

      <p>No son dos sistemas nacionales entre los que elegir, y conviene saberlo antes de
      compararlos. <span data-afirma="c2-m4-03">EPSG:3116 es <strong>una zona</strong>, la de
      Bogotá; EPSG:9377 es el origen único, que el IGAC fijó para todo el país
      <cite class="cita" data-ref="iogp-epsg-dataset"></cite>
      <cite class="cita" data-ref="igac2020resolucion471" data-loc="tabla 1"></cite></span>. La
      zona de Bogotá es una de las cinco
      —EPSG:{_zm['codigo'][0]} a EPSG:{_zm['codigo'][-1]}— en que el sistema anterior repartía
      el país, y su área de uso es una franja de {n(_z3['franja']['ancho_grados'], 2)}° de longitud, de
      {n(_z3['franja']['lon'][0], 2)} a {n(_z3['franja']['lon'][1], 2)}. Dentro de ella caen
      {firma(ent(_z3['municipios']['n_dentro']))} de los {ent(ep['n_municipios'])} municipios, contados por
      su centroide; los otros {ent(_z3['municipios']['n_fuera'])} quedan fuera de ella. El área de uso
      de EPSG:9377, en cambio, es Colombia entera, islas incluidas.
      Lo que sigue mide, entonces, qué pasa al usar la zona de Bogotá sobre todo el país, que
      es lo que hace quien la toma por «el CRS de Colombia».</p>

      <p>Los dos colombianos son <strong>transversas de Mercator</strong>: <span
      data-afirma="c2-m4-04">el Mercator del módulo 3 girado 90°, de modo que el papel del ecuador
      lo hace un meridiano, el <em>meridiano central</em>
      <cite class="cita" data-ref="snyder1987map" data-loc="p. 48"></cite></span>. Son conformes, como él, y se diferencian en dos cosas: dónde
      ponen el meridiano central y qué <strong>factor de escala</strong> \\(k_0\\) usan, que es
      la escala lineal \\(k\\) del módulo 3 justo sobre ese meridiano. <span
      data-afirma="c2-m4-05">3116 lo pone en el meridiano de la zona Bogotá (<em>Colombia Bogota
      zone</em>), el {n(-_GE['meridianos']['e3116'], 2)}° oeste, y usa \\(k_0 = {n(_k0['e3116'], 0)}\\); 9377 lo pone en el
      meridiano {n(-_GE['meridianos']['e9377'], 0)} oeste y usa \\(k_0 = {n(_k0['e9377'], 4).replace('.', '{.}')}\\). Meridiano y
      \\(k_0\\) están en el registro, en la ficha de la conversión de cada sistema: la
      {ep['conversion']['e3116']['codigo']} («{ep['conversion']['e3116']['nombre']}») para 3116, y la
      {ep['conversion']['e9377']['codigo']} («{ep['conversion']['e9377']['nombre']}») para 9377
      <cite class="cita" data-ref="iogp-epsg-dataset"></cite></span>. <span
      data-afirma="c2-m4-06">Un \\(k_0\\) menor que uno encoge un poco el centro para que el
      exceso de los lados tarde más en aparecer: reparte el error de la transversa de Mercator
      sobre una franja más ancha <cite class="cita" data-ref="snyder1987map" data-loc="p. 58"></cite></span>.
      La cuestión es cuánto, y eso se mide.</p>

      <div class="insight-box">
        <h3>Una cota que sale exacta, y sirve de control</h3>
        <p>Dos cifras parecidas conviene no confundirlas. La <em>escala de área</em> \\(s\\) del
        módulo 3 es de un punto. La <strong>razón de área</strong> de un municipio es de una
        superficie: su área en el plano dividida por su área geodésica, la del elipsoide; es la
        media de la escala de área sobre el municipio, y razón − 1 es lo que este módulo llama
        su <em>error de área</em>. Una transversa de Mercator es conforme, así que su escala de
        área es el cuadrado de la lineal, \\(s = k^2\\), y la lineal alcanza su mínimo en el
        meridiano central, donde vale \\(k_0\\). Por tanto <strong>la razón exacta de una
        región no puede bajar de \\(k_0^2\\)</strong>, y como el meridiano central cruza el país,
        la mínima tiene que quedar pegada a esa cota. Medida sobre los {ent(ep['n_municipios'])}
        municipios: la mínima de 9377 es {firma(n(_f[9377]['razon_min'], 6))} y
        \\(k_0^2 = {n(_k0['e9377_al_cuadrado'], 6)}\\); la de 3116 es
        {firma(n(_f[3116]['razon_min'], 6))}, y su \\(k_0\\) es {n(_k0['e3116'], 0)}. Cuadran a la
        sexta cifra. Es un control y no un adorno: con una referencia de área equivocada, la
        mínima se separaría de \\(k_0^2\\).</p>
        <p>Lo que se mide no es la región exacta sino un polígono de lados rectos, y en la
        séptima cifra eso se nota. Con los polígonos completos la mínima de 9377 es
        {n(_cc['razon_min_9377'], 7)}, apenas por encima de \\(k_0^2\\); con el extracto
        simplificado que se descarga, {n(_cx['razon_min_9377'], 7)}, apenas por debajo. La nota
        del bloque de código, más abajo, explica por qué: un lado recto en el plano y uno
        geodésico sobre el elipsoide no encierran la misma superficie.</p>
      </div>

      <p>El mapa siguiente muestra Colombia bajo tres sistemas, otra vez con sus indicatrices;
      el segundo colorea los departamentos por el error de área que comete 3116. Lo que hay que
      mirar es el contraste entre el centro del país y los extremos oriental y occidental.</p>

{mapa_html('cap2-proyecciones-co', controles=True)}
{mapa_html('cap2-error-3116')}
      <p>El patrón es el que la teoría anuncia: el error de una transversa de Mercator crece
      al alejarse de su meridiano central, y crece rápido, con el cuadrado de la distancia. El
      panel siguiente lo deduce, mide cuánto se equivoca la aproximación y sitúa las dos líneas
      en que 9377 no comete error.</p>

      <div class="derivacion">
        <button type="button" class="derivacion-boton" aria-expanded="false" aria-controls="der-transversa">
          <i class="fas fa-square-root-variable" aria-hidden="true"></i>
          <span class="derivacion-texto">Ver por qué el error crece con el cuadrado de la distancia, y dónde se anula en 9377</span>
          <i class="fas fa-chevron-down" aria-hidden="true"></i>
        </button>
        <div class="derivacion-panel" id="der-transversa" hidden>
          <ol class="derivacion-pasos">
            <li>
              <p>Sobre la esfera, el Mercator del módulo 3 tiene escala lineal \\(1/\\cos\\varphi\\), que
                crece con la distancia al ecuador. La transversa gira la esfera para que el meridiano
                central haga de ecuador, y la latitud \\(\\varphi\\) se cambia por la distancia angular
                \\(\\theta\\) de cada punto a ese meridiano. Con \\(\\Delta\\lambda\\) la diferencia de
                longitud con el meridiano central y \\(k_0\\) el factor de escala del CRS:</p>
              $$k = \\frac{{k_0}}{{\\cos\\theta}}, \\qquad \\sin\\theta = \\cos\\varphi\\,\\sin\\Delta\\lambda$$
            </li>
            <li>
              <p>Es conforme, así que la escala de área es el cuadrado de la lineal. Como
                \\(1/\\cos^2\\theta = 1 + \\tan^2\\theta\\), y \\(\\tan\\theta \\approx \\theta\\) para ángulos
                pequeños medidos en radianes:</p>
              $$s = k^2 = \\frac{{k_0^2}}{{\\cos^2\\theta}} \\approx k_0^2\\,(1 + \\theta^2)$$
              <p>Con \\(k_0 = 1\\) el error de área es \\(s - 1 \\approx \\theta^2\\): crece con el
                <strong>cuadrado</strong> de la distancia al meridiano. El doble de lejos, cuatro veces más
                error; eso es «crece rápido».</p>
            </li>
            <li>
              <p>La aproximación se mide antes de usarla. Para 3116, a la latitud de
                {n(_tm['lat'], 2)}° —la mediana de los municipios continentales— y con el radio medio
                local del elipsoide allí, {ent(_tm['radio_km'])} km, para pasar de θ a kilómetros:</p>
              <div class="tabla-caja">
                <table style="position:relative; overflow:visible; width:100%;">
                  <caption>Error de área de EPSG:3116, en %, a 1°, 2° y 3° de longitud de su meridiano
                    central: la serie, la fórmula exacta de la esfera y lo que PROJ calcula sobre el
                    elipsoide.</caption>
                  <thead><tr><th scope="col" style="{FIJA}">Δλ</th>{''.join(f'<th scope="col">{ent(x)}°</th>' for x in _tm['e3116']['dlon_grados'])}</tr></thead>
                  <tbody>
                    <tr><th scope="row" style="{FIJA}">θ</th>{''.join(f'<td>{n(x, 3)}°</td>' for x in _tm['e3116']['theta_grados'])}</tr>
                    <tr><th scope="row" style="{FIJA}">Distancia</th>{''.join(f'<td>{ent(x)} km</td>' for x in _tm['e3116']['x_km'])}</tr>
                    <tr><th scope="row" style="{FIJA}">Serie \\(\\theta^2\\)</th>{''.join(f'<td>{n(x, 4)}</td>' for x in _tm['e3116']['err_aprox_pct'])}</tr>
                    <tr><th scope="row" style="{FIJA}">Esfera \\(\\tan^2\\theta\\)</th>{''.join(f'<td>{n(x, 4)}</td>' for x in _tm['e3116']['err_esfera_pct'])}</tr>
                    <tr><th scope="row" style="{FIJA}">PROJ, elipsoide</th>{''.join(f'<td>{n(x, 4)}</td>' for x in _tm['e3116']['err_proj_pct'])}</tr>
                  </tbody>
                </table>
              </div>
              <p>La serie se separa de PROJ, como mucho, en
                {n(max(abs(x) for x in _tm['e3116']['dif_aprox_proj_pp']), 4)} puntos porcentuales: sobra
                para situar las líneas de error nulo.</p>
            </li>
            <li>
              <p>9377 tiene \\(k_0 = {n(_k0['e9377'], 4)}\\), y sobre su meridiano la escala de área es
                \\(k_0^2 = {n(_k0['e9377_al_cuadrado'], 6)}\\): un error de
                {n_signo(_tm['e9377']['err_meridiano_pct'], 4)} %, el centro encoge. La escala sube con θ y
                vale 1 donde \\(k_0^2(1+\\theta^2) = 1\\):</p>
              $$\\theta = \\sqrt{{1/k_0^2 - 1}} = {n(_tm['e9377']['linea_theta_grados'], 3)}^\\circ$$
              <p>unos {ent(_tm['e9377']['linea_x_km'])} km a cada lado del meridiano, que a
                {n(_tm['lat'], 2)}° de latitud son {n(_tm['e9377']['linea_dlon_aprox_grados'], 2)}° de
                longitud.</p>
            </li>
          </ol>
          <p class="derivacion-resultado">Medida con PROJ a esa latitud, la línea de escala 1 de 9377 está a
            {n(_tm['e9377']['linea_dlon_medida_grados'][0], 2)}° de su meridiano, a cada lado: la serie la
            sitúa con {n(max(_tm['e9377']['dif_grados']), 3)}° de error. <span data-afirma="c2-m4-07">Entre
            las dos líneas 9377 encoge y fuera agranda, como la UTM con su \\(k_0\\) menor que uno
            <cite class="cita" data-ref="snyder1987map" data-loc="p. 58"></cite></span>; y como el error crece con θ², empezar en
            {n_signo(_tm['e9377']['err_meridiano_pct'], 4)} % retrasa el punto en que se hace grande.
            Eso es <em>repartir</em> el error.</p>
        </div>
      </div>

      <p>Repartiendo ahora los municipios por su distancia al meridiano de 3116, y separando los
      que quedan al este de los que quedan al oeste, se ve dónde gana cada sistema.</p>

      <div class="tabla-caja">
        <table>
          <caption>Municipios en los que EPSG:9377 mide el área mejor que EPSG:3116, por distancia
            del centroide municipal al meridiano central de EPSG:3116 y por lado.</caption>
          <thead><tr><th scope="col">Distancia</th><th scope="col">Al este</th>
            <th scope="col">Al oeste</th></tr></thead>
          <tbody>
{''.join(f'            <tr><th scope="row">{b}</th><td>{ent(ge)} de {ent(ne)}</td><td>{ent(go)} de {ent(no)}</td></tr>' + chr(10) for b, ne, ge, no, go in zip(_ld['banda'], _ld['este']['n'], _ld['este']['gana_9377'], _ld['oeste']['n'], _ld['oeste']['gana_9377']))}          </tbody>
        </table>
      </div>

      <p>La misma comparación sin bandas, municipio a municipio: cada uno aparece dos veces, con
      su error en 3116 y en 9377, frente a la longitud de su centroide, y las dos líneas
      verticales son los dos meridianos centrales.</p>

{sim('error-municipios', 'El error de área de cada municipio, en los dos sistemas',
     'Error de área frente al área geodésica, en % y en valor absoluto, de los ' + ent(ep['n_municipios']) + ' municipios.',
     aria=_ARIA_ERRMUN)}
      <p>No hay una distancia a partir de la cual convenga 9377: <strong>quien gana depende del
      lado, no de la distancia</strong>. Más allá de {ent(_ld['desde_grados'])}° del meridiano de 3116,
      9377 gana en los {firma(ent(_ld['lejos']['este_n']), ' municipios del este')} y 3116 en los
      {firma(ent(_ld['lejos']['oeste_n']), ' del oeste')}. Más cerca, gana 3116 —con \\(k_0 = {n(_k0['e3116'], 0)}\\), su
      error de área vale cero sobre su meridiano—: en los {ent(_ld['cerca']['este_n'])} del este y en los
      {ent(_ld['cerca']['oeste_primera_n'])} del oeste a menos de un grado, salvo
      {ent(_ld['cerca']['oeste_primera_gana_9377'])}. La excepción es la franja
      occidental de {_ld['franja_oeste']['banda']}, donde 9377 gana en
      {firma(ent(_ld['franja_oeste']['gana_9377']) + ' de ' + ent(_ld['franja_oeste']['n']))}: por ella pasa
      la línea en que la escala de área de 9377 vale exactamente 1, a
      {n_signo(_ld['escala1_9377']['lon'][0], 2)}° de longitud. Su \\(k_0\\) menor que uno encoge el centro, la
      escala sube al alejarse del meridiano y vale 1 a unos {n(_ld['escala1_9377']['dist_9377_grados'][0], 1)}°
      de él, a cada lado; al este esa línea cae en {n_signo(_ld['escala1_9377']['lon'][1], 2)}°, donde 9377 ya gana
      de todos modos. Mezclando los dos lados en una sola cifra por banda parecería que hay un cruce a cierta
      distancia; no lo hay. Con eso el módulo podría cerrarse con una regla por lados.
      <strong>El dato no deja.</strong></p>

      <div class="warning-box">
        <h3>El archipiélago da la vuelta a la recomendación</h3>
        <p>Sobre los {ent(_co['n'])} municipios <em>continentales</em>, 9377 gana el peor caso
        con holgura: {firma(n(_co['max_9377_pct']) + ' %')} frente a
        {firma(n(_co['max_3116_pct']) + ' %')} de 3116 — el peor es
        {_co['peor_municipio']} ({_co['peor_dpto']}). Pero pierde la mediana:
        {firma(n(_co['med_3116_pct']) + ' %')} de 3116 contra
        {firma(n(_co['med_9377_pct']) + ' %')} de 9377, porque el factor de escala se paga en
        todas partes. Y con {' y '.join(_ar['municipios'])} dentro, el peor caso nacional lo
        gana 3116 ({n(_ar['max_3116_pct'])} % contra {n(_ar['max_9377_pct'])} %). No es que
        3116 sirva allí: el archipiélago está a {firma(ent(_ar['dist_continente_min_km']), ' km')}
        del continente, fuera del área de uso de 3116 y de las otras cuatro zonas, y los dos
        sistemas se equivocan en él más que en ningún municipio continental. Sencillamente le
        queda más cerca el meridiano de 3116 que el de 9377. <strong>Dos municipios de
        {ent(ep['n_municipios'])} cambian la respuesta</strong>, y cualquiera de los dos
        bastaría él solo.</p>
      </div>

      <p>La lección no es «usa 9377» ni «usa 3116». Es que la pregunta «¿qué CRS uso?» no
      tiene respuesta sin decir <em>para qué</em>, <em>sobre qué extensión</em> y <em>con qué
      criterio</em> —peor caso o caso típico—, y que cambiar cualquiera de las tres cosas puede
      invertir la recomendación. El ejercicio 1 del módulo 12 hace el recorrido con otro objeto, el
      departamento, y con una tercera opción que mueve otra vez la respuesta.</p>

      <div class="definition">
        <h3>El sistema de trabajo del curso: EPSG:9377</h3>
        <p>Para este curso la decisión está tomada, y se toma por la <em>extensión</em>: desde
        aquí se trabaja en <strong>EPSG:9377</strong>. El curso usa capas del país entero y
        capas de Bogotá, y un solo sistema para todas: 9377 es el único de los dos cuya área
        de uso cubre unas y otras; 3116 deja fuera de su
        franja a {ent(_z3['municipios']['n_fuera'])} municipios. Sobre el área total de Colombia, que es la
        cifra que un informe nacional publica, 9377 se queda a
        {firma(n(abs(_pt['err_9377_pct'])) + ' %')} del elipsoide y 3116 a
        {firma(n(abs(_pt['err_3116_pct'])) + ' %')}. Dentro de su franja la zona de Bogotá mide
        mejor —error mediano de {n(_z3['dentro']['med_3116_pct'])} % frente a
        {n(_z3['dentro']['med_9377_pct'])} %—, y quien trabaje solo allí puede preferirla con
        razón. Lo que no se puede es mezclarlas: una capa en 3116 y otra en 9377 no coinciden
        hasta que una de las dos se reproyecta, que es el tema del módulo siguiente. Cuando un
        capítulo posterior diga «el CRS de trabajo» sin más, es este.</p>
      </div>

      <p>Y una nota sobre 3857, que aparece en la tabla del módulo 3 y aquí: su razón de área
      mediana sobre los municipios es {firma(n(_f[3857]['razon_med'], 5))} y su peor caso
      llega a {firma(n(_f[3857]['razon_max'], 5))}. Hay
      {firma(ent(_f[3857]['n_sobre_1pct']))} municipios que se pasan del 1&nbsp;% de error con
      él, frente a {ent(_f[9377]['n_sobre_1pct'])} con 9377. Web&nbsp;Mercator sirve para
      pintar teselas, no para medir.</p>

{_M4_CODIGO}
      <p>Elegido el sistema, queda ponérselo a los datos. Y ahí está una confusión frecuente,
      la de reetiquetar en lugar de reproyectar: el módulo 5.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 5 · st_transform vs. st_set_crs
# =====================================================================
_si = et["silencioso"]
_av = et["avisos"]
# LO QUE EL MÓDULO DICE QUE sf AVISA Y NO AVISA, contra lo que R capturó (R1 del capítulo 2, D6).
if not (_av["set_crs_avisa"] is True and _av["set_crs_sin_crs_avisa"] is False and _av["area_s2_error"]
        and _av["area_sin_s2"] == "NaN" and _si["operacion_nula"] is True
        and _av["area_avisa_con_s2"] is True and _av["area_avisa_sin_s2"] is True and _av["area_aviso_caja"]):
    sys.exit("PARADO: módulo 5 · el aviso de st_set_crs, el error de st_area con s2, el NaN sin s2 o la "
             "transformación nula de 4686 a 4326 ya no son los que la prosa cuenta")
_st = et["sitio"]
if not (_st["set_crs_mismas_cifras"] == _st["transform_siguen"] == et["n_vertices"]
        and _st["transform_mismas_cifras"] == _st["set_crs_siguen"] == 0):
    sys.exit("PARADO: módulo 5 · «reetiquetar conserva las cifras y pierde el sitio; reproyectar, al revés» "
             "ya no vale vértice a vértice")
_ARIA_ETIQUETAR = (
    f"Gráfico de barras agrupadas: los {ent(et['n_vertices'])} vértices de la capa, con dos preguntas. "
    "¿Conservan sus cifras? ¿Siguen en su sitio del terreno, a menos de "
    f"{n(_st['umbral_m'], 3)} m? Las barras de st_set_crs, que reetiqueta, van en naranja y con su nombre encima: conserva las "
    "cifras de todos y no deja ninguno en su sitio, porque esas cifras no son una longitud ni una latitud "
    "posibles. Las de st_transform, que reproyecta, van en verde oscuro y con su nombre encima: cambia las cifras de todos y los deja a todos en "
    "su sitio, porque al deshacerla cada vértice vuelve a su coordenada. El eje va de cero al total. La lectura "
    f"da los vértices de la capa, las dos respuestas de cada operación y la «longitud» de "
    f"{ent(et['lon_absurda'])}° que sale de reetiquetar.")
MOD5 = cabecera(
    5, "Reproyectar no es reetiquetar", "st_transform vs st_set_crs",
    "Separar dos operaciones que se confunden a menudo, y medir qué hace cada una."
) + f"""
      <p>Hay dos operaciones distintas que se parecen mucho al escribirlas y no se parecen en
      nada al ejecutarlas. <code>st_transform()</code> <strong>reproyecta</strong>: recalcula
      todas las coordenadas para expresarlas en otro sistema.
      <code>st_set_crs()</code> <strong>reetiqueta</strong>: deja las coordenadas exactamente
      donde están y cambia la etiqueta que dice en qué sistema se supone que están. La primera
      cambia los números y conserva el sitio; la segunda conserva los números y cambia el
      sitio.</p>

      <p>La confusión es frecuente, y la razón es fácil de ver: las dos líneas se leen igual
      de bien y solo una de ellas es la que hacía falta. Aquí se mide sobre las {ent(et['n_localidades'])} localidades de Bogotá, que vienen en
      {et['crs_original']}.</p>

      <div class="tabla-caja">
        <table>
          <caption>Qué le hace cada operación a las <em>cifras</em> de los
            {ent(et['n_vertices'])} vértices de la capa. El mayor cambio compara un número en
            metros con otro en grados: es un cambio de cifra, no una distancia sobre el
            terreno.</caption>
          <thead><tr><th scope="col"></th><th scope="col">Vértices con otras cifras</th>
            <th scope="col">Mayor cambio en una cifra</th></tr></thead>
          <tbody>
            <tr><th scope="row"><code>st_set_crs(x, 4326)</code></th><td>0</td>
              <td>{n(et['set_crs_max_delta'], 5)}</td></tr>
            <tr><th scope="row"><code>st_transform(x, 4326)</code></th>
              <td>{ent(et['transform_n_movidas'])}</td>
              <td>{ent(et['transform_max_delta'])}</td></tr>
          </tbody>
        </table>
      </div>

      <p>Cero contra {ent(et['transform_n_movidas'])}: no es una diferencia de grado. Y el
      resultado de reetiquetar no es un error, es un objeto perfectamente válido que dice
      estar en grados y contiene metros. <code>sf</code> lo dice una vez, en el momento de
      reetiquetar, con un aviso —«{_html.escape(_av['set_crs_aviso'])}»— que no detiene nada y que en un
      guion largo se pierde entre otros o se calla con <code>suppressWarnings()</code>.
      GeoPandas exige escribir <code>allow_override=True</code> para hacerlo y, puesto, no dice
      nada. Pasado ese momento el objeto es uno más: su caja envolvente llega a una «longitud»
      de {firma(ent(et['lon_absurda']), ' grados')}. Ese número absurdo lo delata ante quien
      mire la caja, y <code>sf</code> la mira cuando se le pide medir.</p>

{sim('etiquetar', 'Las dos operaciones, sobre la misma capa',
     'La capa original está en ' + et['crs_original'] + '.', mandos=False, aria=_ARIA_ETIQUETAR)}
      <p>Medir el objeto reetiquetado da la segunda pista, y es la buena. Bien reproyectada,
      la suma de las localidades da {firma(n(et['area_bien_km2'], 3), ' km²')}, que es el área
      de Bogotá. Sobre el objeto reetiquetado, <code>st_area</code> avisa primero
      —«{_html.escape(_av['area_aviso_caja'])}»: esas cifras no caben en una longitud y una
      latitud— y después se detiene si s2 está encendido
      («{_html.escape(_av['area_s2_error'])}», un mensaje sobre aristas que se cruzan que no
      nombra el sistema de referencia) o devuelve <code>{_av['area_sin_s2']}</code> si está
      apagado. El aviso dice lo que pasó a quien sepa leerlo; el error y el
      <code>{_av['area_sin_s2']}</code>, no. Y es otro aviso: con s2 apagado no detiene nada, y
      el guion sigue adelante con un <code>{_av['area_sin_s2']}</code> en la mano.</p>

      <div class="insight-box">
        <h3>No toda etiqueta equivocada hace daño, y saber cuál sí es el trabajo</h3>
        <p>Reetiquetar un dato de MAGNA-SIRGAS geográfico (EPSG:{_si['desde']}) como
        WGS84 (EPSG:{_si['hasta']}) desplaza {firma(n(_si['desplazamiento_m'], 2), ' m')}. Ese
        cero no es una medida: la transformación que PROJ tiene entre los dos,
        «{_si['operacion']}», es la operación nula, porque el registro los da por coincidentes
        dentro de una exactitud declarada de {n(_si['exactitud_m'], 0)}&nbsp;m. Para un mapa de ciudad es inocuo; para un
        levantamiento topográfico, un metro no lo es. Reetiquetar el datum viejo,
        EPSG:{_si['contraste_desde']}, desplaza
        {firma(n(_si['contraste_desplazamiento_m'], 2), ' m')}. La misma clase de error, y dos
        consecuencias que no se parecen. Por eso «nunca uses <code>st_set_crs</code>» es un
        consejo malo. <span data-afirma="c2-m5-01">Hay archivos que llegan sin la información de
        su sistema de referencia, y entonces hay que averiguarlo y declararlo
        <cite class="cita" data-ref="mas2018analisis" data-loc="pp. 49–50"></cite></span>:
        <code>st_set_crs</code> es exactamente la herramienta correcta cuando el
        dato viene <em>sin</em> CRS declarado y se sabe cuál es —y entonces no hay aviso, porque
        no hay nada que reemplazar—. Lo que no se puede es usarla para cambiar de sistema.</p>
      </div>

{nota_datos(
    f"Este bloque lee las localidades de Bogotá, {enlace_datos('localidades')}, el mismo archivo del "
    f"Taller 2. {FRASE_TERCEROS} {ATRIB_SDP}.", varios=False)}
{tabs('Las dos operaciones, lado a lado',
      '''library(sf)
loc &lt;- st_read("entrega/datos/taller2_localidades.gpkg", quiet = TRUE)
bien &lt;- st_transform(loc, 4326)      # RECALCULA
mal  &lt;- st_set_crs(loc, 4326)        # solo cambia la etiqueta, y avisa:
# Warning: ''' + _html.escape(_av['set_crs_aviso']) + '''
max(abs(st_coordinates(mal)[, 1:2] - st_coordinates(loc)[, 1:2]))
#&gt; [1] 0

sprintf("%.1f", as.numeric(st_bbox(mal))[1])
#&gt; [1] "''' + n(et['bbox_mal'][0], 1) + '''"''',
      '''import geopandas as gpd
loc = gpd.read_file("entrega/datos/taller2_localidades.gpkg")
mal = loc.set_crs(4326, allow_override=True)   # solo la etiqueta
print((mal.geometry == loc.geometry).all())
#&gt; True
print(round(mal.total_bounds[0], 1))
#&gt; ''' + n(et['bbox_mal'][0], 1))}
      <p>Puesto el sistema y puesto bien, llega el momento de medir de verdad. Y ahí aparece
      una discrepancia que no es un error de nadie: dos funciones que se llaman igual dan
      números distintos, y las dos tienen razón. Es el módulo 6.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 6 · Medir sobre la Tierra
# =====================================================================
_mc, _mm, _mdi = md["colombia"], md["municipios"], md["distancias"]
_el_b, _el_o = md["esfera_local"]["bogota"], md["esfera_local"]["oslo"]
_ex = _mdi["esfera_exceso"]
# LO QUE EL MÓDULO DICE DE LA ESFERA, contra el dato (R1 del capítulo 2). Decía que una distancia
# «promedia» el achatamiento y un área lo «acumula», y que en las distancias el efecto es «mucho menor».
if not (_el_b["ns_pct"] > 0 > _el_b["eo_pct"] and _el_o["ns_pct"] < 0 and _el_o["eo_pct"] < 0
        and _el_b["area_pct"] > 0 and _ex["pct_med"] > 0 and _ex["pct_pares_mas_larga"] > 50
        and _ex["pct_rango"][0] < 0 < _ex["pct_rango"][1]
        and _mm["equivalente_a_municipios"] < _mm["n_menores_que_la_diferencia"] < _mm["n"]
        and _mm["razon_min"] > 1):
    sys.exit("PARADO: módulo 6 · el signo de los errores de la esfera en Bogotá y en Oslo, o las dos cuentas "
             "de municipios, ya no son los que la prosa cuenta")
_GM = G["medir_municipios"]
if not (len(_GM["lat"]) == _mm["n"] and min(_GM["exceso_pct"]) > 0 and _mc["dif_9377_km2"] > 0
        and _mc["dif_esfera_km2"] > _mc["dif_9377_km2"]):
    sys.exit("PARADO: módulo 6 · la vista de municipios ya no es la de los municipios, alguno no queda por encima "
             "de cero, o la proyectada ya no se pasa menos que la esfera")
_ARIA_MEDIR = (
    "Gráfico con dos botones. «El país»: dos barras horizontales desde cero con lo que el área de Colombia "
    f"medida sobre la esfera de s2, en naranja, y proyectada en EPSG:9377, en verde, se pasa del área sobre "
    f"el elipsoide: {ent(_mc['dif_esfera_km2'])} y {ent(_mc['dif_9377_km2'])} km². «Los {ent(_mm['n'])} "
    "municipios»: un punto por municipio, con el porcentaje de área de más que le da la esfera frente a la "
    "latitud de su centroide, con el eje vertical desde cero; todos quedan por encima. La lectura da, en el "
    "país, el área sobre el elipsoide y las dos diferencias, y cuántos municipios pequeños caben en la de la "
    "esfera; en los municipios, la razón esfera/elipsoide mínima, mediana y máxima.")
MOD6 = cabecera(
    6, "Medir sobre la Tierra", "s2, GEOS and the ellipsoid",
    "Saber sobre qué superficie mide cada función, y cuánto separa a unas de otras."
) + f"""
      <p>Cuando se le pide a <code>sf</code> el área de un polígono en longitud y latitud, la
      respuesta depende de un interruptor global que casi nadie toca:
      <code>sf_use_s2()</code>. Con él encendido —que es lo de fábrica— manda <span
      data-afirma="c2-m6-01">la biblioteca <strong>s2</strong> de Google, que hace geometría
      <em>sobre una esfera</em> <cite class="cita" data-ref="dunnington2016s2"></cite>
      <cite class="cita" data-ref="pebesma2023spatial" data-loc="§7.3"></cite></span>. Con él
      apagado, el cálculo geodésico lo hace <strong>lwgeom</strong> <em>sobre el
      elipsoide</em>: es el paquete que el recuadro del módulo 1 manda instalar, porque
      <code>sf</code> lo llama para esto y no lo trae consigo. Las dos son correctas; miden
      cosas distintas. Y sobre coordenadas proyectadas, en metros, no interviene ninguna de
      las dos: el área es la del plano, la que el CRS dibuja.</p>

      <p>La diferencia entre una esfera y el elipsoide sonaba pequeña en el módulo 1 —medio
      kilómetro sobre nueve mil—, y ese caso engaña. La esfera de <code>s2</code> no se
      equivoca igual en todas las direcciones ni a todas las latitudes. A la de Bogotá alarga
      las distancias de norte a sur un {firma(n(_el_b['ns_pct'], 3) + ' %')} y acorta las de
      este a oeste un {firma(n(abs(_el_b['eo_pct']), 3) + ' %')}; a la de Oslo acorta las dos
      ({n(abs(_el_o['ns_pct']), 3)} % y {n(abs(_el_o['eo_pct']), 3)} %). La ruta
      Bogotá–Oslo pasa de un régimen al otro y sus errores se compensan casi del todo.
      Dentro de Colombia un área no tiene esa salida: el factor por el que la esfera la multiplica es el producto
      de los dos lineales, y en Bogotá eso es un {firma(n(_el_b['area_pct'], 3) + ' %')} de
      más, con el mismo signo en todos los municipios del país. Sobre Colombia entera, la
      cifra es esta.</p>

      <div class="warning-box">
        <h3>La misma Colombia, dos superficies</h3>
        <p>Sobre el elipsoide, {firma(ent(_mc['area_elipsoide_km2']), ' km²')}. Sobre la
        esfera de <code>s2</code>, {firma(ent(_mc['area_esfera_km2']), ' km²')}. La esfera la
        infla en {firma(ent(_mc['dif_esfera_km2']), ' km²')}, un
        {firma(n(_mc['dif_esfera_pct']) + ' %')} — más superficie que la suma de los
        {ent(_mm['equivalente_a_municipios'])} municipios más pequeños del país, y más que
        cada uno de {ent(_mm['n_menores_que_la_diferencia'])} de los {ent(_mm['n'])} por
        separado. Y proyectar a
        EPSG:9377 se queda a {firma(n(abs(_mc['dif_9377_pct'])) + ' %')} del elipsoide: la
        proyección conforme se acerca más a la verdad que la esfera.</p>
      </div>

      <p>Este es el tipo de discrepancia que hay que <em>declarar</em>, no esconder. Un
      capítulo que publicara el área de Colombia sin decir sobre qué superficie la midió
      estaría publicando un número sin unidades. El simulador pone las diferencias del país
      sobre una regla que empieza en cero, y el botón de los municipios enseña el exceso de la
      esfera en cada uno.</p>

{sim('medir', 'La misma geometría, medida de tres formas',
     'Sobre los ' + ent(_mm['n']) + ' municipios; la referencia es el elipsoide '
     + _rg['e4326']['elipsoide'] + ', el de EPSG:4326.', aria=_ARIA_MEDIR)}
      <p>Sobre los municipios uno a uno la razón esfera/elipsoide va de
      {firma(n(_mm['razon_min'], 5))} a {firma(n(_mm['razon_max'], 5))}, con mediana
      {firma(n(_mm['razon_med'], 5))}. Es un sesgo, no un ruido: en las áreas la esfera se
      equivoca siempre en la misma dirección a esta latitud, y por eso no se compensa al
      sumar. En las distancias dentro del país el error es del mismo orden, pero depende del
      rumbo: sobre {ent(_mdi['n_pares'])} pares de estaciones la esfera sale más larga que el
      elipsoide en el {n(_ex['pct_pares_mas_larga'], 1)} % de ellos, con una mediana de
      {firma(n(_ex['pct_med'], 3) + ' %')} de más
      ({n(abs(_mdi['dif_med_m']), 2)}&nbsp;m), y va de {n(_ex['pct_rango'][0], 3)} %
      en los pares más alineados de este a oeste a {n(_ex['pct_rango'][1], 3)} % en
      los alineados de norte a sur. Lo que hay que recordar no es que las áreas sufran y las
      distancias no: es que la esfera tiene un error con dirección, y solo se nota poco donde
      se compensa.</p>

      <div class="insight-box">
        <h3>La regla operativa</h3>
        <p>Para <strong>medir</strong> —áreas, longitudes, buffers, distancias que van a
        entrar en un modelo— se proyecta primero a un CRS métrico adecuado a la extensión del
        trabajo, y se deja escrito en el código. El cálculo geodésico sobre lon/lat queda para
        lo que de verdad es global, donde ninguna proyección plana sirve. Y si un resultado
        va a publicarse, se dice sobre qué superficie se midió: en este capítulo son
        {ent(_mc['dif_esfera_km2'])} km² de diferencia entre callarlo y decirlo.</p>
      </div>

{nota_datos(
    f"Este bloque lee la misma capa municipal simplificada del módulo 4, {enlace_datos('municipios')}. "
    f"Con ella, el área de Colombia sobre el elipsoide sale {n(_cx['area_elipsoide_km2'], 2)}&nbsp;km², "
    f"frente a {n(_cc['area_elipsoide_km2'], 2)} con el polígono completo, y la diferencia entre la esfera y el elipsoide, "
    f"{n(_cx['dif_esfera_km2'], 2)}&nbsp;km² en lugar de {n(_cc['dif_esfera_km2'], 2)}: el bloque imprime las "
    "cifras del extracto y la prosa da las del polígono completo. "
    f"{FRASE_TERCEROS} los límites municipales son {ATRIB_DANE}.", varios=False)}
{tabs('El interruptor que cambia el número',
      '''library(sf)
mun &lt;- st_transform(st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE), 4326)
sf_use_s2(TRUE)                                   # lo de fabrica
col &lt;- st_union(st_geometry(mun))
a_esf &lt;- as.numeric(st_area(col)) / 1e6          # s2: sobre la esfera
sf_use_s2(FALSE)
a_eli &lt;- as.numeric(st_area(col)) / 1e6          # lwgeom: sobre el elipsoide
round(a_esf - a_eli, 2)
#&gt; [1] ''' + str(round(_cx['dif_esfera_km2'], 2)) + '''
round(a_eli / 1000, 3)
#&gt; [1] ''' + str(round(_cx['area_elipsoide_km2'] / 1000, 3)),
      '''import geopandas as gpd
import pyproj
g = pyproj.Geod(ellps="WGS84")
mun = gpd.read_file("entrega/datos/cap2_municipios.gpkg").to_crs(4326)
col = mun.geometry.union_all()
print(f"{abs(g.geometry_area_perimeter(col)[0]) / 1e6:.2f}")
#&gt; ''' + n(_cx['area_elipsoide_union_plana_km2'], 2) + '''
# GeoPandas .area sobre lon/lat da GRADOS CUADRADOS, que no es un area:
# se proyecta antes de pedirla
print(f"{mun.to_crs(9377).area.sum() / 1e6:.2f}")
#&gt; ''' + n(_cx['suma_9377_km2'], 2))}
      <p>Hasta aquí el sistema de referencia. La segunda mitad del capítulo es el otro frente
      por el que un dato espacial se estropea sin avisar: cómo se guarda, cómo se lee y de
      dónde salieron las coordenadas. Antes de seguir, {_en_letra(N_TRAMPAS)} preguntas, una por
      módulo del {CUBRE_TRAMPAS.replace(' a ', ' al ')}, para comprobar que las trampas de esta primera
      mitad han quedado claras.</p>

{quiz_html('cap2-trampas', _en_letra(N_TRAMPAS).capitalize() + ' trampas de CRS',
           'Una por módulo, del ' + CUBRE_TRAMPAS.replace(' a ', ' al ') + '. Sin nota.')}

      <p>Si alguna no ha salido, el número del módulo que la contesta va en la
      retroalimentación. Y ahora sí, los formatos.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 7 · Formatos vectoriales
# =====================================================================
_sh, _pa = fo["shapefile"], fo["pais"]
_bq = _sh["bloque"]
# QUIÉN LES CAMBIA EL NOMBRE A LOS CAMPOS, contra lo que R midió (R1 del capítulo 2, D6). El módulo decía
# «GDAL les quita las vocales»: quien abrevia es sf, y GDAL trunca.
_m7 = []
if not (_sh["aviso_sf"] and _sh["gdal_trunca"] is True and _sh["avisos_gdal"]
        and _sh["nombres_sf"] != _sh["nombres_gdal"] and _sh["n_cortos_cambiados_sf"] > 0
        and _sh["n_cambiados_gdal"] == _sh["n_campos_largos"]):
    _m7.append("sf ya no abrevia avisando (también los cortos) o GDAL ya no trunca solo los largos")
_cod = _sh["codificacion"]
if not (len(set(_cod["ldid"])) == 1 and _cod["n_rotos_sin_ldid"] == _sh["n_con_tilde"]
        and _sh["tildes_sobreviven"] == fo["n_rasgos"]):
    _m7.append("el byte de la página de códigos del .dbf, o lo que se rompe al ignorarlo, ya no es lo que la prosa cuenta")
if not (_sh["tiene_cpg"] is False and _sh["tiene_cpg_gdal"] is False and _sh["tiene_cpg_con_encoding"] is True):
    _m7.append("el .cpg ya no falta por defecto y aparece al pedir la codificación")
if not (_sh["tildes_sobreviven"] == fo["n_rasgos"] and _sh["tipo_fecha_despues"] == "Date"
        and _sh["tipo_logico_despues"] == "integer" and fo["gpkg"]["nombres_intactos"] is True
        and fo["gpkg"]["tipo_logico_despues"] == "logical" and fo["gpkg"]["tipo_fecha_despues"] == "Date"):
    _m7.append("las tildes, la fecha o el lógico ya no sobreviven como la prosa dice")
if not (_bq["tercero"] == _sh["nombres_sf"][_sh["nombres_antes"].index("desercion_escolar_2024")]
        and _bq["tercero_gdal"] == _sh["nombres_gdal"][_sh["nombres_antes"].index("desercion_escolar_2024")]):
    _m7.append("la salida del bloque de código ya no es la del campo que el bloque crea")
if _m7:
    sys.exit("PARADO: módulo 7 · " + "; ".join(_m7))
_TABLA_NOMBRES = "".join(
    '            <tr><th scope="row"><code>' + a + '</code></th><td><code>' + b + '</code></td><td><code>'
    + c + '</code></td></tr>\n'
    for a, b, c in zip(_sh["nombres_antes"], _sh["nombres_sf"], _sh["nombres_gdal"]))
if fo["pais"]["shapefile_en_datos"]:
    sys.exit("PARADO: módulo 7 · la figura dice que el país no está en Shapefile entre los datos, y ahora está")
_ARIA_FORMATOS = (
    "Gráfico de barras: lo que pesa el mismo dato guardado como Shapefile, en marrón; GeoPackage, "
    "en verde, y GeoJSON, en naranja, con el eje desde cero. Los botones cambian el dato: los "
    f"{ent(fo['n_rasgos'])} municipios de la muestra, en KB, o el país entero, en MB, donde el Shapefile se "
    "queda sin barra porque los datos del curso no traen el país en ese formato. La lectura da, en la "
    "muestra, cuántos archivos forman el Shapefile, cuántos nombres de campo cambia sf al escribirlo y "
    "cuántas veces pesa el GeoJSON lo que él; en el país, por qué falta el Shapefile, los megabytes de los "
    "otros dos y su razón.")
MOD7 = cabecera(
    7, "Formatos vectoriales: shapefile, GeoPackage y GeoJSON", "Where the data lives",
    "Medir las limitaciones del shapefile en vez de citarlas, y saber cuándo importan."
) + f"""
      <p><span data-afirma="c2-m7-01">El shapefile es un formato de archivos para datos
      vectoriales, desarrollado por ESRI y ampliamente utilizado
      <cite class="cita" data-ref="mas2018analisis" data-loc="p. 47"></cite></span>.
      Este módulo comprueba sus limitaciones en vez de darlas por sabidas: se escribe una capa real
      —{ent(fo['n_rasgos'])} municipios con {ent(_sh['n_campos'])} campos, entre ellos fechas,
      lógicos y nombres largos— y se vuelve a leer, a ver qué llega.</p>

      <p>Lo primero que se nota es que <span data-afirma="c2-m7-02">un shapefile no es un
      archivo sino varios con el mismo nombre, y no basta con el <code>.shp</code>: la geometría
      necesita a los demás, y el sistema de referencia va en el <code>.prj</code>
      <cite class="cita" data-ref="moraga2019geospatial" data-loc="§2.3"></cite>
      <cite class="cita" data-ref="mas2018analisis" data-loc="p. 47"></cite></span>. Aquí son
      {firma(ent(_sh['n_archivos']))} ({', '.join('<code>' + a.split('.')[-1] + '</code>' for a in _sh['archivos'])}),
      y si uno se pierde por el camino la capa deja de abrirse o pierde su sistema de
      referencia. Entre ellos no hay <code>.cpg</code>, el archivo que dice en qué
      codificación están los textos: ni <code>sf</code> ni GDAL lo escriben si no se les pide
      (<code>layer_options = "ENCODING=UTF-8"</code>); GeoPandas sí lo escribe. Lo que el
      shapefile lleva siempre es un byte en la cabecera del <code>.dbf</code> que hace de
      página de códigos —aquí vale {ent(_cod['ldid'][0])}—, y <code>sf</code> escribe los
      textos en {_cod['texto_en']}, con un solo byte por vocal acentuada. <span
      data-afirma="c2-m7-03">Al releer, GDAL busca la codificación en el <code>.cpg</code> y, si
      no lo hay, se guía por ese byte <cite class="cita" data-ref="gdal-doc-shapefile"></cite></span>,
      y las tildes llegan: los {ent(_sh['tildes_sobreviven'])} nombres de
      municipio vuelven iguales, {ent(_sh['n_con_tilde'])} de ellos con tilde. Si se le pide
      que no lo use, esos {ent(_cod['n_rotos_sin_ldid'])} llegan rotos. Ahí está el riesgo: en
      el programa que no mira ese byte. El <code>.cpg</code> existe para declarar la
      codificación sin dejarla a la interpretación de nadie.</p>

      <p>Lo segundo es lo que les pasa a los nombres de campo, y no es lo mismo según quién
      escriba el archivo.</p>

      <div class="tabla-caja">
        <table>
          <caption>Los {ent(_sh['n_campos'])} nombres de campo de la capa, y cómo vuelven de un
            shapefile escrito con <code>sf::st_write</code> y de uno escrito por GDAL
            (<code>ogr2ogr</code>). {ent(_sh['n_campos_largos'])} pasan de 10 caracteres.</caption>
          <thead><tr><th scope="col">Nombre original</th><th scope="col">Escrito con sf</th>
            <th scope="col">Escrito por GDAL</th></tr></thead>
          <tbody>
{_TABLA_NOMBRES}          </tbody>
        </table>
      </div>

      <p><strong><code>sf</code> no los trunca: los desfigura.</strong> En cuanto un nombre
      pasa de diez caracteres, <code>st_write</code> abrevia <em>todos</em> los nombres de la
      capa con <code>abbreviate()</code>, que quita vocales y, si no basta, consonantes: cambian
      {firma(ent(_sh['n_cambiados_sf']))} de los {ent(_sh['n_campos'])}, también
      {ent(_sh['n_cortos_cambiados_sf'])} que cabían. Lo dice con un aviso
      —«{_html.escape(_sh['aviso_sf'])}»— que no nombra qué campo quedó cómo. GDAL, que es
      quien escribe cuando el archivo sale de GeoPandas, hace otra cosa: <span
      data-afirma="c2-m7-04">corta en el décimo carácter
      <cite class="cita" data-ref="gdal-doc-shapefile"></cite></span>, y solo los
      {ent(_sh['n_cambiados_gdal'])} largos, avisando de cada uno. Dos programas, dos
      nombres distintos para el mismo campo. Un guion que espere una columna llamada
      <code>{_sh['ejemplos_antes'][0]}</code> no falla con un mensaje claro: falla con un
      «columna no encontrada» sobre un nombre que nadie escribió nunca.</p>

      <p>De los tipos, la fecha sobrevive y el lógico no: vuelve como
      <code>{_sh['tipo_logico_despues']}</code>. El GeoPackage, en cambio, devuelve los nombres
      intactos y los tipos donde estaban, y pesa
      {firma(n(fo['gpkg']['razon_sobre_shp'], 3), '×')} lo que el shapefile. El GeoJSON
      es el más pesado de los tres, {firma(n(fo['geojson']['razon_sobre_shp'], 3), '×')} el
      shapefile — sobre el país entero, {firma(n(_pa['geojson_mb'], 1), ' MB')} de GeoJSON
      frente a {firma(n(_pa['gpkg_mb'], 1), ' MB')} de GeoPackage, un factor de
      {firma(n(_pa['razon'], 3))}. Esa razón no mide solo el formato: el GeoPackage del país
      guarda las coordenadas en EPSG:{_pa['crs_gpkg_epsg']}, en metros, y el GeoJSON, en grados
      de longitud y latitud, así que las dos cosas van mezcladas en ella.</p>

{sim('formatos', 'Los tres formatos, sobre el mismo dato',
     'Los megabytes del país son los ' + ent(ep['n_municipios']) + ' municipios sin simplificar.',
     aria=_ARIA_FORMATOS)}
      <p>La conclusión práctica no es «no usar shapefiles»: se seguirán recibiendo. Es que en
      cuanto un dato entra en un proyecto conviene pasarlo a GeoPackage y trabajar desde ahí,
      y que si hay que <em>entregar</em> un shapefile, los nombres de campo se eligen antes
      de escribirlo y no después. Este curso guarda todo en GeoPackage por ese motivo.</p>

{nota_datos(
    f"Este bloque toma los 60 primeros municipios de la capa del módulo 4, {enlace_datos('municipios')}, "
    "y escribe sus archivos de prueba en una carpeta temporal. "
    f"{FRASE_TERCEROS} los límites municipales son {ATRIB_DANE}.", varios=False)}
{tabs('El viaje de ida y vuelta',
      '''library(sf)
mun &lt;- st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)
x &lt;- mun[1:60, c("divipola", "municipio")]
x$desercion_escolar_2024 &lt;- 0
dir.create(carpeta &lt;- tempfile("shp"))
tmp &lt;- file.path(carpeta, "prueba.shp")
st_write(x, tmp, quiet = TRUE)        # sf abrevia los nombres, y avisa:
# Warning: ''' + _html.escape(_bq['aviso']) + '''
names(st_read(tmp, quiet = TRUE))[3]
#&gt; [1] "''' + _bq['tercero'] + '''"

length(list.files(carpeta, pattern = "^prueba[.]"))
#&gt; [1] ''' + str(_bq['n_archivos']),
      '''import pathlib
import tempfile
import geopandas as gpd
mun = gpd.read_file("entrega/datos/cap2_municipios.gpkg")
carpeta = pathlib.Path(tempfile.mkdtemp())
x = mun.head(60)[["divipola", "municipio", "geometry"]].copy()
x["desercion_escolar_2024"] = 0.0
x.to_file(carpeta / "prueba.shp")        # GDAL trunca el nombre, y avisa
cols = list(gpd.read_file(carpeta / "prueba.shp").columns)
print(cols[2], "desercion_escolar_2024" in cols)
#&gt; ''' + _bq['tercero_gdal'] + ''' False
print((carpeta / "prueba.cpg").exists())  # GeoPandas sí escribe el .cpg
#&gt; True
x.to_file(carpeta / "prueba.gpkg", driver="GPKG")
print("desercion_escolar_2024" in gpd.read_file(carpeta / "prueba.gpkg").columns)
#&gt; True''')}
      <p>El formato es el envase. Lo que viene dentro —unas columnas de números que alguien
      decidió llamar <code>lon</code> y <code>lat</code>— tiene sus propias trampas, y la
      primera es de las que mandan un dato al otro lado del planeta sin decir nada.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 8 · De un CSV a un objeto sf
# =====================================================================
_dest = cs["destino"]
_ej, _cd = cs["ejes"], cs["coma_decimal"]
# EL ORDEN DE LOS EJES Y LA COMA DECIMAL, contra lo que R midió (R1 del capítulo 2, D6).
_m8 = []
if not (_ej["e4326"] == ["north", "east"] and _ej["crs84"] == ["east", "north"] and _ej["yx_4326"] is True
        and _ej["yx_crs84"] is False and _ej["sf_obedece_al_registro"] is False):
    _m8.append("EPSG:4326 ya no pone la latitud primero, OGC:CRS84 la longitud, o sf ya obedece al registro")
_vc, _mz = _cd["vacio"], _cd["mezcla"]
# El aviso de as.numeric es de R base y se traduce: se da en inglés y, si la máquina que generó lo dio en
# otro idioma, también en ese.
_AVISO_NUM = "«" + _html.escape(_cd["as_numeric_aviso_en"]) + "»" + (
    "" if _cd["as_numeric_aviso"] == _cd["as_numeric_aviso_en"]
    else " (con R en español, «" + _html.escape(_cd["as_numeric_aviso"]) + "»)")
if not (_vc["st_as_sf_avisa"] is True and _vc["plot_error"] and _mz["st_as_sf_avisa"] is False
        and _mz["clase_leida"] == "character" and 0 < _mz["recuento"][2] < _mz["recuento"][0]
        and not any("coma" in a.lower() or "decimal" in a.lower()
                    for a in _vc["st_as_sf_avisos"] + _vc["st_as_sf_avisos_en"])):
    _m8.append("lo que pasa tras quitar los NA (capa vacía con avisos; archivo mezclado en silencio) ya no es lo que la prosa cuenta")
if not (cs["hubo_aviso"] is False and _cd["clase_leida"] == "character" and _cd["as_numeric_avisa"] is True
        and _cd["st_as_sf_error"] and _cd["n_na"] == _cd["n_filas"] and _cd["n_filas_tras_na_omit"] == 0
        and _cd["n_bien_con_dec"] == _cd["n_filas"]):
    _m8.append("la cadena de la coma decimal (texto, aviso, error, filas que se pierden, dec = ',') ya no es la que la prosa cuenta")
if _m8:
    sys.exit("PARADO: módulo 8 · " + "; ".join(_m8))
_i_max = max(range(len(_dest["n"])), key=lambda i: _dest["n"][i])
_ARIA_INVERTIR = (
    f"Gráfico de barras horizontales: dónde aterrizan las {ent(cs['n'])} estaciones del IDEAM cuando se "
    "intercambian la longitud y la latitud, una barra por destino con su número de estaciones —"
    + "; ".join(f"{nom}, {ent(k)}" for nom, k in zip(_dest["nombre"], _dest["n"])) + "—. La lectura "
    "da cuántas estaciones son, cuánto se desplazan de media y la que menos, en km, y cuántas caen en "
    "Colombia.")
MOD8 = cabecera(
    8, "De un CSV a un objeto sf", "st_as_sf and the lon/lat trap",
    "Construir geometría desde columnas, y cazar el error de orden antes de que viaje."
) + f"""
      <p>La mayoría de los datos espaciales de este curso no llegan como mapas: llegan como
      tablas con dos columnas de coordenadas. Convertirlas en geometría es una línea
      —<code>st_as_sf(x, coords = c("lon", "lat"), crs = 4326)</code>— y en esa línea caben
      dos errores: uno que no produce ningún mensaje y otro que produce uno fácil de
      esquivar mal.</p>

      <p>El primero es el orden. <span data-afirma="c2-m8-01">La mayor parte del software
      geoespacial lee las coordenadas geográficas como (longitud, latitud), que es el orden
      (x, y) del plano, pero el registro EPSG prescribe para 4326 el orden (latitud, longitud), y
      las fuentes que lo siguen —algunos servicios web, por ejemplo— las entregan así
      <cite class="cita" data-ref="pebesma2023spatial" data-loc="§7.7"></cite></span>, que es
      además como se dicen en voz alta. El recuadro siguiente lo enseña en el propio registro. Lo que es incorrecto es no saber cuál trae el
      archivo. Y el resultado de equivocarse es un objeto perfectamente válido,
      porque las cifras siguen siendo latitudes y longitudes posibles.</p>

      <div class="definition">
        <h3>No son solo dos costumbres: el registro tiene una, y no es la de sf</h3>
        <p><span data-afirma="c2-m8-02">El registro EPSG define el sistema 4326 con <strong>la
        latitud primero</strong> <cite class="cita" data-ref="iogp-epsg-dataset"></cite>
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§2.5"></cite></span>:
        sus ejes son, por este orden, «{_ej['e4326_nombre'][0]}» y «{_ej['e4326_nombre'][1]}».
        <span data-afirma="c2-m8-03"><code>sf</code> no le hace caso
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§7.7"></cite></span>: de fábrica trata toda coordenada geográfica como
        (longitud, latitud) —<code>st_axis_order()</code> devuelve
        <code>{str(_ej['sf_obedece_al_registro']).upper()}</code>—, y por eso
        <code>coords = c("lon", "lat")</code> funciona con <code>crs = 4326</code>. PROJ, y
        <code>pyproj</code> con él, sí obedecen al registro: un
        <code>Transformer.from_crs(4326, …)</code> espera (latitud, longitud) salvo que se le
        diga <code>always_xy=True</code>, que es lo que hace el bloque de Python del módulo 1.
        Y <span data-afirma="c2-m8-04">hay un código que nombra el mismo sistema con la longitud
        delante y sin ambigüedad: <strong>OGC:CRS84</strong>
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§2.5"></cite></span>. Es el que declara el GeoJSON de límites municipales de
        este curso («{_ej['geojson_declara']}»), y el que quita la duda cuando un dato en
        longitud y latitud pasa de un programa a otro.</p>
      </div>

      <p>El mapa siguiente lo enseña con las {ent(cs['n'])} estaciones del IDEAM: los rombos
      son sus posiciones correctas y los puntos, las mismas estaciones con las dos columnas
      cambiadas de sitio.</p>

{mapa_html('cap2-invertidos')}
      <p>Las estaciones están entre las longitudes {n(cs['caja_bien'][0], 2)} y
      {n(cs['caja_bien'][2], 2)} y las latitudes {n(cs['caja_bien'][1], 2)} y
      {n(cs['caja_bien'][3], 2)}. Al intercambiarlas, las estaciones aterrizan en
      <strong>{_dest['nombre'][_i_max]}</strong> —{firma(ent(_dest['n'][_i_max]))} de las
      {ent(cs['n'])}, y las {ent(cs['n_en_mar'])} restantes en mar abierto—, a una media de
      {firma(ent(cs['desplazamiento_km_med']), ' km')} de donde deberían estar. La más
      cercana a su sitio se queda a {firma(ent(cs['desplazamiento_km_min']), ' km')}.
      <strong>Ninguna cae en Colombia</strong>, y <code>st_as_sf</code> no dio ni un aviso.</p>

{sim('invertir', 'Qué pasa al intercambiar las dos columnas',
     'Las ' + ent(cs['n']) + ' estaciones del IDEAM, con temperatura media 1991-2020.',
     mandos=False, aria=_ARIA_INVERTIR)}
      <p>Que el desastre sea tan grande es, paradójicamente, una suerte: aquí el error se ve a
      simple vista en cuanto alguien pinta el mapa. El caso peligroso es el país cuyos rangos
      de longitud y de latitud <em>se solapan</em>, donde una fila invertida puede caer dentro
      del propio territorio y una caja envolvente ya no la distingue. El ejercicio 3 del
      módulo 12 lo mide: compara la regla de la caja con una más fina, la del departamento que
      declara cada fila, en el caso real y en uno con los rangos solapados; en este último prueba
      además la del municipio, y cuenta lo que se le escapa a cada una y lo que señala de más.</p>

      <div class="warning-box">
        <h3>El segundo error, y este es muy de aquí: la coma decimal</h3>
        <p>Un CSV exportado desde una hoja de cálculo en configuración regional española trae
        las coordenadas con coma: <code>{cs['coma_decimal']['ejemplo_lon']}</code>.
        <code>read.csv</code> no falla — lee la columna como <strong>texto</strong>. La prueba
        se hace con las {ent(_cd['n_filas'])} primeras estaciones escritas así, en un CSV
        separado por punto y coma y con coma decimal en las dos columnas. Si la longitud
        leída se convierte con <code>as.numeric</code>, sus {ent(_cd['n_filas'])} valores se
        convierten en {firma(ent(_cd['n_na']))} <code>NA</code>, y esta vez R lo dice: {_AVISO_NUM}. Y <code>st_as_sf</code> se niega a
        seguir: «{_html.escape(_cd['st_as_sf_error'])}». El peligro está en el paso siguiente,
        el que se da para que el guion vuelva a correr: quitar las filas con <code>NA</code>.
        En este archivo, donde todas las filas traen coma, no queda ninguna
        ({ent(_cd['n_filas_tras_na_omit'])} de {ent(_cd['n_filas'])}): <code>st_as_sf</code>
        construye una capa vacía con avisos que no nombran la coma, y pintarla da un error.
        Tampoco eso pasa en silencio. El silencio llega con el archivo mezclado —dos
        exportaciones pegadas, unas filas con coma y otras con punto—: de
        {ent(_mz['recuento'][0])} filas, las {ent(_mz['recuento'][1])} con coma se van con las
        <code>NA</code>, quedan {ent(_mz['recuento'][2])}, <code>st_as_sf</code> no dice nada y
        el mapa sale, con menos puntos y sin ningún mensaje. La
        lectura correcta es decirle al lector de CSV cuál es el separador decimal:
        <code>read.csv(…, dec = ",")</code> devuelve las {ent(_cd['n_bien_con_dec'])} bien.</p>
      </div>

{nota_datos(
    f"Este bloque lee las estaciones como una tabla, {enlace_datos('estaciones_csv')}: un número de orden "
    f"(de 1 a {ent(EX['estaciones_csv']['filas'])}, no el código del IDEAM), la longitud y la latitud de las {ent(EX['estaciones_csv']['filas'])} estaciones, sin geometría. "
    f"{FRASE_TERCEROS} {ATRIB_IDEAM}.", varios=False)}
{tabs('De columnas a geometría',
      '''library(sf)
sf_use_s2(FALSE)   # distancias sobre el elipsoide, como en el texto (modulo 6)
est &lt;- read.csv("entrega/datos/cap2_estaciones.csv")
bien &lt;- st_as_sf(est, coords = c("lon", "lat"), crs = 4326)
mal  &lt;- st_as_sf(est, coords = c("lat", "lon"), crs = 4326)   # invertido
round(mean(as.numeric(st_distance(bien, mal, by_element = TRUE))) / 1000, 1)
#&gt; [1] ''' + n(cs['desplazamiento_km_med'], 1) + '''

round(as.numeric(st_bbox(mal))[2], 2)
#&gt; [1] ''' + n(cs['caja_mal'][1], 2) + '''

# El orden de los ejes: lo que dice el registro y lo que hace sf
st_crs(4326)$yx              # ¿la latitud va primero en EPSG:4326?
#&gt; [1] ''' + str(_ej['yx_4326']).upper() + '''
st_crs("OGC:CRS84")$yx       # ¿y en OGC:CRS84?
#&gt; [1] ''' + str(_ej['yx_crs84']).upper() + '''
st_axis_order()              # ¿obedece sf al registro? De fábrica, no
#&gt; [1] ''' + str(_ej['sf_obedece_al_registro']).upper(),
      '''import pandas as pd
import pyproj
g = pyproj.Geod(ellps="WGS84")
est = pd.read_csv("entrega/datos/cap2_estaciones.csv")
d = g.inv(est.lon.values, est.lat.values, est.lat.values, est.lon.values)[2] / 1000
print(round(d.mean(), 1))
#&gt; ''' + n(cs['desplazamiento_km_med'], 1) + '''
print(round(est.lon.min(), 2))
#&gt; ''' + n(cs['caja_mal'][1], 2) + '''

# El orden de los ejes: pyproj obedece al registro salvo que se le diga always_xy
ejes = lambda c: [e.direction for e in pyproj.CRS(c).axis_info]
print(ejes("EPSG:4326"), ejes("OGC:CRS84"))
#&gt; ''' + str(_ej['e4326']) + ' ' + str(_ej['crs84']) + '''
con = pyproj.Transformer.from_crs(4326, 9377, always_xy=True)   # (lon, lat) -> (este, norte)
sin = pyproj.Transformer.from_crs(4326, 9377)                   # (lat, lon) -> (norte, este)
print([round(v, 1) for v in con.transform(-74.0721, 4.7110)])
#&gt; [''' + n(_ej['bogota_9377'][0], 1) + ', ' + n(_ej['bogota_9377'][1], 1) + ''']
print([round(v, 1) for v in sin.transform(4.7110, -74.0721)])
#&gt; [''' + n(_ej['bogota_9377'][1], 1) + ', ' + n(_ej['bogota_9377'][0], 1) + ']')}
      <p>Un error de diez mil kilómetros se caza mirando. El módulo siguiente trata de los que
      no se cazan mirando: los errores de cien metros, que no mueven el mapa y sí mueven el
      resultado.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 9 · Error posicional y quién lo paga
# =====================================================================
_r2 = po["redondeos"][2]
_TABLA_REDONDEOS = "".join(
    fila(r["decimales"], ent(r["n_posiciones"]), n(r["desplaz_med_m"], 1) + " m",
         ent(r["n_cambian"]) + " (" + n(r["pct_cambian"]) + " %)")
    for r in po["redondeos"])
_men, _sg = po["men_descartada"], po["sesgo"]
_ru = po["ruidos"]
# LA CURVA DEL SIMULADOR ES LA DE LAS RÉPLICAS, no la de `ruidos`. `ruidos` es una sola realización por σ y
# la prosa la usa así (un geocodificador se equivoca una vez); la curva unía esas tres y su pie decía
# «cada punto es un promedio sobre réplicas», que no era verdad, y en 150 m daba otra cifra que su propia
# lectura (2,63 % contra 3,03 %). Ahora cada punto promedia `n_replicas` realizaciones, y el de 150 m ES
# la tasa global de la lectura: se comprueba aquí, como la forma que la descripción afirma.
_cv = po["curva"]
_pc = _cv["pct_medio"]
_i150 = _cv["sigma_m"].index(_sg["sigma_m"])
if _pc[_i150] != _sg["tasa_global_pct"] or _cv["n_replicas"] != _sg["n_replicas"]:
    sys.exit("PARADO: el punto de la curva en la σ del sesgo ya no es la tasa global de la lectura")
if not all(a < b for a, b in zip(_pc, _pc[1:])):
    sys.exit("PARADO: la descripción de `degradar` dice que la curva sube con σ, y no sube")
_obj5 = S["e5"]["solucion"]["objetivo_pct"]
# LA CURVA DENSA DEL DIBUJO (C2-12) contiene los tres puntos de la prosa con su misma cifra, y sube.
_GD = G["degradar"]
if not (all(_GD["pct_medio"][_GD["sigma_m"].index(s_)] == round(p_, 5) for s_, p_ in zip(_cv["sigma_m"], _pc))
        and _GD["n_replicas"] == _cv["n_replicas"]
        and all(a < b for a, b in zip(_GD["pct_medio"], _GD["pct_medio"][1:]))
        and all(a < b for a, b in zip(_GD["pred_pct"], _GD["pred_pct"][1:]))):
    sys.exit("PARADO: la curva densa de `degradar` no contiene los puntos de la prosa, o no sube")
_mc9 = po["mecanismo"]
_PIE_DEGRADAR = (
    f"Cada punto es la media de {ent(_GD['n_replicas'])} realizaciones del ruido, con su banda de dos errores "
    f"de Monte Carlo, y el de {ent(_sg['sigma_m'])}&nbsp;m es la tasa global de la lectura. La discontinua oscura "
    "es lo que predice, sin simular, la distancia de cada sede a su borde; la gris, el requisito del "
    f"ejercicio 5: el {ent(_obj5)}&nbsp;%.")
_ARIA_DEGRADAR = (
    "Gráfico de línea: el porcentaje de sedes que cambian de localidad, con el eje vertical desde cero, "
    "contra la desviación del ruido que se añade a su posición, σ, en un eje proporcional de "
    f"{ent(_GD['sigma_m'][0])} a {ent(_GD['sigma_m'][-1])} m. La línea naranja con puntos es la simulación: "
    f"{ent(len(_GD['sigma_m']))} valores de σ, cada uno la media de {ent(_GD['n_replicas'])} realizaciones, "
    f"con una banda de dos errores de Monte Carlo demasiado estrecha para verse; sube de "
    f"{n(_GD['pct_medio'][0], 2)} % a {n(_GD['pct_medio'][-1], 2)} %. La discontinua verde oscura es lo que "
    f"predice Φ(−d/σ) sede a sede, de {n(_GD['pred_pct'][0], 2)} % a {n(_GD['pred_pct'][-1], 2)} %. Una línea "
    f"gris discontinua marca el {ent(_obj5)} % que exige el ejercicio 5. La lectura da la tasa global a "
    f"{ent(_sg['sigma_m'])} m, que es "
    "el punto del medio, su error de Monte Carlo y la tasa de la mejor y la peor localidad.")
_EN = po["encuadre"]
_GL = G["localidades"]
_dentro = [i for i, k in enumerate(_GL["en_correlacion"]) if k == 1]
if not (abs(_mc9["corr_compacidad"] - _sg["corr_pearson"]) < 1e-9
        and _mc9["corr_localidades"] > _mc9["corr_compacidad"]
        and _mc9["corr_localidades"] > _mc9["robusto"]["corr_supera"] > _mc9["corr_compacidad"]
        and 0 < _mc9["robusto"]["emc_localidad_pp"][0] <= _mc9["robusto"]["emc_localidad_pp"][1]
        and len(_dentro) == _mc9["n_localidades"] == _sg["n_localidades_con_30"]
        and sorted(_GL["localidad"][i] for i in _dentro) == sorted(_sg["localidad"])
        and len(_GL["localidad"]) == po["n_localidades"]
        and _mc9["tasa_sim_global_pct"] == _sg["tasa_global_pct"]
        and all(_GL["n"][i] >= D["visto"]["sesgo"]["umbral_cuadro"] for i in _dentro)
        and all(_GL["n"][i] < D["visto"]["sesgo"]["umbral_cuadro"] for i in range(len(_GL["n"])) if i not in _dentro)):
    sys.exit("PARADO: módulo 9 · el mecanismo ya no se mide sobre las localidades de la correlación, o ya no "
             "explica la tasa mejor que perímetro/área («sube a»)")
# R3 · T3.1 (C2-M9): las localidades que NO entran en las correlaciones se nombran, con sus sedes,
# desde la vista; y el estrato se publica con sus cifras (`por_estrato`), que no son monótonas.
_UMB = D["visto"]["sesgo"]["umbral_cuadro"]
_fuera = [(_GL["localidad"][i], _GL["n"][i]) for i, k in enumerate(_GL["en_correlacion"]) if k == 0]
if not (len(_fuera) == po["n_localidades"] - _sg["n_localidades_con_30"] and all(k < _UMB for _, k in _fuera)):
    sys.exit("PARADO: módulo 9 · las localidades excluidas de las correlaciones ya no son las de menos de "
             f"{_UMB} sedes")
_fuera = sorted(_fuera, key=lambda t: t[1])
_excl_txt = enumera([f"{nom} ({ent(k)} sedes)" for nom, k in _fuera])
_excl_txt = _excl_txt[0].upper() + _excl_txt[1:]
_pe = po["por_estrato"]
if _pe["monotono_en_estrato"] is not False or _pe["estrato"] != [1, 2, 3, 4, 5, 6]:
    sys.exit("PARADO: módulo 9 · la tasa por estrato ya es monótona, o ya no son los estratos 1 a 6")
# R3, segunda pasada (V-03): las cifras del primer paso salen de N_REP réplicas, y se publican con
# los decimales que su error de Monte Carlo sostiene (R los mide por remuestreo, `sesgo.mc`).
_MC1 = _sg["mc"]
_estr_red = [round(x, _MC1["dec_estrato"]) for x in _pe["pct"]]
if not (_MC1["pct_estrato_monotono"] == 0 and _MC1["pct_peor_igual"] >= 95 and _MC1["pct_mejor_igual"] >= 95
        and not (all(b >= a for a, b in zip(_estr_red, _estr_red[1:]))
                 or all(b <= a for a, b in zip(_estr_red, _estr_red[1:])))
        and _MC1["corr_rango"][0] > 0 and _MC1["factor_rango"][0] > 10
        and _MC1["factor_rango"][0] <= _sg["razon_max_min"] <= _MC1["factor_rango"][1]
        and _MC1["corr_rango"][0] <= _sg["corr_pearson"] <= _MC1["corr_rango"][1]):
    sys.exit("PARADO: módulo 9 · el primer paso ya no sale igual en las remuestras de Monte Carlo (estrato "
             "monótono, otra peor o mejor localidad, correlación o factor fuera de su rango)")
_estr_txt = enumera([n(x, _MC1["dec_estrato"]) + " %" for x in _pe["pct"]])
_mant, _expo = f"{_mc9['ejemplo']['p_d_mediana']:.2e}".split("e")
_p_med_tex = _mant.replace(".", "{.}") + r" \cdot 10^{" + str(int(_expo)) + "}"
_ARIA_MECANISMO = (
    f"Gráfico de dispersión: una marca por localidad, {ent(po['n_localidades'])} en total. El eje vertical, "
    "desde cero, es el porcentaje de sus sedes que cambian de localidad en la simulación. Hay dos botones. "
    "«Frente a Φ(−d/σ)» pone en el eje horizontal la tasa que predice la distancia de cada sede a su borde, "
    "promediada sobre las sedes de la localidad, con una diagonal discontinua donde las dos coinciden; las "
    f"localidades se pegan a ella (r por encima de {n(_mc9['robusto']['corr_supera'], 2)}). «Frente a perímetro / área» pone el "
    f"cociente de la localidad, en km⁻¹, y la nube se abre (r = {n(_mc9['corr_compacidad'], 2)}). Las "
    f"{ent(_mc9['n_localidades'])} localidades con {ent(D['visto']['sesgo']['umbral_cuadro'])} sedes o más van "
    "en círculos naranjas; las demás, en triángulos huecos, se ven pero no entran en las correlaciones. La "
    "lectura da cuántas localidades entran y la correlación de cada vista; en la primera, además, el error de "
    "Monte Carlo de las tasas simuladas.")
MOD9 = cabecera(
    9, "Error posicional, y quién lo paga", "Geocoding error is not uniform",
    "Medir qué rompe un error de posición pequeño, y comprobar que no lo rompe igual en todas partes."
) + f"""
      <p>Cuando un dato nace con una dirección y no con coordenadas, alguien la convierte. Ese
      alguien —un geocodificador— acierta con algún error, y ese error no siempre se publica.
      La pregunta de este módulo no es cuánto se equivoca, que depende de quién geocodifique,
      sino <strong>qué se rompe cuando se equivoca, y si se rompe igual
      para todos</strong>.</p>

      <p>Para medirlo hace falta un dato cuya posición se conozca bien, y luego estropearlo a
      propósito. Aquí son las {ent(po['n_sedes'])} sedes educativas de Bogotá, con las
      coordenadas precisas de la Secretaría de Educación, degradadas de dos formas: redondeando
      las coordenadas geográficas —como hace la fuente del MEN que se describe más abajo— y
      añadiendo ruido en metros, que es el modelo de error de geocodificación que usa este
      módulo.</p>

      <div class="tabla-caja">
        <table>
          <caption>Efecto de redondear las coordenadas geográficas de las
            {ent(po['n_sedes'])} sedes.</caption>
          <thead><tr><th scope="col">Decimales</th><th scope="col">Posiciones distintas</th>
            <th scope="col">Desplazamiento medio</th><th scope="col">Cambian de localidad</th></tr></thead>
          <tbody>
{_TABLA_REDONDEOS}          </tbody>
        </table>
      </div>

      <p>Con dos decimales —una resolución de poco más de un kilómetro— las
      {ent(po['n_sedes'])} sedes colapsan en {firma(ent(_r2['n_posiciones']), ' posiciones')}
      distintas, {firma(n(po['sedes_por_posicion_2dec'], 4))} sedes por posición. Eso ya no es
      un patrón puntual: <span data-afirma="c2-m9-01">redondear las coordenadas las lleva a los
      puntos de una rejilla regular <cite class="cita" data-ref="pebesma2023spatial" data-loc="§3.3"></cite></span>,
      y cualquier función que mida agrupamiento mediría el redondeo.</p>

      <div class="insight-box">
        <h3>El ancla externa: esto no es un experimento de laboratorio</h3>
        <p>Hay fuentes que publican así. Una fuente nacional de sedes del MEN da las coordenadas
        con dos decimales, y sus {ent(_men['n_sedes'])} sedes de Bogotá colapsan en
        {ent(_men['n_posiciones'])} posiciones — {firma(n(_men['sedes_por_posicion'], 4))} sedes
        por posición; por eso este capítulo no la usa. Redondear a dos decimales las coordenadas
        precisas de la Secretaría da {n(po['sedes_por_posicion_2dec'], 4)}: la misma densidad, casi
        exacta. La simulación y la fuente real cuentan lo mismo.</p>
      </div>

      <p>El mapa deja ver el colapso. Los rombos son las posiciones que quedan, y caen en los
      cruces de la malla de {n(_EN['malla_grados'], 2)}°, que va dibujada; los puntos, debajo, son
      {ent(po['n_muestra_mapa'])} posiciones reales tomadas al azar. El encuadre es la ciudad sin
      {_EN['localidad_fuera']}, que con su extensión ocuparía casi todo el lienzo: deja fuera
      {firma(ent(_EN['n_sedes_fuera']), ' sedes')} y {ent(_EN['n_posiciones_fuera'])} de las
      {ent(_r2['n_posiciones'])} posiciones redondeadas.</p>

{mapa_html('cap2-degradado')}
      <p>El redondeo es un caso extremo y fácil de detectar. El ruido en metros no se detecta:
      con {firma(ent(_ru[1]['sigma_m']), ' m')} de desviación —una desviación que, dicha en
      metros, parece pequeña— el desplazamiento medio es de
      {n(_ru[1]['desplaz_med_m'], 1)}&nbsp;m y el mapa se ve idéntico. Y aun así cambian de
      localidad {firma(ent(_ru[1]['n_cambian']), ' sedes')}.</p>

{sim('degradar', 'Cuánto se rompe según cuánto se degrade', _PIE_DEGRADAR,
     mandos=False, aria=_ARIA_DEGRADAR)}
      <p>Hasta aquí el tamaño del daño. Falta el reparto, que es lo que de verdad convierte
      esto en un problema y no en una molestia. Una sola realización del ruido depende de la
      semilla con que se sortea, y daría una anécdota en vez de una medida; por eso se promedian
      {firma(ent(_sg['n_replicas']), ' realizaciones')} del ruido de {_sg['sigma_m']}&nbsp;m. Con
      ellas, la tasa global de reasignación es
      {firma(n(_sg['tasa_global_pct']) + ' %')} con un error de Monte Carlo de
      {n(_sg['emc_global_pct'])} puntos.</p>

      <p>El mapa usa el mismo encuadre, sin {_EN['localidad_fuera']}; las tasas de las
      {ent(po['n_localidades'])} localidades, con sus sedes y su cociente perímetro/área, están en «Ver
      los datos en una tabla».</p>

{mapa_html('cap2-sesgo')}
      <p>Esa tasa global va de
      {firma(n(_sg['tasa_min_pct'], _MC1['dec_tasa_min']) + ' %')} en {_sg['mejor']} a
      {firma(n(_sg['tasa_max_pct'], _MC1['dec_tasa_max']) + ' %')} en {_sg['peor']}, redondeadas a lo que
      sostiene su error de Monte Carlo. El cociente entre las dos es muy sensible a la menor, que
      descansa en pocas sedes: remuestreando las réplicas, queda entre
      {firma(n(_MC1['factor_rango'][0], 0))} y {firma(n(_MC1['factor_rango'][1], 0))} en el 95 % de
      los casos. <strong>El mismo error posicional no cuesta lo mismo en todas partes.</strong> Las dos cifras, y las correlaciones que siguen, son de las
      {ent(_sg['n_localidades_con_30'])} localidades con {ent(_UMB)} sedes o más: {_excl_txt} quedan
      fuera por tener menos.</p>

      <div class="definition">
        <h3>Primer paso: la forma de la localidad explica una parte</h3>
        <p>Una sede cambia de localidad si el error la saca de la suya, así que cuenta cuánto
        borde tiene la localidad para el área que encierra: a más borde por unidad de área, más
        sedes cerca de él. El resumen más simple de eso es el cociente perímetro/área. Medida
        contra él, la tasa de reasignación por localidad correlaciona
        {firma(n(_sg['corr_pearson'], _MC1['dec_corr']))} (Pearson) y
        {firma(n(_sg['corr_spearman'], _MC1['dec_corr']))} (Spearman), con un error de Monte Carlo de
        {n(_MC1['emc_corr_pearson'], 3)} y {n(_MC1['emc_corr_spearman'], 3)}. Es una relación clara, y floja: <strong>la forma de las unidades predice
        parte del sesgo antes de tener el dato</strong>, pero deja mucho sin explicar. Por
        estrato socioeconómico, en cambio, no hay patrón monótono —del 1 al 6, las tasas son
        {_estr_txt}, y en ninguna de las {ent(_MC1['n_remuestras'])} remuestras sale monótono—, y decirlo también es un resultado, porque es la lectura que un lector
        esperaría encontrar.</p>
      </div>

      <p>El segundo paso baja de la localidad a la sede. El cociente perímetro/área resume la
      localidad entera, y el mecanismo es de cada sede:
      una sede cambia de localidad si el error la saca de la suya, y eso depende de lo cerca
      que esté de su borde. Si el borde fuera recto, la parte del error perpendicular a él
      sería normal de desviación \(\sigma\), y la sede lo cruzaría con probabilidad
      \(\Phi(-d/\sigma)\), con \(d\) su distancia al borde. Promediando esa probabilidad
      sobre las sedes de cada localidad se predice su tasa sin simular nada, y sobre las mismas
      {ent(_mc9['n_localidades'])} localidades la correlación con la tasa simulada pasa de
      {firma(n(_mc9['robusto']['corr_supera'], 2))}; la tasa global predicha es
      {n(_mc9['tasa_pred_global_pct'], 2)} % frente a los {n(_mc9['tasa_sim_global_pct'], 2)} % de la
      simulación. No cuadra del todo, y no todo lo que falta es ruido: cada tasa simulada lleva
      un error de Monte Carlo de entre {n(_mc9['robusto']['emc_localidad_pp'][0], 2)} y
      {n(_mc9['robusto']['emc_localidad_pp'][1], 2)} puntos, y la mayor diferencia entre la
      predicha y la simulada pasa de {ent(_mc9['robusto']['z_supera'])} veces ese error. Ese resto es
      lo que deja fuera suponer el borde recto. Cuál es la localidad que más se aparta, en cambio,
      depende de la semilla de la simulación, y por eso no se nombra.</p>

      <div class="derivacion">
        <button type="button" class="derivacion-boton" aria-expanded="false" aria-controls="der-phi-borde">
          <i class="fas fa-square-root-variable" aria-hidden="true"></i>
          <span class="derivacion-texto">Ver de dónde sale \\(\\Phi(-d/\\sigma)\\), y qué dice en metros</span>
          <i class="fas fa-chevron-down" aria-hidden="true"></i>
        </button>
        <div class="derivacion-panel" id="der-phi-borde" hidden>
          <ol class="derivacion-pasos">
            <li>
              <p>La simulación mueve cada sede sumando a su este y a su norte, en metros, dos ruidos
                normales independientes de media 0 y desviación \\(\\sigma\\). Ese error no prefiere
                ninguna dirección, así que su componente sobre <em>cualquier</em> dirección es también
                normal de desviación \\(\\sigma\\): en particular, la perpendicular al borde más cercano,
                \\(e_\\perp\\).</p>
              $$e_\\perp \\sim N(0, \\sigma^2)$$
            </li>
            <li>
              <p>Si el borde es recto cerca de la sede, la sede sale de su localidad cuando
                \\(e_\\perp\\) apunta hacia fuera y pasa de \\(d\\), su distancia al borde. Con
                \\(Z = e_\\perp / \\sigma\\) normal estándar y \\(\\Phi\\) su función de distribución:</p>
              $$\\begin{{aligned}} P(\\text{{cambia}}) &= P(Z > d/\\sigma) \\\\ &= 1 - \\Phi(d/\\sigma) \\\\ &= \\Phi(-d/\\sigma) \\end{{aligned}}$$
            </li>
            <li>
              <p>En metros, con \\(\\sigma = {ent(_mc9['sigma_m'])}\\) m: una sede a \\(d = \\sigma\\) del borde
                cambia con probabilidad {n(_mc9['ejemplo']['p_d_sigma_pct'], 2)} %, y a \\(d = 2\\sigma\\), con
                {n(_mc9['ejemplo']['p_d_2sigma_pct'], 2)} %. La probabilidad baja del 1 % a
                \\(d = \\sigma\\,\\Phi^{{-1}}(0{{.}}99) = {ent(_mc9['ejemplo']['d_1pct_m'])}\\) m.</p>
            </li>
            <li>
              <p>La tasa esperada de una localidad es la media de \\(\\Phi(-d_i/\\sigma)\\) sobre sus sedes. La
                distancia mediana de una sede a su borde es {ent(_mc9['d_mediana_m'])} m, y a esa distancia
                la probabilidad es \\({_p_med_tex}\\); solo el
                {n(_mc9['ejemplo']['pct_sedes_bajo_d_1pct'], 1)} % de las sedes está a menos de
                {ent(_mc9['ejemplo']['d_1pct_m'])} m de su borde.</p>
            </li>
          </ol>
          <p class="derivacion-resultado">La tasa de una localidad la hacen las pocas sedes que tiene
            pegadas al borde, no las demás. El cociente perímetro/área solo aproxima cuántas son —dice
            cuánto borde hay, no cuántas sedes viven junto a él—, y por eso el primer paso daba
            {n(_sg['corr_pearson'], _MC1['dec_corr'])} y este pasa de {n(_mc9['robusto']['corr_supera'], 2)}. Lo que la
            fórmula deja fuera es lo que supone: un borde recto, y una sola frontera cerca.</p>
        </div>
      </div>

{sim('mecanismo', 'La tasa de cada localidad, frente a sus dos explicaciones',
     'Tasa simulada con ' + ent(_sg['sigma_m']) + '&nbsp;m de error y ' + ent(_sg['n_replicas'])
     + ' realizaciones. Al pasar el cursor por un punto se lee su localidad.', aria=_ARIA_MECANISMO)}
      <p>La consecuencia para el trabajo aplicado es incómoda y hay que decirla entera: un
      estudio que agregue por unidad geográfica un dato geocodificado tiene un error de
      medición que <em>no es aleatorio ni homogéneo</em>, y su geografía es la de las unidades
      pequeñas y de borde largo; en Bogotá, la que más paga es {_sg['peor']}, como se vio
      arriba. No es una razón para no hacer el estudio; es una razón para declarar la
      tolerancia posicional que exige, que es el ejercicio 5.</p>

{nota_datos(
    f"Este bloque lee las sedes como una tabla, {enlace_datos('sedes_csv')}: su código, su localidad, su "
    f"estrato y sus coordenadas, en grados y en EPSG:9377, de las {ent(EX['sedes_csv']['filas'])} sedes. "
    f"{FRASE_TERCEROS} {ATRIB_SED}.", varios=False)}
{tabs('Degradar y medir',
      '''sedes &lt;- read.csv("entrega/datos/cap2_sedes.csv")
length(unique(paste(round(sedes$lon, 2), round(sedes$lat, 2))))
#&gt; [1] ''' + str(_r2['n_posiciones']) + '''

round(nrow(sedes) / ''' + str(_r2['n_posiciones']) + ''', 4)
#&gt; [1] ''' + n(po['sedes_por_posicion_2dec'], 4),
      '''import pandas as pd
sedes = pd.read_csv("entrega/datos/cap2_sedes.csv")
pos = set(zip(sedes.lon.round(2), sedes.lat.round(2)))
print(len(pos))
#&gt; ''' + str(_r2['n_posiciones']) + '''
print(round(len(sedes) / len(pos), 4))
#&gt; ''' + n(po['sedes_por_posicion_2dec'], 4))}
      <p>Un punto puede estar donde no debe. Un polígono puede estar directamente mal
      construido, y eso tiene su propia forma de pasar desapercibido: el módulo 10.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 10 · Validación topológica y DE-9IM
# =====================================================================
_lz, _de, _bf = tp["lazo"], tp["de9im"], tp["buffer"]
_la, _hf, _vr = tp["lazo_asimetrico"], tp["hueco_fuera"], tp["vertice_repetido"]
_b9, _b8, _bl = _bf["e9377"], _bf["e3857"], _bf["lonlat"]
_R_NOM = _bf["pedido"]["radio_nominal_m"]
# LO QUE EL MÓDULO DICE DE LAS GEOMETRÍAS INVÁLIDAS Y DEL BUFFER, contra lo que R midió (R1 del capítulo
# 2, D6). Decía «el área de una geometría inválida es cero» y «un vértice repetido la invalida».
_m10 = []
if not (_lz["area_antes"] == 0 and _lz["area_avisa"] is False and _lz["area_lonlat_s2_error"]
        and _la["valido"] is False and 0 < _la["area"] < _la["area_reparada"] and _la["area_avisa"] is False
        and _hf["valido"] is False and _hf["area"] < _hf["area_reparada"] and _vr["valido"] is True
        and _lz["lonlat_sin_s2"]["area"] == 0 and _lz["lonlat_sin_s2"]["avisa"] is False
        and _bl["con_s2"]["veces_el_circulo"][0] > 1.5 > _bl["con_s2"]["veces_el_circulo"][1] > 1):
    _m10.append("el lazo simétrico, el asimétrico, el hueco fuera o el vértice repetido ya no dan lo que la prosa cuenta")
if not (_b9["radio_rango_m"][0] > _R_NOM > _b8["radio_rango_m"][1]
        and _bf["m9377_area_km2"] < _b9["area_real_km2"] and _bl["con_s2"]["avisa"] is False
        and _bl["con_s2"]["area_m2"] < 1 and _bl["sin_s2"]["avisos"] and _bl["sin_s2"]["radio_m"]["ns"] > _R_NOM
        and _bl["sin_s2"]["radio_m"]["ns"] < _bl["sin_s2"]["radio_m"]["eo"]
        and _b8["radio_ns_m"] < _b8["radio_eo_m"]):
    _m10.append("los radios y las áreas del buffer en 9377, 3857 y 4326 (con s2 y sin él) ya no son los que la prosa cuenta")
if _m10:
    sys.exit("PARADO: módulo 10 · " + "; ".join(_m10))
if not (_de["caso"] == ["disjuntos", "tocan", "solapan", "contiene", "iguales", "dentro"]
        and _de["matriz"][5] == "".join(_de["matriz"][3][3 * c + r] for r in range(3) for c in range(3))
        and _de["matriz"][5] != _de["matriz"][3]):
    sys.exit("PARADO: módulo 10 · ya no son «las cinco canónicas y una sexta, dentro», o la matriz de «dentro» "
             "ya no es la traspuesta de la de «contiene»")
# R3 · T3.2 (lec:C2-11): LA MATRIZ LEÍDA CELDA A CELDA, sobre el par «solapan». Las nueve celdas y sus
# medidas las construye R una a una, sin st_relate (`de9im_panel`); aquí se comprueba que son las de la
# tabla, y el patrón «se tocan por una línea» se evalúa con una función propia que tiene que coincidir con
# lo que st_relate respondió sobre el lado y sobre la esquina.
_dp = tp["de9im_panel"]


def _cumple(matriz, patron):
    """¿Cumple una matriz DE-9IM un patrón? «*» vale todo, «T» cualquier dimensión, lo demás, igual."""
    return all(p == "*" or (p == "T" and m in "012") or p == m for m, p in zip(matriz, patron))


def _anillo_r(caja):
    x0, y0, x1, y1 = (int(v) for v in caja)
    return ", ".join(f"c({x},{y})" for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)))


def _anillo_py(caja):
    x0, y0, x1, y1 = (int(v) for v in caja)
    return ", ".join(f"({x},{y})" for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))


_md = _dp["medidas"]
_pl = _dp["patron_linea"]
if not (_dp["caso"] == _de["caso"][2] and _dp["matriz"] == _de["matriz"][2] == "".join(_dp["celdas"])
        and _cumple(_de["matriz"][1], _pl["patron"]) is _pl["lado"] is True
        and _cumple(_pl["matriz_esquina"], _pl["patron"]) is _pl["esquina"] is False
        and _pl["matriz_esquina"][4] == "0" and _de["matriz"][1][4] == "1"
        and _md["n_bb"] == len(_md["puntos_bb"]) == 2 and _de["caja_a"] == [0, 0, 4, 4]):
    sys.exit("PARADO: módulo 10 · el panel DE-9IM ya no es el del par «solapan» de la tabla, o el patrón "
             "F***1**** ya no separa el lado de la esquina como st_relate")
_pts = enumera([f"({int(x)},&nbsp;{int(y)})" for x, y in _md["puntos_bb"]])
_CEL = [
    f"el cuadrado común; área {ent(_md['area_ii'])}", f"el borde de B dentro de A; longitud {ent(_md['long_ib'])}",
    f"A fuera de B; área {ent(_md['area_ie'])}",
    f"el borde de A dentro de B; longitud {ent(_md['long_bi'])}",
    f"{ent(_md['n_bb'])} puntos, {_pts}",
    f"el borde de A fuera de B; longitud {ent(_md['long_be'])}",
    f"B fuera de A; área {ent(_md['area_ei'])}", f"el borde de B fuera de A; longitud {ent(_md['long_eb'])}",
    "el resto del plano, siempre un área"]


_NOM = ["Interior", "Frontera", "Exterior"]
_SIG = ["I", "∂", "E"]
# R3, segunda pasada (V-04): en el teléfono la matriz de 3 × 3 medía 874 px en una caja de 238.
# Va como lista de nueve filas, en el orden en que se lee la cadena, con la celda fija a la izquierda.
_FILAS_DE9IM = "".join(
    f'                    <tr><th scope="row" style="{FIJA}">{_SIG[i]}{_SIG[j]}</th>'
    f'<td><strong>{_dp["celdas"][3 * i + j]}</strong></td>'
    f'<td>{_CEL[3 * i + j]}<br><span class="text-sm">({_NOM[i].lower()} de A con {_NOM[j].lower()} de B)</span>'
    f'</td></tr>\n' for i in range(3) for j in range(3))
_PANEL_DE9IM = f"""      <div class="derivacion">
        <button type="button" class="derivacion-boton" aria-expanded="false" aria-controls="der-de9im">
          <i class="fas fa-square-root-variable" aria-hidden="true"></i>
          <span class="derivacion-texto">Ver la matriz de «{_dp['caso']}» leída celda a celda, y un patrón escrito a mano</span>
          <i class="fas fa-chevron-down" aria-hidden="true"></i>
        </button>
        <div class="derivacion-panel" id="der-de9im" hidden>
          <ol class="derivacion-pasos">
            <li>
              <p><span data-afirma="c2-m10-01">Cada geometría parte el plano en tres: su
                <strong>interior</strong> (I), lo de dentro sin el borde; su <strong>frontera</strong> (∂),
                el borde, y su <strong>exterior</strong> (E), todo lo demás. La matriz cruza las tres de A,
                en las filas y en ese orden, con las tres de B, en las columnas, y la cadena de nueve
                caracteres se lee por filas <cite class="cita" data-ref="pebesma2023spatial" data-loc="§3.2"></cite></span>:
                II, I∂, IE, ∂I, ∂∂, ∂E, EI, E∂, EE.</p>
            </li>
            <li>
              <p>En «{_dp['caso']}», A es el cuadrado de (0,&nbsp;0) a (4,&nbsp;4) y B el de
                ({int(_de['caja_b'][2][0])},&nbsp;{int(_de['caja_b'][2][1])}) a
                ({int(_de['caja_b'][2][2])},&nbsp;{int(_de['caja_b'][2][3])}), los del bloque de código.
                Cada celda es la dimensión de una intersección, construida y medida por separado:</p>
              <div class="tabla-caja">
                <table style="position:relative; overflow:visible; width:100%;">
                  <caption>La matriz <code>{_dp['matriz']}</code> de «{_dp['caso']}», celda a celda y en el
                    orden en que se lee la cadena: la dimensión (Dim.), qué es la intersección y cuánto
                    mide.</caption>
                  <thead><tr><th scope="col" style="{FIJA}">Celda</th><th scope="col">Dim.</th>
                    <th scope="col">Qué es</th></tr></thead>
                  <tbody>
{_FILAS_DE9IM}                  </tbody>
                </table>
              </div>
            </li>
            <li>
              <p>Un <strong>patrón</strong> es una cadena de nueve caracteres en la que «*» vale cualquier
                cosa y el resto tiene que coincidir. «Se tocan por una línea» es
                <code>{_pl['patron']}</code>: interiores que no se cortan (II&nbsp;=&nbsp;F) y fronteras
                que comparten una línea (∂∂&nbsp;=&nbsp;1). El par «tocan» del simulador lo cumple. Un
                cuadrado que solo toca a A en la esquina (4,&nbsp;4), el de
                ({int(_pl['caja_esquina'][0])},&nbsp;{int(_pl['caja_esquina'][1])}) a
                ({int(_pl['caja_esquina'][2])},&nbsp;{int(_pl['caja_esquina'][3])}), tiene
                <code>{_pl['matriz_esquina']}</code>, con ∂∂&nbsp;=&nbsp;0, y no lo cumple.</p>
            </li>
          </ol>
          <p class="derivacion-resultado"><code>st_touches</code> da TRUE en los dos casos, el lado y la
            esquina; <code>st_relate(A, B, pattern = "{_pl['patron']}")</code> separa uno de otro. Eso
            es lo que un patrón escrito a mano añade a los predicados con nombre.</p>
        </div>
      </div>

"""
_ARIA_DE9IM = (
    "Dibujo de dos cuadrados, sin ejes: A, fijo, en verde con borde continuo, y B, en naranja con borde "
    f"discontinuo, que los {ent(len(_de['caso']))} botones —{enumera(_de['caso'])}— colocan fuera de A, "
    "tocándolo por un lado, solapándolo, dentro de él, encima o envolviéndolo. Cada uno lleva su letra. "
    "Debajo, una tabla de tres por tres con la matriz DE-9IM del caso: las filas son el interior, la frontera "
    "y el exterior de A; las columnas, los de B; cada celda, la dimensión de la intersección, más oscura "
    "cuanto mayor. La lectura da la relación, la matriz en nueve caracteres y el predicado de sf que la "
    "reconoce.")
_rs2 = _bl["con_s2"]["radio_rango_1000_m"]
if not (_b9["radio_rango_m"][0] > _R_NOM and _b8["radio_rango_m"][1] < _R_NOM
        and _bl["sin_s2"]["radio_rango_m"][0] > _R_NOM and _rs2[0] < _R_NOM < _rs2[1]):
    sys.exit("PARADO: módulo 10 · los radios del buffer ya no quedan donde los describe la figura")
_ARIA_BUFFER = (
    "Gráfico de barras horizontales: el radio real, en metros y medido sobre el elipsoide del centro a cada "
    f"vértice, de cuatro buffers pedidos sobre el mismo punto de Bogotá. Cada barra va del radio más corto al "
    f"más largo, y una línea vertical discontinua marca el radio pedido, {ent(_R_NOM)} m. {ent(_R_NOM)} m en "
    f"EPSG:9377, en verde: una barra finísima justo pasado el radio pedido, de {n(_b9['radio_rango_m'][0], 2)} "
    f"a {n(_b9['radio_rango_m'][1], 2)} m. {ent(_R_NOM)} m en EPSG:3857, en naranja: por debajo, de "
    f"{n(_b8['radio_rango_m'][0], 2)} a {n(_b8['radio_rango_m'][1], 2)} m. {ent(_R_NOM)} m en EPSG:4326 con s2, "
    f"en verde claro: a los dos lados, de {n(_rs2[0], 2)} a {n(_rs2[1], 2)} m. Y {n(_bl['dist'], 2)} en "
    f"EPSG:4326 sin s2, que son grados, en marrón: de {n(_bl['sin_s2']['radio_rango_m'][0], 1)} a "
    f"{n(_bl['sin_s2']['radio_rango_m'][1], 1)} m. Hay dos botones: «Los cuatro», con el eje desde cero, y "
    "«De cerca», solo los tres pedidos en metros, con el eje ajustado a ellos. La lectura da los cuatro "
    f"recorridos y el área del buffer de {n(_bl['dist'], 2)} en EPSG:4326 con s2 encendido, donde son metros.")
MOD10 = cabecera(
    10, "Validación topológica y predicados espaciales", "st_is_valid and DE-9IM",
    "Detectar geometría inválida antes de que devuelva un número, y leer la matriz DE-9IM."
) + f"""
      <h3>Primera parte · Validar la geometría</h3>

      <p>Un polígono es una lista de vértices, y no toda lista de vértices describe un
      polígono. <span data-afirma="c2-m10-02">Si un anillo interior se sale del exterior, la
      geometría es <em>inválida</em> <cite class="cita" data-ref="pebesma2023spatial" data-loc="§3.1"></cite></span>,
      y lo es también si los lados se cruzan entre sí, que es el caso que este módulo mide. En
      los dos casos la geometría existe como dato y no tiene un interior bien definido. (Un vértice repetido dos veces seguidas, que a veces se cita como defecto, no
      la invalida: <code>st_is_valid</code> lo da por bueno.) El problema es lo que pasa
      después.</p>

      <p>El ejemplo canónico es el lazo, un cuadrilátero cuyos lados se cruzan en el centro.
      <code>st_is_valid</code> lo detecta y dice por qué: «{_lz['razon']}». Pero si nadie
      pregunta, <code>st_area</code> devuelve {firma(n(_lz['area_antes'], 5))} — sin error, sin
      aviso, sin nada. Un cero perfectamente utilizable que viaja hacia adelante y se suma con
      los demás.</p>

      <p>Reparado con <code>st_make_valid</code>, el mismo lazo pasa a ser un
      {_lz['tipo_despues']} de {ent(_lz['n_partes_despues'])} partes con área
      {firma(n(_lz['area_despues'], 5))}. La reparación no es cosmética: <strong>cambia el
      número</strong>.</p>

      <p>El cero, eso sí, es de <em>este</em> lazo y no de las geometrías inválidas. Sale
      porque sus dos triángulos son iguales y se recorren en sentidos opuestos: uno suma, el
      otro resta, y se cancelan. Basta mover un vértice para que dejen de cancelarse, y
      entonces lo que <code>st_area</code> devuelve es peor que un cero, porque no llama la
      atención.</p>

      <div class="tabla-caja">
        <table>
          <caption>Lo que devuelve <code>st_area</code>, sin avisar, sobre tres polígonos
            inválidos en el plano, y el área tras <code>st_make_valid</code>.</caption>
          <thead><tr><th scope="col">Polígono</th><th scope="col">Por qué es inválido</th>
            <th scope="col">Área que devuelve</th><th scope="col">Área reparada</th></tr></thead>
          <tbody>
            <tr><th scope="row">Lazo simétrico</th><td>{_lz['razon']}</td>
              <td>{n(_lz['area_antes'], 2)}</td><td>{n(_lz['area_despues'], 2)}</td></tr>
            <tr><th scope="row">Lazo asimétrico</th><td>{_la['razon']}</td>
              <td>{n(_la['area'], 2)}</td><td>{n(_la['area_reparada'], 2)}</td></tr>
            <tr><th scope="row">Hueco fuera del anillo exterior</th><td>{_hf['razon']}</td>
              <td>{n(_hf['area'], 2)}</td><td>{n(_hf['area_reparada'], 2)}</td></tr>
          </tbody>
        </table>
      </div>

      <p>Un {n(_la['area'], 2)} donde había {n(_la['area_reparada'], 2)}, o un
      {n(_hf['area'], 2)} que <code>st_make_valid</code> convierte en
      {n(_hf['area_reparada'], 2)}: números con todo el aspecto
      de un área, que nadie va a mirar dos veces. Por eso validar tiene que ser lo primero que
      se hace con una capa que llega de fuera, no lo que se hace cuando algo sale raro. Y el
      silencio no es de todos los motores: es de GEOS y de lwgeom. El mismo lazo en longitud
      y latitud detiene a <code>st_area</code> si s2 está encendido
      («{_html.escape(_lz['area_lonlat_s2_error'])}») y vuelve a dar
      {n(_lz['lonlat_sin_s2']['area'], 2)} sin avisar si está apagado; que una capa inválida
      avise o no depende del motor que le toque.</p>

      <div class="insight-box">
        <h3>Este es el modo de fallo dominante de todo el curso</h3>
        <p>«Sin s2, una geometría inválida devuelve un área equivocada sin dar error» es la misma
        familia que «<code>st_as_sf</code> con las columnas invertidas no avisa», que «la coma
        decimal se lee como texto» y que «reetiquetar el CRS no da error»:
        <strong>la operación que devuelve un valor plausible en vez de fallar</strong>. La
        defensa no es tener cuidado: es comprobar de oficio.</p>
      </div>

      <p>Las capas de este curso pasan esa comprobación —{ent(tp['municipios']['n'])} municipios
      y {ent(tp['crudo']['n'])} departamentos con {firma(ent(tp['municipios']['n_invalidos']))}
      geometrías inválidas—, y eso no es casualidad: se validaron al construirlas.</p>

      <h3>Segunda parte · Cómo se relacionan dos geometrías: la matriz DE-9IM</h3>

      <p>Validada la geometría, la pregunta siguiente es cómo se relacionan dos de ellas. <span
      data-afirma="c2-m10-03">La respuesta habitual es una matriz de nueve celdas, la
      <strong>DE-9IM</strong>, que cruza el interior, la frontera y el exterior de cada
      geometría y anota la dimensión de cada intersección: 2 si es un área, 1 si es una línea,
      0 si son puntos y F si es vacía <cite class="cita" data-ref="pebesma2023spatial" data-loc="§3.2"></cite></span>.
      <span data-afirma="c2-m10-04">Los predicados con nombre
      —<code>st_touches</code>, <code>st_overlaps</code>, <code>st_within</code>— son atajos
      para patrones concretos de esa matriz <cite class="cita" data-ref="pebesma2023spatial" data-loc="§3.2"></cite></span>.
      El simulador recorre las cinco relaciones
      canónicas y una sexta, «dentro», que es «contiene» con A y B cambiados: su matriz es la
      traspuesta de la de «contiene», porque la DE-9IM no es simétrica. Las filas son de A y las
      columnas de B.</p>

{sim('de9im', 'Seis relaciones entre dos polígonos y su matriz DE-9IM',
     'Cada celda cruza interior (I), frontera (∂) y exterior (E) de las dos geometrías.',
     aria=_ARIA_DE9IM)}
      <p>Leer la matriz directamente sirve para los casos que ningún predicado con nombre
      cubre, que en trabajo real aparecen más de lo que parece: «polígonos que se tocan por
      una línea y no solo por un punto», por ejemplo, <span data-afirma="c2-m10-05">es un patrón
      que se escribe a mano, como una cadena de nueve caracteres con comodines, y no tiene
      función propia <cite class="cita" data-ref="pebesma2023spatial" data-loc="§3.2"></cite></span>.
      La tabla siguiente es la referencia.</p>

      <div class="tabla-caja">
        <table>
          <caption>Seis relaciones entre dos polígonos —las cinco canónicas y «dentro»—, con
            su matriz DE-9IM y el predicado que las nombra.</caption>
          <thead><tr><th scope="col">Relación</th><th scope="col">DE-9IM</th>
            <th scope="col">Predicado</th></tr></thead>
          <tbody>
{''.join(f'            <tr><th scope="row">{c}</th><td><code>{m}</code></td><td><code>{p}()</code></td></tr>' + chr(10) for c, m, p in zip(_de['caso'], _de['matriz'], _de['predicado']))}          </tbody>
        </table>
      </div>

{_PANEL_DE9IM}
      <h3>Tercera parte · El buffer</h3>

      <p>Un <strong>buffer</strong> —en español, <em>zona de influencia</em>— es el polígono de
      los puntos que quedan a menos de cierta distancia de una geometría: las viviendas a cierta
      distancia de un colegio, el área que cubre una estación. Se pide con un radio, y ese radio
      se lee en las unidades del CRS de la geometría, salvo en un CRS geográfico con s2
      encendido, donde sf lo toma en metros (se ve abajo). Ahí se juntan las trampas de todo el
      capítulo: si el CRS es geográfico, si es un Mercator que estira la escala, si el motor es
      s2 o GEOS. El simulador pide el mismo buffer de cuatro maneras sobre un punto de Bogotá y
      mide, sobre el elipsoide, a qué distancia real quedan sus vértices.</p>

{sim('buffer', 'Un buffer sobre el mismo punto, pedido de cuatro maneras',
     'Cada radio se mide igual: sobre el elipsoide, del centro a cada vértice del buffer.', aria=_ARIA_BUFFER)}
      <p>Un radio de mil metros pedido sobre EPSG:9377 es, en el plano, un polígono de
      {ent(_bf['pedido']['n_lados'])} lados de {n(_bf['m9377_area_km2'], 5)}&nbsp;km² —algo menos que
      \\(\\pi\\), porque es un polígono y no un círculo—, y sobre el terreno sus vértices quedan
      a {firma(n(_b9['radio_real_m'], 2), ' m')} del centro. El mismo radio pedido sobre
      EPSG:3857 da una figura cuyos vértices quedan, sobre el terreno, entre
      {firma(n(_b8['radio_rango_m'][0], 2), ' m')} y {n(_b8['radio_rango_m'][1], 2)}&nbsp;m:
      ni mil, ni un círculo. Web&nbsp;Mercator estira la escala a esta latitud: un metro del
      mapa es menos de un metro del terreno, y los mil metros pedidos se quedan cortos sobre el
      suelo. Y como 3857 no es conforme sobre el elipsoide (módulo 3), se quedan más cortos de
      norte a sur, {n(_b8['radio_ns_m'], 2)}&nbsp;m, que de este a oeste,
      {n(_b8['radio_eo_m'], 2)}&nbsp;m: el buffer sale más pequeño y achatado.</p>

      <p>Sobre EPSG:4326 pasa algo peor, porque el número cambia de unidad sin que el código
      cambie. Con s2 encendido, que es como viene <code>sf</code>,
      <code>st_buffer(x, {n(_bl['dist'], 2)})</code> toma ese {n(_bl['dist'], 2)} como
      <em>metros</em>: se está pidiendo un buffer de un centímetro, sale uno de
      {n(_bl['con_s2']['area_m2'], 5)}&nbsp;m² y no hay aviso. (Esa área no es la de un círculo
      de un centímetro: s2 arma el buffer con celdas, y a esta escala ocupa
      {n(_bl['con_s2']['veces_el_circulo'][0], 2)} veces el círculo; con un radio de mil metros,
      {n(_bl['con_s2']['veces_el_circulo'][1], 4)} veces.) Con s2 apagado lo toma como <em>grados</em>, avisa
      («{_html.escape(_bl['sin_s2']['avisos'])}») y dibuja una figura que alcanza
      {n(_bl['sin_s2']['radio_m']['ns'], 1)}&nbsp;m de norte a sur y
      {n(_bl['sin_s2']['radio_m']['eo'], 1)}&nbsp;m de este a oeste. <strong>Un buffer no mide lo que
      dice salvo que el CRS sea métrico y adecuado al sitio</strong>, y en longitud y latitud
      ni siquiera dice siempre lo mismo. El ejercicio 2 lo mide sobre las sedes de Bogotá.</p>

{tabs('Validar y relacionar',
      '''library(sf)
lazo &lt;- st_sfc(st_polygon(list(rbind(c(0,0), c(2,2), c(2,0), c(0,2), c(0,0)))))
st_is_valid(lazo)
#&gt; [1] FALSE
as.numeric(st_area(lazo))
#&gt; [1] 0
sum(as.numeric(st_area(st_make_valid(lazo))))
#&gt; [1] 2

A &lt;- st_sfc(st_polygon(list(rbind(c(0,0), c(4,0), c(4,4), c(0,4), c(0,0)))))
B &lt;- st_sfc(st_polygon(list(rbind(c(2,2), c(6,2), c(6,6), c(2,6), c(2,2)))))
st_relate(A, B)[1]
#&gt; [1] "''' + _de['matriz'][2] + '''"
# un patron con comodines: ¿A y C se tocan por una linea?
C &lt;- st_sfc(st_polygon(list(rbind(''' + _anillo_r(_de['caja_b'][1]) + '''))))
st_relate(A, C, pattern = "''' + _dp['patron_linea']['patron'] + '''", sparse = FALSE)[1, 1]
#&gt; [1] ''' + str(_cumple(_de['matriz'][1], _dp['patron_linea']['patron'])).upper() + '''''',
      '''from shapely.geometry import Polygon
from shapely.validation import make_valid
lazo = Polygon([(0,0), (2,2), (2,0), (0,2)])
print(lazo.is_valid, lazo.area)
#&gt; False 0.0
print(make_valid(lazo).area)
#&gt; 2.0

A = Polygon([(0,0), (4,0), (4,4), (0,4)])
B = Polygon([(2,2), (6,2), (6,6), (2,6)])
print(A.relate(B))
#&gt; ''' + _de['matriz'][2] + '''
# un patron con comodines: ¿A y C se tocan por una linea?
C = Polygon([''' + _anillo_py(_de['caja_b'][1]) + '''])
print(A.relate_pattern(C, "''' + _dp['patron_linea']['patron'] + '''"))
#&gt; ''' + str(_cumple(_de['matriz'][1], _dp['patron_linea']['patron'])))}
      <p>Queda un último frente, y es el que aparece cuando el dato deja de caber en la
      memoria: cómo se organiza el espacio para poder buscar en él. El módulo 11 cierra el
      capítulo por ahí.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 11 · Ingeniería de datos geoespaciales
# =====================================================================
_j, _gh = ig["join"], ig["geohash"]
_n5, _n6, _n7 = _gh["niveles"][1], _gh["niveles"][2], _gh["niveles"][3]
_fr = {f["longitud"]: f for f in _gh["frontera"]}
_TABLA_GEOHASH = "".join(
    fila(niv["longitud"], ent(niv["n_celdas"]),
         n(niv["celda_ancho_km"], 3) + " × " + n(niv["celda_alto_km"], 3) + " km",
         n(_fr[niv["longitud"]]["pct_distinto"]) + " %")
    for niv in _gh["niveles"][1:4])
_niv, _fro = _gh["niveles"], _gh["frontera"]
# R3 · T3.1: «con siete caracteres la celda mide casi lo mismo que la distancia mediana al vecino».
if not all(abs(1000 * _n7[k] / _gh["d_vecino_mediana_m"] - 1) < 0.1 for k in ("celda_ancho_km", "celda_alto_km")):
    sys.exit("PARADO: módulo 11 · la celda de siete caracteres ya no mide casi lo mismo que la distancia "
             "mediana al vecino")
_ARIA_GEOHASH = (
    f"Gráfico combinado sobre la longitud del geohash, de {_niv[0]['longitud']} a {_niv[-1]['longitud']} "
    "caracteres. Las barras, en verde claro y con el eje izquierdo en escala logarítmica, dan el ancho "
    f"de la celda: de {n(_niv[0]['celda_ancho_km'], 1)} km a {n(_niv[-1]['celda_ancho_km'], 3)} km. La "
    "línea naranja, con el eje derecho de 0 a 100, da el porcentaje de sedes cuyo vecino más próximo cae "
    f"en otra celda, que sube de {n(_fro[0]['pct_distinto'], 1)} % a {n(_fro[-1]['pct_distinto'], 1)} %. "
    "La lectura da cuántos puntos vuelven a su celda al codificar y decodificar, la distancia mediana al "
    "vecino y los partidos con 6 y 7 caracteres.")
MOD11 = cabecera(
    11, "Ingeniería de datos geoespaciales", "Spatial indexes, joins and geohash",
    "Entender por qué una unión espacial es rápida, y qué se pierde al indexar el espacio con texto."
) + f"""
      <p>Cuando hay que cruzar millones de puntos con miles de polígonos, ¿cómo se hace sin
      comparar todo con todo? La pregunta es de ingeniería de datos, y este módulo la responde
      con dos ideas: un índice que descarta pares sin mirarlos, y un código de texto que
      convierte la posición en una cadena que cualquier base de datos sabe buscar.</p>

      <p>La respuesta clásica es el <strong>índice espacial</strong>. En vez de evaluar el
      predicado exacto para cada par, se guarda la caja envolvente de cada geometría en un
      árbol —un <em>R-tree</em>, por ejemplo, agrupa cajas dentro de cajas más grandes— y se
      descartan de golpe todos los pares cuyas cajas ni se tocan. El predicado caro
      solo se evalúa sobre los supervivientes. Sobre la unión de las {ent(_j['n_puntos'])}
      sedes con las {ent(_j['n_poligonos'])} localidades de Bogotá:</p>

      <div class="tabla-caja">
        <table>
          <caption>Lo que el índice ahorra en una unión espacial.</caption>
          <thead><tr><th scope="col">Etapa</th><th scope="col">Pares evaluados</th></tr></thead>
          <tbody>
            <tr><th scope="row">Fuerza bruta (todos contra todos)</th><td>{ent(_j['pares_fuerza_bruta'])}</td></tr>
            <tr><th scope="row">Tras el filtro de cajas envolventes</th><td>{ent(_j['pares_tras_cajas'])}</td></tr>
            <tr><th scope="row">Aciertos exactos</th><td>{ent(_j['aciertos_exactos'])}</td></tr>
          </tbody>
        </table>
      </div>

      <p>El filtro deja {firma(n(_j['reduccion'], 2), '×')} menos pares que evaluar, y esa
      razón crece con el número de polígonos, por una cuenta sencilla: la fuerza bruta evalúa
      un par por cada punto y cada polígono, mientras que tras el filtro a cada punto le quedan
      solo los pocos polígonos cuya caja lo contiene, y esos pocos no aumentan al añadir
      polígonos lejanos. Con miles de polígonos es la diferencia entre un cálculo instantáneo
      y uno que no termina. Por eso <code>st_join</code> es rápido sin que haya que pedírselo, y
      por eso conviene saber que lo es <em>por esto</em> — el día que el índice no se pueda
      construir, la operación cambia de categoría.</p>

      <p>La segunda idea es distinta y más moderna: en vez de indexar el espacio con un árbol,
      <strong>codificarlo con texto</strong>. El <em>geohash</em> parte el mundo en dos por la
      longitud, luego en dos por la latitud, y así alternando; cada bit divide, y los bits se
      agrupan de cinco en cinco en un alfabeto de {firma(str(_gh['base']))} caracteres. El
      resultado es que <strong>el prefijo es la celda</strong>: dos puntos con el mismo
      prefijo de seis caracteres están en la misma celda de unos
      {n(_n6['celda_ancho_km'], 2)}&nbsp;×&nbsp;{n(_n6['celda_alto_km'], 2)}&nbsp;km, y eso se
      puede consultar con un <code>LIKE</code>, la condición de SQL que busca textos por un
      patrón —aquí, «empieza por estos seis caracteres»—, en cualquier base de datos y sin
      geometría. El camino de vuelta también funciona: decodificar el texto devuelve la celda,
      y la lectura del simulador comprueba que cada sede, codificada y decodificada, cae dentro
      de la suya.</p>

{sim('geohash', 'La celda de geohash, según cuántos caracteres',
     'Medido sobre las ' + ent(po['n_sedes']) + ' sedes de Bogotá.', mandos=False, aria=_ARIA_GEOHASH)}
      <p>El mapa siguiente pinta las celdas de longitud 5 sobre Bogotá, coloreadas por cuántas
      sedes caen en cada una, con el mismo encuadre que el mapa del redondeo: la ciudad sin
      {_GHF['localidad_fuera']}. Las {ent(_GHF['n_celdas'])} celdas que quedan enteras fuera, con
      {ent(_GHF['n_sedes'])} sedes entre todas, no se dibujan. Son rectángulos alineados con los
      meridianos y los paralelos, no unidades administrativas: el geohash no sabe nada de la
      ciudad.</p>

{mapa_html('cap2-geohash')}
      <p>Y aquí está el precio, que no es solo del geohash: lo paga cualquier esquema que parta
      el espacio en celdas. <strong>La proximidad en el texto no es la proximidad en el
      espacio.</strong> Dos puntos vecinos pueden caer a lados distintos de un corte y no
      compartir ni el primer carácter. Medido sobre las sedes, cuya distancia mediana al
      vecino más próximo es de {firma(n(_gh['d_vecino_mediana_m'], 1), ' m')}:</p>

      <div class="tabla-caja">
        <table>
          <caption>Sedes cuyo vecino más próximo cae en otra celda de geohash.</caption>
          <thead><tr><th scope="col">Longitud</th><th scope="col">Celdas</th>
            <th scope="col">Tamaño de celda</th><th scope="col">Vecino en otra celda</th></tr></thead>
          <tbody>
{_TABLA_GEOHASH}          </tbody>
        </table>
      </div>

      <p>Con seis caracteres, el {firma(n(_fr[6]['pct_distinto']) + ' %')} de las sedes tiene
      a su vecino más próximo en otra celda; con siete, el
      {firma(n(_fr[7]['pct_distinto']) + ' %')}. Cuanto más fina la rejilla, más pares
      cercanos quedan partidos, y el salto se entiende comparando la celda con la distancia
      entre vecinos: con siete caracteres la celda mide {n(_n7['celda_ancho_km'], 3)} ×
      {n(_n7['celda_alto_km'], 3)}&nbsp;km, casi lo mismo que la distancia mediana al vecino,
      y entonces lo normal es que el vecino caiga en la celda de al lado. Un sistema que tome
      «mismo prefijo» por «están cerca» no encuentra el vecino más próximo de esas sedes, y
      falla justo en los bordes de las celdas. <strong>Es pariente del MAUP</strong>, el
      problema de la unidad de área modificable que el capítulo 1 presentó en su módulo 7 y el
      capítulo 3 desarrolla: una partición arbitraria del espacio impuesta sobre un fenómeno
      que no la respeta.</p>

      <p>Una rejilla de hexágonos lo suaviza en parte: en ella los seis vecinos de una celda
      comparten un lado con ella y tienen el centro a la misma distancia, mientras que en una de
      rectángulos los vecinos de esquina quedan más lejos que los de lado. Pero no lo elimina:
      mientras haya celdas habrá bordes, y mientras haya bordes habrá vecinos partidos.</p>

{nota_datos(
    f"Este bloque lee las sedes y las localidades de Bogotá de los archivos del Taller 2, "
    f"{enlace_datos('sedes')} y {enlace_datos('localidades')}. {FRASE_TERCEROS} {ATRIB_SED}; {ATRIB_SDP}.")}
{tabs('Índices y geohash',
      '''library(sf)
cole &lt;- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
locs &lt;- st_read("entrega/datos/taller2_localidades.gpkg", quiet = TRUE)
nrow(cole) * nrow(locs)
#&gt; [1] ''' + str(_j['pares_fuerza_bruta']) + '''
sum(lengths(st_within(cole, locs)))
#&gt; [1] ''' + str(_j['aciertos_exactos']),
      '''import geopandas as gpd
cole = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
locs = gpd.read_file("entrega/datos/taller2_localidades.gpkg")
print(len(cole) * len(locs))
#&gt; ''' + str(_j['pares_fuerza_bruta']) + '''
print(len(gpd.sjoin(cole, locs, predicate="within")))
#&gt; ''' + str(_j['aciertos_exactos']))}
      <p>Con esto el capítulo ha recorrido el camino entero: de la forma de la Tierra a la
      celda de una base de datos, midiendo en cada escalón lo que cuesta equivocarse. El
      módulo 12 lo pone a prueba.</p>
""" + CIERRE


# =====================================================================
# MÓDULO 12 · Autoevaluación y ejercicios guiados
# =====================================================================
def valor_paso(v, dec=None):
    """El valor de un paso de solución, formateado SEGÚN SU TIPO.

    R5 · T5.2 (C2-25): un paso puede traer `decimales`, y entonces una medida
    se publica con los que sostiene. Son las tasas de Monte Carlo del
    ejercicio 5, cuyo error es de centésimas de punto: cinco decimales ahí
    prometen una precisión que el dato no tiene.

    El mismo arreglo que el capítulo 1, y por el mismo motivo: el `else`
    metía por un solo embudo medidas y conteos, y el capítulo publicaba
    «2209.00000» sedes, «43.00000» filas y —lo más delator— «0.00000»
    falsos positivos. Cinco decimales sobre un conteo no comunican
    precisión: comunican que nadie miró.

    No es aflojar la regla de los cinco decimales, que está MEDIDA
    (`mide_punto_ciego.py`) y se mantiene intacta para las medidas. Es
    dejar de aplicársela a lo que no es una medida. `jsonlite` ya escribe
    `43` para un entero y `1.611682076` para un doble, así que Python los
    lee como `int` y `float`: la distinción venía hecha y se ignoraba.
    """
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return ", ".join(valor_paso(x, dec) for x in v)
    if isinstance(v, int):          # conteos: 2 209 sedes, 43 filas, 0 falsos positivos
        return ent(v)
    if isinstance(v, float):        # medidas: cinco decimales, como manda D10
        return n(v) if dec is None else n(v, dec)
    return str(v)


def _codigo(texto):
    """El texto de un ejercicio con sus `trozos de código` marcados como código.

    El enunciado les quitaba las comillas invertidas y la lectura las dejaba a la vista: el mismo
    `st_buffer` salía como prosa en un sitio y entre acentos graves en el otro.
    """
    return re.sub(r"`([^`]+)`", lambda m: "<code>" + _html.escape(m.group(1)) + "</code>", texto)


def _une(xs):
    """«a», «a y b», «a, b y c»."""
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]


def ejercicio(k, e, codigo=""):
    """Un ejercicio guiado, con su pista, su solución calculada y su código.

    El marcado es el del capítulo 1 y no un `<details>`: el motor de la
    plantilla espera botones con `aria-expanded`/`aria-controls`, y un
    `<details>` deja esa comprobación de accesibilidad sin sujeto —el
    auditor de prosa lo cazó, informando «0 botones».

    R5 · T5.2: como en el capítulo 1, el ejercicio dice de qué módulo es
    (`modulos`, que escribe R), trae una pista y, detrás de la lectura, el
    código en R y en Python que da las cifras de la tabla.
    """
    pasos = "\n".join(
        f"""            <tr><th scope="row">{p['paso']}</th><td>{
            valor_paso(p['valor'], p.get('decimales'))}</td></tr>"""
        for p in e["pasos"])
    mods = e["modulos"] if isinstance(e["modulos"], list) else [e["modulos"]]
    de = f"{'Módulo' if len(mods) == 1 else 'Módulos'} {_une([str(m) for m in mods])}"
    return f"""
        <div class="ejercicio-guiado">
          <p class="ejercicio-enunciado"><span class="ejercicio-numero">{k}.</span><strong>{e['titulo']}.</strong>
            <span class="ejercicio-modulo text-sm">({de}.)</span>
            {_codigo(e['enunciado'])}</p>
          <div class="ejercicio-acciones">
            <button type="button" class="ejercicio-boton" aria-expanded="false" aria-controls="cap2-e{k}-pista">
              <i class="fas fa-lightbulb" aria-hidden="true"></i> Pista <i class="fas fa-chevron-down" aria-hidden="true"></i>
            </button>
            <button type="button" class="ejercicio-boton" aria-expanded="false" aria-controls="cap2-e{k}-sol">
              <i class="fas fa-key" aria-hidden="true"></i> Solución <i class="fas fa-chevron-down" aria-hidden="true"></i>
            </button>
          </div>
          <div class="ejercicio-panel pista" id="cap2-e{k}-pista" hidden>
            <p style="margin:0;">{_codigo(e['pista'])}</p>
          </div>
          <div class="ejercicio-panel solucion" id="cap2-e{k}-sol" hidden>
            <table>
              <caption>Los pasos de la solución, calculados en R.</caption>
              <thead><tr><th scope="col">Paso</th><th scope="col">Valor</th></tr></thead>
              <tbody>
{pasos}
              </tbody>
            </table>
            <p class="ejercicio-lectura">{_codigo(e['lectura'])}</p>
{codigo}          </div>
        </div>
"""


# ---------------------------------------------------------------------
# R5 · T5.2: el código de cada ejercicio, como en el capítulo 1
# ---------------------------------------------------------------------
# Cada solución lleva, detrás de su lectura, el código que da las cifras de
# su tabla, en R y en Python. El de R hace las mismas operaciones que
# `genera_soluciones.R`, con la misma semilla, y sus `#>` son campos del
# JSON de soluciones: `verifica_bloques.py` los ejecuta y los contrasta,
# también con `--fuera`, que corre cada bloque solo y sin más datos que
# `entrega/datos/`. En Python, lo que no sortea nada da las mismas cifras; lo
# que sortea (E3 y E5) da otras parecidas —numpy y R no comparten
# generador—, y entonces se imprime la conclusión, que es la misma.
#
# El código se escribe tal cual, con «campo» donde va un valor del JSON.
# `codigo_ejercicio()` para el ensamblado si queda un «campo» sin rellenar.
def codigo_ejercicio(etiqueta, r_code, py_code, **campos):
    def rellena(s):
        for k, v in campos.items():
            s = s.replace(f"«{k}»", str(v))
        if "«" in s:
            sys.exit(f"PARADO: queda un campo sin rellenar en el código de «{etiqueta}»: "
                     f"{s[s.index('«'):s.index('«') + 30]!r}")
        return _html.escape(s.strip("\n"), quote=False)
    return tabs(etiqueta, rellena(r_code), rellena(py_code))


def _f5(x):
    return f"{float(x):.5f}"


_E = {k: S[f"e{k}"]["solucion"] for k in range(1, 12)}

# --- E1 -----------------------------------------------------------------
_c1 = _E[1]["continente"]
_z1 = _E[1]["zonas"]
CODIGO_E1 = codigo_ejercicio(
    "El ejercicio 1: el área de cada departamento en 3116, en 9377 y en su zona",
    r"""
library(sf)

mun <- st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)
ll <- st_transform(mun, 4326)
sf_use_s2(FALSE)                   # la referencia: el área sobre el elipsoide
dp <- mun$departamento
suma <- function(a) tapply(a, dp, sum)
ver <- suma(as.numeric(st_area(ll)))
err <- function(crs) 100 * (suma(as.numeric(st_area(st_transform(ll, crs)))) / ver - 1)
e3116 <- err(3116)
e9377 <- err(9377)
isla <- grepl("^Archip", names(ver))
resumen <- function(e) sprintf("peor %.5f | mediano %.5f", max(abs(e[!isla])), median(abs(e[!isla])))

# (a) y (b)
cat(sprintf("9377 se equivoca menos en %d de %d\n", sum(abs(e9377) < abs(e3116)), length(ver)))
cat("3116:", resumen(e3116), "\n")
cat("9377:", resumen(e9377), "\n")
#> 9377 se equivoca menos en «gana» de «n»
#> 3116: peor «p3» | mediano «m3»
#> 9377: peor «p9» | mediano «m9»

# (c) cada departamento en la zona de meridiano central más cercano
zonas <- 3114:3118
meridiano <- sapply(zonas, function(z)
  as.numeric(sub(".*\\+lon_0=([-0-9.]+) .*", "\\1", st_crs(z)$proj4string)))
lon_c <- sapply(split(st_geometry(ll), dp), function(g)
  st_coordinates(suppressWarnings(st_centroid(st_union(g))))[1])
zona <- zonas[apply(abs(outer(lon_c, meridiano, "-")), 1, which.min)]
ezona <- sapply(seq_along(ver), function(k) {
  a <- st_area(st_transform(ll[dp == names(ver)[k], ], zona[k]))
  100 * (sum(as.numeric(a)) / ver[k] - 1)
})
cat("por zona:", table(factor(zona, levels = zonas)), "\n")
cat("su zona:", resumen(ezona), "| gana a 9377 en", sum(abs(ezona) < abs(e9377)), "\n")
#> por zona: «por_zona»
#> su zona: peor «pz» | mediano «mz» | gana a 9377 en «gz»

# (d) el archipiélago
cat(sprintf("archipiélago: 3116 %.5f | 9377 %.5f | EPSG:%d %.5f\n",
            abs(e3116[isla]), abs(e9377[isla]), zona[isla], abs(ezona[isla])))
#> archipiélago: 3116 «i3» | 9377 «i9» | EPSG:«iz_cod» «iz»
""",
    r"""
import warnings
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import CRS, Geod

mun = gpd.read_file("entrega/datos/cap2_municipios.gpkg")
ll = mun.to_crs(4326)
dp = mun["departamento"].values
geod = Geod(ellps="WGS84")         # la referencia: el área sobre el elipsoide
ver = pd.Series([abs(geod.geometry_area_perimeter(g)[0]) for g in ll.geometry]).groupby(dp).sum()


def err(crs):
    return 100 * (ll.to_crs(crs).area.groupby(dp).sum() / ver - 1)


e3116, e9377 = err(3116), err(9377)
isla = ver.index.str.startswith("Archip")


def resumen(e):
    c = e[~isla].abs()
    return f"peor {c.max():.5f} | mediano {c.median():.5f}"


# (a) y (b)
print(f"9377 se equivoca menos en {(e9377.abs() < e3116.abs()).sum()} de {len(ver)}")
print("3116:", resumen(e3116))
print("9377:", resumen(e9377))
#> 9377 se equivoca menos en «gana» de «n»
#> 3116: peor «p3» | mediano «m3»
#> 9377: peor «p9» | mediano «m9»

# (c) cada departamento en la zona de meridiano central más cercano
zonas = np.array([3114, 3115, 3116, 3117, 3118])
meridiano = np.array([CRS(int(z)).to_dict()["lon_0"] for z in zonas])
with warnings.catch_warnings():
    warnings.simplefilter("ignore")            # el centroide en lon/lat, a sabiendas
    lon_c = ll.dissolve(by="departamento").geometry.centroid.x
zona = zonas[np.abs(lon_c.values[:, None] - meridiano).argmin(axis=1)]
ezona = pd.Series([100 * (ll[dp == d].to_crs(int(z)).area.sum() / ver[d] - 1)
                   for d, z in zip(lon_c.index, zona)], index=lon_c.index)
print("por zona:", *[int((zona == z).sum()) for z in zonas])
print("su zona:", resumen(ezona), "| gana a 9377 en", int((ezona.abs() < e9377.abs()).sum()))
#> por zona: «por_zona»
#> su zona: peor «pz» | mediano «mz» | gana a 9377 en «gz»

# (d) el archipiélago
k = ver.index[isla][0]
print(f"archipiélago: 3116 {abs(e3116[k]):.5f} | 9377 {abs(e9377[k]):.5f} | "
      f"EPSG:{zona[isla][0]} {abs(ezona[k]):.5f}")
#> archipiélago: 3116 «i3» | 9377 «i9» | EPSG:«iz_cod» «iz»
""",
    gana=_E[1]["gana_9377"], n=_E[1]["n_departamentos"],
    p3=_f5(_c1["peor_3116_pct"]), m3=_f5(_c1["mediano_3116_pct"]),
    p9=_f5(_c1["peor_9377_pct"]), m9=_f5(_c1["mediano_9377_pct"]),
    por_zona=" ".join(str(x) for x in _z1["n_departamentos"]),
    pz=_f5(_c1["peor_zona_pct"]), mz=_f5(_c1["mediano_zona_pct"]), gz=_E[1]["gana_zona"],
    i3=_f5(_E[1]["isla"]["err_3116_pct"]), i9=_f5(_E[1]["isla"]["err_9377_pct"]),
    iz_cod=_E[1]["isla"]["zona"], iz=_f5(_E[1]["isla"]["err_zona_pct"]))

# --- E2 -----------------------------------------------------------------
_r2 = _E[2]["radios"]
_a2 = _E[2]["alcance_m"]
CODIGO_E2 = codigo_ejercicio(
    "El ejercicio 2: el buffer en metros, el buffer en grados y el alcance real",
    r"""
library(sf)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
m <- st_transform(sedes, 9377)
ll <- st_transform(sedes, 4326)
vecinos <- function(b, p) lengths(st_intersects(b, p)) - 1L   # -1: la propia sede

for (r in c(200, 500, 1000)) {
  bien <- vecinos(st_buffer(st_geometry(m), r), st_geometry(m))
  sf_use_s2(FALSE)                                              # (b): s2 apagado
  grados <- vecinos(suppressWarnings(st_buffer(st_geometry(ll), (r / 1000) / 111.32)),
                    st_geometry(ll))
  sf_use_s2(TRUE)                                               # y sin apagarlo
  s2 <- vecinos(st_buffer(st_geometry(ll), (r / 1000) / 111.32), st_geometry(ll))
  cat(sprintf("%d m | cambian %d (de menos %d, de más %d) | sin apagar s2: %d\n", r,
              sum(grados != bien), sum(grados < bien), sum(grados > bien), sum(s2 != bien)))
}
#> 200 m | cambian «c200» (de menos «m200», de más «x200») | sin apagar s2: «s200»
#> 500 m | cambian «c500» (de menos «m500», de más «x500») | sin apagar s2: «s500»
#> 1000 m | cambian «c1000» (de menos «m1000», de más «x1000») | sin apagar s2: «s1000»

# Hasta dónde llega de verdad el buffer "de 500 m" en grados, sobre el elipsoide
sf_use_s2(FALSE)
xy <- st_coordinates(ll)
alcance <- function(lat) {
  lon <- mean(xy[, 1]); d <- 0.5 / 111.32
  p <- function(x, y) st_sfc(st_point(c(x, y)), crs = 4326)
  c(as.numeric(st_distance(p(lon, lat), p(lon, lat + d))),
    as.numeric(st_distance(p(lon, lat), p(lon + d, lat))))
}
cat(sprintf("Bogotá: %.5f y %.5f | Oslo: %.5f y %.5f\n", alcance(mean(xy[, 2]))[1],
            alcance(mean(xy[, 2]))[2], alcance(59.9139)[1], alcance(59.9139)[2]))
#> Bogotá: «nsb» y «eob» | Oslo: «nso» y «eoo»
""",
    r"""
import numpy as np
import geopandas as gpd
from pyproj import Geod

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
m = sedes.to_crs(9377).geometry
ll = sedes.to_crs(4326).geometry


def vecinos(buffers, puntos):
    # cuántos puntos caen en cada buffer, sin contar la propia sede
    i, _ = puntos.sindex.query(buffers, predicate="intersects")
    return np.bincount(i, minlength=len(buffers)) - 1


# shapely aproxima el círculo con 16 segmentos por cuadrante; GEOS en sf, con 30
for r in (200, 500, 1000):
    bien = vecinos(m.buffer(r, resolution=30), m)
    grados = vecinos(ll.buffer((r / 1000) / 111.32, resolution=30), ll)   # el plano lon/lat
    print(f"{r} m | cambian {(grados != bien).sum()} (de menos {(grados < bien).sum()}, "
          f"de más {(grados > bien).sum()})")
#> 200 m | cambian «c200» (de menos «m200», de más «x200»)
#> 500 m | cambian «c500» (de menos «m500», de más «x500»)
#> 1000 m | cambian «c1000» (de menos «m1000», de más «x1000»)

# Hasta dónde llega de verdad el buffer "de 500 m" en grados, sobre el elipsoide
geod = Geod(ellps="WGS84")
lon, d = ll.x.mean(), 0.5 / 111.32


def alcance(lat):
    return (geod.inv(lon, lat, lon, lat + d)[2], geod.inv(lon, lat, lon + d, lat)[2])


ns_b, eo_b = alcance(ll.y.mean())
ns_o, eo_o = alcance(59.9139)
print(f"Bogotá: {ns_b:.5f} y {eo_b:.5f} | Oslo: {ns_o:.5f} y {eo_o:.5f}")
#> Bogotá: «nsb» y «eob» | Oslo: «nso» y «eoo»
""",
    **{f"c{r['radio_m']}": r["n_cambian"] for r in _r2},
    **{f"m{r['radio_m']}": r["sentido"][0] for r in _r2},
    **{f"x{r['radio_m']}": r["sentido"][1] for r in _r2},
    **{f"s{r['radio_m']}": r["con_s2"][0] for r in _r2},
    nsb=_f5(_a2["ns_bogota"]), eob=_f5(_a2["eo_bogota"]), nso=_f5(_a2["ns_oslo"]), eoo=_f5(_a2["eo_oslo"]))

# --- E3 -----------------------------------------------------------------
_k3r, _k3d = _E[3]["real"], _E[3]["desplazado"]
CODIGO_E3 = codigo_ejercicio(
    "El ejercicio 3: la caja, el departamento y el municipio, en el caso real y con los rangos solapados",
    r"""
library(sf)

est <- st_transform(st_read("entrega/datos/taller1_estaciones.gpkg", quiet = TRUE), 4326)
dpt <- st_transform(st_read("entrega/datos/taller1_departamentos.gpkg", quiet = TRUE), 4326)
sf_use_s2(FALSE)                     # el plano lon/lat, como la caja
xy <- st_coordinates(est)
set.seed(2026)
malas <- sort(sample(nrow(xy), round(0.12 * nrow(xy))))
verdad <- seq_len(nrow(xy)) %in% malas
invierte <- function(m) { m[malas, ] <- m[malas, 2:1]; m }
normal <- function(x) tolower(chartr("áéíóúÁÉÍÓÚ", "aeiouAEIOU", x))

caja <- function(m, cj) !(m[, 1] >= cj[1] & m[, 1] <= cj[2] & m[, 2] >= cj[3] & m[, 2] <= cj[4])
dpto <- function(m, geom) {
  i <- st_intersects(st_as_sf(data.frame(m), coords = 1:2, crs = 4326), geom)
  !mapply(function(z, d) any(normal(dpt$shapeName[z]) == d), i, normal(est$departamento))
}
cuenta <- function(s, m, limpio) {
  a <- m; a[s, ] <- m[s, 2:1]                  # invertir las señaladas
  sprintf("VP %d FP %d FN %d | bien %d", sum(s & verdad), sum(s & !verdad),
          sum(!s & verdad), sum(rowSums(abs(a - limpio)) < 1e-9))
}

CAJA <- c(-82, -66.5, -4.5, 13.5)
sucio <- invierte(xy)
cat("(a) caja:", cuenta(caja(sucio, CAJA), sucio, xy), "\n")
cat("(b) departamento:", cuenta(dpto(sucio, st_geometry(dpt)), sucio, xy), "\n")
#> (a) caja: VP «rc_vp» FP «rc_fp» FN «rc_fn» | bien «rc_b»
#> (b) departamento: VP «rd_vp» FP «rd_fp» FN «rd_fn» | bien «rd_b»

# (c) todo desplazado en longitud hasta que los dos rangos se solapan
D <- round(mean(xy[, 2]) - mean(xy[, 1]))
xy_d <- xy
xy_d[, 1] <- xy_d[, 1] + D
geom_d <- st_geometry(dpt) + c(D, 0)
st_crs(geom_d) <- 4326
sucio_d <- invierte(xy_d)
cat("(c) D =", D, "\n")
cat("    caja:", cuenta(caja(sucio_d, CAJA + c(D, D, 0, 0)), sucio_d, xy_d), "\n")
cat("    departamento:", cuenta(dpto(sucio_d, geom_d), sucio_d, xy_d), "\n")
#> (c) D = «desp»
#>     caja: VP «dc_vp» FP «dc_fp» FN «dc_fn» | bien «dc_b»
#>     departamento: VP «dd_vp» FP «dd_fp» FN «dd_fn» | bien «dd_b»

# (d) la regla del municipio declarado, en el país desplazado
mun <- st_transform(st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE), 4326)
normal_m <- function(x) tolower(chartr("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunAEIOUUN", x))
clave <- paste(normal_m(est$municipio), normal_m(est$departamento), sep = "|")
clave_mun <- paste(normal_m(mun$municipio), normal_m(mun$departamento), sep = "|")
geom_m <- st_geometry(mun) + c(D, 0)
st_crs(geom_m) <- 4326
i <- st_intersects(st_as_sf(data.frame(sucio_d), coords = 1:2, crs = 4326), geom_m)
s_mun <- !mapply(function(z, k) any(clave_mun[z] == k), i, clave)
cat("(d) municipio:", cuenta(s_mun, sucio_d, xy_d), "\n")
cat("    FP por el nombre:", sum(s_mun & !verdad & !clave %in% clave_mun),
    "| por el punto:", sum(s_mun & !verdad & clave %in% clave_mun), "\n")
#> (d) municipio: VP «dm_vp» FP «dm_fp» FN «dm_fn» | bien «dm_b»
#>     FP por el nombre: «fpn» | por el punto: «fpf»
""",
    r"""
import numpy as np
import geopandas as gpd
from shapely import affinity

est = gpd.read_file("entrega/datos/taller1_estaciones.gpkg").to_crs(4326)
dpt = gpd.read_file("entrega/datos/taller1_departamentos.gpkg").to_crs(4326)
xy = np.column_stack([est.geometry.x, est.geometry.y])
# numpy y R no comparten generador: con la misma semilla salen OTRAS 43 filas,
# así que se imprime lo que concluye el ejercicio y no las cuentas de R.
rng = np.random.default_rng(2026)
malas = np.sort(rng.choice(len(xy), round(0.12 * len(xy)), replace=False))
verdad = np.isin(np.arange(len(xy)), malas)


def invierte(m):
    m = m.copy()
    m[malas] = m[malas][:, ::-1]
    return m


def normal(s):
    return s.lower().translate(str.maketrans("áéíóú", "aeiou"))


declarado = np.array([normal(d) for d in est["departamento"]])
nombres = np.array([normal(d) for d in dpt["shapeName"]])


def caja(m, cj):
    return ~((m[:, 0] >= cj[0]) & (m[:, 0] <= cj[1]) & (m[:, 1] >= cj[2]) & (m[:, 1] <= cj[3]))


def dpto(m, geom):
    pts = gpd.GeoSeries(gpd.points_from_xy(m[:, 0], m[:, 1]), crs=4326)
    i_pt, i_pol = geom.sindex.query(pts, predicate="intersects")
    dentro = np.zeros(len(m), bool)
    dentro[i_pt[nombres[i_pol] == declarado[i_pt]]] = True
    return ~dentro


CAJA = np.array([-82, -66.5, -4.5, 13.5])
sucio = invierte(xy)
s_caja, s_dpto = caja(sucio, CAJA), dpto(sucio, dpt.geometry)
print("(a) la caja las ve todas, sin falsos positivos:", bool((s_caja == verdad).all()))
print("(b) el departamento las ve todas:", bool(s_dpto[verdad].all()),
      "| y señala filas buenas:", bool(s_dpto[~verdad].any()))
#> (a) la caja las ve todas, sin falsos positivos: True
#> (b) el departamento las ve todas: True | y señala filas buenas: True

# (c) todo desplazado en longitud hasta que los dos rangos se solapan
D = round(xy[:, 1].mean() - xy[:, 0].mean())
xy_d = xy + [D, 0]
geom_d = dpt.geometry.apply(lambda g: affinity.translate(g, xoff=D))
sucio_d = invierte(xy_d)
sd_caja = caja(sucio_d, CAJA + [D, D, 0, 0])
sd_dpto = dpto(sucio_d, gpd.GeoSeries(geom_d, crs=4326))
print("(c) la caja deja pasar la mayoría:", bool((~sd_caja[verdad]).mean() > 0.5))
print("    el departamento ve la mayoría:", bool(sd_dpto[verdad].mean() > 0.5))
#> (c) la caja deja pasar la mayoría: True
#>     el departamento ve la mayoría: True

# (d) la regla del municipio declarado, en el país desplazado
mun = gpd.read_file("entrega/datos/cap2_municipios.gpkg").to_crs(4326)
sin_tildes = str.maketrans("áéíóúüñ", "aeiouun")


def claves(municipios, departamentos):
    return np.array([f"{m.lower().translate(sin_tildes)}|{d.lower().translate(sin_tildes)}"
                     for m, d in zip(municipios, departamentos)])


clave = claves(est["municipio"], est["departamento"])
clave_mun = claves(mun["municipio"], mun["departamento"])
geom_m = gpd.GeoSeries(mun.geometry.apply(lambda g: affinity.translate(g, xoff=D)), crs=4326)
pts = gpd.GeoSeries(gpd.points_from_xy(sucio_d[:, 0], sucio_d[:, 1]), crs=4326)
i_pt, i_pol = geom_m.sindex.query(pts, predicate="intersects")
dentro = np.zeros(len(xy), bool)
dentro[i_pt[clave_mun[i_pol] == clave[i_pt]]] = True
s_mun = ~dentro
# Con el sorteo de numpy puede escaparse alguna: la que, invertida, cae dentro de su propio
# municipio, por debajo de la escala de esta regla.
print("(d) el municipio caza la mayoría de las que el departamento deja pasar:",
      bool(s_mun[verdad & ~sd_dpto].mean() > 0.5))
print("    y señala más filas buenas que él:", bool((s_mun & ~verdad).sum() > (sd_dpto & ~verdad).sum()))
#> (d) el municipio caza la mayoría de las que el departamento deja pasar: True
#>     y señala más filas buenas que él: True
""",
    rc_vp=_k3r["caja"][0], rc_fp=_k3r["caja"][1], rc_fn=_k3r["caja"][2], rc_b=_k3r["bien"][0],
    rd_vp=_k3r["departamento"][0], rd_fp=_k3r["departamento"][1], rd_fn=_k3r["departamento"][2],
    rd_b=_k3r["bien"][1], desp=_E[3]["desplazamiento_grados"],
    dc_vp=_k3d["caja"][0], dc_fp=_k3d["caja"][1], dc_fn=_k3d["caja"][2], dc_b=_k3d["bien"][0],
    dd_vp=_k3d["departamento"][0], dd_fp=_k3d["departamento"][1], dd_fn=_k3d["departamento"][2],
    dd_b=_k3d["bien"][1],
    dm_vp=_k3d["municipio"][0], dm_fp=_k3d["municipio"][1], dm_fn=_k3d["municipio"][2],
    dm_b=_k3d["bien_municipio"], fpn=_E[3]["municipio"]["fp_nombre"], fpf=_E[3]["municipio"]["fp_fuera"])

# --- E4 -----------------------------------------------------------------
_u4 = {u["umbral_km"]: u for u in _E[4]["umbrales"]}
_kg4 = _E[4]["km_por_grado"]
CODIGO_E4 = codigo_ejercicio(
    "El ejercicio 4: el vecino más próximo y el umbral, en grados y sobre el elipsoide",
    r"""
library(sf)

est <- st_transform(st_read("entrega/datos/taller1_estaciones.gpkg", quiet = TRUE), 4326)
xy <- st_coordinates(est)
sf_use_s2(FALSE)                                  # la geodésica, sobre el elipsoide
D_real <- matrix(as.numeric(st_distance(est)), nrow(xy))
D_grad <- as.matrix(dist(xy))                     # la euclídea sobre los grados
diag(D_real) <- Inf
diag(D_grad) <- Inf
cat("vecino más próximo cambiado:",
    sum(apply(D_grad, 1, which.min) != apply(D_real, 1, which.min)), "\n")
#> vecino más próximo cambiado: «nn»

arriba <- upper.tri(D_real)
for (km in c(25, 50, 100, 200)) {
  g <- D_grad[arriba] <= km / 111.32
  r <- D_real[arriba] <= km * 1000
  cat(sprintf("%d km: discrepan %d (fuera %d, de más %d)\n", km, sum(g != r), sum(!g & r), sum(g & !r)))
}
#> 25 km: discrepan «d25» (fuera «f25», de más «x25»)
#> 50 km: discrepan «d50» (fuera «f50», de más «x50»)
#> 100 km: discrepan «d100» (fuera «f100», de más «x100»)
#> 200 km: discrepan «d200» (fuera «f200», de más «x200»)

km_grado <- (D_real[arriba] / 1000) / D_grad[arriba]
cat(sprintf("km por grado: %.5f, %.5f y %.5f\n", min(km_grado), median(km_grado), max(km_grado)))
cat("a 200 km, convirtiendo con la mediana:",
    sum((D_grad[arriba] <= 200 / median(km_grado)) != (D_real[arriba] <= 200 * 1000)), "\n")
#> km por grado: «kmin», «kmed» y «kmax»
#> a 200 km, convirtiendo con la mediana: «v200»
""",
    r"""
import numpy as np
import geopandas as gpd
from pyproj import Geod

est = gpd.read_file("entrega/datos/taller1_estaciones.gpkg").to_crs(4326)
lon, lat = est.geometry.x.values, est.geometry.y.values
n = len(lon)
i, j = np.triu_indices(n, k=1)                   # cada par una vez
d_real = Geod(ellps="WGS84").inv(lon[i], lat[i], lon[j], lat[j])[2]   # el elipsoide
d_grad = np.hypot(lon[i] - lon[j], lat[i] - lat[j])                    # los grados


def vecino(d):
    m = np.full((n, n), np.inf)
    m[i, j] = m[j, i] = d
    return m.argmin(axis=1)


print("vecino más próximo cambiado:", int((vecino(d_grad) != vecino(d_real)).sum()))
#> vecino más próximo cambiado: «nn»

for km in (25, 50, 100, 200):
    g, r = d_grad <= km / 111.32, d_real <= km * 1000
    print(f"{km} km: discrepan {(g != r).sum()} (fuera {(~g & r).sum()}, de más {(g & ~r).sum()})")
#> 25 km: discrepan «d25» (fuera «f25», de más «x25»)
#> 50 km: discrepan «d50» (fuera «f50», de más «x50»)
#> 100 km: discrepan «d100» (fuera «f100», de más «x100»)
#> 200 km: discrepan «d200» (fuera «f200», de más «x200»)

km_grado = (d_real / 1000) / d_grad
med = np.median(km_grado)
print(f"km por grado: {km_grado.min():.5f}, {med:.5f} y {km_grado.max():.5f}")
print("a 200 km, convirtiendo con la mediana:", int(((d_grad <= 200 / med) != (d_real <= 200 * 1000)).sum()))
#> km por grado: «kmin», «kmed» y «kmax»
#> a 200 km, convirtiendo con la mediana: «v200»
""",
    nn=_E[4]["n_cambia_vecino"],
    **{f"d{k}": u["discrepan"] for k, u in _u4.items()},
    **{f"f{k}": u["sentido"][0] for k, u in _u4.items()},
    **{f"x{k}": u["sentido"][1] for k, u in _u4.items()},
    kmin=_f5(_kg4["rango"][0]), kmed=_f5(_kg4["mediana"]), kmax=_f5(_kg4["rango"][1]),
    v200=_u4[200]["variantes"][0])

# --- E5 -----------------------------------------------------------------
_e5 = _E[5]
CODIGO_E5 = codigo_ejercicio(
    "El ejercicio 5: el barrido de sigma, la bisección y el redondeo a decimales",
    r"""
library(sf)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)   # en EPSG:9377
loc <- st_read("entrega/datos/taller2_localidades.gpkg", quiet = TRUE)
xy <- st_coordinates(sedes)
verdad <- st_join(sedes["dane_sede"], loc["cod_loca"], join = st_within)$cod_loca
mal <- function(nueva) mean((is.na(verdad) != is.na(nueva)) |
                              (!is.na(verdad) & !is.na(nueva) & verdad != nueva))
tasa <- function(sigma, nrep = 40L) mean(vapply(seq_len(nrep), function(k) {
  p <- st_as_sf(data.frame(x = xy[, 1] + rnorm(nrow(xy), 0, sigma),
                           y = xy[, 2] + rnorm(nrow(xy), 0, sigma)),
                coords = c("x", "y"), crs = st_crs(sedes))
  mal(st_join(p, loc["cod_loca"], join = st_within)$cod_loca)
}, numeric(1)))

set.seed(2026)
rejilla <- c(10, 25, 50, 75, 100, 150, 250)
tasas <- vapply(rejilla, tasa, numeric(1))
cat("tasas (%):", sprintf("%.2f", 100 * tasas), "\n")
#> tasas (%): «tasas»
lo <- max(rejilla[tasas <= 0.01]); hi <- min(rejilla[tasas > 0.01])
for (i in 1:8) {                                   # bisección entre los dos nodos
  mid <- (lo + hi) / 2
  if (tasa(mid) <= 0.01) lo <- mid else hi <- mid
}
cat(sprintf("sigma donde se detiene la bisección: %.5f m\n", lo))
#> sigma donde se detiene la bisección: «sigma» m

# En decimales de coordenada: redondear lon y lat y volver a asignar
ll <- st_coordinates(st_transform(sedes, 4326))
for (d in c(2, 3, 4)) {
  p <- st_transform(st_as_sf(data.frame(x = round(ll[, 1], d), y = round(ll[, 2], d)),
                             coords = c("x", "y"), crs = 4326), st_crs(sedes))
  cat(sprintf("%d decimales: %.5f %%\n", d, 100 * mal(st_join(p, loc["cod_loca"], join = st_within)$cod_loca)))
}
#> 2 decimales: «r2» %
#> 3 decimales: «r3» %
#> 4 decimales: «r4» %
""",
    r"""
import numpy as np
import pandas as pd
import geopandas as gpd

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")           # en EPSG:9377
loc = gpd.read_file("entrega/datos/taller2_localidades.gpkg")


def asigna(puntos):
    # la localidad de cada punto, o None si no cae en ninguna
    j = gpd.sjoin(gpd.GeoDataFrame(geometry=puntos, crs=sedes.crs), loc[["cod_loca", "geometry"]],
                  how="left", predicate="within")
    return j.groupby(level=0)["cod_loca"].first().reindex(range(len(puntos))).values


verdad = asigna(sedes.geometry.values)


def mal(nueva):
    a, b = pd.Series(verdad), pd.Series(nueva)
    return float(((a.isna() != b.isna()) | (a.notna() & b.notna() & (a != b))).mean())


# El ruido: numpy no reproduce los números de R, así que se imprime la conclusión.
rng = np.random.default_rng(2026)
x, y = sedes.geometry.x.values, sedes.geometry.y.values


def tasa(sigma, nrep=40):
    return np.mean([mal(asigna(gpd.points_from_xy(x + rng.normal(0, sigma, len(x)),
                                                  y + rng.normal(0, sigma, len(y)))))
                    for _ in range(nrep)])


print("con 50 m se cumple el 1 % y con 75 m no:", bool(tasa(50) <= 0.01 < tasa(75)))
#> con 50 m se cumple el 1 % y con 75 m no: True

# En decimales de coordenada, sin azar: las mismas cifras que en R
ll = sedes.to_crs(4326).geometry
for d in (2, 3, 4):
    p = gpd.GeoSeries(gpd.points_from_xy(ll.x.round(d), ll.y.round(d)), crs=4326).to_crs(sedes.crs)
    print(f"{d} decimales: {100 * mal(asigna(p.values)):.5f} %")
#> 2 decimales: «r2» %
#> 3 decimales: «r3» %
#> 4 decimales: «r4» %
""",
    tasas=" ".join(f"{t:.2f}" for t in _e5["tasa_pct"]), sigma=_f5(_e5["sigma_max_m"]),
    r2=_f5(_e5["redondeo"]["tasa_pct"][0]), r3=_f5(_e5["redondeo"]["tasa_pct"][1]),
    r4=_f5(_e5["redondeo"]["tasa_pct"][2]))

# --- E6 -----------------------------------------------------------------
_d6 = _E[6]["d4218_m"]
CODIGO_E6 = codigo_ejercicio(
    "El ejercicio 6: el datum Bogotá 1975 leído como WGS84, y MAGNA-SIRGAS",
    r"""
library(sf)

est <- st_transform(st_read("entrega/datos/taller1_estaciones.gpkg", quiet = TRUE), 4326)
dpt <- st_transform(st_read("entrega/datos/taller1_departamentos.gpkg", quiet = TRUE), 4326)
sf_use_s2(FALSE)                                  # las distancias, sobre el elipsoide
mal_leida <- function(destino) {
  b <- st_transform(st_geometry(est), destino)
  st_set_crs(st_set_crs(b, NA), 4326)             # la etiqueta equivocada
}
d4218 <- as.numeric(st_distance(st_geometry(est), mal_leida(4218), by_element = TRUE))
d4686 <- as.numeric(st_distance(st_geometry(est), mal_leida(4686), by_element = TRUE))
cat(sprintf("4218: media %.5f | mínimo %.5f | máximo %.5f\n", mean(d4218), min(d4218), max(d4218)))
cat(est$estacion[which.min(d4218)], "|", est$estacion[which.max(d4218)], "\n")
cat(sprintf("4686: máximo %.5f\n", max(d4686)))
#> 4218: media «med» | mínimo «min» | máximo «max»
#> «est_min» | «est_max»
#> 4686: máximo «m4686»

# (c) el departamento de cada estación, antes y después del error
dpto <- function(g) vapply(st_intersects(g, dpt), function(z)
  if (length(z)) dpt$shapeName[z[1]] else NA_character_, "")
antes <- dpto(st_geometry(est))
despues <- dpto(mal_leida(4218))
cambia <- xor(is.na(antes), is.na(despues)) | (!is.na(antes) & !is.na(despues) & antes != despues)
cat("fuera de todo polígono sin el error:", sum(is.na(antes)), "| cambian:", sum(cambia),
    "| salen:", sum(cambia & is.na(despues)), "\n")
#> fuera de todo polígono sin el error: «fuera» | cambian: «cambian» | salen: «salen»
""",
    r"""
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod, Transformer

est = gpd.read_file("entrega/datos/taller1_estaciones.gpkg").to_crs(4326)
dpt = gpd.read_file("entrega/datos/taller1_departamentos.gpkg").to_crs(4326)
lon, lat = est.geometry.x.values, est.geometry.y.values
geod = Geod(ellps="WGS84")


def mal_leida(destino):
    # las coordenadas en el otro datum, que luego se leen como si fueran WGS84
    return Transformer.from_crs(4326, destino, always_xy=True).transform(lon, lat)


x18, y18 = mal_leida(4218)
d4218 = geod.inv(lon, lat, x18, y18)[2]
d4686 = geod.inv(lon, lat, *mal_leida(4686))[2]
print(f"4218: media {d4218.mean():.5f} | mínimo {d4218.min():.5f} | máximo {d4218.max():.5f}")
print(est["estacion"].iloc[d4218.argmin()], "|", est["estacion"].iloc[d4218.argmax()])
print(f"4686: máximo {d4686.max():.5f}")
#> 4218: media «med» | mínimo «min» | máximo «max»
#> «est_min» | «est_max»
#> 4686: máximo «m4686»


# (c) el departamento de cada estación, antes y después del error
def dpto(x, y):
    pts = gpd.GeoSeries(gpd.points_from_xy(x, y), crs=4326)
    i_pt, i_pol = dpt.sindex.query(pts, predicate="intersects")
    primero = pd.Series(i_pol, index=i_pt).groupby(level=0).min()   # el primer polígono, como en R
    sale = np.full(len(x), None, dtype=object)
    sale[primero.index] = dpt["shapeName"].values[primero.values]
    return sale


antes, despues = dpto(lon, lat), dpto(x18, y18)
cambia = np.array([a != b for a, b in zip(antes, despues)])
print("fuera de todo polígono sin el error:", sum(a is None for a in antes), "| cambian:", int(cambia.sum()),
      "| salen:", int(sum(c and d is None for c, d in zip(cambia, despues))))
#> fuera de todo polígono sin el error: «fuera» | cambian: «cambian» | salen: «salen»
""",
    med=_f5(_d6["media"]), min=_f5(_d6["min"]), max=_f5(_d6["max"]),
    est_min=_d6["estacion_min"], est_max=_d6["estacion_max"], m4686=_f5(_E[6]["d4686_max_m"]),
    fuera=_E[6]["fuera_antes"], cambian=_E[6]["cambian"]["n"], salen=_E[6]["cambian"]["fuera"])

# --- E7 -----------------------------------------------------------------
_e7 = _E[7]
CODIGO_E7 = codigo_ejercicio(
    "El ejercicio 7: el vecino más próximo de cada sede con cuatro medidas de distancia",
    r"""
library(sf)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)   # en EPSG:9377
ll <- st_transform(sedes, 4326)
n <- nrow(sedes)
mat <- function(x) { m <- matrix(as.numeric(x), n); diag(m) <- Inf; m }
sf_use_s2(FALSE); D_elip <- mat(st_distance(ll))   # la referencia
sf_use_s2(TRUE);  D_esf <- mat(st_distance(ll))    # la esfera de s2
D_9377 <- mat(st_distance(sedes))
D_grad <- mat(as.matrix(dist(st_coordinates(ll))))
vecino <- function(D) apply(D, 1, which.min)
v <- lapply(list(esfera = D_esf, epsg9377 = D_9377, grados = D_grad), vecino)
cat("cambian:", sapply(v, function(x) sum(x != vecino(D_elip))), "\n")
#> cambian: «c_esf» «c_9377» «c_grad»

media <- function(D) mean(D[cbind(seq_len(n), vecino(D))])
cat(sprintf("distancia media al vecino: %.5f | %.5f | %.5f | %.5f\n", media(D_elip), media(D_esf),
            media(D_9377), media(D_grad) * 111320))
#> distancia media al vecino: «m_elip» | «m_esf» | «m_9377» | «m_grad»

# (c) un tramo este-oeste entre uno norte-sur, con cada medida, dividido por el del elipsoide
c0 <- colMeans(st_coordinates(ll))
tramo <- function(dx, dy) st_sfc(st_point(c0), st_point(c0 + c(dx, dy)), crs = 4326)
eo_ns <- function(f) f(tramo(0.01, 0)) / f(tramo(0, 0.01))
elip <- function(t) { sf_use_s2(FALSE); as.numeric(st_distance(t[1], t[2])) }
esf <- function(t) { sf_use_s2(TRUE); as.numeric(st_distance(t[1], t[2])) }
plano <- function(t) { p <- st_transform(t, 9377); as.numeric(st_distance(p[1], p[2])) }
grad <- function(t) sqrt(sum(diff(st_coordinates(t)[, 1:2])^2))
cat(sprintf("anisotropía: %.5f | %.5f | %.5f\n", eo_ns(esf) / eo_ns(elip),
            eo_ns(plano) / eo_ns(elip), eo_ns(grad) / eo_ns(elip)))
#> anisotropía: «a_esf» | «a_9377» | «a_grad»
""",
    r"""
import numpy as np
import geopandas as gpd
from pyproj import Geod

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")           # en EPSG:9377
ll = sedes.to_crs(4326).geometry
lon, lat = ll.x.values, ll.y.values
x, y = sedes.geometry.x.values, sedes.geometry.y.values
n = len(lon)
i, j = np.triu_indices(n, k=1)
geod = Geod(ellps="WGS84")


def esfera(lo1, la1, lo2, la2):
    # gran círculo sobre una esfera (haversine); el radio no cambia ningún orden
    lo1, la1, lo2, la2 = map(np.radians, (lo1, la1, lo2, la2))
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * np.arcsin(np.sqrt(h))


d = {"elipsoide": geod.inv(lon[i], lat[i], lon[j], lat[j])[2],
     "esfera": esfera(lon[i], lat[i], lon[j], lat[j]),
     "9377": np.hypot(x[i] - x[j], y[i] - y[j]),
     "grados": np.hypot(lon[i] - lon[j], lat[i] - lat[j])}


def matriz(v):
    m = np.full((n, n), np.inf)
    m[i, j] = m[j, i] = v
    return m


M = {k: matriz(v) for k, v in d.items()}
vecino = {k: m.argmin(axis=1) for k, m in M.items()}
print("cambian:", *[int((vecino[k] != vecino["elipsoide"]).sum()) for k in ("esfera", "9377", "grados")])
#> cambian: «c_esf» «c_9377» «c_grad»

media = {k: M[k][np.arange(n), vecino[k]].mean() for k in M}
print(f"distancia media al vecino: {media['elipsoide']:.5f} | {media['9377']:.5f} | "
      f"{media['grados'] * 111320:.5f}")
#> distancia media al vecino: «m_elip» | «m_9377» | «m_grad»

# (c) un tramo este-oeste entre uno norte-sur, con cada medida, dividido por el del elipsoide
c0, h = (lon.mean(), lat.mean()), 0.01
from pyproj import Transformer
a9377 = Transformer.from_crs(4326, 9377, always_xy=True)


def eo_ns(f):
    return f(c0[0], c0[1], c0[0] + h, c0[1]) / f(c0[0], c0[1], c0[0], c0[1] + h)


def plano(lo1, la1, lo2, la2):
    (x1, x2), (y1, y2) = a9377.transform([lo1, lo2], [la1, la2])
    return np.hypot(x2 - x1, y2 - y1)


elip = eo_ns(lambda *p: geod.inv(*p)[2])
print(f"anisotropía: {eo_ns(esfera) / elip:.5f} | {eo_ns(plano) / elip:.5f} | "
      f"{eo_ns(lambda a, b, c, e: np.hypot(c - a, e - b)) / elip:.5f}")
#> anisotropía: «a_esf» | «a_9377» | «a_grad»
""",
    c_esf=_e7["cambian"]["esfera"], c_9377=_e7["cambian"]["epsg9377"], c_grad=_e7["cambian"]["grados"],
    m_elip=_f5(_e7["d_vecino_media_m"]["elipsoide"]), m_esf=_f5(_e7["d_vecino_media_m"]["esfera"]),
    m_9377=_f5(_e7["d_vecino_media_m"]["epsg9377"]), m_grad=_f5(_e7["d_vecino_media_m"]["grados"]),
    a_esf=_f5(_e7["anisotropia"]["esfera"]), a_9377=_f5(_e7["anisotropia"]["epsg9377"]),
    a_grad=_f5(_e7["anisotropia"]["grados"]))

# --- E8 -----------------------------------------------------------------
_e8 = _E[8]
CODIGO_E8 = codigo_ejercicio(
    "El ejercicio 8: la razón entre el área proyectada y la geodésica, departamento a departamento",
    r"""
library(sf)

mun <- st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)
ll <- st_transform(mun, 4326)
sf_use_s2(FALSE)                                 # la referencia: el elipsoide
dp <- mun$departamento
ref <- tapply(as.numeric(st_area(ll)), dp, sum)
crs <- c(mercator = "EPSG:3857", magna = "EPSG:9377", equal_earth = "EPSG:8857",
         robinson = "ESRI:54030",
         azimutal = "+proj=aeqd +lat_0=4.711 +lon_0=-74.0721 +ellps=WGS84 +units=m +no_defs")
razon <- sapply(crs, function(cr) tapply(as.numeric(st_area(st_transform(ll, cr))), dp, sum) / ref)
cat("mediana:", sprintf("%.5f", apply(razon, 2, median)), "\n")
cat("mayor entre menor:", sprintf("%.5f", apply(razon, 2, max) / apply(razon, 2, min)), "\n")
cat(sprintf("Equal Earth: de %.5f a %.5f\n", min(razon[, "equal_earth"]), max(razon[, "equal_earth"])))
#> mediana: «med»
#> mayor entre menor: «sep»
#> Equal Earth: de «ee_min» a «ee_max»
""",
    r"""
import geopandas as gpd
import pandas as pd
from pyproj import Geod

mun = gpd.read_file("entrega/datos/cap2_municipios.gpkg")
ll = mun.to_crs(4326)
dp = mun["departamento"].values
geod = Geod(ellps="WGS84")                       # la referencia: el elipsoide
ref = pd.Series([abs(geod.geometry_area_perimeter(g)[0]) for g in ll.geometry]).groupby(dp).sum()
crs = {"mercator": "EPSG:3857", "magna": "EPSG:9377", "equal_earth": "EPSG:8857",
       "robinson": "ESRI:54030",
       "azimutal": "+proj=aeqd +lat_0=4.711 +lon_0=-74.0721 +ellps=WGS84 +units=m +no_defs"}
razon = pd.DataFrame({k: ll.to_crs(c).area.groupby(dp).sum() / ref for k, c in crs.items()})
print("mediana:", *[f"{v:.5f}" for v in razon.median()])
print("mayor entre menor:", *[f"{v:.5f}" for v in razon.max() / razon.min()])
print(f"Equal Earth: de {razon['equal_earth'].min():.5f} a {razon['equal_earth'].max():.5f}")
#> mediana: «med»
#> mayor entre menor: «sep»
#> Equal Earth: de «ee_min» a «ee_max»
""",
    med=" ".join(_f5(v) for v in _e8["razon_mediana"]), sep=" ".join(_f5(v) for v in _e8["mayor_entre_menor"]),
    ee_min=_f5(_e8["equal_earth"]["min"]), ee_max=_f5(_e8["equal_earth"]["max"]))

# --- E9 -----------------------------------------------------------------
_e9 = _E[9]
_f9 = _e9["formatos"]
CODIGO_E9 = codigo_ejercicio(
    "El ejercicio 9: las sedes en shapefile, GeoPackage y GeoJSON, de ida y vuelta",
    r"""
library(sf)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
cols <- setdiff(names(sedes), attr(sedes, "sf_column"))
texto <- cols[sapply(cols, function(cl) is.character(sedes[[cl]]))]
logicas <- cols[sapply(cols, function(cl) is.logical(sedes[[cl]]))]
dir <- tempfile(); dir.create(dir)
st_write(sedes, file.path(dir, "sedes.shp"), quiet = TRUE)        # sf avisa al abreviar
st_write(sedes, file.path(dir, "sedes.gpkg"), quiet = TRUE)
st_write(sedes, file.path(dir, "sedes.geojson"), quiet = TRUE)
gdal_utils("vectortranslate", "entrega/datos/taller2_sedes.gpkg", file.path(dir, "gdal.shp"),
           options = c("-lco", "ENCODING=UTF-8"), quiet = TRUE)    # (e) GDAL con UTF-8

vuelta <- function(f) {
  r <- st_read(file.path(dir, f), quiet = TRUE)
  nm <- setdiff(names(r), attr(r, "sf_column"))
  distintos <- sum(sapply(texto, function(cl) {
    a <- r[[nm[match(cl, cols)]]]; b <- sedes[[cl]]
    sum(xor(is.na(a), is.na(b)) | (!is.na(a) & !is.na(b) & a != b))
  }))
  sprintf("%s: nombres %d | lógicas %s | NA de estrato %d | textos distintos %d", f,
          sum(nm != cols), class(r[[nm[match(logicas[1], cols)]]])[1],
          sum(is.na(r[[nm[match("estrato", cols)]]])), distintos)
}
for (f in c("sedes.shp", "sedes.gpkg", "sedes.geojson", "gdal.shp")) cat(vuelta(f), "\n")
#> sedes.shp: nombres «n_shp» | lógicas integer | NA de estrato «na» | textos distintos «t_shp»
#> sedes.gpkg: nombres «n_gpkg» | lógicas logical | NA de estrato «na» | textos distintos «t_gpkg»
#> sedes.geojson: nombres «n_geojson» | lógicas logical | NA de estrato «na» | textos distintos «t_geojson»
#> gdal.shp: nombres «n_gdal» | lógicas integer | NA de estrato «na» | textos distintos «t_gdal»

partes <- list.files(dir, "^sedes\\.(shp|shx|dbf|prj|cpg)$", full.names = TRUE)
cat("bytes:", sum(file.size(partes)), file.size(file.path(dir, "sedes.gpkg")),
    file.size(file.path(dir, "sedes.geojson")), "\n")
#> bytes: «b_shp» «b_gpkg» «b_geojson»
""",
    r"""
import pathlib
import tempfile
import warnings
import geopandas as gpd

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
cols = [c for c in sedes.columns if c != "geometry"]
texto = [c for c in cols if sedes[c].dtype == object]
d = pathlib.Path(tempfile.mkdtemp())
with warnings.catch_warnings():
    warnings.simplefilter("ignore")              # GDAL avisa de los nombres que corta
    for f in ("sedes.shp", "sedes.gpkg", "sedes.geojson"):
        sedes.to_file(d / f)


def vuelta(f):
    r = gpd.read_file(d / f)
    nm = [c for c in r.columns if c != "geometry"]
    distintos = sum(int(((r[nm[cols.index(c)]] != sedes[c]) & sedes[c].notna()).sum()) for c in texto)
    return (f"{f}: nombres {sum(a != b for a, b in zip(nm, cols))} | "
            f"NA de estrato {int(r[nm[cols.index('estrato')]].isna().sum())} | textos distintos {distintos}")


for f in ("sedes.shp", "sedes.gpkg", "sedes.geojson"):
    print(vuelta(f))
#> sedes.shp: nombres «n_gdal» | NA de estrato «na» | textos distintos «t_gdal»
#> sedes.gpkg: nombres «n_gpkg» | NA de estrato «na» | textos distintos «t_gpkg»
#> sedes.geojson: nombres «n_geojson» | NA de estrato «na» | textos distintos «t_geojson»

shp = sum(p.stat().st_size for p in d.glob("sedes.*") if p.suffix in (".shp", ".shx", ".dbf", ".prj", ".cpg"))
print("el shapefile es el más pesado:", shp > max((d / "sedes.gpkg").stat().st_size,
                                                  (d / "sedes.geojson").stat().st_size))
#> el shapefile es el más pesado: True
""",
    n_shp=_f9["shp"]["cambiados"], n_gpkg=_f9["gpkg"]["cambiados"], n_geojson=_f9["geojson"]["cambiados"],
    n_gdal=_f9["gdal"]["cambiados"], na=_e9["na_estrato"],
    t_shp=_f9["shp"]["valores_rotos"], t_gpkg=_f9["gpkg"]["valores_rotos"],
    t_geojson=_f9["geojson"]["valores_rotos"], t_gdal=_f9["gdal"]["valores_rotos"],
    b_shp=_e9["bytes"]["shp"], b_gpkg=_e9["bytes"]["gpkg"], b_geojson=_e9["bytes"]["geojson"])

# --- E10 ----------------------------------------------------------------
_e10 = _E[10]
CODIGO_E10 = codigo_ejercicio(
    "El ejercicio 10: la matriz DE-9IM de cada par de localidades",
    r"""
library(sf)

loc <- st_read("entrega/datos/taller2_localidades.gpkg", quiet = TRUE)
arriba <- upper.tri(diag(nrow(loc)))
R <- st_relate(loc, loc)
tb <- table(R[arriba])
tb <- tb[order(-as.integer(tb), names(tb))]          # cuenta, y a empate la cadena
cat(sprintf("%s %d", names(tb), as.integer(tb)), sep = "\n")
#> «tabla_py»
cuenta <- function(m) sum(m[arriba])
cat("F***1****:", cuenta(st_relate(loc, loc, pattern = "F***1****", sparse = FALSE)),
    "| st_touches:", cuenta(st_touches(loc, loc, sparse = FALSE)),
    "| st_overlaps:", cuenta(st_overlaps(loc, loc, sparse = FALSE)),
    "| st_intersects:", cuenta(st_intersects(loc, loc, sparse = FALSE)), "\n")
#> F***1****: «linea» | st_touches: «touches» | st_overlaps: «solapan» | st_intersects: «corta»

s <- which(st_overlaps(loc, loc, sparse = FALSE) & arriba, arr.ind = TRUE)
s <- s[order(s[, 1]), , drop = FALSE]
for (k in seq_len(nrow(s))) {
  a <- st_area(st_intersection(st_geometry(loc)[s[k, 1]], st_geometry(loc)[s[k, 2]]))
  cat(sprintf("%s y %s: %.5f mm²\n", loc$localidad[s[k, 1]], loc$localidad[s[k, 2]], 1e6 * as.numeric(a)))
}
#> «solape_1»
#> «solape_2»
""",
    r"""
import collections
import itertools
import geopandas as gpd

loc = gpd.read_file("entrega/datos/taller2_localidades.gpkg")
g = list(loc.geometry)
pares = list(itertools.combinations(range(len(g)), 2))
matrices = collections.Counter(g[i].relate(g[j]) for i, j in pares)
for m, k in sorted(matrices.items(), key=lambda t: (-t[1], t[0])):   # cuenta, y a empate la cadena
    print(m, k)
#> «tabla_py»
print("F***1****:", sum(g[i].relate_pattern(g[j], "F***1****") for i, j in pares),
      "| touches:", sum(g[i].touches(g[j]) for i, j in pares),
      "| overlaps:", sum(g[i].overlaps(g[j]) for i, j in pares),
      "| intersects:", sum(g[i].intersects(g[j]) for i, j in pares))
#> F***1****: «linea» | touches: «touches» | overlaps: «solapan» | intersects: «corta»

for i, j in pares:
    if g[i].overlaps(g[j]):
        print(f"{loc['localidad'][i]} y {loc['localidad'][j]}: {1e6 * g[i].intersection(g[j]).area:.5f} mm²")
#> «solape_1»
#> «solape_2»
""",
    tabla_py="\n#> ".join(f"{m} {k}" for m, k in _e10["matrices"].items()),
    linea=_e10["tocan_linea"], touches=_e10["touches"], solapan=_e10["solapan"]["n"], corta=_e10["intersects"],
    solape_1=f"{_e10['solapan']['pares'][0][0]} y {_e10['solapan']['pares'][0][1]}: {_f5(_e10['solapan']['area_mm2'][0])} mm²",
    solape_2=f"{_e10['solapan']['pares'][1][0]} y {_e10['solapan']['pares'][1][1]}: {_f5(_e10['solapan']['area_mm2'][1])} mm²")

# --- E11 ----------------------------------------------------------------
_u11 = _E[11]["uniones"]
CODIGO_E11 = codigo_ejercicio(
    "El ejercicio 11: pares posibles, candidatos tras las cajas y pertenencias, en cuatro uniones",
    r"""
library(sf)

capa <- list(sedes = "taller2_sedes.gpkg", localidades = "taller2_localidades.gpkg",
             estaciones = "taller1_estaciones.gpkg", departamentos = "taller1_departamentos.gpkg",
             municipios = "cap2_municipios.gpkg")
capa <- lapply(capa, function(f) st_read(file.path("entrega/datos", f), quiet = TRUE))  # todas en 9377

une <- function(pt, pol) {
  p <- capa[[pt]]; q <- capa[[pol]]
  xy <- st_coordinates(p)
  cj <- t(sapply(st_geometry(q), function(g) as.numeric(st_bbox(g))))   # xmin, ymin, xmax, ymax
  cand <- sum(sapply(seq_len(nrow(xy)), function(i)
    sum(xy[i, 1] >= cj[, 1] & xy[i, 1] <= cj[, 3] & xy[i, 2] >= cj[, 2] & xy[i, 2] <= cj[, 4])))
  posibles <- nrow(p) * nrow(q)
  cat(sprintf("%s × %s: %d posibles | %d candidatos | %d pertenencias | ×%.5f | %.5f por punto\n",
              pt, pol, posibles, cand, sum(lengths(st_intersects(p, q))), posibles / cand, cand / nrow(p)))
}
une("sedes", "localidades")
une("estaciones", "departamentos")
une("estaciones", "municipios")
une("sedes", "municipios")
«salida_r»
""",
    r"""
import geopandas as gpd
import shapely

d = "entrega/datos/"
capa = {k: gpd.read_file(d + f) for k, f in
        {"sedes": "taller2_sedes.gpkg", "localidades": "taller2_localidades.gpkg",
         "estaciones": "taller1_estaciones.gpkg", "departamentos": "taller1_departamentos.gpkg",
         "municipios": "cap2_municipios.gpkg"}.items()}


def une(pt, pol):
    p, q = capa[pt].geometry.values, capa[pol].geometry.values
    arbol = shapely.STRtree(q)                       # el índice: un R-tree de cajas
    cand = arbol.query(p).shape[1]                   # punto en la caja, borde incluido
    exactos = arbol.query(p, predicate="intersects").shape[1]
    posibles = len(p) * len(q)
    print(f"{pt} × {pol}: {posibles} posibles | {cand} candidatos | {exactos} pertenencias | "
          f"×{posibles / cand:.5f} | {cand / len(p):.5f} por punto")


une("sedes", "localidades")
une("estaciones", "departamentos")
une("estaciones", "municipios")
une("sedes", "municipios")
«salida_r»
""",
    salida_r="\n".join(
        f"#> {u['puntos']} × {u['poligonos']}: {int(u['posibles'])} posibles | {u['candidatos']} candidatos | "
        f"{u['pertenencias']} pertenencias | ×{_f5(u['reduccion'])} | {_f5(u['por_punto'])} por punto"
        for u in _u11))

CODIGOS = [CODIGO_E1, CODIGO_E2, CODIGO_E3, CODIGO_E4, CODIGO_E5, CODIGO_E6,
           CODIGO_E7, CODIGO_E8, CODIGO_E9, CODIGO_E10, CODIGO_E11]


# R5 · T5.2: qué archivos del extracto lee cada ejercicio, LEÍDO de su código
# (no escrito a mano), y los módulos que cubren entre todos.
N_EJERCICIOS = S["meta"]["n_ejercicios"]
_CLAVE_DE = {EX[c]["archivo"]: c for c in ("municipios", "sedes", "localidades", "estaciones", "departamentos")}
LEE_EJ = {k: sorted({_CLAVE_DE[f] for f in re.findall(r"[a-z0-9_]+\.gpkg", _html.unescape(CODIGOS[k - 1]))
                     if f in _CLAVE_DE}) for k in range(1, N_EJERCICIOS + 1)}
MODULOS_EJ = sorted({m for k in range(1, N_EJERCICIOS + 1)
                     for m in (S[f"e{k}"]["modulos"] if isinstance(S[f"e{k}"]["modulos"], list)
                               else [S[f"e{k}"]["modulos"]])})


def _quienes(clave):
    """«, que leen los ejercicios 1, 8 y 11» (verificación de la T5.2, H12: iba entre paréntesis,
    pegado al del tamaño del archivo)."""
    ks = [k for k in range(1, N_EJERCICIOS + 1) if clave in LEE_EJ[k]]
    return (f", que leen los ejercicios {_une([str(k) for k in ks])}" if len(ks) > 1
            else f", que lee el ejercicio {ks[0]}")


# R3 · T3.1 (C2-cierre): el cierre vuelve a la tesis con la cifra de cada módulo, toda del JSON.
_COSTES = [
    ("Leer un datum viejo como WGS84", 1,
     f"{n(_dt['desp_medio_m'], 2)}&nbsp;m de desplazamiento medio, sin un mensaje"),
    ("Tratar un grado como una distancia fija", 2,
     f"el kilómetro por grado varía un {n(gr['euclidea']['recorrido_pct'])} % entre pares de estaciones"),
    ("Usar la zona de Bogotá como CRS del país", 4,
     f"{n(abs(_pt['err_3116_pct']))} % de error en el área de Colombia, frente a "
     f"{n(abs(_pt['err_9377_pct']))} % con 9377"),
    ("Reetiquetar en lugar de reproyectar", 5, f"una «longitud» de {ent(et['lon_absurda'])}°"),
    ("Medir áreas sobre la esfera", 6, f"{ent(md['colombia']['dif_esfera_km2'])}&nbsp;km² de más en Colombia"),
    ("Entregar en shapefile", 7,
     f"{ent(fo['shapefile']['n_cambiados_sf'])} de {ent(fo['shapefile']['n_campos'])} nombres de campo cambiados"),
    ("Invertir longitud y latitud", 8,
     f"{ent(cs['desplazamiento_km_med'])}&nbsp;km de media, y ninguna estación en Colombia"),
    ("Leer la coma decimal como texto", 8,
     f"en un archivo mezclado, {ent(cs['coma_decimal']['mezcla']['recuento'][1])} de "
     f"{ent(cs['coma_decimal']['mezcla']['recuento'][0])} filas perdidas al quitar los <code>NA</code>, "
     "y <code>st_as_sf</code> no dice nada"),
    (f"Un error posicional de {ent(po['sesgo']['sigma_m'])}&nbsp;m", 9,
     f"{n(po['sesgo']['tasa_global_pct'], 2)} % de sedes en otra localidad, hasta "
     f"{n(po['sesgo']['tasa_max_pct'], po['sesgo']['mc']['dec_tasa_max'])} % en {po['sesgo']['peor']}"),
    ("No validar la geometría", 10,
     f"un área de {n(tp['lazo_asimetrico']['area'], 2)} donde había {n(tp['lazo_asimetrico']['area_reparada'], 2)}"),
    ("Pedir un buffer «en grados» con s2", 10,
     f"un buffer de {n(tp['buffer']['lonlat']['con_s2']['area_m2'], 5)}&nbsp;m²"),
    ("Tomar el prefijo del geohash por vecindad", 11,
     f"con 6 caracteres, el {n({f['longitud']: f for f in ig['geohash']['frontera']}[6]['pct_distinto'])} % "
     "de las sedes, con el vecino en otra celda"),
]
if not (ig["geohash"]["niveles"][2]["longitud"] == 6 and cs["coma_decimal"]["n_na"] == cs["coma_decimal"]["n_filas"]
        and abs(_pt["err_9377_pct"]) < abs(_pt["err_3116_pct"]) and cs["n_en_colombia"] == 0):
    sys.exit("PARADO: módulo 12 · la tabla de costes ya no cuadra con lo que dicen sus módulos")
# R3, segunda pasada (V-02): el cierre separa las tres equivocaciones que avisan de las que no.
if not (et["avisos"]["set_crs_avisa"] is True and bool(fo["shapefile"]["aviso_sf"])
        and cs["coma_decimal"]["as_numeric_avisa"] is True
        and cs["coma_decimal"]["mezcla"]["st_as_sf_avisa"] is False
        and 0 < cs["coma_decimal"]["mezcla"]["recuento"][1] < cs["coma_decimal"]["mezcla"]["recuento"][0]):
    sys.exit("PARADO: módulo 12 · el cierre dice que avisan st_set_crs, sf al abreviar y as.numeric, y que el "
             "archivo mezclado pierde filas sin que st_as_sf diga nada: alguna de las cuatro ya no es así")
_TABLA_COSTES = f"""      <div class="tabla-caja">
        <table style="position:relative; overflow:visible; width:100%; min-width:36rem;">
          <caption>Lo que costó cada equivocación del capítulo, con la cifra que midió su módulo.</caption>
          <thead><tr><th scope="col" style="{FIJA}">Equivocación</th><th scope="col">Módulo</th>
            <th scope="col">Lo que costó</th></tr></thead>
          <tbody>
""" + "".join(f'            <tr><th scope="row" style="{FIJA}">{q}</th><td>{m}</td><td>{c}</td></tr>\n'
              for q, m, c in _COSTES) + """          </tbody>
        </table>
      </div>
"""
MOD12 = cabecera(
    12, "Autoevaluación y ejercicios guiados", "Check yourself",
    f"Comprobar lo aprendido y resolver {_en_letra(N_EJERCICIOS)} problemas completos con su solución calculada."
) + f"""
      <p>{_en_letra(N_FINAL).capitalize()} preguntas sobre lo que el capítulo ha medido, de los
      módulos {CUBRE_FINAL}; {SOLO_TRAMPAS}. Ninguna se contesta recordando una cifra: piden decidir qué hacer,
      prever qué va a pasar o leer un resultado, que es para lo que sirve saber esto. Cada
      opción, acertada o no, viene con su explicación y con el módulo al que volver.</p>

{quiz_html('cap2-final', 'Autoevaluación del capítulo 2',
           _en_letra(N_FINAL).capitalize() + ' preguntas sobre los módulos ' + CUBRE_FINAL + '.')}

      <p>Y {_en_letra(N_EJERCICIOS)} ejercicios guiados, que entre todos recorren los módulos
      {_tramos(MODULOS_EJ)}; cada uno dice de cuál es. Todos parten de datos del curso y todos
      tienen la solución calculada en R, paso a paso, con el código en R y en Python que da sus
      cifras: conviene intentar cada uno antes de abrirla, porque el valor está en el camino y no
      en la cifra final.</p>

{nota_datos(
    "Los ejercicios leen cinco archivos: la capa municipal simplificada, "
    f"{enlace_datos('municipios')}{_quienes('municipios')}; las sedes y las localidades del Taller 2, "
    f"{enlace_datos('sedes')}{_quienes('sedes')}, y {enlace_datos('localidades')}{_quienes('localidades')}; "
    f"y las estaciones y los departamentos del Taller 1, {enlace_datos('estaciones')}{_quienes('estaciones')}, "
    f"y {enlace_datos('departamentos')}{_quienes('departamentos')}. Las soluciones que miden áreas "
    "municipales se calcularon sobre esa misma capa simplificada, y la lectura del 1 dice cuánto se aparta "
    f"del polígono completo. {FRASE_TERCEROS} los límites municipales y departamentales son {ATRIB_DANE}; "
    f"{ATRIB_IDEAM}; {ATRIB_SED}; {ATRIB_SDP}.")}
{''.join(ejercicio(k, S[f'e{k}'], CODIGOS[k - 1]) for k in range(1, N_EJERCICIOS + 1))}
      <h3>Lo que costó cada equivocación</h3>

      <p>El módulo 1 anunció la tesis del capítulo: poner un dato en su sitio tiene un coste
      cuando se hace mal, y ese coste no detiene nada: unas veces llega sin un mensaje, y otras
      con un aviso que deja seguir. Esta es la cuenta, con la cifra que cada módulo midió.</p>

{_TABLA_COSTES}
      <p>Ninguna de esas equivocaciones detiene el guion. Tres avisan
      —<code>st_set_crs</code> al reetiquetar (módulo 5), sf al abreviar los nombres del
      shapefile (módulo 7) y <code>as.numeric</code> al leer la coma (módulo 8)—, pero el aviso
      deja seguir; las demás no dicen nada. En las silenciosas está lo que el módulo 10 llamó el
      modo de fallo dominante del curso: <strong>la operación que devuelve un valor plausible en
      vez de fallar</strong>. La defensa no es tener cuidado, es comprobar de oficio. Y el sistema en que se trabaja desde
      aquí queda fijado: <strong>EPSG:9377</strong>, que sobre el área de Colombia se queda a
      {n(abs(_pt['err_9377_pct']))} % del elipsoide, frente al {n(abs(_pt['err_3116_pct']))} % de
      3116, y cuya área de uso cubre el país entero, islas incluidas.</p>

      <p>Con esto cierra el capítulo 2. El capítulo 3 da el paso siguiente: con el dato en su
      sitio y bien medido, toca <em>dibujarlo</em> — y descubrir que el mismo dato bien puesto
      produce mapas que dicen cosas opuestas.</p>

      <div class="definition">
        <h3>De dónde sale cada cosa</h3>
        <p>Los límites municipales y departamentales vienen {ATRIB_DANE}; las sedes educativas
        de Bogotá, de la <strong>Secretaría de Educación del Distrito</strong>; las estaciones
        climáticas, del <strong>IDEAM</strong>; y la fuente nacional de sedes que el módulo 9
        cita como caso descartado, del <strong>Ministerio de Educación Nacional</strong>. <span
        data-afirma="c2-m12-01">Los sistemas de referencia colombianos los fija el
        <strong>IGAC</strong>, que definió el origen único de la proyección cartográfica sobre el
        marco MAGNA-SIRGAS <cite class="cita" data-ref="igac2020resolucion471" data-loc="tabla 1"></cite></span>.
        <span data-afirma="c2-m12-02">La formulación de la indicatriz que este capítulo usa está en
        <cite class="cita" data-ref="snyder1987map" data-loc="pp. 20–24" data-modo="narrativa"></cite></span>,
        y <span data-afirma="c2-m12-03">la matriz de relaciones del módulo 10, la DE-9IM, con sus
        predicados y sus patrones, se explica en
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§3.2" data-modo="narrativa"></cite></span>.
        Para una introducción general a los SIG, más allá de lo que el capítulo necesita, sirve
        <cite class="cita" data-ref="burrough1998principles" data-modo="narrativa"></cite>.</p>
        <p style="margin-bottom:0;">Y la continuidad: el <a href="capitulo-1-datos-espaciales.html">capítulo 1</a>
        presentó los tres tipos de dato espacial y la primera ley de Tobler; el capítulo 3
        toma el relevo con la cartografía y el MAUP.</p>
      </div>
""" + CIERRE_FUENTES


MODULOS = MOD1 + MOD2 + MOD3 + MOD4 + MOD5 + MOD6 + MOD7 + MOD8 + MOD9 + MOD10 + MOD11 + MOD12

# =====================================================================
# courseData + los datos del precálculo
# =====================================================================
# LAS DURACIONES SE MIDEN (R3 · T3.1, con el método del capítulo 1). Las mide
# `precalculo/mide_duraciones_cap1.py` sobre el HTML ensamblado, con las tasas
# escritas y justificadas en su cabecera (200 palabras/min, ×1.4 en los bloques
# con fórmula, 2.5 min por simulador, 1 min por mapa, tabla o figura, 7.5 líneas
# de código por minuto en un solo lenguaje, 1.2 min por pregunta), y
# `guardas_de_t34()` para el ensamblado si una se sale de ±15 % de su medida.
# Cada cifra es la medida redondeada al minuto:
#
#     python3 precalculo/mide_duraciones_cap1.py Htmls_Espacial/capitulo-2-crs-georreferenciacion.html
#
# Son las del CAMINO PRINCIPAL: sin los tres paneles plegables de deducción
# (módulos 4, 9 y 10), que el medidor da aparte, y, en el módulo 12, leer y
# hacer el cuestionario y leer los enunciados de los ejercicios, no resolverlos.
# El subtítulo se conserva: la barra pinta «subtítulo · duración».
TITULOS = [
    ("La Tierra no es plana ni una esfera", "Qué es un SIG · geoide y datum", "17 min"),
    ("Latitud y longitud no son cartesianas", "Cuánto mide un grado", "7 min"),
    ("Proyectar es elegir qué destruir", "Tissot y las tres familias", "11 min"),
    ("EPSG en la práctica", "4326, 3857, 3116 y 9377", "18 min"),
    ("Reproyectar no es reetiquetar", "st_transform vs st_set_crs", "8 min"),
    ("Medir sobre la Tierra", "s2, GEOS y el elipsoide", "13 min"),
    ("Formatos vectoriales", "Shapefile, GeoPackage, GeoJSON", "9 min"),
    ("De un CSV a un objeto sf", "La trampa del orden lon/lat", "11 min"),
    ("Error posicional, y quién lo paga", "El sesgo de la geocodificación", "17 min"),
    ("Validación topológica", "st_is_valid, DE-9IM y buffer", "16 min"),
    ("Ingeniería de datos geoespaciales", "Índices, join y geohash", "12 min"),
    ("Autoevaluación y ejercicios", f"{N_FINAL} preguntas y {N_EJERCICIOS} ejercicios", "27 min"),
]
COURSE_DATA = (
    "    const courseData = {\n      modules: [\n"
    + "".join(f"        {{ id: {i + 1}, title: {json.dumps(t, ensure_ascii=False)}, "
              f"subtitle: {json.dumps(s, ensure_ascii=False)}, duration: {json.dumps(d, ensure_ascii=False)} }},\n"
              for i, (t, s, d) in enumerate(TITULOS))
    + "      ]\n    };\n\n"
    + "    // Todas las cifras del capítulo, tal como salieron del precálculo.\n"
    + "    // El JavaScript no lleva ninguna escrita: las saca de aquí.\n"
    + "    const DATOS_CAP2 = " + json.dumps(D, ensure_ascii=False) + ";\n"
    + "    const SOL_CAP2 = " + json.dumps(S, ensure_ascii=False) + ";\n"
    + "    // Las curvas densas y los vectores por municipio y por localidad que\n"
    + "    // solo dibujan las gráficas (cap2_graficos.json). Con el separador de\n"
    + "    // siempre, «, »: compacto, «0.0246,0.0463» es lo que la guarda de la coma\n"
    + "    // decimal busca, y la guarda tiene razón en no distinguirlo.\n"
    + "    const GRAF_CAP2 = " + json.dumps(G, ensure_ascii=False) + ";\n"
)


# =====================================================================
# Los mapas
# =====================================================================
def geomapa(ident, clave, paleta=None, etiqueta=None, extra="", *, descripcion, vista=None):
    """Un registro de GEOMAPAS con su fuente como LITERAL (ver cap. 1).

    `descripcion` es lo que se VE en el mapa («Describir el mapa», ver
    `describe_mapa.py`): una cadena, o una lista con un texto por vista
    cuando el mapa cambia de vista. `vista` es entonces la variable de
    estado que eligen los botones, y el registro la lee con un getter.
    """
    partes = [f"      fuente: {json.dumps(M[clave], ensure_ascii=False)}",
              f"      titulo: {json.dumps(TITULOS_MAPA[ident], ensure_ascii=False)}"]
    if paleta:
        partes.append(f"      paleta: '{paleta}'")
    if etiqueta:
        # La `etiqueta` es también el `aria-label` del lienzo (`geomapaAlt` la
        # prefiere al título): tiene que DESCRIBIR el mapa, no dar una orden.
        # La del mundo decía «Cambia de proyección y compara…» y eso oía quien
        # no lo ve (verificación de R2, V-07).
        if re.match(r"(Cambia|Pulsa|Mira|Compara|Elige|Mueve|Usa|Pasa)\b", etiqueta):
            sys.exit(f"PARADO: la etiqueta de {ident} es una instrucción y es el aria-label del lienzo: «{etiqueta}»")
        partes.append(f"      etiqueta: '{etiqueta}'")
    if vista:
        partes.append(f"      get vista() {{ return {vista}; }}")
    if isinstance(descripcion, list):
        partes.append(f"      descripcion: (d, o) => {json.dumps(descripcion, ensure_ascii=False)}"
                      f"[o.vista || 0]")
    else:
        partes.append(f"      descripcion: {json.dumps(descripcion, ensure_ascii=False)}")
    if extra:
        partes.append(extra)
    return f"    GEOMAPAS['{ident}'] = {{\n" + ",\n".join(partes) + "\n    };\n"

# =====================================================================
# «Describir el mapa» (2026-11-02)
# =====================================================================
# Lo que se VE en cada mapa, para quien no lo ve: la etiqueta dice qué es
# el mapa; esto, qué enseña. El motor lo pone en el desplegable «Describir
# el mapa» y lo enlaza al lienzo para el lector de pantalla (ver
# `describe_mapa.py`). Las cifras y los nombres salen del JSON —lo que
# faltaba lo publica R en `visto`—, y cada frase sobre la forma («crecen
# con la latitud», «lo más oscuro está en los extremos») tiene su guarda en
# `main()`: una descripción que miente sobre el mapa es peor que ninguna,
# porque quien la lee no tiene cómo verlo.
from describe_mapa import lista_y, revisa_textos  # noqa: E402

_VI = D["visto"]
_PMV = M["proyecciones_mundo"]["vistas"]
_RM = _VI["proyecciones_mundo"]
_PCV = M["proyecciones_colombia"]["vistas"]
_RC = _VI["proyecciones_colombia"]
_IV = {v["nombre"]: k for k, v in enumerate(_PMV)}
_IC = {v["nombre"]: k for k, v in enumerate(_PCV)}


def _empates(vals, mayor):
    """Los índices del extremo de una lista publicada, a los decimales con que se dibuja."""
    ext = max(vals) if mayor else min(vals)
    return [i for i, v in enumerate(vals) if v == ext]


def _en(rej, ix, eje):
    """Los valores distintos de la rejilla (`lon` o `lat`) en esos índices, ordenados."""
    return sorted({rej[eje][i] for i in ix})


def _ind(vistas, i, que):
    return vistas[i]["indicatrices"][que]


# La tabla de las seis proyecciones, alineada con las VISTAS del mapa, que
# llevan delante la vista equirrectangular (C2-02): la fila k de la tabla es la
# vista k + 1. Las descripciones la indexan por vista.
if PT["nombre"] != [v["nombre"] for v in _PMV[1:]]:
    sys.exit("PARADO: las vistas 2 a 7 del mapa del mundo ya no son las filas de la tabla de proyecciones")
PTM = {k: [None] + v for k, v in PT.items() if isinstance(v, list)}

# --- Módulo 3: el mundo, una descripción por proyección ----------------
_n_ind = len(_RM["lon"])
_r_km = ent(pr["radio_km"])
_i = _IV["Mercator"]
_mer = (_empates(_ind(_PMV, _i, "s"), False), _empates(_ind(_PMV, _i, "s"), True))
_D_MERC = (
    f"Con Mercator las {ent(_n_ind)} elipses salen redondas —la deformación angular no pasa de "
    f"{n(PTM['omega_max_grados'][_i], 3)}°— y crecen con la latitud: en el ecuador un círculo de "
    f"{_r_km} km conserva su área ({n(PTM['s_min'][_i], 2)}), y a {ent(max(_en(_RM, _mer[1], 'lat')))}° "
    f"de latitud, al norte y al sur, ocupa {n(PTM['s_max'][_i], 2)} veces la suya. Por eso el mapa se "
    f"corta en los {ent(pr['lat_corte'])}°: hacia el polo el área crece sin límite.")
_i = _IV["Web Mercator (3857)"]
_web = _empates(_ind(_PMV, _i, "s"), True)
_D_WEB = (
    f"Con Web Mercator el mapa es, a la vista, el mismo que con Mercator: las elipses crecen igual "
    f"hacia los polos, hasta {n(PTM['s_max'][_i], 2)} veces el área a {ent(max(_en(_RM, _web, 'lat')))}° "
    f"de latitud. La diferencia no se ve: ya no son círculos exactos —la deformación angular llega a "
    f"{n(PTM['omega_max_grados'][_i], 2)}°—, porque 3857 aplica el Mercator de la esfera a "
    f"coordenadas del elipsoide.")


def _formas(i):
    """Dónde se deforma MENOS y MÁS una proyección: (índices del mínimo, del máximo) de ω."""
    om = _ind(_PMV, i, "omega")
    return _empates(om, False), _empates(om, True)


_i = _IV["Mollweide"]
_mol = _formas(_i)
_D_MOLL = (
    f"Con Mollweide todas las elipses ocupan casi la misma área —la escala va de "
    f"{n(PTM['s_min'][_i], 3)} a {n(PTM['s_max'][_i], 3)}—, pero no tienen la misma forma: donde menos "
    f"se deforman es a {ent(max(_en(_RM, _mol[0], 'lat')))}° de latitud cerca del meridiano central "
    f"({n(_RM['omega_min_grados'][_i], 1)}°), y hacia los bordes se aplastan y se inclinan, hasta "
    f"{n(PTM['omega_max_grados'][_i], 1)}° en las esquinas del mapa, a "
    f"{ent(max(_en(_RM, _mol[1], 'lat')))}° de latitud y {ent(max(_en(_RM, _mol[1], 'lon')))}° de "
    f"longitud.")
_i = _IV["Equal Earth"]
_ee = _formas(_i)
_D_EE = (
    f"Con Equal Earth la escala de área vale {n(PTM['s_med'][_i], 3)} en las {ent(_n_ind)} elipses: "
    f"el área se conserva exacta. La forma no: las elipses menos deformadas, a "
    f"{ent(max(_en(_RM, _ee[0], 'lat')))}° de latitud cerca del meridiano central, ya se tuercen "
    f"{n(_RM['omega_min_grados'][_i], 1)}°, y las de las esquinas, a "
    f"{ent(max(_en(_RM, _ee[1], 'lat')))}° de latitud y {ent(max(_en(_RM, _ee[1], 'lon')))}° de "
    f"longitud, {n(PTM['omega_max_grados'][_i], 1)}°.")
_i = _IV["Robinson"]
_rob_s = (_empates(_ind(_PMV, _i, "s"), False), _empates(_ind(_PMV, _i, "s"), True))
_rob = _formas(_i)
_D_ROB = (
    f"Con Robinson no se conservan ni el área ni la forma, pero ninguna se rompe mucho: las elipses "
    f"del ecuador salen más pequeñas que las demás ({n(PTM['s_min'][_i], 2)} del área) y las de "
    f"{ent(max(_en(_RM, _rob_s[1], 'lat')))}° de latitud, más grandes ({n(PTM['s_max'][_i], 2)}), y "
    f"la deformación angular va de {n(_RM['omega_min_grados'][_i], 1)}°, a "
    f"{ent(max(_en(_RM, _rob[0], 'lat')))}° de latitud cerca del meridiano central, a "
    f"{n(PTM['omega_max_grados'][_i], 1)}° en las esquinas.")
_i = _IV["Azimutal equidistante (Bogotá)"]
_az_s = (_empates(_ind(_PMV, _i, "s"), False), _empates(_ind(_PMV, _i, "s"), True))
_az = _formas(_i)
_dc = _RM["dist_centro_km"]
_D_AZ = (
    f"La azimutal equidistante está centrada en Bogotá. La elipse más cercana, a "
    f"{ent(_dc[_az_s[0][0]])} km, es casi un círculo de su mismo tamaño ({n(PTM['s_min'][_i], 2)} del "
    f"área y {n(_RM['omega_min_grados'][_i], 1)}° de deformación angular); al alejarse crecen y se "
    f"estiran, y la más lejana, a {ent(_dc[_az_s[1][0]])} km —casi al otro lado de la Tierra—, ocupa "
    f"{n(PTM['s_max'][_i], 2)} veces su área y se deforma {n(PTM['omega_max_grados'][_i], 1)}°. "
    f"El círculo exterior es el antípoda de Bogotá, a {ent(_RM['antipoda_km'])} km: cada punto se dibuja a su "
    "distancia del centro, y el antípoda, el punto más lejano, se abre en todo el borde. Por eso las tierras "
    "que le quedan cerca se estiran a lo largo del círculo, como cuñas.")
_i = _IV["Equirrectangular (lon/lat tal cual)"]
_pl_s = (_empates(_ind(_PMV, _i, "s"), False), _empates(_ind(_PMV, _i, "s"), True))
_pl = _formas(_i)
_D_PLANO = (
    f"En la equirrectangular la longitud se dibuja tal cual como x y la latitud como y: es una proyección, "
    f"aunque no lo parezca, y los meridianos y los paralelos, cada "
    f"{ent(_PMV[_i]['reticula_paso'])}°, forman una cuadrícula de cuadrados iguales. Las {ent(_n_ind)} elipses "
    f"se estiran de oriente a occidente al alejarse del ecuador. En el ecuador casi conservan forma y área "
    f"({n(_PMV[_i]['s_min'], 3)} del área y {n(_RM['omega_min_grados'][_i], 2)}° de deformación angular); a "
    f"{ent(max(_en(_RM, _pl_s[1], 'lat')))}° de latitud, al norte y al sur, ocupan {n(_PMV[_i]['s_max'], 2)} "
    f"veces su área y se deforman {n(_RM['omega_max_grados'][_i], 1)}°. No es conforme ni equivalente.")
DESC_MUNDO = [{"Equirrectangular (lon/lat tal cual)": _D_PLANO, "Mercator": _D_MERC, "Web Mercator (3857)": _D_WEB, "Mollweide": _D_MOLL,
               "Equal Earth": _D_EE, "Robinson": _D_ROB,
               "Azimutal equidistante (Bogotá)": _D_AZ}[v["nombre"]] for v in _PMV]

# --- Módulo 4: Colombia bajo tres sistemas -----------------------------
_nco = len(_RC["lon"])
_rco = ent(_PCV[0]["indicatrices"]["radio_km"])
_i = _IC["Web Mercator (3857)"]
_cw = (_empates(_ind(_PCV, _i, "s"), False), _empates(_ind(_PCV, _i, "s"), True))
_D_CO_WEB = (
    f"Con Web Mercator la silueta de Colombia y sus {ent(_nco)} círculos de {_rco} km se ven casi "
    f"como en los otros dos sistemas. Los círculos crecen un poco al alejarse del ecuador —la escala "
    f"de área es {n(_PCV[_i]['s_min'], 3)} a {ent(_en(_RC, _cw[0], 'lat')[0])}° de latitud y "
    f"{n(_PCV[_i]['s_max'], 3)} a {ent(_en(_RC, _cw[1], 'lat')[0])}°, en el norte—, y no son círculos "
    f"exactos: la deformación angular llega a {n(_RC['omega_max_grados'][_i], 2)}°, demasiado poco "
    f"para verse.")
_i = _IC["MAGNA-SIRGAS / Bogotá (3116)"]
_c16 = (_empates(_ind(_PCV, _i, "s"), False), _empates(_ind(_PCV, _i, "s"), True))
_D_CO_3116 = (
    f"Con 3116 los {ent(_nco)} círculos son círculos —la proyección es conforme— y casi del mismo "
    f"tamaño: la escala de área vale {n(_PCV[_i]['s_min'], 3)} en la columna de "
    f"{ent(_en(_RC, _c16[0], 'lon')[0])}°, la más cercana al meridiano de Bogotá, y crece hacia los "
    f"lados, hasta {n(_PCV[_i]['s_max'], 3)} en el extremo oriental, a "
    f"{ent(_en(_RC, _c16[1], 'lon')[0])}°. A la vista no cambia nada; lo que esa diferencia le hace "
    f"al área de cada departamento lo pinta el mapa siguiente.")
_i = _IC["MAGNA-SIRGAS / Origen Nacional (9377)"]
_c93 = (_empates(_ind(_PCV, _i, "s"), False), _empates(_ind(_PCV, _i, "s"), True))
_D_CO_9377 = (
    f"Con 9377, otra vez círculos del mismo tamaño a la vista. La escala de área baja de 1 en la "
    f"columna de {ent(_en(_RC, _c93[0], 'lon')[0])}°, la más cercana al meridiano 73: vale "
    f"{n(_PCV[_i]['s_min'], 4)}, porque el factor de escala de 9377, menor que 1, encoge el centro. "
    f"Hacia los lados sube, hasta {n(_PCV[_i]['s_max'], 4)} en el extremo oriental, a "
    f"{ent(_en(_RC, _c93[1], 'lon')[0])}°.")
DESC_COLOMBIA = [{"Web Mercator (3857)": _D_CO_WEB, "MAGNA-SIRGAS / Bogotá (3116)": _D_CO_3116,
                  "MAGNA-SIRGAS / Origen Nacional (9377)": _D_CO_9377}[v["nombre"]] for v in _PCV]

# --- Módulo 4: el error de área de 3116 --------------------------------
_E3 = _VI["error_3116"]
_may, _men = _E3["mayores"], _E3["menores"]
# LA PALETA ES SECUENCIAL (C2-03): el exceso de área es siempre positivo, y con
# la divergente el error MÍNIMO salía marrón oscuro y la descripción —«lo más
# claro en la franja central»— decía lo contrario de lo que se veía.
PALETA_ERROR_3116 = "naranja"
DESC_ERROR = (
    f"El color crece del centro del país hacia los lados, como la distancia al meridiano de Bogotá. "
    f"Lo más claro está en la franja central, de norte a sur: {_men[0]['departamento']} "
    f"({n(_men[0]['pct'], 4)} %), {_men[1]['departamento']} y {_men[2]['departamento']}. Lo más "
    f"oscuro, en los extremos: el {_may[0]['departamento']}, en el {_may[0]['zona']}, con "
    f"{n(_may[0]['pct'], 2)} %, y {_may[1]['departamento']} ({n(_may[1]['pct'], 2)} %) y "
    f"{_may[2]['departamento']} ({n(_may[2]['pct'], 2)} %), en el {_may[1]['zona']}.")

# --- Módulo 8: las estaciones invertidas ---------------------------------
_cb, _cm = cs["caja_bien"], cs["caja_mal"]
_dst = cs["destino"]
_i_dst = max(range(len(_dst["n"])), key=lambda k: _dst["n"][k])
DESC_INVERTIDOS = (
    f"Los rombos, las {ent(cs['n'])} estaciones donde están, dibujan Colombia en el noroccidente de "
    f"Suramérica. Los puntos, las mismas estaciones con la longitud y la latitud cambiadas de sitio, "
    f"forman una franja al pie del mapa, entre las longitudes {n(_cm[0], 2)} y {n(_cm[2], 2)} y las "
    f"latitudes {n(_cm[1], 2)} y {n(_cm[3], 2)}: {_dst['nombre'][_i_dst]}, al sur del golfo de "
    f"Guinea. {ent(_dst['n'][_i_dst])} caen en tierra antártica y {ent(cs['n_en_mar'])} en el mar; "
    f"ninguna queda en Colombia.")

# --- Módulo 9: el redondeo y el sesgo ------------------------------------
_DG = _VI["degradado"]
_r2 = po["redondeos"][2]
_EN = po["encuadre"]
DESC_DEGRADADO = (
    f"Los rombos forman una cuadrícula: están en los cruces de la malla dibujada, con filas y columnas "
    f"separadas {n(_DG['paso_grados'], 2)}°, unos {ent(_DG['paso_lat_m'])} m de norte a sur y "
    f"{ent(_DG['paso_lon_m'])} m de oriente a occidente. Las {ent(po['n_sedes'])} sedes quedan en "
    f"{ent(_r2['n_posiciones'])} de esos cruces, hasta {ent(_DG['max_sedes_posicion'])} en uno solo, y "
    f"{ent(_EN['n_posiciones_dentro'])} caen dentro del encuadre, que es la ciudad sin "
    f"{_EN['localidad_fuera']}. Los puntos, debajo, son {ent(po['n_muestra_mapa'])} posiciones reales "
    f"tomadas al azar entre las sedes del encuadre, y no tienen esa regularidad: se reparten como las "
    f"sedes, cada una a menos de {ent(_r2['desplaz_max_m'])} m de su rombo.")
_SS = _VI["sesgo"]
_ses = list(zip(_SS["localidad"], _SS["pct"], _SS["n_sedes"]))
_oscuras, _claras = _ses[:3], _ses[::-1][:3]
_pocas = [(loc, k) for loc, _, k in _oscuras + _claras if k < _SS["umbral_cuadro"]]
DESC_SESGO = (
    "Los colores no se reparten parejo. El naranja más oscuro está en "
    + lista_y([f"{loc} ({n(p, 2)} %)" for loc, p, _ in _oscuras])
    + "; el más claro, en " + lista_y([f"{loc} ({n(p, 2)} %)" for loc, p, _ in _claras]) + "."
    + "".join(f" {loc} tiene solo {ent(k)} sedes, así que su color sale de pocas." for loc, k in _pocas)
    + f" {_EN['localidad_fuera']}, al sur, queda fuera del encuadre; su tasa está en la tabla.")

# --- Módulo 11: las celdas de geohash ------------------------------------
_GH = _VI["geohash"]
_n5 = ig["geohash"]["niveles"][1]
_sin_loc = _GH["n_claras"] - sum(_GH["claras_n"])
# «Sobre todo en» solo si la primera localidad tiene la mayoría de las claras;
# si no, se nombran todas por igual (V-12: sin Sumapaz, la mayoría puede caer).
_SOBRE_TODO = _GH["claras_n"][0] * 2 > _GH["n_claras"]
DESC_GEOHASH = (
    f"Se dibujan {ent(len(M['geohash']['valor']))} de las {ent(_n5['n_celdas'])} celdas que tienen "
    f"alguna sede: rectángulos iguales, de unos {n(_n5['celda_ancho_km'], 1)} × "
    f"{n(_n5['celda_alto_km'], 1)} km, en filas y columnas alineadas con los meridianos y los "
    f"paralelos. Las otras {ent(_GH['fuera']['n_celdas'])}, con {ent(_GH['fuera']['n_sedes'])} sedes, "
    f"quedan enteras fuera del encuadre, que es la ciudad sin {_GH['fuera']['localidad_fuera']}. "
    f"Las más oscuras tienen "
    + lista_y([ent(c["n"]) for c in _GH["mayores"]]) + " sedes, y la localidad con más sedes en "
    + "cada una es, por orden, "
    + lista_y([f"{c['localidad']} ({ent(c['sedes_localidad'])} de {ent(c['n'])})" for c in _GH["mayores"]])
    + f". Las {ent(_GH['n_claras'])} más claras, de {ent(_GH['claras_min'])} o "
    f"{ent(_GH['claras_max'])} sedes, caen "
    + (f"sobre todo en {_GH['claras_localidad'][0]} ({ent(_GH['claras_n'][0])}), y las demás en "
       + lista_y([f"{loc} ({ent(k)})" for loc, k in zip(_GH["claras_localidad"][1:], _GH["claras_n"][1:])])
       if _SOBRE_TODO else
       "en " + lista_y([f"{loc} ({ent(k)})" for loc, k in zip(_GH["claras_localidad"], _GH["claras_n"])]))
    + (f", más {ent(_sin_loc)} cuya sede no cae en ninguna localidad" if _sin_loc else "") + ".")

DESCRIPCIONES = {
    "cap2-proyecciones": DESC_MUNDO, "cap2-proyecciones-co": DESC_COLOMBIA,
    "cap2-error-3116": [DESC_ERROR], "cap2-invertidos": [DESC_INVERTIDOS],
    "cap2-degradado": [DESC_DEGRADADO], "cap2-sesgo": [DESC_SESGO], "cap2-geohash": [DESC_GEOHASH],
}


def guardas_de_las_descripciones() -> list[str]:
    """Lo que las descripciones afirman de la forma de cada mapa, contra el dato."""
    malos = []

    def exige(cond, que):
        if not cond:
            malos.append(que)

    lat_g, lon_g = _RM["lat"], _RM["lon"]
    lat_ext = [min(lat_g), max(lat_g)]
    abs_lon_min = min(abs(x) for x in lon_g)
    exige(set(_IV) == {"Equirrectangular (lon/lat tal cual)", "Mercator", "Web Mercator (3857)", "Mollweide",
                       "Equal Earth", "Robinson", "Azimutal equidistante (Bogotá)"} and len(_IV) == len(_PMV)
          and _IV["Equirrectangular (lon/lat tal cual)"] == 0,
          "proyecciones: las vistas del mapa ya no son las siete que tienen texto, o la primera no es la equirrectangular")
    # Sin proyectar: área y forma, lo mínimo en el ecuador y lo máximo en las filas extremas.
    i = _IV["Equirrectangular (lon/lat tal cual)"]
    exige(_en(_RM, _pl_s[0], "lat") == [0] and _en(_RM, _pl_s[1], "lat") == lat_ext
          and _en(_RM, _pl[0], "lat") == [0] and _en(_RM, _pl[1], "lat") == lat_ext
          and not _PMV[i]["es_conforme"] and not _PMV[i]["es_equivalente"]
          and _PMV[i]["reticula_paso"] > 0,
          "equirrectangular: «lo mínimo en el ecuador, lo máximo en las filas extremas, ni conforme ni equivalente» ya no vale")
    exige(len(lat_g) == len(_ind(_PMV, 0, "s")), "proyecciones: la rejilla no es la de las indicatrices")
    # Mercator: redondas, el ecuador conserva el área y el máximo está en las dos filas extremas.
    i = _IV["Mercator"]
    exige(PTM["omega_max_grados"][i] < 1e-3 and _en(_RM, _mer[0], "lat") == [0]
          and _en(_RM, _mer[1], "lat") == lat_ext,
          "Mercator: «redondas, conservan el área en el ecuador y crecen hasta las filas extremas» ya no vale")
    i = _IV["Web Mercator (3857)"]
    exige(0.01 < PTM["omega_max_grados"][i] < 1 and _en(_RM, _web, "lat") == lat_ext,
          "Web Mercator: «crecen igual hacia los polos y la deformación no se ve» ya no vale")
    # Mollweide, Equal Earth y Robinson: lo menos deformado cerca del meridiano central, lo más en las esquinas.
    for nom, (mn, mx) in (("Mollweide", _mol), ("Equal Earth", _ee), ("Robinson", _rob)):
        exige({abs(x) for x in _en(_RM, mn, "lon")} == {abs_lon_min}
              and {abs(x) for x in _en(_RM, mx, "lon")} == {max(abs(x) for x in lon_g)}
              and _en(_RM, mx, "lat") == lat_ext,
              f"{nom}: «lo menos deformado cerca del meridiano central y lo más en las esquinas» ya no vale")
    i = _IV["Mollweide"]
    exige(all(abs(s - 1) < 0.01 for s in _ind(_PMV, i, "s")), "Mollweide: «casi la misma área» ya no vale")
    i = _IV["Equal Earth"]
    exige(all(abs(s - 1) < 1e-3 for s in _ind(_PMV, i, "s")), "Equal Earth: «el área se conserva exacta» ya no vale")
    exige(_en(_RM, _rob_s[0], "lat") == [0] and _en(_RM, _rob_s[1], "lat") == lat_ext
          and PTM["s_min"][_IV["Robinson"]] < 1 < PTM["s_max"][_IV["Robinson"]],
          "Robinson: «el ecuador más pequeño y las filas extremas más grandes» ya no vale")
    # La azimutal: lo mínimo y lo máximo de área y de forma, en la más cercana y en la más lejana de Bogotá.
    cerca = min(range(len(_dc)), key=lambda k: _dc[k])
    lejos = max(range(len(_dc)), key=lambda k: _dc[k])
    exige(_az_s[0] == [cerca] and _az[0] == [cerca] and _az_s[1] == [lejos] and _az[1] == [lejos],
          "azimutal: el área y la forma ya no se deforman menos en la más cercana y más en la más lejana")
    exige(_dc[lejos] > 15000, "azimutal: «casi al otro lado de la Tierra» y la más lejana está a menos de 15 000 km")
    exige(_RM["centro_azimutal"] == [-74.0721, 4.711], "azimutal: el centro ya no es Bogotá")
    # Colombia.
    lat_c, lon_c = _RC["lat"], _RC["lon"]
    exige(set(_IC) == {"Web Mercator (3857)", "MAGNA-SIRGAS / Bogotá (3116)",
                       "MAGNA-SIRGAS / Origen Nacional (9377)"} and len(_IC) == len(_PCV),
          "Colombia: las vistas del mapa ya no son las tres que tienen texto")
    cerca_ec = min(lat_c, key=abs)
    exige(_en(_RC, _cw[0], "lat") == [cerca_ec] and _en(_RC, _cw[1], "lat") == [max(lat_c)]
          and all(_ind(_PCV, _IC["Web Mercator (3857)"], "s")[a] <= _ind(_PCV, _IC["Web Mercator (3857)"], "s")[b]
                  for a in range(_nco) for b in range(_nco)
                  if lon_c[a] == lon_c[b] and abs(lat_c[a]) < abs(lat_c[b])),
          "Colombia, 3857: «crecen al alejarse del ecuador, hasta el norte» ya no vale")
    for nom, par, mer in (("MAGNA-SIRGAS / Bogotá (3116)", _c16, _RC["meridiano_3116"]),
                          ("MAGNA-SIRGAS / Origen Nacional (9377)", _c93, _RC["meridiano_9377"])):
        cols = sorted(set(lon_c))
        exige(_en(_RC, par[0], "lon") == [min(cols, key=lambda x: abs(x - mer))]
              and _en(_RC, par[1], "lon") == [max(cols)] == [max(cols, key=lambda x: abs(x - mer))],
              f"Colombia, {nom}: «lo menor junto a su meridiano y lo mayor en el extremo oriental» ya no vale")
        exige(_PCV[_IC[nom]]["omega_max"] < 1e-6, f"Colombia, {nom}: «son círculos» y no es conforme")
    exige(_PCV[_IC["MAGNA-SIRGAS / Origen Nacional (9377)"]]["s_min"] < 1,
          "Colombia, 9377: «baja de 1 en el centro» ya no vale")
    exige(0.01 < _RC["omega_max_grados"][_IC["Web Mercator (3857)"]] < 1,
          "Colombia, 3857: «la deformación angular no se ve» ya no vale")
    # El error de 3116.
    centro = {"norte", "centro", "sur"}
    exige(_E3["cor_spearman_distancia_meridiano"] > 0.9,
          "error de 3116: «crece como la distancia al meridiano» y la correlación de rangos no pasa de 0.9")
    exige(all(f["zona"] in centro for f in _men), "error de 3116: lo más claro ya no está en la franja central")
    exige(all(f["zona"] not in centro for f in _may) and _may[1]["zona"] == _may[2]["zona"],
          "error de 3116: lo más oscuro ya no está en los extremos, o el segundo y el tercero no comparten zona")
    exige(PALETA_ERROR_3116 in ("naranja", "verde") and min(M["error_3116"]["valor"]) > 0,
          "error de 3116: «lo más claro / lo más oscuro» supone una paleta secuencial y un valor siempre positivo")
    exige(_may[0]["departamento"].startswith("Archipiélago"),
          "error de 3116: el texto dice «el …» delante del primero, que era el archipiélago")
    # Las invertidas.
    exige(_cm[0] < 0 < _cm[2] and _cm[3] < -60 and _dst["nombre"][_i_dst] == "la Antártida",
          "invertidas: «la Antártida, al sur del golfo de Guinea» ya no vale")
    exige(cs["n_en_colombia"] == 0 and _dst["n"][_i_dst] + cs["n_en_mar"] == cs["n"],
          "invertidas: o alguna cae en Colombia, o el reparto entre tierra y mar no suma")
    exige(_cb[2] < -60 and _cb[1] < 0 < _cb[3], "invertidas: la caja de los rombos ya no es la de Colombia")
    # El redondeo.
    exige(_DG["max_sedes_posicion"] >= 2 and _EN["n_posiciones_dentro"] == M["degradado"]["n2"]
          and _EN["n_posiciones_dentro"] + _EN["n_posiciones_fuera"] == _r2["n_posiciones"]
          and po["n_muestra_mapa"] == M["degradado"]["n"] and round(_r2["desplaz_max_m"]) > _r2["desplaz_max_m"]
          and len(M["degradado"]["malla"]) == _EN["n_lineas_malla"] and _DG["paso_grados"] == _EN["malla_grados"],
          "redondeo: la cuadrícula, la muestra, la malla o «a menos de N m» ya no cuadran con el mapa")
    # El sesgo: lo que se nombra es lo que pinta el mapa.
    _mapa = dict(zip(M["sesgo_localidades"].get("etiquetas", []), M["sesgo_localidades"]["valor"]))
    exige(_EN["localidad_fuera"] not in _mapa and _EN["localidad_fuera"] in G["localidades"]["localidad"]
          and len(_mapa) + 1 == len(G["localidades"]["localidad"]),
          "sesgo: «queda fuera del encuadre; su tasa está en la tabla» ya no vale")
    exige(len(_mapa) == len(_SS["localidad"]) and all(abs(_mapa.get(loc, -1) - p) < 1e-6
                                                     for loc, p in zip(_SS["localidad"], _SS["pct"]))
          and _SS["pct"] == sorted(_SS["pct"], reverse=True),
          "sesgo: las localidades que se nombran no son, con su valor, las del mapa")
    # El geohash.
    gh = M["geohash"]
    cl = max(gh["clase"])
    exige(all(gh["clase"][gh["valor"].index(c["n"])] == cl for c in _GH["mayores"])
          and _GH["clase_clara"] == min(gh["clase"])
          and sum(1 for c in gh["clase"] if c == _GH["clase_clara"]) == _GH["n_claras"]
          and ("sobre todo en" not in DESC_GEOHASH or _GH["claras_n"][0] * 2 > _GH["n_claras"])
          and _GH["claras_n"] == sorted(_GH["claras_n"], reverse=True)
          and len(gh["valor"]) + _GH["fuera"]["n_celdas"] == _n5["n_celdas"],
          "geohash: «las más oscuras», «las más claras» o «sobre todo en …» ya no cuadran con el mapa")
    return malos


GEOMAPAS_JS = (
    "    // ----------------------------------------------------------------\n"
    "    // Los mapas del capítulo 2. La geometría llega cuantizada desde\n"
    "    // precalculo/geo.R, los cortes de clase los calculó classInt en R y\n"
    "    // las indicatrices de Tissot vienen medidas por diferencias finitas\n"
    "    // y descomposición en valores singulares — el navegador no calcula\n"
    "    // ni una de esas cosas, solo las dibuja.\n"
    "    // ----------------------------------------------------------------\n"
    + "    // La vista que eligen los botones de los dos mapas de proyecciones.\n"
    + "    let vistaMundo2 = 0, vistaCo2 = 0;\n"
    + geomapa("cap2-proyecciones", "proyecciones_mundo",
              etiqueta=("El mundo con indicatrices de Tissot en siete vistas: elipses redondas, sin deformación "
                        "angular; elipses grandes, área inflada."),
              vista="vistaMundo2", descripcion=DESC_MUNDO)
    + geomapa("cap2-proyecciones-co", "proyecciones_colombia",
              etiqueta="Colombia bajo Web Mercator, la zona de Bogotá (3116) y el origen nacional (9377).",
              vista="vistaCo2", descripcion=DESC_COLOMBIA)
    + geomapa("cap2-error-3116", "error_3116", paleta=PALETA_ERROR_3116,
              etiqueta="Exceso de área de EPSG:3116 frente al área geodésica, por departamento.",
              descripcion=DESC_ERROR,
              extra="""      tabla: function (d) {
        const filas = d.valor.map((v, i) => `<tr><th scope="row">${(d.etiquetas || [])[i] || (i + 1)}</th>`
          + `<td>${v.toFixed(5)}</td><td>${d.clase[i]}</td></tr>`).join('');
        return `<table><caption>${d.titulo}: valor y clase de cada unidad.</caption><thead><tr>`
          + `<th scope="col">Unidad</th><th scope="col">${d.leyenda}</th>`
          + `<th scope="col">Clase</th></tr></thead><tbody>${filas}</tbody></table>`;
      },
      lectura: (i, d) => `${(d.etiquetas || [])[i]}: ${n5(d.valor[i], 4)} % de área de más en EPSG:3116.`""")
    + geomapa("cap2-invertidos", "invertidos",
              etiqueta=f"Rombos: las {ent(cs['n'])} estaciones donde están. Puntos: las mismas con lon y lat intercambiadas.",
              descripcion=DESC_INVERTIDOS,
              extra="      nombre1: 'con la longitud y la latitud intercambiadas',\n"
                    "      nombre2: 'estaciones donde están'")
    + geomapa("cap2-degradado", "degradado",
              etiqueta="El redondeo a dos decimales convierte un patrón puntual en una retícula.",
              descripcion=DESC_DEGRADADO,
              # Las dos capas con nombre en la leyenda (R-D), los puntos reales
              # translúcidos y pequeños DEBAJO, los rombos de las posiciones
              # redondeadas encima, y la malla entre unos y otros (C2-09).
              extra=f"""      nombre1: 'posiciones reales (muestra)',
      nombre2: 'posiciones que quedan al redondear',
      color: '#FF6600', radio: 2.2, opacidadPuntos: .55, radio2: 3.4, altoMax: 560,
      get capasLineas() {{
        return [{{ lineas: this.fuente.malla, color: 'rgba(1,40,32,.28)', ancho: .7,
                  muestra: 'linea', colorMuestra: 'rgba(1,40,32,.45)',
                  etiqueta: 'malla de {n(_EN['malla_grados'], 2)}°: cada rombo cae en un cruce' }}];
      }}""")
    + geomapa("cap2-sesgo", "sesgo_localidades", paleta="naranja",
              etiqueta=(f"Promedio sobre {ent(_sg['n_replicas'])} realizaciones de un error posicional de "
                        f"{ent(_sg['sigma_m'])} m. {_EN['localidad_fuera']} queda fuera del encuadre."),
              descripcion=DESC_SESGO,
              extra="""      altoMax: 560,
      lectura: (i, d) => `${(d.etiquetas || [])[i]}: cambian de localidad el ${n5(d.valor[i], 2)} % de sus sedes.`,
      tabla: function () {
        const L = GRAF_CAP2.localidades;
        const filas = L.localidad.map((nom, i) => `<tr><th scope="row">${nom}</th><td>${L.n[i]}</td>`
          + `<td>${n5(L.tasa_pct[i], 2)}</td><td>${n5(L.pred_pct[i], 2)}</td><td>${n5(L.compacidad[i], 2)}</td></tr>`).join('');
        return `<table><caption>Las ${L.localidad.length} localidades, de más a menos sedes reasignadas; las de menos de `
          + `${DATOS_CAP2.visto.sesgo.umbral_cuadro} sedes no entran en las correlaciones.</caption><thead><tr>`
          + '<th scope="col">Localidad</th><th scope="col">Sedes</th><th scope="col">% que cambian</th>'
          + '<th scope="col">% que predice Φ(−d/σ)</th><th scope="col">Perímetro / área (km⁻¹)</th>'
          + `</tr></thead><tbody>${filas}</tbody></table>`;
      }""")
    + geomapa("cap2-geohash", "geohash", paleta="verde",
              etiqueta="Las celdas son rectángulos de la rejilla del geohash, no unidades administrativas.",
              descripcion=DESC_GEOHASH,
              # el mismo techo de alto que el mapa del redondeo, con el mismo encuadre (V-12)
              extra="      altoMax: 560,\n      lectura: (i, d) => `Celda ${i + 1} de ${d.n}: ${d.valor[i]} sedes.`")
    + r"""
    // --- Los botones de las dos proyecciones (2026-11-02) ---------------
    // El módulo 3 decía «cambia de proyección con los botones» desde el
    // primer día, y el mapa no tenía ninguno: la botonera iba DENTRO del
    // div del mapa, e `iniciarGeomapas()` reescribe ese innerHTML. Se veía
    // Mercator, y en el módulo 4 Web Mercator, y nada más. Ahora va como
    // HERMANO del mapa, como en el capítulo 3, y la vista vive en una
    // variable que el registro lee con un getter: así la conservan el
    // ResizeObserver, el conmutador de daltonismo y la vuelta al módulo.
    // Los botones se marcan con la vista que ya hay, no con la primera.
    function cablearCap2() {
      [['cap2-proyecciones', () => vistaMundo2, v => { vistaMundo2 = v; }],
       ['cap2-proyecciones-co', () => vistaCo2, v => { vistaCo2 = v; }]].forEach(([id, lee, pon]) => {
        const raiz = mainContent.querySelector(`[data-geomapa="${id}"]`);
        const cont = document.getElementById('ctrl-' + id);
        if (!raiz || !cont || !raiz.__geomapa) return;
        cont.innerHTML = '';
        GEOMAPAS[id].fuente.vistas.forEach((v, i) => {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'geomapa-boton' + (i === lee() ? ' activo' : '');
          b.setAttribute('aria-pressed', String(i === lee()));
          b.textContent = v.nombre;
          b.onclick = () => {
            cont.querySelectorAll('.geomapa-boton').forEach(x => {
              x.classList.remove('activo');
              x.setAttribute('aria-pressed', 'false');
            });
            b.classList.add('activo');
            b.setAttribute('aria-pressed', 'true');
            pon(i);
            raiz.__geomapa.dibuja();
          };
          cont.appendChild(b);
        });
      });
    }
"""
)

# =====================================================================
# Los simuladores
# =====================================================================
# Ninguno calcula nada pesado: todo viene precalculado en R (D9 del plan).
# Y NINGUNO lleva una cifra escrita: todas salen de DATOS_CAP2.
SIMULADORES_JS = r"""
    // EL CONTRATO DEL MOTOR: un simulador DEVUELVE la lista de gráficos
    // de Chart.js que ha creado, y `iniciarSimuladores()` los mete en
    // `graficosActivos` para destruirlos al cambiar de módulo. No hay
    // ninguna función `registrar*`: escribirla de memoria costó un
    // ReferenceError que se llevó por delante `iniciarSimuladores()`
    // entero —y con él todos los simuladores del módulo, no solo el que
    // fallaba—. Es el mismo modo de fallo del defecto nº 2 de A.12.
    const D2 = DATOS_CAP2, G2 = GRAF_CAP2;
    const n5 = (x, d) => Number(x).toFixed(d == null ? 5 : d);
    // Los miles, agrupados SIEMPRE con U+202F, como `ent()` en la prosa (C2-23):
    // `toLocaleString('es-ES')` no agrupa los números de cuatro cifras, y las
    // lecturas decían «4991 km²» con la prosa diciendo «4 991».
    const miles = x => String(Math.round(Number(x))).replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f');

    function lectura(raiz, filas) {
      const caja = raiz.querySelector('.simulador-lectura');
      if (!caja) return;
      caja.innerHTML = filas.map(f =>
        `<span class="lectura-item"><span class="lectura-etiqueta">${f[0]}</span> ` +
        `<span class="lectura-valor">${f[1]}</span></span>`).join('');
    }

    function botonera(raiz, opciones, alPulsar) {
      const cont = raiz.querySelector('.simulador-controles');
      if (!cont) return;
      cont.innerHTML = '';
      opciones.forEach((op, i) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'sim-btn' + (i === 0 ? ' active' : '');
        b.setAttribute('aria-pressed', String(i === 0));
        b.textContent = op.etiqueta;
        b.onclick = () => {
          cont.querySelectorAll('.sim-btn').forEach(x => {
            x.classList.remove('active');
            x.setAttribute('aria-pressed', 'false');
          });
          b.classList.add('active');
          b.setAttribute('aria-pressed', 'true');
          alPulsar(op.valor);
        };
        cont.appendChild(b);
      });
    }

    // --- Rótulos junto a puntos concretos (R2, C2-07) -----------------
    // Chart.js no los trae sin un complemento, y uno de quince líneas no
    // merece una dependencia. Un conjunto de datos con `rotulos: [...]`
    // escribe cada texto junto a su punto; el lado se elige para que no se
    // salga por la derecha del área del gráfico.
    const ROTULOS2 = { id: 'rotulosCap2', afterDatasetsDraw(c) {
      const cx = c.ctx;
      c.data.datasets.forEach((ds, i) => {
        if (!ds.rotulos || !c.isDatasetVisible(i)) return;
        c.getDatasetMeta(i).data.forEach((el, k) => {
          const t = ds.rotulos[k];
          if (!t) return;
          cx.save();
          cx.font = '600 12px Montserrat, sans-serif';
          // `rotulosLado: 'izquierda'` para las curvas que SUBEN: arriba a la
          // derecha el rótulo montaba sobre la curva («Oslo» sobre N a 375 px,
          // verificación de R2, V-04). Si a la izquierda no cabe, va a la derecha.
          const w = cx.measureText(t).width;
          const derecha = ds.rotulosLado === 'izquierda'
            ? el.x - 7 - w < c.chartArea.left
            : el.x < c.chartArea.left + 0.7 * (c.chartArea.right - c.chartArea.left);
          cx.fillStyle = '#012820';
          cx.textBaseline = 'bottom';
          cx.textAlign = derecha ? 'left' : 'right';
          cx.fillText(t, el.x + (derecha ? 7 : -7), el.y - 4);
          cx.restore();
        });
      });
    } };
    // Una línea vertical de referencia, con su rótulo arriba (R2, C2-06 y
    // C2-21): el radio pedido del buffer, los meridianos centrales.
    // El rótulo va al lado donde CABE, medido; si no cabe a ninguno, se prueba
    // la siguiente de sus `alternativas` (más corta o en más líneas) en vez de
    // cortarlo contra el borde, que es lo que pasaba a 375 px con «meridiano
    // de 9377» (verificación de R2, V-04). `lado` fija la preferencia; las
    // líneas de cada rótulo se apilan debajo de las del anterior, sin pisarse.
    // Con `arriba`, el rótulo va encima del área del gráfico, en el margen que
    // el gráfico reserva (`layout.padding.top`), y no tapa la primera barra.
    const verticales2 = (lista, opc = {}) => ({ id: 'verticalesCap2', afterDatasetsDraw(c) {
      const cx = c.ctx, x = c.scales.x, a = c.chartArea;
      let fila = 0;
      lista().forEach(v => {
        const px = x.getPixelForValue(v.x);
        if (!(px >= a.left - 1 && px <= a.right + 1)) return;
        cx.save();
        cx.strokeStyle = v.color || '#475569';
        cx.lineWidth = 1.5;
        cx.setLineDash([5, 4]);
        cx.beginPath(); cx.moveTo(px, a.top); cx.lineTo(px, a.bottom); cx.stroke();
        cx.setLineDash([]);
        cx.font = '600 11px Montserrat, sans-serif';
        cx.fillStyle = v.color || '#334155';
        const cands = [v.texto].concat(v.alternativas || []).map(t => Array.isArray(t) ? t : [t]);
        const ancho = ls => Math.max(...ls.map(t => cx.measureText(t).width));
        const cabe = (ls, der) => der ? px + 4 + ancho(ls) <= a.right : px - 4 - ancho(ls) >= a.left;
        const pref = v.lado === 'izquierda' ? [false, true] : v.lado === 'derecha' ? [true, false]
                   : px < a.left + 0.6 * (a.right - a.left) ? [true, false] : [false, true];
        // Primero el lado preferido con cada alternativa, y solo después el otro: a 375 px
        // «meridiano de 3116» cabía a la derecha y pisaba la línea de 9377; «3116», a su izquierda.
        let lineas = null, derecha = true;
        busca: for (const dd of pref) for (const ls of cands)
          if (cabe(ls, dd)) { lineas = ls; derecha = dd; break busca; }
        if (!lineas) { lineas = cands[cands.length - 1]; derecha = a.right - px >= px - a.left; }
        cx.textAlign = derecha ? 'left' : 'right';
        const xt = px + (derecha ? 4 : -4);
        if (opc.arriba) {
          cx.textBaseline = 'bottom';
          lineas.forEach((t, j) => cx.fillText(t, xt, a.top - 3 - 13 * (lineas.length - 1 - j)));
        } else {
          cx.textBaseline = 'top';
          lineas.forEach((t, j) => cx.fillText(t, xt, a.top + 2 + 14 * (fila + j)));
          fila += lineas.length;
        }
        cx.restore();
      });
    } });
    // El índice de una latitud publicada dentro de una tabla: se busca, no se supone.
    const indiceDe = (lista, v) => {
      const i = lista.findIndex(x => Math.abs(x - v) < 1e-9);
      if (i < 0) throw new Error('la latitud ' + v + ' no está en la tabla publicada');
      return i;
    };
    // Un simulador que REHACE su gráfico al pulsar devuelve un envoltorio que
    // destruye el que esté vivo (ver `formatos`).
    // `pon` recibe una FUNCIÓN que crea el gráfico, y destruye el anterior antes
    // de llamarla: Chart.js no deja crear uno sobre un lienzo que sigue en uso.
    const vivo = () => { let g = null; return { pon: f => { if (g) g.destroy(); g = null; g = f(); },
                                                 fin: [{ destroy: () => { if (g) g.destroy(); } }] }; };

    // --- Módulo 1 · los dos radios de curvatura ----------------------
    // Eje de latitud LINEAL y sin `tension` (C2-07): con las cinco latitudes
    // de la tabla en un eje de categorías la spline dibujaba entre 0° y
    // 4.71° un valle que la fórmula no tiene. La curva es la de R cada 5°;
    // los dos sitios del texto van rotulados con su nombre.
    SIMULADORES['radios'] = function (raiz) {
      const r = D2.elipsoide.radios, c = G2.radios, ci = c.ciudades;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const curva = k => c.lat.map((la, i) => ({ x: la, y: c[k][i] }));
      const sitios = k => ci.lat.map(la => ({ x: la, y: r[k][indiceDe(r.lat, la)] / 1000 }));
      const g = new Chart(ctx, {
        type: 'line',
        data: { datasets: [
          { label: 'N (primer vertical), km', data: curva('N_km'),
            borderColor: '#1a7358', backgroundColor: '#1a7358', tension: 0, pointRadius: 0 },
          { label: 'M (meridiano), km', data: curva('M_km'),
            borderColor: '#FF6600', backgroundColor: '#FF6600', tension: 0, pointRadius: 0 },
          { type: 'scatter', label: ci.nombre.join(' y '), data: sitios('N'), rotulos: ci.nombre, rotulosLado: 'izquierda',
            backgroundColor: '#ffffff', borderColor: '#012820', borderWidth: 2, pointRadius: 5 },
          { type: 'scatter', label: ci.nombre.join(' y ') + ' (M)', data: sitios('M'),
            backgroundColor: '#ffffff', borderColor: '#012820', borderWidth: 2, pointRadius: 5 }
        ] },
        plugins: [ROTULOS2],
        options: { responsive: true, maintainAspectRatio: false,
          plugins: { legend: { labels: { filter: it => !/\(M\)$/.test(it.text) } } },
          scales: { y: { title: { display: true, text: 'radio de curvatura (km)' } },
                    x: { type: 'linear', min: c.lat[0], max: c.lat[c.lat.length - 1],
                         title: { display: true, text: 'latitud (°)' } } } }
      });
      lectura(raiz, [
        ['N − M en el ecuador', n5(r.n_menos_m_km[0], 3) + ' km'],
        ['N / M en el ecuador', n5(r.razon_N_M[0])],
        ['N / M a ' + n5(r.lat[r.lat.length - 1], 0) + '°', n5(r.razon_N_M[r.razon_N_M.length - 1])]
      ]);
      return [g];
    };

    // --- Módulo 2 · cuánto mide un grado -----------------------------
    // Dos vistas (C2-08): los dos grados desde cero, donde el de longitud se
    // hunde hacia el polo, y el de latitud de cerca, donde se ve que sobre el
    // elipsoide crece y sobre la esfera es plano. Con un solo eje de 0 a
    // 120 000 m las dos líneas de latitud se montaban una sobre otra.
    SIMULADORES['grados'] = function (raiz) {
      const g0 = D2.grados, c = G2.grados, ci = G2.radios.ciudades;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const v = vivo();
      let modo = 'ambos';
      const curva = k => c.lat.map((la, i) => ({ x: la, y: c[k][i] }));
      function pinta() {
        const ds = [];
        if (modo === 'ambos') ds.push(
          { label: 'un grado de longitud (m)', data: curva('lon_elip_m'),
            borderColor: '#FF6600', backgroundColor: '#FF6600', tension: 0, pointRadius: 0 },
          { type: 'scatter', label: ci.nombre.join(' y '), rotulos: ci.nombre,
            data: ci.lat.map(la => ({ x: la, y: g0.lon_m_elipsoide[indiceDe(g0.lat, la)] })),
            backgroundColor: '#ffffff', borderColor: '#012820', borderWidth: 2, pointRadius: 5 });
        ds.push(
          { label: 'un grado de latitud, sobre el elipsoide (m)', data: curva('lat_elip_m'),
            borderColor: '#1a7358', backgroundColor: '#1a7358', tension: 0, pointRadius: 0 },
          { label: 'un grado de latitud, sobre la esfera (m)', data: curva('lat_esf_m'),
            borderColor: '#8a3d00', backgroundColor: '#8a3d00', borderDash: [6, 4], tension: 0, pointRadius: 0 });
        v.pon(() => new Chart(ctx, {
          type: 'line', data: { datasets: ds }, plugins: [ROTULOS2],
          options: { responsive: true, maintainAspectRatio: false,
            scales: { y: { beginAtZero: modo === 'ambos', title: { display: true, text: 'metros' } },
                      x: { type: 'linear', min: c.lat[0], max: c.lat[c.lat.length - 1],
                           title: { display: true, text: 'latitud (°)' } } } }
        }));
        lectura(raiz, modo === 'ambos' ? [
          ['longitud, ecuador', n5(g0.lon_m_elipsoide[0], 2) + ' m'],
          ['longitud, ' + n5(g0.lat[g0.lat.length - 1], 0) + '°', n5(g0.lon_m_elipsoide[g0.lon_m_elipsoide.length - 1], 2) + ' m'],
          [ci.nombre.join(' / '), n5(g0.bogota_vs_oslo, 4) + '×']
        ] : [
          ['latitud sobre el elipsoide, ecuador', n5(g0.lat_m_elipsoide[0], 2) + ' m'],
          ['a ' + n5(g0.lat[g0.lat.length - 1], 0) + '°', n5(g0.lat_m_elipsoide[g0.lat_m_elipsoide.length - 1], 2) + ' m'],
          ['recorrido sobre el elipsoide', n5(g0.lat_elipsoide_recorrido_m, 2) + ' m'],
          ['sobre la esfera', n5(g0.lat_m_esfera[0], 2) + ' m en todas']
        ]);
      }
      botonera(raiz, [{ etiqueta: 'Los dos grados', valor: 'ambos' },
                      { etiqueta: 'El de latitud, de cerca', valor: 'cerca' }],
               m => { modo = m; pinta(); });
      pinta();
      return v.fin;
    };

    // --- Módulo 5 · reetiquetar contra reproyectar -------------------
    // Las dos preguntas del módulo, vértice a vértice (C2-04): ¿conserva sus
    // cifras?, ¿sigue en su sitio? st_set_crs conserva las cifras y pierde el
    // sitio; st_transform cambia las cifras y conserva el sitio. Antes el eje
    // mezclaba un conteo con el logaritmo de una resta de metros y grados.
    SIMULADORES['etiquetar'] = function (raiz) {
      const e = D2.etiquetar, s = e.sitio;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: ['con las mismas cifras', 'en el mismo sitio (a menos de ' + n5(s.umbral_m, 3) + ' m)'],
          datasets: [
            { label: 'st_set_crs (reetiquetar)', corto: 'st_set_crs', data: [s.set_crs_mismas_cifras, s.set_crs_siguen],
              backgroundColor: '#FF6600' },
            { label: 'st_transform (reproyectar)', corto: 'st_transform', data: [s.transform_mismas_cifras, s.transform_siguen],
              backgroundColor: '#012820' }
          ]
        },
        // Cada barra lleva su función escrita encima (verificación de R2, V-05): en
        // cada grupo solo hay una barra, y con deuteranopía el marrón y el verde
        // de antes daban el mismo gris. Naranja claro y verde casi negro se
        // distinguen también por la luminosidad.
        plugins: [{ id: 'rotulaBarrasEtiquetar', afterDatasetsDraw(c) {
          const cx = c.ctx;
          c.data.datasets.forEach((ds, i) => c.getDatasetMeta(i).data.forEach((el, k) => {
            if (!ds.data[k]) return;
            cx.save();
            cx.font = '600 11px Fira Code, monospace';
            cx.fillStyle = '#012820';
            cx.textBaseline = 'bottom';
            // centrado sobre la barra, pero sin salirse del lienzo: a 375 px «st_transform»
            // sobre la barra de la derecha se cortaba contra el borde
            const w = cx.measureText(ds.corto).width;
            const xc = Math.min(Math.max(el.x, w / 2 + 2), c.width / (c.currentDevicePixelRatio || 1) - w / 2 - 2);
            cx.textAlign = 'center';
            cx.fillText(ds.corto, xc, el.y - 3);
            cx.restore();
          }));
        } }],
        options: { responsive: true, maintainAspectRatio: false, layout: { padding: { top: 16 } },
          scales: { y: { beginAtZero: true, max: e.n_vertices,
                         title: { display: true, text: 'vértices, de ' + miles(e.n_vertices) } } } }
      });
      lectura(raiz, [
        ['vértices de la capa', miles(e.n_vertices)],
        ['set_crs: mismas cifras / en su sitio', miles(s.set_crs_mismas_cifras) + ' / ' + miles(s.set_crs_siguen)],
        ['transform: mismas cifras / en su sitio', miles(s.transform_mismas_cifras) + ' / ' + miles(s.transform_siguen)],
        ['«longitud» tras reetiquetar', miles(e.lon_absurda) + '°']
      ]);
      return [g];
    };

    // --- Módulo 6 · la misma geometría, tres medidas -----------------
    // Las DIFERENCIAS con el elipsoide, desde cero (C2-05): con el eje de
    // las áreas arrancando en 1 138 000 km², un 0.44 % parecía ocho veces lo
    // otro. Y los municipios, que el texto prometía: el exceso de la esfera
    // en cada uno, todos por encima de cero, frente a su latitud.
    SIMULADORES['medir'] = function (raiz) {
      const m = D2.medir.colombia, mu = D2.medir.municipios, gm = G2.medir_municipios;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const v = vivo();
      let modo = 'pais';
      function pinta() {
        if (modo === 'pais') {
          v.pon(() => new Chart(ctx, {
            type: 'bar',
            data: { labels: ['esfera (s2)', 'proyectada (9377)'],
              datasets: [{ label: 'km² de más sobre el área del elipsoide',
                data: [m.dif_esfera_km2, m.dif_9377_km2], backgroundColor: ['#FF6600', '#1a7358'] }] },
            options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y',
              plugins: { legend: { display: false } },
              scales: { x: { beginAtZero: true, title: { display: true, text: 'km² de más sobre el área del elipsoide' } } } }
          }));
          lectura(raiz, [
            ['área sobre el elipsoide', miles(m.area_elipsoide_km2) + ' km²'],
            ['la esfera infla', miles(m.dif_esfera_km2) + ' km² (' + n5(m.dif_esfera_pct) + ' %)'],
            ['9377 se pasa', miles(m.dif_9377_km2) + ' km² (' + n5(m.dif_9377_pct) + ' %)'],
            ['caben, sumados, los', miles(mu.equivalente_a_municipios) + ' municipios más pequeños']
          ]);
        } else {
          v.pon(() => new Chart(ctx, {
            type: 'scatter',
            data: { datasets: [{ label: 'cada municipio: % de área de más en la esfera',
              data: gm.lat.map((la, i) => ({ x: la, y: gm.exceso_pct[i] })),
              backgroundColor: 'rgba(255,102,0,.55)', borderColor: '#8a3d00', borderWidth: .5, pointRadius: 2.5 }] },
            options: { responsive: true, maintainAspectRatio: false,
              scales: { y: { beginAtZero: true, title: { display: true, text: '% de área de más (esfera frente a elipsoide)' } },
                        x: { title: { display: true, text: 'latitud del centroide (°)' } } } }
          }));
          lectura(raiz, [
            ['municipios', miles(mu.n)],
            ['razón esfera / elipsoide, mínima', n5(mu.razon_min)],
            ['mediana', n5(mu.razon_med)],
            ['máxima', n5(mu.razon_max)]
          ]);
        }
      }
      botonera(raiz, [{ etiqueta: 'El país', valor: 'pais' },
                      { etiqueta: 'Los ' + miles(mu.n) + ' municipios', valor: 'municipios' }],
               x => { modo = x; pinta(); });
      pinta();
      return v.fin;
    };

    // --- Módulo 7 · los tres formatos --------------------------------
    SIMULADORES['formatos'] = function (raiz) {
      const f = D2.formatos;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      let modo = 'muestra';
      let g = null;
      const muestra = miles(f.n_rasgos) + ' municipios';
      function pinta() {
        if (g) { g.destroy(); }
        // El país en MB, no en KB (C2-26): la lectura hablaba en MB y el eje
        // llegaba a 200 000 KB.
        const datos = modo === 'muestra'
          ? [f.shapefile.bytes / 1000, f.gpkg.bytes / 1000, f.geojson.bytes / 1000]
          : [null, f.pais.gpkg_mb, f.pais.geojson_mb];
        const unidad = modo === 'muestra' ? 'KB' : 'MB';
        g = new Chart(ctx, {
          type: 'bar',
          data: { labels: ['Shapefile', 'GeoPackage', 'GeoJSON'],
            datasets: [{ label: unidad + (modo === 'muestra' ? ' (' + muestra + ')' : ' (el país entero)'),
              data: datos, backgroundColor: ['#8a3d00', '#1a7358', '#FF6600'] }] },
          options: { responsive: true, maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, title: { display: true, text: unidad } } } }
        });
        lectura(raiz, modo === 'muestra' ? [
          ['archivos del shapefile', String(f.shapefile.n_archivos)],
          ['nombres que cambia sf', f.shapefile.n_cambiados_sf + ' de ' + f.shapefile.n_campos],
          ['GeoJSON / Shapefile', n5(f.geojson.razon_sobre_shp, 3) + '×']
        ] : [
          ['Shapefile', f.pais.shapefile_en_datos ? 'sin medir' : 'sin barra: los datos del curso no traen el país en Shapefile'],
          ['GeoPackage', n5(f.pais.gpkg_mb, 1) + ' MB'],
          ['GeoJSON', n5(f.pais.geojson_mb, 1) + ' MB'],
          ['razón', n5(f.pais.razon, 3) + '×']
        ]);
      }
      botonera(raiz, [{ etiqueta: muestra, valor: 'muestra' },
                      { etiqueta: 'el país entero', valor: 'pais' }],
               v => { modo = v; pinta(); });
      pinta();
      // Este simulador REHACE el gráfico al pulsar, así que no puede
      // devolver la instancia: devuelve un envoltorio que destruye la
      // que esté viva en ese momento. Sin él, `graficosActivos` guardaría
      // el primero y los siguientes se acumularían.
      return [{ destroy: () => { if (g) g.destroy(); } }];
    };

    // --- Módulo 4 · el error de cada municipio, 3116 frente a 9377 ----
    // La nube que la tabla por bandas resume (C2-21): cada municipio dos
    // veces, con su error de área en 3116 y en 9377, frente a la longitud de
    // su centroide, y los dos meridianos centrales. El archipiélago va
    // aparte: con él dentro, el eje vertical aplasta todo el continente.
    SIMULADORES['error-municipios'] = function (raiz) {
      const e = G2.error_municipios, ep = D2.epsg, isla = new Set(e.insular);
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const v = vivo();
      let modo = 'continente';
      const nube = k => e.lon.map((x, i) => (modo === 'todo' || !isla.has(i)) ? { x, y: e[k][i] } : null)
                             .filter(p => p);
      const meridianos = () => [
        { x: e.meridianos.e3116, texto: 'meridiano de 3116', color: '#8a3d00', lado: 'izquierda',
          alternativas: [['meridiano', 'de 3116'], '3116'] },
        { x: e.meridianos.e9377, texto: 'meridiano de 9377', color: '#012820', lado: 'derecha',
          alternativas: [['meridiano', 'de 9377'], '9377'] }];
      function pinta() {
        v.pon(() => new Chart(ctx, {
          type: 'scatter',
          data: { datasets: [
            { label: 'EPSG:3116 (círculos)', data: nube('err_3116_pct'), pointStyle: 'circle',
              backgroundColor: 'rgba(255,102,0,.55)', borderColor: '#8a3d00', borderWidth: .5, pointRadius: 2.5 },
            { label: 'EPSG:9377 (cuadrados)', data: nube('err_9377_pct'), pointStyle: 'rect',
              backgroundColor: 'rgba(26,115,88,.55)', borderColor: '#012820', borderWidth: .5, pointRadius: 2.5 }
          ] },
          plugins: [verticales2(meridianos)],
          options: { responsive: true, maintainAspectRatio: false,
            scales: {
              // en valor absoluto (V-10): 9377 encoge el área cerca de su meridiano
              y: { title: { display: true, text: '|error de área| del municipio (%)' },
                   grid: { color: c => c.tick && c.tick.value === 0 ? '#334155' : 'rgba(0,0,0,.08)' } },
              x: { title: { display: true, text: 'longitud del centroide (°)' } } } }
        }));
        lectura(raiz, modo === 'continente' ? [
          ['municipios del continente', miles(ep.continente.n)],
          ['mediana, 3116 / 9377', n5(ep.continente.med_3116_pct) + ' % / ' + n5(ep.continente.med_9377_pct) + ' %'],
          ['peor caso, 3116 / 9377', n5(ep.continente.max_3116_pct) + ' % / ' + n5(ep.continente.max_9377_pct) + ' %']
        ] : [
          ['municipios del archipiélago', miles(ep.archipielago.n)],
          ['3116 allí', ep.archipielago.err_3116_pct.map(x => n5(x)).join(' y ') + ' %'],
          ['9377 allí', ep.archipielago.err_9377_pct.map(x => n5(x)).join(' y ') + ' %']
        ]);
      }
      botonera(raiz, [{ etiqueta: 'El continente', valor: 'continente' },
                      { etiqueta: 'Con el archipiélago', valor: 'todo' }],
               x => { modo = x; pinta(); });
      pinta();
      return v.fin;
    };

    // --- Módulo 8 · el intercambio de columnas -----------------------
    SIMULADORES['invertir'] = function (raiz) {
      const c = D2.csv_sf;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'bar',
        data: { labels: c.destino.nombre,
          datasets: [{ label: 'estaciones que aterrizan ahí', data: c.destino.n,
            backgroundColor: ['#8a3d00', '#FF6600', '#1a7358', '#7cc0aa'] }] },
        options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y',
          plugins: { legend: { display: false } },
          scales: { x: { beginAtZero: true } } }
      });
      lectura(raiz, [
        ['estaciones', miles(c.n)],
        ['desplazamiento medio', miles(c.desplazamiento_km_med) + ' km'],
        ['el menos desplazado', miles(c.desplazamiento_km_min) + ' km'],
        ['caen en Colombia', String(c.n_en_colombia)]
      ]);
      return [g];
    };

    // --- Módulo 9 · degradar la posición -----------------------------
    // σ en un eje LINEAL (C2-12): con 50, 150 y 500 m equiespaciados la curva
    // parecía acelerar, y es casi proporcional. Diez σ desde R, con la banda
    // de ± dos errores de Monte Carlo, y la tasa que predice sede a sede
    // P = Φ(−d/σ), con d la distancia de cada sede al borde de su localidad.
    // Las σ de la prosa (50, 150 y 500 m) son las mismas realizaciones.
    SIMULADORES['degradar'] = function (raiz) {
      const p = D2.posicional, c = G2.degradar, mc = p.mecanismo;
      const obj = SOL_CAP2.e5.solucion.objetivo_pct;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const xy = ys => c.sigma_m.map((s, i) => ({ x: s, y: ys[i] }));
      const sMax = c.sigma_m[c.sigma_m.length - 1];
      const g = new Chart(ctx, {
        type: 'line',
        data: { datasets: [
          { label: 'media + 2 EMC', data: xy(c.pct_medio.map((v, i) => v + 2 * c.emc_pct[i])),
            borderColor: 'rgba(255,102,0,0)', pointRadius: 0, tension: 0, fill: false },
          { label: 'media − 2 EMC', data: xy(c.pct_medio.map((v, i) => v - 2 * c.emc_pct[i])),
            borderColor: 'rgba(255,102,0,0)', backgroundColor: 'rgba(255,102,0,.25)', pointRadius: 0,
            tension: 0, fill: '-1' },
          { label: 'simulado: % de sedes que cambian de localidad (media de ' + c.n_replicas + ' réplicas)',
            data: xy(c.pct_medio), borderColor: '#FF6600', backgroundColor: '#FF6600', tension: 0, pointRadius: 3.5 },
          { label: 'lo que predice Φ(−d/σ), sede a sede', data: xy(c.pred_pct),
            borderColor: '#012820', backgroundColor: '#012820', borderDash: [6, 4], tension: 0, pointRadius: 0 },
          { label: 'requisito del ejercicio 5 (' + obj + ' %)', data: [{ x: 0, y: obj }, { x: sMax, y: obj }],
            borderColor: '#8a8a8a', borderDash: [2, 3], pointRadius: 0, tension: 0 }
        ] },
        options: { responsive: true, maintainAspectRatio: false,
          plugins: { legend: { labels: { filter: it => !/EMC$/.test(it.text) } } },
          scales: { y: { beginAtZero: true, title: { display: true, text: '% de sedes que cambian de localidad' } },
                    x: { type: 'linear', min: 0, max: sMax, title: { display: true, text: 'σ del error de posición (m)' } } } }
      });
      lectura(raiz, [
        ['réplicas por punto', c.n_replicas],
        ['tasa global a ' + p.sesgo.sigma_m + ' m', n5(p.sesgo.tasa_global_pct) + ' % ± ' + n5(p.sesgo.emc_global_pct)],
        ['lo que predice Φ(−d/σ)', n5(mc.tasa_pred_global_pct) + ' %'],
        ['la mejor localidad', n5(p.sesgo.tasa_min_pct, p.sesgo.mc.dec_tasa_min) + ' %'],
        ['la peor', n5(p.sesgo.tasa_max_pct, p.sesgo.mc.dec_tasa_max) + ' %']
      ]);
      return [g];
    };

    // --- Módulo 9 · el mecanismo, localidad a localidad ---------------
    // Lo que el recuadro afirma, dibujado (C2-11): la tasa de cada localidad
    // frente a perímetro/área, que la explica a medias, y frente a la media de
    // Φ(−d/σ) de sus sedes, que la explica casi entera. Las localidades de
    // menos de 30 sedes se ven, huecas, pero no entran en las correlaciones.
    SIMULADORES['mecanismo'] = function (raiz) {
      const L = G2.localidades, mc = D2.posicional.mecanismo, sg = D2.posicional.sesgo;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const v = vivo();
      let modo = 'mecanismo';
      const puntos = (dentro, kx) => L.localidad.map((nom, i) =>
        (L.en_correlacion[i] === 1) === dentro ? { x: L[kx][i], y: L.tasa_pct[i], nombre: nom, n: L.n[i] } : null)
        .filter(p => p);
      function pinta() {
        const kx = modo === 'mecanismo' ? 'pred_pct' : 'compacidad';
        const ds = [
          { label: 'localidades con ' + D2.visto.sesgo.umbral_cuadro + ' sedes o más', data: puntos(true, kx),
            backgroundColor: '#FF6600', borderColor: '#8a3d00', borderWidth: 1, pointRadius: 5 },
          { label: 'con menos (fuera de la correlación)', data: puntos(false, kx), pointStyle: 'triangle',
            backgroundColor: '#ffffff', borderColor: '#475569', borderWidth: 1.5, pointRadius: 6 }];
        if (modo === 'mecanismo') {
          const hi = Math.max(...L.tasa_pct, ...L.pred_pct);
          ds.push({ type: 'line', label: 'simulado = predicho', data: [{ x: 0, y: 0 }, { x: hi, y: hi }],
                    borderColor: '#012820', borderDash: [6, 4], pointRadius: 0, tension: 0,
                    pointStyle: 'line' });   // en la leyenda, una raya y no un círculo
        }
        v.pon(() => new Chart(ctx, {
          type: 'scatter', data: { datasets: ds },
          options: { responsive: true, maintainAspectRatio: false,
            // la muestra de la leyenda con la forma del punto (V-06): sin
            // `usePointStyle` salían cuadrados para círculos y triángulos
            plugins: { legend: { labels: { usePointStyle: true } },
                       tooltip: { callbacks: { label: t => t.raw.nombre
              ? `${t.raw.nombre} (${t.raw.n} sedes): ${n5(t.raw.y, 2)} % frente a ${n5(t.raw.x, 2)}` : '' } } },
            scales: {
              y: { beginAtZero: true, title: { display: true, text: '% de sedes que cambian (simulado, ' + sg.sigma_m + ' m)' } },
              x: { beginAtZero: true, title: { display: true, text: modo === 'mecanismo'
                ? '% que predice Φ(−d/σ), media de sus sedes' : 'perímetro / área (km⁻¹)' } } } }
        }));
        // Cada vista lee lo suyo (V-06), y solo lo que no depende de la semilla
        // de la simulación (V-02): r por encima del umbral, no con cuatro
        // decimales, y el error de Monte Carlo de cada tasa en lugar de la
        // localidad que más se aparta, que cambia de una semilla a otra.
        const rb = mc.robusto;
        lectura(raiz, modo === 'mecanismo' ? [
          ['localidades en la correlación', mc.n_localidades],
          ['r con Φ(−d/σ)', 'más de ' + n5(rb.corr_supera, 2)],
          ['error de Monte Carlo de cada tasa', n5(rb.emc_localidad_pp[0], 2) + ' a ' + n5(rb.emc_localidad_pp[1], 2) + ' puntos']
        ] : [
          ['localidades en la correlación', mc.n_localidades],
          ['r con perímetro / área', n5(mc.corr_compacidad, 2)],
          ['r con Φ(−d/σ), para comparar', 'más de ' + n5(rb.corr_supera, 2)]
        ]);
      }
      botonera(raiz, [{ etiqueta: 'Frente a Φ(−d/σ)', valor: 'mecanismo' },
                      { etiqueta: 'Frente a perímetro / área', valor: 'compacidad' }],
               x => { modo = x; pinta(); });
      pinta();
      return v.fin;
    };

    // --- Módulo 10 · las relaciones DE-9IM ---------------------------
    // La matriz como REJILLA 3×3 (C2-14), con A y B rotulados en el dibujo:
    // la cadena de nueve caracteres no decía qué fila era de quién, y la
    // matriz no es simétrica («contiene» y «dentro» son traspuestas). Las
    // cajas de A y de B vienen de R, las mismas con que calculó la matriz.
    // El lienzo se repinta con un ResizeObserver que se DESCONECTA al
    // cambiar de módulo (C2-13): antes se dimensionaba una vez y al girar la
    // tableta los polígonos se salían del recuadro.
    SIMULADORES['de9im'] = function (raiz) {
      const t = D2.topologia.de9im;
      const canvas = raiz.querySelector('canvas');
      const ctx = canvas.getContext('2d');
      const marco = canvas.parentElement;
      let rejilla = raiz.querySelector('.de9im-rejilla');
      if (!rejilla) {
        rejilla = document.createElement('div');
        rejilla.className = 'de9im-rejilla tabla-caja';
        marco.insertAdjacentElement('afterend', rejilla);
      }
      const todas = [t.caja_a, ...t.caja_b];
      const lo = Math.min(...todas.map(c => Math.min(c[0], c[1]))) - 0.5;
      const hi = Math.max(...todas.map(c => Math.max(c[2], c[3]))) + 0.5;
      // La frontera es ∂ y no B (verificación de R2, V-09): con «B» por
      // frontera, la cabecera de la frontera de B repetía la letra y se leía como una errata.
      const ETQ = ['I', '∂', 'E'];
      const TONO = { F: ['#ffffff', '#012820'], 0: ['#d9efe6', '#012820'], 1: ['#7cc0aa', '#012820'], 2: ['#1a7358', '#ffffff'] };
      let cual = t.caso[0];
      function pinta() {
        const dpr = window.devicePixelRatio || 1;
        const w = marco.clientWidth || 300, h = marco.clientHeight || 260;
        canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
        canvas.style.width = w + 'px'; canvas.style.height = h + 'px';
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, w, h);
        const s = Math.min((w - 20) / (hi - lo), (h - 20) / (hi - lo));
        const ox = (w - s * (hi - lo)) / 2, oy = (h + s * (hi - lo)) / 2;
        const px = v => ox + (v - lo) * s, py = v => oy - (v - lo) * s;
        const i = t.caso.indexOf(cual), b = t.caja_b[i], a = t.caja_a;
        const caja = (c, relleno, borde, trazo) => {
          ctx.beginPath();
          ctx.rect(px(c[0]), py(c[3]), (c[2] - c[0]) * s, (c[3] - c[1]) * s);
          ctx.fillStyle = relleno; ctx.fill();
          ctx.setLineDash(trazo); ctx.strokeStyle = borde; ctx.lineWidth = 2.5; ctx.stroke();
          ctx.setLineDash([]);
        };
        caja(a, 'rgba(26,115,88,.35)', '#012820', []);
        caja(b, 'rgba(255,102,0,.35)', '#8a3d00', [7, 4]);
        ctx.font = '700 15px Montserrat, sans-serif';
        ctx.textBaseline = 'top'; ctx.textAlign = 'left';
        ctx.fillStyle = '#012820';
        ctx.fillText('A', px(a[0]) + 6, py(a[3]) + 5);
        ctx.textBaseline = 'bottom'; ctx.textAlign = 'right';
        ctx.fillStyle = '#8a3d00';
        ctx.fillText('B', px(b[2]) - 6, py(b[1]) - 5);
        const m = t.matriz[i];
        const celda = (r, c) => { const x = m[3 * r + c], tn = TONO[x];
          return `<td style="background:${tn[0]};color:${tn[1]};text-align:center;font-weight:700">${x}</td>`; };
        rejilla.innerHTML = `<table><caption>Matriz DE-9IM de «${cual}»: la dimensión de la intersección entre el `
          + `interior (I), la frontera (∂) y el exterior (E) de A, en las filas, y de B, en las columnas. `
          + `F = vacía, 0 = puntos, 1 = líneas, 2 = área; cuanto más oscura la celda, mayor la dimensión.</caption>`
          + `<thead><tr><th scope="col"></th>${ETQ.map(e => `<th scope="col">${e + '(B)'}</th>`).join('')}</tr></thead><tbody>`
          + ETQ.map((e, r) => `<tr><th scope="row">${e + '(A)'}</th>${[0, 1, 2].map(c => celda(r, c)).join('')}</tr>`).join('')
          + '</tbody></table>';
        lectura(raiz, [
          ['relación', cual],
          ['DE-9IM', m],
          ['predicado', t.predicado[i] + '(A, B)']
        ]);
      }
      botonera(raiz, t.caso.map(c => ({ etiqueta: c, valor: c })),
               v => { cual = v; pinta(); });
      pinta();
      const ro = typeof ResizeObserver === 'function' ? new ResizeObserver(() => pinta()) : null;
      if (ro) ro.observe(marco);
      return [{ destroy: () => { if (ro) ro.disconnect(); } }];
    };

    // --- Módulo 10 · el buffer según el CRS --------------------------
    // El RADIO REAL, sobre el elipsoide, del centro a cada vértice (C2-06):
    // una barra va del radio más corto al más largo, y la línea es el radio
    // pedido. Las áreas en barras desde cero no dejaban ver nada; el radio
    // sí: 9377 clava los 1 000 m, 3857 se queda corto y no es un círculo, y
    // 4326 sin s2 toma 0.01 como grados.
    SIMULADORES['buffer'] = function (raiz) {
      const b = D2.topologia.buffer, nom = b.pedido.radio_nominal_m, s2 = b.lonlat.con_s2;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const v = vivo();
      // Rótulos en dos líneas: en una sola, a 375 px el eje se comía el gráfico
      // y aun así los cortaba.
      const CASOS = [
        [['EPSG:9377', miles(nom) + ' m'], b.e9377.radio_rango_m, '#1a7358', true],
        [['EPSG:3857', miles(nom) + ' m'], b.e3857.radio_rango_m, '#FF6600', true],
        [['EPSG:4326 con s2', miles(nom) + ' m'], s2.radio_rango_1000_m, '#7cc0aa', true],
        [['EPSG:4326 sin s2', n5(b.lonlat.dist, 2) + '°'], b.lonlat.sin_s2.radio_rango_m, '#8a3d00', false]];
      let modo = 'todos';
      function pinta() {
        const cs = CASOS.filter(c => modo === 'todos' || c[3]);
        v.pon(() => new Chart(ctx, {
          type: 'bar',
          data: { labels: cs.map(c => c[0]),
            datasets: [{ label: 'radio real, del más corto al más largo (m)', data: cs.map(c => c[1]),
              backgroundColor: cs.map(c => c[2]), minBarLength: 4, barPercentage: .6 }] },
          plugins: [verticales2(() => [{ x: nom, texto: ['radio pedido', miles(nom) + ' m'] }], { arriba: true })],
          options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y',
            layout: { padding: { top: 30 } },
            plugins: { legend: { display: false },
              tooltip: { callbacks: { title: it => cs[it[0].dataIndex][0].join(', '),
                                      label: t => n5(t.raw[0], 2) + ' a ' + n5(t.raw[1], 2) + ' m' } } },
            scales: { x: { beginAtZero: modo === 'todos', title: { display: true, text: 'radio real sobre el elipsoide (m)' } } } }
        }));
        lectura(raiz, [
          ['9377', n5(b.e9377.radio_rango_m[0], 2) + ' a ' + n5(b.e9377.radio_rango_m[1], 2) + ' m'],
          ['3857', n5(b.e3857.radio_rango_m[0], 2) + ' a ' + n5(b.e3857.radio_rango_m[1], 2) + ' m'],
          ['4326 con s2', n5(s2.radio_rango_1000_m[0], 2) + ' a ' + n5(s2.radio_rango_1000_m[1], 2) + ' m'],
          ['4326 sin s2 (' + n5(b.lonlat.dist, 2) + ' en grados)', n5(b.lonlat.sin_s2.radio_rango_m[0], 1) + ' a ' + n5(b.lonlat.sin_s2.radio_rango_m[1], 1) + ' m'],
          ['4326 con s2 y dist = ' + n5(b.lonlat.dist, 2) + ' (en metros), área', n5(s2.area_m2, 5) + ' m²']
        ]);
      }
      botonera(raiz, [{ etiqueta: 'Los cuatro', valor: 'todos' },
                      { etiqueta: 'De cerca, los de ' + miles(nom) + ' m', valor: 'cerca' }],
               x => { modo = x; pinta(); });
      pinta();
      return v.fin;
    };

    // --- Módulo 11 · la celda del geohash ----------------------------
    SIMULADORES['geohash'] = function (raiz) {
      const gh = D2.ingenieria.geohash;
      const fr = {}; gh.frontera.forEach(f => { fr[f.longitud] = f.pct_distinto; });
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: gh.niveles.map(v => v.longitud + ' caracteres'),
          datasets: [
            { type: 'bar', label: 'ancho de la celda (km)',
              data: gh.niveles.map(v => v.celda_ancho_km),
              backgroundColor: '#7cc0aa', yAxisID: 'y' },
            { type: 'line', label: '% de sedes con su vecino más próximo en otra celda',
              data: gh.niveles.map(v => fr[v.longitud]),
              borderColor: '#FF6600', backgroundColor: '#FF6600', yAxisID: 'y2', tension: 0 }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false,
          scales: {
            y: { type: 'logarithmic', title: { display: true, text: 'km (escala logarítmica)' } },
            y2: { position: 'right', beginAtZero: true, max: 100,
                  grid: { drawOnChartArea: false },
                  title: { display: true, text: '%' } } } }
      });
      // Las lecturas en castellano y con sus cifras agrupadas (C2-25).
      lectura(raiz, [
        ['vuelven a su celda al codificar y decodificar',
         miles(gh.round_trip.n_dentro) + ' de ' + miles(gh.round_trip.n_puntos)
           + ' (' + gh.niveles.length + ' longitudes × ' + miles(D2.posicional.n_sedes) + ' sedes)'],
        ['distancia mediana al vecino más próximo', n5(gh.d_vecino_mediana_m, 1) + ' m'],
        ['con 6 caracteres, vecino en otra celda', n5(fr[6]) + ' %'],
        ['con 7', n5(fr[7]) + ' %']
      ]);
      return [g];
    };
"""

# =====================================================================
# Las dos autoevaluaciones
# =====================================================================
QUIZ_JS = r"""
    // ----------------------------------------------------------------
    // Las dos autoevaluaciones. Ninguna cifra está escrita: todas salen de
    // DATOS_CAP2 y SOL_CAP2 (R5 · T5.1 del capítulo 2, 2026-12-11). Las
    // guardas de `guardas_del_quiz()` leen esto ya barajado y pintado:
    // longitudes, letras, absolutos, módulos, temas y cifras.
    // ----------------------------------------------------------------

    // El gráfico de la pregunta del módulo 3: entre qué valores va la escala
    // de área s de cada proyección en la rejilla del módulo, sobre un eje
    // logarítmico, con la línea de s = 1 más oscura.
    function graficoEscalaArea2(canvas) {
      const t = DATOS_CAP2.proyecciones.tabla;
      // En el teléfono el lienzo mide unos 225 px: los nombres largos van en
      // varias líneas, y el eje se ciñe a los datos, con media década de aire.
      const enLineas = nm => nm.split(' ').reduce((ls, w) =>
        (ls.length && (ls[ls.length - 1] + ' ' + w).length <= 14 ? (ls[ls.length - 1] += ' ' + w, ls) : [...ls, w]), []);
      return new Chart(canvas, {
        type: 'bar',
        data: { labels: t.nombre.map(enLineas), datasets: [{
          label: 'escala de área s, de la mínima a la máxima',
          data: t.nombre.map((_, i) => [t.s_min[i], t.s_max[i]]),
          backgroundColor: '#FF6600', borderSkipped: false, barPercentage: 0.5 }, {
          // Una barra de [s_min, s_max] casi vacía no se ve, y con un largo
          // mínimo asomaría a un solo lado de 1: las que apenas se apartan de
          // s = 1 van como un rombo en su centro (geométrico).
          type: 'scatter', label: 'escala de área casi constante',
          // Una cifra por fila (o null): con `indexAxis: 'y'` la posición en
          // la lista es la fila, como en las barras.
          data: t.nombre.map((_, i) => t.s_max[i] / t.s_min[i] < 1.02 ? Math.sqrt(t.s_min[i] * t.s_max[i]) : null),
          pointStyle: 'rectRot', pointRadius: 5, backgroundColor: '#FF6600', borderColor: '#9A3412' }] },
        options: {
          indexAxis: 'y', responsive: true, maintainAspectRatio: false, animation: false,
          plugins: { legend: { display: false },
            tooltip: { callbacks: { label: c => {
              const i = c.dataIndex;
              return 's de ' + n5(t.s_min[i], 3) + ' a ' + n5(t.s_max[i], 3);
            } } } },
          scales: {
            x: { type: 'logarithmic',
                 min: Math.min(...t.s_min) / Math.sqrt(10), max: Math.max(...t.s_max) * Math.sqrt(10),
                 title: { display: true, text: 'escala de área s (eje logarítmico)' },
                 // Solo las marcas 1, 2 y 5 de cada década: el eje logarítmico
                 // de Chart.js rotula todas, y se pisan.
                 ticks: { maxRotation: 0, autoSkip: false,
                          callback: v => [1, 2, 5].some(k => Math.abs(v / 10 ** Math.floor(Math.log10(v) + 1e-9) - k) < 1e-6)
                            ? String(v) : '' },
                 grid: { color: c => c.tick && c.tick.value === 1 ? 'rgba(1, 40, 32, 0.85)' : 'rgba(148, 163, 184, 0.2)',
                         lineWidth: c => c.tick && c.tick.value === 1 ? 2 : 1 } },
            y: { ticks: { autoSkip: false, font: { family: 'Fira Code', size: 10 } } } } }
      });
    }
    function descripcionEscalaArea2() {
      const t = DATOS_CAP2.proyecciones.tabla;
      return 'Gráfico de barras horizontales, una por proyección del módulo 3. Cada barra va de la escala '
        + 'de área mínima a la máxima de la proyección en la rejilla del módulo, sobre un eje logarítmico '
        + 'en el que una línea más oscura marca s = 1, donde el área no cambia; las que apenas se apartan '
        + 'de s = 1 van como un rombo: '
        + t.nombre.map((nm, i) => nm + ', de ' + n5(t.s_min[i], 2) + ' a ' + n5(t.s_max[i], 2)).join('; ') + '.';
    }

    // ----------------------------------------------------------------
    // Bloque de mitad de capítulo: las trampas de CRS, después del módulo
    // 6, una por módulo del 3 al 6. Es una desviación del molde del
    // capítulo 1 decidida por Javier el 2026-08-04: el capítulo cubre dos
    // semanas y sus errores son los que se cometen en la práctica.
    // ----------------------------------------------------------------
    AUTOEVALUACIONES['cap2-trampas'] = [
      {
        tipo: 'opcion', modulo: 3,
        pregunta: 'Un colega propone una proyección nueva que, según él, conserva a la vez los ángulos '
          + 'y las áreas en todo el planeta. ¿Qué le contestas?',
        pista: 'Piensa en qué implica ser conforme para la escala de área.',
        opciones: [
          { texto: 'Que no puede existir: ser conforme y equivalente a la vez es no deformar nada.', correcta: true,
            retro: 'Exacto. Es la imposibilidad que el módulo 3 deduce, y el capítulo la comprueba sobre las seis '
              + 'proyecciones: ninguna sale con las dos banderas. Conforme obliga a s = k² en todo punto, y '
              + 's = 1 pediría k = 1 en todas partes, una isometría que la curvatura prohíbe.' },
          { texto: 'Que puede funcionar si la limita a una región pequeña, donde casi no se deforma.', correcta: false,
            retro: 'En una región pequeña la deformación se hace despreciable, pero no cero; y la propuesta '
              + 'era «en todo el planeta». Módulo 3.' },
          { texto: 'Que ya existe: Equal Earth conserva las áreas y deforma poco los ángulos.', correcta: false,
            retro: 'Equal Earth es equivalente (s = 1), pero su deformación angular llega a '
              + n5(DATOS_CAP2.proyecciones.tabla.omega_max_grados[3], 1) + '°: no conserva los ángulos. Módulo 3.' },
          { texto: 'Que ya existe: Mercator conserva los ángulos y, cerca del ecuador, las áreas.', correcta: false,
            retro: 'Cerca del ecuador la escala de área de Mercator se acerca a 1, pero crece con la latitud '
              + 'hasta ' + n5(DATOS_CAP2.proyecciones.tabla.s_max[0], 2) + ' en la rejilla: no es equivalente. Módulo 3.' }
        ],
        retroAcierto: 'No es una limitación tecnológica: ninguna proyección, tampoco una por inventar, puede tener las dos.',
        retroFallo: 'Conforme y equivalente son incompatibles, y el módulo 3 lo deduce de la escala de área.'
      },
      {
        tipo: 'numerica', modulo: 4,
        pregunta: 'EPSG:9377 es una transversa de Mercator con factor de escala k₀ = '
          + DATOS_CAP2.epsg.panel_tm.k0.e9377 + '. '
          + '¿Por debajo de qué valor no puede bajar la razón de área de ningún municipio? Da cuatro decimales.',
        pista: 'Es conforme: la escala de área es el cuadrado de la lineal.',
        // El motor escribe `respuesta` tal cual al fallar: con los seis decimales del capítulo.
        respuesta: Number(n5(DATOS_CAP2.epsg.panel_tm.k0.e9377_al_cuadrado, 6)), tolerancia: 0.00005,
        unidad: '',
        retroAcierto: 'k₀² = ' + n5(DATOS_CAP2.epsg.panel_tm.k0.e9377_al_cuadrado, 6) + '. Y el capítulo lo mide '
          + 'sobre los ' + miles(DATOS_CAP2.epsg.n_municipios) + ' municipios: la mínima sale '
          + n5(DATOS_CAP2.epsg.filas[2].razon_min, 6) + ', pegada a esa cota hasta la sexta cifra.',
        retroFallo: 'En una proyección conforme la escala lineal k es la misma en todas las direcciones, '
          + 'así que la de área es s = k². En el meridiano central k vale k₀, y es su mínimo. Módulo 4.'
      },
      {
        tipo: 'opcion', modulo: 5,
        pregunta: 'Recibes un GeoPackage cuyas coordenadas son claramente metros, pero el archivo '
          + 'declara EPSG:4326. Sabes que en realidad está en EPSG:9377. ¿Qué haces?',
        pista: 'Pregúntate qué está mal: ¿las coordenadas, o la etiqueta?',
        opciones: [
          { texto: 'st_set_crs(x, 9377): la etiqueta miente, y las coordenadas ya están bien.', correcta: true,
            retro: 'Eso es. st_set_crs es la herramienta justo aquí: el dato está bien y lo que miente es el '
              + 'metadato. sf avisará de que cambiar el CRS no reproyecta, y aquí eso es lo que se quiere. '
              + 'Si además lo quieres en grados, después st_transform.' },
          { texto: 'st_transform(x, 9377): las coordenadas tienen que pasar al sistema 9377.', correcta: false,
            retro: 'st_transform tomaría esos metros COMO SI fueran grados y los recalcularía desde ahí. '
              + 'El resultado sería un objeto en 9377 con la geometría destruida. Módulo 5.' },
          { texto: 'Nada: 4326 y 9377 usan el mismo elipsoide, y el resultado no cambia.', correcta: false,
            retro: 'Ni eso: 4326 usa el elipsoide ' + DATOS_CAP2.registro.e4326.elipsoide + ' (1/f = '
              + n5(DATOS_CAP2.registro.e4326.aplanamiento_inv, 9) + ') y 9377 el '
              + DATOS_CAP2.registro.e9377.elipsoide + ' (1/f = '
              + n5(DATOS_CAP2.registro.e9377.aplanamiento_inv, 9) + '): mismo semieje mayor y '
              + n5(DATOS_CAP2.registro.dif_b_wgs84_grs80_mm, 3) + ' mm de diferencia en el menor. '
              + 'Y lo que aquí importa es otra cosa: uno es geográfico y el otro proyectado, '
              + 'y las unidades son distintas. Módulos 1 y 4.' },
          { texto: 'st_transform(x, 4326): así quedan en grados, que es lo que el archivo dice.', correcta: false,
            retro: 'Mismo problema: partiría de una etiqueta falsa. Primero se corrige la etiqueta. Módulo 5.' }
        ],
        retroAcierto: 'La regla: st_set_crs arregla metadatos, st_transform mueve coordenadas.',
        retroFallo: 'Reetiquetar y reproyectar hacen cosas opuestas. Módulo 5.'
      },
      {
        tipo: 'multiple', modulo: 6,
        pregunta: '¿Cuáles de estas afirmaciones sobre st_area() en sf, con el CRS bien declarado, son ciertas? '
          + '(Marca todas las que apliquen.)',
        pista: 'Piensa en qué superficie usa cada camino, y en qué unidades responde.',
        opciones: [
          { texto: 'Con sf_use_s2(TRUE) sobre lon/lat, mide sobre una esfera.', correcta: true,
            retro: 'Sí: s2 hace geometría esférica, y sobre Colombia eso infla el área un '
              + n5(DATOS_CAP2.medir.colombia.dif_esfera_pct, 2) + ' %.' },
          { texto: 'Con sf_use_s2(FALSE) sobre lon/lat, mide sobre el elipsoide.', correcta: true,
            retro: 'Sí, con lwgeom instalado: es la referencia que este capítulo usa para todas sus razones de área.' },
          { texto: 'Sobre lon/lat devuelve grados cuadrados, como .area de GeoPandas.', correcta: false,
            retro: 'No: con el CRS declarado, sf mide sobre la esfera o el elipsoide y devuelve metros cuadrados. '
              + 'Los grados cuadrados son los de .area en GeoPandas, como avisa el bloque de Python de este módulo. Módulo 6.' },
          { texto: 'Con s2 apagado, el área de Colombia sale mayor que con s2 encendido.', correcta: false,
            retro: 'Al revés: la esfera de s2 infla el área de Colombia en '
              + miles(DATOS_CAP2.medir.colombia.dif_esfera_km2) + ' km² respecto del elipsoide. Módulo 6.' }
        ],
        retroAcierto: 'Dos interruptores, dos superficies; y sobre un objeto proyectado, como EPSG:9377, ninguna '
          + 'de las dos: st_area mide en el plano. Hay que declarar cuál se usó.',
        retroFallo: 'El interruptor sf_use_s2() cambia la superficie sobre la que se mide, no las unidades. Módulo 6.'
      }
    ];

    // ----------------------------------------------------------------
    // El cuestionario del módulo 12: los módulos 1 a 3 y 7 a 11. Los del
    // 3 al 6 tienen además sus trampas.
    // ----------------------------------------------------------------
    AUTOEVALUACIONES['cap2-final'] = [
      {
        tipo: 'opcion', modulo: 1,
        pregunta: 'Una tabla de coordenadas geográficas tomadas en el datum Bogotá 1975 se carga como si '
          + 'fueran WGS84 y se superpone a una capa de GPS actual. ¿Qué se ve?',
        pista: 'Piensa en el datum, no en la proyección.',
        opciones: [
          { texto: 'Un corrimiento de casi el mismo tamaño en todo el mapa, sin aviso.', correcta: true,
            retro: 'Sí: el datum Bogotá 1975 corre las posiciones unos '
              + n5(DATOS_CAP2.elipsoide.datum.desp_medio_m, 0) + ' m respecto de WGS84, entre '
              + n5(DATOS_CAP2.elipsoide.datum.desp_min_m, 0) + ' y ' + n5(DATOS_CAP2.elipsoide.datum.desp_max_m, 0)
              + ' m en las ciudades del módulo 1.' },
          { texto: 'Nada raro: unas coordenadas geográficas valen igual en cualquier datum.', correcta: false,
            retro: 'Una latitud y una longitud no significan nada sin decir sobre qué datum: el mismo par de '
              + 'cifras señala otro punto en otro datum. Módulo 1.' },
          { texto: 'Un error pequeño en el centro que crece hacia los bordes del mapa.', correcta: false,
            retro: 'Eso describiría un error de proyección. El de datum es casi el mismo en todo el mapa. Módulo 1.' },
          { texto: 'Un error al cargar: el programa detecta que el datum no casa.', correcta: false,
            retro: 'El programa no tiene cómo detectarlo: las cifras son latitudes y longitudes válidas, y la '
              + 'tabla no dice en qué datum se tomaron. Módulo 1.' }
        ],
        retroAcierto: 'Y no hay aviso: por eso hay que mirar el datum antes de superponer nada.',
        retroFallo: 'Una latitud sin su datum no señala un punto. Módulo 1.'
      },
      {
        tipo: 'opcion', modulo: 2,
        pregunta: 'Calculas la matriz de distancias entre unas estaciones con la fórmula euclídea sobre '
          + 'las columnas de longitud y latitud. La correlación con las distancias geodésicas es '
          + n5(DATOS_CAP2.grados.euclidea.corr) + '. ¿Puedes usarla?',
        pista: '¿Para qué la vas a usar? Esa es la pregunta.',
        opciones: [
          { texto: 'Para el vecino más próximo sí, el orden aguanta; para un umbral en km, no.', correcta: true,
            retro: 'Exacto, y el ejercicio 4 lo mide: el vecino más próximo no cambia para ninguna '
              + 'estación, y un umbral de vecindad a ' + SOL_CAP2.e4.solucion.umbrales[3].umbral_km
              + ' km discrepa en ' + SOL_CAP2.e4.solucion.umbrales[3].discrepan + ' pares.' },
          { texto: 'Sí: con una correlación así, vale para el vecino y para el umbral.', correcta: false,
            retro: 'Una medida puede ser buenísima en promedio y romper la decisión concreta que tomas '
              + 'con ella. Módulo 2.' },
          { texto: 'Depende de la latitud: cerca del ecuador sirve, y a latitudes altas ya no sirve.', correcta: false,
            retro: 'La latitud cambia el tamaño del error, pero aquí, a pocos grados del ecuador, el umbral '
              + 'ya falla: lo que decide es si tu uso es sensible a él. Módulo 2.' },
          { texto: 'No: los grados no son metros, y la matriz no se puede usar tal cual.', correcta: false,
            retro: 'Cierto que no son metros, pero eso no la inutiliza para todo. La respuesta honesta '
              + 'es «depende de para qué». Módulo 2.' }
        ],
        retroAcierto: 'Buscar el vecino más próximo y cortar por un umbral son preguntas distintas, y solo una sobrevive.',
        retroFallo: 'El ejercicio 4 del módulo 12 mide cuándo falla: el vecino más próximo aguanta; el umbral de vecindad, no. Módulo 2.'
      },
      {
        tipo: 'grafico', modulo: 3, alto: 260,
        dibujar: graficoEscalaArea2, descripcionGrafico: descripcionEscalaArea2(),
        pregunta: 'Vas a colorear los países del mundo según su densidad de población, en habitantes por km². '
          + 'El gráfico da, para cada proyección del módulo 3, entre qué valores va su escala de área s en la '
          + 'rejilla. ¿Cuál eliges?',
        pista: 'Una densidad se lee por la superficie coloreada.',
        opciones: [
          { texto: 'Equal Earth: su s vale 1 en toda la rejilla, y cada área se ve como es.', correcta: true,
            retro: 'Sí: en un mapa de densidad el ojo compara superficies, y una proyección equivalente las '
              + 'deja como son. Mollweide también lo es, pero sobre la esfera: medida contra el elipsoide, su s va de '
              + n5(DATOS_CAP2.proyecciones.tabla.s_min[2]) + ' a ' + n5(DATOS_CAP2.proyecciones.tabla.s_max[2]) + '.' },
          { texto: 'Robinson: reparte la deformación, y ningún país se aleja mucho de su área.', correcta: false,
            retro: 'Reparte, pero su escala de área va de ' + n5(DATOS_CAP2.proyecciones.tabla.s_min[4], 2)
              + ' a ' + n5(DATOS_CAP2.proyecciones.tabla.s_max[4], 2) + ' en la rejilla: un país puede verse '
              + 'bastante más grande o más pequeño de lo que es, y el ojo lee esa superficie como densidad. Módulo 3.' },
          { texto: 'Mercator: conserva la forma de cada país, que es lo que el lector reconoce.', correcta: false,
            retro: 'Conserva los ángulos, y por eso su escala de área llega a '
              + n5(DATOS_CAP2.proyecciones.tabla.s_max[0], 2) + ' en la rejilla: los países de latitud alta '
              + 'salen inflados, y el color se extiende sobre un área falsa. Módulo 3.' },
          { texto: 'La azimutal equidistante: centrada en Bogotá, no deforma las distancias.', correcta: false,
            retro: 'Solo conserva las distancias desde Bogotá, y su escala de área llega a '
              + n5(DATOS_CAP2.proyecciones.tabla.s_max[5], 2) + ' en la rejilla. Módulo 3.' }
        ],
        retroAcierto: 'Para un mapa de densidad, una equivalente; para conservar la forma local, una conforme. '
          + 'La tarea elige la familia.',
        retroFallo: 'Hace falta que s no se aparte de 1 en ningún sitio. Módulo 3.'
      },
      {
        tipo: 'multiple', modulo: 7,
        pregunta: '¿Qué se pierde al guardar una capa como shapefile con st_write de sf y volver a leerla? '
          + '(Marca todas las que apliquen.)',
        pista: 'El capítulo lo midió escribiendo y releyendo una capa real.',
        opciones: [
          { texto: 'Los nombres de campo, que sf abrevia en cuanto uno no cabe.', correcta: true,
            retro: 'Sí: st_write abrevia todos los nombres de la capa quitando vocales en cuanto uno pasa de '
              + 'diez caracteres (' + DATOS_CAP2.formatos.shapefile.n_cambiados_sf + ' de '
              + DATOS_CAP2.formatos.shapefile.n_campos + ' en la prueba), y avisa. '
              + 'GDAL, desde GeoPandas, los corta en el décimo carácter.' },
          { texto: 'El tipo lógico de una columna, que vuelve como número entero.', correcta: true,
            retro: 'Sí, medido: la columna lógica vuelve como ' + DATOS_CAP2.formatos.shapefile.tipo_logico_despues
              + '. El GeoPackage la devuelve como ' + DATOS_CAP2.formatos.gpkg.tipo_logico_despues + '.' },
          { texto: 'Las tildes de los textos, que vuelven rotas al leer el archivo.', correcta: false,
            retro: 'No en R: sf escribe los textos en ' + DATOS_CAP2.formatos.shapefile.codificacion.texto_en
              + ' y marca la página de códigos en la cabecera del .dbf, y al releer los '
              + DATOS_CAP2.formatos.shapefile.tildes_sobreviven + ' nombres de municipio vuelven iguales. Se '
              + 'rompen en el programa que no mira esa marca. Módulo 7.' },
          { texto: 'La fecha de una columna Date, que vuelve como texto.', correcta: false,
            retro: 'No: la fecha sobrevive al viaje y vuelve como ' + DATOS_CAP2.formatos.shapefile.tipo_fecha_despues
              + '. El tipo que se pierde es el lógico. Módulo 7.' }
        ],
        retroAcierto: 'Por eso este curso guarda todo en GeoPackage.',
        retroFallo: 'Lo que el shapefile pierde son nombres y tipos, y no todos. Módulo 7.'
      },
      {
        tipo: 'opcion', modulo: 8,
        pregunta: 'Conviertes en puntos las ' + DATOS_CAP2.csv_sf.n + ' estaciones del IDEAM con '
          + 'st_as_sf(est, coords = c("lat", "lon"), crs = 4326): las dos columnas, al revés. ¿Qué pasa?',
        pista: '¿Qué valores toma una latitud, y cuáles toman las longitudes de Colombia?',
        opciones: [
          { texto: 'Ningún aviso: el objeto es válido, y casi todas caen en la Antártida.', correcta: true,
            retro: 'Sí: las longitudes, de ' + n5(DATOS_CAP2.csv_sf.caja_bien[0], 2) + ' a '
              + n5(DATOS_CAP2.csv_sf.caja_bien[2], 2) + ', pasan a ser latitudes del sur lejano. '
              + DATOS_CAP2.csv_sf.destino.n[1] + ' de las ' + DATOS_CAP2.csv_sf.n + ' aterrizan en '
              + DATOS_CAP2.csv_sf.destino.nombre[1] + ', a una media de '
              + miles(DATOS_CAP2.csv_sf.desplazamiento_km_med) + ' km de su sitio, y st_as_sf no dice nada.' },
          { texto: 'Un error: las latitudes quedan fuera del rango que admite una latitud.', correcta: false,
            retro: 'Las longitudes de Colombia, de ' + n5(DATOS_CAP2.csv_sf.caja_bien[0], 2) + ' a '
              + n5(DATOS_CAP2.csv_sf.caja_bien[2], 2) + ', son latitudes posibles: no salta ningún rango. Módulo 8.' },
          { texto: 'Un aviso: sf sabe que en EPSG:4326 la latitud va delante, y las ordena.', correcta: false,
            retro: 'El registro sí pone la latitud delante en 4326, pero sf no le hace caso: trata toda '
              + 'coordenada geográfica como (longitud, latitud) y toma las columnas en el orden de coords. Módulo 8.' },
          { texto: 'Ningún aviso, y quedan en Colombia, corridas unos pocos kilómetros.', correcta: false,
            retro: 'Ninguna cae en Colombia: la que menos se mueve se queda a '
              + miles(DATOS_CAP2.csv_sf.desplazamiento_km_min) + ' km de su sitio. Módulo 8.' }
        ],
        retroAcierto: 'Un error de miles de kilómetros se caza mirando el mapa: hay que pintarlo antes de seguir.',
        retroFallo: 'st_as_sf toma la primera columna de coords como x y la segunda como y. Módulo 8.'
      },
      {
        tipo: 'opcion', modulo: 8,
        pregunta: 'Un CSV que viene de una hoja de cálculo en español mezcla filas con coma decimal, como «'
          + DATOS_CAP2.csv_sf.coma_decimal.ejemplo_lon + '», y filas con punto. Lo lees con read.csv sin decir dec, '
          + 'pasas las coordenadas por as.numeric, quitas las filas con NA para que st_as_sf no se queje, y el mapa sale. '
          + '¿Qué ha pasado?',
        pista: '¿Qué hace as.numeric con un texto que lleva coma?',
        opciones: [
          { texto: 'Las filas con coma se fueron sin un error, y el mapa tiene menos puntos.', correcta: true,
            retro: 'Sí. read.csv lee la columna como texto, as.numeric convierte cada valor con coma en NA, y al '
              + 'quitar las NA se van esas filas: en la prueba del módulo, '
              + DATOS_CAP2.csv_sf.coma_decimal.mezcla.recuento[1] + ' de '
              + DATOS_CAP2.csv_sf.coma_decimal.mezcla.recuento[0] + '. st_as_sf ya no dice nada. Lo delatan '
              + 'el aviso de as.numeric, «' + DATOS_CAP2.csv_sf.coma_decimal.as_numeric_aviso_en
              + '», y contar las filas antes y después.' },
          { texto: 'as.numeric entiende la coma decimal, y los puntos quedan en su sitio.', correcta: false,
            retro: 'No la entiende: devuelve NA, y avisa. La coma solo se lee bien si se le dice al lector de CSV, '
              + 'con dec. Módulo 8.' },
          { texto: 'Las filas con coma quedan con la longitud multiplicada por mil, lejos de su sitio.', correcta: false,
            retro: 'read.csv no lee esa coma como separador de miles: deja la columna como texto, y as.numeric '
              + 'la convierte en NA. Con otro lector la historia cambia; esta es la de read.csv. Módulo 8.' },
          { texto: 'Siguen en el mapa: quitar las NA solo descarta las filas vacías.', correcta: false,
            retro: 'Esas NA no estaban en el archivo: las creó as.numeric al no entender la coma, y quitarlas '
              + 'se lleva esas filas. Módulo 8.' }
        ],
        retroAcierto: 'El aviso deja seguir, y el mapa sale: por eso hay que contar las filas.',
        retroFallo: 'Una coma decimal, leída sin decir dec, es texto. Módulo 8.'
      },
      {
        tipo: 'opcion', modulo: 9,
        pregunta: 'Una fuente publica las coordenadas de las sedes con '
          + DATOS_CAP2.posicional.redondeos[2].decimales + ' decimales, y sobre ellas calculas una función '
          + 'que mide cuánto se agrupan. ¿Qué mide?',
        pista: '¿Adónde lleva el redondeo a cada sede?',
        opciones: [
          { texto: 'Sobre todo el redondeo: las sedes se apilan en los nudos de una rejilla.', correcta: true,
            retro: 'Sí: con ' + DATOS_CAP2.posicional.redondeos[2].decimales + ' decimales las '
              + miles(DATOS_CAP2.posicional.n_sedes) + ' sedes caen en '
              + miles(DATOS_CAP2.posicional.redondeos[2].n_posiciones) + ' posiciones, '
              + n5(DATOS_CAP2.posicional.sedes_por_posicion_2dec, 2) + ' por posición, en los cruces de una malla '
              + 'regular. La fuente del MEN que el módulo 9 descarta tiene una densidad casi igual, '
              + n5(DATOS_CAP2.posicional.men_descartada.sedes_por_posicion, 2) + '.' },
          { texto: 'Lo mismo que con las coordenadas precisas: el redondeo se compensa.', correcta: false,
            retro: 'No se compensa: no mueve cada sede al azar, la lleva al nudo más cercano, y muchas comparten '
              + 'nudo. Módulo 9.' },
          { texto: 'Menos agrupamiento del que hay: redondear separa las sedes vecinas.', correcta: false,
            retro: 'Al revés: muchas sedes cercanas pasan a compartir exactamente la misma posición. Módulo 9.' },
          { texto: 'El agrupamiento real, con un poco de ruido que no cambia la escala.', correcta: false,
            retro: 'No es poco: el desplazamiento medio es de '
              + miles(DATOS_CAP2.posicional.redondeos[2].desplaz_med_m) + ' m, y deja el patrón sobre una '
              + 'rejilla. Módulo 9.' }
        ],
        retroAcierto: 'Un patrón puntual redondeado ya no es un patrón puntual: es una retícula.',
        retroFallo: 'El redondeo lleva cada sede a un nudo de una rejilla regular. Módulo 9.'
      },
      {
        tipo: 'opcion', modulo: 9,
        pregunta: 'Con σ = ' + DATOS_CAP2.posicional.sesgo.sigma_m + ' m de error posicional, la tasa de sedes '
          + 'que cambian de localidad va del '
          + n5(DATOS_CAP2.posicional.sesgo.tasa_min_pct, DATOS_CAP2.posicional.sesgo.mc.dec_tasa_min) + ' % en '
          + DATOS_CAP2.posicional.sesgo.mejor + ' al '
          + n5(DATOS_CAP2.posicional.sesgo.tasa_max_pct, DATOS_CAP2.posicional.sesgo.mc.dec_tasa_max) + ' % en '
          + DATOS_CAP2.posicional.sesgo.peor + '. ¿Qué mecanismo lo explica?',
        pista: 'Piensa en qué tiene que pasarle a una sede para cambiar de localidad.',
        opciones: [
          { texto: 'La distancia de cada sede a su borde: la tasa la hacen las pegadas a él.', correcta: true,
            retro: 'Sí. Una sede cambia si el error la saca de su localidad, y eso depende de lo cerca que esté '
              + 'del borde: con un borde recto, P = Φ(−d/σ). Promediada sobre las sedes de cada localidad, esa '
              + 'probabilidad correlaciona más de ' + n5(DATOS_CAP2.posicional.mecanismo.robusto.corr_supera, 2)
              + ' con la tasa simulada, sin simular nada. Solo el '
              + n5(DATOS_CAP2.posicional.mecanismo.ejemplo.pct_sedes_bajo_d_1pct, 1) + ' % de las sedes está a menos de '
              + miles(DATOS_CAP2.posicional.mecanismo.ejemplo.d_1pct_m) + ' m de su borde, donde P pasa del 1 %.' },
          { texto: 'El cociente perímetro/área: a más borde por unidad de área, más cambios.', correcta: false,
            retro: 'Es un resumen de la localidad que lo aproxima a medias: correlaciona '
              + n5(DATOS_CAP2.posicional.sesgo.corr_pearson, DATOS_CAP2.posicional.sesgo.mc.dec_corr)
              + ' con la tasa. Dice cuánto borde hay, no cuántas sedes viven junto a él; la media de Φ(−d/σ) '
              + 'de sus sedes pasa de ' + n5(DATOS_CAP2.posicional.mecanismo.robusto.corr_supera, 2) + '. Módulo 9.' },
          { texto: 'El estrato socioeconómico de las sedes, que cambia de una localidad a otra.', correcta: false,
            retro: 'El error que se simula es el mismo para todas las sedes, y por estrato la tasa no sigue '
              + 'ningún orden: sale monótona en el ' + n5(DATOS_CAP2.posicional.sesgo.mc.pct_estrato_monotono, 0)
              + ' % de las ' + miles(DATOS_CAP2.posicional.sesgo.mc.n_remuestras) + ' remuestras. Módulo 9.' },
          { texto: 'El azar de la simulación: con otra semilla, el orden sería otro.', correcta: false,
            retro: 'Se midió con ' + miles(DATOS_CAP2.posicional.sesgo.n_replicas) + ' réplicas, con un error '
              + 'de Monte Carlo global de ' + n5(DATOS_CAP2.posicional.sesgo.emc_global_pct, 3) + ' puntos, y la '
              + 'peor y la mejor localidad salen las mismas en las '
              + miles(DATOS_CAP2.posicional.sesgo.mc.n_remuestras) + ' remuestras. Módulo 9.' }
        ],
        retroAcierto: 'Las localidades con muchas sedes junto al borde pagan más: en Bogotá, la que más paga es '
          + DATOS_CAP2.posicional.sesgo.peor + '.',
        retroFallo: 'El panel «Ver de dónde sale Φ(−d/σ)» lo deduce paso a paso. Módulo 9.'
      },
      {
        tipo: 'opcion', modulo: 10,
        pregunta: 'Te envían una capa de polígonos en EPSG:9377. Tiene las filas que esperabas, pero la suma '
          + 'de sus áreas sale menor de lo esperado. ¿Qué compruebas primero?',
        pista: 'Una geometría rota puede devolver un número sin quejarse.',
        opciones: [
          { texto: 'Que sean válidas: una geometría inválida puede dar un área falsa sin aviso.', correcta: true,
            retro: 'Eso es. En el plano, el lazo simétrico del módulo devuelve '
              + n5(DATOS_CAP2.topologia.lazo.area_antes, 2) + ' y el asimétrico '
              + n5(DATOS_CAP2.topologia.lazo_asimetrico.area, 2) + ' donde había '
              + n5(DATOS_CAP2.topologia.lazo_asimetrico.area_reparada, 2) + '. Es el modo de fallo dominante '
              + 'del curso: la operación que devuelve un valor plausible en vez de fallar.' },
          { texto: 'Que st_area no esté midiendo sobre la esfera de s2 en vez de en el plano.', correcta: false,
            retro: 's2 solo entra con coordenadas geográficas: sobre EPSG:9377, st_area mide en el plano de la '
              + 'proyección, con s2 encendido o apagado. Módulo 6.' },
          { texto: 'Que no haya polígonos repetidos, que descuadran la suma de las áreas.', correcta: false,
            retro: 'Un polígono repetido suma su área dos veces: la suma saldría mayor, no menor. Módulo 10.' },
          { texto: 'La versión de GEOS: una actualización reciente pudo cambiar el cálculo del área.', correcta: false,
            retro: 'No es lo primero que se mira. Primero lo barato: validar. Módulo 10.' }
        ],
        retroAcierto: 'Validar es lo primero que se hace con una capa de fuera, no lo último.',
        retroFallo: 'st_is_valid() dice qué geometrías son inválidas y por qué. Módulo 10.'
      },
      {
        tipo: 'opcion', modulo: 10,
        pregunta: 'Dos parejas de parcelas dan TRUE en st_touches. st_relate devuelve «'
          + DATOS_CAP2.topologia.de9im.matriz[1] + '» para la primera y «'
          + DATOS_CAP2.topologia.de9im_panel.patron_linea.matriz_esquina + '» para la segunda. '
          + '¿Qué las distingue?',
        pista: 'La cadena se lee por filas: interior, frontera y exterior de la primera parcela.',
        opciones: [
          { texto: 'La celda ∂∂: la primera comparte un tramo de lindero, y la segunda una esquina.', correcta: true,
            retro: 'Sí. La quinta celda cruza las dos fronteras: 1 es una línea compartida y 0 un punto. El '
              + 'patrón «' + DATOS_CAP2.topologia.de9im_panel.patron_linea.patron + '» separa el lindero de la '
              + 'esquina, y st_touches no.' },
          { texto: 'La celda ∂∂: la primera comparte un área de frontera, y la segunda una línea.', correcta: false,
            retro: 'Las dimensiones son 2 para un área, 1 para una línea, 0 para puntos y F si no hay '
              + 'intersección: 1 es la línea y 0 el punto. Dos fronteras de polígonos no comparten un área. Módulo 10.' },
          { texto: 'Las dos primeras celdas: los interiores se cortan en una y en la otra no.', correcta: false,
            retro: 'Las dos empiezan por FF: ni los interiores se cortan ni el interior de una parcela toca la '
              + 'frontera de la otra. Es lo que dice st_touches: se tocan sin solaparse. Módulo 10.' },
          { texto: 'Nada que importe: si st_touches da TRUE a las dos, es la misma relación.', correcta: false,
            retro: 'st_touches da TRUE a las dos, pero la matriz guarda más: en una comparten una línea y en la '
              + 'otra solo un punto, y un patrón escrito a mano las separa. Módulo 10.' }
        ],
        retroAcierto: 'Los predicados con nombre son atajos; la cadena completa dice más que cualquiera de ellos.',
        retroFallo: 'Cada celda es la dimensión de una intersección: 2 un área, 1 una línea, 0 un punto, F nada. Módulo 10.'
      },
      {
        tipo: 'opcion', modulo: 11,
        pregunta: 'Un sistema decide que dos registros «están cerca» si comparten los '
          + DATOS_CAP2.ingenieria.geohash.niveles[2].longitud + ' primeros caracteres de su geohash. '
          + '¿Cuál es el problema?',
        pista: 'Piensa en dos puntos separados por un corte de la rejilla.',
        opciones: [
          { texto: 'Que dos vecinos muy próximos caen a menudo en celdas distintas.', correcta: true,
            retro: 'Exacto: con ' + DATOS_CAP2.ingenieria.geohash.niveles[2].longitud + ' caracteres, el '
              + n5(DATOS_CAP2.ingenieria.geohash.frontera[2].pct_distinto, 2) + ' % de las sedes tiene a su '
              + 'vecino más próximo en otra celda. La proximidad en el texto no es la proximidad en el espacio, '
              + 'y falla justo en los bordes. Es pariente del MAUP.' },
          { texto: 'Que el geohash no es determinista: un punto puede cambiar de código.', correcta: false,
            retro: 'Lo es: el mismo punto da siempre el mismo código, y el código da siempre la misma celda. Módulo 11.' },
          { texto: 'Que las celdas de esa longitud son demasiado grandes para una ciudad.', correcta: false,
            retro: 'Con ' + DATOS_CAP2.ingenieria.geohash.niveles[2].longitud + ' caracteres la celda mide unos '
              + n5(DATOS_CAP2.ingenieria.geohash.niveles[2].celda_ancho_km, 1) + ' × '
              + n5(DATOS_CAP2.ingenieria.geohash.niveles[2].celda_alto_km, 1) + ' km. El problema son los '
              + 'bordes, no el tamaño: afinar la rejilla lo empeora. Módulo 11.' },
          { texto: 'Que hay que recalcularlo cada vez que la capa cambia de CRS.', correcta: false,
            retro: 'El geohash se define sobre longitud y latitud, así que no depende del CRS en que se guarde '
              + 'la capa. Módulo 11.' }
        ],
        retroAcierto: 'Y afinar la rejilla lo empeora: con ' + DATOS_CAP2.ingenieria.geohash.niveles[3].longitud
          + ' caracteres sube al ' + n5(DATOS_CAP2.ingenieria.geohash.frontera[3].pct_distinto, 2) + ' %.',
        retroFallo: 'La proximidad en el texto no es la proximidad en el espacio. Módulo 11.'
      },
      {
        tipo: 'opcion', modulo: 11,
        pregunta: 'La unión de las ' + miles(DATOS_CAP2.ingenieria.join.n_puntos) + ' sedes con las '
          + DATOS_CAP2.ingenieria.join.n_poligonos + ' localidades evalúa el predicado exacto, tras el filtro '
          + 'de cajas, sobre ' + miles(DATOS_CAP2.ingenieria.join.pares_tras_cajas) + ' pares en vez de los '
          + miles(DATOS_CAP2.ingenieria.join.pares_fuerza_bruta) + ' de la fuerza bruta. Si se unieran las mismas sedes con una '
          + 'capa de muchos más polígonos, y más pequeños, ¿qué esperas de esa reducción?',
        pista: 'Compara cómo crecen la fuerza bruta y lo que deja el filtro de cajas.',
        opciones: [
          { texto: 'Que crezca: a cada sede le siguen quedando pocas cajas candidatas.', correcta: true,
            retro: 'Sí: la fuerza bruta crece con cada polígono que se añade, y lo que queda tras el filtro no, '
              + 'porque a cada sede solo le quedan los pocos polígonos cuya caja la contiene. Con estas '
              + DATOS_CAP2.ingenieria.join.n_poligonos + ' localidades la reducción ya es de ×'
              + n5(DATOS_CAP2.ingenieria.join.reduccion, 1) + '.' },
          { texto: 'Que se quede igual: el índice ahorra siempre la misma proporción.', correcta: false,
            retro: 'La proporción no es fija: la fuerza bruta evalúa un par por cada sede y cada polígono, y el '
              + 'filtro deja a cada sede con unos pocos, sean cuantos sean los polígonos. Módulo 11.' },
          { texto: 'Que baje: con más polígonos hay más cajas que se solapan entre sí.', correcta: false,
            retro: 'Polígonos más pequeños tienen cajas más pequeñas: a cada sede le siguen tocando pocas. Módulo 11.' },
          { texto: 'Que deje de importar: con tantos polígonos el índice ya no se construye.', correcta: false,
            retro: 'El índice se construye igual, y es justo con muchos polígonos cuando más ahorra. Módulo 11.' }
        ],
        retroAcierto: 'Por eso st_join es rápido sin que haya que pedírselo.',
        retroFallo: 'La fuerza bruta crece con los polígonos; lo que deja el filtro, no. Módulo 11.'
      }
    ];
"""


# =====================================================================
# El ensamblado
# =====================================================================
def reemplaza_region(texto, abre, cierra, nuevo, que, max_lineas, min_lineas=0):
    """Sustituye entre `abre` y el primer `cierra` posterior, con DOS topes.

    El máximo está desde que el capítulo 7 de Muestreo sobrescribió al 6;
    el mínimo, desde que en T1.2 un ancla de cierre casó DEMASIADO PRONTO
    y dejó vivos dos simuladores de demostración con el archivo bien
    formado y el informe en verde.
    """
    if texto.count(abre) != 1:
        sys.exit(f"PARADO: el ancla de apertura de {que} aparece {texto.count(abre)} veces")
    i = texto.index(abre)
    j = texto.index(cierra, i)
    if j < 0:
        sys.exit(f"PARADO: no se encontró el cierre de {que}")
    region = texto[i:j + len(cierra)]
    nl = region.count("\n")
    if nl > max_lineas:
        sys.exit(f"PARADO: la región de {que} mide {nl} líneas y el tope es {max_lineas}")
    if nl < min_lineas:
        sys.exit(f"PARADO: la región de {que} mide {nl} líneas y el mínimo es {min_lineas}")
    return texto[:i] + nuevo + texto[j + len(cierra):]


def sustituye(texto, ancla, nuevo, que):
    if texto.count(ancla) != 1:
        sys.exit(f"PARADO: el ancla de {que} aparece {texto.count(ancla)} veces")
    return texto.replace(ancla, nuevo, 1)


# =====================================================================
# R3 · T3.3 y T3.4 · Las guardas del código que viaja y de la crónica
#
# Las dos leen el DOCUMENTO ENSAMBLADO, como las del capítulo 1:
#
#   · `guardas_de_t33()`: ningún bloque lee lo que no viaja (`datos/`,
#     `precalculo/`, `carga_municipios()`, `source(`); cada archivo que lee un
#     bloque o un ejercicio está en `entrega/datos/`, existe, no lo ignora git y
#     lo enlaza la nota del módulo; cada módulo con datos lleva UNA nota, antes
#     de su primer bloque, con la frase de atribución del material; y un bloque
#     de R que mide sobre longitud y latitud dice con qué motor (`sf_use_s2`).
#   · `guardas_de_t34()`: la crónica de producción fuera de lo que el estudiante
#     lee —la prosa sin comentarios ni código, los atributos que se leen y las
#     cadenas del JavaScript—, con las palabras del capítulo 1 y las que este
#     capítulo retiró en R3 (la Fase 0, el plan del curso, el syllabus, los
#     modelos de lenguaje, los guiones de precálculo); y las duraciones de la
#     barra contra las que mide `mide_duraciones_cap1.py`.
# =====================================================================
_NO_VIAJA = re.compile(r"datos/procesado|datos/crudo|precalculo/|carga_municipios|\bsource\(")
_LEE = re.compile(r'"(entrega/datos/[^"]+)"')


def _modulos_de(doc: str) -> list[str]:
    return re.findall(r'<template id="module-\d+">(.*?)</template>', doc, re.S)


def _bloques_de(mod: str) -> list[tuple[int, str, str]]:
    """(posición, lenguaje, código) de cada bloque ejecutable del módulo, sin los de arranque."""
    return [(m.start(), m.group(1), _html.unescape(m.group(3)))
            for m in re.finditer(r'<code class="language-(r|python)( arranque)?">(.*?)</code>', mod, re.S)
            if not m.group(2)]


def guardas_de_t33(doc: str) -> list[str]:
    problemas = []
    for k, mod in enumerate(_modulos_de(doc), start=1):
        bloques = _bloques_de(mod)
        notas = [m.start() for m in re.finditer(r'class="text-sm nota-datos"', mod)]
        lee = set()
        for pos, leng, cod in bloques:
            if _NO_VIAJA.search(cod):
                problemas.append(f"T3.3: un bloque de {leng} del módulo {k} lee algo que no viaja: "
                                 f"«{_NO_VIAJA.search(cod).group(0)}»")
            lee |= set(_LEE.findall(cod))
            if (leng == "r" and re.search(r"\bst_(?:area|distance)\(", cod)
                    and re.search(r"\b(?:4326|4218)\b", cod) and "sf_use_s2(" not in cod):
                problemas.append(f"T3.3: un bloque de R del módulo {k} mide sobre lon/lat sin decir el motor "
                                 "(sf_use_s2)")
        if len(notas) > 1:
            problemas.append(f"T3.3: el módulo {k} lleva {len(notas)} notas de descarga, y es una por módulo")
        if lee and not notas:
            problemas.append(f"T3.3: el módulo {k} lee {sorted(lee)} y no lleva nota de descarga")
        if lee and notas and bloques and notas[0] > bloques[0][0]:
            problemas.append(f"T3.3: la nota de descarga del módulo {k} va después de su primer bloque")
        for m in re.finditer(r'<p class="text-sm nota-datos"[^>]*>(.*?)</p>', mod, re.S):
            nota = m.group(1)
            enl = set(re.findall(r'href="\.\./(entrega/datos/[^"]+)"', nota))
            for f in lee - enl:
                problemas.append(f"T3.3: el módulo {k} lee {f} y su nota no lo enlaza")
            if "Son datos de terceros que se redistribuyen <strong>con atribución</strong>:" not in nota:
                problemas.append(f"T3.3: la nota del módulo {k} no lleva la frase de atribución del material")
            for f in enl:
                ruta = RAIZ / f
                if not ruta.is_file():
                    problemas.append(f"T3.3: el módulo {k} enlaza {f}, que no existe")
                    continue
                ign = subprocess.run(["git", "-C", str(RAIZ), "check-ignore", "-q", "--no-index", f],
                                     capture_output=True)
                if ign.returncode == 0:
                    problemas.append(f"T3.3: {f} lo ignora git: no se publicaría")
    # Los ejercicios leen lo que enlaza la nota del módulo 12 (sus enunciados los escribe R).
    m12 = _modulos_de(doc)[-1]
    nota12 = " ".join(re.findall(r'<p class="text-sm nota-datos"[^>]*>(.*?)</p>', m12, re.S))
    for k in range(1, N_EJERCICIOS + 1):
        enun = S[f"e{k}"]["enunciado"]
        for f in re.findall(r"`?([a-z0-9_]+\.(?:gpkg|csv))`?", enun):
            if f"entrega/datos/{f}" not in nota12:
                problemas.append(f"T3.3: el ejercicio {k} lee {f} y la nota del módulo 12 no lo enlaza")
    return problemas


# =====================================================================
# R5 · T5.2: las guardas de los ejercicios
# =====================================================================
# Lo que el encargo pide de los ejercicios, comprobado sobre el documento
# escrito y no sobre la intención:
#   · cada solución trae su código, en R y en Python, con salida anunciada
#     (`#>`), y cada apartado del enunciado —(a), (b)…— tiene su fila en la
#     tabla de pasos;
#   · el ejercicio 1 no repite el criterio del módulo 4: trabaja con
#     departamentos y ninguna cifra de su tabla es una de las que el módulo 4
#     publica de los municipios;
#   · el ejercicio 3 publica, medido, el caso en que la regla de la caja falla;
#   · el código de los ejercicios solo lee archivos del extracto publicado;
#   · la entradilla del módulo 12 cuenta los ejercicios que hay y los módulos
#     que cubren.
_LETRA = re.compile(r"\(([a-e])\)")
_NUM_LETRA = {v: k for k, v in _EN_LETRA.items()}


def guardas_de_t52(doc: str) -> list[str]:
    problemas = []
    m12 = _modulos_de(doc)[-1]
    trozos = m12.split('<div class="ejercicio-guiado">')[1:]
    if len(trozos) != N_EJERCICIOS:
        return [f"T5.2: el módulo 12 tiene {len(trozos)} ejercicios y R publica {N_EJERCICIOS}"]
    for k, t in enumerate(trozos, start=1):
        e = S[f"e{k}"]
        sol = t.split(f'id="cap2-e{k}-sol"', 1)[-1]
        if f'id="cap2-e{k}-pista"' not in t or not e.get("pista"):
            problemas.append(f"T5.2: el ejercicio {k} no trae su pista")
        for leng in ("r", "python"):
            m = re.search(rf'<code class="language-{leng}">(.*?)</code>', sol, re.S)
            if not m or "#&gt;" not in m.group(1):
                problemas.append(f"T5.2: la solución del ejercicio {k} no trae su código de {leng} con salida anunciada")
        if "ejercicio-modulo" not in t:
            problemas.append(f"T5.2: el ejercicio {k} no dice de qué módulo es")
        filas = [html_mod_unescape(x) for x in re.findall(r'<tr><th scope="row">(.*?)</th>', sol)]
        if any(f.startswith("(") for f in filas) or k >= 6:
            pedidas = set(_LETRA.findall(e["enunciado"]))
            tienen = {f[1] for f in filas if _LETRA.match(f)}
            if not pedidas:
                problemas.append(f"T5.2: el enunciado del ejercicio {k} no separa sus apartados")
            for x in sorted(pedidas - tienen):
                problemas.append(f"T5.2: el apartado ({x}) del ejercicio {k} no tiene su fila en la tabla de pasos")
    # E1 no repite el módulo 4.
    _m4 = ([_co["max_3116_pct"], _co["max_9377_pct"], _co["med_3116_pct"], _co["med_9377_pct"],
            _ar["max_3116_pct"], _ar["max_9377_pct"]] + _ar["err_3116_pct"] + _ar["err_9377_pct"])
    _m4_crudo = list(_m4)
    _m4 = {round(abs(x), 5) for x in _m4}
    vals = []
    for pso in S["e1"]["pasos"]:
        v = pso["valor"]
        vals += [x for x in (v if isinstance(v, list) else [v]) if isinstance(x, float)]
    repetidas = sorted({round(abs(x), 5) for x in vals} & _m4)
    if repetidas:
        problemas.append(f"T5.2: el ejercicio 1 publica cifras que ya publica el módulo 4: {repetidas}")
    # H9: y tampoco las escribe en el enunciado ni en la lectura, con 3, 4 o 5 decimales.
    # Reverificación (O7): también la pista y los valores de texto de la tabla, y con 2 decimales.
    _txt1 = " ".join([S["e1"]["enunciado"], S["e1"]["lectura"], S["e1"]["pista"]]
                     + [p["paso"] for p in S["e1"]["pasos"]]
                     + [str(p["valor"]) for p in S["e1"]["pasos"] if not isinstance(p["valor"], (int, float, list))]
                     + [str(v) for p in S["e1"]["pasos"] if isinstance(p["valor"], list)
                        for v in p["valor"] if isinstance(v, str)])
    _en_txt = sorted({f"{abs(x):.{d}f}" for x in _m4_crudo for d in (2, 3, 4, 5)
                      if re.search(rf"(?<![\d.]){re.escape(f'{abs(x):.{d}f}')}(?!\d)", _txt1)})
    if _en_txt:
        problemas.append(f"T5.2: el texto del ejercicio 1 escribe cifras que ya publica el módulo 4: {_en_txt}")
    if "DEPARTAMENTO" not in S["e1"]["enunciado"] or S["e1"]["solucion"]["n_departamentos"] != 33:
        problemas.append("T5.2: el ejercicio 1 ya no trabaja por departamento, que es lo que el módulo 4 no publica")
    # E3: el caso en que la caja falla, medido y publicado.
    e3 = S["e3"]["solucion"]
    t3 = trozos[2]
    caja_d = e3["desplazado"]["caja"]
    if not (e3["solapan_desplazadas"] and not e3["solapan_las_cajas"] and caja_d[2] == e3["n_invertidas"]
            and e3["desplazado"]["departamento"][2] > 0):
        problemas.append("T5.2: el ejercicio 3 ya no mide un caso en que la caja se calla y el departamento deja escapar filas")
    fila = re.search(r'<th scope="row">\(c\) Caja, desplazada[^<]*</th><td>([^<]*)</td>', t3)
    if not fila or fila.group(1) != valor_paso(caja_d):
        problemas.append("T5.2: la tabla del ejercicio 3 no publica la cuenta de la caja con los rangos solapados")
    frase = f"{caja_d[2]} filas invertidas que deja pasar"
    if "rangos solapados" not in S["e3"]["lectura"] or frase not in S["e3"]["lectura"] or frase not in t3:
        problemas.append("T5.2: la lectura del ejercicio 3 no cuenta las filas que la caja deja pasar")
    # El código de los ejercicios lee solo el extracto publicado.
    publicados = {EX[c]["archivo"] for c in EX if isinstance(EX[c], dict) and "archivo" in EX[c]}
    # Verificación de la T5.2 (H8): `file.path("datos", "procesado", "x.gpkg")` deja el nombre
    # sin barra y pasaba. Ahora todo nombre de archivo que no publica el extracto es sospechoso,
    # salvo los que el propio bloque escribe en su carpeta temporal (`file.path(dir, "x")` en R,
    # `d / "x"` en Python).
    # Reverificación (O6): la exención ya no vale para cualquier `file.path(ident, …)` o
    # `ident / …`, que dejaba pasar `ruta <- file.path("datos", "procesado")`. Solo para lo que
    # cuelga de una carpeta temporal: `tempdir()`, o una variable que sale de `tempfile()`,
    # `tempdir()` o `tempfile.mkdtemp()`; y para los nombres de un bucle cuya variable se pega
    # a esa carpeta (`for f in (…): … d / f`).
    for k, cod in enumerate(CODIGOS, start=1):
        txt = _html.unescape(cod)
        temps = set(re.findall(r"(\w+)\s*(?:<-|=)\s*(?:tempfile|tempdir)\(", txt))
        temps |= set(re.findall(r"(\w+)\s*=\s*(?:pathlib\.)?Path\(\s*tempfile\.(?:mkdtemp|gettempdir)\(", txt))
        temps |= set(re.findall(r"(\w+)\s*=\s*tempfile\.(?:mkdtemp|gettempdir)\(", txt))
        raiz_r = "|".join([r"tempdir\(\)"] + [re.escape(t) for t in temps])
        escritos = set(re.findall(rf'file\.path\(\s*(?:{raiz_r})\s*,\s*"([^"/]+\.\w+)"', txt))
        escritos |= set(re.findall(r'Path\(\s*tempfile\.(?:mkdtemp|gettempdir)\(\)\s*\)\s*/\s*"([^"/]+\.\w+)"', txt))
        if temps:
            raiz_py = "|".join(re.escape(t) for t in temps)
            escritos |= set(re.findall(rf'\b(?:{raiz_py})\s*/\s*"([^"/]+\.\w+)"', txt))
        for m in re.finditer(r"for\s*\(?\s*(\w+)\s+in\s+c?\(([^)]*)\)", txt):
            var = re.escape(m.group(1))
            pega = re.search(rf"file\.path\(\s*(?:{raiz_r})\s*,\s*{var}\b", txt) or (
                temps and re.search(rf"\b(?:{raiz_py})\s*/\s*{var}\b", txt))
            if pega:
                escritos |= set(re.findall(r'"([^"/]+\.\w+)"', m.group(2)))
        for f in set(re.findall(r"[A-Za-z0-9_./-]+\.(?:gpkg|csv|json|shp|geojson|rds)", txt)):
            base = f.rsplit("/", 1)[-1]
            if base in publicados and ("/" not in f or f.startswith("entrega/datos/")):
                continue
            if "/" not in f and base in escritos:
                continue
            if "/" in f and not f.startswith("entrega/datos/"):
                problemas.append(f"T5.2: el código del ejercicio {k} lee {f}, fuera de entrega/datos/")
            else:
                problemas.append(f"T5.2: el código del ejercicio {k} lee {f}, que el extracto no publica")
    # La entradilla cuenta lo que hay.
    m = re.search(r"<p>Y (\w+) ejercicios guiados, que entre todos recorren los módulos\s+([^;]+);", m12)
    if not m or _NUM_LETRA.get(m.group(1)) != len(trozos):
        problemas.append(f"T5.2: la entradilla del módulo 12 no dice que hay {len(trozos)} ejercicios")
    elif re.sub(r"\s+", " ", m.group(2)).strip() != _tramos(MODULOS_EJ):
        problemas.append("T5.2: la entradilla del módulo 12 dice otros módulos que los que cubren los ejercicios")
    if f"y {N_EJERCICIOS} ejercicios" not in doc:
        problemas.append("T5.2: la barra no cuenta los ejercicios que hay")
    return problemas


def html_mod_unescape(x):
    return _html.unescape(re.sub(r"<[^>]+>", "", x))


_CRONICA = re.compile(r"\bauditor(?:es|ía|ías)?\b|\bensamblad(?:or|ores|o)\b"
                      r"|\bgenerador(?:es)?\b(?!\s+de\s+números\s+(?:pseudo)?aleatorios)"
                      r"|(?<![\w./-])json\b"
                      r"|\b(?:primera|anterior)\s+versión\b|\bversión\s+anterior\b"
                      r"|\bfase\s+0\b|\bplan\s+del\s+curso\b|\bsyllabus\b|\bmodelos?\s+de\s+lenguaje\b"
                      r"|\bgenera_\w+|\bprecalculo/|\bel\s+curso\s+descartó\b", re.I)
_ATRIBUTOS_LEIDOS = re.compile(r'\b(?:aria-label|title|alt|placeholder)="([^"]*)"')
_AVISOS_JS = ("console.", "mal.push(", "throw new Error(")
_COMENTARIO_JS = re.compile(r"(^|[\s;,{}()\]])//.*$", re.M)


def _sin_avisos(js: str) -> str:
    """El JavaScript sin las llamadas cuyos textos solo ve quien depura (la del capítulo 1)."""
    trozos, i = [], 0
    while True:
        cand = [(js.find(p, i), p) for p in _AVISOS_JS]
        cand = [(j, p) for j, p in cand if j >= 0]
        if not cand:
            trozos.append(js[i:])
            return "".join(trozos)
        j, _ = min(cand)
        trozos.append(js[i:j])
        k = js.find("(", j)
        prof, comilla, m = 0, None, k
        while 0 <= m < len(js):
            c = js[m]
            if comilla:
                if c == "\\":
                    m += 2
                    continue
                if c == comilla:
                    comilla = None
            elif c in "'\"`":
                comilla = c
            elif c == "(":
                prof += 1
            elif c == ")":
                prof -= 1
                if prof == 0:
                    break
            m += 1
        i = m + 1 if m > 0 else len(js)


def _plano(s: str) -> str:
    return " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def cronica_visible(doc: str) -> list[str]:
    """Cada aparición de la crónica de producción en lo que el estudiante lee."""
    fin = doc.rfind("\n  <script>")
    ini = doc.find('<template id="module-1">')
    marcado = doc[ini:fin] if 0 <= ini < fin else ""
    t = re.sub(r"<!--.*?-->", " ", marcado, flags=re.S)
    t = re.sub(r"<pre\b.*?</pre>", " ", t, flags=re.S)
    t = re.sub(r"<(script|style)\b.*?</\1>", " ", t, flags=re.S)
    piezas = [("la prosa", _plano(t))]
    piezas += [("un atributo leído", _plano(v)) for v in _ATRIBUTOS_LEIDOS.findall(t)]
    js = re.sub(r"/\*.*?\*/", " ", doc[fin:], flags=re.S)
    js = _COMENTARIO_JS.sub(r"\1", js)
    js = _sin_avisos(js)
    for lit in re.findall(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`", js):
        piezas.append(("el JavaScript", _plano(lit[1:-1])))
    return [f"{donde}: «…{texto[max(0, m.start() - 50):m.end() + 30]}…»"
            for donde, texto in piezas for m in _CRONICA.finditer(texto)]


def guardas_de_t34(doc: str) -> list[str]:
    problemas = [f"T3.4: crónica de producción en lo que lee el estudiante, {h}" for h in cronica_visible(doc)]
    try:
        medidas = mide_duraciones_cap1.mide(doc)
        decl = mide_duraciones_cap1.declaradas(doc)
    except (SystemExit, Exception) as ex:   # noqa: BLE001
        problemas.append(f"T3.1: no se pueden medir las duraciones del documento: {ex}")
        return problemas
    if len(decl) != len(medidas):
        problemas.append(f"T3.1: la barra declara {len(decl)} duraciones para {len(medidas)} módulos")
    for e, d in zip(medidas, decl):
        med = e["min_principal"]
        if abs(d - med) > mide_duraciones_cap1.TOLERANCIA * med:
            problemas.append(f"T3.1: la duración declarada del módulo {e['modulo']} ({d} min) se sale de "
                             f"±15 % de la medida ({med:.1f} min, mide_duraciones_cap1.py)")
    return problemas


# =====================================================================
# R5 · T5.1: las guardas de las dos autoevaluaciones
#
# Las de la forma son las del capítulo 1 (V-04, V-06, R-03), con la letra en
# el núcleo; las del fondo, de este capítulo. Todas leen el documento YA
# barajado, con cada opción pintada como la pinta el navegador: un literal
# entre comillas simples, una ruta de DATOS_CAP2 o SOL_CAP2, `n5(ruta[, d])`
# o `miles(ruta)`. Lo que no sepa pintar, PARA: medir de menos es peor.
#
#   · cada pregunta remite al módulo que trata su tema, su tema está en lo
#     que pregunta y en la prosa de ese módulo, y lo que se lee al fallarla
#     manda sobre todo a ese módulo («módulos por repasar»);
#   · la correcta no se delata por la longitud (±25 % de la mediana de las
#     incorrectas, y la más larga o la más corta en un tercio como mucho de
#     las de una respuesta), ni por la letra (núcleo), ni porque los
#     absolutos estén solo en las falsas;
#   · las de varias respuestas llevan al menos dos falsas;
#   · un `grafico` dibuja de verdad: hasta la R5 el del módulo 3 no traía
#     `dibujar`, y el motor no pinta nada sin él;
#   · las entradillas cuentan las preguntas y los módulos que hay;
#   · ninguna cifra escrita en QUIZ_JS: los dígitos de sus textos son de una
#     lista cerrada (códigos EPSG, números de módulo, las dimensiones de la
#     DE-9IM), y la tolerancia de la numérica es la de los decimales que pide;
#   · y las cifras que las claves juntan siguen diciendo lo que la clave dice.
# =====================================================================
SEMILLA_CONOCIDA = "cap2-r5-5"   # la primera que reparte, según la última búsqueda entera
HOLGURA_LONGITUD = 0.25
_LITERAL_JS = re.compile(r"'(?:[^'\\\n]|\\.)*'")
_ABSOLUTO = re.compile(r"\b(?:siempre|nunca|jamás|necesariamente|ning[úu]n[oa]?s?|tod[oa]s?|cualquier"
                       r"|cualquiera|únicamente|solo|sin\s+excepción|nada)\b", re.I)
# Los dígitos que un texto del quiz puede llevar escritos: no son medidas.
# Cada excepción, anclada a su frase exacta (revisión de la T5.1: «de 1», «a 1» y «2 puntos» sueltos
# dejaban pasar «a 1 km», «de 1 m» o «2 puntos» de margen de Monte Carlo). Los códigos EPSG son
# nombres; «P pasa del 1 %» es la definición de `mecanismo.ejemplo.d_1pct_m`, como en el panel del
# M9; y los 2, 1 y 0 de la DE-9IM son las dimensiones de su definición.
_FRASES_CON_DIGITOS = (
    "s = 1 pediría k = 1 en todas partes", "(s = 1)", "marca s = 1, donde", "de s = 1 van como un rombo",
    "s = k²", "(1/f = ", "se acerca a 1, pero crece", "su s vale 1 en toda la rejilla",
    "no se aparte de 1 en ningún sitio", "donde P pasa del 1 %",
    "1 es una línea compartida y 0 un punto", "2 para un área, 1 para una línea, 0 para puntos",
    "1 es la línea y 0 el punto", "2 un área, 1 una línea, 0 un punto",
)
_DIGITOS_PERMITIDOS = re.compile(
    r"(?:EPSG:)?\b(?:4326|9377|3857|3116|4218)\b|Bogotá 1975|[Mm]ódulos? \d+(?: y \d+)?|ejercicio \d+"
    r"|#[0-9A-Fa-f]{6}|rgba\([^)]*\)|" + "|".join(re.escape(f) for f in _FRASES_CON_DIGITOS))
# Una cifra es un número suelto: «s2», «WGS84» o «cap2-final» son nombres.
_CIFRA_SUELTA = re.compile(r"(?<![\w-])\d[\d.,]*(?![\w])")


def _expresion_js(bloque: str, campo: str) -> str:
    """La expresión de `campo:` tal como está escrita, hasta la coma que la cierra."""
    m = re.search(rf"\b{campo}\s*:\s*", bloque)
    if not m:
        return ""
    j, hondo, comilla = m.end(), 0, None
    while j < len(bloque):
        c = bloque[j]
        if comilla:
            if c == "\\":
                j += 2
                continue
            if c == comilla:
                comilla = None
        elif c in "'\"":
            comilla = c
        elif c in "([{":
            hondo += 1
        elif c in ")]}":
            if hondo == 0:
                break
            hondo -= 1
        elif c == "," and hondo == 0:
            break
        j += 1
    return bloque[m.end():j].strip()


def _sumandos_js(expr: str) -> list[str]:
    """Los trozos de una concatenación, partidos por los «+» de primer nivel."""
    trozos, ini, hondo, comilla, j = [], 0, 0, None, 0
    while j < len(expr):
        c = expr[j]
        if comilla:
            if c == "\\":
                j += 2
                continue
            if c == comilla:
                comilla = None
        elif c in "'\"":
            comilla = c
        elif c in "([{":
            hondo += 1
        elif c in ")]}":
            hondo -= 1
        elif c == "+" and hondo == 0:
            trozos.append(expr[ini:j].strip())
            ini = j + 1
        j += 1
    trozos.append(expr[ini:].strip())
    return [t for t in trozos if t]


def _dato_js(ruta: str):
    """`DATOS_CAP2.a.b[0]` o `SOL_CAP2.…`, leídos de D y S."""
    m = re.fullmatch(r"(DATOS_CAP2|SOL_CAP2)((?:\.\w+|\[\d+\])+)", ruta.strip())
    if not m:
        raise ValueError(ruta)
    o = D if m.group(1) == "DATOS_CAP2" else S
    for clave, indice in re.findall(r"\.(\w+)|\[(\d+)\]", m.group(2)):
        o = o[clave] if clave else o[int(indice)]
    return o


def _pinta_js(expr: str) -> str:
    """El texto que el navegador pinta para una expresión de las que usa el quiz."""
    fuera = []
    for t in _sumandos_js(expr):
        if len(t) >= 2 and t[0] == "'" and t[-1] == "'":
            fuera.append(re.sub(r"\\(.)", r"\1", t[1:-1]))
            continue
        m = re.fullmatch(r"n5\(([\w.\[\]]+)(?:,\s*([\w.\[\]]+))?\)", t)
        if m:
            d = m.group(2)
            d = 5 if d is None else int(d) if d.isdigit() else int(_dato_js(d))
            fuera.append(f"{float(_dato_js(m.group(1))):.{d}f}")
            continue
        m = re.fullmatch(r"miles\(([\w.\[\]]+)\)", t)
        if m:
            fuera.append(ent(round(float(_dato_js(m.group(1))))))
            continue
        v = _dato_js(t)
        if isinstance(v, (dict, list)) or isinstance(v, bool):
            raise ValueError(t)
        fuera.append(v if isinstance(v, str) else
                     str(int(v)) if float(v).is_integer() else repr(float(v)))
    return _plano("".join(fuera))


def preguntas_del_quiz(doc: str) -> tuple[dict[str, list[dict]], list[str]]:
    """Las preguntas de cada autoevaluación del documento, ya pintadas."""
    quices, problemas = {}, []
    for m in re.finditer(r"\n    AUTOEVALUACIONES\['([^']+)'\] = \[", doc):
        clave = m.group(1)
        ini = doc.index("[", m.end() - 1)
        region = "\n".join(l for l in doc[ini:_fin_js(doc, ini)].splitlines()
                           if not l.lstrip().startswith("//"))
        lista = []
        for k, (a, b) in enumerate(_bloques_js(region, 1, len(region) - 1), 1):
            bloque = region[a:b]
            ref = f"{clave} #{k}"
            p = {"ref": ref, "bloque": bloque,
                 "tipo": (re.search(r"\btipo:\s*'(\w+)'", bloque) or [None, "opcion"])[1],
                 "modulo": int((re.search(r"\bmodulo:\s*(\d+)", bloque) or [0, 0])[1]),
                 "opciones": [], "retros": []}
            for campo in ("pregunta", "retroFallo", "retroAcierto"):
                expr = _expresion_js(bloque, campo)
                try:
                    p[campo] = _pinta_js(expr) if expr else ""
                except (ValueError, KeyError, IndexError, TypeError):
                    problemas.append(f"T5.1: {ref}: no sé pintar el campo {campo} (`{expr[:70]}`); solo "
                                     "entiendo literales, DATOS_CAP2/SOL_CAP2, n5() y miles()")
                    p[campo] = ""
            mo = re.search(r"\bopciones\s*:\s*\[", bloque)
            if mo:
                oi = bloque.index("[", mo.end() - 1)
                of = _fin_js(bloque, oi)
                for oa, ob in _bloques_js(bloque, oi + 1, of - 1):
                    op = bloque[oa:ob]
                    ok = bool(re.search(r"\bcorrecta\s*:\s*true\b", op))
                    try:
                        texto, retro = _pinta_js(_expresion_js(op, "texto")), _pinta_js(_expresion_js(op, "retro"))
                    except (ValueError, KeyError, IndexError, TypeError):
                        problemas.append(f"T5.1: {ref}: no sé pintar la opción `{op.strip()[:70]}`")
                        continue
                    p["opciones"].append((texto, ok))
                    p["retros"].append((ok, retro))
            p["se_pregunta"] = (p["pregunta"] + " " + " ".join(t for t, _ in p["opciones"])).lower()
            lista.append(p)
        quices[clave] = lista
    return quices, problemas


def _al_fallar(p: dict) -> list[str]:
    """Lo que lee quien falla, según el motor de la plantilla (2026-11-30)."""
    if p["tipo"] in ("opcion", "grafico"):
        es_vf = len(p["retros"]) == 2
        return [r for ok, r in p["retros"] if not ok or es_vf] + [p["retroFallo"]]
    if p["tipo"] == "multiple":
        return [p["retroFallo"]] + [r for _, r in p["retros"]]
    return [p["retroFallo"]]


def _cifras_que_sostienen_las_claves() -> list[str]:
    """Lo que cada clave afirma, contra el dato que lo mide. Si R cambia, PARA aquí."""
    fallos = []

    def exige_q(cond, que):
        try:
            bien = bool(cond())
        except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError):
            bien = False
        if not bien:
            fallos.append(f"T5.1: la clave {que}, y el dato ya no lo sostiene")

    pt, fm, cs, po = D["proyecciones"]["tabla"], D["formatos"], D["csv_sf"], D["posicional"]
    sg, mc, tp, gh, jn = po["sesgo"], po["mecanismo"], D["topologia"], D["ingenieria"]["geohash"], D["ingenieria"]["join"]
    ee = pt["nombre"].index("Equal Earth")
    exige_q(lambda: pt["equivalente"] == [i == ee for i in range(len(pt["nombre"]))]
            and not any(c and e for c, e in zip(pt["conforme"], pt["equivalente"]))
            and abs(pt["s_min"][ee] - 1) < 1e-6 and abs(pt["s_max"][ee] - 1) < 1e-6,
            "del módulo 3 dice que Equal Earth es la única equivalente de la rejilla, con s = 1, y que "
            "ninguna es conforme y equivalente a la vez")
    exige_q(lambda: min(pt["s_min"][4], 1 / pt["s_max"][4]) < 0.9 and pt["s_max"][0] > 2 and pt["s_max"][5] > 2
            and pt["nombre"][0] == "Mercator" and pt["nombre"][4] == "Robinson"
            and pt["nombre"][5].startswith("Azimutal") and pt["nombre"][2] == "Mollweide"
            and pt["s_max"][2] - 1 < 0.01 and 1 - pt["s_min"][2] < 0.01,
            "del módulo 3 descarta Robinson, Mercator y la azimutal por su escala de área")
    exige_q(lambda: D["epsg"]["filas"][2]["razon_min"] >= D["epsg"]["panel_tm"]["k0"]["e9377_al_cuadrado"] - 5e-7,
            "de la numérica del módulo 4 dice que ningún municipio baja de k₀²")
    exige_q(lambda: D["medir"]["colombia"]["dif_esfera_km2"] > 0 and D["medir"]["colombia"]["dif_esfera_pct"] > 0,
            "de las trampas del módulo 6 dice que la esfera de s2 infla el área de Colombia")
    sh = fm["shapefile"]
    exige_q(lambda: sh["tipo_logico_despues"] == "integer" and sh["tipo_fecha_despues"] == "Date"
            and fm["gpkg"]["tipo_logico_despues"] == "logical" and 0 < sh["n_cambiados_sf"] <= sh["n_campos"]
            and sh["tildes_sobreviven"] > 0,
            "del módulo 7 dice que el shapefile devuelve el lógico como entero, conserva la fecha y las tildes, "
            "y abrevia los nombres")
    exige_q(lambda: cs["destino"]["nombre"][1] == "la Antártida" and cs["destino"]["n"][1] > cs["n"] / 2
            and cs["n_en_colombia"] == 0 and not cs["hubo_aviso"]
            and cs["ejes"]["sf_obedece_al_registro"] is False and cs["desplazamiento_km_min"] > 1000
            and -90 <= cs["caja_bien"][0] and cs["caja_bien"][2] <= 90,
            "de lon/lat del módulo 8 dice que, sin aviso, casi todas caen en la Antártida y ninguna en Colombia")
    cd = cs["coma_decimal"]
    exige_q(lambda: cd["as_numeric_avisa"] and not cd["mezcla"]["st_as_sf_avisa"]
            and 0 < cd["mezcla"]["recuento"][1] < cd["mezcla"]["recuento"][0]
            and cd["mezcla"]["recuento"][2] == cd["mezcla"]["recuento"][0] - cd["mezcla"]["recuento"][1],
            "de la coma decimal del módulo 8 dice que el archivo mezclado pierde filas sin que st_as_sf avise")
    r2 = po["redondeos"][2]
    exige_q(lambda: r2["decimales"] == 2 and r2["n_posiciones"] < po["n_sedes"] / 2
            and abs(po["men_descartada"]["sedes_por_posicion"] - po["sedes_por_posicion_2dec"]) < 0.5,
            "del redondeo del módulo 9 dice que las sedes se apilan en una rejilla, como en la fuente del MEN")
    exige_q(lambda: mc["robusto"]["corr_supera"] >= 0.99 and sg["corr_pearson"] < mc["robusto"]["corr_supera"] - 0.2
            and sg["mc"]["pct_estrato_monotono"] == 0 and sg["mc"]["pct_peor_igual"] == 100
            and sg["mc"]["pct_mejor_igual"] == 100 and sg["sigma_m"] == mc["sigma_m"],
            "del mecanismo del módulo 9 dice que manda la distancia al borde, no el cociente perímetro/área, "
            "ni el estrato, ni el azar")
    exige_q(lambda: tp["lazo"]["area_antes"] < tp["lazo_asimetrico"]["area_reparada"]
            and tp["lazo_asimetrico"]["area"] < tp["lazo_asimetrico"]["area_reparada"],
            "de la validación del módulo 10 dice que una geometría inválida da un área menor sin aviso")
    m1, m2 = tp["de9im"]["matriz"][1], tp["de9im_panel"]["patron_linea"]["matriz_esquina"]
    exige_q(lambda: tp["de9im"]["caso"][1] == "tocan" and m1[:2] == m2[:2] == "FF" and m1[4] == "1" and m2[4] == "0"
            and m1[:4] == m2[:4] and m1[5:] == m2[5:],
            "de la DE-9IM del módulo 10 dice que las dos cadenas solo difieren en la celda ∂∂, 1 frente a 0")
    exige_q(lambda: gh["niveles"][2]["longitud"] == 6 and gh["frontera"][3]["pct_distinto"] > gh["frontera"][2]["pct_distinto"] > 10,
            "del geohash del módulo 11 dice que muchos vecinos caen en otra celda, y más al afinar")
    exige_q(lambda: jn["pares_tras_cajas"] < jn["pares_fuerza_bruta"] == jn["n_puntos"] * jn["n_poligonos"],
            "del índice del módulo 11 dice que la fuerza bruta evalúa un par por sede y polígono")
    e4 = S["e4"]["solucion"]
    exige_q(lambda: e4["n_cambia_vecino"] == 0 and e4["umbrales"][3]["discrepan"] > 0,
            "del módulo 2 dice que el vecino más próximo aguanta y el umbral no")
    return fallos


def guardas_del_quiz(doc: str) -> list[str]:
    quices, problemas = preguntas_del_quiz(doc)
    prosa = {k + 1: _plano(re.sub(r"<pre\b.*?</pre>", " ", cuerpo, flags=re.S)).lower()
             for k, cuerpo in enumerate(_modulos_de(doc))}
    for clave, temas in TEMAS_QUIZ.items():
        pregs = quices.get(clave, [])
        if len(pregs) != len(temas):
            problemas.append(f"T5.1: «{clave}» tiene {len(pregs)} preguntas y TEMAS_QUIZ declara el tema "
                             f"de {len(temas)}")
        larga = corta = unas = 0
        for p, (modulo, tema, ancla) in zip(pregs, temas):
            ref = p["ref"]
            # --- el módulo, el tema y lo que se lee al fallar ----------------
            if p["modulo"] != modulo:
                problemas.append(f"T5.1: {ref} declara `modulo: {p['modulo']}` y TEMAS_QUIZ la pone en el "
                                 f"módulo {modulo}")
            manda: dict[int, int] = {}
            for texto in _al_fallar(p):
                for g in re.findall(r"módulos?\s+(\d+(?:\s+y\s+\d+)?)", texto, re.I):
                    for k in re.findall(r"\d+", g):
                        manda[int(k)] = manda.get(int(k), 0) + 1
            if not manda:
                problemas.append(f"T5.1: nada de lo que se lee al fallar {ref} manda repasar un módulo")
            elif manda.get(p["modulo"], 0) < max(manda.values()):
                otro = max(manda, key=manda.get)
                problemas.append(f"T5.1: {ref} declara `modulo: {p['modulo']}` y lo que se lee al fallarla "
                                 f"manda sobre todo al módulo {otro}: «módulos por repasar» apuntaría mal")
            if tema.lower() not in p["se_pregunta"]:
                problemas.append(f"T5.1: ni el enunciado ni las opciones de {ref} hablan ya de «{tema}», que "
                                 f"es el tema que TEMAS_QUIZ le da")
            if ancla.lower() not in p["pregunta"].lower():
                problemas.append(f"T5.1: el enunciado de {ref} ya no dice «{ancla}»: si cambió de caso, hay "
                                 f"que revisar su clave y su fila de TEMAS_QUIZ")
            if tema.lower() not in prosa.get(p["modulo"], ""):
                problemas.append(f"T5.1: {ref} remite al módulo {p['modulo']}, que no trata «{tema}»")
            # --- un gráfico que se dibuja --------------------------------------
            if p["tipo"] == "grafico" and not re.search(r"\bdibujar\s*:", p["bloque"]):
                problemas.append(f"T5.1: {ref} es de tipo «grafico» y no trae `dibujar`: el motor no pinta "
                                 f"ningún gráfico y la pregunta habla de uno que no está")
            # --- la numérica: la tolerancia es la de los decimales que pide -----
            if p["tipo"] == "numerica":
                pide = re.search(r"Da (\w+) decimales", p["pregunta"])
                tol = re.search(r"\btolerancia:\s*([\d.e-]+)", p["bloque"])
                dec = {v: k for k, v in _EN_LETRA.items()}.get(pide.group(1)) if pide else None
                if not (dec and tol and abs(float(tol.group(1)) - 0.5 * 10 ** -dec) < 1e-12):
                    problemas.append(f"T5.1: {ref} es numérica y su tolerancia no es media unidad del último "
                                     f"decimal que el enunciado pide («Da N decimales»)")
            # --- la forma --------------------------------------------------
            ops = p["opciones"]
            if not ops:
                continue
            buenas = [t for t, ok in ops if ok]
            malas_t = [t for t, ok in ops if not ok]
            if p["tipo"] == "multiple" and (len(malas_t) < 2 or len(buenas) < 2):
                problemas.append(f"T5.1: {ref} es de varias respuestas con {len(buenas)} ciertas y "
                                 f"{len(malas_t)} falsas: con una sola falsa se acierta buscando la rara, y "
                                 f"hacen falta al menos dos de cada")
            if len(ops) < 3 or not malas_t or not buenas:
                continue
            malas = sorted(len(t) for t in malas_t)
            mediana = (malas[len(malas) // 2] if len(malas) % 2
                       else (malas[len(malas) // 2 - 1] + malas[len(malas) // 2]) / 2)
            for t in buenas:
                if abs(len(t) - mediana) > HOLGURA_LONGITUD * mediana:
                    problemas.append(f"T5.1: {ref}: la opción correcta «{t[:50]}…» mide {len(t)} caracteres y "
                                     f"la mediana de las incorrectas es {mediana:g}: delata por su longitud "
                                     f"(±{HOLGURA_LONGITUD:.0%})")
            # Los absolutos no pueden vivir solo en las falsas: «ninguno»,
            # «siempre», «nada» delataban dos de cada tres distractores.
            con_abs = [t for t in malas_t if _ABSOLUTO.search(t)]
            if len(con_abs) >= 2 and not any(_ABSOLUTO.search(t) for t in buenas):
                problemas.append(f"T5.1: {ref}: {len(con_abs)} opciones falsas llevan un absoluto "
                                 f"(«{_ABSOLUTO.search(con_abs[0]).group(0)}»…) y ninguna cierta: el absoluto "
                                 f"delata las falsas")
            if p["tipo"] in ("opcion", "grafico") and len(buenas) == 1:
                unas += 1
                larga += len(buenas[0]) > malas[-1]
                corta += len(buenas[0]) < malas[0]
        for veces, cual in ((larga, "larga"), (corta, "corta")):
            if unas and veces * 3 > unas:
                problemas.append(f"T5.1: en «{clave}» la correcta es la opción más {cual} en {veces} de las "
                                 f"{unas} preguntas de una respuesta: marcar siempre la más {cual} acierta de "
                                 f"más (tope: un tercio)")
    problemas += posiciones_cargadas(quices)

    # --- las entradillas: cuántas preguntas y de qué módulos ---------------
    cuerpos = _modulos_de(doc)
    for k, clave in ((6, "cap2-trampas"), (12, "cap2-final")):
        pregs = quices.get(clave, [])
        n, cubre = len(pregs), _tramos(p["modulo"] for p in pregs)
        if pregs and sorted(p["modulo"] for p in pregs) != sorted(_cubre(clave)):
            problemas.append(f"T5.1: los módulos de «{clave}» no son los de TEMAS_QUIZ")
        cuerpo = cuerpos[k - 1] if len(cuerpos) >= k else ""
        m = re.search(rf'<div class="quiz" data-quiz="{clave}">.*?<p[^>]*>(.*?)</p>', cuerpo, re.S)
        if not m:
            problemas.append(f"T5.1: no encuentro la entradilla de «{clave}» en el módulo {k}")
            continue
        antes = cuerpo[:m.start()]
        anuncio = _plano(antes[antes.rfind("<p"):]) + " " + _plano(m.group(1))
        h4 = re.search(r"<h4>.*?</i>\s*(.*?)</h4>", cuerpo[m.start():], re.S)
        anuncio += " " + (_plano(h4.group(1)) if h4 else "")
        dichas = [int(w) if w.isdigit() else {v: q for q, v in _EN_LETRA.items()}.get(w.lower(), -1)
                  for w in re.findall(r"\b(\d+|[a-záéíóú]+)\s+(?:preguntas|trampas)\b", anuncio, re.I)
                  if w.isdigit() or w.lower() in _EN_LETRA.values()]
        if not dichas or any(x != n for x in dichas):
            problemas.append(f"T5.1: el módulo {k} anuncia {dichas or 'sin número'} preguntas y «{clave}» "
                             f"tiene {n}")
        tramo = cubre.replace(" a ", " al ") if k == 6 else cubre
        if f"del {tramo}" not in anuncio and f"módulos {tramo}" not in anuncio:
            problemas.append(f"T5.1: la entradilla de «{clave}» no dice qué módulos cubre, que son {cubre}: "
                             f"«{anuncio[-160:]}»")
        if k == 12:
            solo = sorted(set(_cubre("cap2-trampas")) - set(p["modulo"] for p in pregs))
            dice = f"los del {_tramos(solo).replace(' a ', ' al ')} se preguntan en las trampas del módulo 6"
            if solo and dice not in anuncio:
                problemas.append(f"T5.1: la entradilla de «cap2-final» no dice «{dice}»: o calla dónde se "
                                 f"preguntan, o sugiere que salen en el cuestionario final, y no salen")
        if re.search(r"\bonce módulos\b|\btodos los módulos\b", anuncio, re.I):
            problemas.append(f"T5.1: la entradilla de «{clave}» promete todos los módulos, y cubre {cubre}")

    # --- ninguna cifra escrita en QUIZ_JS -----------------------------------
    js = "\n".join(l for l in QUIZ_JS.splitlines() if not l.lstrip().startswith("//"))
    for lit in _LITERAL_JS.findall(js):
        resto = _DIGITOS_PERMITIDOS.sub(" ", lit[1:-1])
        if _CIFRA_SUELTA.search(resto):
            problemas.append(f"T5.1: un texto del quiz lleva una cifra escrita a mano: «{lit[1:-1][:80]}»; "
                             f"tiene que salir de DATOS_CAP2 o SOL_CAP2")
    for m in re.finditer(r"\n    AUTOEVALUACIONES\['[^']+'\] = \[", js):
        ini = js.index("[", m.end() - 1)
        sin_lit = _LITERAL_JS.sub("''", js[ini:_fin_js(js, ini)])
        sin_lit = re.sub(r"\b(?:modulo|alto|tolerancia):\s*[\d.e-]+|\[\d+\]|,\s*\d+\)", " ", sin_lit)
        for num in re.findall(r"(?<![\w.])\d[\d.]*", sin_lit):
            problemas.append(f"T5.1: el quiz calcula o escribe el número {num} fuera de un texto; las "
                             f"cifras salen de DATOS_CAP2 o SOL_CAP2")
    problemas += _cifras_que_sostienen_las_claves()
    return problemas


def main() -> int:
    doc = PLANTILLA.read_text(encoding="utf-8")
    print(f"\n=== ensambla_cap2.py ===\nplantilla: {len(doc)/1024:.0f} KB\n")

    doc = sustituye(doc, "<title>Plantilla de capítulo — Estadística Espacial</title>",
                    f"<title>Capítulo 2 · {D['meta']['titulo']} — Estadística Espacial</title>",
                    "título")
    doc = sustituye(doc, "PLANTILLA BASE •\n              5 MÓDULOS DE DEMOSTRACIÓN • UNBOSQUE 2026-II",
                    f"CAPÍTULO 2 • CRS Y GEORREFERENCIACIÓN •\n"
                    f"              SEMANAS {D['meta']['semana']} • UNBOSQUE 2026-II",
                    "subtítulo de la cabecera")
    doc = sustituye(doc, "Estadística Espacial (20929) • Plantilla de\n          capítulo • UnBosque 2026-II",
                    f"Estadística Espacial (20929) • Capítulo 2 de 10 •\n"
                    f"          Semanas {D['meta']['semana']} • UnBosque 2026-II",
                    "pie")

    doc = reemplaza_region(doc, "    const courseData = {", "\n    };\n", COURSE_DATA,
                           "courseData + DATOS_CAP2", max_lineas=20)

    doc = reemplaza_region(
        doc,
        "  <!-- ============================================================ -->\n"
        "  <!-- MÓDULO 1 · Cajas y tipografía",
        "\n  <script>", MODULOS.lstrip("\n") + "\n  <script>",
        "los doce módulos", max_lineas=600)

    vieja = [l for l in doc.splitlines() if l.startswith("    GEOMAPAS['demo-mapa'] =")]
    if len(vieja) != 1:
        sys.exit(f"PARADO: {len(vieja)} registros de GEOMAPAS['demo-mapa'], se esperaba 1")
    doc = sustituye(doc, vieja[0], GEOMAPAS_JS.rstrip("\n"), "los siete .geomapa")
    doc = sustituye(doc, "        iniciarGeomapas();\n",
                    "        iniciarGeomapas();\n        cablearCap2();\n",
                    "la llamada a cablearCap2()")

    # El glosario de notación es del capítulo 1: aquí el de demostración
    # se retira sin sustituto, y el módulo que lo usaba no existe.
    doc = reemplaza_region(doc, "    GLOSARIOS['demo-notacion'] = {", "\n    };\n",
                           "    // El glosario de notación del curso vive en el capítulo 1.\n",
                           "GLOSARIOS", max_lineas=40)

    doc = reemplaza_region(
        doc,
        "    // --- Deslizadores sobre un gráfico de línea ----------------------\n"
        "    SIMULADORES['demo-deslizadores'] = function (raiz) {",
        "    // ================================================================\n"
        "    // Autoevaluación de demostración: una pregunta de cada tipo\n",
        SIMULADORES_JS
        + "    // ================================================================\n"
          "    // Autoevaluación de demostración: una pregunta de cada tipo\n",
        "los tres simuladores de demostración", max_lineas=140, min_lineas=100)

    doc = reemplaza_region(doc, "    AUTOEVALUACIONES['demo'] = [", "\n    ];\n",
                           QUIZ_JS, "AUTOEVALUACIONES", max_lineas=90)

    # La plantilla trae un simulacro de demostración desde 2026-09-18. Este
    # documento no publica ninguno, así que su registro se borra en vez de
    # viajar muerto: el ÚNICO que lo sustituye por uno real es el capítulo 4.
    doc = reemplaza_region(doc, "    SIMULACROS['demo'] = {", "\n    };\n",
                           "", "el simulacro de demostración", max_lineas=40)

    # Y la tabla de ranking de demostración, por lo mismo. Esta llevaba ahí
    # desde que existe el componente: el preparcial la borraba —su guarda no
    # deja sobrevivir ningún demo— y nadie más, así que viajaba en nueve de los
    # once documentos sin que ninguno tenga un `data-tabla-ranking` que pintar.
    doc = reemplaza_region(doc, "    TABLAS_RANKING['demo'] = function () {", "\n    };\n",
                           "", "la tabla de ranking de demostración", max_lineas=40)

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    # El orden de las opciones se decide en `baraja_opciones.py`, y es la
    # corrección del 2026-09-02: escritas de una en una, las 51 preguntas de
    # los cinco capítulos tenían la correcta la PRIMERA, y el motor no baraja.
    # Desde la R5 (C2-10), con la primera semilla que reparte la letra de la
    # correcta: con «cap2» no caía nunca en la b), y la a) era correcta en las
    # dos de varias respuestas.
    doc = baraja_repartida(doc, "cap2", semilla_conocida=SEMILLA_CONOCIDA, donde="ensambla_cap2.py",
                           reparte=lambda candidato: not posiciones_cargadas(preguntas_del_quiz(candidato)[0]))

    doc = aplica_boton(doc, PUBLICADO, RAIZ, "franja")
    # Capa de fuentes (R4 · T4.2): el texto de las <cite class="cita"> y las listas de
    # fuentes de cada módulo los escribe genera_referencias.py desde la instantánea de
    # Zotero. Nadie los teclea; audita_citas.py (F02) comprueba que no se desfasen.
    doc = genera_referencias.genera(doc, *genera_referencias.carga_biblioteca())
    DESTINO.write_text(doc, encoding="utf-8")

    # --- Guardas de salida ----------------------------------------------
    marcado = doc[:doc.rindex("\n  <script>")]
    mods = doc.count('<template id="module-')
    bloques_r = doc.count('class="language-r"')
    bloques_py = doc.count('class="language-python"')
    cifras = doc.count("#&gt;") + doc.count("#>")
    lienzos = marcado.count("<canvas")
    con_alt = sum(1 for c in marcado.split("<canvas")[1:]
                  if "aria-label" in c.split(">")[0])
    ejercicios = marcado.count('<div class="ejercicio-guiado">')

    codigo = "\n".join(l for l in doc.splitlines() if not l.lstrip().startswith("//"))

    def par(attr, registro):
        return (sorted(set(re.findall(attr, marcado))), sorted(set(re.findall(registro, codigo))))

    usados, registrados = par(r'data-geomapa="([^"]+)"', r"GEOMAPAS\['([^']+)'\]\s*=")
    sims_usados, sims_reg = par(r'data-simulador="([^"]+)"', r"SIMULADORES\['([^']+)'\]\s*=")
    quiz_usados, quiz_reg = par(r'data-quiz="([^"]+)"', r"AUTOEVALUACIONES\['([^']+)'\]\s*=")

    print(f"\n{DESTINO.relative_to(RAIZ) if DESTINO == PUBLICADO else DESTINO}  {len(doc)/1024:.0f} KB")
    print(f"  {mods} módulos · {len(sims_usados)} simuladores · {len(usados)} mapas · "
          f"{bloques_r} bloques de R y {bloques_py} de Python · {cifras} cifras anunciadas")
    print(f"  {lienzos} lienzos, {con_alt} con aria-label · "
          f"{ejercicios} ejercicios guiados · {len(quiz_usados)} autoevaluaciones")

    problemas = []
    if mods != 12:
        problemas.append(f"hay {mods} módulos y tienen que ser 12")
    if lienzos != con_alt:
        problemas.append(f"{lienzos - con_alt} lienzos sin aria-label")
    # NI EL TÍTULO COMO ETIQUETA, NI UNA LECTURA QUE NO LO DESCRIBA (M9). Tener
    # `aria-label` no basta: hasta el 2026-10-27 los diez lo tenían, y era el
    # título. Se mira el marcado tal como lo escribe `sim()`, y se exige que
    # lo cubra entero: un simulador con lectura que la expresión no reconozca
    # también para, porque sería uno que esta guarda no está mirando.
    _sims = list(re.finditer(
        r'data-simulador="([^"]+)">\s*<h4>((?:(?!</h4>).)*)</h4>(?:(?!data-simulador=).)*?'
        r'<div class="grafico-wrapper"[^>]*>\s*<canvas([^>]*)></canvas>\s*</div>\s*'
        r'<div class="simulador-lectura"([^>]*)>', marcado, re.S))
    # MANDOS QUE NO ESTÁN, O QUE NO TIENEN DÓNDE (2026-10-27). Un `.simulador-controles` vacío deja el hueco
    # de su margen y el icono de los deslizadores sin nada que mover; un simulador que construye mandos sin
    # contenedor no los enseña, porque su ayudante vuelve sin hacer nada. Se cruza el marcado de cada
    # simulador con el cuerpo de su función (hasta su `};`), buscando las llamadas a los ayudantes.
    for _m in re.finditer(r'data-simulador="([^"]+)">(.*?)</h4>(.*?)<div class="(?:grafico-wrapper|simulador-lectura)',
                           marcado, re.S):
        _ident, _tras = _m.group(1), _m.group(3)
        _fn = SIMULADORES_JS.split(f"SIMULADORES['{_ident}'] = function", 1)
        if len(_fn) < 2:
            continue
        _fn = _fn[1].split("\n    };\n", 1)[0]
        _tiene = 'class="simulador-controles"' in _tras
        _llena = bool(re.search(r"\b(?:botonera\w*|botones\d\w*|deslizador\w*)\(raiz\b"
                                 r"|querySelector\('\.simulador-controles'\)", _fn))
        if _tiene and not _llena:
            problemas.append(f"{_ident}: publica un contenedor de mandos y su JS no pone ninguno (mandos=False)")
        if _llena and not _tiene:
            problemas.append(f"{_ident}: su JS construye mandos y el marcado no tiene dónde ponerlos")
    _con_lectura = marcado.count('class="simulador-lectura"')
    if len(_sims) != _con_lectura:
        problemas.append(f"simuladores con lectura: {_con_lectura}, "
                         f"y la guarda de accesibilidad reconoce {len(_sims)}")
    for m in _sims:
        ident, lienzo, caja = m.group(1), m.group(3), m.group(4)
        titulo = _html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        etq = re.search(r'aria-label="([^"]*)"', lienzo)
        etq = _html.unescape(etq.group(1)).strip() if etq else ""
        if titulo in etq or len(etq) < 80:
            problemas.append(f"{ident}: el aria-label no describe el gráfico («{etq[:50]}»)")
        if (f'aria-describedby="lectura-{ident}"' not in lienzo
                or f'id="lectura-{ident}"' not in caja or 'aria-live="polite"' not in caja):
            problemas.append(f"{ident}: la lectura no es la descripción del lienzo")
    if ejercicios != N_EJERCICIOS or N_EJERCICIOS != 11:
        problemas.append(f"hay {ejercicios} ejercicios guiados, R dice {N_EJERCICIOS} y tienen que ser 11")
    for etq, us, rg in (("mapas", usados, registrados), ("simuladores", sims_usados, sims_reg),
                        ("autoevaluaciones", quiz_usados, quiz_reg)):
        huerfanos = set(us) - set(rg)
        sobrantes = set(rg) - set(us)
        if huerfanos:
            problemas.append(f"{etq} usados y no registrados: {sorted(huerfanos)}")
        if sobrantes:
            problemas.append(f"{etq} registrados y no usados: {sorted(sobrantes)}")

    # «DESCRIBIR EL MAPA» (2026-11-02). Cada mapa que el documento usa trae
    # su descripción —los de las proyecciones, una por vista—, y lo que esas
    # frases afirman de la forma se comprueba contra el dato.
    problemas += revisa_textos(marcado, GEOMAPAS_JS, DESCRIPCIONES)
    problemas += guardas_de_las_descripciones()
    problemas += guardas_de_t33(doc)
    problemas += guardas_de_t34(doc)
    problemas += guardas_del_quiz(doc)
    problemas += guardas_de_t52(doc)
    # Y los botones de las proyecciones, que no existieron hasta esa fecha:
    # su contenedor fuera del mapa, el getter que lee la vista y la llamada
    # que los pone. Sin cualquiera de los tres, el mapa enseña una sola vista.
    for _id, _var in (("cap2-proyecciones", "vistaMundo2"), ("cap2-proyecciones-co", "vistaCo2")):
        if (f'id="ctrl-{_id}"' not in marcado
                or f"get vista() {{ return {_var}; }}" not in GEOMAPAS_JS
                or "        iniciarGeomapas();\n        cablearCap2();\n" not in doc):
            problemas.append(f"{_id}: sin botones de vista (contenedor, getter o llamada a cablearCap2)")

    # Los tipos de pregunta que el motor CONOCE. Un tipo inventado no da
    # error de sintaxis: revienta en tiempo de ejecución dentro de
    # iniciarAutoevaluaciones() y se lleva por delante todo lo que
    # loadModule() llama después. En T1.2 dejó sin pintar un mapa entero
    # en un módulo de doce.
    TIPOS = {"opcion", "multiple", "numerica", "grafico"}
    usados_tipo = set(re.findall(r"tipo:\s*'([a-z]+)'", QUIZ_JS))
    if usados_tipo - TIPOS:
        problemas.append(f"tipos de pregunta que el motor no conoce: {sorted(usados_tipo - TIPOS)}")

    # KaTeX no entiende el espacio fino U+202F: dentro de una fórmula
    # avisa por consola y deja un hueco sin métrica.
    for f in re.findall(r"\\\((.*?)\\\)", doc, re.S):
        if "\u202f" in f:
            problemas.append(f"una fórmula lleva U+202F: {f[:60]!r}")
            break

    if problemas:
        print("\n  PROBLEMAS:")
        for p in problemas:
            print(f"   - {p}")
        return 1
    print("\n  Capítulo 2 ensamblado.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
