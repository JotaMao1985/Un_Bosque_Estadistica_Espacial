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
  2. **5 ejercicios guiados en vez de 4.**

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
from baraja_opciones import baraja_documento

RAIZ = pathlib.Path(__file__).resolve().parent.parent
from pon_boton_indice import aplica as aplica_boton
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

el, gr, pr = D["elipsoide"], D["grados"], D["proyecciones"]
ep, et, md = D["epsg"], D["etiquetar"], D["medir"]
fo, cs, po = D["formatos"], D["csv_sf"], D["posicional"]
tp, ig = D["topologia"], D["ingenieria"]
PT = pr["tabla"]


def n(x, d=5):
    """Cinco decimales por defecto: la regla de publicación de T0.5."""
    return f"{float(x):.{d}f}"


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


def mapa_html(ident, titulo, controles=False):
    """El div de un `.geomapa`, y sus botones FUERA de él.

    Hasta el 2026-11-02 este div llevaba dentro un `.geomapa-controles`, y
    `iniciarGeomapas()` REESCRIBE el innerHTML del mapa para montar su marco,
    su leyenda y sus desplegables: los botones de las proyecciones no
    existieron nunca. La prosa del módulo 3 decía «cambia de proyección con
    los botones» y el mapa enseñaba Mercator y nada más, sin un error en
    consola. Van como HERMANO del mapa, como en el capítulo 3, y los pone
    `cablearCap2()`.
    """
    ctrl = (f'      <div class="geomapa-controles" id="ctrl-{ident}" role="group" '
            f'aria-label="Elige la proyección del mapa"></div>\n' if controles else "")
    return ctrl + f"""      <div class="geomapa" data-geomapa="{ident}">
        <p class="geomapa-titulo">{titulo}</p>
        <div class="geomapa-marco">
          <canvas class="geomapa-lienzo" role="img" aria-label="{titulo}"></canvas>
        </div>
      </div>
"""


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
_ARIA_RADIOS = (
    f"Gráfico de línea: los dos radios de curvatura del elipsoide, en km, en {len(_r['lat'])} latitudes "
    f"de {n(_r['lat'][0], 0)}° a {n(_r['lat'][-1], 0)}°, puestas a la misma distancia en el eje aunque no "
    "lo estén. N, el del primer vertical, va en verde, y M, el del meridiano, en naranja. Los dos crecen "
    f"hacia el polo y M más deprisa, así que su razón N/M baja de {n(_r['razon_N_M'][0])} en el ecuador a "
    f"{n(_r['razon_N_M'][-1])} a {n(_r['lat'][-1], 0)}°. La lectura da cuánto le saca N a M en el ecuador y "
    "esas dos razones.")
_ARIA_GRADOS = (
    f"Gráfico de línea: cuántos metros mide un grado sobre el elipsoide WGS84 en {len(gr['lat'])} "
    f"latitudes de {n(gr['lat'][0], 0)}° a {n(gr['lat'][-1], 0)}°, con el eje vertical desde cero. El grado "
    f"de longitud, en naranja, cae de {ent(gr['lon_m_elipsoide'][0])} m en el ecuador a "
    f"{ent(gr['lon_m_elipsoide'][-1])} m a {n(gr['lat'][-1], 0)}°; el de latitud, en verde, apenas se mueve "
    f"—crece {ent(gr['lat_elipsoide_recorrido_m'])} m en todo el tramo—, y en marrón discontinuo va el de "
    "latitud sobre la esfera, que es constante. La lectura da el grado de longitud en el ecuador y en el "
    "extremo, cuántas veces mide el de Bogotá el de Oslo y lo que recorre el de latitud.")

MOD1 = cabecera(
    1, "La Tierra no es plana ni una esfera", "Geoid, ellipsoid, datum",
    "Situar el curso dentro de un SIG, y distinguir geoide, elipsoide y datum "
    "midiendo qué cuesta confundirlos."
) + f"""
      <p>El curso empieza por una palabra que el syllabus da por sabida y conviene no dar por
      sabida: <strong>sistema de información geográfica</strong>, SIG. La definición de manual
      —un sistema para capturar, almacenar, consultar, analizar y representar datos referidos a
      la superficie terrestre— es correcta y sirve de poco, porque describe igual de bien a una
      hoja de cálculo con una columna de direcciones. Lo que de verdad separa a un SIG de una
      tabla es más estrecho y más útil: en un SIG <strong>la posición es un atributo de primera
      clase</strong>. No es un dato que acompaña a la fila, es un dato sobre el que se pregunta,
      y las preguntas que admite —qué contiene a qué, qué toca a qué, qué queda a menos de
      quinientos metros de qué— no se responden ordenando ni filtrando las demás columnas.</p>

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

      <p>Que esas tres piezas signifiquen lo mismo en R, en Python, en PostGIS y en QGIS no es
      casualidad: hay un estándar debajo, <strong>Simple Features</strong>, del Open Geospatial
      Consortium (OGC) y recogido en la norma ISO 19125. Fija los siete tipos de geometría
      corrientes, cómo se escriben y qué quiere decir que dos geometrías se toquen. El paquete
      <code>sf</code> se llama así por él —<em>simple features</em>—, y por eso una capa escrita
      desde R se abre sin traducción en GeoPandas o en QGIS. Ese es el modelo
      <strong>vectorial</strong>: objetos discretos con frontera. Hay un segundo modelo, el
      <strong>ráster</strong> —una rejilla regular de celdas, que es como se guardan las
      imágenes de satélite y los modelos de elevación—, y este curso lo usa poco: del variograma
      a la econometría espacial, casi todo lo que viene después ocurre sobre datos
      vectoriales.</p>

      <p>Falta decir por qué el SIG de este curso se escribe en vez de pulsarse. No es que QGIS
      sea peor —para mirar una capa, componer un mapa o corregir una geometría a mano es mejor,
      y conviene tenerlo instalado—: es que <strong>un clic no deja rastro</strong>. Un análisis
      hecho con el ratón no se vuelve a ejecutar sobre los datos del año siguiente, no lo puede
      revisar otra persona y no se sostiene en un informe. Así que aquí el SIG es <code>sf</code>
      sobre R, con GeoPandas al lado, y por debajo corren los mismos motores que usa QGIS: GDAL
      para leer y escribir, GEOS para la geometría plana y PROJ para las transformaciones de
      coordenadas. Es la misma maquinaria, gobernada desde un guion en vez de desde un menú.</p>

      <p>Con eso ya se puede repartir el capítulo. Los módulos 1 a 6 son la segunda pieza de la
      lista: qué es un sistema de referencia, qué destruye una proyección, cuál elegir y qué
      pasa si se etiqueta mal. Los módulos 7 a 11 son la primera y la tercera: en qué formato
      vive una capa, cómo se construye desde un CSV, cómo se valida y cómo se opera sobre ella
      cuando las filas se cuentan por millones. Y la advertencia que los cose: <strong>una capa
      sin sistema de referencia declarado no es una capa</strong>, es una tabla de números que
      se parecen a coordenadas.</p>

      <p>Todo lo que este curso va a hacer —contar puntos, comparar áreas, ajustar un
      variograma— empieza por una pregunta que parece de otra asignatura: <em>¿sobre qué
      superficie estamos midiendo?</em> La respuesta corta es que sobre ninguna sola. La Tierra
      tiene una forma física irregular, el <strong>geoide</strong>, que se aproxima con una
      superficie matemática manejable, el <strong>elipsoide</strong>, y esa aproximación hay
      que anclarla al terreno con un <strong>datum</strong>. Tres cosas distintas que en el
      lenguaje corriente se llaman «el sistema de coordenadas».</p>

      <p>La idea que sostiene el capítulo entero es esta: <strong>un sistema de referencia mal
      puesto no da error, da un resultado equivocado con buena cara</strong>. Ponerlo mal no
      detiene nada: como mucho hay un aviso —el módulo 5 enseña cuál, y lo fácil que es no
      verlo—. Lo que se detiene después, cuando se detiene, lo hace con un mensaje que no
      nombra el sistema de referencia; y mientras tanto el número que sale tiene todo el
      aspecto de un número correcto. Por eso los
      once módulos que siguen no discuten cuál es el sistema correcto en abstracto:
      <em>miden</em> lo que cuesta cada equivocación concreta.</p>

      <div class="definition">
        <h3>El elipsoide WGS84, en números</h3>
        <p>El elipsoide de referencia del GPS y de casi todo dato global es un elipsoide de
        revolución achatado por los polos. Sus dos parámetros están <em>definidos</em>, no
        medidos: el semieje mayor vale exactamente {firma(ent(el['a']), ' m')} y el
        aplanamiento inverso, exactamente {firma(n(el['aplanamiento_inv'], 9))}. De ahí sale
        todo lo demás: el semieje menor, {firma(n(el['b'], 4), ' m')}, y con él un
        abultamiento ecuatorial de {firma(n(el['a_menos_b'], 4), ' m')} — algo más de
        veintiún kilómetros de diferencia entre el radio del ecuador y el del polo.</p>
      </div>

      <p>Ese achatamiento no es un adorno: cambia el tamaño de las cosas según dónde estén. La
      curvatura del elipsoide se describe con dos radios que no coinciden —el del meridiano,
      \\(M\\), y el del primer vertical, \\(N\\)— y su cociente mide cuánto se aparta la
      superficie de una esfera en cada latitud. El simulador siguiente los recorre: fíjate en
      que en el ecuador \\(N\\) supera a \\(M\\) en {n(_r['n_menos_m_km'][0], 2)}&nbsp;km y
      que la diferencia se cierra según se sube hacia el polo.</p>

      <p>\\( M(\\varphi) = \\dfrac{{a\\,(1-e^2)}}{{(1-e^2\\sin^2\\varphi)^{{3/2}}}}
      \\qquad N(\\varphi) = \\dfrac{{a}}{{(1-e^2\\sin^2\\varphi)^{{1/2}}}} \\)</p>

{sim('radios', 'Los dos radios de curvatura del elipsoide, por latitud',
     'Con la primera excentricidad al cuadrado e² = ' + n(el['e2'], 8) + '.', mandos=False, aria=_ARIA_RADIOS)}
      <p>Lo que el simulador enseña es que la Tierra no tiene «un radio». En cuanto una
      fórmula pide uno —y la geodesia esférica lo pide todo el rato— hay que decir cuál, y esa
      elección se paga. El módulo 6 pondrá cifra a ese pago sobre el área de Colombia; aquí
      basta con una distancia larga.</p>

      <div class="warning-box">
        <h3>La esfera contra el elipsoide, sobre {el['esfera_vs_elipsoide']['origen']}–{el['esfera_vs_elipsoide']['destino']}</h3>
        <p>La geodésica sobre el elipsoide mide
        {firma(ent(el['esfera_vs_elipsoide']['d_elipsoide_m']), ' m')} y la de la esfera que
        usa <code>s2</code>, {firma(ent(el['esfera_vs_elipsoide']['d_esfera_m']), ' m')}. La
        diferencia es de {firma(n(el['esfera_vs_elipsoide']['dif_m'], 3), ' m')}, un
        {firma(n(el['esfera_vs_elipsoide']['dif_pct']) + ' %')} del total. Es poco, y conviene
        no concluir de ahí que la esfera sea una buena aproximación: en esta ruta sus errores
        se compensan. El módulo 6 mide lo que pasa cuando no se compensan.</p>
      </div>

      <p>Falta la tercera pieza, y es la que más silencio hace. El <strong>datum</strong> es lo
      que ata el elipsoide al terreno: dice dónde está su centro y cómo está orientado.
      Cambiar de datum sin cambiar las cifras de latitud y longitud no produce ningún error
      —las cifras siguen siendo latitudes y longitudes válidas— pero señala otro punto del
      suelo. Colombia usó durante décadas el datum <em>Bogotá 1975</em> (EPSG&nbsp;{_dt['destino_epsg']}).
      Para pasar de él a WGS84 el registro EPSG no trae una transformación sino
      {ent(_dt['n_transformaciones'])}. Dos son de tres parámetros, es decir, solo desplazan
      el centro del elipsoide: «{_t3['nombre']}», que lo mueve
      ({n(_t3['terna']['dx_m'], 0)}, {n(_t3['terna']['dy_m'], 0)}, {n(_t3['terna']['dz_m'], 0)})&nbsp;m y
      declara una exactitud de {n(_t3['exactitud_m'], 0)}&nbsp;m, la peor de todas, y
      «{_d3['otra']}», que declara {n(_d3['otra_exactitud_m'], 1)}&nbsp;m, la mejor. Las demás
      añaden rotaciones y un factor de escala. PROJ, la biblioteca que hace la cuenta por
      debajo de <code>st_transform</code>, las ordena según la zona que se le pida, y para las
      cinco ciudades de la tabla no pone primero ninguna de esas dos sino otras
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

{tabs('El elipsoide desde el código',
      '''library(sf)
source("precalculo/fuentes.R")     # carga_municipios() y las rutas del curso
cr &lt;- st_crs(4326)
round(as.numeric(cr$SemiMajor), 1)
#&gt; [1] ''' + ent(el['a']).replace(chr(0x202f), '') + '''

# El datum viejo: mismas cifras, otro punto del suelo
p &lt;- st_sfc(st_point(c(-74.0721, 4.7110)), crs = 4326)
q &lt;- st_transform(p, 4218)
sf_use_s2(FALSE)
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
""" + CIERRE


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
      biblioteca las tratará como tales si se lo pides, y ninguna se quejará. El problema es
      que <strong>un grado no mide lo mismo en los dos ejes, ni lo mismo en todas partes</strong>,
      y una resta entre grados no es una distancia.</p>

      <p>El grado de <em>longitud</em> es un arco sobre un paralelo, y los paralelos se
      encogen hacia los polos: su longitud va con el coseno de la latitud. El grado de
      <em>latitud</em> es un arco sobre el meridiano y sería constante sobre una esfera; sobre
      el elipsoide crece un poco hacia el polo, porque allí la curvatura es menor. Las dos
      cosas se ven a la vez en el simulador.</p>

{sim('grados', 'Cuánto mide un grado, según la latitud',
     'Distancias geodésicas sobre el elipsoide WGS84.', mandos=False, aria=_ARIA_GRADOS)}
      <p>En el ecuador un grado de longitud mide {firma(n(gr['lon_m_elipsoide'][0], 2), ' m')}
      y uno de latitud {firma(n(gr['lat_m_elipsoide'][0], 2), ' m')}; a 80° el de longitud ha
      caído a {firma(n(gr['lon_m_elipsoide'][-1], 2), ' m')}, un
      {firma(n(gr['lon_pct_del_ecuador'][-1]) + ' %')} de lo que medía. Y hay un detalle que
      conviene no pasar por alto: <strong>sobre la esfera el grado de latitud es constante</strong>
      —su recorrido en la tabla es de {n(gr['lat_esfera_constante'], 8)}&nbsp;m— mientras que
      sobre el elipsoide recorre {firma(n(gr['lat_elipsoide_recorrido_m'], 2), ' m')}. La
      constancia es el artefacto, no el dato.</p>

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
      son ciertas al mismo tiempo, y aprender a sostenerlas juntas es la mitad del capítulo:
      <strong>una medida puede ser buenísima en promedio y romper igualmente la decisión que
      se toma con ella</strong>. El ejercicio 4 del módulo 12 lo lleva hasta el final con los
      grafos de vecindad del capítulo 6.</p>

{tabs('Un grado, medido',
      '''p1 &lt;- st_sfc(st_point(c(0, 0)), crs = 4326)
p2 &lt;- st_sfc(st_point(c(1, 0)), crs = 4326)
format(round(as.numeric(st_distance(p1, p2)), 2), nsmall = 2)   # s2 apagado
#&gt; [1] ''' + n(gr['lon_m_elipsoide'][0], 2) + '''

q1 &lt;- st_sfc(st_point(c(0, 59.9139)), crs = 4326)
q2 &lt;- st_sfc(st_point(c(1, 59.9139)), crs = 4326)
format(round(as.numeric(st_distance(q1, q2)), 2), nsmall = 2)
#&gt; [1] ''' + n(gr['lon_m_elipsoide'][8], 2) + '''''',
      '''print(f"{g.inv(0, 0, 1, 0)[2]:.2f}")
#&gt; ''' + n(gr['lon_m_elipsoide'][0], 2) + '''
print(f"{g.inv(0, 59.9139, 1, 59.9139)[2]:.2f}")
#&gt; ''' + n(gr['lon_m_elipsoide'][8], 2))}
      <p>Si los grados no son metros, la salida obvia es convertirlos: aplanar la Tierra sobre
      un plano y trabajar allí. Eso es proyectar, y tiene un precio que el módulo 3 no
      describe sino que mide.</p>
""" + CIERRE


# =====================================================================
# MÓDULO 3 · Proyectar es elegir qué destruir
# =====================================================================
def _fila_proy(i):
    return (f"            <tr><th scope=\"row\">{PT['nombre'][i]}</th>"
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
MOD3 = cabecera(
    3, "Proyectar es elegir qué destruir", "There is no perfect projection",
    "Medir la distorsión de área y de ángulo de seis proyecciones, y comprobar el teorema de Tissot."
) + f"""
      <p>Una superficie curva no se puede desplegar sobre un plano sin romperla. No es una
      limitación de las herramientas: es un teorema, y sus consecuencias son las que hacen que
      no exista «el mapa correcto». Toda proyección conserva algunas propiedades y destruye
      otras, y la pregunta profesional nunca es cuál es la buena sino <em>qué estoy dispuesto
      a perder para esto que estoy haciendo</em>.</p>

      <p>Las tres familias clásicas se nombran por lo que salvan. Una proyección
      <strong>conforme</strong> conserva los ángulos en cada punto —y por tanto las formas
      locales— a cambio de deformar las áreas. Una <strong>equivalente</strong> conserva las
      áreas y deforma las formas. Una <strong>equidistante</strong> conserva las distancias,
      pero solo desde un punto o a lo largo de unas líneas concretas. Ninguna conserva las
      tres cosas, y ninguna conserva las dos primeras a la vez.</p>

      <div class="definition">
        <h3>La indicatriz de Tissot</h3>
        <p>Nicolas Auguste Tissot propuso en 1859 una forma de <em>ver</em> la deformación:
        dibujar sobre el mapa un círculo infinitesimal del terreno y mirar en qué se convierte.
        Si sale un círculo, en ese punto no hay deformación angular. Si sale una elipse muy
        alargada, la hay mucha. Y si sale grande, es que el área se está inflando. Los dos
        semiejes de esa elipse, \\(a\\) y \\(b\\), lo dicen todo: la deformación angular máxima
        es \\(\\omega = 2\\arcsin\\frac{{a-b}}{{a+b}}\\) y la escala de área es el producto
        \\(s = a\\,b\\). <strong>Conforme</strong> equivale a \\(\\omega = 0\\);
        <strong>equivalente</strong>, a \\(s = 1\\).</p>
      </div>

      <p>En el mapa siguiente los círculos naranjas son indicatrices de verdad: cada uno es un
      círculo de {firma(ent(pr['radio_km']), ' km')} sobre el terreno, proyectado. Cambia de
      proyección con los botones y mira dos cosas a la vez: si las elipses siguen siendo
      redondas y si cambian de tamaño de un sitio a otro. La primera vista trata la longitud y
      la latitud como si fueran coordenadas planas, que es lo que hace cualquier programa al
      que no se le dice nada.</p>

{mapa_html('cap2-proyecciones', 'El mundo bajo seis proyecciones, con la distorsión medida', controles=True)}
      <p>Mercator mantiene todas las elipses redondas y las hincha hacia los polos; Mollweide
      y Equal Earth las mantienen del mismo tamaño y las aplastan; Robinson no hace ni una
      cosa ni la otra. Eso que se ve, medido sobre las {ent(pr['n_indicatrices'])}
      indicatrices de la rejilla y sobre los {ent(pr['n_paises'])} países de
      <code>spData::world</code>, es esta tabla.</p>

      <div class="tabla-caja">
        <table>
          <caption>Distorsión medida de las seis proyecciones. La razón de área es la del área
            proyectada de cada país frente a su área geodésica sobre el elipsoide.</caption>
          <thead><tr><th scope="col">Proyección</th><th scope="col">Familia</th>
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
      equivalente a la vez</strong>. No es una casualidad de la muestra. Una proyección
      conforme tiene \\(a = b\\) en todo punto, así que su escala de área es \\(a^2\\); para
      que además fuera equivalente haría falta \\(a^2 = 1\\), es decir escala 1 en todas
      partes, y eso es una isometría — que es justo lo que la curvatura prohíbe. El generador
      del capítulo <em>comprueba</em> esa incompatibilidad y se detiene si alguna vez saliera
      lo contrario.</p>

{tabs('Proyectar y medir la distorsión',
      '''# Mercator es conforme: su escala de AREA es el cuadrado de la lineal
k45 &lt;- ''' + n(pr['mercator']['escala'][2]) + '''
round(k45^2, 5)
#&gt; [1] ''' + n(pr['mercator']['escala'][2] ** 2) + '''

# y el capitulo la mide sobre la propia proyeccion:
round(''' + n(pr['mercator']['area'][2]) + ''', 5)
#&gt; [1] ''' + n(pr['mercator']['area'][2]),
      '''import numpy as np
# sec(45 grados) al cuadrado es 2 sobre la esfera
print(f"{1 / np.cos(np.radians(45)) ** 2:.5f}")
#&gt; 2.00000
# sobre el elipsoide, medido:
print(f"{''' + n(pr['mercator']['area'][2]) + ''':.5f}")
#&gt; ''' + n(pr['mercator']['area'][2]))}
      <p>Con la teoría medida, el paso siguiente es operativo: en el trabajo real no se elige
      «una proyección conforme» sino un <strong>código EPSG</strong>, y hay cuatro que este
      curso usa todo el rato. El módulo 4 los pone a prueba sobre los
      {ent(ep['n_municipios'])} municipios de Colombia.</p>
""" + CIERRE


# =====================================================================
# MÓDULO 4 · EPSG en la práctica
# =====================================================================
_f = {x["codigo"]: x for x in ep["filas"]}
_co, _ar = ep["continente"], ep["archipielago"]
_z3, _zm, _pt = ep["zona_3116"], ep["zonas_magna"], ep["pais_total"]
_rg = D["registro"]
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
MOD4 = cabecera(
    4, "EPSG en la práctica: 4326, 3857, 3116 y 9377", "Picking a CRS for Colombia",
    "Comparar EPSG:3116 y EPSG:9377 con una cifra y no con una costumbre, y fijar el sistema en que trabaja el curso."
) + f"""
      <p>El registro EPSG es un catálogo de sistemas de referencia, cada uno con un número. En
      el trabajo diario aparecen siempre los mismos cuatro, y conviene tener claro qué es cada
      uno antes de teclearlo. <strong>EPSG:4326</strong> no es una proyección: es el sistema
      geográfico WGS84, longitud y latitud en grados. <strong>EPSG:3857</strong> es el
      Web&nbsp;Mercator de las teselas de mapa web. Y para Colombia este capítulo compara dos
      proyectados: <strong>EPSG:3116</strong>, que el registro llama «{_z3['nombre']}», y
      <strong>EPSG:9377</strong>, «{ep['nacional_9377']['nombre']}».</p>

      <p>No son dos sistemas nacionales entre los que elegir, y conviene saberlo antes de
      compararlos. EPSG:3116 es <strong>una zona</strong>: la de Bogotá, una de las cinco
      —EPSG:{_zm['codigo'][0]} a EPSG:{_zm['codigo'][-1]}— en que el sistema anterior repartía
      el país, y su área de uso es una franja de {n(_z3['franja']['ancho_grados'], 2)}° de longitud, de
      {n(_z3['franja']['lon'][0], 2)} a {n(_z3['franja']['lon'][1], 2)}. Dentro de ella caen
      {firma(ent(_z3['municipios']['n_dentro']))} de los {ent(ep['n_municipios'])} municipios, contados por
      su centroide; los otros {ent(_z3['municipios']['n_fuera'])} quedan fuera de ella. EPSG:9377 es el
      origen único: su área de uso es Colombia entera, islas incluidas.
      Lo que sigue mide, entonces, qué pasa al usar la zona de Bogotá sobre todo el país, que
      es lo que hace quien la toma por «el CRS de Colombia».</p>

      <p>Los dos colombianos son transversas de Mercator, o sea conformes, y se diferencian en
      dos cosas: dónde ponen el meridiano central y qué factor de escala usan. 3116 lo pone en
      el observatorio y usa \\(k = 1\\); 9377 lo pone en el meridiano 73 y usa
      \\(k = 0{{.}}9992\\). Un \\(k\\) menor que uno encoge un poco el centro para que el exceso
      de los lados tarde más en aparecer: reparte el error de la transversa de Mercator sobre
      una franja más ancha. La cuestión es cuánto, y eso se mide.</p>

      <div class="insight-box">
        <h3>Dos propiedades que salen exactas, y sirven de control</h3>
        <p>Una transversa de Mercator es conforme, así que su escala de área es el cuadrado de
        la lineal, y esa alcanza su mínimo en el meridiano central, donde vale \\(k\\). Por
        tanto <strong>la razón de área mínima sobre todo el país tiene que ser exactamente
        \\(k^2\\)</strong>. Medida sobre los {ent(ep['n_municipios'])} municipios: 9377 da
        {firma(n(_f[9377]['razon_min'], 6))} y \\(k^2 = {n(_f[9377]['razon_min'], 6)}\\); 3116 da
        {firma(n(_f[3116]['razon_min'], 6))} y su \\(k\\) es 1. Cuadran a la sexta cifra. No es
        una comprobación decorativa: es la que descubrió que la referencia de área que este
        capítulo usaba al principio estaba mal.</p>
      </div>

      <p>El mapa siguiente muestra Colombia bajo tres sistemas, otra vez con sus indicatrices;
      el segundo colorea los departamentos por el error de área que comete 3116. Mira el
      contraste entre el centro del país y los extremos oriental y occidental.</p>

{mapa_html('cap2-proyecciones-co', 'Colombia bajo tres sistemas de referencia', controles=True)}
{mapa_html('cap2-error-3116', 'Exceso de área de EPSG:3116, por departamento')}
      <p>El patrón es el que la teoría anuncia: el error de una transversa de Mercator crece
      al alejarse de su meridiano central, y crece rápido. Repartiendo los municipios por su
      distancia al meridiano de 3116 se ve dónde cada sistema gana.</p>

      <div class="tabla-caja">
        <table>
          <caption>Error mediano de área, en %, por distancia del centroide municipal al
            meridiano central de EPSG:3116.</caption>
          <thead><tr><th scope="col">Distancia</th><th scope="col">Municipios</th>
            <th scope="col">EPSG:3116</th><th scope="col">EPSG:9377</th></tr></thead>
          <tbody>
{''.join(f'            <tr><th scope="row">{b}</th><td>{ent(k)}</td><td>{n(a)}</td><td>{n(c)}</td></tr>' + chr(10) for b, k, a, c in zip(ep['bandas']['banda'], ep['bandas']['n'], ep['bandas']['err_3116_pct'], ep['bandas']['err_9377_pct']))}          </tbody>
        </table>
      </div>

      <p>Cerca del meridiano 3116 es imbatible —vale cero por construcción— y el cruce está en
      la banda de {firma(ep['banda_cruce'])}: ahí su error ya es
      {firma(n(ep['factor_en_cruce'], 2), ' veces')} el de 9377, y en la última banda,
      {n(ep['factor_en_ultima'], 2)} veces. Conviene leer la tabla fila a fila y no por los
      extremos: el cruce no está donde acaba la tabla, sino una banda antes. Con eso podríamos cerrar el módulo
      recomendando 9377 y quedarnos tranquilos. <strong>El dato no deja.</strong></p>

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
      invertir la recomendación. El ejercicio 1 del módulo 12 hace ese recorrido entero.</p>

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

{tabs('Comparar sistemas sobre el mismo dato',
      '''mun &lt;- st_transform(carga_municipios(), 4326)
verdad &lt;- as.numeric(st_area(mun))            # s2 apagado: elipsoide
razon9377 &lt;- as.numeric(st_area(st_transform(mun, 9377))) / verdad
round(min(razon9377), 6)
#&gt; [1] ''' + n(_f[9377]['razon_min'], 6) + '''
round(0.9992^2, 6)
#&gt; [1] 0.998401''',
      '''import geopandas as gpd, numpy as np
mun = gpd.read_file("datos/procesado/colombia_adm2.gpkg").to_crs(4326)
verdad = np.array([abs(g.geometry_area_perimeter(x)[0]) for x in mun.geometry])
razon = mun.to_crs(9377).area.values / verdad
print(round(razon.min(), 6), round(0.9992 ** 2, 6))
#&gt; ''' + n(_f[9377]['razon_min'], 6) + ''' 0.998401''')}
      <p>Elegido el sistema, queda ponerlo. Y ahí está el error más frecuente de todos, el que
      aparece en cada revisión de código y en cada respuesta de un modelo de lenguaje: el
      módulo 5.</p>
""" + CIERRE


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
_ARIA_ETIQUETAR = (
    "Gráfico de barras agrupadas en dos categorías: cuántos vértices de la capa cambian de cifras y "
    "el mayor cambio en la cifra de una coordenada, en logaritmo decimal. Las barras de st_set_crs, que "
    "reetiqueta, van en marrón y valen cero en las dos; las de st_transform, que reproyecta, van en verde: "
    f"cambia las cifras de {ent(et['transform_n_movidas'])} vértices, y el mayor cambio, en logaritmo, comparte eje "
    "con ese conteo y apenas asoma. La lectura da los vértices de la capa, los que cambia cada operación y la «longitud» "
    f"de {ent(et['lon_absurda'])}° que sale de reetiquetar.")
MOD5 = cabecera(
    5, "Reproyectar no es reetiquetar", "st_transform vs st_set_crs",
    "Separar las dos operaciones que todo el mundo confunde, y medir qué hace cada una."
) + f"""
      <p>Hay dos operaciones distintas que se parecen mucho al escribirlas y no se parecen en
      nada al ejecutarlas. <code>st_transform()</code> <strong>reproyecta</strong>: recalcula
      todas las coordenadas para expresarlas en otro sistema.
      <code>st_set_crs()</code> <strong>reetiqueta</strong>: deja las coordenadas exactamente
      donde están y cambia la etiqueta que dice en qué sistema se supone que están. La primera
      cambia los números y conserva el sitio; la segunda conserva los números y cambia el
      sitio.</p>

      <p>El syllabus del curso señala esta confusión como el error número uno que cometen los
      modelos de lenguaje cuando se les pide código geoespacial, y la razón es fácil de ver:
      las dos líneas se leen igual de bien y solo una de ellas es la que hacía falta. Aquí se
      mide sobre las {ent(et['n_localidades'])} localidades de Bogotá, que vienen en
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
        consejo malo: <code>st_set_crs</code> es exactamente la herramienta correcta cuando el
        dato viene <em>sin</em> CRS declarado y sabes cuál es —y entonces no hay aviso, porque
        no hay nada que reemplazar—. Lo que no se puede es usarla para cambiar de sistema.</p>
      </div>

{tabs('Las dos operaciones, lado a lado',
      '''loc &lt;- st_read("datos/procesado/bogota_localidades.gpkg", quiet = TRUE)
bien &lt;- st_transform(loc, 4326)      # RECALCULA
mal  &lt;- st_set_crs(loc, 4326)        # solo cambia la etiqueta, y avisa:
# Warning: ''' + _html.escape(_av['set_crs_aviso']) + '''
max(abs(st_coordinates(mal)[, 1:2] - st_coordinates(loc)[, 1:2]))
#&gt; [1] 0

sprintf("%.1f", as.numeric(st_bbox(mal))[1])
#&gt; [1] ''' + n(et['bbox_mal'][0], 1) + '''''',
      '''loc = gpd.read_file("datos/procesado/bogota_localidades.gpkg")
mal = loc.set_crs(4326, allow_override=True)   # solo la etiqueta
print((mal.geometry == loc.geometry).all())
#&gt; True
print(round(mal.total_bounds[0], 1))
#&gt; ''' + n(et['bbox_mal'][0], 1))}
      <p>Puesto el sistema y puesto bien, llega el momento de medir de verdad. Y ahí aparece
      una discrepancia que no es un error de nadie: dos funciones que se llaman igual dan
      números distintos, y las dos tienen razón. Es el módulo 6.</p>
""" + CIERRE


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
_ARIA_MEDIR = (
    "Gráfico de barras: el área de Colombia, en km², medida de tres formas —sobre el elipsoide con "
    "lwgeom, en verde; sobre la esfera con s2, en naranja, y proyectada en EPSG:9377, en verde claro—. "
    f"El eje vertical no empieza en cero, así que una diferencia de {ent(_mc['dif_esfera_km2'])} km² sobre "
    f"{ent(_mc['area_elipsoide_km2'])} se ve grande. La lectura da cuánto infla la esfera, en km² y en "
    "tanto por ciento, cuántos de los municipios más pequeños caben sumados en esa diferencia y cuánto "
    "se aparta la proyectada.")
MOD6 = cabecera(
    6, "Medir sobre la Tierra", "s2, GEOS and the ellipsoid",
    "Saber sobre qué superficie mide cada función, y cuánto separa a unas de otras."
) + f"""
      <p>Cuando se le pide a <code>sf</code> el área de un polígono en longitud y latitud, la
      respuesta depende de un interruptor global que casi nadie toca:
      <code>sf_use_s2()</code>. Con él encendido —que es lo de fábrica— manda la biblioteca
      <strong>s2</strong> de Google, que hace geometría <em>sobre una esfera</em>. Con él
      apagado, el cálculo geodésico lo hace <strong>lwgeom</strong> <em>sobre el
      elipsoide</em>. Las dos son correctas; miden cosas distintas.</p>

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
      estaría publicando un número sin unidades. El simulador deja recorrer las tres medidas
      sobre el país y sobre los municipios.</p>

{sim('medir', 'La misma geometría, medida de tres formas',
     'Sobre los ' + ent(_mm['n']) + ' municipios; la referencia es el elipsoide '
     + _rg['e4326']['elipsoide'] + ', el de EPSG:4326.', mandos=False, aria=_ARIA_MEDIR)}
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
        entrar en un modelo— proyecta primero a un CRS métrico adecuado a la extensión del
        trabajo, y hazlo explícito en el código. Deja el cálculo geodésico sobre lon/lat para
        lo que de verdad es global, donde ninguna proyección plana sirve. Y si un resultado
        va a publicarse, di sobre qué superficie se midió: en este capítulo son
        {ent(_mc['dif_esfera_km2'])} km² de diferencia entre callarlo y decirlo.</p>
      </div>

{tabs('El interruptor que cambia el número',
      '''col &lt;- st_union(st_geometry(mun))
sf_use_s2(TRUE);  a_esf &lt;- as.numeric(st_area(col)) / 1e6
sf_use_s2(FALSE); a_eli &lt;- as.numeric(st_area(col)) / 1e6
round(a_esf - a_eli, 2)
#&gt; [1] ''' + str(round(md['colombia']['dif_esfera_km2'], 2)) + '''
round(a_eli / 1000, 3)
#&gt; [1] ''' + str(round(md['colombia']['area_elipsoide_km2'] / 1000, 3)),
      '''col = mun.geometry.union_all()
print(round(abs(g.geometry_area_perimeter(col)[0]) / 1e6, 2))
#&gt; ''' + n(md['colombia']['area_elipsoide_km2'], 2) + '''
# GeoPandas .area sobre lon/lat da GRADOS CUADRADOS, que no es un area
print(round(mun.to_crs(9377).area.sum() / 1e6, 2))
#&gt; ''' + n(md['colombia']['area_9377_km2'], 2))}
      <p>Hasta aquí el sistema de referencia. La segunda mitad del capítulo es el otro frente
      por el que un dato espacial se estropea sin avisar: cómo se guarda, cómo se lee y de
      dónde salieron las coordenadas. Antes de seguir, cuatro preguntas para comprobar que las
      trampas de esta primera mitad han quedado claras.</p>

{quiz_html('cap2-trampas', 'Cuatro trampas de CRS',
           'Las cuatro equivocaciones de la primera mitad del capítulo. Sin nota.')}

      <p>Si alguna se te ha resistido, el número del módulo que la contesta va en la
      retroalimentación. Y ahora sí, los formatos.</p>
""" + CIERRE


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
_ARIA_FORMATOS = (
    "Gráfico de barras: lo que pesa en KB el mismo dato guardado como Shapefile, en marrón; GeoPackage, "
    "en verde, y GeoJSON, en naranja, con el eje desde cero. Los botones cambian el dato: los "
    f"{ent(fo['n_rasgos'])} municipios de la muestra, o el país entero, donde el Shapefile se queda sin "
    "barra y van solo los otros dos. La lectura da, en la muestra, cuántos archivos forman el Shapefile, "
    "cuántos nombres de campo cambia sf al escribirlo y cuántas veces pesa el GeoJSON lo que él; en el país, los "
    "megabytes de los otros dos y su razón.")
MOD7 = cabecera(
    7, "Formatos vectoriales: shapefile, GeoPackage y GeoJSON", "Where the data lives",
    "Medir las limitaciones del shapefile en vez de citarlas, y saber cuándo importan."
) + f"""
      <p>El shapefile lleva desde 1998 siendo el formato de intercambio por defecto del mundo
      geoespacial, y sigue siéndolo aunque casi todas las listas de «sus limitaciones» se
      repiten de memoria sin comprobarlas. Este módulo las comprueba: se escribe una capa real
      —{ent(fo['n_rasgos'])} municipios con {ent(_sh['n_campos'])} campos, entre ellos fechas,
      lógicos y nombres largos— y se vuelve a leer, a ver qué llega.</p>

      <p>Lo primero que se nota es que un shapefile no es un archivo: son
      {firma(ent(_sh['n_archivos']))} ({', '.join('<code>' + a.split('.')[-1] + '</code>' for a in _sh['archivos'])}),
      y si uno se pierde por el camino la capa deja de abrirse o pierde su sistema de
      referencia. Entre ellos no hay <code>.cpg</code>, el archivo que dice en qué
      codificación están los textos: ni <code>sf</code> ni GDAL lo escriben si no se les pide
      (<code>layer_options = "ENCODING=UTF-8"</code>); GeoPandas sí lo escribe. Lo que el
      shapefile lleva siempre es un byte en la cabecera del <code>.dbf</code> que hace de
      página de códigos —aquí vale {ent(_cod['ldid'][0])}—, y <code>sf</code> escribe los
      textos en {_cod['texto_en']}, con un solo byte por vocal acentuada. Al releer, GDAL se
      guía por ese byte y las tildes llegan: los {ent(_sh['tildes_sobreviven'])} nombres de
      municipio vuelven iguales, {ent(_sh['n_con_tilde'])} de ellos con tilde. Si se le pide
      que no lo use, esos {ent(_cod['n_rotos_sin_ldid'])} llegan rotos. Ahí está el riesgo: en
      el programa que no mira ese byte. El <code>.cpg</code> existe para declarar la
      codificación sin dejarla a la interpretación de nadie.</p>

      <p>Lo segundo es lo que le pasa a los nombres de campo, que es peor de lo que la lista
      de memoria cuenta, y distinto según quién escriba el archivo.</p>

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
      quien escribe cuando el archivo sale de GeoPandas, hace otra cosa: corta en el décimo
      carácter, y solo los {ent(_sh['n_cambiados_gdal'])} largos, avisando de cada uno. Dos programas, dos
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
      {firma(n(_pa['razon'], 3))}.</p>

{sim('formatos', 'Los tres formatos, sobre el mismo dato',
     'Los megabytes del país son los ' + ent(ep['n_municipios']) + ' municipios sin simplificar.',
     aria=_ARIA_FORMATOS)}
      <p>La conclusión práctica no es «no uses shapefiles»: seguirás recibiéndolos. Es que en
      cuanto un dato entra en tu proyecto conviene pasarlo a GeoPackage y trabajar desde ahí,
      y que si tienes que <em>entregar</em> un shapefile, los nombres de campo se eligen antes
      de escribirlo y no después. Este curso guarda todo en GeoPackage por ese motivo.</p>

{tabs('El viaje de ida y vuelta',
      '''x &lt;- carga_municipios()[1:60, c("divipola", "municipio")]
x$desercion_escolar_2024 &lt;- 0
dir.create(carpeta &lt;- tempfile("shp"))
tmp &lt;- file.path(carpeta, "prueba.shp")
st_write(x, tmp, quiet = TRUE)        # sf abrevia los nombres, y avisa:
# Warning: ''' + _html.escape(_bq['aviso']) + '''
names(st_read(tmp, quiet = TRUE))[3]
#&gt; [1] "''' + _bq['tercero'] + '''"

length(list.files(carpeta, pattern = "^prueba[.]"))
#&gt; [1] ''' + str(_bq['n_archivos']),
      '''import tempfile, pathlib
carpeta = pathlib.Path(tempfile.mkdtemp())
x = mun.head(60)[["shapeID", "geometry"]].copy()
x["desercion_escolar_2024"] = 0.0
x.to_file(carpeta / "prueba.shp")        # GDAL trunca el nombre, y avisa
cols = list(gpd.read_file(carpeta / "prueba.shp").columns)
print(cols[1], "desercion_escolar_2024" in cols)
#&gt; ''' + _bq['tercero_gdal'] + ''' False
print((carpeta / "prueba.cpg").exists())  # GeoPandas sí escribe el .cpg
#&gt; True
x.to_file(carpeta / "prueba.gpkg", driver="GPKG")
print("desercion_escolar_2024" in gpd.read_file(carpeta / "prueba.gpkg").columns)
#&gt; True''')}
      <p>El formato es el envase. Lo que viene dentro —unas columnas de números que alguien
      decidió llamar <code>lon</code> y <code>lat</code>— tiene sus propias trampas, y la
      primera es de las que mandan un dato al otro lado del planeta sin decir nada.</p>
""" + CIERRE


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

      <p>El primero es el orden. Media informática geoespacial escribe las coordenadas como
      (longitud, latitud), que es el orden (x, y) del plano, y la otra media las escribe como
      (latitud, longitud), que es como se dicen en voz alta. Lo que es incorrecto es no saber
      cuál trae el archivo. Y el resultado de equivocarse es un objeto perfectamente válido,
      porque las cifras siguen siendo latitudes y longitudes posibles.</p>

      <div class="definition">
        <h3>No son solo dos costumbres: el registro tiene una, y no es la de sf</h3>
        <p>El registro EPSG define el sistema 4326 con <strong>la latitud primero</strong>:
        sus ejes son, por este orden, «{_ej['e4326_nombre'][0]}» y «{_ej['e4326_nombre'][1]}».
        <code>sf</code> no le hace caso: de fábrica trata toda coordenada geográfica como
        (longitud, latitud) —<code>st_axis_order()</code> devuelve
        <code>{str(_ej['sf_obedece_al_registro']).upper()}</code>—, y por eso
        <code>coords = c("lon", "lat")</code> funciona con <code>crs = 4326</code>. PROJ, y
        <code>pyproj</code> con él, sí obedecen al registro: un
        <code>Transformer.from_crs(4326, …)</code> espera (latitud, longitud) salvo que se le
        diga <code>always_xy=True</code>, que es lo que hace el bloque de Python del módulo 1.
        Y hay un código que nombra el mismo sistema con la longitud delante y sin ambigüedad:
        <strong>OGC:CRS84</strong>. Es el que declara el GeoJSON de límites municipales de
        este curso («{_ej['geojson_declara']}»), y el que quita la duda cuando un dato en
        longitud y latitud pasa de un programa a otro.</p>
      </div>

      <p>El mapa siguiente lo enseña con las {ent(cs['n'])} estaciones del IDEAM: los rombos
      son sus posiciones correctas y los puntos, las mismas estaciones con las dos columnas
      cambiadas de sitio.</p>

{mapa_html('cap2-invertidos', 'Las estaciones del IDEAM con la longitud y la latitud intercambiadas')}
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
      del propio territorio y no hay forma geométrica de distinguirla. El ejercicio 3 del
      módulo 12 construye la regla de detección y mide exactamente cuándo funciona y cuándo
      no.</p>

      <div class="warning-box">
        <h3>El segundo error, y este es muy de aquí: la coma decimal</h3>
        <p>Un CSV exportado desde una hoja de cálculo en configuración regional española trae
        las coordenadas con coma: <code>{cs['coma_decimal']['ejemplo_lon']}</code>.
        <code>read.csv</code> no falla — lee la columna como <strong>texto</strong>. Si después
        se convierte con <code>as.numeric</code>, las {ent(_cd['n_filas'])} coordenadas de la
        prueba se convierten en {firma(ent(_cd['n_na']))} <code>NA</code>, y esta vez R lo
        dice: {_AVISO_NUM}. Y <code>st_as_sf</code> se niega a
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

{tabs('De columnas a geometría',
      '''est &lt;- read.csv("precalculo/salidas/cap2_estaciones.csv")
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
est = pd.read_csv("precalculo/salidas/cap2_estaciones.csv")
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
""" + CIERRE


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
_PIE_DEGRADAR = (
    f"Cada punto es la media de {ent(_cv['n_replicas'])} realizaciones del ruido, y el de "
    f"{ent(_sg['sigma_m'])} m es la tasa global de la lectura. La línea discontinua es el requisito del "
    f"ejercicio 5: el {ent(_obj5)} %.")
_ARIA_DEGRADAR = (
    "Gráfico de línea con el área rellena, en naranja: el porcentaje de sedes que cambian de localidad, "
    "con el eje vertical desde cero, contra la desviación del ruido que se añade a su posición, σ = "
    f"{enumera(ent(s_) for s_ in _cv['sigma_m'])} m. Cada punto es la media de {ent(_cv['n_replicas'])} "
    f"realizaciones; sube de {n(_pc[0], 2)} % a {n(_pc[-1], 2)} %. Una línea gris discontinua marca el "
    f"{ent(_obj5)} % que exige el ejercicio 5. La lectura da la tasa global a {ent(_sg['sigma_m'])} m, que es "
    "el punto del medio, su error de Monte Carlo y la tasa de la mejor y la peor localidad.")
MOD9 = cabecera(
    9, "Error posicional, y quién lo paga", "Geocoding error is not uniform",
    "Medir qué rompe un error de posición pequeño, y comprobar que no lo rompe igual en todas partes."
) + f"""
      <p>Casi ningún dato espacial nace con coordenadas: nace con direcciones, y alguien las
      convierte. Ese alguien —un geocodificador— acierta con un error que casi nunca es cero
      y casi nunca se publica. La pregunta de este módulo no es cuánto se equivoca, que
      depende del proveedor, sino <strong>qué se rompe cuando se equivoca, y si se rompe igual
      para todos</strong>.</p>

      <p>Para medirlo hace falta un dato cuya posición se conozca bien, y luego estropearlo a
      propósito. Aquí son las {ent(po['n_sedes'])} sedes educativas de Bogotá, con las
      coordenadas precisas de la Secretaría de Educación, degradadas de dos formas: redondeando
      las coordenadas geográficas —que es lo que hacen muchas fuentes al publicarlas— y
      añadiendo ruido en metros, que es como se comporta de verdad un geocodificador.</p>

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
      un patrón puntual: es una retícula de redondeo, y cualquier función que mida agrupamiento
      mediría el redondeo.</p>

      <div class="insight-box">
        <h3>El ancla externa: esto no es un experimento de laboratorio</h3>
        <p>La Fase 0 de este curso descartó una fuente nacional del MEN por exactamente este
        motivo: publicaba las coordenadas con dos decimales, y sus
        {ent(_men['n_sedes'])} sedes de Bogotá colapsaban en {ent(_men['n_posiciones'])}
        posiciones — {firma(n(_men['sedes_por_posicion'], 4))} sedes por posición. Degradar
        nuestro dato bueno a dos decimales reproduce esa densidad casi exactamente. La
        simulación y la fuente real cuentan lo mismo.</p>
      </div>

      <p>El mapa deja ver el colapso: los puntos son las posiciones que quedan y los rombos,
      una muestra de las reales.</p>

{mapa_html('cap2-degradado', 'Las sedes de Bogotá con la coordenada redondeada a dos decimales')}
      <p>El redondeo es un caso extremo y fácil de detectar. El ruido en metros no se detecta:
      con {firma(ent(_ru[1]['sigma_m']), ' m')} de desviación —una precisión que cualquier
      geocodificador anunciaría como buena— el desplazamiento medio es de
      {n(_ru[1]['desplaz_med_m'], 1)}&nbsp;m y el mapa se ve idéntico. Y aun así cambian de
      localidad {firma(ent(_ru[1]['n_cambian']), ' sedes')}.</p>

{sim('degradar', 'Cuánto se rompe según cuánto se degrade', _PIE_DEGRADAR,
     mandos=False, aria=_ARIA_DEGRADAR)}
      <p>Hasta aquí el tamaño del daño. Falta el reparto, que es lo que de verdad convierte
      esto en un problema y no en una molestia. Promediando {firma(ent(_sg['n_replicas']), ' realizaciones')}
      del ruido de {_sg['sigma_m']}&nbsp;m —una sola daba correlaciones que bailaban entre 0.38
      y 0.72, así que no era una medida sino una anécdota— la tasa global de reasignación es
      {firma(n(_sg['tasa_global_pct']) + ' %')} con un error de Monte Carlo de
      {n(_sg['emc_global_pct'])} puntos.</p>

{mapa_html('cap2-sesgo', 'Sedes que cambian de localidad con 150 m de error posicional')}
      <p>Ese {n(_sg['tasa_global_pct'])} %&nbsp;global va de
      {firma(n(_sg['tasa_min_pct']) + ' %')} en {_sg['mejor']} a
      {firma(n(_sg['tasa_max_pct']) + ' %')} en {_sg['peor']}: un factor de
      {firma(n(_sg['razon_max_min'], 2))}. <strong>El mismo error posicional cuesta cincuenta
      veces más en unas localidades que en otras.</strong></p>

      <div class="definition">
        <h3>Y lo que lo explica es geometría, no otra cosa</h3>
        <p>La probabilidad de que un punto cruce el borde de su unidad escala con el perímetro
        por la desviación del error, repartido sobre el área. Medida contra el cociente
        perímetro/área, la tasa de reasignación por localidad correlaciona
        {firma(n(_sg['corr_pearson']))} (Pearson) y {firma(n(_sg['corr_spearman']))}
        (Spearman). Es decir: <strong>el sesgo es predecible antes de tener el dato</strong>,
        y lo predice la forma de las unidades. Por estrato socioeconómico, en cambio, no hay
        patrón monótono — y decirlo también es un resultado, porque es la lectura que un
        lector esperaría encontrar.</p>
      </div>

      <p>La consecuencia para el trabajo aplicado es incómoda y hay que decirla entera: un
      estudio que agregue por unidad geográfica un dato geocodificado tiene un error de
      medición que <em>no es aleatorio ni homogéneo</em>, y su geografía es la de las unidades
      pequeñas y de borde largo — que en casi todas las ciudades son las centrales y las
      densas. No es una razón para no hacer el estudio; es una razón para declarar la
      tolerancia posicional que exige, que es el ejercicio 5.</p>

{tabs('Degradar y medir',
      '''sedes &lt;- read.csv("precalculo/salidas/cap2_sedes.csv")
length(unique(paste(round(sedes$lon, 2), round(sedes$lat, 2))))
#&gt; [1] ''' + str(_r2['n_posiciones']) + '''

round(nrow(sedes) / ''' + str(_r2['n_posiciones']) + ''', 4)
#&gt; [1] ''' + n(po['sedes_por_posicion_2dec'], 4),
      '''sedes = pd.read_csv("precalculo/salidas/cap2_sedes.csv")
pos = set(zip(sedes.lon.round(2), sedes.lat.round(2)))
print(len(pos))
#&gt; ''' + str(_r2['n_posiciones']) + '''
print(round(len(sedes) / len(pos), 4))
#&gt; ''' + n(po['sedes_por_posicion_2dec'], 4))}
      <p>Un punto puede estar donde no debe. Un polígono puede estar directamente mal
      construido, y eso tiene su propia forma de pasar desapercibido: el módulo 10.</p>
""" + CIERRE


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
_ARIA_DE9IM = (
    "Dibujo de dos polígonos, sin ejes: un cuadrado fijo en verde y un segundo polígono en naranja que "
    f"los {len(_de['caso'])} botones —{enumera(_de['caso'])}— colocan fuera del primero, tocándolo por un "
    "lado, solapándolo, dentro de él o encima. La lectura da la relación, su matriz DE-9IM de nueve "
    "caracteres y el predicado de sf que la nombra.")
_ARIA_BUFFER = (
    "Gráfico de barras: el área real, en km² y medida sobre el elipsoide, de tres buffers pedidos sobre el "
    f"mismo punto de Bogotá —{ent(_R_NOM)} m en EPSG:9377, en verde; {ent(_R_NOM)} m "
    f"en EPSG:3857, Web Mercator, en naranja, y {n(_bl['dist'], 2)} en EPSG:4326 con s2 apagado, que son "
    f"grados, en marrón—, con el eje desde cero. Las dos primeras rondan π, {n(_b9['area_real_km2'], 2)} "
    f"y {n(_bf['m3857_area_real_km2'], 2)}, y la tercera llega a {n(_bl['sin_s2']['area_real_km2'], 2)}. La lectura "
    "da el radio real de cada buffer, medido del centro a sus vértices, y lo que mide ese mismo "
    f"{n(_bl['dist'], 2)} en EPSG:4326 con s2 encendido, donde son metros.")
MOD10 = cabecera(
    10, "Validación topológica y predicados espaciales", "st_is_valid and DE-9IM",
    "Detectar geometría inválida antes de que devuelva un número, y leer la matriz DE-9IM."
) + f"""
      <p>Un polígono es una lista de vértices, y no toda lista de vértices describe un
      polígono. Si los lados se cruzan entre sí o si un anillo interior se sale del exterior,
      la geometría es <em>inválida</em>: existe como dato y no tiene un interior bien
      definido. (Un vértice repetido dos veces seguidas, que a veces se cita como defecto, no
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

      <p>Validada la geometría, la pregunta siguiente es cómo se relacionan dos de ellas. El
      estándar de la OGC responde con una matriz de nueve celdas, la
      <strong>DE-9IM</strong>, que cruza el interior, la frontera y el exterior de cada
      geometría y anota la dimensión de cada intersección. Los predicados con nombre
      —<code>st_touches</code>, <code>st_overlaps</code>, <code>st_within</code>— son atajos
      para patrones concretos de esa matriz. El simulador recorre las cinco relaciones
      canónicas.</p>

{sim('de9im', 'Las cinco relaciones canónicas y su matriz DE-9IM',
     'Cada celda cruza interior (I), frontera (B) y exterior (E) de las dos geometrías.',
     aria=_ARIA_DE9IM)}
      <p>Leer la matriz directamente sirve para los casos que ningún predicado con nombre
      cubre, que en trabajo real aparecen más de lo que parece: «polígonos que se tocan por
      una línea y no solo por un punto», por ejemplo, es un patrón que se escribe a mano y no
      tiene función propia. La tabla siguiente es la referencia.</p>

      <div class="tabla-caja">
        <table>
          <caption>Las cinco relaciones canónicas entre dos polígonos, con su matriz DE-9IM
            y el predicado que las nombra.</caption>
          <thead><tr><th scope="col">Relación</th><th scope="col">DE-9IM</th>
            <th scope="col">Predicado</th></tr></thead>
          <tbody>
{''.join(f'            <tr><th scope="row">{c}</th><td><code>{m}</code></td><td><code>{p}()</code></td></tr>' + chr(10) for c, m, p in zip(_de['caso'], _de['matriz'], _de['predicado']))}          </tbody>
        </table>
      </div>

{sim('buffer', 'Un buffer sobre el mismo punto, pedido en tres sistemas',
     'Las tres áreas se miden igual: sobre el elipsoide, tras deshacer la proyección.', mandos=False, aria=_ARIA_BUFFER)}
      <p>Y una operación que junta todo lo del capítulo en una línea: el <em>buffer</em>. Un
      radio de mil metros pedido sobre EPSG:9377 es, en el plano, un polígono de
      {ent(_bf['pedido']['n_lados'])} lados de {n(_bf['m9377_area_km2'], 5)}&nbsp;km² —algo menos que
      \\(\\pi\\), porque es un polígono y no un círculo—, y sobre el terreno sus vértices quedan
      a {firma(n(_b9['radio_real_m'], 2), ' m')} del centro. El mismo radio pedido sobre
      EPSG:3857 da una figura cuyos vértices quedan, sobre el terreno, entre
      {firma(n(_b8['radio_rango_m'][0], 2), ' m')} y {n(_b8['radio_rango_m'][1], 2)}&nbsp;m:
      ni mil, ni un círculo. Web&nbsp;Mercator estira la escala a esta latitud y el buffer
      hereda el estiramiento.</p>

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
      '''lazo &lt;- st_sfc(st_polygon(list(rbind(c(0,0), c(2,2), c(2,0), c(0,2), c(0,0)))))
st_is_valid(lazo)
#&gt; [1] FALSE
as.numeric(st_area(lazo))
#&gt; [1] 0
sum(as.numeric(st_area(st_make_valid(lazo))))
#&gt; [1] 2

A &lt;- st_sfc(st_polygon(list(rbind(c(0,0), c(4,0), c(4,4), c(0,4), c(0,0)))))
B &lt;- st_sfc(st_polygon(list(rbind(c(2,2), c(6,2), c(6,6), c(2,6), c(2,2)))))
st_relate(A, B)[1]
#&gt; [1] "''' + _de['matriz'][2] + '''"''',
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
#&gt; ''' + _de['matriz'][2])}
      <p>Queda un último frente, y es el que aparece cuando el dato deja de caber en la
      memoria: cómo se organiza el espacio para poder buscar en él. El módulo 11 cierra el
      capítulo por ahí.</p>
""" + CIERRE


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
      <p>Este es el módulo de ciencia de datos del capítulo —el plan del curso permite uno por
      capítulo, y este es el suyo—. La pregunta es de ingeniería: cuando hay que cruzar
      millones de puntos con miles de polígonos, ¿cómo se hace sin comparar todo con todo?</p>

      <p>La respuesta clásica es el <strong>índice espacial</strong>. En vez de evaluar el
      predicado exacto para cada par, se guarda la caja envolvente de cada geometría en un
      árbol y se descartan de golpe todos los pares cuyas cajas ni se tocan. El predicado caro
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
      razón crece con el tamaño del problema: es la diferencia entre un cálculo instantáneo y
      uno que no termina. Por eso <code>st_join</code> es rápido sin que haya que pedírselo, y
      por eso conviene saber que lo es <em>por esto</em> — el día que el índice no se pueda
      construir, la operación cambia de categoría.</p>

      <p>La segunda idea es distinta y más moderna: en vez de indexar el espacio con un árbol,
      <strong>codificarlo con texto</strong>. El <em>geohash</em> parte el mundo en dos por la
      longitud, luego en dos por la latitud, y así alternando; cada bit divide, y los bits se
      agrupan de cinco en cinco en un alfabeto de {firma(str(_gh['base']))} caracteres. El
      resultado es que <strong>el prefijo es la celda</strong>: dos puntos con el mismo
      prefijo de seis caracteres están en la misma celda de unos
      {n(_n6['celda_ancho_km'], 2)}&nbsp;×&nbsp;{n(_n6['celda_alto_km'], 2)}&nbsp;km, y eso se
      puede consultar con un <code>LIKE</code> en cualquier base de datos, sin geometría.</p>

{sim('geohash', 'La celda de geohash, según cuántos caracteres',
     'Medido sobre las ' + ent(po['n_sedes']) + ' sedes de Bogotá.', mandos=False, aria=_ARIA_GEOHASH)}
      <p>El mapa siguiente pinta las celdas de longitud 5 sobre Bogotá, coloreadas por cuántas
      sedes cae en cada una. Fíjate en que son rectángulos alineados con los meridianos y
      paralelos, no unidades administrativas: el geohash no sabe nada de la ciudad.</p>

{mapa_html('cap2-geohash', 'Celdas de geohash de longitud 5 sobre las sedes de Bogotá')}
      <p>Y aquí está el precio, que es la razón de que exista H3 y otros esquemas
      alternativos. <strong>La proximidad en el texto no es la proximidad en el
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
      cercanos quedan partidos. Un sistema que use el prefijo del geohash como «están cerca»
      se equivoca en esa proporción, y se equivoca justo en los bordes, que es donde más
      duele. <strong>Es el MAUP otra vez</strong>, con otra ropa: una partición arbitraria del
      espacio impuesta sobre un fenómeno que no la respeta. El capítulo 3 lo desarrolla.</p>

      <p>Los esquemas jerárquicos hexagonales como el H3 de Uber existen para mitigar
      exactamente esto —un hexágono tiene todos sus vecinos a la misma distancia del centro,
      un rectángulo no—, pero no lo eliminan: mientras haya celdas habrá bordes, y mientras
      haya bordes habrá vecinos partidos.</p>

{tabs('Índices y geohash',
      '''cole &lt;- st_read("datos/procesado/bogota_colegios.gpkg", quiet = TRUE)
locs &lt;- st_read("datos/procesado/bogota_localidades.gpkg", quiet = TRUE)
nrow(cole) * nrow(locs)
#&gt; [1] ''' + str(_j['pares_fuerza_bruta']) + '''
sum(lengths(st_within(cole, locs)))
#&gt; [1] ''' + str(_j['aciertos_exactos']),
      '''cole = gpd.read_file("datos/procesado/bogota_colegios.gpkg")
locs = gpd.read_file("datos/procesado/bogota_localidades.gpkg")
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
def valor_paso(v):
    """El valor de un paso de solución, formateado SEGÚN SU TIPO.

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
        return ", ".join(valor_paso(x) for x in v)
    if isinstance(v, int):          # conteos: 2 209 sedes, 43 filas, 0 falsos positivos
        return ent(v)
    if isinstance(v, float):        # medidas: cinco decimales, como manda D10
        return n(v)
    return str(v)


def _codigo(texto):
    """El texto de un ejercicio con sus `trozos de código` marcados como código.

    El enunciado les quitaba las comillas invertidas y la lectura las dejaba a la vista: el mismo
    `st_buffer` salía como prosa en un sitio y entre acentos graves en el otro.
    """
    return re.sub(r"`([^`]+)`", lambda m: "<code>" + _html.escape(m.group(1)) + "</code>", texto)


def ejercicio(k, e):
    """Un ejercicio guiado, con su pista y su solución calculada.

    El marcado es el del capítulo 1 y no un `<details>`: el motor de la
    plantilla espera botones con `aria-expanded`/`aria-controls`, y un
    `<details>` deja esa comprobación de accesibilidad sin sujeto —el
    auditor de prosa lo cazó, informando «0 botones».
    """
    pasos = "\n".join(
        f"""            <tr><th scope="row">{p['paso']}</th><td>{
            valor_paso(p['valor'])}</td></tr>"""
        for p in e["pasos"])
    return f"""
        <div class="ejercicio-guiado">
          <p class="ejercicio-enunciado"><span class="ejercicio-numero">{k}.</span><strong>{e['titulo']}.</strong>
            {_codigo(e['enunciado'])}</p>
          <div class="ejercicio-acciones">
            <button type="button" class="ejercicio-boton" aria-expanded="false" aria-controls="cap2-e{k}-sol">
              <i class="fas fa-key" aria-hidden="true"></i> Solución <i class="fas fa-chevron-down" aria-hidden="true"></i>
            </button>
          </div>
          <div class="ejercicio-panel solucion" id="cap2-e{k}-sol" hidden>
            <table>
              <caption>Los pasos de la solución, calculados en R por <code>precalculo/genera_soluciones.R</code>.</caption>
              <thead><tr><th scope="col">Paso</th><th scope="col">Valor</th></tr></thead>
              <tbody>
{pasos}
              </tbody>
            </table>
            <p class="ejercicio-lectura">{_codigo(e['lectura'])}</p>
          </div>
        </div>
"""


MOD12 = cabecera(
    12, "Autoevaluación y ejercicios guiados", "Check yourself",
    "Comprobar lo aprendido y resolver cinco problemas completos con su solución calculada."
) + f"""
      <p>Ocho preguntas sobre lo que el capítulo ha medido. No hay ninguna que se conteste
      recordando una definición: todas piden decidir algo, que es para lo que sirve saber esto.
      Cada opción, acertada o no, viene con su explicación y con el módulo al que volver.</p>

{quiz_html('cap2-final', 'Autoevaluación del capítulo 2',
           'Ocho preguntas sobre los once módulos anteriores.')}

      <p>Y cinco ejercicios guiados. Los cinco parten de datos que ya tienes en el curso y los
      cinco tienen la solución calculada en R, paso a paso: la idea es que intentes cada uno
      antes de abrirla, porque el valor está en el camino y no en la cifra final. Son cinco y
      no cuatro porque este capítulo cubre dos semanas de clase.</p>

{''.join(ejercicio(k, S[f'e{k}']) for k in range(1, 6))}
      <p>Con esto cierra el capítulo 2. El capítulo 3 da el paso siguiente: ya sabes poner el
      dato en su sitio y medirlo bien, y ahora toca <em>dibujarlo</em> — y descubrir que el
      mismo dato bien puesto produce mapas que dicen cosas opuestas.</p>

      <div class="definition">
        <h3>De dónde sale cada cosa</h3>
        <p>Los límites municipales y departamentales vienen del Marco Geoestadístico Nacional
        del DANE; las sedes educativas de Bogotá, de la <strong>Secretaría de Educación del
        Distrito</strong>; las estaciones climáticas, del <strong>IDEAM</strong>; y la fuente
        nacional de sedes que el módulo 9 cita como caso descartado, del
        <strong>Ministerio de Educación Nacional</strong>. Los sistemas de referencia
        colombianos son los que fija el <strong>IGAC</strong>. La formulación de la indicatriz
        que este capítulo usa está en <strong>Snyder</strong> (1987), <em>Map Projections — A
        Working Manual</em>, pp. 20-24, y la matriz de relaciones es la del estándar
        <strong>OGC</strong> Simple Features.</p>
        <p style="margin-bottom:0;">Y la continuidad: el <a href="capitulo-1-datos-espaciales.html">capítulo 1</a>
        presentó los tres tipos de dato espacial y la primera ley de Tobler; el capítulo 3
        toma el relevo con la cartografía y el MAUP.</p>
      </div>
""" + CIERRE


MODULOS = MOD1 + MOD2 + MOD3 + MOD4 + MOD5 + MOD6 + MOD7 + MOD8 + MOD9 + MOD10 + MOD11 + MOD12

# =====================================================================
# courseData + los datos del precálculo
# =====================================================================
TITULOS = [
    ("La Tierra no es plana ni una esfera", "Qué es un SIG · geoide y datum"),
    ("Latitud y longitud no son cartesianas", "Cuánto mide un grado"),
    ("Proyectar es elegir qué destruir", "Tissot y las tres familias"),
    ("EPSG en la práctica", "4326, 3857, 3116 y 9377"),
    ("Reproyectar no es reetiquetar", "st_transform vs st_set_crs"),
    ("Medir sobre la Tierra", "s2, GEOS y el elipsoide"),
    ("Formatos vectoriales", "Shapefile, GeoPackage, GeoJSON"),
    ("De un CSV a un objeto sf", "La trampa del orden lon/lat"),
    ("Error posicional, y quién lo paga", "El sesgo de la geocodificación"),
    ("Validación topológica", "st_is_valid y DE-9IM"),
    ("Ingeniería de datos geoespaciales", "Índices, join y geohash"),
    ("Autoevaluación y ejercicios", "8 preguntas y 5 ejercicios"),
]
COURSE_DATA = (
    "    const courseData = {\n      modules: [\n"
    + "".join(f"        {{ id: {i + 1}, title: {json.dumps(t, ensure_ascii=False)}, "
              f"subtitle: {json.dumps(s, ensure_ascii=False)} }},\n"
              for i, (t, s) in enumerate(TITULOS))
    + "      ]\n    };\n\n"
    + "    // Todas las cifras del capítulo, tal como salieron del precálculo.\n"
    + "    // El JavaScript no lleva ninguna escrita: las saca de aquí.\n"
    + "    const DATOS_CAP2 = " + json.dumps(D, ensure_ascii=False) + ";\n"
    + "    const SOL_CAP2 = " + json.dumps(S, ensure_ascii=False) + ";\n"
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
    partes = [f"      fuente: {json.dumps(M[clave], ensure_ascii=False)}"]
    if paleta:
        partes.append(f"      paleta: '{paleta}'")
    if etiqueta:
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


# --- Módulo 3: el mundo, una descripción por proyección ----------------
_n_ind = len(_RM["lon"])
_r_km = ent(pr["radio_km"])
_i = _IV["Mercator"]
_mer = (_empates(_ind(_PMV, _i, "s"), False), _empates(_ind(_PMV, _i, "s"), True))
_D_MERC = (
    f"Con Mercator las {ent(_n_ind)} elipses salen redondas —la deformación angular no pasa de "
    f"{n(PT['omega_max_grados'][_i], 3)}°— y crecen con la latitud: en el ecuador un círculo de "
    f"{_r_km} km conserva su área ({n(PT['s_min'][_i], 2)}), y a {ent(max(_en(_RM, _mer[1], 'lat')))}° "
    f"de latitud, al norte y al sur, ocupa {n(PT['s_max'][_i], 2)} veces la suya. Por eso el mapa se "
    f"corta en los {ent(pr['lat_corte'])}°: hacia el polo el área crece sin límite.")
_i = _IV["Web Mercator (3857)"]
_web = _empates(_ind(_PMV, _i, "s"), True)
_D_WEB = (
    f"Con Web Mercator el mapa es, a la vista, el mismo que con Mercator: las elipses crecen igual "
    f"hacia los polos, hasta {n(PT['s_max'][_i], 2)} veces el área a {ent(max(_en(_RM, _web, 'lat')))}° "
    f"de latitud. La diferencia no se ve: ya no son círculos exactos —la deformación angular llega a "
    f"{n(PT['omega_max_grados'][_i], 2)}°—, porque 3857 aplica el Mercator de la esfera a "
    f"coordenadas del elipsoide.")


def _formas(i):
    """Dónde se deforma MENOS y MÁS una proyección: (índices del mínimo, del máximo) de ω."""
    om = _ind(_PMV, i, "omega")
    return _empates(om, False), _empates(om, True)


_i = _IV["Mollweide"]
_mol = _formas(_i)
_D_MOLL = (
    f"Con Mollweide todas las elipses ocupan casi la misma área —la escala va de "
    f"{n(PT['s_min'][_i], 3)} a {n(PT['s_max'][_i], 3)}—, pero no tienen la misma forma: donde menos "
    f"se deforman es a {ent(max(_en(_RM, _mol[0], 'lat')))}° de latitud cerca del meridiano central "
    f"({n(_RM['omega_min_grados'][_i], 1)}°), y hacia los bordes se aplastan y se inclinan, hasta "
    f"{n(PT['omega_max_grados'][_i], 1)}° en las esquinas del mapa, a "
    f"{ent(max(_en(_RM, _mol[1], 'lat')))}° de latitud y {ent(max(_en(_RM, _mol[1], 'lon')))}° de "
    f"longitud.")
_i = _IV["Equal Earth"]
_ee = _formas(_i)
_D_EE = (
    f"Con Equal Earth la escala de área vale {n(PT['s_med'][_i], 3)} en las {ent(_n_ind)} elipses: "
    f"el área se conserva exacta. La forma no: las elipses menos deformadas, a "
    f"{ent(max(_en(_RM, _ee[0], 'lat')))}° de latitud cerca del meridiano central, ya se tuercen "
    f"{n(_RM['omega_min_grados'][_i], 1)}°, y las de las esquinas, a "
    f"{ent(max(_en(_RM, _ee[1], 'lat')))}° de latitud y {ent(max(_en(_RM, _ee[1], 'lon')))}° de "
    f"longitud, {n(PT['omega_max_grados'][_i], 1)}°.")
_i = _IV["Robinson"]
_rob_s = (_empates(_ind(_PMV, _i, "s"), False), _empates(_ind(_PMV, _i, "s"), True))
_rob = _formas(_i)
_D_ROB = (
    f"Con Robinson no se conservan ni el área ni la forma, pero ninguna se rompe mucho: las elipses "
    f"del ecuador salen más pequeñas que las demás ({n(PT['s_min'][_i], 2)} del área) y las de "
    f"{ent(max(_en(_RM, _rob_s[1], 'lat')))}° de latitud, más grandes ({n(PT['s_max'][_i], 2)}), y "
    f"la deformación angular va de {n(_RM['omega_min_grados'][_i], 1)}°, a "
    f"{ent(max(_en(_RM, _rob[0], 'lat')))}° de latitud cerca del meridiano central, a "
    f"{n(PT['omega_max_grados'][_i], 1)}° en las esquinas.")
_i = _IV["Azimutal equidistante (Bogotá)"]
_az_s = (_empates(_ind(_PMV, _i, "s"), False), _empates(_ind(_PMV, _i, "s"), True))
_az = _formas(_i)
_dc = _RM["dist_centro_km"]
_D_AZ = (
    f"La azimutal equidistante está centrada en Bogotá. La elipse más cercana, a "
    f"{ent(_dc[_az_s[0][0]])} km, es casi un círculo de su mismo tamaño ({n(PT['s_min'][_i], 2)} del "
    f"área y {n(_RM['omega_min_grados'][_i], 1)}° de deformación angular); al alejarse crecen y se "
    f"estiran, y la más lejana, a {ent(_dc[_az_s[1][0]])} km —casi al otro lado de la Tierra—, ocupa "
    f"{n(PT['s_max'][_i], 2)} veces su área y se deforma {n(PT['omega_max_grados'][_i], 1)}°.")
DESC_MUNDO = [{"Mercator": _D_MERC, "Web Mercator (3857)": _D_WEB, "Mollweide": _D_MOLL,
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
DESC_DEGRADADO = (
    f"Los puntos forman una cuadrícula: filas y columnas separadas {n(_DG['paso_grados'], 2)}°, unos "
    f"{ent(_DG['paso_lat_m'])} m de norte a sur y {ent(_DG['paso_lon_m'])} m de oriente a occidente, "
    f"y las {ent(po['n_sedes'])} sedes quedan en {ent(_r2['n_posiciones'])} de sus cruces, hasta "
    f"{ent(_DG['max_sedes_posicion'])} en uno solo. Los rombos, {ent(po['n_muestra_mapa'])} posiciones "
    f"reales tomadas al azar, no tienen esa regularidad: se reparten como las sedes, cada una a menos "
    f"de {ent(_r2['desplaz_max_m'])} m de su punto.")
_SS = _VI["sesgo"]
_ses = list(zip(_SS["localidad"], _SS["pct"], _SS["n_sedes"]))
_oscuras, _claras = _ses[:3], _ses[::-1][:3]
_pocas = [(loc, k) for loc, _, k in _oscuras + _claras if k < _SS["umbral_cuadro"]]
DESC_SESGO = (
    "Los colores no se reparten parejo. El naranja más oscuro está en "
    + lista_y([f"{loc} ({n(p, 2)} %)" for loc, p, _ in _oscuras])
    + "; el más claro, en " + lista_y([f"{loc} ({n(p, 2)} %)" for loc, p, _ in _claras]) + "."
    + "".join(f" {loc} tiene solo {ent(k)} sedes, así que su color sale de pocas." for loc, k in _pocas))

# --- Módulo 11: las celdas de geohash ------------------------------------
_GH = _VI["geohash"]
_n5 = ig["geohash"]["niveles"][1]
_sin_loc = _GH["n_claras"] - sum(_GH["claras_n"])
DESC_GEOHASH = (
    f"Son {ent(_n5['n_celdas'])} rectángulos iguales, de unos {n(_n5['celda_ancho_km'], 1)} × "
    f"{n(_n5['celda_alto_km'], 1)} km, en filas y columnas alineadas con los meridianos y los "
    f"paralelos; solo se pintan las celdas que tienen alguna sede. Las más oscuras tienen "
    + lista_y([ent(c["n"]) for c in _GH["mayores"]]) + " sedes, y la localidad con más sedes en "
    + "cada una es, por orden, "
    + lista_y([f"{c['localidad']} ({ent(c['sedes_localidad'])} de {ent(c['n'])})" for c in _GH["mayores"]])
    + f". Las {ent(_GH['n_claras'])} más claras, de {ent(_GH['claras_min'])} o "
    f"{ent(_GH['claras_max'])} sedes, caen sobre todo en {_GH['claras_localidad'][0]} "
    f"({ent(_GH['claras_n'][0])}), y las demás en "
    + lista_y([f"{loc} ({ent(k)})" for loc, k in zip(_GH["claras_localidad"][1:], _GH["claras_n"][1:])])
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
    exige(set(_IV) == {"Mercator", "Web Mercator (3857)", "Mollweide", "Equal Earth", "Robinson",
                       "Azimutal equidistante (Bogotá)"} and len(_IV) == len(_PMV),
          "proyecciones: las vistas del mapa ya no son las seis que tienen texto")
    exige(len(lat_g) == len(_ind(_PMV, 0, "s")), "proyecciones: la rejilla no es la de las indicatrices")
    # Mercator: redondas, el ecuador conserva el área y el máximo está en las dos filas extremas.
    i = _IV["Mercator"]
    exige(PT["omega_max_grados"][i] < 1e-3 and _en(_RM, _mer[0], "lat") == [0]
          and _en(_RM, _mer[1], "lat") == lat_ext,
          "Mercator: «redondas, conservan el área en el ecuador y crecen hasta las filas extremas» ya no vale")
    i = _IV["Web Mercator (3857)"]
    exige(0.01 < PT["omega_max_grados"][i] < 1 and _en(_RM, _web, "lat") == lat_ext,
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
          and PT["s_min"][_IV["Robinson"]] < 1 < PT["s_max"][_IV["Robinson"]],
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
    exige(_may[0]["departamento"].startswith("Archipiélago"),
          "error de 3116: el texto dice «el …» delante del primero, que era el archipiélago")
    # Las invertidas.
    exige(_cm[0] < 0 < _cm[2] and _cm[3] < -60 and _dst["nombre"][_i_dst] == "la Antártida",
          "invertidas: «la Antártida, al sur del golfo de Guinea» ya no vale")
    exige(cs["n_en_colombia"] == 0 and _dst["n"][_i_dst] + cs["n_en_mar"] == cs["n"],
          "invertidas: o alguna cae en Colombia, o el reparto entre tierra y mar no suma")
    exige(_cb[2] < -60 and _cb[1] < 0 < _cb[3], "invertidas: la caja de los rombos ya no es la de Colombia")
    # El redondeo.
    exige(_DG["max_sedes_posicion"] >= 2 and _r2["n_posiciones"] == M["degradado"]["n"]
          and po["n_muestra_mapa"] == M["degradado"]["n2"] and round(_r2["desplaz_max_m"]) > _r2["desplaz_max_m"],
          "redondeo: la cuadrícula, la muestra o «a menos de N m» ya no cuadran con el mapa")
    # El sesgo: lo que se nombra es lo que pinta el mapa.
    _mapa = dict(zip(M["sesgo_localidades"].get("etiquetas", []), M["sesgo_localidades"]["valor"]))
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
          and _GH["claras_n"][0] * 2 > _GH["n_claras"],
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
              etiqueta="Cambia de proyección y compara las elipses: redondas = sin deformación angular; grandes = área inflada.",
              vista="vistaMundo2", descripcion=DESC_MUNDO)
    + geomapa("cap2-proyecciones-co", "proyecciones_colombia",
              etiqueta="Colombia bajo Web Mercator, la zona de Bogotá (3116) y el origen nacional (9377).",
              vista="vistaCo2", descripcion=DESC_COLOMBIA)
    + geomapa("cap2-error-3116", "error_3116", paleta="divergente",
              etiqueta="Exceso de área de EPSG:3116 frente al área geodésica, por departamento.",
              descripcion=DESC_ERROR,
              extra="""      tabla: function (d) {
        const filas = d.valor.map((v, i) => `<tr><th scope="row">${(d.etiquetas || [])[i] || (i + 1)}</th>`
          + `<td>${v.toFixed(5)}</td><td>${d.clase[i]}</td></tr>`).join('');
        return `<table><caption>${d.titulo}: valor y clase de cada unidad.</caption><thead><tr>`
          + `<th scope="col">Unidad</th><th scope="col">${d.leyenda}</th>`
          + `<th scope="col">Clase</th></tr></thead><tbody>${filas}</tbody></table>`;
      }""")
    + geomapa("cap2-invertidos", "invertidos",
              etiqueta="Rombos: las 361 estaciones donde están. Puntos: las mismas con lon y lat intercambiadas.",
              descripcion=DESC_INVERTIDOS)
    + geomapa("cap2-degradado", "degradado",
              etiqueta="El redondeo a dos decimales convierte un patrón puntual en una retícula.",
              descripcion=DESC_DEGRADADO)
    + geomapa("cap2-sesgo", "sesgo_localidades", paleta="naranja",
              etiqueta="Promedio sobre 200 realizaciones de un error posicional de 150 m.",
              descripcion=DESC_SESGO)
    + geomapa("cap2-geohash", "geohash", paleta="verde",
              etiqueta="Las celdas son rectángulos de la rejilla del geohash, no unidades administrativas.",
              descripcion=DESC_GEOHASH)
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
    const D2 = DATOS_CAP2;
    const n5 = (x, d) => Number(x).toFixed(d == null ? 5 : d);
    const miles = x => Math.round(Number(x)).toLocaleString('es-ES').replace(/\./g, '\u202f');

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

    // --- Módulo 1 · los dos radios de curvatura ----------------------
    SIMULADORES['radios'] = function (raiz) {
      const r = D2.elipsoide.radios;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'line',
        data: {
          labels: r.lat.map(v => n5(v, 2) + '\u00b0'),
          datasets: [
            { label: 'N (primer vertical), km', data: r.N.map(v => v / 1000),
              borderColor: '#1a7358', backgroundColor: 'rgba(26,115,88,.1)', tension: .3 },
            { label: 'M (meridiano), km', data: r.M.map(v => v / 1000),
              borderColor: '#FF6600', backgroundColor: 'rgba(255,102,0,.1)', tension: .3 }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false,
          scales: { y: { title: { display: true, text: 'radio de curvatura (km)' } },
                    x: { title: { display: true, text: 'latitud' } } } }
      });
      lectura(raiz, [
        ['N − M en el ecuador', n5((r.N[0] - r.M[0]) / 1000, 3) + ' km'],
        ['N / M en el ecuador', n5(r.razon_N_M[0])],
        ['N / M a 80\u00b0', n5(r.razon_N_M[r.razon_N_M.length - 1])]
      ]);
      return [g];
    };

    // --- Módulo 2 · cuánto mide un grado -----------------------------
    SIMULADORES['grados'] = function (raiz) {
      const g0 = D2.grados;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'line',
        data: {
          labels: g0.lat.map(v => n5(v, 2) + '\u00b0'),
          datasets: [
            { label: 'un grado de longitud (m)', data: g0.lon_m_elipsoide,
              borderColor: '#FF6600', backgroundColor: 'rgba(255,102,0,.1)', tension: .3 },
            { label: 'un grado de latitud (m)', data: g0.lat_m_elipsoide,
              borderColor: '#1a7358', backgroundColor: 'rgba(26,115,88,.1)', tension: .3 },
            { label: 'un grado de latitud SOBRE LA ESFERA (m)', data: g0.lat_m_esfera,
              borderColor: '#8a3d00', borderDash: [6, 4], tension: .3, pointRadius: 0 }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false,
          scales: { y: { beginAtZero: true, title: { display: true, text: 'metros' } },
                    x: { title: { display: true, text: 'latitud' } } } }
      });
      lectura(raiz, [
        ['longitud, ecuador', n5(g0.lon_m_elipsoide[0], 2) + ' m'],
        ['longitud, 80\u00b0', n5(g0.lon_m_elipsoide[g0.lon_m_elipsoide.length - 1], 2) + ' m'],
        ['Bogot\u00e1 / Oslo', n5(g0.bogota_vs_oslo, 4) + '\u00d7'],
        ['recorrido de la latitud', n5(g0.lat_elipsoide_recorrido_m, 2) + ' m']
      ]);
      return [g];
    };

    // --- Módulo 5 · reetiquetar contra reproyectar -------------------
    SIMULADORES['etiquetar'] = function (raiz) {
      const e = D2.etiquetar;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: ['vértices con otras cifras', 'mayor cambio en una cifra (log\u2081\u2080)'],
          datasets: [
            { label: 'st_set_crs (reetiquetar)',
              data: [0, 0], backgroundColor: '#8a3d00' },
            { label: 'st_transform (reproyectar)',
              data: [e.transform_n_movidas, Math.log10(Math.max(e.transform_max_delta, 1))],
              backgroundColor: '#1a7358' }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false,
          scales: { y: { beginAtZero: true } } }
      });
      lectura(raiz, [
        ['vértices de la capa', miles(e.n_vertices)],
        ['cambiados por set_crs', '0'],
        ['cambiados por transform', miles(e.transform_n_movidas)],
        ['«longitud» tras reetiquetar', miles(e.lon_absurda) + '\u00b0']
      ]);
      return [g];
    };

    // --- Módulo 6 · la misma geometría, tres medidas -----------------
    SIMULADORES['medir'] = function (raiz) {
      const m = D2.medir.colombia;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: ['elipsoide (lwgeom)', 'esfera (s2)', 'proyectada (9377)'],
          datasets: [{ label: 'área de Colombia (km\u00b2)',
            data: [m.area_elipsoide_km2, m.area_esfera_km2, m.area_9377_km2],
            backgroundColor: ['#1a7358', '#FF6600', '#7cc0aa'] }]
        },
        options: { responsive: true, maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: { y: { beginAtZero: false, title: { display: true, text: 'km\u00b2' } } } }
      });
      lectura(raiz, [
        ['la esfera infla', miles(m.dif_esfera_km2) + ' km\u00b2'],
        ['en porcentaje', n5(m.dif_esfera_pct) + ' %'],
        ['caben, sumados, los', miles(D2.medir.municipios.equivalente_a_municipios) + ' municipios más pequeños'],
        ['9377 se queda a', n5(Math.abs(m.dif_9377_pct)) + ' %']
      ]);
      return [g];
    };

    // --- Módulo 7 · los tres formatos --------------------------------
    SIMULADORES['formatos'] = function (raiz) {
      const f = D2.formatos;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      let modo = 'muestra';
      let g = null;
      function pinta() {
        if (g) { g.destroy(); }
        const datos = modo === 'muestra'
          ? [f.shapefile.bytes / 1024, f.gpkg.bytes / 1024, f.geojson.bytes / 1024]
          : [null, f.pais.gpkg_mb * 1024, f.pais.geojson_mb * 1024];
        g = new Chart(ctx, {
          type: 'bar',
          data: { labels: ['Shapefile', 'GeoPackage', 'GeoJSON'],
            datasets: [{ label: modo === 'muestra' ? 'KB (60 municipios)' : 'KB (país entero)',
              data: datos, backgroundColor: ['#8a3d00', '#1a7358', '#FF6600'] }] },
          options: { responsive: true, maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, title: { display: true, text: 'KB' } } } }
        });
        lectura(raiz, modo === 'muestra' ? [
          ['archivos del shapefile', String(f.shapefile.n_archivos)],
          ['nombres que cambia sf', f.shapefile.n_cambiados_sf + ' de ' + f.shapefile.n_campos],
          ['GeoJSON / Shapefile', n5(f.geojson.razon_sobre_shp, 3) + '\u00d7']
        ] : [
          ['GeoPackage', n5(f.pais.gpkg_mb, 1) + ' MB'],
          ['GeoJSON', n5(f.pais.geojson_mb, 1) + ' MB'],
          ['razón', n5(f.pais.razon, 3) + '\u00d7']
        ]);
      }
      botonera(raiz, [{ etiqueta: '60 municipios', valor: 'muestra' },
                      { etiqueta: 'el país entero', valor: 'pais' }],
               v => { modo = v; pinta(); });
      pinta();
      // Este simulador REHACE el gráfico al pulsar, así que no puede
      // devolver la instancia: devuelve un envoltorio que destruye la
      // que esté viva en ese momento. Sin él, `graficosActivos` guardaría
      // el primero y los siguientes se acumularían.
      return [{ destroy: () => { if (g) g.destroy(); } }];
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
    SIMULADORES['degradar'] = function (raiz) {
      const p = D2.posicional, cv = p.curva;
      const obj = SOL_CAP2.e5.solucion.objetivo_pct;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      // La curva es la de las réplicas (`curva`), no la realización única de `ruidos`, que es la que usa
      // la prosa: así el punto de 150 m y la tasa global de la lectura son la misma cifra.
      const g = new Chart(ctx, {
        type: 'line',
        data: {
          labels: cv.sigma_m.map(s => '\u03c3 = ' + s + ' m'),
          datasets: [{ label: '% de sedes que cambian de localidad (media de ' + cv.n_replicas + ' réplicas)',
            data: cv.pct_medio,
            borderColor: '#FF6600', backgroundColor: 'rgba(255,102,0,.15)',
            fill: true, tension: .25 },
            { label: 'requisito del ejercicio 5 (' + obj + ' %)', data: cv.sigma_m.map(() => obj),
              borderColor: '#8a8a8a', borderDash: [6, 4], pointRadius: 0, fill: false }]
        },
        options: { responsive: true, maintainAspectRatio: false,
          scales: { y: { beginAtZero: true, title: { display: true, text: '%' } } } }
      });
      lectura(raiz, [
        ['réplicas por punto', cv.n_replicas],
        ['tasa global a ' + p.sesgo.sigma_m + ' m', n5(p.sesgo.tasa_global_pct) + ' %'],
        ['error de Monte Carlo', '\u00b1 ' + n5(p.sesgo.emc_global_pct)],
        ['la mejor localidad', n5(p.sesgo.tasa_min_pct) + ' %'],
        ['la peor', n5(p.sesgo.tasa_max_pct) + ' %']
      ]);
      return [g];
    };

    // --- Módulo 10 · las cinco relaciones DE-9IM ---------------------
    SIMULADORES['de9im'] = function (raiz) {
      const t = D2.topologia.de9im;
      const canvas = raiz.querySelector('canvas');
      const ctx = canvas.getContext('2d');
      // Las figuras son las MISMAS que midió R; se declaran aquí porque
      // son geometría de demostración, no dato: el número que importa
      // —la matriz— sí viene del precálculo.
      const FIG = {
        disjuntos: [[6, 6], [8, 6], [8, 8], [6, 8]],
        tocan: [[4, 0], [6, 0], [6, 4], [4, 4]],
        solapan: [[2, 2], [6, 2], [6, 6], [2, 6]],
        contiene: [[1, 1], [3, 1], [3, 3], [1, 3]],
        iguales: [[0, 0], [4, 0], [4, 4], [0, 4]]
      };
      const A = [[0, 0], [4, 0], [4, 4], [0, 4]];
      let cual = t.caso[0];
      function pinta() {
        const dpr = window.devicePixelRatio || 1;
        const w = canvas.parentElement.clientWidth || 400;
        canvas.width = w * dpr; canvas.height = 260 * dpr;
        canvas.style.height = '260px';
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        const s = Math.min((canvas.width - 20 * dpr) / 9, (canvas.height - 20 * dpr) / 9);
        const ox = (canvas.width - 9 * s) / 2, oy = canvas.height - 10 * dpr;
        const px = v => ox + v * s, py = v => oy - v * s;
        const poli = (pts, relleno, borde) => {
          ctx.beginPath();
          pts.forEach((p, i) => i ? ctx.lineTo(px(p[0]), py(p[1])) : ctx.moveTo(px(p[0]), py(p[1])));
          ctx.closePath();
          ctx.fillStyle = relleno; ctx.fill();
          ctx.strokeStyle = borde; ctx.lineWidth = 2 * dpr; ctx.stroke();
        };
        poli(A, 'rgba(26,115,88,.35)', '#012820');
        poli(FIG[cual], 'rgba(255,102,0,.35)', '#8a3d00');
        const i = t.caso.indexOf(cual);
        lectura(raiz, [
          ['relación', cual],
          ['DE-9IM', t.matriz[i]],
          ['predicado', t.predicado[i] + '()']
        ]);
      }
      botonera(raiz, t.caso.map(c => ({ etiqueta: c, valor: c })),
               v => { cual = v; pinta(); });
      pinta();
      // Sin ResizeObserver a propósito: el motor no tiene dónde
      // registrarlo y un observador que sobrevive al cambio de módulo es
      // una fuga — T0.3 midió esa fuga y la dejó en cero, y no se
      // reintroduce por una comodidad.
      return [];
    };

    // --- Módulo 10 · el buffer según el CRS --------------------------
    SIMULADORES['buffer'] = function (raiz) {
      const b = D2.topologia.buffer;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: ['EPSG:9377, ' + miles(b.pedido.radio_nominal_m) + ' m',
                   'EPSG:3857, ' + miles(b.pedido.radio_nominal_m) + ' m',
                   'EPSG:4326 sin s2, ' + n5(b.lonlat.dist, 2) + '\u00b0'],
          datasets: [{ label: 'área real del buffer, sobre el elipsoide (km\u00b2)',
            data: [b.e9377.area_real_km2, b.m3857_area_real_km2, b.lonlat.sin_s2.area_real_km2],
            backgroundColor: ['#1a7358', '#FF6600', '#8a3d00'] }]
        },
        options: { responsive: true, maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: { y: { beginAtZero: true, title: { display: true, text: 'km\u00b2' } } } }
      });
      lectura(raiz, [
        ['9377, radio real', n5(b.e9377.radio_real_m, 2) + ' m'],
        ['3857, radio real', n5(b.e3857.radio_rango_m[0], 2) + ' a ' + n5(b.e3857.radio_rango_m[1], 2) + ' m'],
        ['4326 sin s2 (grados), radio real', n5(b.lonlat.sin_s2.radio_m.ns, 1) + ' a ' + n5(b.lonlat.sin_s2.radio_m.eo, 1) + ' m'],
        ['4326 con s2 (metros), área', n5(b.lonlat.con_s2.area_m2, 5) + ' m\u00b2']
      ]);
      return [g];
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
            { type: 'bar', label: 'lado de la celda (km)',
              data: gh.niveles.map(v => v.celda_ancho_km),
              backgroundColor: '#7cc0aa', yAxisID: 'y' },
            { type: 'line', label: '% con el vecino en otra celda',
              data: gh.niveles.map(v => fr[v.longitud]),
              borderColor: '#FF6600', yAxisID: 'y2', tension: .25 }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false,
          scales: {
            y: { type: 'logarithmic', title: { display: true, text: 'km (log)' } },
            y2: { position: 'right', beginAtZero: true, max: 100,
                  grid: { drawOnChartArea: false },
                  title: { display: true, text: '%' } } } }
      });
      lectura(raiz, [
        ['round-trip', gh.round_trip.n_dentro + ' de ' + gh.round_trip.n_puntos],
        ['vecino al lado más próximo', n5(gh.d_vecino_mediana_m, 1) + ' m'],
        ['con 6 caracteres', n5(fr[6]) + ' % partidos'],
        ['con 7', n5(fr[7]) + ' % partidos']
      ]);
      return [g];
    };
"""

# =====================================================================
# Las dos autoevaluaciones
# =====================================================================
QUIZ_JS = r"""
    // ----------------------------------------------------------------
    // Bloque de mitad de capítulo: cuatro trampas de CRS, después del
    // módulo 6. Es una desviación del molde del capítulo 1 (8 preguntas
    // en total) decidida por Javier el 2026-08-04: el capítulo cubre dos
    // semanas y sus errores son los que se cometen en la práctica.
    // Ninguna cifra está escrita: todas salen de DATOS_CAP2.
    // ----------------------------------------------------------------
    AUTOEVALUACIONES['cap2-trampas'] = [
      {
        tipo: 'opcion', modulo: 5,
        pregunta: 'Recibes un GeoPackage cuyas coordenadas son claramente metros, pero el archivo '
          + 'declara EPSG:4326. Sabes que en realidad está en EPSG:9377. ¿Qué haces?',
        pista: 'Pregúntate qué está mal: ¿las coordenadas, o la etiqueta?',
        opciones: [
          { texto: 'st_set_crs(x, 9377): la etiqueta está mal, las coordenadas están bien.', correcta: true,
            retro: 'Eso es. st_set_crs es la herramienta correcta justo aquí: cuando el dato está bien '
              + 'y lo que miente es el metadato. Si además lo quieres en grados, DESPUÉS st_transform.' },
          { texto: 'st_transform(x, 9377): hay que reproyectar a 9377.', correcta: false,
            retro: 'st_transform tomaría esos metros COMO SI fueran grados y los recalcularía desde ahí. '
              + 'El resultado sería un objeto en 9377 con la geometría destruida. Módulo 5.' },
          { texto: 'Nada: 4326 y 9377 describen el mismo elipsoide.', correcta: false,
            retro: 'Ni eso: 4326 usa el elipsoide ' + DATOS_CAP2.registro.e4326.elipsoide + ' (1/f = '
              + n5(DATOS_CAP2.registro.e4326.aplanamiento_inv, 9) + ') y 9377 el '
              + DATOS_CAP2.registro.e9377.elipsoide + ' (1/f = '
              + n5(DATOS_CAP2.registro.e9377.aplanamiento_inv, 9) + '): mismo semieje mayor y '
              + n5(DATOS_CAP2.registro.dif_b_wgs84_grs80_mm, 3) + ' mm de diferencia en el menor. '
              + 'Y lo que aquí importa es otra cosa: uno es geográfico y el otro proyectado, '
              + 'y las unidades son distintas. Módulos 1 y 4.' },
          { texto: 'st_transform(x, 4326) para dejarlo en grados de verdad.', correcta: false,
            retro: 'Mismo problema: partiría de una etiqueta falsa. Primero se corrige la etiqueta. Módulo 5.' }
        ],
        retroAcierto: 'La regla: st_set_crs arregla metadatos, st_transform mueve coordenadas.',
        retroFallo: 'Reetiquetar y reproyectar hacen cosas opuestas.'
      },
      {
        tipo: 'numerica', modulo: 4,
        pregunta: 'EPSG:9377 es una transversa de Mercator con factor de escala k = 0.9992. '
          + '¿Cuál es, exactamente, la razón de área MÍNIMA que puede dar sobre Colombia?',
        pista: 'Es conforme: la escala de área es el cuadrado de la lineal.',
        respuesta: DATOS_CAP2.epsg.filas[2].razon_min, tolerancia: 0.00005,
        unidad: '',
        retroAcierto: 'k² = ' + n5(DATOS_CAP2.epsg.filas[2].razon_min, 6) + '. Y el capítulo lo mide sobre los '
          + miles(DATOS_CAP2.epsg.n_municipios) + ' municipios: sale eso mismo hasta la sexta cifra, '
          + 'lo que confirma de paso que la referencia de área es la correcta.',
        retroFallo: 'En una proyección conforme a = b, así que s = a². En el meridiano central a = k. Módulo 4.'
      },
      {
        tipo: 'multiple', modulo: 6,
        pregunta: '¿Cuáles de estas afirmaciones sobre st_area() en sf son ciertas? '
          + '(Marca todas las que apliquen.)',
        pista: 'Piensa en qué superficie usa cada camino.',
        opciones: [
          { texto: 'Con sf_use_s2(TRUE) sobre lon/lat, mide sobre una esfera.', correcta: true,
            retro: 'Sí: s2 hace geometría esférica, y sobre Colombia eso infla el área un '
              + n5(DATOS_CAP2.medir.colombia.dif_esfera_pct) + ' %.' },
          { texto: 'Con sf_use_s2(FALSE) y lwgeom instalado, mide sobre el elipsoide.', correcta: true,
            retro: 'Correcto, y es la referencia que este capítulo usa para todas sus razones de área.' },
          { texto: 'Sobre un objeto proyectado a EPSG:9377 devuelve metros cuadrados planos.', correcta: true,
            retro: 'Sí. Y para Colombia se queda a ' + n5(Math.abs(DATOS_CAP2.medir.colombia.dif_9377_pct))
              + ' % del área elipsoidal.' },
          { texto: 'Los tres caminos dan el mismo número si el dato es correcto.', correcta: false,
            retro: 'No: sobre Colombia se separan en ' + Math.round(DATOS_CAP2.medir.colombia.dif_esfera_km2)
              + ' km². Que el dato sea correcto no hace que las superficies coincidan. Módulo 6.' }
        ],
        retroAcierto: 'Tres caminos, tres superficies, tres números. Hay que declarar cuál se usó.',
        retroFallo: 'El interruptor sf_use_s2() cambia la superficie sobre la que se mide.'
      },
      {
        tipo: 'opcion', modulo: 3,
        pregunta: 'Un colega propone una proyección nueva que, según él, conserva a la vez los ángulos '
          + 'y las áreas en todo el planeta. ¿Qué le contestas?',
        pista: 'Piensa en qué implica ser conforme para la escala de área.',
        opciones: [
          { texto: 'Que es imposible: conforme implica s = a², y s = 1 exigiría escala 1 en todo punto, '
              + 'o sea una isometría, que la curvatura prohíbe.', correcta: true,
            retro: 'Exacto. Es el teorema de Tissot, y el capítulo lo comprueba sobre las seis '
              + 'proyecciones: ninguna sale con las dos banderas.' },
          { texto: 'Que puede funcionar si se limita a una región pequeña.', correcta: false,
            retro: 'En una región pequeña el error se hace despreciable, pero no cero; y la afirmación '
              + 'era «en todo el planeta». Módulo 3.' },
          { texto: 'Que sí, es lo que hace Equal Earth.', correcta: false,
            retro: 'Equal Earth es equivalente (s = 1) pero su deformación angular llega a '
              + n5(DATOS_CAP2.proyecciones.tabla.omega_max_grados[3], 3) + '°. Módulo 3.' },
          { texto: 'Que sí, es lo que hace Mercator.', correcta: false,
            retro: 'Mercator es conforme, y por eso mismo su escala de área llega a '
              + n5(DATOS_CAP2.proyecciones.tabla.s_max[0], 3) + ' en la rejilla. Módulo 3.' }
        ],
        retroAcierto: 'No es una limitación tecnológica: ninguna proyección, tampoco una por inventar, puede tener las dos.',
        retroFallo: 'Conforme y equivalente son incompatibles.'
      }
    ];

    // ----------------------------------------------------------------
    // El quiz de ocho del módulo 12.
    // ----------------------------------------------------------------
    AUTOEVALUACIONES['cap2-final'] = [
      {
        tipo: 'opcion', modulo: 1,
        pregunta: 'Una tabla de coordenadas geográficas tomadas en el datum Bogotá 1975 se carga como si '
          + 'fueran WGS84 y se superpone a una capa de GPS actual. ¿Qué se ve?',
        pista: 'Piensa en el datum, no en la proyección.',
        opciones: [
          { texto: 'Un desplazamiento sistemático de unos cientos de metros.', correcta: true,
            retro: 'Sí: el datum Bogotá 1975 desplaza en promedio '
              + n5(DATOS_CAP2.elipsoide.datum.desp_medio_m, 2) + ' m respecto de WGS84.' },
          { texto: 'Nada raro: las coordenadas geográficas son universales.', correcta: false,
            retro: 'Una latitud y una longitud no significan nada sin decir sobre qué datum. Módulo 1.' },
          { texto: 'Un error que crece hacia los bordes del mapa.', correcta: false,
            retro: 'Eso describiría un error de proyección. El de datum es aproximadamente constante. Módulo 1.' },
          { texto: 'Un mensaje de error al cargar la capa.', correcta: false,
            retro: 'Ninguna de las dos capas es inválida: las dos son coordenadas legítimas. Módulo 1.' }
        ],
        retroAcierto: 'Y no hay aviso: por eso hay que mirar el datum antes de superponer nada.'
      },
      {
        tipo: 'opcion', modulo: 2,
        pregunta: 'Calculas la matriz de distancias entre unas estaciones con la fórmula euclídea sobre '
          + 'las columnas de longitud y latitud. La correlación con las distancias geodésicas es '
          + n5(DATOS_CAP2.grados.euclidea.corr) + '. ¿Puedes usarla?',
        pista: '¿Para qué la vas a usar? Esa es la pregunta.',
        opciones: [
          { texto: 'Depende: aguanta para el vecino más próximo, y falla si hay un umbral de por medio.', correcta: true,
            retro: 'Exacto, y el ejercicio 4 lo mide: el vecino más próximo no cambia para ninguna '
              + 'estación, y un umbral de vecindad a ' + SOL_CAP2.e4.solucion.umbrales[3].umbral_km
              + ' km discrepa en ' + SOL_CAP2.e4.solucion.umbrales[3].discrepan + ' pares.' },
          { texto: 'Sí, sin más: una correlación tan alta la valida para cualquier uso.', correcta: false,
            retro: 'Una medida puede ser buenísima en promedio y romper la decisión concreta que tomas '
              + 'con ella. Módulo 2.' },
          { texto: 'No, nunca: los grados no son metros.', correcta: false,
            retro: 'Cierto que no son metros, pero eso no la inutiliza para todo. La respuesta honesta '
              + 'es «depende de para qué». Módulo 2.' },
          { texto: 'Sí, porque Colombia está cerca del ecuador.', correcta: false,
            retro: 'Ayuda, pero no es la razón: el problema no es el tamaño del error sino si tu uso '
              + 'es sensible a él. Módulo 2.' }
        ],
        retroAcierto: 'Buscar el vecino más próximo y cortar por un umbral son preguntas distintas, y solo una sobrevive.',
        retroFallo: 'El ejercicio 4 del módulo 12 mide cuándo falla: el vecino más próximo aguanta; el umbral de vecindad, no.'
      },
      {
        tipo: 'grafico', modulo: 3,
        pregunta: 'En el gráfico, cada proyección aparece con su deformación angular máxima y su escala '
          + 'de área. ¿Cuál es la única lectura que el gráfico NO permite hacer?',
        datos: 'proyecciones',
        pista: 'Fíjate en si alguna barra está pegada a cero en las dos cosas.',
        opciones: [
          { texto: 'Que existe una proyección con ω = 0 y s = 1 a la vez.', correcta: true,
            retro: 'No existe, y el gráfico lo enseña. Es el teorema de Tissot.' },
          { texto: 'Que Mercator conserva los ángulos.', correcta: false,
            retro: 'Eso sí se lee: su ω máxima es '
              + n5(DATOS_CAP2.proyecciones.tabla.omega_max_grados[0], 5) + '°.' },
          { texto: 'Que Equal Earth conserva las áreas.', correcta: false,
            retro: 'También se lee: su escala de área es 1.000 en toda la rejilla.' },
          { texto: 'Que Robinson no conserva ninguna de las dos.', correcta: false,
            retro: 'Se lee igualmente: es la fila de compromiso.' }
        ],
        retroAcierto: 'No es una casualidad de estas seis: ninguna proyección puede tener las dos.',
        retroFallo: 'Módulo 3.'
      },
      {
        tipo: 'numerica', modulo: 9,
        pregunta: 'Redondeando a dos decimales las coordenadas geográficas de las '
          + DATOS_CAP2.posicional.n_sedes + ' sedes de Bogotá, ¿cuántas posiciones distintas quedan?',
        pista: 'Dos decimales son algo más de un kilómetro de resolución.',
        respuesta: DATOS_CAP2.posicional.redondeos[2].n_posiciones, tolerancia: 0,
        unidad: 'posiciones',
        retroAcierto: 'Y eso es ' + n5(DATOS_CAP2.posicional.sedes_por_posicion_2dec, 4)
          + ' sedes por posición: la fuente del MEN que el curso descartó tenía una densidad casi igual, '
          + n5(DATOS_CAP2.posicional.men_descartada.sedes_por_posicion, 4) + '.',
        retroFallo: 'Módulo 9: el redondeo convierte un patrón puntual en una retícula.'
      },
      {
        tipo: 'opcion', modulo: 9,
        pregunta: 'Con 150 m de error posicional, la tasa de sedes que cambian de localidad va del '
          + n5(DATOS_CAP2.posicional.sesgo.tasa_min_pct) + ' % al '
          + n5(DATOS_CAP2.posicional.sesgo.tasa_max_pct) + ' % según la localidad. ¿Qué lo explica mejor?',
        pista: 'El capítulo mide una correlación concreta.',
        opciones: [
          { texto: 'La geometría de la unidad: perímetro dividido por área.', correcta: true,
            retro: 'Sí, con correlación de ' + n5(DATOS_CAP2.posicional.sesgo.corr_pearson)
              + '. El sesgo es predecible ANTES de tener el dato.' },
          { texto: 'El estrato socioeconómico de las sedes.', correcta: false,
            retro: 'Es la lectura que uno espera, y el dato no la sostiene: por estrato no hay patrón '
              + 'monótono. Módulo 9.' },
          { texto: 'El número de sedes de cada localidad.', correcta: false,
            retro: 'Cuenta para la precisión de la estimación, no para la tasa. Módulo 9.' },
          { texto: 'Nada en particular: es ruido de la simulación.', correcta: false,
            retro: 'Se midió con ' + DATOS_CAP2.posicional.sesgo.n_replicas + ' réplicas y el error de '
              + 'Monte Carlo es de ' + n5(DATOS_CAP2.posicional.sesgo.emc_global_pct) + ' puntos. Módulo 9.' }
        ],
        retroAcierto: 'Unidades pequeñas y de borde largo pagan más: en casi toda ciudad, las centrales.'
      },
      {
        tipo: 'multiple', modulo: 7,
        pregunta: '¿Qué se pierde al guardar una capa como shapefile con st_write de sf? '
          + '(Marca todas las que apliquen.)',
        pista: 'El capítulo lo midió escribiendo y releyendo una capa real.',
        opciones: [
          { texto: 'Los nombres de campo de más de 10 caracteres.', correcta: true,
            retro: 'Y sf no los trunca: st_write abrevia todos los nombres de la capa quitando vocales ('
              + DATOS_CAP2.formatos.shapefile.n_cambiados_sf + ' de '
              + DATOS_CAP2.formatos.shapefile.n_campos + ' en la prueba), y avisa. '
              + 'GDAL, desde GeoPandas, los corta en el décimo carácter.' },
          { texto: 'El tipo lógico de una columna.', correcta: true,
            retro: 'Sí, medido: la columna lógica vuelve como ' + DATOS_CAP2.formatos.shapefile.tipo_logico_despues
              + '. La fecha, en cambio, sobrevive.' },
          { texto: 'La condición de archivo único.', correcta: true,
            retro: 'Son ' + DATOS_CAP2.formatos.shapefile.n_archivos + ' archivos, y perder uno rompe la capa.' },
          { texto: 'La geometría, que se simplifica al escribir.', correcta: false,
            retro: 'Eso no: el shapefile guarda los vértices tal cual. Lo que pierde son metadatos '
              + 'y tipos. Módulo 7.' }
        ],
        retroAcierto: 'Por eso este curso guarda todo en GeoPackage.'
      },
      {
        tipo: 'opcion', modulo: 11,
        pregunta: 'Un sistema decide que dos registros «están cerca» si comparten los 6 primeros '
          + 'caracteres de su geohash. ¿Cuál es el problema?',
        pista: 'Piensa en dos puntos separados por un corte de la rejilla.',
        opciones: [
          { texto: 'Que el ' + n5(DATOS_CAP2.ingenieria.geohash.frontera[2].pct_distinto)
              + ' % de las sedes tiene a su vecino más próximo en otra celda.', correcta: true,
            retro: 'Exacto. La proximidad en el texto no es la proximidad en el espacio, y falla '
              + 'justo en los bordes. Es el MAUP con otra ropa.' },
          { texto: 'Que el geohash no es determinista.', correcta: false,
            retro: 'Lo es completamente: mismo punto, mismo código siempre. Módulo 11.' },
          { texto: 'Que las celdas son demasiado grandes para una ciudad.', correcta: false,
            retro: 'Con 6 caracteres miden unos '
              + n5(DATOS_CAP2.ingenieria.geohash.niveles[2].celda_ancho_km, 2) + ' km de lado, '
              + 'que es razonable. El problema son los bordes, no el tamaño. Módulo 11.' },
          { texto: 'Que hay que reconstruirlo si el dato cambia de CRS.', correcta: false,
            retro: 'El geohash se define sobre lon/lat, así que eso no es lo que falla. Módulo 11.' }
        ],
        retroAcierto: 'Y afinar la rejilla lo empeora: con 7 caracteres sube al '
          + n5(DATOS_CAP2.ingenieria.geohash.frontera[3].pct_distinto) + ' %.'
      },
      {
        tipo: 'opcion', modulo: 10,
        pregunta: 'Sumas las áreas de una capa de polígonos que te acaban de enviar y el total sale '
          + 'menor de lo que esperabas. ¿Qué compruebas primero?',
        pista: 'Una geometría rota puede devolver un número sin quejarse.',
        opciones: [
          { texto: 'st_is_valid(): una geometría inválida puede dar un área equivocada sin error.', correcta: true,
            retro: 'Eso es. En el plano, el lazo simétrico del módulo devuelve '
              + n5(DATOS_CAP2.topologia.lazo.area_antes, 2) + ' y el asimétrico '
              + n5(DATOS_CAP2.topologia.lazo_asimetrico.area, 2) + ' donde había '
              + n5(DATOS_CAP2.topologia.lazo_asimetrico.area_reparada, 2) + '. Es el modo de fallo dominante '
              + 'del curso: la operación que devuelve un valor plausible en vez de fallar.' },
          { texto: 'El CRS, porque seguro está en grados.', correcta: false,
            retro: 'Es una buena segunda comprobación, pero no explica un total «un poco menor»: con el CRS '
              + 'bien declarado, st_area de sf devuelve metros cuadrados aunque la capa esté en longitud y '
              + 'latitud. Módulo 6.' },
          { texto: 'Que no falten filas en la tabla de atributos.', correcta: false,
            retro: 'Se vería en el conteo. El área equivocada de una geometría inválida no se ve en '
              + 'ningún sitio. Módulo 10.' },
          { texto: 'La versión de GEOS.', correcta: false,
            retro: 'Muy raramente es eso. Primero lo barato y frecuente: validar. Módulo 10.' }
        ],
        retroAcierto: 'Validar es lo primero que se hace con una capa de fuera, no lo último.'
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
    doc = baraja_documento(doc, "cap2")

    doc = aplica_boton(doc, PUBLICADO, RAIZ, "franja")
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
    if ejercicios != 5:
        problemas.append(f"hay {ejercicios} ejercicios guiados y tienen que ser 5")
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
