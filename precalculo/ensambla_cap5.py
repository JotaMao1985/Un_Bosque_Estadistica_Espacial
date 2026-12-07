#!/usr/bin/env python3
"""
ensambla_cap5.py — construye el capítulo 5 del material (T3.5)

Material de Estadística Espacial 2026-II (20929).
«Intensidad por núcleos y modelamiento de procesos puntuales» · semanas 8-10

MISMO REPARTO QUE LOS CAPÍTULOS 1 A 4 (el capítulo 1 es el molde):
  · La **prosa** vive en f-strings y se interpola desde el JSON. Es lo que
    audita `audita_texto_cap5.py`, y `sin_aritmetica.py` vigila que
    ninguna de esas cifras se CALCULE aquí en vez de venir de R.
  · El **JavaScript** no se interpola: recibe el JSON entero como
    `DATOS_CAP5` y saca de ahí sus cifras.
  · Los **mapas** se registran con su JSON literal, salvo la familia del
    deslizador, que es una función — y ahí está la trampa de abajo.

LA DESVIACIÓN DEL MOLDE, DECLARADA (decisión 1 de Javier, 2026-08-28):
**12 preguntas y 5 ejercicios**, como el capítulo 4 y por el mismo motivo:
cubre más de una semana de clase. Aquí, tres.

LO QUE ESTE CAPÍTULO ESTRENA, y va declarado:

  · **Es el primero que publica SUPERFICIES.** Diez rásteres, 606 KB en la
    forma que `geo_rejilla()` escribe. Viajan EMPAQUETADOS —máscara en
    tiradas y valores en diferencias por fila, `rejilla_comprime.py`— y
    bajan a 297 KB, el 49 %. La plantilla estrena su decodificador, y la
    ida y vuelta se comprueba AQUÍ, en Python, antes de escribir nada.
  · **El deslizador busca su superficie POR SU SIGMA, nunca por su
    posición.** El capítulo 1 pagó esta lección dos veces (T1.2 y T1.3) y
    la dejó escrita en su propio código: `campoDePhi()` y
    `realizacionDeId()` existen porque emparejar dos listas por índice las
    descuadró en silencio. Y el capítulo 5 casi la paga una tercera: el
    mismo sigma salía con 8 dígitos en `cap5_mapas.json` y con 10 en
    `cap5_datos.json`, así que la clave no coincidía consigo misma. Se
    arregló redondeando sigma EN EL ORIGEN; aquí se comprueba que las dos
    listas siguen casando antes de escribir el documento.
  · **Abre el módulo que pide la URL.** `…html#modulo-N` abre el módulo N,
    que es lo que prometen los enlaces «Leer en el material» de las
    diapositivas de clase; la plantilla arranca siempre en el 1. Se cablea
    aquí y no en la plantilla, que es de los seis capítulos (ver «El arranque
    de la página», más abajo).

Y LA REGLA DEL RITMO (§9.1 del plan): ningún módulo abre pidiendo trabajo
· todo componente interactivo va con dos párrafos, el que lo motiva y el
que lo cierra · el encabezado del módulo es un contrato.

Uso:  python3 precalculo/ensambla_cap5.py
      (desde la carpeta `Estadistica espacial/`)
"""
from __future__ import annotations

import html as _html
import json
import os
import pathlib
import sys
from baraja_opciones import baraja_documento

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rejilla_comprime import ida_y_vuelta
from construye_nucleo3d import THREE_URL, THREE_SRI, leer_motor

RAIZ = pathlib.Path(__file__).resolve().parent.parent
from pon_boton_indice import aplica as aplica_boton
PLANTILLA = RAIZ / "plantilla" / "plantilla-capitulo.html"
SALIDAS = RAIZ / "precalculo" / "salidas"
PUBLICADO = RAIZ / "Htmls_Espacial" / "capitulo-5-intensidad-nucleos.html"
# `CAP5_DESTINO` manda la salida a otra parte, como `CAP1_DESTINO` en el
# capítulo 1: el ensamblador escribe el HTML ANTES de correr sus guardas, y
# `prueba_ensambla_cap5.py` lo ejecuta con guardas rotas a propósito. Sin
# esto, cada mutante dejaría lo publicado construido con el defecto. El
# botón al índice se calcula siempre para la ruta publicada.
DESTINO = pathlib.Path(os.environ.get("CAP5_DESTINO") or PUBLICADO)

D = json.loads((SALIDAS / "cap5_datos.json").read_text(encoding="utf-8"))
M = json.loads((SALIDAS / "cap5_mapas.json").read_text(encoding="utf-8"))
S = json.loads((SALIDAS / "cap5_soluciones.json").read_text(encoding="utf-8"))
# El simulacro del módulo 13: una variante del Quiz 2 SIN CLAVE, generada por
# `Quiz Cap4-Cap5 (20929)/exporta_quiz.py`, que vive fuera de este repositorio porque el banco
# lleva las respuestas. Aquí solo llegan enunciados, opciones, filas, respuestas e ítems (las respuestas y
# los ítems, barajados: ninguno en la posición de su fila o en su puesto).
SIM = json.loads((SALIDAS / "cap5_simulacro.json").read_text(encoding="utf-8"))
# El reloj del simulacro y el del quiz ya no son el mismo: desde el 2026-09-25 la pregunta 2 del quiz tiene dos
# formas (coincidencia o lectura de Ĝ y F̂), el simulacro trae las dos —la lectura, al final— y el exportador le
# suma al reloj los minutos de una pregunta. Los tres números los fija el exportador del quiz.
MINUTOS_SIM = SIM["minutos"]
MINUTOS_QUIZ, N_QUIZ = SIM["minutos_quiz"], SIM["preguntas_quiz"]

m1, m2, m3, m4 = D["m1"], D["m2"], D["m3"], D["m4"]
m5, m6, m7, m8 = D["m5"], D["m6"], D["m7"], D["m8"]
m9, m10, m11 = D["m9"], D["m10"], D["m11"]
FAM = m2["familia"]
SEL_K, SEL_U = m3["kennedy"]["sigmas_m"], m3["urbana"]["sigmas_m"]


# =====================================================================
# Formateadores. NO calculan: dan forma a lo que R ya calculó.
# =====================================================================
def n(x, d=5):
    return f"{float(x):.{d}f}"


def ent(x):
    """Entero con espacio fino U+202F. NO usar dentro de KaTeX.

    El espacio ES el fino irrompible, y hubo que decirlo dos veces: la
    revisión del capítulo 4 (2026-09-08, A.30.10) encontró que el docstring
    prometía U+202F y la línea de abajo escribía un U+0020 corriente, así que
    «2 209» podía partirse de renglón como «2» y «209». Los capítulos 1, 2 y 3
    sí usaban el fino —38, 45 y 33 en lo publicado—; el 4 tenía UNO, y venía
    del ayudante de JavaScript. Este capítulo heredó la errata del 4.
    """
    return f"{int(round(float(x))):,}".replace(",", "\u202f")


def ent_codigo(x):
    """Entero SIN separador de millares, para dentro de un bloque de código.

    Existe porque el idioma que había —`ent_codigo(x)`— dependía de
    que el separador fuese un espacio NORMAL, y dejó de funcionar en silencio
    el día que `ent()` empezó a escribir el fino que su docstring prometía
    (A.30.10). El síntoma habría sido caro: `hawkes(0.5, 0.8, 1.4, 4 000, 5030)`
    no es R válido, y un `#>` con «2 107» no coincide con el «2107» que R
    imprime de verdad.

    Un bloque de código no quiere el millar separado; quiere el número tal como
    lo escribiría quien lo teclea. Eso es una intención distinta de la de `ent()`
    y por eso tiene su propia función en vez de un `replace` a la salida.
    """
    return str(int(round(float(x))))


def ent_mate(x):
    return f"{int(round(float(x))):,}".replace(",", r"\,")


def firma(valor, unidad=""):
    return f"<strong>{valor}</strong>{unidad}"


# El porcentaje lleva PUNTO decimal, como `n()` y como el resto del curso.
# Hasta M6 (2026-09-25) este formateador cambiaba el punto por coma, y el
# capítulo escribía «de 29.5 por km² a 9.9 por km²: un 66,3 %» en una sola
# frase. Medido sobre todo lo publicado: más de mil decimales con punto y
# una treintena con coma, casi todos de aquí. `audita_texto_cap5.py` para
# el documento si vuelve una coma decimal a la prosa o a un formateador.
def pct(x, d=1):
    return f"{float(x):.{d}f} %"


# El título llega en HTML —«Ajustar con <code>ppm</code>»— porque el h2 lo
# pinta tal cual. El comentario del marcado es texto plano, y ahí la etiqueta
# sobra: se quita solo para él.
def cabecera(num, titulo, ingles, objetivo):
    plano = titulo.replace("<code>", "").replace("</code>", "")
    return f"""
  <!-- ============================================================ -->
  <!-- MÓDULO {num} · {plano[:52]:<52} -->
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


def simulacro_html(ident, titulo, bajada):
    """El marcado que `renderSimulacro` espera: mandos, preguntas y resumen, todos vacíos."""
    return f"""      <div class="simulacro" data-simulacro="{ident}">
        <h4><i class="fas fa-stopwatch" aria-hidden="true"></i> {titulo}</h4>
        <p style="margin-bottom:0;">{bajada}</p>
        <div class="simulacro-mandos">
          <button type="button" class="simulacro-empezar"></button>
          <span class="simulacro-reloj" role="timer" aria-live="off"></span>
          <span class="simulacro-conteo"></span>
          <button type="button" class="simulacro-borrar">Borrar</button>
        </div>
        <div class="simulacro-preguntas"></div>
        <p class="simulacro-resumen" role="status"></p>
      </div>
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
    """Un componente con su lienzo, su lectura y —si los tiene— sus mandos.

    `aria` ES OBLIGATORIO, y es lo que oye quien no ve el gráfico (M9 de la
    segunda revisión, cerrado en la tercera). Hasta el 2026-10-27 el lienzo
    llevaba el título como `aria-label`: «El pico contra el ancho de banda»,
    sin ejes, sin series y sin datos. Ahora dice qué se dibuja —los ejes, las
    series con su color, qué cambian los mandos—, y la lectura, que es donde
    están las cifras, es su descripción (`aria-describedby`) y se anuncia
    cuando cambia (`aria-live`), como en el apéndice A. El ensamblado para si
    un lienzo vuelve a repetir su título.

    `mandos=False` es para los que NO los tienen, y no es cosmética. Hasta la
    revisión del 2026-09-02 esta función emitía siempre el
    `<div class="simulador-controles">`, así que el Hawkes del módulo 11 —una
    figura fija: no hay nada que mover— publicaba un contenedor vacío con
    `margin: 20px 0`, o sea CUARENTA PÍXELES de hueco muerto entre su párrafo
    y su gráfico, y un icono de deslizadores en el título anunciando mandos que
    no existen. El lector los busca. La hoja de estilos ya tenía previsto el
    caso —`.simulador-intro + .grafico-wrapper` quita el margen igual que
    `.simulador-controles + .grafico-wrapper`—, así que quitarlo no descuadra
    nada.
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
    cab, resto = celdas[0], celdas[1:]
    return ('            <tr><th scope="row">' + str(cab) + '</th>'
            + ''.join('<td>' + str(c) + '</td>' for c in resto) + '</tr>\n')


def fila_fija(*celdas):
    """La fila de una tabla ancha, con su rótulo fijo al desplazarla.

    Es la receta de los capítulos 3 y 4 para el teléfono: la tabla se
    desplaza dentro de su caja y la primera columna se queda, para que al
    llegar a la cifra se siga sabiendo de qué fila es.
    """
    return fila(*celdas).replace('<th scope="row">',
                                 '<th scope="row" style="position:sticky; left:0; z-index:1;">', 1)


def quiz_html(ident, titulo, bajada):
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


# Lo que ve quien tiene bloqueado three.js o JavaScript, escena por escena: lo mismo que dice la animación, sin el lienzo.
NUCLEO3D_RESERVA = {
    "conteo": "La animación se carga al llegar aquí. Si no aparece, el texto de los cinco pasos y la fórmula de arriba dicen "
              "lo mismo: cada punto levanta una loma de ancho σ, y la superficie de intensidad es la suma de todas las lomas.",
    "borde": "La animación se carga al llegar aquí. Si no aparece, el texto de este módulo dice lo mismo: la parte del núcleo "
             "de una sede que cae fuera de la ventana no la recoge nadie, y las dos correcciones de borde se distinguen por dónde "
             "dividen por la fracción que queda dentro.",
}


def nucleo3d_html(ident, titulo, pie, escena="conteo"):
    """La animación 3D (módulos 1 y 4): un contenedor vacío que el motor monta cuando se ve.

    Es un `.simulador` más —lo registra `SIMULADORES[ident]` y lo destruye
    `destruirSimuladores()`—, pero sin lienzo ni mandos en el marcado: los
    construye `nucleo3d.js`, que es el mismo motor de las diapositivas. El
    `.n3d-cargando` reserva el sitio mientras llega three.js, y es el texto
    que ve quien lo tenga bloqueado.
    """
    return f"""      <div class="simulador" data-simulador="{ident}">
        <h4><i class="fas fa-cube" aria-hidden="true"></i> {titulo}</h4>
        <p class="simulador-intro">{pie}</p>
        <div class="n3d-montaje"><p class="n3d-cargando">{NUCLEO3D_RESERVA[escena]}</p></div>
      </div>
"""


def mapa_html(ident, titulo, controles=False):
    ctrl = (f'      <div class="geomapa-controles" id="ctrl-{ident}"></div>\n'
            if controles else "")
    return ctrl + f"""      <div class="geomapa" data-geomapa="{ident}">
        <p class="geomapa-titulo">{titulo}</p>
        <div class="geomapa-marco">
          <canvas class="geomapa-lienzo" role="img" aria-label="{titulo}"></canvas>
        </div>
        <div class="geomapa-pie-caja"></div>
      </div>
"""


# LOS TÍTULOS SE ESCRIBEN EN HTML, NO EN MARKDOWN. El índice lateral los pinta
# con `innerHTML`, igual que el h2 de `cabecera()`, y aquí nada los convierte:
# `_codigo()` solo pasa por los enunciados de los ejercicios. Hasta el
# 2026-09-26 el módulo 9 se llamaba «Ajustar con `ppm`» y el estudiante veía
# los acentos graves en los dos sitios. `audita_texto_cap5.py` para el
# documento si un título publicado vuelve a llevar uno.
TITULOS = (
    ("De contar a suavizar", "El estimador núcleo de la intensidad"),
    ("El ancho de banda lo es todo", "El núcleo importa poco"),
    ("Selectores de ancho de banda", "Qué optimiza cada uno"),
    ("Corrección de borde en la KDE", "Y la ventana otra vez"),
    ("La KDE como mapa de calor", "Oferta, bachillerato y estudiantes"),
    ("Intensidad relativa", "Casos, controles y proporción de tipo"),
    ("Covariables", "La intensidad como función de otra cosa"),
    ("El Poisson inhomogéneo", "El modelo, su verosimilitud y Berman-Turner"),
    ("Ajustar con <code>ppm</code>", "Leer los coeficientes, y cuándo no se puede"),
    ("Diagnóstico del ajuste", "Residuos, K inhomogénea y envolventes"),
    ("Conglomerado y autoexcitación", "Thomas, Matérn, Cox y Hawkes"),
    ("Autoevaluación y ejercicios", "Doce preguntas y cinco ejercicios"),
    ("Simulacro del quiz", "Once preguntas cronometradas, sin corrección"),
)



# =====================================================================
# LOS BLOQUES DE CÓDIGO VAN APARTE DE LA PROSA, y no es estilo.
#
# Un literal de tres comillas dentro de una f-string de tres comillas la
# CIERRA a media expresión, y el `SyntaxError` sale a doscientas líneas de
# distancia señalando un paréntesis que no tiene nada que ver. Los bloques
# se construyen aquí, con comillas simples triples, y la prosa los recibe
# ya formados. Los `#>` los rellena `.format()` desde el JSON: ninguno se
# escribe a mano, y `verifica_bloques.py` los ejecuta para comprobarlo.
# =====================================================================
R1 = '''library(sf)
library(spatstat)

cole &lt;- st_read(&quot;datos/procesado/bogota_colegios.gpkg&quot;, quiet = TRUE)
loc  &lt;- st_read(&quot;datos/procesado/bogota_localidades.gpkg&quot;, quiet = TRUE)

W  &lt;- as.owin(st_union(st_geometry(loc[loc$localidad == &quot;Kennedy&quot;, ])))
xy &lt;- st_coordinates(cole)
p  &lt;- ppp(xy[, 1], xy[, 2], window = W)   # descarta lo que cae fuera

npoints(p)
#&gt; [1] {N}
round(area.owin(W) / 1e6, 4)              # km2
#&gt; [1] {A}

# El punto de partida del capitulo 4: contar en celdas que no se solapan
cuad &lt;- quadratcount(p, nx = {NX}, ny = {NX})
range(as.numeric(cuad))
#&gt; [1] {CMIN} {CMAX}
length(as.numeric(cuad))                  # las celdas de la caja que tocan Kennedy
#&gt; [1] {NT}
round(range(intensity(cuad)) * 1e6, 2)    # por km2: cada conteo entre el area de SU celda
#&gt; [1] {IR}'''

PY1 = '''import geopandas as gpd
import numpy as np
from shapely.geometry import box

cole = gpd.read_file(&quot;datos/procesado/bogota_colegios.gpkg&quot;)
loc = gpd.read_file(&quot;datos/procesado/bogota_localidades.gpkg&quot;)

W = loc.loc[loc[&quot;localidad&quot;] == &quot;Kennedy&quot;, &quot;geometry&quot;].union_all()
dentro = cole.geometry.within(W).to_numpy()
px = cole.geometry.x.to_numpy()[dentro]
py = cole.geometry.y.to_numpy()[dentro]

print(len(px))
#&gt; {N}
print(round(W.area / 1e6, 4))
#&gt; {A}

# El mismo conteo con el convenio de cut(): abierto por la izquierda. La
# rejilla parte la CAJA; R se queda con las celdas que tocan Kennedy
x0, y0, x1, y1 = W.bounds
nx = {NX}
xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, nx + 1)
ix = np.clip(np.searchsorted(xs, px, &quot;left&quot;) - 1, 0, nx - 1)
iy = np.clip(np.searchsorted(ys, py, &quot;left&quot;) - 1, 0, nx - 1)
cnt = np.zeros((nx, nx), int)
np.add.at(cnt, (ix, iy), 1)
print(cnt.min(), cnt.max())
#&gt; {CMIN} {CMAX}

# Cada conteo entre el area de SU celda, recortada por el borde de Kennedy
area = np.array([[box(xs[i], ys[j], xs[i + 1], ys[j + 1]).intersection(W).area
                  for j in range(nx)] for i in range(nx)])
toca = area &gt; 0
print(toca.sum())
#&gt; {NT}
dens = cnt[toca] / area[toca] * 1e6       # por km2
print(round(float(dens.min()), 2), round(float(dens.max()), 2))
#&gt; {IRPY}'''


def _rango_r(a, b, d=2):
    """Como lo imprime R: los dos con d decimales y alineados a la derecha."""
    s = [f"{float(a):.{d}f}", f"{float(b):.{d}f}"]
    w = max(map(len, s))
    return " ".join(x.rjust(w) for x in s)


_SUB1 = dict(N=ent(m1["ventana"]["n"]).replace(" ", ""),
             A=n(m1["ventana"]["area_km2"], 4),
             NX=str(m1["cuadrantes"]["nx"]),
             CMIN=ent(m1["cuadrantes"]["conteo_min"]),
             CMAX=ent(m1["cuadrantes"]["conteo_max"]),
             NT=str(m1["cuadrantes"]["n_teselas"]),
             IR=_rango_r(m1["cuadrantes"]["intensidad_min_km2"], m1["cuadrantes"]["intensidad_max_km2"]),
             IRPY=f'{round(float(m1["cuadrantes"]["intensidad_min_km2"]), 2)!r} '
                  f'{round(float(m1["cuadrantes"]["intensidad_max_km2"]), 2)!r}')

R2 = '''# El nucleo casi no importa: cuatro pesos distintos, el mismo mapa
nucleos &lt;- c(&quot;gaussian&quot;, &quot;epanechnikov&quot;, &quot;quartic&quot;, &quot;disc&quot;)
maximos &lt;- sapply(nucleos, function(k)
  max(density(p, sigma = {SIG}, kernel = k, dimyx = c({NY}, {NX}))) * 1e6)
round(maximos, 2)
#&gt;     gaussian epanechnikov      quartic         disc
#&gt;   {MAXS}

# El ancho SI importa: el mismo nucleo, siete anchuras
anchos &lt;- c({SIGMAS})
picos  &lt;- sapply(anchos, function(s)
  max(density(p, sigma = s, dimyx = c({NY}, {NX}))) * 1e6)
round(picos, 1)
#&gt; [1] {PICOS}'''

PY2 = '''from scipy.signal import fftconvolve

# Python NO traduce la llamada a spatstat: no hay equivalente. Reimplementa
# la matematica —binar los puntos en la rejilla, convolucionar con el nucleo
# y dividir por la masa que cae dentro de la ventana—, que es lo que
# density.ppp hace por dentro. La correccion de borde va incluida: sin ella
# el pico sale mas bajo y las dos columnas no se podrian comparar.
def kde_pico(px, py, sigma, nx, ny, W):
    x0, y0, x1, y1 = W.bounds
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    xc = x0 + (np.arange(nx) + 0.5) * dx
    yc = y0 + (np.arange(ny) + 0.5) * dy
    X, Y = np.meshgrid(xc, yc)
    mask = gpd.GeoSeries(gpd.points_from_xy(X.ravel(), Y.ravel())).within(W)
    mask = mask.to_numpy().reshape(ny, nx)

    rx, ry = int(np.ceil(4 * sigma / dx)), int(np.ceil(4 * sigma / dy))
    gx, gy = np.arange(-rx, rx + 1) * dx, np.arange(-ry, ry + 1) * dy
    k = np.exp(-(gx[None, :] ** 2 + gy[:, None] ** 2) / (2 * sigma ** 2))
    k /= 2 * np.pi * sigma ** 2

    conteo = np.zeros((ny, nx))
    ix = np.clip(((px - x0) / dx).astype(int), 0, nx - 1)
    iy = np.clip(((py - y0) / dy).astype(int), 0, ny - 1)
    np.add.at(conteo, (iy, ix), 1.0)
    cruda = fftconvolve(conteo, k, mode=&quot;same&quot;)
    e = fftconvolve(mask.astype(float), k, mode=&quot;same&quot;) * dx * dy
    return np.nanmax(np.where((e &gt; 0) &amp; mask, cruda / np.maximum(e, 1e-300), np.nan)) * 1e6

anchos = [{SIGMAS}]
print(round(kde_pico(px, py, anchos[0], {NX}, {NY}, W), 1))
#&gt; {P0}
print(round(kde_pico(px, py, anchos[-1], {NX}, {NY}, W), 1))
#&gt; {P1}'''

_SUB2 = dict(
    SIG=ent(m2["sigma_m"]),
    NX=str(FAM["nx"]), NY=str(FAM["ny"]),
    MAXS="  ".join(n(m2["nucleos"]["max_km2"][k], 2) for k in m2["nucleos"]["nombres"]),
    SIGMAS=", ".join(n(s, 4) for s in FAM["sigmas_m"]),
    PICOS=" ".join(n(v, 1) for v in FAM["max_km2"]),
    P0=n(FAM["max_km2"][0], 1), P1=n(FAM["max_km2"][-1], 1))


# =====================================================================
# MÓDULO 1 · De contar a suavizar
# =====================================================================
_f = m1["frontera"]

# LOS NOMBRES DE SEDE, CON SUS TILDES (N1 de la primera revisión, cerrado en
# la tercera). La SED los escribe en mayúsculas y sin tildes, y `.title()`
# solo arreglaba la caja: el capítulo publicaba «Debora Arango Perez», que ni
# es el atributo citado ni el nombre bien escrito. Se escriben aquí a mano, y
# una sede nueva en la frontera para el ensamblado hasta que tenga el suyo.
NOMBRES_SEDE = {
    "DEBORA ARANGO PEREZ": "Débora Arango Pérez",
    "INSTITUTO CLARA FEY": "Instituto Clara Fey",
    "COLEGIO SAGRADO CORAZON": "Colegio Sagrado Corazón",
}
_sin_nombre = [s["nombre"] for s in _f["sedes"] if s["nombre"] not in NOMBRES_SEDE]
if _sin_nombre:
    sys.exit(f"PARADO: sedes de la frontera sin su nombre escrito en NOMBRES_SEDE: {_sin_nombre}")
_disc = "; ".join(
    f'«{NOMBRES_SEDE[s["nombre"]]}», que el atributo pone en {s["atributo"]} y la geometría deja '
    f'{"dentro" if s["dentro_geometria"] else "fuera"}, a {n(s["dist_borde_m"], 1)} m del borde'
    for s in _f["sedes"])

MOD1 = cabecera(
    1, "De contar a suavizar", "From counting to smoothing",
    "Entender el estimador núcleo de la intensidad como lo que es: contar, pero "
    "con una vecindad que se solapa y que no tiene bordes rectos.") + f"""
      <p>El capítulo 4 terminó con una intensidad y un veredicto: las sedes educativas de Bogotá
        no están repartidas al azar. Pero aquella intensidad era <em>una sola cifra</em> para
        toda la ciudad, y la pregunta que un mapa invita a hacer no es cuántas sedes hay por
        kilómetro cuadrado en promedio, sino <strong>dónde</strong> hay más y dónde menos.</p>

      <p>El test de cuadrantes ya daba una respuesta a eso: la rejilla parte el plano en celdas y cuenta.
        Lo que hace este capítulo es quitarle a esa respuesta sus dos limitaciones —que las
        celdas no se solapan y que sus bordes son rectos y los puso alguien— sin cambiar la idea
        de fondo.</p>

      <h3>La ventana de trabajo: una localidad</h3>

      <p>Bajamos de la ciudad a <strong>{m1["ventana"]["nombre"]}</strong>. El motivo es técnico
        y lo explican los módulos 3 y 5: sobre la ciudad completa la celda más fina que el mapa
        puede pagar —en bytes de esta página, no en cálculo: en R la rejilla es tan fina como se
        quiera— mide {n(m5["rejilla"]["celda_m"], 0)} m, y para que lo que se vea sea el núcleo y
        no la rejilla hacen falta {ent(FAM["celdas_por_sigma"])} celdas dentro de σ — o sea un
        suelo de {n(m5["rejilla"]["sigma_minimo_dibujable_m"], 0)} m, más ancho que lo que dos de
        los cuatro selectores piden para la ciudad. Un mapa por debajo de ese suelo no dibuja el
        núcleo — dibuja su propia rejilla. Sobre Kennedy la celda mide
        {n(FAM["celda_m"], 0)} m, el suelo baja a {n(min(FAM["sigmas_m"]), 0)} m y los cuatro
        selectores quedan por encima. Kennedy es una caja de
        {n(m1["ventana"]["caja_x_km"], 1)} × {n(m1["ventana"]["caja_y_km"], 1)} km con
        {firma(ent(m1["ventana"]["n"]), " sedes")} sobre
        {firma(n(m1["ventana"]["area_km2"], 2), " km²")}, o sea
        {firma(n(m1["ventana"]["lambda_km2"], 2), " sedes por km²")}.</p>

      <div class="note">
        <h4>Dos formas de preguntar «¿está en Kennedy?», y no dan lo mismo</h4>
        <p>La capa de sedes trae una columna <code>localidad</code>; la de localidades trae la
          geometría. Por el atributo son {ent(_f["n_atributo"])} sedes, por la geometría
          {ent(_f["n_geometria"])}. Discrepan {ent(_f["n_discrepan"])}, y las tres están a menos
          de {n(_f["dist_max_m"], 0)} m del borde: {_disc}. (Los nombres van con sus tildes; la capa
          los trae en mayúsculas y sin ellas, <code>{_f["sedes"][0]["nombre"]}</code>, y así hay que
          buscarlos.)</p>
        <p>Manda la geometría, porque es la que usa <code>ppp()</code>: la ventana de un patrón
          puntual es un objeto geométrico y no admite otra respuesta. Pero la discrepancia no se
          esconde, porque es la lección del capítulo 2 y del 3 vista desde un tercer sitio:
          <strong>un borde es una decisión, y cerca de él la respuesta depende de a quién se le
          pregunte</strong>.</p>
      </div>

{mapa_html("cap5-kennedy", "Kennedy: las 262 sedes educativas dentro de la ventana")}
      <p class="pie-figura">La línea es la ventana con la que trabaja el capítulo, y no es el
        rectángulo que enmarca las sedes: es el contorno de la localidad, con sus entrantes y su
        borde irregular. Todo lo que aquí se estime —cada
        superficie, cada corrección de borde, cada integral— se hace contra esa forma y no contra
        la caja.</p>

      <p>Con la ventana puesta, el punto de partida es el del capítulo anterior: una rejilla de
        {m1["cuadrantes"]["nx"]} × {m1["cuadrantes"]["nx"]} celdas. La rejilla parte la
        <em>caja</em> que enmarca a Kennedy, no la localidad, así que solo
        {m1["cuadrantes"]["n_teselas"]} de sus celdas la tocan, y las de la orilla salen recortadas
        por el borde: cada conteo se divide por el área de <em>su</em> celda, y una entera mide
        {n(m1["cuadrantes"]["area_celda_km2"], 2)} km². La más vacía tiene
        {ent(m1["cuadrantes"]["conteo_min"])} sedes y la más llena
        {ent(m1["cuadrantes"]["conteo_max"])}: entre
        {n(m1["cuadrantes"]["intensidad_min_km2"], 1)} y
        {n(m1["cuadrantes"]["intensidad_max_km2"], 1)} sedes por km².</p>

{tabs("La ventana de Kennedy y su conteo por cuadrantes", R1.format(**_SUB1), PY1.format(**_SUB1))}
      <p>Ese cuadro tiene dos cosas que molestan y una que no. La que no: es una estimación
        honesta de la intensidad local. Las que molestan: la rejilla la puso alguien —moverla
        media celda cambia los conteos, que es el MAUP del capítulo 3 otra vez— y una sede al
        otro lado de una línea no aporta nada a la celda vecina, aunque esté a diez metros.</p>

      <p>El estimador por núcleos arregla las dos con una sola idea: en vez de contar cuántos
        puntos caen dentro de una caja, <strong>sumar cuánto pesa cada punto</strong> según lo
        lejos que esté del sitio donde miramos. El peso lo pone una función que decae con la
        distancia —el núcleo— y su anchura, σ, ocupa el lugar del tamaño de celda.</p>

      <div class="formula">
        $$\\hat\\lambda(u) \;=\; \\frac{{1}}{{e(u)}} \\sum_{{i=1}}^{{n}} k_\\sigma\\!\\left(u - x_i\\right)$$
      </div>

      <p>El término $e(u)$ es la corrección de borde, y tiene el módulo 4 para él solo. Por ahora
        basta con saber por qué existe: la ventana corta el núcleo de los puntos cercanos al
        perímetro, y sin corregir esa masa se pierde por el borde.</p>

      <p>Antes de medir nada sobre Kennedy conviene <em>ver</em> qué hace esa suma. La animación de
        abajo parte de unos pocos puntos inventados y sigue la idea del módulo en cinco pasos: del
        conteo en cajas a una loma por punto, y de ahí a la superficie que resulta de sumarlas.
        Como los puntos no son sedes reales, las cifras que verás en pantalla no son resultados:
        sirven para ver cómo funciona el estimador, no para medir nada.</p>

{nucleo3d_html("cap5-nucleo3d", "Del conteo a la superficie, en tres dimensiones",
      "Cinco pasos, de los puntos a la altura en un sitio. Arrastra un punto o el fondo, mueve σ "
      "y cambia de núcleo; con «Reproducir» la animación recorre los cinco pasos sola.")}
      <p>Quédate con tres cosas. La superficie no tiene nada que no estuviera en las lomas: es su
        suma, sitio a sitio. Cada loma encierra lo mismo —un punto—, así que abrir σ no crea
        intensidad, la reparte: los picos bajan y los valles se llenan (con el disco, el pico puede subir a
        saltos cuando su círculo alcanza un punto más). Y cambiar de núcleo cambia la forma de
        las lomas, pero la de su suma mucho menos que mover σ (el disco, con su borde brusco, es el
        que más se nota). Las dos últimas son justo lo que mide el módulo siguiente, esta vez
        sobre las sedes de Kennedy.</p>
""" + CIERRE


# =====================================================================
# MÓDULO 2 · El ancho de banda lo es todo
# =====================================================================
_nuc = m2["nucleos"]
_cor_min = min(_nuc["cor_con_gaussiano"].values())

MOD2 = cabecera(
    2, "El ancho de banda lo es todo", "The bandwidth is everything",
    "Medir cuánto cambia el mapa al cambiar de núcleo y cuánto al cambiar de "
    "ancho, y comprobar que no juegan en la misma liga.") + f"""
      <p>Elegir un estimador por núcleos son dos decisiones: qué función de peso usar y con qué
        anchura. Suenan igual de importantes y no lo son, ni de lejos. Este módulo mide las dos
        sobre el mismo patrón, para que la diferencia se vea en una cifra en vez de creerse. Si
        prefieres verlas antes en pequeño, la animación del módulo 1 tiene los dos mandos: el
        núcleo y σ.</p>

      <h3>Primero el núcleo, que es la decisión que no importa</h3>

      <p>Con σ = {ent(m2["sigma_m"])} m fijo, cambiar entre los cuatro núcleos habituales mueve
        la intensidad máxima del mapa un {firma(pct(_nuc["max_dif_pct"]))}. Las superficies
        correlacionan {n(_cor_min, 4)} o más con la gaussiana: son, a efectos de lo que un
        lector ve, el mismo mapa.</p>

      <table class="tabla-datos">
        <caption>Los cuatro núcleos al mismo σ = {ent(m2["sigma_m"])} m sobre Kennedy</caption>
        <thead><tr><th scope="col">Núcleo</th><th scope="col">Intensidad máxima (por km²)</th>
          <th scope="col">Correlación con el gaussiano</th></tr></thead>
        <tbody>
""" + "".join(
    fila(k, n(_nuc["max_km2"][k], 2),
         "—" if k == "gaussian" else n(_nuc["cor_con_gaussiano"][k], 4))
    for k in _nuc["nombres"]) + f"""        </tbody>
      </table>

      <p><strong>Una advertencia que es la que hace justa la comparación:</strong> «al mismo σ»
        quiere decir a la misma <em>desviación típica</em>, no al mismo soporte. Cada núcleo se
        escala para que su σ sea la pedida; sin esa escala estaríamos comparando anchuras
        distintas, y la tabla demostraría lo contrario de lo que demuestra.</p>

      <h3>Y ahora el ancho, que es la decisión que lo decide todo</h3>

      <p>El mismo patrón, el mismo núcleo, {ent(FAM["n"])} anchuras. La intensidad máxima cae de
        {firma(n(FAM["max_km2"][0], 1), " por km²")} a
        {firma(n(FAM["max_km2"][-1], 1), " por km²")}: un {firma(pct(FAM["caida_pct"]))} sobre
        este abanico, de {n(FAM["sigmas_m"][0], 0)} a {n(FAM["sigmas_m"][-1], 0)} m. Las dos cifras
        no se miden igual —el núcleo se cambió a un σ fijo; el ancho recorre un factor
        {ent(FAM["razon"])}—, y la comparación justa es otra: sobre un abanico razonable de anchos,
        cualquiera de ellos mueve el mapa más que cambiar de núcleo.</p>

{tabs("El núcleo contra el ancho de banda", R2.format(**_SUB2), PY2.format(**_SUB2))}
      <p>Mueve el deslizador y mira el mapa, no la cifra: con σ pequeño aparecen focos que son
        grupos de unas pocas sedes —el más alto, a σ = {n(FAM["foco"]["sigma_m"], 0)} m, reúne
        {ent(FAM["foco"]["sedes_a_un_sigma_del_maximo"])} a menos de un σ—, porque una sede sola
        levanta {n(FAM["foco"]["pico_una_sede_km2"], 2)} sedes por km², que no pasa del primer
        color de la leyenda; con σ grande queda una sola mancha que no distingue barrios. Ninguno
        de los dos extremos es un error de cálculo — los dos son la misma estimación con otra
        anchura, y por eso el módulo siguiente trata de cómo se elige.</p>

{sim("cap5-anchos", "El pico contra el ancho de banda",
      "El deslizador mueve σ. La curva no se mueve —el ancho ya es su eje, en pasos que "
      "multiplican σ por √2, y el eje vertical empieza en cero—: lo que se mueve es el "
      "punto que marca dónde estás, y el mapa de abajo.",
      aria=f"Gráfico de línea con el área rellena. En el eje horizontal, los {FAM['n']} anchos de banda σ "
           f"del deslizador, de {ent(FAM['sigmas_m'][0])} a {ent(FAM['sigmas_m'][-1])} m; en el vertical, "
           "desde cero, la intensidad máxima de la superficie de Kennedy, en sedes por km². La curva baja a "
           "medida que el núcleo se abre, y un punto más grande marca el σ elegido con el deslizador, que "
           "cambia también el mapa de abajo.")}
{mapa_html("cap5-familia", "Intensidad por núcleos sobre Kennedy, con σ regulable")}
      <p class="pie-figura">Las {ent(FAM["n"])} superficies comparten <strong>una sola escala de
        color</strong>, y eso no es presentación: normalizada cada una contra su propio máximo,
        las siete saldrían igual de intensas y el mapa afirmaría justo lo contrario que la tabla
        de arriba. La celda mide {n(FAM["celda_m"], 0)} m y el σ más estrecho del abanico es
        {n(min(FAM["sigmas_m"]), 0)} m: tres celdas, que es el mínimo para que lo que se vea sea
        el núcleo y no la rejilla.</p>

      <p>Recapitulando lo que este módulo ha medido: cambiar de núcleo mueve el mapa un
        {pct(_nuc["max_dif_pct"])} y cambiar de ancho lo mueve un {pct(FAM["caida_pct"])}. La
        primera decisión se puede tomar por costumbre sin consecuencias; la segunda decide qué
        dice el mapa, y no hay ninguna forma de tomarla sin tomarla.</p>

      <p>Queda entonces la pregunta que este módulo ha estado aplazando: <strong>quién elige
        σ</strong>. R trae cuatro selectores automáticos que contestan por uno, y el módulo
        siguiente enseña que los cuatro contestan cosas distintas —y que uno de ellos, a veces,
        no contesta nada—.</p>
""" + CIERRE


# =====================================================================
# MÓDULO 3 · Selectores de ancho de banda
# =====================================================================
R3 = '''# Los cuatro selectores sobre la MISMA ventana. Cada uno optimiza una
# cosa distinta, asi que discrepar no es un defecto: es lo que son.
sel &lt;- c(diggle = as.numeric(bw.diggle(p)),
         ppl    = as.numeric(bw.ppl(p)),
         CvL    = as.numeric(bw.CvL(p)),
         scott  = as.numeric(bw.scott(p))[1])
round(sel, 4)
#&gt;   diggle      ppl      CvL    scott
#&gt; {SEL}

round(max(sel) / min(sel), 4)          # cuanto discrepan entre si
#&gt; [1] {RAZON}

# LA CURVA DEL CRITERIO: cada ancho que probo bw.ppl y la nota que le
# puso. Vienen dentro del resultado, y as.numeric() las tira.
# plot(b) la dibuja.
b &lt;- bw.ppl(p)
nota &lt;- data.frame(h = attr(b, "h"), cv = attr(b, "cv"))
round(nota[{FILA0}:{FILA1}, ], 1)      # alrededor de su maximo
#&gt;        h      cv
{FILAS}

# EL SELECTOR QUE NO SELECCIONO. R avisa por consola; el valor devuelto
# no delata nada, y 0.7071 es el extremo DERECHO de su propio intervalo.
round(as.numeric(bw.ppl(japanesepines)), 4)
#&gt; [1] {TOPE}'''

PY3 = '''import pandas as pd

# De los cuatro, bw.scott es el unico con forma cerrada: es la regla de
# referencia normal, sd(x) * n^(-1/6) en dos dimensiones. Reimplementarla
# explica de paso por que aqui sale la mas ancha en las dos ventanas: supone
# que la intensidad es una normal, y con varios focos esa referencia
# sobresuaviza.
def scott(v, n):
    return v.std(ddof=1) * n ** (-1 / 6)

ken = pd.read_csv(&quot;precalculo/salidas/cap5_kennedy.csv&quot;)
urb = pd.read_csv(&quot;precalculo/salidas/cap5_bogota_urbana.csv&quot;)

print(round(scott(ken.x, len(ken)), 4))
#&gt; {SCOTT_KEN}
print(round(scott(urb.x, len(urb)), 4))
#&gt; {SCOTT_URB}

import numpy as np

# Y la suma de bw.CvL, a mano: el area que le «toca» a cada sede,
# 1/lambda en su sitio, sumada. Sin dejar a nadie fuera y sin corregir el
# borde, como la calcula R. Si el mapa acertara, daria el area de la ventana.
P = ken[[&quot;x&quot;, &quot;y&quot;]].to_numpy()

def suma_cvl(P, s):
    d2 = ((P[:, None, :] - P[None, :, :]) ** 2).sum(-1)
    lam = np.exp(-d2 / (2 * s * s)).sum(1) / (2 * np.pi * s * s)
    return (1 / lam).sum() / 1e6          # en km2

print(round(suma_cvl(P, {SIG_CVL}), 2))      # con el ancho que eligio bw.CvL
#&gt; {SUMA_CVL}
# el area de Kennedy es {AREA_KEN} km2: de sus 16 anchos, el que mas se acerca'''

# LAS CURVAS DE LOS SELECTORES Y EL EJEMPLO DE LAS DOS SEDES (2026-11-03).
# Atajos a lo que R publicó en `m3.curvas`; ver allí qué es cada cosa.
_CU = m3["curvas"]
_CK, _CC, _PN = _CU["kennedy"], _CU["urbana"], _CU["pinos"]
_EJ = _CK["ejemplo"]
_API, _AIS = _EJ["apinada"], _EJ["aislada"]
_KEN = m1["ventana"]["nombre"]
_N16 = _CK["ppl"]["nodos16_m"]
# El máximo de las 16 notas de bw.ppl (los null son -inf), y el nodo de las
# 16 de bw.CvL que eligió la función: índices de listas publicadas.
_IMAX = max((i for i, v in enumerate(_CK["ppl"]["cv16"]) if v is not None),
            key=lambda i: _CK["ppl"]["cv16"][i])
_ICVL = min(range(len(_CK["cvl"]["nodos16_m"])),
            key=lambda i: abs(_CK["cvl"]["nodos16_m"][i] - SEL_K["CvL"]))


def _guardas_modulo3():
    """Lo que la prosa del módulo 3 afirma de la FORMA de las curvas, contra el
    dato. Cada frase se escribió después de leer las curvas, y dos de las que
    se esperaban no sobrevivieron a la medida («bw.diggle casi plana», «en la
    ciudad, lisa»); estas guardas impiden que una regeneración de R deje en
    falso las que sí quedaron. `prueba_ensambla_cap5.py` las rompe una a una."""
    malos = []

    def exige(cond, que):
        if not cond:
            malos.append(que)

    ma, mi = _API["marca16_km2"], _AIS["marca16_km2"]
    exige(max(ma[:2]) < 0.01 * max(ma),
          "la apiñada: «con los dos anchos más pequeños ni siquiera ella marca casi nada»")
    exige(ma[-1] < 0.3 * max(ma), "la apiñada: «con uno mucho mayor su marca baja»")
    lejos = [v for s, v in zip(_N16, mi) if s < _AIS["vecina_m"] / 4]
    exige(bool(lejos) and max(lejos) < 0.01 * max(mi),
          "la aislada: «mientras el núcleo sea mucho más estrecho que su vecina, marca casi cero»")
    exige(abs(ma[-1] - mi[-1]) < 0.1 * max(ma[-1], mi[-1]) and _N16[-1] >= 1000
          and abs(ma[_IMAX] - mi[_IMAX]) > 0.5 * max(ma[_IMAX], mi[_IMAX]),
          "las dos marcas: «con σ de kilómetros se juntan»")
    exige(_API["pide_m"] < m3["fino"]["kennedy"]["ppl"] < _AIS["pide_m"],
          "el ejemplo: «la apiñada pide un σ menor que la suma y la aislada uno mayor»")
    exige(_API["vecinas_300m"] > 0 and _AIS["vecinas_300m"] == 0,
          "el ejemplo: la aislada tiene vecinas «a menos de 300 m»")
    exige(_EJ["piden_menos"] + _EJ["piden_mas"] <= m3["kennedy"]["n"],
          "el ejemplo: piden un σ distinto más sedes de las que hay")
    cv16, ninf = _CK["ppl"]["cv16"], _CK["ppl"]["infinitos16"]
    exige(ninf > 0 and all(v is None for v in cv16[:ninf]) and all(v is not None for v in cv16[ninf:])
          and abs(_N16[ninf - 1] - _CK["ppl"]["infinito_hasta_m"]) < 1e-3,
          "bw.ppl: «los anchos más pequeños, hasta X m, no tienen nota» y los -inf no son ese tramo")
    exige(_EJ["gemelas"] <= _EJ["piden_el_minimo"],
          "las gemelas: «están entre las que piden el σ más pequeño»")
    s16, area = _CK["cvl"]["suma16_km2"], _CK["cvl"]["area_km2"]
    exige(s16[0] < area < s16[-1] and all(b > a for a, b in zip(s16, s16[1:])),
          "bw.CvL: «la suma sube, sin vaivenes, hasta cruzar el área»")
    cruce = next((i for i in range(len(s16) - 1) if s16[i] < area <= s16[i + 1]), None)
    exige(cruce is not None and _ICVL in (cruce, cruce + 1)
          and abs(_CK["cvl"]["nodos16_m"][_ICVL] - SEL_K["CvL"]) < 1e-6 * SEL_K["CvL"],
          "bw.CvL: «de sus 16 anchos, el que más se acerca es el que devuelve»")
    dk, du = _CK["diggle"], _CC["diggle"]
    exige(dk["meseta_pct"] < 25 and dk["subida_final_pct"] < 10,
          "bw.diggle sobre Kennedy: «no vuelve a subir»")
    exige(du["subida_final_pct"] > 15, "bw.diggle sobre la ciudad: «pasado su mínimo la curva sí sube»")
    exige(dk["meseta_desde_m"] < SEL_K["diggle"] < dk["hasta_m"],
          "bw.diggle: «su mínimo es un diente de la sierra», y no cae en ella")
    pc = _PN["cv16"]
    exige(all(b > a for a, b in zip(pc, pc[1:])) and abs(_PN["tope"] - m3["topes"][0]["sigma"]) < 1e-9,
          "los pinos: «la nota sube en sus 16 anchos hasta el último»")
    exige(_PN["ampliado"]["devuelve"] == _PN["ampliado"]["hasta"],
          "los pinos: «con el intervalo ampliado devuelve otra vez el final»")
    exige(_CC["ppl"]["infinitos16"] > 0 and SEL_U["ppl"] > _CC["ppl"]["infinito_hasta_m"]
          and 0.001 <= _CC["busqueda"]["desde_m"] < 0.002,
          "la ciudad: «un poco más de un milímetro» o «elige entre los que quedan»")
    if malos:
        sys.exit("PARADO: el módulo 3 afirma de sus curvas lo que el dato ya no sostiene:\n  - "
                 + "\n  - ".join(malos))


_guardas_modulo3()


def _filas_r(filas):
    """Imprime filas de un data.frame como R: el nombre de fila a la izquierda
    y cada columna alineada a la derecha con el ancho de su valor más largo."""
    col = [[n(h, 1) for _, h, _ in filas], [n(v, 1) for _, _, v in filas]]
    ancho = [max(len(c) for c in cs) for cs in col]
    nom = max(len(str(r)) for r, _, _ in filas)
    return "\n".join(f"#&gt; {str(r):<{nom}} {a:>{ancho[0]}} {b:>{ancho[1]}}"
                     for (r, _, _), a, b in zip(filas, *col))


_SUB3 = dict(
    SEL=" ".join(n(m3["kennedy"]["sigmas_m"][k], 4)
                 for k in ("diggle", "ppl", "CvL", "scott")),
    RAZON=n(m3["kennedy"]["razon"], 4),
    TOPE=n(m3["topes"][0]["sigma"], 4),
    SCOTT_KEN=n(m3["kennedy"]["sigmas_m"]["scott"], 4),
    SCOTT_URB=n(m3["urbana"]["sigmas_m"]["scott"], 4),
    # Las filas de R se numeran desde 1: la del máximo es _IMAX + 1.
    FILA0=_IMAX, FILA1=_IMAX + 2,
    FILAS=_filas_r([(i + 1, _N16[i], _CK["ppl"]["cv16"][i]) for i in (_IMAX - 1, _IMAX, _IMAX + 1)]),
    SIG_CVL=n(SEL_K["CvL"], 4),
    SUMA_CVL=n(_CK["cvl"]["suma16_km2"][_ICVL], 2),
    AREA_KEN=n(_CK["cvl"]["area_km2"], 2))

_QUE_OPTIMIZA = {
    "diggle": ("<code>bw.diggle</code>",
               "el error cuadrático medio de la intensidad, por validación cruzada "
               "(Berman y Diggle). Mira la superficie."),
    "ppl": ("<code>bw.ppl</code>",
            "la verosimilitud del proceso puntual, dejando fuera un punto cada vez "
            "(Loader). Mira los puntos."),
    "CvL": ("<code>bw.CvL</code>",
            "el criterio de Cronie y van Lieshout: que la suma de "
            "$1/\\hat\\lambda$ sobre los puntos devuelva el área de la ventana. Mira el área."),
    "scott": ("<code>bw.scott</code>",
              "el error cuadrático integrado en su aproximación asintótica, suponiendo "
              "que la intensidad fuera una normal —es la regla de referencia normal de "
              "Scott—: por eso tiene forma cerrada, "
              "sd·n<sup>−1/6</sup>, y no busca. Y no devuelve <em>un</em> ancho: "
              "devuelve uno por eje. Mira solo la dispersión y n."),
}

_TOPES = "; ".join(
    f'<code>{t["nombre"].split(" sobre ")[0]}</code> sobre <code>{t["nombre"].split(" sobre ")[1]}</code> '
    f'devuelve {n(t["sigma"], 4)}'
    for t in m3["topes"])

# EL SUELO DEL SIMULADOR ES EL DE CADA VENTANA (M11 de la segunda revisión).
# Hasta el 2026-10-27 las barras de Kennedy se pintaban contra el suelo de la
# ciudad, y dos salían en rojo siendo dibujables, contra lo que el módulo 1
# dice en prosa. Ahora el suelo, su celda y los que quedan debajo vienen de R.
_suelo_ken = m3["kennedy"]["sigma_minimo_dibujable_m"]
_suelo_urb = m3["urbana"]["sigma_minimo_dibujable_m"]


def _bajo(s):
    b = [f"<code>bw.{k}</code>" for k in s["bajo_el_suelo"]]
    return "ninguno" if not b else " y ".join([", ".join(b[:-1]), b[-1]] if len(b) > 1 else b)


MOD3 = cabecera(
    3, "Selectores de ancho de banda", "Bandwidth selectors",
    "Saber cómo elige un selector de ancho de banda, qué optimiza cada uno de los cuatro, "
    "por qué discrepan y cómo se reconoce el que no ha seleccionado nada.") + f"""
      <p>Si el ancho de banda lo decide todo, la pregunta siguiente se cae de madura: quién lo
        decide. R trae varios selectores automáticos; estos son los cuatro más usados, se llaman
        parecido y devuelven un número cada uno —casi: uno devuelve dos—. Lo que este módulo defiende es que <strong>ese número no es «el ancho
        óptimo»</strong>, porque los cuatro optimizan cosas distintas y ninguno optimiza «que el
        mapa se entienda».</p>

      <p>Antes de los cuatro conviene saber qué hace cualquiera de ellos, porque todos hacen lo
        mismo en tres pasos: <strong>prueban muchos anchos</strong>, a cada uno le ponen
        <strong>una nota</strong> según un criterio, y <strong>devuelven el de mejor
        nota</strong>. Lo que distingue a un selector de otro es el criterio: qué mira para poner
        la nota. Son como cuatro jurados con cuatro reglamentos: pueden premiar a candidatos
        distintos sin que ninguno se haya equivocado, y ninguno de los cuatro reglamentos dice
        «que el mapa se entienda». La línea que une las notas de todos los anchos que un selector
        prueba es su <strong>curva del criterio</strong>, y este módulo se lee mirándolas.</p>

      <div class="note">
        <h4>Repaso en una dimensión</h4>
        <p style="margin-bottom:0;">Si es la primera vez que ves elegir un ancho con los propios
          datos, el <a href="apendice-a-densidad.html">apéndice A</a> hace lo mismo sobre una
          recta, donde las cuentas caben a mano: su módulo 9 trae las reglas de referencia —la de
          Scott entre ellas— y su módulo 10, la validación cruzada, con sus curvas del criterio y
          un ejemplo pequeño hecho paso a paso.</p>
      </div>

      <h3>Un ejemplo: quitar una sede y ver si el mapa la esperaba</h3>

      <p>El criterio más fácil de seguir es el de <code>bw.ppl</code>, y cabe en dos sedes de
        {_KEN}. La idea es esta: si un ancho es bueno, el mapa hecho <strong>sin</strong> una
        sede, solo con las demás, debería marcar una intensidad alta en el sitio donde ella
        estaba: el mapa la «esperaba». Se quita la sede, se estima el mapa con las otras y se lee
        cuánto marca allí. Esa lectura se escribe \(\hat\lambda_{{-i}}(x_i)\): la intensidad en
        el sitio \(x_i\) de la sede \(i\), estimada sin la sede \(i\). Es una forma de
        <strong>validación cruzada</strong>: se aparta un dato, se predice con los demás y se
        mira cuánto se acertó.</p>

      <p>Las dos sedes salen de una regla y no de mirar el mapa. La <strong>apiñada</strong> es la
        que más sedes tiene a menos de {ent(_EJ["vecindad_m"])} m: {ent(_API["vecinas_300m"])},
        la más cercana a {ent(_API["vecina_m"])} m. La <strong>aislada</strong> es la que tiene
        más lejos su vecina más cercana —a {ent(_AIS["vecina_m"])} m, sin ninguna otra a menos
        de {ent(_EJ["vecindad_m"])}—, entre las que no están así por estar pegadas al borde de la
        localidad. La regla deja fuera las {ent(_EJ["gemelas"])} sedes que comparten sitio con
        otra, por una razón que sale más abajo.</p>

{sim("cap5-ejemplo-ppl", "Lo que marca el mapa hecho sin cada sede",
      f"Mueve σ por los {m3['ns_defecto']['ppl']} anchos que prueba <code>bw.ppl</code>. "
      "Arriba, lo que marca, en el sitio de cada una de las dos sedes, el mapa hecho sin ella: "
      "en verde la apiñada, en rojo y a trazos la aislada. Abajo, la nota que "
      f"<code>bw.ppl</code> pone a cada ancho: la suma, sobre las {ent(m3['kennedy']['n'])} "
      "sedes, del logaritmo de su marca (el porqué del logaritmo, justo debajo). Los puntos "
      f"son sus {m3['ns_defecto']['ppl']} anchos, el grande marca el que miras, y la línea es "
      f"una rejilla de {m3['ns_fino']}. El eje de σ es logarítmico, como la rejilla.",
      alto=380,
      aria="Gráfico de líneas en dos franjas con el ancho de banda σ, en metros y en escala "
           "logarítmica, en el eje horizontal. En la franja de arriba, dos curvas: lo que marca, "
           "en sedes por km², el mapa hecho sin la sede apiñada en el sitio donde ella estaba (verde) "
           "y lo mismo para la sede aislada (rojo, a trazos). En la de abajo, la nota de bw.ppl, la "
           f"suma de los logaritmos de esas marcas para todas las sedes de {_KEN}, con sus "
           f"{m3['ns_defecto']['ppl']} anchos como puntos. Un deslizador recorre esos anchos; la "
           "lectura da las dos marcas y la nota en el ancho elegido.")}
      <p>Las dos sedes tiran en direcciones opuestas. A la apiñada le conviene un σ pequeño: sus
        vecinas están cerca, y un núcleo estrecho concentra en su sitio la intensidad que ellas
        aportan; su marca más alta llega con unos {ent(_API["pide_m"])} m. Con los dos anchos
        más pequeños de la búsqueda, {n(_N16[0], 1)} y {n(_N16[1], 1)} m, ni siquiera ella marca
        casi nada —el núcleo no alcanza a sus vecinas—, y con uno mucho mayor la intensidad se
        reparte por toda la localidad y su marca baja. A la aislada, en cambio, le conviene un σ grande: mientras el núcleo sea mucho
        más estrecho que los {ent(_AIS["vecina_m"])} m que la separan de su vecina, el mapa sin ella
        marca prácticamente cero donde estaba, y su marca sube hasta un σ de
        {ent(_AIS["pide_m"])} m. Con σ de kilómetros las dos marcas se juntan: el mapa se ha vuelto
        casi una llanura y marca casi lo mismo en todas partes.</p>

      <p>Ningún σ deja contentas a las dos, y <code>bw.ppl</code> no elige el de ninguna: elige
        el que da la mejor nota sumando a todas. Con una rejilla fina, de {m3["ns_fino"]} anchos,
        ese acuerdo cae en {firma(n(m3["fino"]["kennedy"]["ppl"], 0), " m")}. Si cada sede eligiera
        sola, <em>pediría</em> el σ que hace más alta su propia marca, y de las
        {ent(m3["kennedy"]["n"])}, {ent(_EJ["piden_menos"])} pedirían uno menor que ese y
        {ent(_EJ["piden_mas"])}, uno mayor. Con los {m3["ns_defecto"]["ppl"]} anchos que la
        función prueba por defecto —los puntos del gráfico— el mejor es
        {firma(n(SEL_K["ppl"], 0), " m")}, el que devuelve <code>bw.ppl(p)</code>.</p>

      <p>¿Por qué el logaritmo, y por qué una suma? La nota es una <strong>verosimilitud</strong>:
        multiplica las marcas de todas las sedes, y con logaritmos el producto se vuelve una suma.
        Y el logaritmo castiga la sorpresa sin piedad: el de una marca cercana a cero es un número
        negativo enorme, y el de una marca cero es menos infinito. Por eso los
        {_CK["ppl"]["infinitos16"]} anchos más pequeños de la búsqueda, hasta
        {n(_CK["ppl"]["infinito_hasta_m"], 1)} m, no tienen nota —en el gráfico no hay punto—: con
        un núcleo tan estrecho, alguna sede de {_KEN} queda sin nadie a su alcance, su marca es
        cero y tumba la suma entera. Es la otra cara de la apiñada: un σ pequeño premia a las sedes
        con vecinas cerca y hunde a las que no las tienen.</p>

      <p>Y la búsqueda empieza en {n(_CK["busqueda"]["desde_m"], 1)} m, la menor distancia entre
        dos sedes que <em>no</em> comparten sitio, por las gemelas: con un σ más pequeño, la marca
        de una sede que comparte edificio con otra crece sin tope, porque su gemela está a 0 m.
        Las {ent(_EJ["gemelas"])} gemelas están, de hecho, entre las
        {ent(_EJ["piden_el_minimo"])} sedes que piden el σ más pequeño de la rejilla; por eso el
        ejemplo no usa ninguna.</p>

      <h3>Qué optimiza cada uno</h3>

      <table class="tabla-datos">
        <caption>Los cuatro selectores sobre las dos ventanas del capítulo, en metros</caption>
        <thead><tr><th scope="col">Selector</th><th scope="col">Qué minimiza o maximiza</th>
          <th scope="col">σ en {m1["ventana"]["nombre"]}</th>
          <th scope="col">σ en la ciudad</th></tr></thead>
        <tbody>
""" + "".join(
    fila(_QUE_OPTIMIZA[k][0], _QUE_OPTIMIZA[k][1],
         n(m3["kennedy"]["sigmas_m"][k], 1), n(m3["urbana"]["sigmas_m"][k], 1))
    for k in ("diggle", "ppl", "CvL", "scott")) + f"""        </tbody>
      </table>

      <p>La tabla se lee ahora con el ejemplo en la mano. <code>bw.ppl</code> es lo que acabas de
        ver. <code>bw.diggle</code> también es validación cruzada, pero puntúa otra cosa: no cuánto marca el mapa en el sitio de cada
        sede, sino cuánto se equivoca la <strong>superficie entera</strong>, el error cuadrático
        medio de la intensidad estimada, y lo calcula a partir de la K de Ripley del capítulo 4,
        sin hacer un mapa por cada ancho. <code>bw.scott</code> no prueba anchos: supone que las
        sedes forman una sola campana normal y aplica la fórmula del mejor ancho para esa campana.
        No tiene curva.</p>

      <p><code>bw.CvL</code> es el único que no aparta a nadie, y parte de una cuenta que se puede
        hacer de cabeza. {_KEN} tiene {ent(m3["kennedy"]["n"])} sedes en
        {n(_CK["cvl"]["area_km2"], 1)} km²: si estuvieran repartidas por igual, a cada una le
        tocarían {n(_EJ["area_por_sede_km2"], 3)} km². Con la intensidad estimada, a cada sede le
        toca \(1/\hat\lambda(x_i)\): poco si está en una zona densa, mucho si está en una rala. Si
        el mapa acierta, los trozos de todas suman el área de la ventana, y <code>bw.CvL</code>
        busca el σ con el que esa suma da los {n(_CK["cvl"]["area_km2"], 1)} km². Con σ pequeño
        cada sede se ve sola en un pico altísimo, su trozo es diminuto y la suma se queda corta
        —{n(_CK["cvl"]["suma16_km2"][0], 2)} km² con {n(_CK["cvl"]["nodos16_m"][0], 1)} m—; al abrir
        σ los picos bajan, los trozos crecen y la suma sube, sin vaivenes, hasta cruzar el área.
        La cruza hacia los {n(m3["fino"]["kennedy"]["CvL"], 0)} m; de sus
        {m3["ns_defecto"]["CvL"]} anchos por defecto, el que más se acerca es
        {firma(n(SEL_K["CvL"], 0), " m")}, y es el que devuelve.</p>

{sim("cap5-curvas", "Lo que mira cada selector",
      "Las tres curvas del criterio sobre el mismo eje de anchos, logarítmico como la rejilla de "
      "búsqueda, cada una en su franja porque cada nota se mide en su propia escala. Arriba, la de "
      "<code>bw.ppl</code>, mejor cuanto más alta. En medio, la suma de <code>bw.CvL</code> contra "
      "el área de la ventana, en gris: vale donde la cruza. Abajo, la de <code>bw.diggle</code>, "
      "mejor cuanto más baja. El punto grande de cada una es lo que devuelve su selector. La línea "
      "vertical a trazos es <code>bw.scott</code>, que no tiene curva, y la punteada, el σ mínimo que "
      "la ventana puede dibujar. Cambia de ventana y compara las formas.",
      alto=520,
      aria="Gráfico de líneas en tres franjas que comparten el eje horizontal del ancho de banda σ, en "
           f"metros y en escala logarítmica, para la ventana que marquen los botones, {_KEN} o la "
           "ciudad entera. Arriba, la curva del criterio de bw.ppl (azul) con sus anchos de búsqueda "
           "como puntos; en medio, la suma de bw.CvL (morado) y el área de la ventana como línea "
           "horizontal gris; abajo, la curva de bw.diggle (verde). Un punto grande marca en cada curva "
           "el σ que devuelve su selector, una línea vertical a trazos el de bw.scott y una punteada el "
           "σ mínimo dibujable. La lectura da los cuatro σ.")}
      <p>Las curvas dicen más que sus óptimos. La suma de <code>bw.CvL</code> cruza el área una sola
        vez: hay una respuesta, aunque con {m3["ns_defecto"]["CvL"]} anchos solo se cae cerca de
        ella. La de <code>bw.diggle</code> sobre {_KEN} es la que más enseña: baja deprisa hasta unos
        {ent(_CK["diggle"]["meseta_desde_m"])} m y desde ahí <strong>no vuelve a subir</strong>.
        Ondula, con dientes de hasta un {pct(_CK["diggle"]["meseta_pct"])} de lo que la curva baja
        desde {ent(_CK["diggle"]["caida_desde_m"])} m hasta su fondo, y al final de su intervalo, en
        {ent(_CK["diggle"]["hasta_m"])} m, queda solo un {pct(_CK["diggle"]["subida_final_pct"])}
        por encima de su fondo. Su mínimo, {firma(n(SEL_K["diggle"], 0), " m")}, es el diente más
        bajo de una sierra: el criterio apenas distingue entre {ent(_CK["diggle"]["meseta_desde_m"])}
        y {ent(_CK["diggle"]["hasta_m"])} m. Sobre la ciudad, en cambio, pasado su mínimo en
        {n(SEL_U["diggle"], 0)} m la curva sí sube: al final de su intervalo queda un
        {pct(_CC["diggle"]["subida_final_pct"])} por encima. Un selector solo elige de verdad cuando
        su curva tiene un fondo, o una cima, claro.</p>

      <p>Sobre {m1["ventana"]["nombre"]} el mayor es {firma(n(m3["kennedy"]["razon"]), " veces")}
        el menor; sobre la ciudad entera, {firma(n(m3["urbana"]["razon"]), " veces")}: sobre la
        ventana grande discrepan más.</p>

{sim("cap5-selectores", "Los cuatro selectores sobre las dos ventanas",
      "Cambia de ventana y mira dos cosas: cuánto se abre el abanico y si el orden "
      "de los cuatro se conserva. La línea marca el σ mínimo que la rejilla de "
      f"<em>esa</em> ventana puede dibujar sin mentir, tres celdas: {ent(_suelo_ken)} m "
      f"sobre {m1['ventana']['nombre']}, con celdas de {ent(m3['kennedy']['celda_m'])} m, y "
      f"{ent(_suelo_urb)} m sobre la ciudad, con celdas de {ent(m3['urbana']['celda_m'])} m. "
      f"En rojo va el selector que queda debajo: en {m1['ventana']['nombre']}, "
      f"{_bajo(m3['kennedy'])}; en la ciudad, {_bajo(m3['urbana'])}, los que el módulo 5 "
      "descarta.",
      aria="Gráfico de barras: el σ, en metros, que elige cada uno de los cuatro selectores —bw.diggle, "
           "bw.ppl, bw.CvL y bw.scott— sobre la ventana que marquen los botones, Kennedy o la ciudad "
           "entera. Una línea gris discontinua marca el σ mínimo que la rejilla de esa ventana puede "
           "dibujar; la barra que queda por debajo va en rojo y las demás en verde. La lectura da el "
           "suelo, el más estrecho, el más ancho y cuántas veces discrepan.")}
      <p>Lo que el abanico enseña no es que alguno esté mal calculado. Es que
        <strong>«el ancho óptimo» no es una propiedad del patrón</strong>: es la respuesta a una
        pregunta que hay que hacer antes, y cada selector hace una distinta. Elegir sin decir
        cuál se eligió es publicar una superficie sin decir qué se le pidió.</p>

      <h3>Dos decisiones que la llamada toma sin escribirlas</h3>

      <p>La primera ya se vio en los dos gráficos de curvas. <code>bw.ppl</code> y
        <code>bw.CvL</code> no buscan un óptimo continuo: evalúan su criterio en
        {m3["ns_defecto"]["ppl"]} anchos de una rejilla —los puntos— y devuelven el mejor de ellos. Con
        {m3["ns_fino"]}, <code>bw.ppl</code> da {n(m3["fino"]["kennedy"]["ppl"], 0)} m en
        {m1["ventana"]["nombre"]} y {n(m3["fino"]["urbana"]["ppl"], 0)} m en la ciudad, y
        <code>bw.CvL</code>, {n(m3["fino"]["kennedy"]["CvL"], 0)} y
        {n(m3["fino"]["urbana"]["CvL"], 0)} m. El cruce que la tabla sugiere —<code>bw.ppl</code>
        por encima de <code>bw.diggle</code> en {m1["ventana"]["nombre"]} y por debajo en la
        ciudad, {n(m3["urbana"]["sigmas_m"]["ppl"], 0)} m contra
        {n(m3["urbana"]["sigmas_m"]["diggle"], 0)}— es de la rejilla de búsqueda, no del dato:
        con la fina, <code>bw.ppl</code> queda por debajo en las dos. Es otra decisión que la
        llamada toma sin escribirla, y se declara con el argumento <code>ns</code>.</p>

      <p>Sobre la ciudad la rejilla se nota más. Empieza, como la de {_KEN}, en la menor
        distancia entre dos sedes que no comparten sitio, y en la ciudad esa distancia es de
        {n(_CC["busqueda"]["desde_m"], 4)} m: un poco más de un milímetro. Como los anchos de la
        rejilla crecen en proporción, {_CC["ppl"]["infinitos16"]} de los
        {m3["ns_defecto"]["ppl"]} se quedan en {n(_CC["ppl"]["infinito_hasta_m"], 1)} m o menos,
        donde la nota es menos infinito, y <code>bw.ppl</code> elige entre los que quedan: su
        {n(SEL_U["ppl"], 0)} m es uno de ellos. Y la nota de <code>bw.ppl</code> es la suma de
        logaritmos sola, la que se dibujó arriba, porque la función usa por defecto
        <code>shortcut = TRUE</code>: deja fuera el término que resta la integral del mapa.</p>

      <p>La segunda la toma la cuarta fila, que ni siquiera contesta lo mismo que las otras tres.
        <strong><code>bw.scott</code> no devuelve un ancho: devuelve dos</strong> —
        <code>sigma.x</code> y <code>sigma.y</code>—, porque la regla de referencia normal se
        aplica a cada coordenada por separado. La tabla trae el primero, que es lo que da
        <code>[1]</code>; si se le pide uno solo, <code>bw.scott(p, isotropic = TRUE)</code>
        devuelve la media geométrica de los dos —{n(m3["scott_isotropico_m"]["kennedy"], 0)} m en
        {m1["ventana"]["nombre"]} y {n(m3["scott_isotropico_m"]["urbana"], 0)} m en la ciudad—, y
        con él la razón de la ciudad sería {n(m3["razon_urbana_scott_isotropico"], 2)} en vez de
        {n(m3["urbana"]["razon"], 2)}. Sobre
        {m1["ventana"]["nombre"]}, que es casi cuadrada, los dos casi coinciden:
        {n(m3["kennedy"]["sigmas_m"]["scott"], 0)} m a lo ancho y
        {n(m3["kennedy"]["scott_y_m"], 0)} m a lo alto. Sobre la ciudad, que es larga y estrecha,
        no: {firma(n(m3["urbana"]["sigmas_m"]["scott"], 0), " m")} contra
        {firma(n(m3["urbana"]["scott_y_m"], 0), " m")}. Se dice aquí porque quien ejecute
        <code>bw.scott(p)</code> va a ver dos números y tiene que saber por qué — y porque es el
        ejemplo más limpio de lo que este módulo defiende: los cuatro no dan respuestas distintas
        a la misma pregunta, es que <strong>no se les está preguntando lo mismo</strong>.</p>

      <h3>El selector que no seleccionó</h3>

      <p>Hay un caso peor que discrepar, y es el que este módulo quiere que se sepa reconocer.
        Los tres selectores que buscan lo hacen dentro de un intervalo, y cuando el óptimo cae
        fuera de él <strong>devuelven el extremo</strong>: un número finito, con el aspecto de
        cualquier otro, que no es un óptimo sino una pared. Medidos —el segundo sobre
        <code>bw.relrisk</code>, que no es de los cuatro pero es el selector del módulo 6 y falla
        igual—: {_TOPES}.</p>

      <p>Míralo en la nota de <code>bw.ppl</code> sobre los pinos japoneses, en el gráfico de abajo.
        Sube en sus {m3["ns_defecto"]["ppl"]} anchos hasta el último: la búsqueda se detiene en
        {n(_PN["tope"], 4)}, el final de su intervalo, y devuelve ese final. Con el intervalo
        ampliado hasta {ent(_PN["ampliado"]["hasta"])}, la nota sigue subiendo, y
        <code>bw.ppl</code> devuelve {ent(_PN["ampliado"]["devuelve"])}: otra vez el final. Es como
        buscar la cima de una loma sin salir de un potrero: si al llegar a la cerca el terreno sigue
        subiendo, lo que se anota es la cerca y no la cima.</p>

{sim("cap5-pared", "La nota de bw.ppl sobre los pinos japoneses",
      f"Los {m3['ns_defecto']['ppl']} puntos son los anchos que <code>bw.ppl</code> prueba por "
      "defecto, hasta su cerca, la línea vertical a trazos; la curva sigue con el intervalo "
      f"ampliado hasta {ent(_PN['ampliado']['hasta'])}, la segunda línea. Los pinos viven en un "
      "cuadrado de lado 1, así que σ va en esa unidad y no en metros.",
      alto=260, mandos=False,
      aria="Gráfico de líneas: la nota de bw.ppl, su curva del criterio, contra el ancho de banda σ en "
           "escala logarítmica, sobre los pinos japoneses de spatstat. Los puntos son los anchos que "
           "la función prueba por defecto y suben hasta el último; una línea vertical a trazos marca el "
           "final de ese intervalo y otra el del intervalo ampliado, hasta donde la curva sigue subiendo. "
           "La lectura da lo que devuelve con cada intervalo.")}
      <p>Que la nota siga subiendo con la cerca más lejos es, en sí, la respuesta: en todo lo medido,
        para estos pinos un ancho mayor es algo mejor que el anterior, y el mapa que mejor los
        «espera» es uno casi plano, de intensidad constante. El número que devuelve
        <code>bw.ppl</code> no lo dice; lo dice la curva.</p>

      <div class="note">
        <h4>Por qué el valor de retorno no delata nada</h4>
        <p>R sí avisa —«… at right-hand end of interval», maximised o minimised según el
          selector— pero el aviso va
          a la consola y el número va a la variable. En un guion que calcula veinte cosas, el
          aviso se pierde entre los demás y el número sigue su camino hasta el mapa. Lo que sí
          lo delata es <strong>compararlo con el borde del intervalo de búsqueda</strong>:
          <code>bw.ppl</code> sobre <code>japanesepines</code> devuelve exactamente
          {n(m3["topes"][0]["sigma"], 4)}, que es la mitad de la <em>diagonal</em> de su ventana
          unitaria — y no es una casualidad geométrica: es el tope por defecto del rango, porque
          <code>bw.ppl</code> busca hasta <code>diameter(W)/2</code> y el diámetro de un cuadrado
          es su diagonal. Cada selector tiene su propio tope —el de <code>bw.relrisk</code> no
          es ese—, así que la comparación es con el borde del intervalo de <em>ese</em> selector. Un
          óptimo que coincide con el borde al último decimal no es un óptimo.</p>
        <p style="margin-bottom:0;">El ejercicio 1 del módulo 12 pide encontrar el caso entre
          doce, y es exactamente esta comprobación.</p>
      </div>

{tabs("Los cuatro selectores, y el que choca con su intervalo", R3.format(**_SUB3), PY3.format(**_SUB3))}
      <p>La consecuencia práctica llega en el módulo 5, y no es teórica: sobre la ciudad entera
        el mapa se dibuja en una rejilla que solo puede representar núcleos de al menos
        {n(m5["rejilla"]["sigma_minimo_dibujable_m"], 0)} m, así que
        <strong>{" y ".join("<code>bw." + s + "</code>" for s in m5["rejilla"]["selectores_descartados"])}
        quedan fuera</strong> — no por gusto, sino porque a esa resolución su superficie
        dibujaría la rejilla en vez del núcleo. La decisión de qué selector usar acaba tomándola,
        en parte, el presupuesto del ráster; y eso también se dice en voz alta.</p>
""" + CIERRE


# =====================================================================
# MÓDULO 4 · Corrección de borde en la KDE
# =====================================================================
R4 = '''# La comprobacion que decide: integrar la intensidad estimada sobre la
# ventana. Con Diggle devuelve n por construccion; sin corregir, pierde
# masa por el borde; con la de por defecto, da n solo en promedio, y el
# desvio dice donde caen las sedes respecto del borde.
integra &lt;- function(im) {{
  v &lt;- as.numeric(im$v); v &lt;- v[is.finite(v)]
  sum(v) * im$xstep * im$ystep
}}

s &lt;- {SIG}
con &lt;- density(p, sigma = s, dimyx = c({NY}, {NX}))                 # por defecto
sin_corr &lt;- density(p, sigma = s, dimyx = c({NY}, {NX}), edge = FALSE)   # sin corregir
dig &lt;- density(p, sigma = s, dimyx = c({NY}, {NX}), diggle = TRUE)  # Diggle

round(c(defecto = integra(con), diggle = integra(dig),
        sin_corregir = integra(sin_corr), n = npoints(p)), 4)
#&gt;      defecto       diggle sin_corregir            n
#&gt; {MASAS}

# Y lo mismo en porcentaje sobre n, que es como se lee
round(100 * (c(integra(con), integra(dig), integra(sin_corr)) / npoints(p) - 1), 4)
#&gt; [1] {PCTS}'''

PY4 = '''# Sin correccion de borde, la integral de la KDE sobre la ventana es
# exactamente la suma de e_i: la fraccion del nucleo de cada punto que
# cae DENTRO. Calcularla punto por punto explica la fuga en vez de
# medirla: los puntos del centro aportan 1, los del borde bastante menos.
def masa_dentro(px, py, sigma, W, paso):
    x0, y0, x1, y1 = W.bounds
    gx, gy = np.meshgrid(np.arange(x0, x1 + paso, paso), np.arange(y0, y1 + paso, paso))
    dentro = gpd.GeoSeries(gpd.points_from_xy(gx.ravel(), gy.ravel())).within(W).to_numpy()
    gx, gy = gx.ravel()[dentro], gy.ravel()[dentro]
    e = np.empty(len(px))
    for i in range(len(px)):
        d2 = (gx - px[i]) ** 2 + (gy - py[i]) ** 2
        e[i] = np.exp(-d2 / (2 * sigma ** 2)).sum() * paso * paso / (2 * np.pi * sigma ** 2)
    return e

e = masa_dentro(px, py, 800.0, W, 200.0)
print(round(float(e.sum()), 2), round(float(e.min()), 4), int((e &lt; 0.25).sum()))
#&gt; 224.07 0.2319 1'''

_SUB4 = dict(
    SIG=ent(m4["sigmas_m"][-1]),
    NX=str(FAM["nx"]), NY=str(FAM["ny"]),
    MASAS=" ".join(n(v, 4) for v in (m4["tabla"][-1]["masa_defecto"],
                                     m4["tabla"][-1]["masa_diggle"],
                                     m4["tabla"][-1]["masa_sin_corregir"],
                                     m4["n"])),
    PCTS=" ".join(n(v, 4) for v in (m4["tabla"][-1]["exceso_defecto_pct"],
                                    m4["tabla"][-1]["error_diggle_pct"],
                                    m4["tabla"][-1]["fuga_sin_corregir_pct"])))

_c = m4["coste_segundos"]

MOD4 = cabecera(
    4, "Corrección de borde en la KDE", "Edge correction for kernel intensity",
    "Ver qué hace la corrección de borde —no cuánto cuesta— y descubrir que hay "
    "tres comportamientos donde parecía haber dos.") + f"""
      <p>El módulo 1 dejó el divisor $e(u)$ apuntado y sin explicar. Toca ahora, y conviene
        empezar por qué problema resuelve: el núcleo de un punto pegado al borde
        <strong>se sale de la ventana</strong>, y la masa que se sale no la recoge nadie. Sin
        hacer nada, el estimador se queda corto justo en el perímetro, que suele ser donde más
        se mira.</p>

      <p>La comprobación que lo decide no es visual. Si $\\hat\\lambda$ estima la intensidad,
        su integral sobre la ventana tiene que devolver el número de puntos:</p>

      <div class="formula">
        $$\\int_W \\hat\\lambda(u)\\,du \;=\; n$$
      </div>

      <p>Con la corrección de Diggle es una identidad; con la de por defecto solo se cumple en
        promedio, si las sedes estuvieran repartidas al azar; sin corregir, la masa que se escapa
        por el borde no vuelve. Por eso sirve de prueba: el desvío dice qué conserva cada
        corrección. Medida sobre
        {m1["ventana"]["nombre"]} a tres anchos, aparecieron <strong>tres</strong>
        comportamientos donde la ayuda de <code>density.ppp</code> habla de dos maneras de
        corregir.</p>

      <table class="tabla-datos">
        <caption>La integral de la intensidad estimada sobre la ventana, contra
          n = {ent(m4["n"])} sedes</caption>
        <thead><tr><th scope="col">σ</th>
          <th scope="col">Sin corregir</th><th scope="col">Por defecto</th>
          <th scope="col">Con <code>diggle = TRUE</code></th></tr></thead>
        <tbody>
""" + "".join(
    fila(f'{ent(f["sigma_m"])} m',
         f'{n(f["masa_sin_corregir"], 2)} ({n(f["fuga_sin_corregir_pct"], 2)} %)',
         f'{n(f["masa_defecto"], 2)} (+{n(f["exceso_defecto_pct"], 2)} %)',
         f'{n(f["masa_diggle"], 2)} ({n(f["error_diggle_pct"], 4)} %)')
    for f in m4["tabla"]) + f"""        </tbody>
      </table>

      <p>Sin corregir, <strong>la masa se escapa</strong>, y cada vez más al abrir el núcleo:
        de {n(m4["tabla"][0]["fuga_sin_corregir_pct"], 2)} % a
        {firma(n(m4["tabla"][-1]["fuga_sin_corregir_pct"], 2), " %")}. Con la corrección que
        <code>density.ppp</code> aplica sin pedírsela, <strong>en estas sedes la masa se
        pasa</strong>, y también crece con σ. Y con <code>diggle = TRUE</code> la integral
        devuelve n clavado a cualquier ancho.</p>

      <p>Conviene no leer de ahí una ley. Que la masa se pase no es una propiedad del método
        sino de estas sedes: esa corrección divide cada sitio $u$ por $e(u)$, y el total sale por
        encima o por debajo de n según a qué distancia del borde caigan los puntos. Una sede
        pegada al borde aporta a la integral menos de 1; una a uno y medio o dos anchos de él, más de 1.
        Con estas sedes sobra; con otras posiciones podría quedarse corta. La animación de abajo
        lo deja ver con los diecinueve puntos inventados del módulo 1: mueve una sede hacia el
        borde y mira cuánto aporta con cada corrección.</p>

{nucleo3d_html("cap5-nucleo3d-borde", "Lo que se escapa por el borde, en tres dimensiones",
      "Cuatro pasos: una loma que se sale de la ventana, la suma sin corregir y las dos correcciones. "
      "Arrastra una sede hacia el borde o una esquina, ensancha σ y compara lo que aporta con cada "
      "corrección; con «Reproducir» la animación recorre los cuatro pasos sola.", "borde")}
      <p>Dos cosas para llevarse. La primera: cada una de las tres superficies, sola, parece
        razonable; lo que las separa se ve al ponerlas sobre la red gris de la que no se corrige
        y, mejor, se mide integrando contra n. La segunda: las dos correcciones no se distinguen
        por el divisor sino por dónde se evalúa, y el recuadro de abajo lo dice entero.</p>

      <div class="note">
        <h4>Por qué solo una de las tres conserva el conteo</h4>
        <p>Las dos correcciones dividen por la misma cosa —la fracción del núcleo que cae dentro
          de la ventana— pero <strong>la evalúan en sitios distintos</strong>. La de por defecto
          divide en el punto <em>donde se estima</em>, $u$; la de Diggle, en el punto
          <em>donde está el dato</em>, $x_i$. Con la segunda cada punto aporta exactamente 1 a
          la integral, así que el total es n por construcción. Las dos están publicadas y las
          dos son legítimas; solo una conserva el conteo, y no es la que sale sin pedirla. Y las
          dos llevan el nombre de Diggle: la de por defecto es la que describió en 1985; la que
          activa <code>diggle = TRUE</code> es la mejorada de Jones (1993), que Diggle recoge en
          2010. Aquí, como en la llamada, «la de Diggle» es la segunda.</p>
        <p style="margin-bottom:0;">Ninguna de las tres se distingue mirando el mapa de calor:
          las tres salen plausibles. Es el modo de fallo de siempre — la operación que devuelve
          algo creíble en vez de fallar.</p>
      </div>

{sim("cap5-borde", "Las tres correcciones, y lo que le hacen a la masa",
      "Los tres anchos van en el eje y los dos botones cambian lo que se mide: la masa "
      "integrada contra n, o su desviación en tanto por ciento. Lo que interesa no es "
      "cuál barra está más alta, sino que las dos desviaciones crecen con σ: el problema "
      "del borde no es un detalle fijo, escala con el núcleo.",
      aria="Gráfico de barras agrupadas, un grupo por ancho de banda σ, con tres barras: sin corregir en "
           "rojo, la corrección por defecto en naranja y diggle = TRUE en verde. En la primera vista miden "
           "la integral de la intensidad sobre la ventana, desde cero y con una línea gris discontinua en n, "
           "el número de sedes; en la segunda, cuánto se aparta cada una de n, en tanto por ciento. Sin "
           "corregir se queda corta, la de por defecto se pasa y la de Diggle cae en n, y las dos "
           "desviaciones crecen con σ.")}
      <p>Entre no corregir y corregir por defecto hay
        {firma(n(m4["horquilla_pct"]), " puntos porcentuales")} a σ =
        {ent(m4["sigmas_m"][-1])} m. Y la horquilla también se ve en el pico del mapa: sin
        corregir, la intensidad máxima baja de {n(m4["tabla"][-1]["max_km2_defecto"], 2)} a
        {n(m4["tabla"][-1]["max_km2_sin_corregir"], 2)} sedes por km².</p>

{tabs("La integral que tiene que dar n", R4.format(**_SUB4), PY4.format(**_SUB4))}
      <p>La columna de Python no traduce la llamada: calcula punto por punto qué fracción de su
        núcleo cae dentro de la ventana y las suma, que es exactamente lo que vale la integral
        sin corregir. Los dos caminos coinciden en sus tres primeras cifras —son dos
        discretizaciones de la misma integral, y el bloque publica las dos—, y el de Python enseña
        de paso lo que la cifra global esconde: hay una sede —una sola, la última cifra del
        bloque— cuyo núcleo pierde más de las tres cuartas partes de su masa por el borde.</p>

      <h3>Y una palabra que aquí significa otra cosa</h3>

      <p>El capítulo 4 dedicó un módulo entero a la corrección de borde de K, y allí la decisión
        fue cara: la isotrópica costaba <strong>555 veces</strong> la de traslación sobre esta
        misma ciudad, y hubo que elegir declarándolo. Aquí las tres son del mismo orden,
        centésimas de segundo sobre {m1["ventana"]["nombre"]} —{n(_c["defecto"], 3)} s por
        defecto, {n(_c["sin_corregir"], 3)} s sin corregir y {n(_c["diggle"], 3)} s con Diggle,
        medidas una vez en la máquina del curso— porque <strong>la KDE se paga por píxel y no por
        perímetro</strong>.</p>

      <p>La misma expresión, «corrección de borde», nombra una operación gratis y una carísima
        según qué se esté estimando. No hay aquí nada que elegir por precio: solo por lo que
        cada una conserva. Y el módulo 11 traerá el caso opuesto —una llamada que
        <em>elige la corrección por ti</em>, la más cara, sin mencionarla.</p>
""" + CIERRE

# =====================================================================
# MÓDULO 5 · La KDE como mapa de calor
#
# LA DECISIÓN 2 DE LA FASE 3 SE REVIERTE AQUÍ, Y POR ESCRITO.
# El caso trabajado de `Demirel et al. (2026)` entraba en este módulo con
# una dependencia declarada: hacía falta su fuente delante. No llegó —el
# precálculo la publica como `caso_demirel: null`— así que el módulo se
# escribe con el hilo colombiano, que es lo que la propia decisión
# preveía. D10 no admite cifras que no se puedan leer en su origen, y un
# caso trabajado citado de memoria es exactamente eso.
# =====================================================================
R5 = '''library(spatstat)

v_urb &lt;- st_read(&quot;datos/procesado/bogota_ventana_urbana.gpkg&quot;, quiet = TRUE)
s11   &lt;- st_read(&quot;datos/procesado/bogota_colegios_saber11.gpkg&quot;, quiet = TRUE)

WU &lt;- as.owin(st_geometry(st_union(v_urb)))
pu &lt;- ppp(xy[, 1], xy[, 2], window = WU)
en &lt;- inside.owin(xy[, 1], xy[, 2], WU)
c11 &lt;- en &amp; !is.na(s11$s11_n)
p11 &lt;- ppp(st_coordinates(s11)[c11, 1], st_coordinates(s11)[c11, 2], window = WU)

# TRES MAPAS QUE NO SON EL MISMO MAPA. El tercero pesa cada sede por sus
# evaluados: `weights` cambia lo que la superficie cuenta, no como se ve.
# El sigma NO se escribe: lo elige bw.CvL, que es el mas estrecho de los
# cuatro selectores que esta rejilla puede dibujar sin mentir.
sg &lt;- as.numeric(bw.CvL(pu))
round(sg, 4)
#&gt; [1] {SIG}

d &lt;- c({NY}, {NX})
k_of &lt;- density(pu,  sigma = sg, dimyx = d, diggle = TRUE)
k_11 &lt;- density(p11, sigma = sg, dimyx = d, diggle = TRUE)
k_es &lt;- density(p11, sigma = sg, dimyx = d, diggle = TRUE,
                weights = s11$s11_n[c11])

round(c(oferta = max(k_of), grado11 = max(k_11), evaluados = max(k_es)) * 1e6, 4)
#&gt;    oferta   grado11 evaluados
#&gt; {MAXS}

# Y cuanto se parecen entre si, que es lo que dice si la distincion
# es pedante o es el modulo
dentro &lt;- is.finite(as.numeric(k_of$v))
vu &lt;- function(im) as.numeric(im$v)[dentro]
round(c(of_11 = cor(vu(k_of), vu(k_11)), of_ev = cor(vu(k_of), vu(k_es)),
        c11_ev = cor(vu(k_11), vu(k_es))), 4)
#&gt;  of_11  of_ev c11_ev
#&gt; {CORS}'''

PY5 = '''# Lo primero no necesita ningun estimador: cuantas sedes hay, cuantas
# tienen grado 11 y cuantos estudiantes presentaron. Media capa se cae
# entre la primera cifra y la segunda, y esa mitad es la que convierte
# un mapa de oferta en uno de bachillerato sin cambiar el titulo.
print(len(urb), int(urb.s11_n.notna().sum()), int(urb.s11_n.sum()))
#&gt; {N} {N11} {TOT}
print(round(100 * urb.s11_n.notna().mean(), 4))
#&gt; {PCT}

# La maquinaria de la ciudad, una vez: rejilla, mascara y el divisor de
# borde e(u). Es el mismo binado y la misma convolucion del modulo 2, con
# la ventana urbana en vez de la de Kennedy.
WU = gpd.read_file(&quot;datos/procesado/bogota_ventana_urbana.gpkg&quot;).geometry.union_all()
NX, NY, SIG = {NX}, {NY}, {SIG_LARGO}
X0, Y0, X1, Y1 = WU.bounds
DX, DY = (X1 - X0) / NX, (Y1 - Y0) / NY
GX, GY = np.meshgrid(X0 + (np.arange(NX) + 0.5) * DX, Y0 + (np.arange(NY) + 0.5) * DY)
MASK = gpd.GeoSeries(gpd.points_from_xy(GX.ravel(), GY.ravel())).within(WU).to_numpy().reshape(NY, NX)
_rx, _ry = int(np.ceil(4 * SIG / DX)), int(np.ceil(4 * SIG / DY))
_kx, _ky = np.arange(-_rx, _rx + 1) * DX, np.arange(-_ry, _ry + 1) * DY
NUC = np.exp(-(_kx[None, :] ** 2 + _ky[:, None] ** 2) / (2 * SIG ** 2)) / (2 * np.pi * SIG ** 2)
BORDE = fftconvolve(MASK.astype(float), NUC, mode=&quot;same&quot;) * DX * DY

# La correccion de Diggle, como `diggle = TRUE` en el bloque de R: cada
# punto se divide por e(x_i), el borde EN EL DATO, antes de suavizar. Con
# la de por defecto (dividir la superficie por e(u)) las correlaciones
# saldrian 0.9391, 0.8555 y 0.9155: no es otra discretizacion, es otra
# correccion de borde, la del modulo 4.
def kde_ciudad(px, py, w=None, diggle=True):
    ix = np.clip(((px - X0) / DX).astype(int), 0, NX - 1)
    iy = np.clip(((py - Y0) / DY).astype(int), 0, NY - 1)
    peso = np.ones(len(px)) if w is None else np.asarray(w, float)
    if diggle:
        peso = peso / np.maximum(BORDE[iy, ix], 1e-300)
    c = np.zeros((NY, NX))
    np.add.at(c, (iy, ix), peso)
    z = fftconvolve(c, NUC, mode=&quot;same&quot;)
    if not diggle:                       # la de por defecto: e(u), donde se estima
        z = z / np.maximum(BORDE, 1e-300)
    return np.where(MASK, z, np.nan)

# Las tres superficies y cuanto se parecen: las mismas cifras que R. Se
# parecen mucho y no son iguales, y la pareja que menos se parece es
# edificios contra gente.
ok11 = urb.s11_n.notna().to_numpy()
UX, UY = urb.x.to_numpy(), urb.y.to_numpy()
z_of = kde_ciudad(UX, UY)
z_11 = kde_ciudad(UX[ok11], UY[ok11])
z_es = kde_ciudad(UX[ok11], UY[ok11], urb.s11_n.to_numpy()[ok11])
print([round(float(np.corrcoef(a[MASK], b[MASK])[0, 1]), 4)
       for a, b in ((z_of, z_11), (z_of, z_es), (z_11, z_es))])
#&gt; [{CORS_PY}]

# Y la identidad que hace honesto al tercer mapa: con Diggle, la superficie
# pesada integra exactamente los evaluados
print(int(round(float(np.nansum(z_es) * DX * DY))), int(round(float(urb.s11_n.sum()))))
#&gt; {TOT} {TOT}'''

_SUB5 = dict(
    SIG=n(m5["sigma_m"], 4), SIG_LARGO=n(m5["sigma_m"], 10),
    NX=str(m5["rejilla"]["nx"]), NY=str(m5["rejilla"]["ny"]),
    MAXS=" ".join(n(m5["capas"][k]["max_km2"], 4)
                  for k in ("oferta", "grado_11", "estudiantes")),
    CORS=" ".join(n(m5[k], 4) for k in ("cor_oferta_grado11", "cor_oferta_estudiantes",
                                        "cor_grado11_estudiantes")),
    N=ent_codigo(m5["capas"]["oferta"]["n"]),
    N11=ent_codigo(m5["capas"]["grado_11"]["n"]),
    TOT=ent_codigo(m5["capas"]["estudiantes"]["total"]),
    PCT=n(m5["capas"]["grado_11"]["pct_de_las_sedes"], 4),
    CORS_PY=", ".join(n(m5[k], 4) for k in ("cor_oferta_grado11", "cor_oferta_estudiantes",
                                            "cor_grado11_estudiantes")))

_desc = " y ".join(f'<code>bw.{s}</code>' for s in m5["rejilla"]["selectores_descartados"])

MOD5 = cabecera(
    5, "La KDE como mapa de calor", "Kernel intensity as a heat map",
    "Distinguir tres mapas que se parecen mucho y no dicen lo mismo, y no dejar "
    "que ninguno se llame «la demanda» sin haberlo decidido.") + f"""
      <p>Hasta aquí la superficie ha sido un objeto técnico. En cuanto sale de la pantalla y
        entra en un informe pasa a ser <strong>un mapa de calor</strong>, y con eso se le
        atribuye un significado que el estimador no tiene: la gente lee «aquí hay más» y
        entiende «aquí hace falta más», o al revés, según el mapa.</p>

      <p>Este módulo trabaja el paso de una cosa a la otra con el hilo colombiano, y su ejercicio
        central es que <strong>tres mapas casi idénticos responden a tres preguntas
        distintas</strong>.</p>

      <div class="tip-box">
        <h4>Una decisión revertida, y se dice</h4>
        <p style="margin-bottom:0;">Este módulo iba a llevar un caso trabajado de la literatura
          reciente sobre localización de servicios educativos. La decisión se tomó
          <strong>con una dependencia declarada</strong>: hacía falta la fuente delante para
          poder leer sus cifras en su origen. La fuente no llegó, así que el caso no se escribe
          — y la decisión se revierte aquí, por escrito, en vez de quedarse el título y
          rellenarlo de memoria. Es la misma regla que sostiene todo el material: ninguna cifra
          que no se pueda comprobar en su origen.</p>
      </div>

      <h3>Tres mapas que no son el mismo mapa</h3>

      <table class="tabla-datos">
        <caption>Las tres capas sobre la ciudad, con σ = {n(m5["sigma_m"], 0)} m</caption>
        <thead><tr><th scope="col">Mapa</th><th scope="col">Qué cuenta</th>
          <th scope="col">Unidades</th><th scope="col">Máximo por km²</th></tr></thead>
        <tbody>
{fila("Oferta", "todas las sedes educativas", f'{ent(m5["capas"]["oferta"]["n"])} sedes', n(m5["capas"]["oferta"]["max_km2"], 2))}{fila("Bachillerato", "solo las sedes con grado 11", f'{ent(m5["capas"]["grado_11"]["n"])} sedes ({n(m5["capas"]["grado_11"]["pct_de_las_sedes"], 1)} %)', n(m5["capas"]["grado_11"]["max_km2"], 2))}{fila("Estudiantes", "las mismas sedes, pesadas por sus evaluados", f'{ent(m5["capas"]["estudiantes"]["total"])} evaluados', n(m5["capas"]["estudiantes"]["max_km2"], 2))}        </tbody>
      </table>

      <p>Entre el primero y el segundo se cae <strong>media capa</strong>: una sede de primaria
        no tiene undécimo, así que solo entra el
        {n(m5["capas"]["grado_11"]["pct_de_las_sedes"], 1)} % de las sedes. Pesar por Saber 11 sin decir esto convertiría un mapa de oferta en uno
        de bachillerato <em>sin que el título cambiara</em>. Y el tercero cuenta personas y no
        edificios: su unidad ya no es «sedes por km²».</p>

      <p>Los tres se parecen —correlacionan
        {n(m5["cor_oferta_grado11"], 3)}, {n(m5["cor_oferta_estudiantes"], 3)} y
        {n(m5["cor_grado11_estudiantes"], 3)} entre sí— y por eso la distinción no es pedante:
        <strong>si correlacionaran 1 daría igual cuál se publica, y no correlacionan 1</strong>.
        La menor de las tres es justo la que enfrenta edificios contra estudiantes.</p>

{mapa_html("cap5-oferta", "Oferta: intensidad de sedes educativas en la ciudad")}
      <p class="pie-figura">La rejilla es de {m5["rejilla"]["nx"]} × {m5["rejilla"]["ny"]} celdas
        y cada celda mide {n(m5["rejilla"]["celda_m"], 0)} m, así que el σ más estrecho que este
        mapa puede dibujar honestamente es {n(m5["rejilla"]["sigma_minimo_dibujable_m"], 0)} m
        —tres celdas—. Eso <strong>descarta {_desc}</strong>, que piden menos, y deja el mapa con
        <code>bw.{m5["sigma_selector"]}</code>: {n(m5["sigma_m"], 0)} m. La resolución no es un
        detalle de presentación; aquí ha elegido selector.</p>

{mapa_html("cap5-bachillerato", "Bachillerato: las sedes con grado 11, sin pesar")}
      <p class="pie-figura">Del mapa de arriba a este cambia una sola cosa: se quedan las
        {ent(m5["capas"]["grado_11"]["n"])} sedes con grado 11 y se caen las demás. El mismo σ, la
        misma rejilla, y cada sede sigue siendo un punto.</p>

{mapa_html("cap5-estudiantes", "Estudiantes: las sedes con grado 11, pesadas por sus evaluados")}
      <p class="pie-figura">Y de ese a este, otra sola cosa: las mismas
        {ent(m5["capas"]["grado_11"]["n"])} sedes, pero cada una pesa por sus evaluados en Saber 11
        en vez de por uno. Así cada pareja de mapas vecinos difiere en una operación —quitar la
        primaria, pesar por estudiantes— y se ve cuál mueve qué. Donde las manchas de los dos
        últimos no coinciden es donde el edificio y el estudiante dejan de ser la misma cosa.</p>

{sim("cap5-capas", "Las tres capas, y cuánto se parecen",
      "Las barras son el máximo de cada superficie —en su propia unidad, que por eso "
      "van en escala logarítmica— y la lectura trae la correlación de la capa elegida con "
      "las otras dos. Cambia de capa y mira cuál es la pareja que menos se parece.",
      aria="Gráfico de barras en escala logarítmica: el máximo por km² de cada una de las tres superficies "
           "de la ciudad —la oferta (todas las sedes), el bachillerato (las sedes con grado 11) y los "
           "estudiantes (los evaluados en Saber 11)—. La barra de la capa elegida con los botones va en "
           "naranja y las otras dos en verde; la lectura da cuántos puntos entran, su unidad y su "
           "correlación con las otras dos.")}
      <p>Ninguno de los tres es «el mapa de la demanda». El primero dice dónde hay colegio, el
        segundo dónde hay bachillerato y el tercero dónde están los estudiantes que ya lo cursan
        —que no es lo mismo que dónde <em>haría falta</em> que lo hubiera, porque un estudiante
        cuenta donde estudia, no donde vive—. <strong>Llamar «demanda» a cualquiera de los tres
        es una decisión, no una descripción</strong>, y este material la escribe en vez de
        dejarla en el título de la figura.</p>

{tabs("Las tres capas, y qué cambia entre ellas", R5.format(**_SUB5), PY5.format(**_SUB5))}
      <p>La comprobación que hace honesto el tercero está en el precálculo y no en el mapa: la
        KDE pesada integra <strong>la suma de los pesos</strong>, no el número de puntos, así que
        su integral sobre la ciudad tiene que dar los
        {ent(m5["capas"]["estudiantes"]["total"])} evaluados. Es la identidad del módulo 4 con
        pesos, y es lo que dice que la superficie cuenta estudiantes.</p>
""" + CIERRE


# =====================================================================
# MÓDULO 6 · Intensidad relativa y riesgo relativo
# =====================================================================
R6 = '''# EL CANONICO PRIMERO, PORQUE ES EL QUE SE PUEDE CONTRASTAR CON EL LIBRO.
# `chorley`: casos de laringe contra CONTROLES DE PULMON —no poblacion
# sana—, elegidos asi para que la geografia del tabaco no se cuele en el
# cociente. Esa eleccion es la mitad del metodo.
data(chorley)
table(marks(chorley))
#&gt; larynx   lung
#&gt;     {CASOS}    {CTRL}

# `relrisk` DEVUELVE LA PROBABILIDAD DEL SEGUNDO NIVEL DEL FACTOR, y los
# niveles se ordenan alfabeticamente: sin tocar nada, el mapa es
# P(pulmon) —los controles— y no P(laringe). Se fija el orden.
ch &lt;- chorley
marks(ch) &lt;- factor(as.character(marks(chorley)), levels = c(&quot;lung&quot;, &quot;larynx&quot;))
rr &lt;- relrisk(ch, sigma = {SIG_CH})
v &lt;- as.numeric(rr$v); v &lt;- v[is.finite(v)]

round(c(mediana = median(v), global = mean(marks(ch) == &quot;larynx&quot;),
        maxima = max(v)), 4)
#&gt; mediana  global  maxima
#&gt;  {CH}

# BOGOTA, CON EL ORDEN FIJADO. Y LA REJILLA TAMBIEN SE PASA: sin `dimyx`,
# relrisk parte la CAJA en 128 x 128, como density, y la caja de Bogota es
# alta. Las celdas no salen cuadradas, y en la vertical sigma no llega a
# las tres celdas del modulo 2.
sector &lt;- ifelse(cole$sector[en] == &quot;Oficial&quot;, &quot;oficial&quot;, &quot;privado&quot;)
p_fij &lt;- ppp(xy[en, 1], xy[en, 2], window = WU,
             marks = factor(sector, levels = c(&quot;privado&quot;, &quot;oficial&quot;)))
r128 &lt;- relrisk(p_fij, sigma = sg)
round(c(ancho = r128$xstep, alto = r128$ystep, celdas = sg / r128$ystep), 1)
#&gt;  ancho   alto celdas
#&gt;  {R128}

# Con la de los tres mapas del modulo 5 (`d`), la regla se cumple en los
# dos lados de la celda, y estas son las cifras que publica el modulo.
rb &lt;- relrisk(p_fij, sigma = sg, dimyx = d)
vb &lt;- as.numeric(rb$v); vb &lt;- vb[is.finite(vb)]
round(c(celdas = sg / max(rb$xstep, rb$ystep), global = mean(sector == &quot;oficial&quot;),
        mediana = median(vb), mayoria = 100 * mean(vb &gt; 0.5)), 4)
#&gt;  celdas  global mediana mayoria
#&gt; {RB}

# Y LA GUARDA QUE CAZA EL MAPA AL REVES, aplicada a los dos de Bogota:
# donde el mapa es maximo, los 50 vecinos mas proximos tienen que ser
# oficiales MAS que en toda la ciudad. No mira los niveles: mira el dato.
# Y el maximo puede ser una MESETA —P = 1 en todo pixel sin una oficial a
# la vista del nucleo—: entonces no es un sitio, y se miran todos.
orienta &lt;- function(im, p, nivel, k = 50) {{
  v &lt;- as.matrix(im$v)
  ij &lt;- which(v &gt;= max(v, na.rm = TRUE) - 1e-9, arr.ind = TRUE)
  fr &lt;- apply(ij, 1, function(r) {{
    d2 &lt;- (p$x - im$xcol[r[2]])^2 + (p$y - im$yrow[r[1]])^2
    mean(marks(p)[order(d2)[1:k]] == nivel)
  }})
  c(pixeles = nrow(ij), min = min(fr), max = max(fr))
}}
p_def &lt;- ppp(xy[en, 1], xy[en, 2], window = WU, marks = factor(sector))
rbind(defecto = orienta(relrisk(p_def, sigma = sg, dimyx = d), p_def, &quot;oficial&quot;),
      fijado  = orienta(rb, p_fij, &quot;oficial&quot;))
#&gt;         pixeles  min  max
#&gt; {GUARDA_DEF}
#&gt; {GUARDA_FIJ}'''

PY6 = '''# La proporcion de tipo es un cociente entre la intensidad de un tipo y
# la de los dos juntos, sobre la misma ventana, y se reconstruye con la KDE
# que ya esta escrita: nada nuevo salvo dividir. Aqui, sobre Bogota,
# P(oficial). Con la correccion de borde POR DEFECTO, como relrisk, y en
# la rejilla de la ciudad, la que el bloque de R le pasa con `dimyx`: las
# dos medianas coinciden a cuatro decimales.
of = (urb.sector == &quot;Oficial&quot;).to_numpy()
z_ofi = kde_ciudad(UX[of], UY[of], diggle=False)
z_pri = kde_ciudad(UX[~of], UY[~of], diggle=False)
p_of = z_ofi / (z_ofi + z_pri)

print(round(float(np.nanmedian(p_of)), 4), round(float(of.mean()), 4))
#&gt; 0.309 {PROP}

# La correccion de borde por defecto SE VA en el cociente: numerador y
# denominador se dividen por el mismo e(u). La de Diggle no se cancela:
# cada sede se divide por su propio e(x_i). Por eso relrisk usa la de por
# defecto, y un mapa de proporcion es mas robusto que los dos de los que sale.
print(round(float(np.nanmax(p_of)), 4), int(of.sum()), int((~of).sum()))
#&gt; 0.9999 {OFI} {PRI}'''

def _fila_guarda(nombre, g):
    """Una fila de la tabla que imprime `rbind(...)` en el bloque de R."""
    return (f"{nombre} {ent_codigo(g['pixeles']):>7} {float(g['min']):.2f} {float(g['max']):.2f}")


_SUB6 = dict(
    SIG_CH=ent(m6["chorley"]["sigma"]),
    CASOS=ent(m6["chorley"]["casos"]),
    CTRL=ent(m6["chorley"]["controles"]),
    CH=" ".join(n(v, 4) for v in (m6["chorley"]["p_mediana"],
                                  m6["chorley"]["prop_global"],
                                  m6["chorley"]["p_max"])),
    PROP=n(m6["bogota"]["prop_global"], 4),
    R128=" ".join(n(v, 1) for v in (m6["bogota"]["rejilla_por_defecto"]["celda_x_m"],
                                    m6["bogota"]["rejilla_por_defecto"]["celda_y_m"],
                                    m6["bogota"]["rejilla_por_defecto"]["celdas_por_sigma"])),
    RB=" ".join(n(v, 4) for v in (m6["bogota"]["rejilla"]["celdas_por_sigma"],
                                  m6["bogota"]["prop_global"],
                                  m6["bogota"]["p_mediana"],
                                  m6["bogota"]["pct_area_mayoria"])),
    # Una fracción de 50 vecinos es múltiplo de 0.02: con dos decimales es
    # exacta y es como la imprime R (0.04, no 0.0400).
    GUARDA_DEF=_fila_guarda("defecto", m6["bogota"]["guarda"]["defecto"]),
    GUARDA_FIJ=_fila_guarda("fijado ", m6["bogota"]["guarda"]["fijado"]),
    OFI=ent_codigo(m6["bogota"]["oficiales"]),
    PRI=ent_codigo(m6["bogota"]["privadas"]))

_ch, _bg = m6["chorley"], m6["bogota"]
_rd = _bg["rejilla_por_defecto"]

MOD6 = cabecera(
    6, "Intensidad relativa", "Relative risk and relative intensity",
    "Estimar un cociente de intensidades, leerlo con la palabra correcta y montar "
    "la guarda que impide publicarlo del revés.") + f"""
      <p>Todo lo anterior estima <em>una</em> intensidad. Muchas preguntas reales no van de
        cuántos hay, sino de <strong>qué proporción</strong>: dónde pesan más los casos que los
        controles, dónde pesa más lo público que lo privado. Eso se contesta comparando
        <strong>dos intensidades</strong> estimadas sobre la misma ventana y con el mismo ancho, y
        la comparación se puede escribir de dos maneras.</p>

      <div class="formula">
        $$\\hat p(u) \;=\; \\frac{{\\hat\\lambda_1(u)}}{{\\hat\\lambda_1(u) + \\hat\\lambda_0(u)}}$$
      </div>

      <p>La de arriba es la <strong>probabilidad de caso</strong>: dado que en $u$ hay un evento,
        con qué probabilidad es del tipo 1. La otra es el <strong>riesgo relativo</strong>
        propiamente dicho, que sí es un <strong>cociente de dos intensidades</strong> —
        $\\hat r(u) = \\hat\\lambda_1(u) / \\hat\\lambda_0(u)$—: cuántas veces
        más denso está el tipo 1 que el 0. Llevan la misma información —una es
        $\\hat r/(1+\\hat r)$ de la otra— pero no la misma escala: la probabilidad vive entre 0 y 1
        y el riesgo relativo entre 0 e infinito. <code>relrisk</code> devuelve la primera salvo
        que se le pida <code>relative = TRUE</code>, y este material publica la primera porque
        tiene tope y se puede pintar con una escala fija.</p>

      <p>La forma tiene una ventaja que no es evidente: <strong>la corrección de borde por
        defecto del módulo 4 se cancela</strong>. Numerador y denominador se dividen por el mismo
        e(u), el del sitio donde se estima, así que un mapa de proporción es más robusto que
        cualquiera de los dos mapas de los que sale. Con la de Diggle no pasa: cada dato se
        divide por su propio e(x<sub>i</sub>), y las dos intensidades del cociente llevan
        correcciones distintas. Por eso <code>relrisk</code> usa la de por defecto.</p>

      <h3>El caso canónico, con los controles bien nombrados</h3>

      <p>El casos-controles de Diggle son {firma(ent(_ch["casos"]), " casos de laringe")} contra
        {firma(ent(_ch["controles"]), " controles")}, y lo que hace que el ejemplo enseñe es qué
        son los controles: <strong>{_ch["que_son_los_controles"]}</strong>.
        Se eligieron así para que la geografía del tabaco esté en los dos grupos y se vaya en el
        cociente. Cambiar los controles cambia lo que el mapa significa, y esa decisión es la
        mitad del método.</p>

      <p>La proporción global de casos es {n(_ch["prop_global"], 4)} y la mediana de la
        superficie, {n(_ch["p_mediana"], 4)}. Su máximo llega a {n(_ch["p_max"], 4)}, y es tentador
        leerlo como un sitio donde uno de cada tres cánceres es de laringe. <strong>No se lee como
        un sitio</strong>: ese máximo cae a {n(_ch["maximo_dist_borde_m"], 0)} m del borde de la
        ventana y no tiene un solo punto —caso ni control— a menos de
        {n(_ch["maximo_radio_km"], 0)} km, dos anchos de banda. Allí las dos intensidades son colas
        casi nulas de sus núcleos, y su cociente no mide nada. El máximo de una proporción se
        publica con los datos que tiene alrededor; el módulo 7 vuelve sobre esto con
        <code>rhohat</code>, cuyo titular es casi siempre su cola.</p>

      <div class="note">
        <h4>La trampa que casi publica este módulo al revés</h4>
        <p><code>relrisk</code> devuelve la probabilidad del <strong>segundo nivel</strong> del
          factor de marcas, y los niveles se ordenan alfabéticamente. Con
          <code>larynx, lung</code>, el mapa que sale sin tocar nada es
          <strong>P(pulmón)</strong> —los controles—; con <code>oficial, privado</code>, es
          P(privado). La primera versión de este módulo tituló su mapa «proporción de sedes
          oficiales», comparó su mediana contra la proporción de oficiales y sacó una conclusión
          sobre dónde está lo público. Todo corría, ninguna comprobación fallaba y la afirmación
          era la contraria de la cierta.</p>
        <p style="margin-bottom:0;">Se arregla de dos formas <em>a la vez</em>, porque una sola
          no basta: se fija el orden de niveles, y se <strong>comprueba la orientación contra el
          dato</strong> —donde el mapa dice que la proporción es máxima, la proporción de ese
          tipo entre los vecinos tiene que superar la global—. Medido: en el máximo de <code>chorley</code> el
          {pct(100 * _ch["orientacion_verificada"], 0)} de los cincuenta vecinos son casos, sobre
          una proporción global de {pct(100 * _ch["prop_global"], 1)}; en el de Bogotá, el
          {pct(100 * _bg["orientacion_verificada"], 0)} son oficiales. Esa segunda guarda es la
          que habría cazado el defecto, y sobrevive a que alguien reordene los niveles: el bloque de
          R de abajo la aplica a los dos mapas de Bogotá. Con los niveles por defecto —el mapa que
          pinta P(privado)— el máximo ni siquiera es un sitio: vale 1, a nueve decimales, en
          {ent(_bg["guarda"]["defecto"]["pixeles"])} píxeles, todos los que no tienen una sola
          oficial a la vista del núcleo, y según cuál se mire las oficiales son entre el
          {pct(100 * _bg["guarda"]["defecto"]["min"], 0)} y el
          {pct(100 * _bg["guarda"]["defecto"]["max"], 0)} de sus vecinos. Por eso la guarda recorre
          la meseta entera en vez de quedarse con el primer empate: hasta en el peor quedan por
          debajo del global, y lo caza.</p>
      </div>

      <h3>Y el caso colombiano, que no es riesgo</h3>

      <p>La misma matemática sobre {firma(ent(_bg["oficiales"]), " sedes oficiales")} y
        {firma(ent(_bg["privadas"]), " privadas")}, y aquí el capítulo dice en voz alta que
        <strong>esto no es riesgo epidemiológico sino proporción de tipo</strong>. Nadie
        «contrae» ser oficial: no hay casos ni controles, hay dos poblaciones completas. Publicar
        el mapa llamándolo riesgo importaría una palabra que aquí no significa nada.</p>

{mapa_html("cap5-proporcion", "P(oficial): proporción de sedes oficiales sobre el total")}
      <p class="pie-figura">La escala va fija de 0 a 1 y no se normaliza contra el máximo del
        mapa: una proporción tiene una escala propia, y normalizarla haría que el mapa dijera
        «aquí es donde más» en vez de «aquí vale tanto». Por eso la rampa es divergente, y su
        blanco no es un vacío: es el punto medio, donde hay tantas oficiales como privadas. Los
        que hablan son los dos extremos — el marrón oscuro es ausencia de <em>oficiales</em>, no
        ausencia de colegios; el verde oscuro, ausencia de privadas.</p>

{mapa_html("cap5-sector", "Las mismas sedes, por sector, sin suavizar")}
      <p class="pie-figura">El mapa de puntos es el control de la superficie: enseña de dónde
        sale cada mancha. Lo oficial pesa más en el sur —en el tercio sur de la ciudad son
        oficiales el {pct(_bg["pct_oficiales_tercio_sur"], 1)} de las sedes; en el tercio norte,
        el {pct(_bg["pct_oficiales_tercio_norte"], 1)}— y lo privado domina el norte.</p>

      <p>Y aquí aparecen las cifras que son el módulo. La proporción de oficiales <em>contando
        puntos</em> es {firma(n(_bg["prop_global"], 4))}. Pero son mayoría —P(oficial) por encima
        de un medio— solo en el {firma(pct(_bg["pct_area_mayoria"], 1))} del área de la ciudad, y
        en la mitad del área la proporción no pasa de {firma(n(_bg["p_mediana"], 4))}, la mediana
        de la superficie. Lo oficial es mayoría en poca superficie; lo privado, en casi toda la
        demás.</p>

{sim("cap5-riesgo", "Contar puntos y mirar el mapa dan respuestas distintas",
      "Cada patrón trae la proporción contando puntos y la superficie con su mínimo, su "
      "mediana y su máximo. La lectura añade en qué fracción del área el tipo es mayoría, "
      "que es lo que la mediana no dice.",
      aria="Gráfico de barras sobre un eje de probabilidad de 0 a 1: el mínimo, la mediana y el máximo de "
           "la superficie de proporción —P(laringe) en chorley o P(oficial) en Bogotá, según el botón—, "
           "con la mediana en naranja y los extremos en gris. Una línea verde discontinua marca la "
           "proporción que da contar puntos, para compararla con la mediana del mapa; la lectura añade en "
           "qué fracción del área el tipo es mayoría.")}
      <p>Las dos cifras son ciertas y contestan preguntas distintas: «¿qué fracción de las sedes
        es oficial?» —{n(_bg["prop_global"], 4)}— y «¿en qué fracción de la ciudad son
        mayoría?» —el {pct(_bg["pct_area_mayoria"], 1)}—. La mediana contesta una tercera: qué valor
        de la proporción deja por debajo a media ciudad. Un informe que solo publique una de
        ellas no está mintiendo, pero tampoco está diciendo lo que el lector va a entender.</p>

      <p>La mediana y el área de mayoría se leen en la rejilla de los mapas del módulo 5, de
        {_bg["rejilla"]["nx"]} × {_bg["rejilla"]["ny"]} celdas de
        {n(_bg["rejilla"]["celda_m"], 0)} m, y hay que pasársela a <code>relrisk</code> a mano. Sin
        <code>dimyx</code> parte la caja en {_rd["nx"]} × {_rd["ny"]}, como
        <code>density</code>, y como la caja de Bogotá es más alta que ancha las celdas salen de
        {n(_rd["celda_x_m"], 0)} × {n(_rd["celda_y_m"], 0)} m: en la vertical, σ cabría
        {n(_rd["celdas_por_sigma"], 1)} veces, por debajo de las tres del módulo 2. Aquí casi no
        se nota —medido, la mediana pasa de {n(_rd["p_mediana"], 4)} a
        {n(_bg["p_mediana"], 4)}, y el área de mayoría es el {pct(_rd["pct_area_mayoria"], 1)}
        con las dos—, pero eso solo se sabe después de medir, y la regla está para no tener que
        medirlo cada vez. Con celdas cuadradas bastaba mirar un lado; con estas hay que mirar
        los dos, y es lo que hace el bloque de R.</p>

{tabs("El cociente de dos intensidades, y quién es el segundo nivel", R6.format(**_SUB6), PY6.format(**_SUB6))}
      <p>Con esto se cierra la mitad descriptiva del capítulo: ya se sabe estimar una superficie,
        elegir su ancho, corregirle el borde y dividir dos. Antes de pasar a modelar —que es
        poner una covariable donde hasta ahora había un mapa— van cuatro preguntas sobre lo que
        llevamos.</p>

{quiz_html('cap5-trampas', 'Cuatro trampas de la intensidad por núcleos',
           'Sin nota. Cada opción trae su explicación, así que equivocarse aquí vale tanto '
           'como acertar.')}
      <p>Las cuatro comparten forma: una operación que devuelve algo plausible y una decisión
        que nadie escribió. A partir del módulo siguiente la intensidad deja de ser una
        superficie que se dibuja y pasa a ser <strong>una función de algo</strong> —de una
        covariable, y luego de un modelo con coeficientes que se leen—.</p>
""" + CIERRE

# =====================================================================
# MÓDULO 7 · Covariables: la intensidad como función de otra cosa
# =====================================================================
R7 = '''# `rhohat` ES ALEATORIO: por defecto (`jitter = TRUE`) mueve un poco la
# covariable de cada punto para deshacer empates, y aqui los hay —sedes en
# el mismo edificio—. Dos ejecuciones dan curvas parecidas y no iguales: la
# razon se mueve en la segunda decimal sin tocar el dato. Sin semilla, la
# cifra que se publique no la puede reproducir nadie; con `jitter = FALSE`
# no hace falta.
set.seed({SEMILLA})

rango &lt;- function(p, cov) {{
  rh &lt;- rhohat(p, cov)
  ok &lt;- is.finite(rh$rho)
  x &lt;- rh[[1]][ok]; y &lt;- rh$rho[ok]
  vp &lt;- if (is.function(cov)) cov(p$x, p$y) else cov[p]
  q &lt;- quantile(vp, c(0.05, 0.95))          # el BULTO: donde hay dato
  b &lt;- x &gt;= q[1] &amp; x &lt;= q[2]
  c(total = max(y) / min(y), bulto = max(y[b]) / min(y[b]))
}}

signif(rango(bei, bei.extra$elev), 6)
#&gt;   total   bulto
#&gt; {ELEV}
signif(rango(bei, bei.extra$grad), 6)
#&gt;   total   bulto
#&gt; {GRAD}

# Y el caso colombiano: la distancia al centro de masa de las sedes
centro &lt;- ppp(mean(pu$x), mean(pu$y), window = WU)
signif(rango(pu, distfun(centro)), 6)
#&gt;   total   bulto
#&gt; {DCEN}'''

PY7 = '''# `rhohat` es un suavizado de Nadaraya-Watson: en el numerador el nucleo
# evaluado en la covariable DE LOS PUNTOS, en el denominador el mismo
# nucleo sobre toda la ventana. Reimplementarlo enseña por que la cola
# infla: alli el denominador se queda con un punado de celdas.
Z_PTS = np.hypot(UX - UX.mean(), UY - UY.mean())
Z_WIN = np.hypot(GX[MASK] - UX.mean(), GY[MASK] - UY.mean())
H = 1.06 * Z_PTS.std(ddof=1) * len(Z_PTS) ** (-1 / 5)
ZZ = np.linspace(Z_PTS.min(), Z_PTS.max(), 512)

def rho(z0):
    num = np.exp(-((Z_PTS - z0) / H) ** 2 / 2).sum()
    den = np.exp(-((Z_WIN - z0) / H) ** 2 / 2).sum() * DX * DY
    return num / den if den &gt; 0 else np.nan

R = np.array([rho(z) for z in ZZ])
ok = np.isfinite(R) &amp; (R &gt; 0)
q1, q2 = np.quantile(Z_PTS, [0.05, 0.95])
bulto = ok &amp; (ZZ &gt;= q1) &amp; (ZZ &lt;= q2)
print(round(float(R[ok].max() / R[ok].min()), 4),
      round(float(R[bulto].max() / R[bulto].min()), 4))
#&gt; 24.8535 1.5274'''

_SUB7 = dict(
    SEMILLA=str(D["meta"]["semilla"]),
    ELEV=" ".join(f'{m7["bei"]["elevacion"][k]:g}' for k in ("razon", "razon_bulto")),
    GRAD=" ".join(f'{m7["bei"]["pendiente"][k]:g}' for k in ("razon", "razon_bulto")),
    DCEN=" ".join(f'{m7["bogota"]["curva"][k]:g}' for k in ("razon", "razon_bulto")))

_curvas7 = (("<code>bei</code> · elevación", m7["bei"]["elevacion"], "m"),
            ("<code>bei</code> · pendiente", m7["bei"]["pendiente"], ""),
            ("Bogotá · distancia al centro", m7["bogota"]["curva"], "m"))

MOD7 = cabecera(
    7, "Covariables", "Covariates and rhohat",
    "Estimar la intensidad como función de otra variable sin modelo, y aprender a "
    "no leer el titular de esa curva, que casi siempre es su cola.") + f"""
      <p>Un mapa de calor dice <em>dónde</em>. La pregunta siguiente es <em>por qué ahí</em>, y
        la forma más honesta de empezar a contestarla es <strong>sin modelo</strong>: en vez de
        suponer una forma funcional, mirar cómo cambia la intensidad a lo largo de una variable
        que está definida en toda la ventana.</p>

      <p>Eso hace <code>rhohat</code>: estima $\\rho(z)$, la intensidad por unidad de área
        <em>condicionada</em> a que la covariable valga z. No supone que la relación sea lineal,
        ni monótona, ni nada — la dibuja.</p>

      <h3>El caso canónico, y por qué es el caso canónico</h3>

      <p>{firma(ent(m7["bei"]["n"]), " árboles")} de <em>Beilschmiedia</em> en Barro Colorado, con
        la elevación y la pendiente del terreno <strong>medidas aparte</strong>, no derivadas de
        los propios árboles. Esa independencia es lo que hace honesta la pregunta: si la
        covariable saliera del patrón, la curva estaría contestándose sola.</p>

      <table class="tabla-datos">
        <caption>Razón entre el ρ máximo y el mínimo de cada curva, entera y restringida al
          bulto (percentiles 5 a 95 de la covariable observada en los puntos)</caption>
        <thead><tr><th scope="col">Curva</th><th scope="col">Razón en todo el rango</th>
          <th scope="col">Razón en el bulto</th><th scope="col">Cuánto infla la cola</th></tr></thead>
        <tbody>
""" + "".join(
    fila(nom, f'{n(c["razon"], 1)} ×', f'{n(c["razon_bulto"], 2)} ×',
         f'{n(c["cola_infla"], 1)} ×')
    for nom, c, _ in _curvas7) + f"""        </tbody>
      </table>

      <p>Aquí está la lección del módulo, y salió midiendo. Si uno lee el titular —«la intensidad
        varía {n(m7["bogota"]["curva"]["razon"], 0)} veces con la distancia al centro»— concluye
        que la distancia manda muchísimo. Restringida al tramo donde de verdad hay datos, la
        misma curva varía {firma(n(m7["bogota"]["curva"]["razon_bulto"]), " veces")}.
        <strong>El titular era toda cola.</strong></p>

      <p>Y una confesión sobre la covariable colombiana, porque el párrafo de arriba la exige:
        es la distancia al <em>centro de masa de las propias sedes</em>, así que sale del patrón
        —justo lo que hace que la curva se conteste sola—. Con el centroide de la ventana, que no
        sale de las sedes y está a {n(m7["bogota"]["centroide_ventana"]["distancia_al_centro_de_masa_m"], 0)} m
        del otro, el titular baja de {n(m7["bogota"]["curva"]["razon"], 1)} a
        {n(m7["bogota"]["centroide_ventana"]["razon"], 1)} y el bulto de
        {n(m7["bogota"]["curva"]["razon_bulto"], 2)} a
        {n(m7["bogota"]["centroide_ventana"]["razon_bulto"], 2)}. La lección sobrevive, y la
        covariable que se puede defender es la segunda. El capítulo conserva la primera en los
        módulos 8 y 9 para que sus cifras se puedan seguir de un módulo a otro, y lo dice.</p>

      <div class="note">
        <h4>Y no es una rareza del dato colombiano</h4>
        <p style="margin-bottom:0;">Se comprobó sobre el canónico antes de escribir la
          comparación, porque enfrentar un número inflado contra otro habría sido tramposo:
          <code>bei</code> con la elevación pasa de {n(m7["bei"]["elevacion"]["razon"], 1)} a
          {n(m7["bei"]["elevacion"]["razon_bulto"], 2)}, y con la pendiente de
          {n(m7["bei"]["pendiente"]["razon"], 1)} a
          {n(m7["bei"]["pendiente"]["razon_bulto"], 2)}. Lo que infla el titular es lo mismo en
          las tres: <strong>el mínimo de una <code>rhohat</code> cae en una cola</strong>, donde
          ρ se acerca a cero estimada con dos o tres puntos, y un cociente con algo casi nulo
          debajo se dispara. El máximo no siempre: en dos de las tres curvas está dentro del
          bulto. Por eso este material publica las dos razones y compara covariables por la del
          bulto.</p>
      </div>

{sim("cap5-rhohat", "El titular de una curva rhohat, y lo que queda al quitarle la cola",
      "La curva ρ(z) de cada covariable, en verde donde hay datos —entre los percentiles 5 "
      "y 95 de la covariable en los puntos— y en gris discontinuo en las colas. El "
      "triángulo azul es el mínimo y el círculo naranja, el máximo: mira dónde cae cada "
      "uno y cuánto cambia la razón al quitar las colas.",
      aria="Gráfico de línea: la curva rhohat ρ(z), en puntos por km², contra la covariable que elijan los "
           "botones —la elevación o la pendiente en bei, o la distancia al centro en Bogotá—. Entre los "
           "percentiles 5 y 95 de la covariable la curva va en verde continuo, y en las colas en gris "
           "discontinuo; un triángulo azul marca su mínimo y un círculo naranja, su máximo. La lectura dice "
           "en qué tramo cae cada uno y cuánto infla la cola la razón entre los dos.")}
      <p>Ordenadas por la razón del bulto, las tres covariables quedan al revés que por el
        titular: la pendiente de <code>bei</code> es la que más manda
        ({n(m7["bei"]["pendiente"]["razon_bulto"], 2)} ×) y la distancia al centro de Bogotá la
        que menos ({n(m7["bogota"]["curva"]["razon_bulto"], 2)} ×), justo la que el titular
        ponía primera. <strong>Publicar covariables que no funcionan es la mitad de la
        lección</strong>: un material que solo enseña las que sí entrena a encontrarlas
        siempre.</p>

{tabs("rhohat, su semilla y su cola", R7.format(**_SUB7), PY7.format(**_SUB7))}
      <p>Las dos pestañas dan razones distintas sobre todo el rango —el bloque publica las dos—
        porque son dos suavizadores distintos con dos anchos distintos, y eso también es contenido:
        <strong>la razón de una curva <code>rhohat</code> depende del suavizado que la
        produjo</strong>. Lo que no depende del suavizado es la conclusión: al quitar las colas,
        las dos caen cerca de {n(m7["bogota"]["curva"]["razon_bulto"], 2)} —la de Python, unas
        cinco centésimas por debajo—.</p>

      <p>El módulo 9 volverá sobre esta misma covariable con un modelo, y le dará un coeficiente
        que no se distingue de cero. Convendrá acordarse de esta curva para no leer aquello como
        «la distancia no tiene nada que ver».</p>
""" + CIERRE


# =====================================================================
# MÓDULO 8 · El proceso de Poisson inhomogéneo
# =====================================================================
R8 = '''# LA IDENTIDAD QUE CIERRA EL CIRCULO CON EL CAPITULO 1: la estimacion de
# maxima verosimilitud de un Poisson HOMOGENEO es n/|W|. `ppm` la
# devuelve, pero sin ajustar nada: ante un modelo sin covariables aplica
# la formula cerrada, y lo declara en el propio ajuste.
f0 &lt;- ppm(pu ~ 1)
print(c(mle = exp(coef(f0)[[1]]), ingenua = npoints(pu) / area.owin(WU)),
      digits = 6)
#&gt;         mle     ingenua
#&gt; {LAM} {LAM}

round(exp(coef(f0)[[1]]) * 1e6, 4)      # por km2: la lambda del capitulo 1
#&gt; [1] {LAMKM}
f0$fitter
#&gt; [1] &quot;{FITTER}&quot;

# OBLIGADO A PASAR POR LA CUADRATURA, la EMV es n / sum(w), y los pesos
# por defecto no suman el area de la ventana.
f0q &lt;- ppm(pu ~ 1, forcefit = TRUE)
w0 &lt;- w.quad(quad.ppm(f0q))
round(c(forzado = exp(coef(f0q)[[1]]), n_entre_pesos = npoints(pu) / sum(w0)) * 1e6, 5)
#&gt;       forzado n_entre_pesos
#&gt;       {LAMQ}       {LAMQ}
print(c(pesos = sum(w0), ventana = area.owin(WU)) / 1e6, digits = 8)
#&gt;     pesos   ventana
#&gt; {PESOS} {AREA}

# LA CUADRATURA NO ES INOCENTE. Berman-Turner convierte la verosimilitud
# en una regresion de Poisson sobre los puntos MAS una malla de puntos
# ficticios, y `nd` decide cuantos. El defecto no se lee en la ayuda: se
# pregunta.
X0 &lt;- mean(pu$x); Y0 &lt;- mean(pu$y)
centro &lt;- ppp(X0, Y0, window = WU)
COVS &lt;- list(dcen = distfun(centro),
             xc = function(x, y) (x - X0) / 1000,
             yc = function(x, y) (y - Y0) / 1000)

f1 &lt;- ppm(pu ~ dcen, covariates = COVS)
f3 &lt;- ppm(pu ~ dcen, covariates = COVS, nd = 300)
c(nd100 = npoints(quad.ppm(f1)$dummy), nd300 = npoints(quad.ppm(f3)$dummy))
#&gt; nd100 nd300
#&gt;  {FIC} {FIC3}

# El AIC se mueve nueve puntos sin que el modelo cambie una coma. Con los
# siete digitos de siempre no se ve: hay que pedirle a `print` que los de.
print(c(nd100 = AIC(f1), nd300 = AIC(f3)), digits = 10)
#&gt;       nd100       nd300
#&gt; {AIC1} {AIC3}

# LO QUE HAY DENTRO DEL logLik: la suma de log(lambda) en las sedes menos
# la suma que sustituye a la integral, que en el maximo vale n EXACTO.
# `fitted()` da lambda en todos los puntos de la cuadratura.
q1 &lt;- quad.ppm(f1); lam1 &lt;- fitted(f1)
print(c(suma_log = sum(log(lam1[is.data(q1)])), integral = sum(w.quad(q1) * lam1),
        logLik = as.numeric(logLik(f1))), digits = 10)
#&gt;     suma_log     integral       logLik
#&gt; {SLOG}   {NDEC} {LLP}

# Y la integral hecha bien, sin cuadratura: el area por la media de
# lambda en una malla fina. El modelo ajustado pone sedes de mas.
round(area.owin(WU) * mean(predict(f1, dimyx = 2048)), 2)
#&gt; [1] {INTX}'''

PY8 = '''# La EMV de un Poisson homogeneo no necesita optimizador ninguno: es
# n dividido por el area de la ventana, y sale igual a la decima cifra.
print(float(f&quot;{{len(urb) / WU.area:.6g}}&quot;))
#&gt; {LAM}
print(round(len(urb) / WU.area * 1e6, 4))
#&gt; {LAMKM}

# Y su log-verosimilitud tampoco necesita cuadratura: con lambda
# constante, la suma de logaritmos es n log(lambda) y la integral es n.
n_u = len(urb)
print(round(n_u * np.log(n_u / WU.area) - n_u, 5))
#&gt; {LLH}

# Y BERMAN-TURNER A MANO, con statsmodels, para la distancia al centro.
# Las sedes MAS un ficticio dentro de cada trozo de tesela que toca la
# ciudad —a diferencia de spatstat, ninguna se queda vacia—, cada punto
# con su parte del area de la tesela, y una regresion de Poisson
# ponderada: y = 1/w en las sedes y 0 en los ficticios.
import shapely
import statsmodels.api as sm

nd = 100
x0, y0, x1, y1 = WU.bounds
dx, dy = (x1 - x0) / nd, (y1 - y0) / nd
k = np.arange(nd * nd)
trozo = shapely.intersection(shapely.box(x0 + dx * (k % nd), y0 + dy * (k // nd),
                                         x0 + dx * (k % nd + 1), y0 + dy * (k // nd + 1)), WU)
area = shapely.area(trozo)
toca = area &gt; 0
fic = shapely.point_on_surface(trozo[toca])
qx, qy = np.r_[UX, shapely.get_x(fic)], np.r_[UY, shapely.get_y(fic)]
en_sede = np.r_[np.ones(len(UX)), np.zeros(toca.sum())]
tes = np.r_[np.clip((UY - y0) // dy, 0, nd - 1).astype(int) * nd
            + np.clip((UX - x0) // dx, 0, nd - 1).astype(int), k[toca]]
w_bt = area[tes] / np.bincount(tes, minlength=nd * nd)[tes]
dc = np.hypot(qx - UX.mean(), qy - UY.mean())
aj = sm.GLM(en_sede / w_bt, sm.add_constant(dc), family=sm.families.Poisson(),
            var_weights=w_bt).fit()

# Los pesos suman la ciudad entera, y la pendiente cae junto a la de la
# integral exacta: lo que separa a spatstat de ella son sus teselas vacias.
print(round(w_bt.sum() / 1e6, 5), round(WU.area / 1e6, 5))
#&gt; {AREA} {AREA}
print(f&quot;{{aj.params[1]:.4g}}&quot;)
#&gt; {PEND_BT}'''

_h8, _fz, _cp = m8["homogeneo"], m8["forzado"], m8["comparacion"]
_cu = m8["cuadratura"]
_emv = _cu["emv_exacta"]
_t100 = _cu["tabla"][1]
if _t100["nd"] != _cu["defecto_nd"]:
    sys.exit("PARADO: la fila 1 de la tabla de cuadraturas ya no es la de por defecto, "
             "y el módulo 8 lee de ella el área que la cuadratura deja sin contar")
_SUB8 = dict(
    LAM=f'{_h8["lambda_mle_m2"]:g}',
    LAMKM=n(_h8["lambda_km2"], 4),
    FITTER=_h8["fitter"],
    LAMQ=n(_fz["lambda_km2"], 5),
    PESOS=n(_fz["suma_pesos_km2"], 5),
    AREA=n(_fz["area_km2"], 5),
    # La pendiente del Berman-Turner a mano (M8-4): sale de correr el bloque de Python
    # —no de R—, y `verifica_bloques` la comprueba contra lo que imprime.
    PEND_BT="-7.571e-06",
    FIC=ent_codigo(_cu["defecto_ficticios"]),
    AIC1=n(_t100["aic"], 5),
    FIC3=ent_codigo(_cu["tabla"][-1]["ficticios"]),
    AIC3=n(_cu["tabla"][-1]["aic"], 5),
    SLOG=n(_t100["suma_log"], 5),
    NDEC=n(_h8["n"], 5),
    LLP=n(_t100["logver_ppm"], 5),
    INTX=n(_t100["integral_exacta"], 2),
    LLH=n(_h8["logver"], 5))

MOD8 = cabecera(
    8, "El Poisson inhomogéneo", "The inhomogeneous Poisson process",
    "Pasar de dibujar la intensidad a modelarla, y ver de qué está hecha por dentro "
    "la verosimilitud que lo permite.") + f"""
      <p>Hasta aquí la intensidad ha sido una superficie <em>estimada</em>. Modelarla es otra
        cosa: escribir de qué depende, ajustar los coeficientes de esa dependencia y poder
        contrastarlos. El modelo mínimo que admite intensidad variable es el
        <strong>proceso de Poisson inhomogéneo</strong>, y son dos supuestos, no uno:</p>

      <div class="formula">
        $$\\begin{{aligned}}
          N(B) &amp;\\sim \\text{{Poisson}}\\!\\left(\\int_B \\lambda(u)\\,du\\right) \\\\[6pt]
          \\lambda(u) &amp;= \\exp\\!\\big(\\beta_0 + \\beta_1 z_1(u) + \\dots\\big)
        \\end{{aligned}}$$
      </div>

      <p>El primero es el mismo del capítulo 4: en regiones disjuntas, los conteos son Poisson e
        independientes. El segundo es la novedad: λ ya no es constante, sino
        <strong>una función log-lineal de covariables</strong>. La exponencial no es un adorno —
        garantiza que λ sea positiva pase lo que pase con los coeficientes.</p>

      <h3>La verosimilitud, escrita</h3>

      <p>Ajustar es elegir los coeficientes β que hacen más probable el patrón que se observó.
        Para un proceso de Poisson esa probabilidad tiene una forma corta, y su logaritmo —la
        <strong>log-verosimilitud</strong>, ℓ— es:</p>

      <div class="formula">
        $$\\ell(\\beta) \;=\; \\sum_{{i=1}}^{{n}} \\log \\lambda(x_i;\\beta) \;-\; \\int_W \\lambda(u;\\beta)\\,du$$
      </div>

      <p>Los x<sub>i</sub> son las n sedes, W es la ventana y u recorre todos sus puntos, haya
        sede o no. Los dos términos tiran en sentidos contrarios. El primero suma el logaritmo de
        la intensidad <strong>en cada sede</strong>: premia poner intensidad donde hay puntos. El
        segundo es el número esperado de puntos en toda la ventana, y resta: cobra cada unidad de
        intensidad puesta <strong>en cualquier sitio</strong>. Sin el segundo, el máximo estaría
        en una intensidad infinita; sin el primero, en cero. El ajuste es el punto en que los dos
        se equilibran.</p>

      <p>Ese equilibrio tiene una consecuencia que conviene ver antes de ajustar nada. El
        intercepto β<sub>0</sub> multiplica toda la intensidad por e<sup>β<sub>0</sub></sup>, así
        que al subirlo un poco el primer término crece en n veces lo que se subió y el segundo, en
        su propio valor por lo mismo. En el máximo los dos crecimientos se cancelan:</p>

      <div class="formula">
        $$\\begin{{aligned}}
          \\frac{{\\partial \\ell}}{{\\partial \\beta_0}} &amp;= n - \\int_W \\lambda(u)\\,du \\\\[6pt]
          \\text{{en el máximo:}}\\quad \\int_W \\hat\\lambda(u)\\,du &amp;= n
        \\end{{aligned}}$$
      </div>

      <p><strong>El modelo ajustado reparte por la ventana, en esperanza, exactamente tantos
        puntos como hay</strong>, tenga las covariables que tenga, siempre que lleve intercepto.
        La igualdad vuelve en cada una de las secciones que siguen.</p>

      <h3>La comprobación que cierra el círculo</h3>

      <p>Sin covariables, λ es una constante y su integral es $\\lambda\\cdot|W|$, así que la igualdad se
        vuelve $\\hat\\lambda\\cdot|W| = n$: la EMV de un Poisson homogéneo <strong>es</strong> n/|W|, la
        intensidad ingenua del capítulo 1. Medido sobre la ciudad, <code>ppm</code> la devuelve
        con una diferencia relativa de {firma(f'{_h8["dif_relativa"]:g}')} —el ruido de coma
        flotante— y la cifra a la que llega es
        {firma(n(_h8["lambda_km2"], 4), " sedes por km²")}, la misma que el capítulo 1 publicó y
        el 4 ancló.</p>

      <p>Hay que decir cómo llega, porque no es por donde parece. Ante un modelo sin covariables,
        <code>ppm</code> no ajusta nada: aplica la fórmula cerrada, y lo declara en el propio
        ajuste, <code>fitter = "{_h8["fitter"]}"</code>. <strong>La comprobación valida la
        fórmula, no la maquinaria</strong> con la que se ajusta todo lo demás. Esa maquinaria se
        pone a prueba en la sección siguiente, y no sale igual de limpia.</p>

      <h3>Berman-Turner, y la malla que nadie escribe</h3>

      <p>En cuanto λ depende de una covariable, la integral del segundo término deja de tener
        forma cerrada. El truco de Berman y Turner es aproximarla por <strong>cuadratura</strong>:
        se toman unos puntos u<sub>j</sub> —las sedes <em>más</em> una malla de puntos
        ficticios—, se le da a cada uno un peso w<sub>j</sub>, que es el trozo de ventana que
        representa, y la integral se cambia por una suma. La primera línea es esa aproximación; la
        segunda, lo que queda de ℓ al hacerla:</p>

      <div class="formula">
        $$\\begin{{aligned}}
          \\int_W \\lambda(u)\\,du &amp;\\approx \\sum_j w_j\\,\\lambda(u_j) \\\\[6pt]
          \\ell(\\beta) &amp;\\approx \\sum_j w_j\\,\\big(y_j \\log \\lambda(u_j) - \\lambda(u_j)\\big)
        \\end{{aligned}}$$
      </div>

      <p>Con y<sub>j</sub> igual a 1/w<sub>j</sub> en las sedes y a cero en los ficticios, la
        segunda línea es la log-verosimilitud de una <strong>regresión de Poisson
        ponderada</strong>: por eso <code>ppm</code> ajusta con <code>glm</code>. Cuántos
        ficticios hay lo decide el argumento <code>nd</code>, y su valor por defecto lo calcula
        <code>spatstat</code> a partir de n: para estas {ent(m5["capas"]["oferta"]["n"])} sedes es
        {_cu["defecto_nd"]}, y pone {firma(ent(_cu["defecto_ficticios"]), " puntos ficticios")}
        sobre esta ventana. Otro patrón, otro defecto: no es una constante que se pueda citar.</p>

      <p>La prueba que la comprobación de antes no hizo es obligar a <code>ppm</code> a pasar el
        modelo homogéneo por esta maquinaria, con <code>forcefit = TRUE</code>. Devuelve
        {firma(n(_fz["lambda_km2"]), " sedes por km²")} en vez de {n(_h8["lambda_km2"])}, y la
        razón está en la igualdad $\\int\\hat\\lambda = n$, ahora con la suma en lugar de la
        integral: la EMV pasa a ser n / Σ w<sub>j</sub>, y los pesos por defecto <strong>no suman
        el área de la ventana</strong>. Suman {n(_fz["suma_pesos_km2"])} km², y la ciudad mide
        {n(_fz["area_km2"])}. La intensidad sale un {pct(_fz["exceso_pct"], 2)} más alta.</p>

      <p>Faltan {firma(n(_t100["sin_contar_km2"]), " km²")} de ciudad, y se sabe dónde están.
        Los pesos salen de partir la caja de la ciudad en una rejilla de
        {_t100["rejilla_pesos"]} × {_t100["rejilla_pesos"]} teselas y repartir el área de cada una
        entre los puntos de la cuadratura que caen dentro. De las {ent(_t100["teselas_tocan"])}
        teselas que tocan la ciudad, {firma(ent(_t100["teselas_vacias"]))} se quedan sin ninguno:
        son teselas del borde que la tocan con una esquina o una franja estrecha, sin ninguna sede
        dentro, y en las que <code>spatstat</code> no pone ficticio, porque los coloca mirando una
        rejilla de píxeles de {_t100["pixeles"]} × {_t100["pixeles"]} y esa franja no contiene el
        centro de ninguno. <strong>Su área no la cuenta nadie.</strong></p>

      <table class="tabla-datos">
        <caption>El mismo modelo con cuatro cuadraturas, y sin ninguna</caption>
        <thead><tr><th scope="col"><code>nd</code></th><th scope="col">Ficticios</th>
          <th scope="col">Pendiente (por m)</th><th scope="col">Error estándar</th>
          <th scope="col">AIC</th></tr></thead>
        <tbody>
""" + "".join(
    fila(ent(z["nd"]), ent(z["ficticios"]), f'{z["pendiente"]:g}',
         f'{z["ee_pendiente"]:g}', n(z["aic"], 2))
    for z in _cu["tabla"]) + fila("integral exacta", "—", f'{_emv["pendiente"]:g}', "—",
                                  n(_emv["aic"], 2)) + f"""        </tbody>
      </table>

      <p>Dos lecturas, y la segunda es la que muerde. La primera: el coeficiente <strong>se mueve
        poco en unidades de su propio error</strong> —entre la cuadratura que más da y la que
        menos cambia {firma(n(_cu["rango_pendiente_en_ee"]), " errores estándar")}—, así que, frente a la
        cuadratura, la inferencia aguanta; frente al supuesto de Poisson que hay debajo, lo dice el
        módulo 11. La segunda: <strong>el AIC se mueve {n(_cu["rango_aic"], 1)} puntos</strong>, y
        no en la dirección de <code>nd</code>: baja, se queda quieto y vuelve a subir. La última
        fila no usa cuadratura: maximiza la verosimilitud con la integral sobre una malla fina de
        píxeles. Su pendiente cae fuera del abanico de las cuatro, a
        {n(_emv["pendiente_en_ee"], 2)} errores estándar de la de por defecto: ninguna cuadratura
        acierta la pendiente, aunque ninguna se aleja mucho de ella.</p>

      <h3>De dónde salen los {n(_cu["rango_aic"], 1)} puntos</h3>

      <p>La igualdad $\\int\\hat\\lambda = n$ dice dónde mirar. En el máximo, la suma que sustituye a
        la integral vale <strong>exactamente n</strong>, así que lo que <code>ppm</code> publica
        como log-verosimilitud es la suma de los logaritmos en las sedes menos {ent(_h8["n"])}.
        Pero la integral de verdad del modelo ajustado ya no es n: la cuadratura se deja fuera un
        trozo de ciudad, el intercepto sube para que la suma cuadre, y sobre la ciudad entera el
        modelo pone más sedes esperadas de las que hay. Se puede medir haciendo la integral bien,
        sin cuadratura, con una malla fina de píxeles:</p>

      <table class="tabla-datos" style="position:relative; overflow:visible; width:100%; min-width:32rem;">
        <caption>La misma log-verosimilitud, con la integral de <code>ppm</code> y con la
          integral bien hecha</caption>
        <thead><tr><th scope="col" style="position:sticky; left:0; z-index:2;"><code>nd</code></th>
          <th scope="col">Ciudad sin contar (km²)</th>
          <th scope="col">Sedes esperadas, integral bien hecha</th>
          <th scope="col">ℓ de <code>ppm</code></th>
          <th scope="col">ℓ con la integral bien hecha</th></tr></thead>
        <tbody>
""" + "".join(
    fila_fija(ent(z["nd"]), n(z["sin_contar_km2"]), n(z["integral_exacta"], 2),
              n(z["logver_ppm"], 2), n(z["logver_exacta"], 2))
    for z in _cu["tabla"]) + fila_fija("integral exacta", "—", ent(_h8["n"]), "—",
                                       n(_emv["logver"], 2)) + f"""        </tbody>
      </table>

      <p>Los cuatro ajustes son el mismo modelo: con la integral bien hecha, su log-verosimilitud
        cambia {firma(n(_cu["rango_logver_exacta"], 2))} entre la más alta y la más baja, y
        maximizada llega a {n(_emv["logver"], 2)}, con las sedes esperadas iguales a las que hay: la
        igualdad del máximo, ahora sin cuadratura. La que publica
        <code>ppm</code> cambia {firma(n(_cu["rango_logver_ppm"]))}, y todo lo que sobra es el
        segundo término: la intensidad que el modelo pone sobre la ciudad que su cuadratura no ve.
        Por eso el AIC sigue a la columna de la ciudad sin contar y no a <code>nd</code>. Con
        <code>nd = {_cu["tabla"][1]["nd"]}</code> y <code>nd = {_cu["tabla"][2]["nd"]}</code> se
        pierde exactamente la misma —comparten la rejilla de teselas y la de píxeles— y el AIC es
        casi el mismo; con <code>nd = {_cu["tabla"][3]["nd"]}</code> se pierde la que menos, y su
        AIC es el más alto. Dos <code>ppm</code> ajustados con cuadraturas distintas tienen AIC que
        <strong>no son comparables</strong>, y no por un matiz: {n(_cu["rango_aic"], 1)} puntos de
        AIC deciden entre dos modelos con soltura, y estos no vienen de ningún modelo. Y hay una
        segunda salvedad: son puntos de una verosimilitud de Poisson. Si las sedes vienen en
        grupos —el módulo 10 lo pone a prueba y el 11 mide cuánto—, las diferencias de AIC se
        inflan por la misma razón por la que los errores estándar se encogen: la verosimilitud
        cuenta como independientes sedes que no lo son.</p>

      <div class="note">
        <h4>La comparación que más se hace es la que peor sale</h4>
        <p style="margin-bottom:0;">¿Mejora la distancia al centro al modelo constante? Con los
          AIC que devuelve <code>ppm</code>, sí, y por
          {firma(n(_cp["gana_distancia_ppm"]), " puntos")}: una diferencia que nadie discutiría.
          Pero el constante se ajustó con la fórmula cerrada, que ve la ciudad entera, y el de la
          distancia con la cuadratura por defecto, que se deja {n(_t100["sin_contar_km2"])} km² sin
          contar. Con la integral bien hecha en los dos, <strong>empatan</strong>:
          {n(_cp["gana_constante_exacta"], 2)} puntos con los coeficientes de <code>ppm</code>, y
          {n(_cp["gana_constante_exacta_max"], 2)} con los que maximizan la verosimilitud exacta, a
          favor del constante las dos veces. Forzando al
          constante por la misma cuadratura, los dos arrastran el mismo error y el empate vuelve:
          {n(_cp["gana_constante_misma"])} puntos, también a favor del constante. Es lo mismo que
          dirá la z de ese coeficiente en el módulo 9, y con el mismo matiz: lo que no aporta nada
          es una relación <em>log-lineal</em> con la distancia, que no es lo mismo que ninguna
          relación.</p>
      </div>

{sim("cap5-cuadratura", "La cuadratura, y lo que le hace a lo que se lee",
      f"Los tres botones recorren la misma cuadratura —de nd = {_cu['tabla'][0]['nd']} a "
      f"nd = {_cu['tabla'][-1]['nd']}— y la miran de tres maneras: la banda del coeficiente, "
      "que apenas se mueve; el AIC, que se mueve lo que decide un modelo; y la "
      "log-verosimilitud por dentro, la que publica <code>ppm</code> contra la de la integral "
      "bien hecha.",
      aria=f"Gráfico de línea con tres vistas, una por botón, sobre el número de puntos ficticios de la "
           f"cuadratura, de nd = {_cu['tabla'][0]['nd']} a nd = {_cu['tabla'][-1]['nd']}. En la primera, el "
           "coeficiente de la distancia por km en verde, su intervalo del 95 % como banda gris, la pendiente "
           "con la integral exacta en azul discontinuo y el cero en rojo discontinuo; en la segunda, el AIC "
           "en naranja; en la tercera, la log-verosimilitud que publica ppm en naranja, la de la integral "
           "bien hecha en verde y su máximo en verde discontinuo.")}
      <p>La regla que sale de aquí es corta: <strong>la cuadratura viaja con el modelo</strong>.
        Comparar dos <code>ppm</code> por AIC solo vale si los dos se ajustaron con la misma, y eso
        incluye al modelo constante, que <code>ppm</code> ajusta sin ninguna si no se le obliga.
        Hay que escribirlo, porque el defecto no aparece en ninguna de las llamadas.</p>

{tabs("La EMV homogénea, la cuadratura y el logLik por dentro", R8.format(**_SUB8), PY8.format(**_SUB8))}
      <p>La pestaña de Python hace Berman-Turner a mano, con <code>statsmodels</code>, y con una
        diferencia que enseña: pone un ficticio dentro de cada trozo de tesela que toca la ciudad,
        así que ninguna se queda vacía y los pesos suman el área entera. Su pendiente —la última
        línea del bloque— cae junto a la de la integral exacta, {_emv["pendiente"]:g} por metro, y
        fuera del abanico de las cuatro cuadraturas de <code>spatstat</code>: lo que las separa de
        la verosimilitud de verdad son justo sus teselas vacías.</p>
      <p>Con el modelo montado, el módulo siguiente hace lo único que queda por hacer con él:
        leer los coeficientes. Y ahí espera un defecto que no avisa.</p>
""" + CIERRE


# =====================================================================
# MÓDULO 9 · Ajustar con `ppm`
# =====================================================================
R9 = '''# EL AJUSTE QUE SALE BIEN Y NO SE PUEDE LEER. Con x e y en EPSG:9377 las
# coordenadas de Bogota son numeros de siete cifras, y la informacion de
# Fisher queda tan mal condicionada que su inversa no existe en doble
# precision. `ppm` NO falla: devuelve tres coeficientes plausibles.
f_crudo &lt;- ppm(pu ~ x + y)
round(coef(f_crudo), 8)
#&gt;  (Intercept)            x            y
#&gt; {CRUDO}

# Y aqui esta el defecto: `vcov()` avisa y devuelve NULL, y
# `sqrt(diag(NULL))` devuelve una matriz 0 x 0 SIN QUEJARSE. Un try() no
# ve nada. Lo que decide es que haya UN error estandar POR COEFICIENTE.
ee &lt;- suppressWarnings(sqrt(diag(vcov(f_crudo))))
length(ee) == length(coef(f_crudo))
#&gt; [1] FALSE

# El arreglo es una linea: centrar y escalar. El AIC no se mueve —es el
# mismo modelo— pero ahora se puede leer.
f_centr &lt;- ppm(pu ~ xc + yc, covariates = COVS)
round(coef(f_centr), 6)
#&gt; (Intercept)          xc          yc
#&gt; {CENTR}
round(coef(f_centr) / sqrt(diag(vcov(f_centr))), 4)
#&gt; (Intercept)          xc          yc
#&gt; {ZS}'''

PY9 = '''# El numero de condicion explica el NA sin necesidad de ajustar nada:
# es una propiedad de la MATRIZ DE DISENO, no del modelo.
def cond_rec(x, y):
    M = np.column_stack([np.ones(len(x)), x, y])
    s = np.linalg.svd(M, compute_uv=False)
    return s.min() / s.max()

print(f&quot;{{cond_rec(UX, UY):.3g}}&quot;)
#&gt; 1.7e-10
print(f&quot;{{cond_rec((UX - UX.mean()) / 1000, (UY - UY.mean()) / 1000):.4g}}&quot;)
#&gt; 0.1224'''

_cr, _ce, _cd = m9["crudo"], m9["centrado"], m9["distancia"]
_SUB9 = dict(
    CRUDO=" ".join(n(v, 8) for v in _cr["coef"]),
    CENTR=" ".join(n(v, 6) for v in _ce["coef"]),
    ZS=" ".join(n(v, 4) for v in _ce["z"]))

MOD9 = cabecera(
    9, "Ajustar con <code>ppm</code>", "Fitting with <code>ppm</code>",
    "Leer los coeficientes de un proceso puntual ajustado, y reconocer los dos casos "
    "en que no se pueden leer aunque el ajuste haya salido.") + f"""
      <p>Ajustar es una línea. Leer lo ajustado tiene dos trampas, y las dos devuelven algo
        plausible en vez de fallar. Este módulo las trabaja sobre el patrón colombiano y el mismo
        modelo de siempre: la intensidad como función log-lineal de dónde está uno.</p>

      <h3>Trampa 1: el sistema de referencia dentro de la verosimilitud</h3>

      <p><code>ppm(pu ~ x + y)</code> ajusta, mejora el AIC frente al modelo constante —también
        con la integral bien hecha del módulo 8, que es lo primero que hay que mirar— y devuelve
        tres coeficientes con toda la pinta de serlo —uno de ellos un intercepto de
        {firma(n(_cr["coef"][0], 3))}—. Y sus errores estándar son <code>NA</code>: la información
        de Fisher es singular. En EPSG:9377 las coordenadas de Bogotá son números de siete cifras,
        y la matriz de diseño queda con número de condición recíproco
        {firma(f'{_cr["cond_reciproco"]:g}')}. La información de Fisher, que es la que hay que
        invertir, lo tiene del orden de su cuadrado: por debajo de la precisión de la máquina, y
        por eso <code>solve</code> no puede.</p>

      <p>Esto es el capítulo 2 llegando hasta aquí. Allí el sistema de referencia era una decisión
        sobre distancias y áreas; aquí <strong>la misma decisión se mete dentro de una
        verosimilitud y le rompe la inversa</strong>, sin que nada en la llamada hable de sistemas
        de referencia.</p>

      <p>El arreglo es una línea —centrar y pasar a kilómetros— y sube el condicionamiento a
        {firma(f'{_ce["cond_reciproco"]:g}')}, o sea
        {firma(f'{m9["mejora_condicion"]:g}', " veces mejor")}. El AIC no se mueve
        (los dos dan {n(_ce["aic"], 1)}): <strong>es el mismo modelo</strong>. Lo que cambia es
        que ahora se puede leer.</p>

      <table class="tabla-datos">
        <caption>El mismo modelo con dos parametrizaciones, y un tercero con otra covariable</caption>
        <thead><tr><th scope="col">Ajuste</th><th scope="col">Coeficiente</th>
          <th scope="col">Estimación</th><th scope="col">Error estándar</th>
          <th scope="col">z</th></tr></thead>
        <tbody>
""" + "".join(
    fila(f'<code>~ x + y</code> crudo' if i == 0 else "", _cr["nombres"][i],
         f'{_cr["coef"][i]:g}', "—", "—")
    for i in range(len(_cr["coef"]))) + "".join(
    fila(f'<code>~ xc + yc</code> centrado' if i == 0 else "", _ce["nombres"][i],
         f'{_ce["coef"][i]:g}', f'{_ce["ee"][i]:g}', n(_ce["z"][i], 2))
    for i in range(len(_ce["coef"]))) + "".join(
    fila(f'<code>~ dcen</code>' if i == 0 else "", _cd["nombres"][i],
         f'{_cd["coef"][i]:g}', f'{_cd["ee"][i]:g}', n(_cd["z"][i], 2))
    for i in range(len(_cd["coef"]))) + f"""        </tbody>
      </table>

      <p>Con el modelo legible, la lectura parece directa: el coeficiente de <code>xc</code> vale
        {n(_ce["coef"][1], 4)} por kilómetro hacia el este —negativo, así que la intensidad baja
        yendo al este— y su z es {n(_ce["z"][1], 2)}; el de <code>yc</code> vale
        {n(_ce["coef"][2], 4)} y su z, {n(_ce["z"][2], 2)}, no llega a separarse de cero.
        <strong>Del gradiente este-oeste habría evidencia; del norte-sur, no</strong>. El
        condicional va a propósito: esos errores estándar son los de un Poisson, y un Poisson
        supone que <strong>cada sede es independiente de las demás</strong>. El módulo siguiente
        pone a prueba justo ese supuesto, y el 11 vuelve sobre esta z con la respuesta.</p>

      <p>Lo que sí vale ya es que esas dos frases no son la misma. Lo que la tabla autoriza, si el
        supuesto aguanta, es escribir que la intensidad baja hacia el este a un ritmo medido, y
        nada sobre el norte: no haber encontrado un gradiente norte-sur no es haber encontrado que
        no lo hay, como el propio módulo va a enseñar un poco más abajo, en la trampa 2, con la
        tercera parametrización. Y conviene notar además qué contrasta cada z: <code>~ xc + yc</code>
        compara cada coeficiente con cero por separado, no el uno con el otro.</p>

      <div class="note">
        <h4>Cómo se detecta: el <code>try()</code> que no atrapa nada</h4>
        <p style="margin-bottom:0;"><code>vcov()</code> ante una información singular
          <strong>no falla</strong>: por dentro <code>solve()</code> sí falla, y la consola lo
          imprime, pero <code>vcov()</code> atrapa ese error, avisa y devuelve <code>NULL</code>. Y
          <code>sqrt(diag(NULL))</code> devuelve una matriz 0 × 0 sin quejarse, así que un
          <code>try()</code> no ve nada y un <code>any(!is.finite(.))</code> sobre cero elementos
          vale <code>FALSE</code> — la comprobación ingenua declara «no singular» justo en el caso
          singular. Lo que sí decide es <strong>que haya un error estándar por coeficiente</strong>.
          El ejercicio 4 del módulo 12 lo reproduce sobre un patrón de libro desplazado 4 900 000
          unidades, para que se vea que no es cosa de Bogotá sino del número.</p>
      </div>

{sim("cap5-ppm", "Tres ajustes del mismo patrón, y cuál se puede leer",
      "Las barras son |z| por coeficiente bajo Poisson —el módulo 11 la corrige—, sin el intercepto —su |z| no se interpreta en "
      "un <code>ppm</code>, y es tan grande que con él dentro los demás no se ven—. La "
      f"línea naranja es el {n(m11['tendencia']['z_critico'], 2)} con el que se leen: el ajuste crudo no tiene ninguna "
      "barra, y esa ausencia es todo el módulo. La lectura trae el número de condición.",
      aria="Gráfico de barras: el valor absoluto de la z de cada coeficiente, sin el intercepto, en el "
           "ajuste que marquen los botones —coordenadas crudas, coordenadas centradas o la distancia al "
           f"centro—, con una línea naranja discontinua en |z| = {n(m11['tendencia']['z_critico'], 2)}. En el "
           "ajuste crudo no hay errores estándar y las barras se quedan en cero, en rojo; en los otros dos "
           "van en verde.")}
      <p>Pásese por los tres y mírese la barra que falta. El primero no tiene ninguna, y sin
        embargo su AIC es el mismo que el del segundo: <strong>el modelo está bien ajustado y solo
        es ilegible</strong>. Es una distinción que conviene tener clara antes de la siguiente
        trampa, porque la que viene es justo la contraria — un ajuste perfectamente legible cuya
        lectura obvia es falsa.</p>

      <h3>Trampa 2: una z que no significa lo que parece</h3>

      <p>El tercer ajuste usa la covariable del módulo 7 —la distancia al centro de masa— y le
        sale z = {firma(n(_cd["z"][1], 2))}. La tentación es concluir que la distancia al centro
        no tiene nada que ver con dónde hay colegios, y no se sigue: <strong>lo que ese número
        dice es que el modelo no encuentra una relación <em>log-lineal</em></strong>, que no es lo
        mismo que no haberla. La curva <code>rhohat</code> del módulo 7 ya enseñó que en el bulto
        la intensidad varía {n(m7["bogota"]["curva"]["razon_bulto"], 2)} veces, y que su forma no
        es una recta en la escala del logaritmo. Si esa variación es evidencia de algo, lo dice el
        módulo 11, con los errores que cuentan con los grupos.</p>

      <p>Un modelo no ve lo que no puede escribir. Por eso los dos módulos van seguidos y en este
        orden: la curva sin modelo primero, el coeficiente después.</p>

{tabs("El ajuste que no se puede leer, y el que sí", R9.format(**_SUB9), PY9.format(**_SUB9))}
      <p>Las dos pestañas dan condicionamientos parecidos y no iguales —el bloque publica los
        dos— porque R lo mide sobre la matriz de diseño de la cuadratura, con sus
        {ent(_cu["defecto_ficticios"])} ficticios dentro, y Python sobre las coordenadas del dato,
        sin modelo ninguno. Los dos caen en el orden de {f'{_cr["cond_reciproco"]:g}'}, que es lo
        que el módulo afirma: <strong>el problema estaba en los números antes de que hubiera
        modelo</strong>.</p>
""" + CIERRE

# =====================================================================
# MÓDULO 10 · Diagnóstico del ajuste
# =====================================================================
R10 = '''# LA ENVOLVENTE NO SE SIMULA CONTRA CSR: SE SIMULA CONTRA EL MODELO
# AJUSTADO. Es la diferencia con el capitulo 4, y es toda la pregunta de
# este modulo: si la agregacion era intensidad variable disfrazada, la K
# inhomogenea del patron tiene que caer DENTRO de la banda de su propio
# modelo.
#
# Con nsim = 39 esto tarda unos segundos; el capitulo publica una de 999,
# precalculada, cuyo nivel puntual es {NIVEL} % en vez del 5 %.
set.seed({SEM})
e39 &lt;- envelope(f_centr, Kinhom, nsim = 39, correction = &quot;translate&quot;,
                verbose = FALSE, savefuns = TRUE)

dentro_r &lt;- e39$r &gt; 0
fuera &lt;- e39$obs &gt; e39$hi | e39$obs &lt; e39$lo
round(c(nivel_puntual = 2 / (39 + 1),
        pct_fuera = 100 * mean(fuera[dentro_r]),
        r_max = max(e39$r)), 4)
#&gt; nivel_puntual     pct_fuera         r_max
#&gt;        0.0500       78.5156     5868.1157

# LEIDA ENTERA, la banda no es un contraste: el test global si lo es, y
# reutiliza las MISMAS 39 simulaciones (por eso `savefuns = TRUE`). Con
# 39, el p mas pequeno posible es 1/(39 + 1), y es justo el que sale.
round(c(dclf = dclf.test(e39)$p.value, mad = mad.test(e39)$p.value), 4)
#&gt;  dclf   mad
#&gt; 0.025 0.025

# Y LA DECISION QUE LA LLAMADA ESCONDE. Sin `lambda`, Kinhom no divide por
# el modelo: divide por un nucleo que estima en cada patron, con el ancho
# por defecto de density.ppp. Con `lambda = f_centr` divide por el modelo,
# y la observada ya no vuelve a la banda.
set.seed({SEM})
e39m &lt;- envelope(f_centr, Kinhom, nsim = 39, correction = &quot;translate&quot;,
                 lambda = f_centr, verbose = FALSE)
fuera_m &lt;- e39m$obs &gt; e39m$hi | e39m$obs &lt; e39m$lo
round(c(pct_fuera = 100 * mean(fuera_m[dentro_r]),
        ultimo_r_fuera = max(e39m$r[dentro_r][fuera_m[dentro_r]])), 4)
#&gt;      pct_fuera ultimo_r_fuera
#&gt;       100.000       5868.116'''

PY10 = '''# La envolvente de 999 que el capitulo publica viaja en un CSV, con sus
# cinco columnas: r, la K observada, el suelo y el techo de la banda, y
# la media de las simulaciones. Leerla es lo que hace un diagnostico.
env = pd.read_csv(&quot;precalculo/salidas/cap5_envolvente.csv&quot;)
ok = env.r &gt; 0
fuera = (env.obs &gt; env.hi) | (env.obs &lt; env.lo)

print(round(100 * fuera[ok].mean(), 1), round(env.r[ok][fuera[ok]].min(), 4))
#&gt; {PCT} {PRIMER}
print(round(env.r.max(), 4))
#&gt; {RMAX}

# Todas las salidas son por ARRIBA, y ocupan un tramo con principio y
# final: el maximo de los radios que se salen no es el ultimo del barrido.
print(int((env.obs[ok] &gt; env.hi[ok]).sum()), int(ok.sum()))
#&gt; 62 100
print(round(env.r[ok][fuera[ok]].max(), 4), round(env.r.max(), 4))
#&gt; {ULTIMO} {RMAX}'''

_SUB10 = dict(
    SEM=str(D["meta"]["semillas"]["envolventes"]),
    NIVEL=n(m10["nivel_puntual_pct"], 1),
    PCT=n(m10["pct_r_fuera_de_banda"], 1),
    PRIMER=n(m10["primer_r_fuera_m"], 4),
    ULTIMO=n(m10["ultimo_r_fuera_m"], 4),
    RMAX=n(m10["r_max_m"], 4))
_ts, _tg = m10["tasa_salida"], m10["test_global"]
_tf = m10["tendencia_flexible"]
_tc = m11["tendencia"]

MOD10 = cabecera(
    10, "Diagnóstico del ajuste", "Model diagnostics",
    "Medir si un modelo de intensidad variable explica la agregación del patrón, montar "
    "la envolvente contra el modelo y no contra el azar, y saber hasta dónde llega lo que "
    "esa medición puede decir.") + f"""
      <p>El capítulo 4 cerró con un veredicto: las sedes de Bogotá no están repartidas al azar, y
        su K se sale de la banda de CSR por muchísimo. Pero aquella banda comparaba contra un
        proceso de <em>intensidad constante</em>, y ahora hay un modelo que admite intensidad
        variable. La pregunta de este módulo es la bisagra del capítulo:</p>

      <div class="tip-box">
        <h4>La pregunta, y la respuesta que admite</h4>
        <p style="margin-bottom:0;">¿Basta la intensidad variable que escribe el modelo del
          módulo 9 para explicar la agregación? Si la K inhomogénea del patrón cae
          <strong>dentro</strong> de la banda de su propio modelo ajustado, ese modelo basta: lo
          que parecía atracción entre puntos era intensidad variable disfrazada. Si se sale, ese
          modelo no basta — y hará falta otro, o algo más que una tendencia, que es el módulo 11.
          La respuesta vale para el modelo que se contrasta, no para «la intensidad variable» en
          general, y al final del módulo se ve por qué importa la diferencia.</p>
      </div>

      <h3>Tres cambios respecto a la envolvente del capítulo 4</h3>

      <p><strong>Uno:</strong> se simula desde el <em>modelo ajustado</em>, no desde CSR. Cada una
        de las {ent(m10["nsim"])} simulaciones es una realización del modelo que se ajustó en el
        módulo 9 —{m10["modelo"]}—.
        <strong>Dos:</strong> se resume con la K <em>inhomogénea</em>, que divide cada pareja por
        la intensidad en sus dos puntos — sin eso, el gradiente del propio modelo aparecería como
        agregación. Y aquí hay una decisión que la llamada esconde:
        <code>envelope(f_centr, Kinhom, …)</code> no le pasa <code>lambda</code> a
        <code>Kinhom</code>, y sin ella <code>Kinhom</code> no divide por la intensidad del
        modelo, sino por una que estima en cada patrón con un núcleo y el ancho por defecto de
        <code>density.ppp</code>: {firma(n(m10["lambda_nucleo_sigma_m"], 0), " m")}. Con
        <code>lambda = f_centr</code> divide por el modelo. El simulador trae las dos, y
        conviene mirarlas juntas. <strong>Tres:</strong> la referencia ya no es la
        teórica de CSR sino la <strong>media de las simulaciones</strong>. Y conviene decir por
        qué, porque la razón no es que no haya teórica: para cualquier Poisson
        <em>inhomogéneo</em> la K inhomogénea vale $\pi r^2$ —es justo el motivo de dividir cada
        pareja por su intensidad—. Lo que pasa es que un objeto <code>envelope</code> sobre un
        modelo ajustado no trae esa columna, y hace bien: el sesgado aquí es el
        <strong>estimador</strong>, por la corrección de borde y por una $\\hat\\lambda$ sacada del propio
        dato, y la media de las simulaciones comete el mismo sesgo, así que es la referencia
        justa. En estos datos las dos casi coinciden y se puede comprobar: la media de las
        {ent(m10["nsim"])} queda como mucho a un {pct(m10["mmean_vs_teorica_pct"], 5)} de
        $\pi r^2$ en los {ent(m10["tasa_salida"]["nodos_r_simulador"])} radios que dibuja el
        simulador (en r = 0 las dos valen cero).</p>

{sim("cap5-envolvente", "K inhomogénea contra la banda del modelo ajustado",
      "La banda gris son las {NSIM} simulaciones del modelo; la línea verde, el patrón "
      "real. Las dos primeras vistas dividen por la media del modelo, porque K crece como "
      "el cuadrado del radio y en sus propias unidades las cuatro curvas se superponen: "
      "ahí el modelo es la línea del 1, y lo que se lee es cuántas veces hay más parejas "
      "de las que produciría. La primera es la K que divide por el núcleo de la llamada; "
      "la segunda, la que divide por el modelo. Mira dónde se separa cada una, y hasta "
      "dónde — la tercera da la K sin dividir.".replace("{NSIM}", ent(m10["nsim"])),
      aria=f"Gráfico de línea contra la distancia r, en metros, con tres vistas: la K inhomogénea del "
           f"patrón en verde grueso, la banda de {ent(m10['nsim'])} simulaciones del modelo en gris y su media "
           "en naranja discontinuo. En las dos primeras todo va dividido por esa media, que queda en 1, con "
           "la intensidad estimada por un núcleo o por el propio modelo; en la tercera, la K sin dividir. "
           "Donde la línea verde sale por encima de la banda, el patrón tiene más parejas cercanas de las "
           "que el modelo produce; la lectura da entre qué radios.")}
      <p>La respuesta es que <strong>no basta</strong>. Con el núcleo de la llamada, la K
        observada se sale de la banda en el {firma(pct(m10["pct_r_fuera_de_banda"], 0))} de los
        radios, y por arriba; hay muchas más parejas cercanas de las que un Poisson inhomogéneo con este
        gradiente produciría.</p>

      <p>Queda decir con qué seguridad, y aquí vuelve la trampa que el capítulo 4 enseñó en su
        módulo 11. Con {ent(m10["nsim"])} simulaciones y la banda por defecto —su mínimo y su
        máximo—, el nivel <em>puntual</em> es {pct(m10["nivel_puntual_pct"], 1)}: la probabilidad
        de que una curva del modelo se salga <strong>en un radio dado</strong>. Pero «se sale de
        la banda» se lee mirando la curva entera, y eso es preguntar por <em>cualquier</em> radio.
        Se mide como allí, sin simular nada más: cada una de las {ent(_ts["nsim"])} curvas del
        propio modelo se compara con la banda de las otras. La cruzan en algún radio
        {firma(ent(_ts["fuera"]))} —el {firma(pct(_ts["pct"], 5))}— sobre los
        {ent(_ts["nodos_r"])} radios con que <code>spatstat</code> calcula la curva, y el
        {pct(_ts["pct_simulador"], 5)} sobre los {ent(_ts["nodos_r_simulador"])} que dibuja el
        simulador: cuantos más radios se miran, más veces se encuentra una salida. Leída entera,
        la banda se cruza {n(_ts["veces_el_nivel"])} veces lo que su nivel puntual promete.</p>

      <p>El remedio también es el del capítulo 4: un <strong>test global</strong>, que reutiliza
        las mismas {ent(m10["nsim"])}. El DCLF, que suma el cuadrado de la desviación a lo largo de
        todos los radios, da p = {firma(n(_tg["dclf_p"]))} —el mínimo que {ent(m10["nsim"])} simulaciones
        permiten: ninguna se aleja tanto como la observada—. El MAD, que se queda con la mayor
        desviación, da {n(_tg["mad_p"])} con esta semilla —con otras se mueve en la tercera
        decimal, sin dejar de rechazar—, y el porqué enseña algo. La peor desviación de la
        observada está en {n(_tg["r_mad_observada_m"])} m, dentro del tramo;
        las {ent(_tg["mad_superan"])} simulaciones que la superan lo hacen pasados los
        {n(_tg["r_min_mad_superan_m"])} m, donde el abanico de K es más ancho —el módulo 8 del
        capítulo 4— y donde la observada ya ha vuelto a la banda. Ninguno de los dos salva al
        plano: hay más parejas cercanas de las que produce un plano en x e y. Lo que no se
        sostiene es leer el
        {pct(m10["nivel_puntual_pct"], 1)} como la seguridad de la curva entera.</p>

      <p>Ese porcentaje tiene <strong>principio y final</strong>, y el final depende de con qué se
        divide. Con el núcleo, la observada se separa desde
        {firma(n(m10["primer_r_fuera_m"]), " m")} —el primer nodo distinto de cero— y vuelve
        dentro de la banda pasados {firma(n(m10["ultimo_r_fuera_m"]), " m")}, donde se queda los
        {ent(m10["nodos_dentro_tras_el_tramo"])} nodos que restan hasta {n(m10["r_max_m"])} m. Con
        la intensidad del modelo no vuelve: se sale en el
        {firma(pct(m10["lambda_modelo"]["pct_r_fuera_de_banda"], 0))} de los radios, de
        {n(m10["lambda_modelo"]["primer_r_fuera_m"])} a
        {n(m10["lambda_modelo"]["ultimo_r_fuera_m"])} m, y el DCLF da p =
        {n(m10["lambda_modelo"]["dclf_p"])}. La diferencia no la pone el dato: la pone el núcleo
        de {n(m10["lambda_nucleo_sigma_m"], 0)} m, que se lleva dentro de la intensidad toda
        variación de unos kilómetros —los grupos de esa escala incluidos— y la deja fuera de la K.
        Es el «el ancho lo es todo» del módulo 2, escondido en un argumento que la llamada no
        escribe.</p>

      <p>Y hay una segunda razón para no leer el final del tramo como el final del exceso:
        <strong>K acumula</strong>. Cada radio suma todas las parejas hasta él, así que un exceso
        de las escalas cortas sigue dentro de K en los radios largos. El exceso de parejas deja de
        crecer hacia los {n(_tg["r_mad_observada_m"], 0)} m —la peor desviación, la del MAD— y
        desde ahí cada anillo trae menos parejas que el modelo, aunque la curva siga un buen
        trecho por encima de la banda; además, el final del tramo se mueve con la semilla. Decir
        «se sale de la banda» sin decir <em>dónde</em>, y con qué λ, deja fuera la información
        útil. Los dos extremos se leen sobre la banda puntual: dicen por dónde pasa la separación,
        no son un contraste hecho en cada radio.</p>

      <p>El veredicto que el precálculo deja escrito es <strong>«{m10["veredicto"]}»</strong>, y
        sus dos mitades importan. La primera: un plano en x e y —y también un polinomio de grado
        {_tf[0]["grado"]}, con {_tf[0]["coeficientes"]} coeficientes: DCLF p =
        {n(_tf[0]["dclf_p"])}— describe <em>dónde</em> hay más colegios, pero no que estén cerca
        unos de otros más de lo que ese «dónde» implica. La segunda: con una tendencia de grado
        {_tf[1]["grado"]} —{_tf[1]["coeficientes"]} coeficientes— la misma envolvente deja de
        rechazar (DCLF p = {firma(n(_tf[1]["dclf_p"]))}), porque una superficie tan flexible
        dibuja los grupos como tendencia. <strong>Con un solo patrón, intensidad variable y
        agrupación no se separan</strong>: se decide por lo que uno está dispuesto a llamar
        tendencia, y esa decisión se declara. Aquí la tendencia se queda en el plano porque una
        de {_tf[1]["coeficientes"]} coeficientes describe el dato sin explicarlo, y lo que sobra se
        modela como conglomerado en el módulo 11. Es plausible que los colegios se agrupen por
        razones que el plano no ve —compartir manzana, predio o edificio—, y es una hipótesis: no
        hay datos de predios. Lo que el dato sí mide apunta en esa dirección: el
        {pct(m10["vecinos_100m"]["pct_patron"], 1)} de las sedes tiene otra a menos de
        {ent(m10["vecinos_100m"]["radio_m"])} m, y en {ent(m10["vecinos_100m"]["simulaciones"])}
        patrones simulados del plano, el {pct(m10["vecinos_100m"]["pct_plano_media"], 1)} (con una
        desviación de {n(m10["vecinos_100m"]["pct_plano_sd"], 1)}). La cuenta de sedes repetidas
        del módulo 11 va en el mismo sentido.</p>

      <p>Y el veredicto alcanza hacia atrás. Los errores estándar que el módulo 9 leyó son los de
        este mismo Poisson, y suponen cada sede independiente de las demás: justo lo que la banda
        acaba de tumbar. Si las sedes vienen en grupos, {ent(_tc["n"])} sedes no son
        {ent(_tc["n"])} observaciones independientes del gradiente, y aquellos errores se quedan
        cortos. Cuánto, lo mide el módulo siguiente, que es el que trae un modelo de conglomerado
        con el que medirlo.</p>

      <h3>Y los residuos, que aquí no son lo que uno espera</h3>

      <p>El diagnóstico habitual de un modelo ajustado son sus residuos, y con un proceso puntual
        esa palabra significa otra cosa. <strong>No hay un residuo por observación</strong>: no
        existe un valor observado al que restarle un ajustado, porque lo observado no son números
        sino <em>posiciones</em>. El residuo de un <code>ppm</code> es la diferencia entre dos
        medidas —el patrón, que suma uno en cada punto, y la intensidad ajustada integrada sobre la
        región— y lo que <code>diagnose.ppm</code> dibuja es esa diferencia suavizada en una
        superficie.</p>

      <p>Sirve, y sirve sobre todo para <strong>la tendencia</strong>: si el modelo pone demasiada
        intensidad en el norte, el residuo suavizado se ve negativo ahí. Pero tiene un límite que
        conviene saber antes de fiarse de él, y es la razón de que este módulo diagnostique con la
        K inhomogénea: <strong>un Poisson ajustado por máxima verosimilitud reproduce por
        construcción la tendencia que se le dio</strong>: su residuo, acumulado contra cada
        covariable del propio modelo, suma cero, así que el gráfico de residuos contra
        <code>xc</code> o contra <code>yc</code> no puede enseñar que falte algo en
        <code>xc</code> o en <code>yc</code>. El residuo suavizado sobre el mapa sí ve que sobra
        algo —donde hay grupos salen manchas positivas—, pero no puede decir si lo que sobra es
        tendencia que falta o <em>interacción entre puntos</em>: una mancha es compatible con las
        dos. La K inhomogénea tampoco lo zanja del todo, como acaba de verse, pero sí dice a qué
        escalas.</p>

      <div class="note">
        <h4>Una corrección de borde que se hereda, y por qué</h4>
        <p style="margin-bottom:0;">La envolvente va con corrección de <strong>traslación</strong>,
          la misma del capítulo 4 y por el mismo motivo medido: sobre esta ventana la isotrópica
          cuesta 555 veces más y hay que estimarla {ent(m10["nsim"])} veces. Esa decisión viaja
          <em>en el dato</em> —el precálculo la deja escrita como <code>{m10["correccion"]}</code>
          y la lectura del simulador la enseña— y no en la prosa,
          para que no se pueda desincronizar. El módulo siguiente enseña el caso en que esa misma
          elección la toma la llamada sin decirlo.</p>
      </div>

{tabs("Una envolvente contra el modelo, no contra el azar", R10.format(**_SUB10), PY10.format(**_SUB10))}
      <p>El bloque de R corre una envolvente pequeña —{ent(39)} simulaciones, unos segundos— para
        que se pueda ejecutar leyendo; el de Python lee la de {ent(m10["nsim"])} que el precálculo
        dejó escrita. Y la comparación entre las dos es material: con 39 la banda es más estrecha
        en nivel ({pct(5, 0)} puntual contra {pct(m10["nivel_puntual_pct"], 1)}) y la observada se
        sale <em>más</em>. Subir <code>nsim</code> no afina la banda por defecto: le cambia el
        contraste. Es exactamente lo que el módulo 11 del capítulo 4 midió. Y la última línea
        enseña el otro lado: con {ent(39)} simulaciones el test global da justo el p más pequeño
        posible, 1/({ent(39)} + 1). Por mucho que la curva se salga, con pocas simulaciones un
        test global no puede decir más.</p>
""" + CIERRE


# =====================================================================
# MÓDULO 11 · Conglomerado y autoexcitación
# =====================================================================
R11 = '''# `kppm` PIDE K POR DENTRO, Y LA PIDE CON EL `correction` POR DEFECTO.
# Sobre una ventana no rectangular eso es la ISOTROPICA —la del capitulo
# 4, la que costaba 555 veces la otra— sin que la llamada la mencione.
# Sobre `redwood`, que vive en un cuadrado, las dos son instantaneas: asi
# que lo que se ve aqui NO es velocidad, es la respuesta cambiando.
data(redwood)
k_iso   &lt;- kppm(redwood ~ 1, &quot;Thomas&quot;)
k_trans &lt;- kppm(redwood ~ 1, &quot;Thomas&quot;,
                statargs = list(correction = &quot;translate&quot;))

round(c(k_iso$clustpar, mu = k_iso$mu), 6)
#&gt;     kappa     scale        mu
#&gt; {ISO}
round(c(k_trans$clustpar, mu = k_trans$mu), 6)
#&gt;     kappa     scale        mu
#&gt; {TRANS}'''

PY11 = '''# La K de un proceso de Thomas tiene forma cerrada, y con ella se ve por
# que dos ajustes tan distintos pueden salir del mismo dato. Las dos K
# enteras casi coinciden, pero las dos llevan el mismo pi r^2, que no
# depende de los parametros: lo que los parametros fijan es el EXCESO
# sobre pi r^2, y ese se separa. Columnas: r, diferencia de K (%),
# diferencia del exceso (%).
def k_thomas(r, kappa, escala):
    return np.pi * r ** 2 + (1 - np.exp(-r ** 2 / (4 * escala ** 2))) / kappa

for r in (500.0, 1000.0, 2000.0, 3000.0):
    a = k_thomas(r, {KI}, {SI})
    b = k_thomas(r, {KT}, {ST})
    ea, eb = a - np.pi * r ** 2, b - np.pi * r ** 2
    print(int(round(r)), round(100 * abs(b - a) / a, 1), round(100 * abs(eb - ea) / ea, 1))
#&gt; 500 0.6 1.9
#&gt; 1000 0.9 3.3
#&gt; 2000 4.8 23.5
#&gt; 3000 6.9 51.5

# A r corto la K fija kappa * sigma^2, y ahi los dos ajustes coinciden
print(round({KI} * {SI} ** 2, 3), round({KT} * {ST} ** 2, 3))
#&gt; 0.183 0.19'''

R11B = '''# HAWKES: el conglomerado en el TIEMPO, y la conexion con fraude y
# sismologia. No es un Poisson con intensidad variable —donde la
# variacion la pone una covariable de fuera— sino uno donde CADA EVENTO
# SUBE la intensidad de los siguientes.
hawkes &lt;- function(mu, alpha, beta, Tmax, semilla) {{
  set.seed(semilla); t &lt;- 0; ev &lt;- numeric(0)
  repeat {{
    # La intensidad DECRECE entre eventos, asi que su valor en t acota el
    # intervalo [t, siguiente): es la cota de Ogata para el adelgazamiento.
    cota &lt;- mu + sum(alpha * exp(-beta * (t - ev)))
    t &lt;- t - log(runif(1)) / cota
    if (t &gt; Tmax) break
    if (runif(1) &lt;= (mu + sum(alpha * exp(-beta * (t - ev)))) / cota) ev &lt;- c(ev, t)
  }}
  ev
}}

ev &lt;- hawkes({MU}, {ALPHA}, {BETA}, {TMAX}, {SEM})
c(eventos = length(ev), tasa = length(ev) / {TMAX},
  teorica = {MU} / (1 - {ALPHA} / {BETA}))
#&gt;    eventos       tasa    teorica
#&gt; {HAW}'''

PY11B = '''# Los tiempos simulados viajan en un CSV, con un Poisson de la MISMA
# tasa media al lado para que la comparacion sea sobre la estructura y no
# sobre el numero de eventos. El indice de dispersion —varianza sobre
# media de los conteos por intervalo— vale 1 bajo Poisson.
h = pd.read_csv(&quot;precalculo/salidas/cap5_hawkes.csv&quot;)

def dispersion(t, tmax={TMAX}.0, k=200):
    c, _ = np.histogram(t, bins=np.linspace(0, tmax, k + 1))
    return c.var(ddof=1) / c.mean()

d_h = dispersion(h.t[h.proceso == &quot;hawkes&quot;].to_numpy())
d_p = dispersion(h.t[h.proceso == &quot;poisson&quot;].to_numpy())
print(round(d_h, 10), round(d_p, 10), round(d_h / d_p, 10))
#&gt; {DISP}'''

_aj = {(a["modelo"], a["correccion"]): a for a in m11["ajustes"]}
_hw = m11["hawkes"]
_e5 = S["e5"]["solucion"]

_SUB11 = dict(
    ISO=" ".join(n(v, 6) for v in (_e5["isotropica"]["kappa"], _e5["isotropica"]["escala"],
                                   _e5["isotropica"]["mu"])),
    TRANS=" ".join(n(v, 6) for v in (_e5["traslacion"]["kappa"], _e5["traslacion"]["escala"],
                                     _e5["traslacion"]["mu"])),
    KI=f'{_aj[("Thomas", "iso")]["parametros"]["kappa"]:g}',
    SI=n(_aj[("Thomas", "iso")]["parametros"]["scale"], 10),
    KT=f'{_aj[("Thomas", "translate")]["parametros"]["kappa"]:g}',
    ST=n(_aj[("Thomas", "translate")]["parametros"]["scale"], 10))

_SUB11B = dict(
    MU=f'{_hw["mu"]:g}', ALPHA=f'{_hw["alpha"]:g}', BETA=f'{_hw["beta"]:g}',
    TMAX=ent_codigo(_hw["T"]), SEM=str(D["meta"]["semillas"]["hawkes"]),
    HAW=" ".join((ent_codigo(_hw["n_eventos"]),
                  n(_hw["tasa_simulada"], 5), n(_hw["tasa_teorica"], 6))),
    DISP=" ".join(n(v, 10) for v in (_hw["dispersion_hawkes"], _hw["dispersion_poisson"],
                                     _hw["veces_mas_agregado"])))

_dv = {d["modelo"]: d for d in m11["divergencia"]}
_cq = m11["cuadratico_dcen"]
_vl = m11["valle"]

# LA z DEL MÓDULO 9, REHECHA AQUÍ. La tabla la pinta el 11 y la cita el 9:
# si el reajuste dejara de ser el MISMO coeficiente con otro error, o si la
# z de Poisson dejara de ser la que el módulo 9 publica, las dos páginas
# hablarían de cosas distintas con los mismos nombres.
_NOMBRE_MODELO = {"Thomas": "Thomas", "MatClust": "Matérn", "LGCP": "Cox log-gaussiano"}
_NOMBRE_CORR = {"iso": "isotrópica", "translate": "de traslación"}
if {(t["modelo"], t["correccion"]) for t in _tc["ajustes"]} != {
        (m, c) for m in _NOMBRE_MODELO for c in _NOMBRE_CORR} or len(_tc["ajustes"]) != 6:
    sys.exit("PARADO: la tabla de la z con conglomerado no trae los tres modelos por las dos correcciones")
if (abs(_tc["coef"][0] - _ce["coef"][1]) > 1e-9 or abs(_tc["poisson"]["z"][0] - _ce["z"][1]) > 1e-9):
    sys.exit("PARADO: el coeficiente o la z de Poisson del módulo 11 no son los que publica el módulo 9")
if _tc["referencia"] != {"modelo": "Thomas", "correccion": "translate"}:
    sys.exit("PARADO: el efecto de diseño ya no se calcula con Thomas y traslación, y la nota lo dice")
if not (max(abs(t["z"][0]) for t in _tc["ajustes"]) < _tc["z_critico"] < abs(_tc["poisson"]["z"][0])):
    sys.exit("PARADO: la z de xc ya no cruza el 1,96 al pasar de Poisson a conglomerado, y el módulo 11 lo afirma")

MOD11 = cabecera(
    11, "Conglomerado y autoexcitación", "Cluster and self-exciting processes",
    "Ajustar modelos que explican la agregación, descubrir que el ajuste depende "
    "de un argumento que nadie escribe, y llevar la idea al tiempo.") + f"""
      <p>El módulo anterior dejó una pregunta sin cerrar: un plano en x e y no explica que los
        colegios estén cerca unos de otros, y una tendencia lo bastante flexible para tragárselo
        describe el dato sin explicarlo. Hace falta un modelo donde <strong>los puntos
        vengan en grupos</strong>, y hay tres familias clásicas. Dos tienen la misma forma: unos
        centros invisibles, que caen con intensidad <strong>κ</strong> (cuántos por unidad de
        área), y alrededor de cada uno una nube de hijos, de media <strong>μ</strong> por centro
        y apartados del centro lo que dice la <strong>escala</strong> —en Thomas como una normal,
        en Matérn uniformes en un disco—. La tercera, el Cox log-gaussiano, no tiene centros: la
        intensidad misma es un campo aleatorio, y los puntos se agrupan donde el campo sale alto;
        ahí μ es la media del campo, en escala logarítmica, y la escala es su alcance. Las tres
        producen grupos; solo dos los explican con padres.</p>

      <table class="tabla-datos">
        <caption>Los tres modelos ajustados al patrón urbano, sin tendencia
          (<code>~ 1</code>), cada uno por las dos correcciones con que se le puede estimar la
          K</caption>
        <thead><tr><th scope="col">Modelo</th><th scope="col">Qué supone</th>
          <th scope="col">Escala (isotrópica)</th><th scope="col">Escala (traslación)</th>
          <th scope="col">Segundos</th></tr></thead>
        <tbody>
{fila("Thomas", "hijos gaussianos alrededor de cada centro", n(_aj[("Thomas", "iso")]["parametros"]["scale"], 0) + " m", n(_aj[("Thomas", "translate")]["parametros"]["scale"], 0) + " m", n(_dv["Thomas"]["segundos_iso"], 1) + " / " + n(_dv["Thomas"]["segundos_trans"], 2))}{fila("Matérn", "hijos uniformes en un disco", n(_aj[("MatClust", "iso")]["parametros"]["scale"], 0) + " m", n(_aj[("MatClust", "translate")]["parametros"]["scale"], 0) + " m", n(_dv["MatClust"]["segundos_iso"], 1) + " / " + n(_dv["MatClust"]["segundos_trans"], 2))}{fila("Cox log-gaussiano", "la intensidad misma es un campo aleatorio", n(_aj[("LGCP", "iso")]["parametros"]["scale"], 0) + " m", n(_aj[("LGCP", "translate")]["parametros"]["scale"], 0) + " m", n(_dv["LGCP"]["segundos_iso"], 1) + " / " + n(_dv["LGCP"]["segundos_trans"], 2))}        </tbody>
      </table>

      <h3>El argumento que no aparece en la llamada</h3>

      <p>Mírese la columna de los segundos antes que la de las escalas. Los tres son procesos
        distintos —con tres verosimilitudes distintas que <code>kppm</code> ni siquiera evalúa— y
        tardan <strong>lo mismo</strong>: unos
        {n(_dv["Thomas"]["segundos_iso"], 0)} s cada uno. Cuando tres cosas distintas cuestan lo
        mismo, no se está pagando lo que uno cree estar pagando.</p>

      <p>Lo que se paga es <strong>K</strong>. <code>kppm</code> ajusta por contraste mínimo:
        estima la K empírica del patrón y busca los parámetros cuya K teórica más se le parezca.
        Y pide esa K con el <code>correction</code> por defecto, que sobre una ventana no
        rectangular incluye la <strong>isotrópica</strong> — la del capítulo 4, la que allí costaba
        555 veces la alternativa—. Un <code>statargs = list(correction = "translate")</code> baja
        el ajuste de {n(_dv["Thomas"]["segundos_iso"], 0)} s a
        {n(_dv["Thomas"]["segundos_trans"], 2)} s,
        {firma(n(_dv["Thomas"]["veces_mas_rapido"]), " veces más rápido")}.</p>

      <div class="note">
        <h4>Y no es un acelerón: es otra respuesta</h4>
        <p>Se comprobó antes de consagrarlo, y menos mal. Los mismos datos, el mismo modelo, el
          mismo <code>kppm</code>: con la isotrópica, la ciudad son conglomerados de
          <strong>{n(_aj[("Thomas", "iso")]["mu"], 1)}</strong> sedes con escala
          <strong>{n(_aj[("Thomas", "iso")]["parametros"]["scale"], 0)} m</strong>; con la de
          traslación, conglomerados de
          <strong>{n(_aj[("Thomas", "translate")]["mu"], 1)}</strong> con escala
          <strong>{n(_aj[("Thomas", "translate")]["parametros"]["scale"], 0)} m</strong> y la mitad
          de centros. Un {n(_dv["Thomas"]["parametros"]["kappa"], 1)} % en κ, un
          {n(_dv["Thomas"]["parametros"]["scale"], 1)} % en la escala y un
          {n(_dv["Thomas"]["mu_pct"], 1)} % en μ.</p>
        <p style="margin-bottom:0;">Tampoco es una rareza de esta ventana de 22 piezas: sobre
          <code>redwood</code> —62 puntos en un cuadrado, donde la isotrópica es instantánea y no
          hay ninguna tentación de cambiarla— las dos siguen dando μ =
          {n(_e5["isotropica"]["mu"], 2)} contra {n(_e5["traslacion"]["mu"], 2)}, un
          {n(_e5["diferencias_pct"]["mu"], 1)} %. <strong>El contraste mínimo no ajusta el modelo
          al patrón: lo ajusta a una <em>estimación</em> de K</strong>, y cambiar de estimador
          mueve los parámetros más que cambiar de modelo.</p>
      </div>

{sim("cap5-conglomerado", "Los tres modelos por las dos correcciones",
      "Cada par de barras es el mismo modelo estimado dos veces. Lo que hay que "
      "mirar no es cuál barra es más alta, sino cuánto se separan las dos del "
      "mismo par — y que el orden entre modelos apenas cambia.",
      aria="Gráfico de barras: los tres modelos de conglomerado —Thomas, MatClust y el Cox "
           "log-gaussiano—, cada uno con dos barras, la K isotrópica en rojo y la de traslación en verde. "
           "Los botones cambian lo que miden: la escala del conglomerado en metros, μ (los hijos por centro, "
           "que el Cox log-gaussiano no tiene y deja sin barra) o los segundos que tarda el ajuste, en escala "
           "logarítmica.")}
      <p>La consecuencia es una regla y no una preferencia: <strong>un ajuste de conglomerado sin
        decir con qué estimación de K se hizo está incompleto</strong>. En este material la
        corrección viaja dentro del dato, junto al ajuste, para que no se pueda desincronizar de
        la prosa que la comenta.</p>

{tabs("El mismo kppm con dos correcciones", R11.format(**_SUB11), PY11.format(**_SUB11))}
      <p>La pestaña de Python explica <em>por qué</em> pasa esto, y no es que el valle del
        contraste mínimo sea plano. Evaluada la K teórica de Thomas con los dos juegos de
        parámetros, las dos curvas se diferencian poco —un {pct(_vl["k_dif_pct"][0], 1)} a
        {ent(_vl["r_m"][0])} m, un {pct(_vl["k_dif_pct"][1], 1)} a {ent(_vl["r_m"][1])} m—, pero
        eso es porque las dos llevan el mismo $\\pi r^2$, que no depende de los parámetros. Lo que
        los parámetros fijan es el <strong>exceso</strong> sobre $\\pi r^2$, y ese se separa un
        {pct(_vl["exceso_dif_pct"][2], 1)} a {ent(_vl["r_m"][2])} m y un
        {pct(_vl["exceso_dif_pct"][3], 1)} a {ent(_vl["r_m"][3])} m. A r corto los dos ajustes
        coinciden en κσ² ({n(_vl["kappa_sigma2"]["iso"], 3)} y
        {n(_vl["kappa_sigma2"]["traslacion"], 3)}), que es lo que la K empírica fija ahí; κ —y con
        él μ— sale del exceso a r grande, donde las dos estimaciones de K, la isotrópica y la de
        traslación, se separan, y cambia {n(_vl["razon_inv_kappa"], 2)} veces. Dos descripciones
        muy distintas del mismo dato, y cada una ajusta bien a <em>su</em> estimación de K.</p>

      <h3>El cabo que el capítulo 4 dejó abierto</h3>

      <p>La decisión 3 de aquel capítulo conservó las {ent(m11["duplicados"]["repetidos"])} sedes
        que repiten la posición de otra —{ent(m11["duplicados"]["sitios"])} sitios,
        {ent(m11["duplicados"]["implicadas"])} sedes implicadas: varias sedes en un mismo
        edificio— y las midió en G y en K. Pero
        aquel capítulo <em>describía</em> y este <em>ajusta</em>, y un modelo de conglomerado que
        ve puntos coincidentes tiene que explicarlos con lo único que tiene: una escala diminuta.
        La hipótesis era que los duplicados descuadrarían el ajuste.</p>

      <p><strong>Se midió y la hipótesis es falsa</strong>, y por eso vale publicarla: quitando
        los {ent(m11["duplicados"]["repetidos"])} repetidos, la escala de Thomas pasa de
        {n(m11["duplicados"]["efecto"][0]["con_duplicados"]["scale"], 0)} m a
        {n(m11["duplicados"]["efecto"][0]["sin_duplicados"]["scale"], 0)} m —un
        {n(m11["duplicados"]["efecto"][0]["cambio_pct"]["scale"], 1)} %— y el mayor cambio entre
        los tres modelos y todos sus parámetros es de
        {firma(n(m11["duplicados"]["cambio_maximo_pct"], 1), " %")}. El capítulo cierra el cabo
        con una cifra en vez de dejar al lector suponiendo en cualquiera de los dos sentidos.</p>

      <h3>La z del módulo 9, con los conglomerados dentro</h3>

      <p>Con un modelo de conglomerado ajustado se puede cerrar la cuenta que el módulo 10 dejó
        abierta. <code>kppm</code> con la misma tendencia <code>~ xc + yc</code> devuelve
        <strong>los mismos coeficientes</strong> que el <code>ppm</code> del módulo 9 —ajusta
        primero el Poisson y encima el conglomerado—, pero sus errores estándar ya cuentan con que
        las sedes cercanas vienen juntas. Los tres modelos, cada uno con las dos correcciones:</p>

      <table class="tabla-datos" style="position:relative; overflow:visible; width:100%; min-width:30rem;">
        <caption>El coeficiente de <code>xc</code>, {n(_tc["coef"][0], 4)} por kilómetro, con el
          error estándar de cada ajuste</caption>
        <thead><tr><th scope="col" style="position:sticky; left:0; z-index:2;">Ajuste</th>
          <th scope="col">Error estándar</th><th scope="col">z</th>
          <th scope="col">Veces el de Poisson</th></tr></thead>
        <tbody>
{fila_fija("Poisson (<code>ppm</code>, módulo 9)", f'{_tc["poisson"]["ee"][0]:g}', n(_tc["poisson"]["z"][0], 2), "—")}{"".join(fila_fija(_NOMBRE_MODELO[t["modelo"]] + ", K " + _NOMBRE_CORR[t["correccion"]], f'{t["ee"][0]:g}', n(t["z"][0], 2), n(t["inflacion"][0], 2)) for t in _tc["ajustes"])}        </tbody>
      </table>

      <p>El error se multiplica entre {n(_tc["inflacion_xc_min"])} y
        {n(_tc["inflacion_xc_max"])} veces, y en ninguno de los seis la z pasa de
        {firma(n(_tc["z_xc_abs_max"]))} en valor absoluto, lejos del {n(_tc["z_critico"], 2)}
        con que se lee. <strong>Con los conglomerados dentro,
        del gradiente este-oeste no hay evidencia.</strong> La frase del módulo 9 solo era cierta
        bajo el supuesto que el módulo 10 tumbó, y por eso se escribió en condicional. La corrección vuelve a mover la respuesta,
        como en la tabla del principio —con la isotrópica el error crece menos—, pero esta vez no
        mueve el veredicto.</p>

      <p>Y la otra z del módulo 9, la de la distancia al centro, corre la misma suerte. Allí la z
        lineal era pequeña y quedaba en pie una relación curva, la que dibuja
        <code>rhohat</code>. Con un término cuadrático en la distancia, el Poisson da un Wald de
        {n(_cq["poisson"]["wald"], 1)} sobre dos grados de libertad, p =
        {f'{_cq["poisson"]["p"]:.2g}'}; con los conglomerados dentro, p =
        {" · ".join(n(c["p"], 3) + " (" + _NOMBRE_MODELO[c["modelo"]] + ")" for c in _cq["conglomerado"])},
        con la K de traslación. <strong>Tampoco de la relación curva hay evidencia</strong>:
        <code>rhohat</code> la describe, y describir no es contrastar.</p>

      <div class="note">
        <h4>Es el efecto de diseño del capítulo 1</h4>
        <p style="margin-bottom:0;">Allí la media de celdas correlacionadas variaba más de lo que
          su n prometía, y el cociente entre las dos varianzas se llamaba efecto de diseño. Aquí es
          lo mismo con un coeficiente: con Thomas y la K de traslación, la varianza de
          <code>xc</code> se multiplica por {firma(n(_tc["efecto_diseno"]))}, y las
          {ent(_tc["n"])} sedes informan del gradiente como
          {firma(n(_tc["n_efectivo"]))} independientes. Un error estándar calculado como si
          fueran {ent(_tc["n"])} no es un error pequeño: es la respuesta a otra pregunta.</p>
      </div>

      <h3>Y la misma idea en el tiempo: procesos autoexcitados</h3>

      <p>Thomas y Matérn suponen centros invisibles. En el tiempo hay una
        variante donde los centros son <em>los propios eventos</em>: cada uno sube la intensidad
        de los siguientes, que es lo que se llama un <strong>proceso de Hawkes</strong>.</p>

      <div class="formula">
        $$\\lambda(t) \;=\; \\mu \;+\; \\sum_{{t_i &lt; t}} \\alpha\\, e^{{-\\beta (t - t_i)}}$$
      </div>

      <p>Es el modelo de la réplica sísmica —cada terremoto dispara sus propias réplicas, y de ahí
        viene: Ogata lo llevó a la sismología y de paso dio el algoritmo con que se simula, el
        adelgazamiento— y el de la ráfaga de fraude —una tarjeta comprometida se usa varias veces
        seguidas—. Su parámetro
        que manda es la <strong>razón de ramificación</strong> α/β, el número esperado de hijos
        por evento: con {n(_hw["razon_ramificacion"], 4)} el proceso no explota, y su tasa media
        vale μ/(1 − α/β) = {n(_hw["tasa_teorica"], 4)} eventos por unidad de tiempo. La simulación
        da {n(_hw["tasa_simulada"], 4)}, así que la fórmula no se cita: se comprueba.</p>

{sim("cap5-hawkes", "Un Hawkes contra un Poisson de su misma tasa",
      "Los dos procesos tienen el mismo número de eventos y la misma tasa media. "
      "Lo único distinto es cómo se reparten, y el índice de dispersión lo mide: "
      "vale 1 bajo Poisson.", mandos=False,
      aria="Gráfico de barras: el índice de dispersión de los conteos —la varianza entre la media— de un "
           "proceso de Hawkes autoexcitado, en rojo, y de un Poisson de su misma tasa, en verde, con una "
           "línea gris discontinua en 1, lo que vale bajo Poisson. La barra del Hawkes mide "
           f"{n(_hw['veces_mas_agregado'], 1)} veces la del Poisson.")}
      <p>Con {ent(_hw["n_eventos"])} eventos cada uno, el índice de dispersión del Hawkes vale
        {firma(n(_hw["dispersion_hawkes"]))} y el del Poisson
        {firma(n(_hw["dispersion_poisson"]))}: {n(_hw["veces_mas_agregado"], 1)} veces más
        agregado con <em>la misma tasa media</em>. Dos salvedades que hacen honesta la cifra: el
        índice se cuenta en intervalos de {ent(_hw["ancho_intervalo"])} unidades y depende de ese
        ancho —con intervalos más anchos tiende a 1/(1 − α/β)² =
        {n(_hw["dispersion_limite"], 2)}—, y el del Poisson no vale 1 exacto porque es una
        simulación. Es la lección del capítulo 4 en una dimensión
        —la intensidad no describe el patrón— y la razón por la que un detector de fraude que
        modele las transacciones como Poisson va a subestimar sistemáticamente las ráfagas.</p>

{tabs("Un Hawkes por adelgazamiento de Ogata", R11B.format(**_SUB11B), PY11B.format(**_SUB11B))}
      <p>Y con esto el capítulo tiene todas las piezas: estimar la intensidad, elegirle el ancho,
        corregirle el borde, dividir dos, modelarla con covariables, leer los coeficientes,
        diagnosticar el ajuste y, cuando el diagnóstico dice que no basta, cambiar de familia de
        modelo y volver a leer con ella los coeficientes. El módulo siguiente lo comprueba y dice
        qué pasa de aquí al proyecto integrador.</p>
""" + CIERRE

# =====================================================================
# MÓDULO 12 · Autoevaluación y ejercicios guiados
# =====================================================================
import re as _re


def _codigo(texto):
    """Los backticks del enunciado pasan a <code>, no se borran.

    El capítulo 4 los quitaba, y con ellos se iba la única marca de que
    `bw.ppl` es una función y no una palabra. Aquí se convierten.
    """
    return _re.sub(r"`([^`]+)`", r"<code>\1</code>", texto)


def _pregunta(pide):
    """El trozo del enunciado, tal cual, convertido en encabezado.

    Solo se toca la primera letra y el cierre: «di cómo lo reconociste»
    pasa a «Di cómo lo reconociste.» y «¿se notaría…?» a «¿Se notaría…?».
    Reescribirlo aquí rompería el ancla que el auditor contrasta.
    """
    i = 1 if pide.startswith("¿") else 0
    t = pide[:i] + pide[i].upper() + pide[i + 1:]
    if i and not t.endswith("?"):
        return t + "?"
    return t if t[-1] in ".?!" else t + "."


def ejercicio(k, e):
    """El marcado de la CASA, no uno inventado.

    `cuenta_sitio.py` cuenta los ejercicios por `.ejercicio-guiado` y el
    desplegable se cablea por `.ejercicio-boton`; inventarse selectores
    deja un capítulo que se ve perfecto, con cero ejercicios contados y
    los botones muertos, sin un solo error en consola (A.13).
    """
    pasos = "".join(
        f'                <tr><th scope="row">{p["paso"]}</th>'
        f'<td>{p["valor"]:g}</td></tr>\n'
        for p in e["pasos"])
    # UNA RESPUESTA POR PREGUNTA (M5, 2026-09-24). La solución publicaba
    # los pasos y la lectura, y dos enunciados preguntaban cosas que ni lo
    # uno ni lo otro contestaba. Cada respuesta llega anclada a su pregunta
    # con un trozo literal del enunciado, que aquí se pinta como su
    # encabezado; si el ancla no está en el enunciado, la respuesta
    # contestaría a una pregunta que el estudiante no ve.
    resp = e["solucion"].get("respuestas") or []
    if not resp:
        sys.exit(f"PARADO: el ejercicio {k} llega sin respuestas; "
                 "regenera con genera_soluciones.R 5")
    for r in resp:
        if r["pide"] not in e["enunciado"]:
            sys.exit(f"PARADO: una respuesta del ejercicio {k} contesta a «{r['pide']}», "
                     "que su enunciado no pregunta")
    respuestas = "".join(
        f'            <p class="ejercicio-respuesta"><strong>{_codigo(_pregunta(r["pide"]))}</strong>\n'
        f'              {_codigo(r["respuesta"])}</p>\n'
        for r in resp)
    return f"""
        <div class="ejercicio-guiado">
          <p class="ejercicio-enunciado"><span class="ejercicio-numero">{k}.</span><strong>{e['titulo']}.</strong>
            {_codigo(e['enunciado'])}</p>
          <div class="ejercicio-acciones">
            <button type="button" class="ejercicio-boton" aria-expanded="false" aria-controls="cap5-e{k}-sol">
              <i class="fas fa-key" aria-hidden="true"></i> Solución <i class="fas fa-chevron-down" aria-hidden="true"></i>
            </button>
          </div>
          <div class="ejercicio-panel solucion" id="cap5-e{k}-sol" hidden>
            <table>
              <caption>Los pasos de la solución, calculados en R por <code>precalculo/genera_soluciones.R</code>.</caption>
              <thead><tr><th scope="col">Paso</th><th scope="col">Valor</th></tr></thead>
              <tbody>
{pasos}
              </tbody>
            </table>
{respuestas}            <p class="ejercicio-lectura">{_codigo(e['solucion']['lectura'])}</p>
          </div>
        </div>
"""


# Las soluciones viajan como e1…e5 y no como una lista: cada ejercicio es
# una clave, para que el auditor pueda nombrarlos.
EJERCICIOS = [S[f"e{i}"] for i in range(1, S["meta"]["n_ejercicios"] + 1)]
EJ = "".join(ejercicio(i + 1, e) for i, e in enumerate(EJERCICIOS))

MOD12 = cabecera(
    12, "Autoevaluación y ejercicios", "Self-assessment and guided exercises",
    "Comprobar lo aprendido, practicar sobre datos reales las decisiones que este "
    "capítulo obliga a declarar, y ver qué pasa de este bloque al proyecto integrador."
) + f"""      <p>El capítulo ha defendido una idea desde el módulo 1, y conviene decirla entera antes
        de comprobarla: <strong>una superficie de intensidad no es una descripción del dato, es
        una respuesta a una pregunta que alguien formuló</strong> —con qué ancho, con qué
        corrección, sobre qué ventana, contra qué referencia—. Los once módulos anteriores han ido
        enseñando dónde vive cada una de esas decisiones y qué pasa cuando no se escribe.</p>

      <p>Ocho preguntas, sin nota, que se suman a las cuatro del módulo 6. Cada opción trae su
        explicación, así que equivocarse aquí vale tanto como acertar.</p>

{quiz_html('cap5-quiz', 'Autoevaluación del capítulo 5',
           'Ocho preguntas sobre el estimador por núcleos, el ancho de banda, los '
           'selectores, la KDE como mapa de calor, covariables, ppm, el diagnóstico '
           'del ajuste y los procesos autoexcitados.')}

      <p>Y cinco ejercicios guiados con su solución calculada —uno más que el molde, porque el
        capítulo cubre tres semanas—. Los cinco terminan en una decisión que hay que defender, y
        cuatro de los cinco piden reconocer <em>un resultado que sale bien y no se puede
        creer</em>, que es lo que este capítulo entrena de verdad.</p>

{EJ}
      <div class="tip-box">
        <h4>Lo que pasa de aquí al proyecto integrador</h4>
        <p>Con este capítulo se cierra el bloque de patrones puntuales. El proyecto integrador no
          es de este bloque: es del Corte III y es de <strong>datos de área</strong> —polígonos
          con una variable cada uno y una matriz de pesos que dice quién es vecino de quién—. Su
          enunciado, sus hitos y su rúbrica están en la
          <a href="proyecto-integrador-corte-iii.html">guía del proyecto integrador</a>. Un patrón
          de puntos solo entra allí agregado: los eventos se cuentan por unidad y se convierten en
          una tasa, y el análisis de este capítulo es materia del Corte II, no el núcleo del
          proyecto.</p>
        <p style="margin-bottom:0;">Lo que sí pasa entero es un hábito: declarar por escrito,
          antes de la primera figura, las decisiones que cambian el resultado sin cambiar la
          llamada. En este bloque fueron seis: la <strong>ventana</strong> y por qué esa; el
          <strong>ancho de banda</strong> y qué selector lo eligió —o por qué ninguno—; la
          <strong>corrección de borde</strong> y qué conserva; y, si hay modelo, la
          <strong>cuadratura</strong>, la <strong>estimación de K</strong> con que se ajustó y
          la <strong>intensidad que divide la K inhomogénea</strong> del diagnóstico —la del
          modelo o una por núcleo, y con qué ancho—. En
          el proyecto ese hábito tiene nombre de entrega, el <strong>preregistro</strong>: el
          protocolo de inferencia que se congela antes de calcular un solo Moran.</p>
      </div>

      <div class="definition">
        <h4>Antes del parcial: el preparcial del Corte II</h4>
        <p style="margin-bottom:0;">El parcial del corte evalúa este capítulo y el anterior, del
          módulo 1 al 11 de cada uno. El <a href="preparcial-corte-2.html">preparcial del Corte
          II</a> los recorre con una pregunta por módulo y otras que cruzan los dos capítulos —cada
          opción con su explicación—, seis rutinas con su salida real, cinco ejercicios sobre un
          patrón que el curso no había usado, el oro de Murchison, y el catálogo de los errores que
          se repiten. No tiene nota y se puede repetir tantas veces como haga falta.</p>
      </div>

      <div class="tip-box">
        <h4>Dónde sigue esto</h4>
        <p style="margin-bottom:0;">El capítulo 6 cambia de tipo de dato: de puntos sueltos a
          <strong>datos de área</strong> —conteos y tasas por unidad administrativa— y a la
          matriz de pesos espaciales, que es la que decide quién es vecino de quién. La pregunta
          que abre aquel capítulo es prima de la que abrió éste: si aquí el ancho de banda lo
          decidía todo, allí lo decidirá la matriz. Los anteriores son
          <a href="capitulo-1-datos-espaciales.html">Datos espaciales y la primera ley de la
          geografía</a>, <a href="capitulo-2-crs-georreferenciacion.html">SIG, sistemas de
          referencia y georreferenciación</a>,
          <a href="capitulo-3-cartografia-maup.html">Cartografía estadística y el MAUP</a> —cuyo
          efecto de escala reaparece aquí cada vez que se cambia de rejilla— y
          <a href="capitulo-4-patrones-puntuales.html">Patrones puntuales: descripción, CSR y
          funciones de resumen</a>, que este capítulo continúa módulo a módulo.</p>
      </div>
""" + CIERRE



# =====================================================================
# MÓDULO 13 · Simulacro del quiz
# Las preguntas salen de `cap5_simulacro.json`, que escribe el exportador del Quiz 2 (fuera de
# este repositorio). Es una variante que NO está en el banco: publicar una de las del banco le daría
# a algún estudiante, en el quiz, la pregunta que estudió con tiempo ilimitado. Y llega sin clave ni
# retroalimentación: este capítulo es público. Mismo componente que el módulo 13 del capítulo 4, con
# los tres tipos que ese quiz no tenía: coincidencia, ordenamiento y respuesta numérica.
# =====================================================================
N_SIM = len(SIM["preguntas"])
QUIZ_C4 = {q["pregunta"] for q in SIM["preguntas"] if q["capitulo"] == "4"}   # las del quiz, sin contar dos veces la 2
QUIZ_C5 = {q["pregunta"] for q in SIM["preguntas"] if q["capitulo"] == "5"}
OTRA_FORMA = next(q for q in SIM["preguntas"] if q.get("forma"))   # la lectura de P02, la última
TIPOS_SIM = {q["tipo"] for q in SIM["preguntas"]}
MOD13 = cabecera(
    13, "Simulacro del quiz", "Mock quiz",
    "Medir, con el reloj puesto, si las decisiones de los módulos 6 a 11 del capítulo anterior y "
    "de los cuatro primeros de éste salen solas; y dejar por escrito las respuestas para "
    "contrastarlas en clase."
) + f"""      <p>El Quiz 2 del corte se presenta en Brightspace y dura <strong>{MINUTOS_QUIZ} minutos</strong>,
        con calculadora y uso de fórmulas escritas o impresas. Son {N_QUIZ} preguntas: {len(QUIZ_C4)} del
        capítulo 4 —el tamaño del cuadrante, las funciones de resumen, el borde y las envolventes,
        módulos 6 a 11— y {len(QUIZ_C5)} de éste, de los módulos 1 a 4: el estimador por núcleos, el
        ancho de banda, los selectores y la corrección de borde.</p>

      <p>No todas se contestan igual. Unas son de <strong>una respuesta</strong>; otras, de
        <strong>varias</strong>, y se califican con crédito parcial: los aciertos suman y los errores
        restan. Las hay de <strong>coincidencia</strong> (a cada fila, su respuesta; sobran dos),
        una de <strong>ordenamiento</strong> y dos piden una <strong>cifra</strong>: en Brightspace
        esas dos sortean sus datos para cada estudiante, y aquí van con unos valores fijos.</p>

      <p><strong>La pregunta 2 tiene dos formas</strong>, y Brightspace sortea cuál te toca. Una es
        una coincidencia: cada resumen de los módulos 7 a 9 del capítulo anterior con cómo se aparta
        de la CSR. La otra es la lectura de una figura con $\\hat G$, $\\hat F$ y la curva de la CSR,
        del módulo 7, y es de varias respuestas. El simulacro trae las dos: la coincidencia es la 2, y
        la lectura va al final, como la {OTRA_FORMA["n"]}, para que las demás conserven su número del
        quiz. Por eso aquí son {N_SIM} y el reloj da {MINUTOS_SIM} minutos: los {MINUTOS_QUIZ} del quiz
        y {MINUTOS_SIM - MINUTOS_QUIZ} más por la pregunta de más.</p>

      <p>Abajo está un simulacro con esa misma forma. <strong>No son las preguntas del quiz</strong>:
        es una variante aparte, con otros datos, que no se usa en Brightspace. Memorizar sus
        respuestas sirve de poco: salvo donde la respuesta es la propia tabla de un módulo —hacia
        dónde se aparta cada resumen, qué hace cada selector—, lo que se repite de una variante a
        otra es la <em>decisión</em> —qué celdas cuentan para el supuesto, desde dónde mide cada función de
        distancia, qué pieza de K falta, qué curva dice dónde está la estructura, qué afirma de verdad una
        banda— y esa es la que conviene tener
        automatizada antes de entrar.</p>

      <div class="warning">
        <h4>No se corrige aquí</h4>
        <p style="margin-bottom:0;">El simulacro no trae la clave ni la retroalimentación, y no
        las trae a propósito: esta página es pública, y una clave incrustada en ella la lee
        cualquiera desde el código fuente. Marca, anota tus respuestas —el resumen de abajo las
        junta en una línea— y contrástalas en clase o con el material: cada pregunta dice de qué
        módulos sale. En el quiz de verdad sí hay retroalimentación, y se abre cuando el quiz cierra.</p>
      </div>

{simulacro_html('cap5-simulacro', 'Simulacro del Quiz 2 · capítulos 4 y 5',
                f'{N_SIM} preguntas, {MINUTOS_SIM} minutos. Se marca y se cronometra; no se corrige.')}
      <div class="tip-box">
        <h4>Cómo aprovecharlo</h4>
        <p style="margin-bottom:0;">Hazlo una vez con el reloj y sin abrir nada: lo que falle
        ahí es lo que hay que repasar. Después repítelo con el material delante y mira cuánto
        tiempo te cuesta cada consulta, porque en el quiz ese tiempo sale del mismo presupuesto.
        Las que más se demoran son las de cuenta —la esperanza de cada celda recortada, el cociente
        de K, con o sin sus pesos, la intensidad en un punto—, y esas se abrevian sabiendo de antemano qué
        entra en cada término.</p>
      </div>

      <p>Con el quiz hecho, lo que queda del corte es el parcial. Para prepararlo está el
        <a href="preparcial-corte-2.html">preparcial del Corte II</a>, que recorre este capítulo y
        el anterior enteros y termina con cinco ejercicios para hacer de punta a punta.</p>
""" + CIERRE


MODULOS = (MOD1 + MOD2 + MOD3 + MOD4 + MOD5 + MOD6
           + MOD7 + MOD8 + MOD9 + MOD10 + MOD11 + MOD12 + MOD13)


# =====================================================================
# El registro del simulacro: lo que ve el estudiante, sin clave
# =====================================================================
# Un estimador con sombrero (K̂, λ̂) llega del exportador con el circunflejo
# COMBINANTE (U+0302), que ni Montserrat ni Fira Code traen: lo pone una fuente
# del sistema, que en negrita lo pierde y en otra máquina puede no centrarlo. Se
# pasa a TeX aquí, al pintar, y no en el exportador: el mismo texto va al CSV de
# Brightspace, que no tiene KaTeX. La forma, \(\hat K\), es la que el exportador
# ya usa en la pregunta 11 (\(\hat G(r)\)).
_SOMBRERO_TEX = {"λ": r"\lambda"}


def _sombreros(texto):
    def tex(c):
        if c in _SOMBRERO_TEX:
            return rf"\(\hat{_SOMBRERO_TEX[c]}\)"
        if not c.isascii():
            sys.exit(f"PARADO: «{c}\u0302» lleva sombrero y no está en _SOMBRERO_TEX")
        return rf"\(\hat {c}\)"
    trozos = texto.split("\u0302")
    return "".join(t[:-1] + tex(t[-1]) for t in trozos[:-1]) + trozos[-1]


def _pregunta_sim(q):
    # la otra forma de la pregunta 2 lo dice en su etiqueta: «11. cap. 4 · mód. 4.7 · la otra forma de la pregunta 2»
    forma = f" · {q['forma']}" if q.get("forma") else ""
    base = {"n": q["n"], "etiqueta": f"cap. {q['capitulo']} · mód. {q['modulos'].replace('-', '–')}{forma}",
            "tipo": q["tipo"], "enunciado": _sombreros(q["enunciado"])}
    for campo in ("opciones", "filas", "respuestas", "items", "unidades"):
        if campo in q:
            base[campo] = [_sombreros(x) for x in q[campo]] if isinstance(q[campo], list) else q[campo]
    return base


SIMULACRO_JS = (
    "    SIMULACROS['cap5-simulacro'] = "
    + json.dumps({"minutos": MINUTOS_SIM, "preguntas": [_pregunta_sim(q) for q in SIM["preguntas"]]},
                 ensure_ascii=False, indent=6).replace("\n", "\n    ")
    + ";\n")


# =====================================================================
# El bloque de datos del capítulo
# =====================================================================
COURSE_DATA = (
    "    const courseData = {\n      modules: [\n"
    + "".join(f"        {{ id: {i + 1}, title: {json.dumps(t, ensure_ascii=False)}, "
              f"subtitle: {json.dumps(s, ensure_ascii=False)} }},\n"
              for i, (t, s) in enumerate(TITULOS))
    + "      ]\n    };\n\n"
    + "    // Todas las cifras del capítulo, tal como salieron del precálculo.\n"
    + "    // El JavaScript no lleva ninguna escrita: las saca de aquí.\n"
    + "    const DATOS_CAP5 = " + json.dumps(D, ensure_ascii=False) + ";\n"
    + "    const SOL_CAP5 = " + json.dumps(S, ensure_ascii=False) + ";\n"
    + "    const D5 = DATOS_CAP5;\n"
)


# =====================================================================
# El arranque de la página: qué módulo se abre primero
#
# EL ENLACE PROFUNDO `#modulo-N` SE CABLEA AQUÍ, Y SOLO EN ESTE CAPÍTULO.
# Los enlaces «Leer en el material» de las diapositivas de clase terminan en
# `capitulo-5-intensidad-nucleos.html#modulo-N`, porque la skill que las
# construye da por hecho que el capítulo abre el módulo que nombra el
# fragmento. La plantilla no lo hace: arranca siempre con `loadModule(1)` y no
# lee `location.hash`. Resultado, sin un solo error en consola: cada enlace
# aterrizaba en el módulo 1 (solo `#modulo-1` acertaba, de casualidad), y se
# descubrió al abrir el sitio ya publicado, no al construir nada.
#
# Se arregla aquí y no en la plantilla porque la plantilla es de los seis
# capítulos: tocarla obliga a reensamblarlos todos y a volver a vigilar sus
# topes de tamaño. El capítulo 5 sustituye el bloque de arranque por uno que
# decide el módulo inicial; los demás capítulos no cambian.
#
# Tres decisiones que no son evidentes:
#  1. Se CAMBIA la llamada de arranque; no se añade una segunda detrás.
#     `loadModule` marca el módulo como visto y lo inicializa entero
#     (simuladores, mapas, matemática): abrir el 1 y saltar al N marcaría como
#     visto un módulo que nadie abrió y tiraría ese trabajo.
#  2. Solo vale el fragmento exacto `#modulo-N` con N un módulo que existe.
#     Cualquier otro (`#fn1`, `#modulo-99`, vacío) deja las cosas como
#     estaban: abre el 1 al cargar y NO cambia de módulo al navegar, porque un
#     ancla cualquiera de la página no puede mandar al lector al módulo 1.
#  3. `hashchange` cubre la página ya abierta: pegar otro `#modulo-N` en la
#     barra de direcciones no la recarga, y sin el oyente ese enlace no haría
#     nada.
# `prueba_ensambla_cap5.py` ejecuta esta lógica contra los enlaces de las
# diapositivas.
# =====================================================================
ARRANQUE_PLANTILLA = """    document.addEventListener('DOMContentLoaded', () => {
      renderNavigation();
      loadModule(1);
      setupEventListeners();
    });
"""

ARRANQUE_CAP5 = r"""    // Enlace profundo: «capitulo-5-intensidad-nucleos.html#modulo-N» abre el
    // módulo N. Devuelve 0 si el fragmento no es exactamente ese o si N no es
    // un módulo del capítulo.
    function moduloDeLaUrl() {
      const m = /^#modulo-(\d+)$/.exec(location.hash);
      const id = m ? Number(m[1]) : 0;
      return courseData.modules.some(mod => mod.id === id) ? id : 0;
    }

    document.addEventListener('DOMContentLoaded', () => {
      renderNavigation();
      loadModule(moduloDeLaUrl() || 1);
      setupEventListeners();
    });

    // Con la página ya abierta, pegar otro #modulo-N en la barra de direcciones
    // no la recarga: solo avisa de que cambió el fragmento.
    window.addEventListener('hashchange', () => {
      const id = moduloDeLaUrl();
      if (id && id !== currentModuleId) loadModule(id);
    });
"""


# =====================================================================
# Los mapas
#
# LOS RÁSTERES VIAJAN EMPAQUETADOS, y la ida y vuelta se comprueba AQUÍ.
# `ida_y_vuelta()` comprime y deshace en el acto: si el resultado no es el
# original byte a byte, el ensamblado para. Un ráster mal comprimido no
# revienta —se dibuja distinto—, y un mapa de calor mentido se ve igual de
# plausible que uno correcto.
# =====================================================================
def _empaqueta(mapa):
    return ida_y_vuelta(mapa) if mapa.get("modo") == "rejilla" else mapa


def geomapa(ident, clave, extra="", *, descripcion):
    fuente = json.dumps(_empaqueta(M[clave]), ensure_ascii=False)
    desc = ", descripcion: " + json.dumps(descripcion, ensure_ascii=False)
    return f"    GEOMAPAS['{ident}'] = {{ fuente: {fuente}{extra}{desc} }};\n"


def _etq(texto):
    return ", etiqueta: " + json.dumps(texto, ensure_ascii=False)


# =====================================================================
# «DESCRIBIR EL MAPA» (2026-11-02): LO QUE SE VE, NO LO QUE ES.
#
# La etiqueta de cada mapa dice qué es; la descripción, qué enseña: dónde
# está lo alto, cuántas manchas, en qué localidad. El motor la pone en un
# desplegable cerrado bajo el mapa y en una copia oculta enlazada al lienzo,
# que es la que oye el lector de pantalla. Las cifras y los nombres los
# publica `genera_cap5.R` («lo que se ve en cada mapa») y los rehace
# `audita_cap5.py` por otro camino; aquí solo se les da forma. Cada frase de
# forma («una sola mancha», «más bajos», «no en la misma localidad») tiene
# detrás su guarda, en R o en `main()`. `revisa_textos` para el ensamblado
# si un mapa del documento se queda sin la suya.
# =====================================================================
from describe_mapa import lista_y, revisa_textos  # noqa: E402

_CQ, _B6 = m1["cuadrantes"], m6["bogota"]


def _sedes(k):
    return "ninguna" if k == 0 else ("una" if k == 1 else ent(k))


def _mayuscula(t):
    return t[:1].upper() + t[1:]


def _el(zonas):
    return lista_y([f"el {z}" for z in zonas])


def _picos(capa, unidad, cifra):
    p = m5["capas"][capa]["picos"]
    return (f"el más alto, {cifra(p[0]['valor_km2'])} {unidad}, cae en {p[0]['localidad']}, en el "
            f"{p[0]['zona']} de la ciudad; le siguen {p[1]['localidad']} ({cifra(p[1]['valor_km2'])}) y "
            f"{p[2]['localidad']} ({cifra(p[2]['valor_km2'])})")


DESC_KENNEDY = (
    "Las sedes no se reparten parejo dentro del contorno de la localidad. En la rejilla de "
    f"{_CQ['nx']} × {_CQ['nx']} que el módulo usa enseguida, el máximo —{ent(_CQ['conteo_max'])} sedes en "
    f"una celda— cae en {_el(_CQ['zonas_conteo_max'])} de Kennedy, y la celda más vacía "
    + ("no tiene ninguna" if _CQ["conteo_min"] == 0 else f"tiene {_sedes(_CQ['conteo_min'])}")
    + ". El grupo más apretado —el foco que el núcleo más estrecho del módulo 2 levanta más alto— está "
    f"en el {FAM['foco']['zona']}.")


def _desc_familia(i):
    k, ult = FAM["focos"][i], i == FAM["n"] - 1
    paso = f"{n(FAM['paso_foco_km2'], 2)} sedes por km²"
    t = (f"Con σ = {n(FAM['sigmas_m'][i], 0)} m "
         + (f"se distinguen {ent(k)} focos, cerros que se levantan al menos un tramo de color de la "
            f"leyenda ({paso}) sobre lo que los separa; el más alto" if k > 1 else
            f"queda un solo foco que se levante un tramo de color de la leyenda ({paso}); su cima")
         + f", {n(FAM['max_km2'][i], 1)} sedes por km², está en el {FAM['zona_maximo'][i]} de Kennedy.")
    if i == 0:
        t += (" Son grupos de sedes y no colegios sueltos: una sede sola levanta "
              f"{n(FAM['foco']['pico_una_sede_km2'], 2)} sedes por km², que no pasa del primer color.")
    elif k == 1:
        t += (" Lo demás es relieve suave" + (": una sola mancha que ya no distingue barrios." if ult
                                             else ", de menos de un tramo de color."))
    return t + (f" La escala de color es la misma para los {ent(FAM['n'])} anchos: al abrir el núcleo el "
                "mapa entero se aclara.")


DESC_FAMILIA = [_desc_familia(i) for i in range(FAM["n"])]

_P_OF = m5["capas"]["oferta"]["picos"]
DESC_OFERTA = (
    "La oferta de colegios no tiene un solo centro: la ciudad se cubre de picos separados por zonas "
    "claras. " + _mayuscula(_picos("oferta", "sedes por km²", lambda v: n(v, 2))) + ".")
DESC_BACHILLERATO = (
    "Sin las sedes de primaria el mapa conserva el dibujo de la oferta, con todos los picos más bajos: "
    + _picos("grado_11", "sedes por km²", lambda v: n(v, 2)) + ".")
_P_11 = m5["capas"]["grado_11"]["picos"]
DESC_ESTUDIANTES = (
    "Pesadas por sus evaluados, las mismas sedes mueven lo alto del mapa: "
    + _picos("estudiantes", "evaluados por km²", ent)
    + f". En el mapa de arriba —las mismas sedes, sin pesar— el pico estaba en {_P_11[0]['localidad']}: "
      "donde hay más edificios no es donde hay más estudiantes.")

# Las tres localidades con más área de mayoría oficial (la tabla de R ya
# viene ordenada así) y las tres de proporción media más baja. Las primeras
# van con «el sur», que su zona sostiene (guarda en `main()`); las segundas
# van sin punto cardinal: por tercios de la caja de la ciudad, Chapinero cae
# en el oriente y Teusaquillo en el centro, y «el norte» habría sido el mapa
# de la memoria, no el de la rejilla.
_MAY = _B6["por_localidad"][:3]
_CAFE = sorted(_B6["por_localidad"], key=lambda f: f["p_media"])[:3]
DESC_PROPORCION = (
    "Café donde dominan las privadas, verde donde dominan las oficiales y gris claro cerca de la mitad. "
    "El café más oscuro está en "
    + lista_y([f"{f['localidad']} ({n(f['p_media'], 2)} de oficiales en promedio)" if k == 0
               else f"{f['localidad']} ({n(f['p_media'], 2)})" for k, f in enumerate(_CAFE)])
    + ". El verde está en el sur: lo oficial es mayoría en el "
    + lista_y([f"{n(f['pct_area_mayoria'], 0)} % del área urbana de {f['localidad']}" for f in _MAY])
    + f". En toda la ciudad lo es en el {n(_B6['pct_area_mayoria'], 1)} % del área.")
DESC_SECTOR = (
    f"En azul las {ent(_B6['oficiales'])} oficiales y en naranja las {ent(_B6['privadas'])} privadas. Lo "
    "que cambia de una punta a otra de la ciudad es la proporción: en el tercio sur el "
    f"{n(_B6['pct_oficiales_tercio_sur'], 1)} % de las sedes son oficiales, y en el tercio norte el "
    f"{n(_B6['pct_oficiales_tercio_norte'], 1)} %. El mapa de arriba es esta mezcla suavizada.")

DESCRIPCIONES = {
    "cap5-kennedy": [DESC_KENNEDY], "cap5-familia": DESC_FAMILIA,
    "cap5-oferta": [DESC_OFERTA], "cap5-bachillerato": [DESC_BACHILLERATO],
    "cap5-estudiantes": [DESC_ESTUDIANTES], "cap5-proporcion": [DESC_PROPORCION],
    "cap5-sector": [DESC_SECTOR],
}


# LA FAMILIA DEL DESLIZADOR ES UNA FUNCIÓN, Y BUSCA POR SIGMA.
# El capítulo 1 pagó esta lección dos veces (T1.2 y T1.3): emparejar dos
# listas por su posición las descuadra en silencio. Y este capítulo casi la
# paga una tercera, porque el mismo sigma salía con ocho dígitos en un JSON
# y con diez en el otro — así que la clave no coincidía ni consigo misma.
# Se arregló redondeando sigma en el origen; la comprobación de que las dos
# listas siguen casando está en `main()` y para el ensamblado.
FAMILIA_JS = (
    "    // Las siete superficies, con su sigma dentro de cada una.\n"
    "    const FAM5 = " + json.dumps([_empaqueta(g) for g in M["kennedy_familia"]],
                                     ensure_ascii=False) + ";\n"
    "    // POR SU SIGMA, NUNCA POR SU POSICIÓN. Ver T1.2 y T1.3 del plan.\n"
    "    function superficieDeSigma(s) { return FAM5.find(g => g.sigma_m === s); }\n"
    "    let famIdx = 0;\n"
    "    // Lo que se ve con cada sigma, en el orden de `sigmas_m`: lo elige el\n"
    "    // mismo `famIdx` que elige la superficie.\n"
    "    const DESC5_FAMILIA = " + json.dumps(DESC_FAMILIA, ensure_ascii=False) + ";\n"
)

# LA TABLA DE RESPALDO DEL DESLIZADOR, y es la lección del A.20.2 del
# capítulo 4 aplicada aquí: siete mapas y ninguna vía al dato para quien
# no ve el lienzo. El módulo 2 dice «mueve el deslizador y mira la ciudad,
# no la cifra», y su tesis —que el ancho lo decide todo— se sostiene sobre
# SIETE máximos de los que la prosa solo publica el primero y el último.
# Los cinco de en medio viven únicamente dentro del simulador. Para quien
# no ve el mapa, esta tabla ES el módulo.
#
# Aquí no se calcula nada: `celdas_por_sigma` sale de dividir dos cifras
# que R publica, y esa división la hace el navegador igual que la hace el
# simulador de al lado, sobre el mismo dato y a la vista.
TABLA_FAMILIA = """, tabla: function () {
        const f = D5.m2.familia;
        const filas = f.sigmas_m.map((s, i) =>
          `<tr><th scope="row">${n5(s, 0)} m</th>`
          + `<td>${n5(s / f.celda_m, 1)}</td>`
          + `<td>${n5(f.max_km2[i], 1)}</td></tr>`).join('');
        return `<table><caption>Las ${f.n} superficies del deslizador, `
          + `sobre la misma rejilla de ${f.nx}\u00d7${f.ny} celdas de `
          + `${n5(f.celda_m, 0)} m. La escala de color es común a las siete: `
          + `por eso la mancha se apaga al abrir el n\u00facleo.</caption>`
          + `<thead><tr><th scope="col">Ancho de banda \u03c3</th>`
          + `<th scope="col">Celdas por \u03c3</th>`
          + `<th scope="col">Intensidad m\u00e1xima (por km\u00b2)</th></tr></thead>`
          + `<tbody>${filas}</tbody></table>`;
      }"""


GEOMAPAS_JS = (
    FAMILIA_JS
    + geomapa('cap5-kennedy', 'kennedy_puntos',
              _etq(f'Las {ent(m1["ventana"]["n"])} sedes educativas que caen dentro de la ventana de '
                   f'{m1["ventana"]["nombre"]}, dibujadas como una nube de puntos con el contorno de la '
                   'localidad.'), descripcion=DESC_KENNEDY)
    + "    GEOMAPAS['cap5-familia'] = {\n"
      "      fuente: () => superficieDeSigma(D5.m2.familia.sigmas_m[famIdx]),\n"
      "      paleta: 'naranja',\n"
      "      etiqueta: 'Intensidad de sedes educativas en Kennedy estimada por núcleos, "
      "sobre una rejilla de " + str(FAM["nx"]) + " por " + str(FAM["ny"]) + " celdas; "
      "el ancho de banda se controla con el deslizador.',\n"
      "      descripcion: () => DESC5_FAMILIA[famIdx]"
      + TABLA_FAMILIA + "\n    };\n"
    + geomapa('cap5-oferta', 'ciudad_oferta', ", paleta: 'naranja'" + _etq(
        'Intensidad de sedes educativas sobre la ventana urbana de Bogotá, estimada '
        f'por núcleos gaussianos con sigma de {ent(D["m5"]["sigma_m"])} metros: la oferta de colegios.'),
        descripcion=DESC_OFERTA)
    + geomapa('cap5-bachillerato', 'ciudad_bachillerato', ", paleta: 'naranja'" + _etq(
        'Intensidad de las sedes con grado 11 sobre la ventana urbana, con el mismo ancho de '
        'banda y sin pesos: el paso intermedio entre la oferta y los estudiantes.'),
        descripcion=DESC_BACHILLERATO)
    + geomapa('cap5-estudiantes', 'ciudad_estudiantes', ", paleta: 'naranja'" + _etq(
        'La misma estimación sobre las sedes con grado 11, pesada cada una por sus '
        'evaluados en Saber 11: dónde están los estudiantes, no los edificios.'),
        descripcion=DESC_ESTUDIANTES)
    + geomapa('cap5-proporcion', 'proporcion_oficial', ", paleta: 'divergente'" + _etq(
        'Proporción de sedes oficiales: en cada sitio, la intensidad de las oficiales dividida por la '
        'de todas las sedes, las dos estimadas por núcleos; la escala va fija de cero a uno y el punto '
        'medio es la mitad.'), descripcion=DESC_PROPORCION)
    + geomapa('cap5-sector', 'sector_puntos', _etq(
        f'Las mismas sedes sin suavizar, con un color por sector: {ent(D["m6"]["bogota"]["oficiales"])} '
        f'oficiales y {ent(D["m6"]["bogota"]["privadas"])} privadas dentro del perímetro urbano.'),
        descripcion=DESC_SECTOR)
)


# =====================================================================
# EL PREÁMBULO DE JAVASCRIPT DEL CAPÍTULO, Y NO ES DECORACIÓN.
#
# `n5`, la paleta y las tres fábricas de control NO las trae la
# plantilla: las define cada capítulo. Suponerlas costó un
# `ReferenceError` en el capítulo 2 que se llevó por delante
# `iniciarSimuladores()` ENTERO —no el simulador que fallaba: todos—
# porque el bucle no atrapa (A.13, nº 4). Y volvió a pasar aquí: los
# módulos 1 y 2 se escribieron llamando a `grafico()`, `deslizador()`,
# `n5()` y `COLOR`, cuatro nombres que no existían en ninguna parte, así
# que el único simulador del capítulo estaba muerto desde que se escribió
# y el ensamblador informaba «1 simulador» sin inmutarse. Un simulador
# que no arranca no deja hueco en la página: deja el lienzo en blanco.
#
# `.geomapa-boton` y `.control-slider` son las clases de la CASA —están
# en el CSS de la plantilla— y no unas inventadas aquí. Es la lección del
# A.13: un marcado propio se ve perfecto y no lo cuenta nadie.
# =====================================================================
JS_PREAMBULO = r"""
    const n5 = (x, d) => Number(x).toFixed(d == null ? 5 : d);
    const mil5 = x => Math.round(Number(x)).toLocaleString('es-ES').replace(/\./g, ' ');
    // Notación científica para las intensidades de orden 1e-07, que en este
    // capítulo son casi todas las de la ciudad. Con punto, como la prosa que
    // tiene al lado: hasta M6 escribía «3,448e-25» junto a un «3.448e-25».
    const exp5 = (x, d) => Number(x).toExponential(d == null ? 2 : d);

    // Fuera de COLORES_GRAFICO a propósito: cuatro colores no llegan para
    // seis series y la paleta de la casa no separa bien en daltonismo.
    const C5 = { verde: '#1a7358', naranja: '#FF6600', gris: '#8a8a8a',
                 azul: '#0072B2', rojo: '#D55E00', morado: '#7B3FA0',
                 // bw.scott en el módulo 3: el de las diapositivas, oscuro para el contraste.
                 scott: '#8A3D00',
                 verdeSuave: 'rgba(26,115,88,0.18)', grisSuave: 'rgba(138,138,138,0.18)' };

    function lectura5(raiz, pares) {
      const caja = raiz.querySelector('.simulador-lectura');
      if (!caja) return;
      caja.innerHTML = pares.map(p =>
        `<span class="lectura-item"><span class="lectura-etiqueta">${p[0]}</span> ` +
        `<span class="lectura-valor">${p[1]}</span></span>`).join('');
    }

    // Botonera sobre `.geomapa-boton`, la clase de la casa. `activo` existe
    // porque hay estado que sobrevive a salir del módulo y volver: sin él,
    // los botones se redibujan con el primero marcado mientras el gráfico
    // sigue en el que el estudiante eligió (lección de T1.3).
    function botonera5(raiz, ops, alPulsar, activo) {
      const cont = raiz.querySelector('.simulador-controles');
      if (!cont) return;
      const ini = Math.max(0, activo || 0);
      cont.innerHTML = ops.map((o, i) =>
        `<button type="button" class="geomapa-boton${i === ini ? ' activo' : ''}" ` +
        `aria-pressed="${i === ini}" data-i="${i}">${o}</button>`).join('');
      cont.addEventListener('click', e => {
        const b = e.target.closest('.geomapa-boton');
        if (!b) return;
        cont.querySelectorAll('.geomapa-boton').forEach(x => {
          x.classList.remove('activo');
          x.setAttribute('aria-pressed', 'false');
        });
        b.classList.add('activo');
        b.setAttribute('aria-pressed', 'true');
        alPulsar(+b.dataset.i);
      });
    }

    // Deslizador sobre una lista DISCRETA de posiciones medidas, copiado
    // del capítulo 1: `opciones` es [[valor, rótulo]] y lo que se anuncia
    // por `aria-valuetext` es la MAGNITUD, no la posición.
    function deslizador5(raiz, opciones, etiqueta, iniPos, alCambiar) {
      const cont = raiz.querySelector('.simulador-controles');
      const id = 'ctl-' + Math.random().toString(36).slice(2, 10);
      const caja = document.createElement('div');
      caja.className = 'control-slider';
      caja.style.gridColumn = '1 / -1';
      const rotulo = document.createElement('label');
      rotulo.setAttribute('for', id);
      rotulo.append(etiqueta);
      const salida = document.createElement('output');
      rotulo.appendChild(salida);
      const input = document.createElement('input');
      input.type = 'range'; input.id = id;
      input.min = 0; input.max = opciones.length - 1; input.step = 1; input.value = iniPos;
      const pinta = () => {
        const o = opciones[+input.value];
        salida.textContent = o[1];
        input.setAttribute('aria-valuetext', etiqueta + ': ' + o[1]);
      };
      input.addEventListener('input', () => { pinta(); alCambiar(opciones[+input.value][0]); });
      pinta();
      caja.appendChild(rotulo); caja.appendChild(input); cont.appendChild(caja);
    }

    // CONTRATO DEL MOTOR: un simulador DEVUELVE sus gráficos, para que
    // `destruirSimuladores()` pueda matarlos. No existe `registrarGrafico`.
    function grafico5(raiz, tipo, data, opciones) {
      return new Chart(raiz.querySelector('canvas').getContext('2d'), {
        type: tipo, data: data,
        options: Object.assign({ responsive: true, maintainAspectRatio: false,
                                 animation: false }, opciones || {})
      });
    }

    const curva5 = (xs, ys) => xs.map((x, i) => ({ x: x, y: ys[i] }))
      .filter(p => Number.isFinite(p.x) && Number.isFinite(p.y));

    const ejesXY = (tx, ty) => ({
      x: { type: 'linear', title: { display: true, text: tx } },
      y: { title: { display: true, text: ty } }
    });
"""


SIMULADORES_JS = JS_PREAMBULO + r"""
    // --- Módulo 2 · el pico contra el ancho de banda -----------------
    // La curva NO se mueve: el ancho ya es su eje horizontal. Lo que se
    // mueve es el marcador y el mapa de al lado.
    SIMULADORES['cap5-anchos'] = function (raiz) {
      const f = D5.m2.familia;
      const g = grafico5(raiz, 'line', {
        labels: f.sigmas_m.map(s => n5(s, 0) + ' m'),
        datasets: [{ label: 'intensidad máxima (por km²)', data: f.max_km2,
                     borderColor: C5.verde, backgroundColor: C5.verdeSuave,
                     fill: true, tension: 0.3, pointRadius: 3 }]
      }, { scales: { y: { beginAtZero: true, title: { display: true, text: 'sedes por km²' } },
                     x: { title: { display: true, text: 'ancho de banda σ (pasos ×√2)' } } } });

      const lee = () => lectura5(raiz, [
        ['ancho de banda σ', n5(f.sigmas_m[famIdx], 0) + ' m'],
        ['celdas por σ', n5(f.sigmas_m[famIdx] / f.celda_m, 1)],
        ['intensidad máxima', n5(f.max_km2[famIdx], 1) + ' por km²'],
        ['contra el σ más estrecho', '×' + n5(f.max_km2[famIdx] / f.max_km2[0], 2)]]);

      const pinta = () => {
        g.data.datasets[0].pointRadius = f.sigmas_m.map((_, i) => i === famIdx ? 7 : 3);
        g.update('none');
      };
      // Las posiciones se DERIVAN de las superficies que existen de verdad:
      // si alguna faltara, el control no ofrecería su posición.
      const hay = f.sigmas_m.map((s, i) => [i, n5(s, 0) + ' m'])
                            .filter(par => superficieDeSigma(f.sigmas_m[par[0]]));
      famIdx = hay[0][0];
      deslizador5(raiz, hay, 'ancho de banda σ', 0, v => {
        famIdx = v;
        const m = document.querySelector('[data-geomapa="cap5-familia"]');
        if (m && m.__geomapa) m.__geomapa.dibuja();
        lee(); pinta();
      });
      lee(); pinta();
      return [g];
    };

    // --- Módulo 3 · los cuatro selectores ----------------------------
    SIMULADORES['cap5-selectores'] = function (raiz) {
      const VENT = ['kennedy', 'urbana'];
      const ETQ = ETQ_VENTANAS5();
      const NOM = ['diggle', 'ppl', 'CvL', 'scott'];
      let i = 0;
      const g = grafico5(raiz, 'bar', { labels: NOM.map(k => 'bw.' + k), datasets: [] }, {
        scales: { y: { beginAtZero: true, title: { display: true, text: 'σ (metros)' } } },
        plugins: { legend: { labels: { filter: it => it.text !== '' } } }
      });
      const pinta = () => {
        const s = D5.m3[VENT[i]], v = NOM.map(k => s.sigmas_m[k]);
        // EL SUELO DE LA VENTANA QUE SE MIRA, no el de la ciudad (M11 de la
        // segunda revisión): Kennedy se dibuja con celdas de 78 m y allí caben los cuatro.
        const suelo = s.sigma_minimo_dibujable_m;
        g.data.datasets = [
          { type: 'bar', label: 'σ elegido', data: v,
            backgroundColor: v.map(x => x < suelo ? C5.rojo : C5.verde) },
          { type: 'line', label: 'σ mínimo dibujable en esta ventana',
            data: NOM.map(() => suelo), borderColor: C5.gris, borderDash: [5, 4],
            borderWidth: 1.5, pointRadius: 0 }
        ];
        g.update();
        const orden = NOM.slice().sort((a, b) => s.sigmas_m[a] - s.sigmas_m[b]);
        lectura5(raiz, [
          ['ventana', ETQ[i]],
          ['n', mil5(s.n)],
          ['σ mínimo dibujable', n5(suelo, 0) + ' m (' + D5.m2.familia.celdas_por_sigma +
                                 ' celdas de ' + n5(s.celda_m, 0) + ' m)'],
          ['por debajo, en rojo', s.bajo_el_suelo.length
            ? s.bajo_el_suelo.map(k => 'bw.' + k).join(' y ') : 'ninguno'],
          ['el más estrecho', 'bw.' + orden[0] + ' · ' + n5(s.sigmas_m[orden[0]], 0) + ' m'],
          ['el más ancho', 'bw.' + orden[3] + ' · ' + n5(s.sigmas_m[orden[3]], 0) + ' m'],
          ['cuánto discrepan', '×' + n5(s.razon, 2)],
          ['de menor a mayor', orden.join(' < ')]]);
      };
      botonera5(raiz, ETQ, k => { i = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 3 · las curvas del criterio (2026-11-03) ---------------
    // Los rótulos de las dos ventanas salen del JSON: hasta esta fecha el
    // simulador de barras escribía «262» y «2 107» a mano. El millar va con
    // el espacio fino de la prosa: `toLocaleString('es-ES')` no agrupa los
    // números de cuatro cifras y escribía «2107».
    const miles5 = (x, sep) => String(Math.round(Number(x))).replace(/\B(?=(\d{3})+(?!\d))/g, sep || ' ');
    // Los ejes, con el fino, como los de la plantilla (decisión de Javier,
    // 2026-11-04): en el lienzo mide 1.4-1.7 px y detrás de un «1» apenas se
    // ve, y se acepta así. En los botones, que son texto de la página, el duro.
    const DURO5 = '\u00a0';
    function ETQ_VENTANAS5() {
      // En un botón el espacio fino casi no se ve («2107»): allí, el duro.
      return [D5.m1.ventana.nombre + ' (' + miles5(D5.m3.kennedy.n, DURO5) + ' sedes)',
              'Ciudad entera (' + miles5(D5.m3.urbana.n, DURO5) + ' sedes)'];
    }
    // El eje de σ es LOGARÍTMICO, como la rejilla de búsqueda, cuyos anchos
    // crecen en proporción; las marcas de sus divisiones se fijan a mano
    // porque las de Chart.js sobre un eje logarítmico son ilegibles.
    const ejeSigma5 = (min, max, titulo, tics) => ({
      type: 'logarithmic', min: min, max: max,
      title: { display: true, text: titulo },
      afterBuildTicks: ax => {
        ax.ticks = (tics || [1, 3, 10, 30, 100, 300, 1000, 3000, 10000, 30000])
          .filter(v => v >= ax.min && v <= ax.max).map(v => ({ value: v }));
      },
      ticks: { autoSkip: false, callback: v => (v >= 1000 ? miles5(v) : String(v)) }
    });
    // Los rótulos de los ejes con el formato de la prosa —el menos tipográfico,
    // el millar con espacio fino—, y sin los extremos que Chart.js añade al
    // fijar min y max: salían como «-3,043.5», ni redondos ni con el punto
    // decimal de la casa.
    const fmtEje5 = v => {
      const a = Math.abs(v);
      return (v < 0 ? '\u2212' : '') + (a >= 1000 ? miles5(a) : String(+a.toFixed(2)));
    };
    // Los límites de cada franja se redondean a un paso limpio (1, 2, 2.5 o 5
    // por una potencia de 10): con min y max sin redondear, Chart.js los pinta
    // como dos rótulos más, «40.75» o «−1.53». Las líneas verticales usan los
    // mismos límites, para cruzar la franja entera.
    const redondea5 = (lo, hi) => {
      const bruto = (hi - lo) / 4, e = Math.pow(10, Math.floor(Math.log10(bruto)));
      const paso = [1, 2, 2.5, 5, 10].map(m => m * e).find(q => q >= bruto);
      return [Math.floor(lo / paso) * paso, Math.ceil(hi / paso) * paso];
    };
    // Una franja de un gráfico apilado: cada nota en su escala, el mismo eje σ.
    // OJO: Chart.js apila la PRIMERA escala definida ABAJO, así que se definen
    // de abajo arriba (la primera versión salió al revés de lo que dice el texto).
    // `titulo = false` lo oculta: en el teléfono, con tres franjas, el título
    // girado pisaba los números del eje (se comía el «−» de «−3 000»), y allí
    // la leyenda ya nombra cada franja por su color.
    const franja5 = (min, max, titulo, conTitulo) => ({
      type: 'linear', stack: 'franjas', stackWeight: 1, offset: true, min: min, max: max,
      title: { display: conTitulo !== false, text: titulo }, ticks: { maxTicksLimit: 6, callback: fmtEje5 },
      // Las franjas de una pila comparten el ancho de la PRIMERA, y la de
      // bw.diggle tiene rótulos cortos: los de bw.ppl en la ciudad, «−24 000»,
      // salían cortados. Un ancho fijo que quepa en todas.
      afterFit: ax => { ax.width = conTitulo === false ? 60 : 84; }
    });
    // Una línea vertical en una franja: dos puntos con la misma x.
    const vertical5 = (x, eje, lo, hi, color, dash, etiqueta) => ({
      type: 'line', label: etiqueta || '', data: [{ x: x, y: lo }, { x: x, y: hi }], yAxisID: eje,
      borderColor: color, borderDash: dash, borderWidth: 1.5, pointRadius: 0, fill: false });
    // Los puntos de una rejilla con su índice, sin los -inf (null): el radio
    // de cada punto tiene que ir con SU punto, no con la posición tras filtrar.
    const nodos5 = (hs, vs) => hs.map((x, i) => ({ x: x, y: vs[i], i: i })).filter(p => p.y != null);
    // La nota de bw.ppl se mira cerca de su cima: por debajo, la curva cae hasta
    // menos infinito y aplastaría la parte en la que se decide.
    const cimaPpl5 = cv => {
      const vivos = cv.filter(v => v != null), alto = Math.max(...vivos), fin = cv[cv.length - 1];
      return [alto - 3 * (alto - fin), alto + 0.2 * (alto - fin)];
    };
    const sinLeyenda5 = { legend: { labels: { filter: it => it.text !== '', boxHeight: 2 } } };

    SIMULADORES['cap5-ejemplo-ppl'] = function (raiz) {
      const K = D5.m3.curvas.kennedy, E = K.ejemplo, P = K.ppl;
      const h = E.h_m, h16 = P.nodos16_m;
      const yN = redondea5(...cimaPpl5(P.cv));
      const altoM = redondea5(0, 1.05 * Math.max(...E.apinada.marca_km2, ...E.aislada.marca_km2))[1];
      const imax = P.cv16.reduce((b, v, i) => (v != null && (b < 0 || v > P.cv16[b])) ? i : b, -1);
      let k = imax;
      const g = grafico5(raiz, 'line', { datasets: [] }, {
        scales: { x: ejeSigma5(h[0], h[h.length - 1], 'ancho de banda σ (m, escala logarítmica)'),
                  yN: franja5(yN[0], yN[1], 'nota de bw.ppl'),
                  yM: franja5(0, altoM, 'marca (sedes/km²)') },
        plugins: sinLeyenda5
      });
      const pinta = () => {
        const s = h16[k], p16 = nodos5(h16, P.cv16);
        g.data.datasets = [
          { label: 'apiñada', data: curva5(h, E.apinada.marca_km2), yAxisID: 'yM',
            borderColor: C5.verde, backgroundColor: C5.verde, pointRadius: 0, borderWidth: 2.5 },
          { label: 'aislada', data: curva5(h, E.aislada.marca_km2), yAxisID: 'yM',
            borderColor: C5.rojo, backgroundColor: C5.rojo, borderDash: [7, 4], pointRadius: 0, borderWidth: 2.5 },
          { label: 'nota, rejilla fina', data: curva5(h, P.cv), yAxisID: 'yN',
            borderColor: C5.azul, backgroundColor: C5.azul, pointRadius: 0, borderWidth: 1.5 },
          { label: 'los ' + h16.length + ' anchos que prueba', data: p16, yAxisID: 'yN', showLine: false,
            borderColor: C5.azul, backgroundColor: C5.azul, pointRadius: p16.map(q => q.i === k ? 7 : 3.5) },
          vertical5(s, 'yM', 0, altoM, C5.gris, [2, 3]),
          vertical5(s, 'yN', yN[0], yN[1], C5.gris, [2, 3])
        ];
        g.update('none');
        const marca = v => v === 0 ? '0' : v < 0.01 ? 'casi 0 (' + exp5(v, 1) + ')' : n5(v, 2);
        lectura5(raiz, [
          ['ancho de banda σ', n5(s, 1) + ' m'],
          ['marca de la apiñada', marca(E.apinada.marca16_km2[k]) + ' sedes/km²'],
          ['marca de la aislada', marca(E.aislada.marca16_km2[k]) + ' sedes/km²'],
          ['nota de bw.ppl', P.cv16[k] == null ? '−∞: alguna sede queda con marca cero' : n5(P.cv16[k], 1)],
          ['la mejor de los ' + h16.length, n5(h16[imax], 0) + ' m']]);
      };
      deslizador5(raiz, h16.map((s, i) => [i, n5(s, s < 100 ? 1 : 0) + ' m']), 'ancho de banda σ', imax,
                  v => { k = v; pinta(); });
      pinta();
      return [g];
    };

    SIMULADORES['cap5-curvas'] = function (raiz) {
      const VENT = ['kennedy', 'urbana'], ETQ = ETQ_VENTANAS5();
      let i = 0;
      const g = grafico5(raiz, 'line', { datasets: [] }, { plugins: sinLeyenda5 });
      const pinta = () => {
        const C = D5.m3.curvas[VENT[i]], W = D5.m3[VENT[i]], S = W.sigmas_m, F = D5.m3.fino[VENT[i]];
        const suelo = W.sigma_minimo_dibujable_m, A = C.cvl.area_km2;
        const yP = redondea5(...cimaPpl5(C.ppl.cv)), yC = redondea5(0, 3 * A);
        // bw.diggle, de su fondo a lo que vale en el ancho desde el que la prosa
        // mide su caída: así se ve la sierra y no el desplome de los σ pequeños.
        const dh = C.diggle.h_m, dm = C.diggle.m, fondo = Math.min(...dm);
        const j0 = dh.reduce((b, x, j) => Math.abs(x - C.diggle.caida_desde_m) <
                                         Math.abs(dh[b] - C.diggle.caida_desde_m) ? j : b, 0);
        const yD = redondea5(fondo - 0.15 * (dm[j0] - fondo), dm[j0]);
        const x0 = Math.max(10, C.busqueda.desde_m), x1 = C.busqueda.hasta_m;
        const p16 = nodos5(C.ppl.nodos16_m, C.ppl.cv16), c16 = nodos5(C.cvl.nodos16_m, C.cvl.suma16_km2);
        const iP = p16.reduce((b, q) => q.y > b.y ? q : b), iC = c16.find(q => Math.abs(q.x - S.CvL) < 1e-6 * S.CvL);
        const elegido = (x, y, eje, color) => ({ label: '', data: [{ x: x, y: y }], yAxisID: eje, showLine: false,
          pointRadius: 7, borderWidth: 2.5, borderColor: color, backgroundColor: '#ffffff' });
        const ancho = raiz.clientWidth >= 520;
        g.options.scales = { x: ejeSigma5(x0, x1, 'ancho de banda σ (m, escala logarítmica)'),
                             yD: franja5(yD[0], yD[1], 'bw.diggle ↓', ancho),
                             yC: franja5(yC[0], yC[1], 'bw.CvL (km²)', ancho),
                             yP: franja5(yP[0], yP[1], 'bw.ppl ↑', ancho) };
        g.data.datasets = [
          { label: 'bw.ppl', data: curva5(C.ppl.h_m, C.ppl.cv), yAxisID: 'yP',
            borderColor: C5.azul, backgroundColor: C5.azul, pointRadius: 0, borderWidth: 2 },
          { label: '', data: p16, yAxisID: 'yP', showLine: false, borderColor: C5.azul,
            backgroundColor: C5.azul, pointRadius: 3 },
          elegido(iP.x, iP.y, 'yP', C5.azul),
          { label: 'bw.CvL', data: curva5(C.cvl.h_m, C.cvl.suma_km2), yAxisID: 'yC',
            borderColor: C5.morado, backgroundColor: C5.morado, pointRadius: 0, borderWidth: 2 },
          { label: '', data: c16, yAxisID: 'yC', showLine: false, borderColor: C5.morado,
            backgroundColor: C5.morado, pointRadius: 3 },
          { label: 'área de la ventana', data: [{ x: x0, y: A }, { x: x1, y: A }], yAxisID: 'yC',
            borderColor: C5.gris, backgroundColor: C5.gris, pointRadius: 0, borderWidth: 1.5 },
          elegido(iC ? iC.x : S.CvL, iC ? iC.y : A, 'yC', C5.morado),
          { label: 'bw.diggle', data: curva5(dh, dm), yAxisID: 'yD',
            borderColor: C5.verde, backgroundColor: C5.verde, pointRadius: 0, borderWidth: 2 },
          elegido(S.diggle, fondo, 'yD', C5.verde),
          vertical5(S.scott, 'yP', yP[0], yP[1], C5.scott, [7, 4], 'bw.scott'),
          vertical5(S.scott, 'yC', yC[0], yC[1], C5.scott, [7, 4]),
          vertical5(S.scott, 'yD', yD[0], yD[1], C5.scott, [7, 4]),
          vertical5(suelo, 'yP', yP[0], yP[1], C5.gris, [2, 3], 'σ mínimo dibujable'),
          vertical5(suelo, 'yC', yC[0], yC[1], C5.gris, [2, 3]),
          vertical5(suelo, 'yD', yD[0], yD[1], C5.gris, [2, 3])
        ];
        g.update('none');
        lectura5(raiz, [
          ['ventana', ETQ[i]],
          ['bw.ppl', n5(S.ppl, 0) + ' m con ' + C.ppl.nodos16_m.length + ' anchos; ' +
                     n5(F.ppl, 0) + ' m con ' + C.busqueda.n_fino],
          ['bw.CvL', n5(S.CvL, 0) + ' m; la suma cruza el área hacia ' + n5(F.CvL, 0) + ' m'],
          ['bw.diggle', n5(S.diggle, 0) + ' m, el fondo de su curva'],
          ['bw.scott', n5(S.scott, 0) + ' m: una fórmula, sin curva'],
          ['σ mínimo dibujable', n5(suelo, 0) + ' m']]);
      };
      botonera5(raiz, ETQ, k => { i = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    SIMULADORES['cap5-pared'] = function (raiz) {
      const P = D5.m3.curvas.pinos, A = P.ampliado;
      const alto = Math.max(...A.cv, ...P.cv16);
      // Desde algo por debajo de su décimo primer ancho: más abajo la nota se
      // desploma y aplastaría la subida lenta, que es lo que hay que ver.
      const y = redondea5(alto - 3 * (alto - P.cv16[10]), alto + 0.5 * (alto - P.cv16[10]));
      const g = grafico5(raiz, 'line', { datasets: [
        { label: 'nota, intervalo ampliado', data: curva5(A.h, A.cv), borderColor: C5.azul,
          backgroundColor: C5.azul, pointRadius: 0, borderWidth: 2 },
        { label: 'los ' + P.nodos16.length + ' anchos por defecto', data: curva5(P.nodos16, P.cv16),
          showLine: false, borderColor: C5.azul, backgroundColor: C5.azul, pointRadius: 3.5 },
        vertical5(P.tope, 'y', y[0], y[1], C5.rojo, [7, 4], 'final del intervalo por defecto'),
        vertical5(A.hasta, 'y', y[0], y[1], C5.gris, [2, 3], 'final del intervalo ampliado')
      ] }, {
        scales: { x: ejeSigma5(P.nodos16[0], A.hasta, 'ancho de banda σ (escala logarítmica; el cuadrado mide 1)',
                               [0.01, 0.03, 0.1, 0.3, 1, 2]),
                  y: { min: y[0], max: y[1], title: { display: true, text: 'nota de bw.ppl' },
                       ticks: { callback: fmtEje5 } } },
        plugins: sinLeyenda5
      });
      lectura5(raiz, [
        ['intervalo por defecto', 'hasta ' + n5(P.tope, 4)],
        ['con él devuelve', n5(P.tope, 4) + ': el final'],
        ['intervalo ampliado', 'hasta ' + n5(A.hasta, 0)],
        ['con él devuelve', n5(A.devuelve, 0) + ': el final otra vez']]);
      return [g];
    };

    // --- Módulo 4 · las tres correcciones de borde -------------------
    SIMULADORES['cap5-borde'] = function (raiz) {
      const t = D5.m4.tabla, n = D5.m4.n;
      let vista = 0;   // 0 = masa integrada, 1 = desviación en %
      const g = grafico5(raiz, 'bar',
        { labels: t.map(f => 'σ = ' + n5(f.sigma_m, 0) + ' m'), datasets: [] }, {
          scales: { y: { title: { display: true, text: '' } } },
          plugins: { legend: { labels: { filter: it => it.text !== '' } } }
        });
      const pinta = () => {
        if (vista === 0) {
          g.data.datasets = [
            { type: 'bar', label: 'sin corregir', data: t.map(f => f.masa_sin_corregir),
              backgroundColor: C5.rojo },
            { type: 'bar', label: 'por defecto', data: t.map(f => f.masa_defecto),
              backgroundColor: C5.naranja },
            { type: 'bar', label: 'diggle = TRUE', data: t.map(f => f.masa_diggle),
              backgroundColor: C5.verde },
            { type: 'line', label: 'n = ' + n, data: t.map(() => n),
              borderColor: C5.gris, borderDash: [5, 4], borderWidth: 2, pointRadius: 0 }
          ];
          g.options.scales.y.title.text = 'integral de la intensidad sobre la ventana';
          // Desde cero: el eje truncado agrandaba las diferencias sin decirlo (M19 de la segunda revisión).
          g.options.scales.y.min = 0;
        } else {
          g.data.datasets = [
            { type: 'bar', label: 'sin corregir', data: t.map(f => f.fuga_sin_corregir_pct),
              backgroundColor: C5.rojo },
            { type: 'bar', label: 'por defecto', data: t.map(f => f.exceso_defecto_pct),
              backgroundColor: C5.naranja },
            { type: 'bar', label: 'diggle = TRUE', data: t.map(f => f.error_diggle_pct),
              backgroundColor: C5.verde }
          ];
          g.options.scales.y.title.text = 'desviación sobre n (%)';
          g.options.scales.y.min = undefined;
        }
        g.update();
        const u = t[t.length - 1];
        lectura5(raiz, [
          ['a σ = ' + n5(u.sigma_m, 0) + ' m, sin corregir', n5(u.fuga_sin_corregir_pct, 2) + ' %'],
          ['por defecto', '+' + n5(u.exceso_defecto_pct, 2) + ' %'],
          ['con diggle', n5(u.error_diggle_pct, 6) + ' %'],
          ['horquilla entre las dos primeras', n5(D5.m4.horquilla_pct, 1) + ' puntos'],
          ['lo que cuesta corregir', n5(D5.m4.coste_segundos.diggle, 3) + ' s contra ' +
                                     n5(D5.m4.coste_segundos.sin_corregir, 3) + ' s']]);
      };
      botonera5(raiz, ['La masa integrada', 'La desviación sobre n'],
                k => { vista = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 5 · las tres capas de la ciudad ----------------------
    SIMULADORES['cap5-capas'] = function (raiz) {
      const c = D5.m5.capas;
      const CLAVES = ['oferta', 'grado_11', 'estudiantes'];
      const ETQ = ['Oferta: todas las sedes', 'Bachillerato: con grado 11',
                   'Estudiantes: evaluados en Saber 11'];
      let i = 0;
      const g = grafico5(raiz, 'bar', {
        labels: ETQ,
        datasets: [{ label: 'máximo de la superficie (por km², escala log)',
                     data: CLAVES.map(k => c[k].max_km2), backgroundColor: C5.verde }]
      }, { scales: { y: { type: 'logarithmic',
                          title: { display: true, text: 'máximo por km² (log)' } } } });
      const pinta = () => {
        g.data.datasets[0].backgroundColor = CLAVES.map((k, j) => j === i ? C5.naranja : C5.verde);
        g.update('none');
        const d = c[CLAVES[i]];
        lectura5(raiz, [
          ['capa', d.que],
          ['puntos que entran', mil5(d.n)],
          ['máximo', n5(d.max_km2, 2) + ' por km²'],
          ['unidad', CLAVES[i] === 'estudiantes' ? 'evaluados por km²' : 'sedes por km²'],
          // La correlación de ESTA capa con las otras dos: antes la lectura traía
          // las tres siempre iguales y el botón no cambiaba nada (M10 de la
          // segunda revisión).
          ...[[0, 1, D5.m5.cor_oferta_grado11], [0, 2, D5.m5.cor_oferta_estudiantes],
              [1, 2, D5.m5.cor_grado11_estudiantes]]
            .filter(([a, b]) => a === i || b === i)
            .map(([a, b, r]) => ['cor. con ' + ['la oferta', 'el bachillerato', 'los evaluados'][a === i ? b : a],
                                 n5(r, 4)])]);
      };
      botonera5(raiz, ETQ, k => { i = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 6 · contar puntos contra mirar el mapa ---------------
    SIMULADORES['cap5-riesgo'] = function (raiz) {
      const CLAVES = ['chorley', 'bogota'];
      const ETQ = ['chorley · P(laringe)', 'Bogotá · P(oficial)'];
      let i = 1;
      const g = grafico5(raiz, 'bar',
        { labels: ['mínimo', 'mediana de la superficie', 'máximo'], datasets: [] },
        { scales: { y: { beginAtZero: true, max: 1,
                         title: { display: true, text: 'probabilidad' } } },
          plugins: { legend: { labels: { filter: it => it.text !== '' } } } });
      const pinta = () => {
        const d = D5.m6[CLAVES[i]];
        g.data.datasets = [
          { type: 'bar', label: 'la superficie', data: [d.p_min, d.p_mediana, d.p_max],
            backgroundColor: [C5.gris, C5.naranja, C5.gris] },
          { type: 'line', label: 'proporción contando puntos',
            data: [d.prop_global, d.prop_global, d.prop_global],
            borderColor: C5.verde, borderDash: [5, 4], borderWidth: 2, pointRadius: 0 }
        ];
        g.update();
        const dosGrupos = CLAVES[i] === 'chorley'
          ? [['casos (laringe)', mil5(d.casos)], ['controles (pulmón)', mil5(d.controles)]]
          : [['oficiales', mil5(d.oficiales)], ['privadas', mil5(d.privadas)]];
        lectura5(raiz, dosGrupos.concat([
          ['proporción contando puntos', n5(d.prop_global, 4)],
          ['mediana de la superficie', n5(d.p_mediana, 4)],
          ['la mediana menos la global', n5(d.brecha_mediana_menos_global, 4)],
          ['es mayoría en', n5(d.pct_area_mayoria, 1) + ' % del área'],
          ['orientación comprobada contra el dato', n5(100 * d.orientacion_verificada, 0) + ' %']]));
      };
      botonera5(raiz, ETQ, k => { i = k; pinta(); }, 1);
      pinta();
      return [g];
    };

    // --- Módulo 7 · el titular de una rhohat y su cola ---------------
    SIMULADORES['cap5-rhohat'] = function (raiz) {
      // LA CURVA, NO SOLO SUS RAZONES (tercera revisión, 2026-10-27). La
      // prosa dice que rhohat «dibuja» la relación, y el módulo 9 se apoya en
      // su forma: aquí se ve, con el bulto en verde y las colas en gris. Lo
      // que infla el titular es el mínimo, que cae en una cola.
      const CUR = [['bei · elevación', D5.m7.bei.elevacion, 'elevación (m)', 1e6],
                   ['bei · pendiente', D5.m7.bei.pendiente, 'pendiente (gradiente)', 1e6],
                   ['Bogotá · distancia al centro', D5.m7.bogota.curva, 'distancia al centro (m)', 1e6]];
      let i = 2;
      const g = grafico5(raiz, 'line', { datasets: [] }, {
        parsing: false,
        scales: ejesXY('', 'ρ(z), por km²'),
        plugins: { legend: { labels: { filter: it => it.text !== '' } } }
      });
      const pinta = () => {
        const [nom, d, eje, k] = CUR[i];
        const pts = d.curva_z.map((z, j) => ({ x: z, y: d.curva_rho[j] * k }));
        const enBulto = pts.map(p => (p.x >= d.bulto_desde && p.x <= d.bulto_hasta) ? p : { x: p.x, y: null });
        g.data.datasets = [
          // `order`: Chart.js pinta encima el conjunto de menor orden, y sin él
          // la discontinua de las colas tachaba el tramo verde del bulto.
          { label: 'ρ(z) en las colas', data: pts, borderColor: C5.gris, borderWidth: 2, pointRadius: 0,
            borderDash: [6, 4], order: 3 },
          { label: 'ρ(z) en el bulto (percentiles 5 a 95)', data: enBulto, borderColor: C5.verde,
            borderWidth: 3, pointRadius: 0, spanGaps: false, order: 2 },
          // Azul y triángulo contra naranja y círculo: el «rojo» de C5 (#D55E00)
          // y el naranja no se distinguían a este tamaño.
          { label: 'mínimo', data: [{ x: d.z_del_minimo, y: d.rho_min * k }], showLine: false,
            pointStyle: 'triangle', pointRadius: 8, pointBackgroundColor: C5.azul, borderColor: C5.azul,
            order: 1 },
          { label: 'máximo', data: [{ x: d.z_del_maximo, y: d.rho_max * k }], showLine: false,
            pointRadius: 6, pointBackgroundColor: C5.naranja, borderColor: C5.naranja, order: 1 }
        ];
        g.options.scales.x.title.text = eje;
        g.update();
        lectura5(raiz, [
          ['curva', nom],
          ['razón en todo el rango', '×' + n5(d.razon, 2)],
          ['razón en el bulto', '×' + n5(d.razon_bulto, 2)],
          ['cuánto infla la cola', '×' + n5(d.cola_infla, 1)],
          ['el bulto va de', n5(d.bulto_desde, 3) + ' a ' + n5(d.bulto_hasta, 3)],
          ['el máximo cae', d.maximo_en_el_bulto ? 'dentro del bulto' : 'en una cola'],
          ['el mínimo cae', d.minimo_en_el_bulto ? 'dentro del bulto' : 'en una cola'],
          ['ρ en el bulto, de', n5(d.rho_min_bulto * k, 2) + ' a ' + n5(d.rho_max_bulto * k, 2) + ' por km²']]);
      };
      botonera5(raiz, CUR.map(c => c[0]), k => { i = k; pinta(); }, 2);
      pinta();
      return [g];
    };

    // --- Módulo 8 · la cuadratura ------------------------------------
    SIMULADORES['cap5-cuadratura'] = function (raiz) {
      const t = D5.m8.cuadratura.tabla;
      let vista = 0;
      const g = grafico5(raiz, 'line',
        { labels: t.map(z => 'nd = ' + z.nd), datasets: [] },
        { scales: { y: { title: { display: true, text: '' } } },
          plugins: { legend: { labels: { filter: it => it.text !== '' } } } });
      const pinta = () => {
        if (vista === 0) {
          g.data.datasets = [
            // ± 1.96 errores estándar y no ± 1: una banda de ± 1 quedaba entera
            // por debajo del cero y sugería un efecto que los módulos 8 y 9 dicen
            // que no hay (|z| = 1.22).
            // Por km y no por m (C4 de la tercera revisión): por metro el eje salía en
            // notación científica larga, «-2.000000E-6».
            { label: 'intervalo del 95 % (± 1.96 errores estándar)',
              data: t.map(z => 1000 * (z.pendiente + 1.96 * z.ee_pendiente)),
              borderColor: C5.gris, pointRadius: 0, fill: '+1',
              backgroundColor: C5.grisSuave },
            { label: '', data: t.map(z => 1000 * (z.pendiente - 1.96 * z.ee_pendiente)),
              borderColor: C5.gris, pointRadius: 0 },
            { label: 'coeficiente de la distancia', data: t.map(z => 1000 * z.pendiente),
              borderColor: C5.verde, borderWidth: 3, pointRadius: 4 },
            { label: 'con la integral exacta, sin cuadratura',
              data: t.map(() => 1000 * D5.m8.cuadratura.emv_exacta.pendiente),
              borderColor: C5.azul, borderDash: [6, 4], borderWidth: 2, pointRadius: 0 },
            { label: 'cero', data: t.map(() => 0), borderColor: C5.rojo,
              borderDash: [5, 4], borderWidth: 1.5, pointRadius: 0 }
          ];
          g.options.scales.y.title.text = 'coeficiente de la distancia, por km';
        } else if (vista === 1) {
          g.data.datasets = [
            { label: 'AIC', data: t.map(z => z.aic), borderColor: C5.naranja,
              backgroundColor: 'rgba(255,102,0,0.15)', fill: true,
              borderWidth: 3, pointRadius: 4 }
          ];
          g.options.scales.y.title.text = 'AIC';
        } else {
          // Las dos log-verosimilitudes en la misma escala: la de ppm se
          // mueve con la ciudad que su cuadratura deja sin contar, y la de
          // la integral bien hecha se queda plana, porque el modelo es el
          // mismo en las cuatro columnas.
          g.data.datasets = [
            { label: 'ℓ que publica ppm', data: t.map(z => z.logver_ppm),
              borderColor: C5.naranja, borderWidth: 3, pointRadius: 4 },
            { label: 'ℓ con la integral bien hecha', data: t.map(z => z.logver_exacta),
              borderColor: C5.verde, borderWidth: 3, pointRadius: 4 },
            { label: 'la misma, maximizada', data: t.map(() => D5.m8.cuadratura.emv_exacta.logver),
              borderColor: C5.verde, borderDash: [6, 4], borderWidth: 2, pointRadius: 0 }
          ];
          g.options.scales.y.title.text = 'log-verosimilitud';
        }
        g.update();
        const lec = [
          ['nd por defecto', D5.m8.cuadratura.defecto_nd],
          ['puntos ficticios que pone', mil5(D5.m8.cuadratura.defecto_ficticios)],
          ['con nd = ' + t[t.length - 1].nd, mil5(t[t.length - 1].ficticios) + ' ficticios'],
          ['el coeficiente se mueve', n5(D5.m8.cuadratura.rango_pendiente_en_ee, 2) +
                                      ' errores estándar'],
          ['el AIC se mueve', n5(D5.m8.cuadratura.rango_aic, 1) + ' puntos']];
        if (vista === 2) {
          lec.push(['ciudad sin contar, de', n5(Math.min(...t.map(z => z.sin_contar_km2)), 2) +
                    ' a ' + n5(Math.max(...t.map(z => z.sin_contar_km2)), 2) + ' km²']);
          lec.push(['ℓ de ppm se mueve', n5(D5.m8.cuadratura.rango_logver_ppm, 2)]);
          lec.push(['con la integral bien hecha, ℓ se mueve',
                    n5(D5.m8.cuadratura.rango_logver_exacta, 2)]);
          lec.push(['maximizada, llega a', n5(D5.m8.cuadratura.emv_exacta.logver, 2)]);
        }
        if (vista === 0)
          lec.push(['con la integral exacta, la pendiente',
                    n5(1000 * D5.m8.cuadratura.emv_exacta.pendiente, 4) + ' por km']);
        lec.push(['consecuencia', 'dos ppm con cuadraturas distintas no se comparan por AIC']);
        lectura5(raiz, lec);
      };
      botonera5(raiz, ['El coeficiente y su error', 'El AIC', 'La verosimilitud por dentro'],
                k => { vista = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 9 · tres ajustes, y cuál se puede leer ---------------
    SIMULADORES['cap5-ppm'] = function (raiz) {
      const CLAVES = ['crudo', 'centrado', 'distancia'];
      const ETQ = ['~ x + y (crudo)', '~ xc + yc (centrado)', '~ dcen'];
      let i = 0;
      const g = grafico5(raiz, 'bar', { labels: [], datasets: [] }, {
        scales: { y: { beginAtZero: true, title: { display: true, text: '|z|' } } },
        plugins: { legend: { labels: { filter: it => it.text !== '' } } }
      });
      const pinta = () => {
        const a = D5.m9[CLAVES[i]];
        // EL INTERCEPTO NO ENTRA EN LAS BARRAS, y su ausencia es lo que
        // hace legible el gráfico. Su |z| vale 553,7 en el ajuste centrado
        // y 239,1 en el de la distancia, contra 4,82 y 1,22 de los
        // coeficientes que el módulo comenta. Medido sobre el lienzo
        // publicado (2026-09-09): con él dentro, el eje llegaba a 600 y la
        // barra de `xc` medía 1,39 px, la de `yc` 0,49 y la línea de 1,96
        // quedaba a 0,57 px del suelo — o sea que la comparación que el
        // texto pide hacer («−4,82 sí, −1,70 no llega a separarse de
        // cero») no se podía ver. Y no se pierde nada: el |z| del
        // intercepto de un `ppm` no se interpreta, porque contrasta que la
        // intensidad de fondo sea 1 por unidad de área, que no es una
        // hipótesis de nadie.
        const nom = a.nombres.slice(1);
        g.data.labels = nom;
        g.data.datasets = [
          { type: 'bar', label: a.singular ? 'sin errores estándar: no hay z' : '|z| bajo Poisson (el módulo 11 la corrige)',
            data: a.z ? a.z.slice(1).map(Math.abs) : nom.map(() => 0),
            backgroundColor: a.singular ? C5.rojo : C5.verde },
          { type: 'line', label: '|z| = 1.96', data: nom.map(() => 1.96),
            borderColor: C5.naranja, borderDash: [5, 4], borderWidth: 1.5, pointRadius: 0 }
        ];
        g.update();
        lectura5(raiz, [
          ['parametrización', a.que],
          ['¿hay errores estándar?', a.singular ? 'NO: vcov() devuelve NULL' : 'sí, uno por coeficiente'],
          ['número de condición recíproco',
           a.cond_reciproco == null ? '—' : exp5(a.cond_reciproco, 3)],
          ['AIC', n5(a.aic, 1)],
          ['pendiente principal', a.nombres[1] + ' = ' + exp5(a.coef[1], 4)],
          ['su z', a.z ? n5(a.z[1], 2) : 'no calculable']]);
      };
      botonera5(raiz, ETQ, k => { i = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 10 · la envolvente sobre el modelo ajustado ----------
    // LA VISTA POR DEFECTO ES LA RAZÓN, Y NO ES UNA PREFERENCIA DE ESTILO.
    //
    // K crece como r², así que en unidades de K la banda y la observada son
    // dos cifras enormes y casi iguales. Medido sobre el lienzo publicado
    // (2026-09-09): en la vista lineal la separación entre la observada y
    // el techo vale 1,15 px COMO MÁXIMO sobre un eje de 151, y en r = 59 m
    // —el radio que el párrafo de salida nombra— vale 0,01 px. Las cuatro
    // series se superponían en una sola parábola, así que la figura
    // enseñaba lo contrario de su propio veredicto: quien mirara antes de
    // leer concluía que el modelo ajusta.
    //
    // Dividir por la media de las simulaciones quita el r² y deja lo que el
    // módulo quiere leer: cuántas VECES hay más parejas de las que el
    // modelo produce. Es `plot(env, ./mmean ~ r)` de spatstat.
    //
    // La división la hace el navegador sobre cifras que R publica, a la
    // vista y sobre el mismo dato, igual que la del deslizador del módulo 2.
    SIMULADORES['cap5-envolvente'] = function (raiz) {
      // DOS ENVOLVENTES, PORQUE LA LLAMADA ESCONDE UNA DECISIÓN. Sin `lambda`,
      // Kinhom divide por un núcleo estimado en cada patrón; con `lambda = f_centr`,
      // por el modelo. El tramo fuera de la banda depende de cuál (tercera revisión,
      // 2026-10-27). La vista logarítmica se fue: con el eje en millones de m²
      // escondía justo los radios donde el patrón se separa.
      const r = D5.m10.curva.r, NUC = D5.m10.curva, MOD = D5.m10.lambda_modelo.curva;
      let vista = 0;   // 0 = núcleo ÷ media, 1 = modelo ÷ media, 2 = K del núcleo, lineal
      const g = grafico5(raiz, 'line', { datasets: [] }, {
        parsing: false, scales: ejesXY('r (metros)', 'K inhomogénea'),
        plugins: { legend: { labels: { filter: it => it.text !== '' } } }
      });
      const pinta = () => {
        const c = vista === 1 ? MOD : NUC;
        const rel = vista !== 2;
        const Y = rel ? (v => v.map((y, k) => y / c.mmean[k])) : (v => v);
        g.data.datasets = [
          { label: 'techo de la banda', data: curva5(r, Y(c.hi)), borderColor: C5.gris,
            pointRadius: 0, fill: '+1', backgroundColor: C5.grisSuave },
          { label: '', data: curva5(r, Y(c.lo)), borderColor: C5.gris, pointRadius: 0 },
          { label: rel ? 'el modelo, que aquí vale 1' : 'media de las simulaciones',
            data: curva5(r, Y(c.mmean)),
            borderColor: C5.naranja, borderDash: [6, 4], pointRadius: 0 },
          { label: 'K inhomogénea observada', data: curva5(r, Y(c.obs)),
            borderColor: C5.verde, borderWidth: 3, pointRadius: 0 }
        ];
        g.options.scales.y.title.text = rel
          ? 'K observada ÷ K media del modelo'
          : 'K inhomogénea';
        g.update();
        const L = vista === 1 ? D5.m10.lambda_modelo : D5.m10;
        const filas = [
          ['modelo simulado', D5.m10.modelo],
          ['simulaciones', mil5(D5.m10.nsim)],
          ['K dividida por', vista === 1
            ? 'la intensidad del modelo (lambda = f_centr)'
            : 'un núcleo de ' + n5(D5.m10.lambda_nucleo_sigma_m, 0) + ' m (Kinhom sin lambda)'],
          ['corrección de K', D5.m10.correccion],
          ['nivel puntual de la banda', n5(D5.m10.nivel_puntual_pct, 1) + ' %']];
        if (vista !== 1)
          // LEÍDA ENTERA, la banda no promete ese 0,2 %: la cruza en algún radio
          // una fracción mucho mayor de curvas del propio modelo, medida en los
          // radios que este lienzo dibuja.
          filas.push(['curvas del modelo que la cruzan', n5(D5.m10.tasa_salida.pct_simulador, 1) + ' %']);
        filas.push(
          ['test de la curva entera (DCLF)', 'p = ' + n5(vista === 1 ? L.dclf_p : D5.m10.test_global.dclf_p, 3)],
          ['radios fuera de la banda', n5(L.pct_r_fuera_de_banda, 0) + ' %'],
          // UN TRAMO, NO UN UMBRAL: con el núcleo la curva vuelve dentro de la
          // banda mucho antes del final; con el modelo, no vuelve.
          ['fuera entre r =', n5(L.primer_r_fuera_m, 0) + ' m y ' + n5(L.ultimo_r_fuera_m, 0) + ' m'],
          L.nodos_dentro_tras_el_tramo > 0
            ? ['y dentro hasta el final', n5(D5.m10.r_max_m, 0) + ' m']
            : ['y dentro hasta el final', 'no vuelve a la banda'],
          ['veredicto', D5.m10.veredicto]);
        lectura5(raiz, filas);
      };
      botonera5(raiz, ['λ por núcleo · veces la media', 'λ del modelo · veces la media', 'K sin dividir'],
                k => { vista = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 11 · los tres modelos por las dos correcciones -------
    SIMULADORES['cap5-conglomerado'] = function (raiz) {
      const A = D5.m11.ajustes, DIV = D5.m11.divergencia;
      const MOD = ['Thomas', 'MatClust', 'LGCP'];
      const de = (m, c) => A.find(a => a.modelo === m && a.correccion === c);
      let vista = 0;   // 0 = escala, 1 = mu, 2 = segundos
      const g = grafico5(raiz, 'bar', { labels: MOD, datasets: [] },
        { scales: { y: { beginAtZero: true, title: { display: true, text: '' } } } });
      const CAMPOS = [
        ['escala del conglomerado (m)', a => a.parametros.scale],
        // El μ del LGCP es la media de un campo en escala log (−12.3): otra
        // magnitud, que no comparte eje con los hijos por centro (M7 de la
        // segunda revisión). Se deja fuera del dibujo y se dice en la lectura.
        ['μ, hijos por centro (el Cox log-gaussiano no tiene centros)', a => a.modelo === 'LGCP' ? null : a.mu],
        ['segundos que tarda el ajuste', a => a.segundos]
      ];
      const pinta = () => {
        const f = CAMPOS[vista][1];
        g.data.datasets = [
          { label: 'K isotrópica (el defecto, sin escribirlo)',
            data: MOD.map(m => f(de(m, 'iso'))), backgroundColor: C5.rojo },
          { label: 'K de traslación (statargs)',
            data: MOD.map(m => f(de(m, 'translate'))), backgroundColor: C5.verde }
        ];
        g.options.scales.y.title.text = CAMPOS[vista][0];
        g.options.scales.y.type = vista === 2 ? 'logarithmic' : 'linear';
        g.update();
        const d = DIV[0];
        lectura5(raiz, [
          ['Thomas · κ se mueve', n5(d.parametros.kappa, 1) + ' %'],
          ['la escala se mueve', n5(d.parametros.scale, 1) + ' %'],
          ['μ se mueve', n5(d.mu_pct, 1) + ' %'],
          ['isotrópica contra traslación', n5(d.segundos_iso, 1) + ' s contra ' +
                                           n5(d.segundos_trans, 2) + ' s'],
          ['veces más rápido', '×' + n5(d.veces_mas_rapido, 0)],
          ['quitar los duplicados mueve, como mucho',
           n5(D5.m11.duplicados.cambio_maximo_pct, 1) + ' %']].concat(vista === 1
          ? [['μ del Cox log-gaussiano', n5(de('LGCP', 'iso').mu, 1) + ' y ' +
              n5(de('LGCP', 'translate').mu, 1) + ': la media del campo, en escala log']]
          : []));
      };
      botonera5(raiz, CAMPOS.map(c => c[0].split(' (')[0]),
                k => { vista = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 11 · Hawkes contra su propio Poisson -----------------
    SIMULADORES['cap5-hawkes'] = function (raiz) {
      const h = D5.m11.hawkes;
      const g = grafico5(raiz, 'bar', {
        labels: ['Hawkes autoexcitado', 'Poisson de la misma tasa'],
        datasets: [
          { type: 'bar', label: 'índice de dispersión (varianza / media)',
            data: [h.dispersion_hawkes, h.dispersion_poisson],
            backgroundColor: [C5.rojo, C5.verde] },
          { type: 'line', label: 'lo que vale bajo Poisson', data: [1, 1],
            borderColor: C5.gris, borderDash: [5, 4], borderWidth: 2, pointRadius: 0 }
        ]
      }, { scales: { y: { beginAtZero: true,
                          title: { display: true, text: 'varianza / media de los conteos' } } } });
      lectura5(raiz, [
        ['μ, α, β', h.mu + ', ' + h.alpha + ', ' + h.beta],
        ['razón de ramificación α/β', n5(h.razon_ramificacion, 4)],
        ['tasa teórica μ/(1 − α/β)', n5(h.tasa_teorica, 4)],
        ['tasa simulada', n5(h.tasa_simulada, 4)],
        ['eventos en ' + mil5(h.T) + ' unidades', mil5(h.n_eventos)],
        ['veces más agregado que su Poisson', '×' + n5(h.veces_mas_agregado, 1)]]);
      return [g];
    };
"""

# =====================================================================
# LA ANIMACIÓN 3D DEL MÓDULO 1 (`precalculo/nucleo3d/nucleo3d.js`).
#
# El motor se inyecta TAL CUAL —el mismo archivo que estampa
# `construye_nucleo3d.py` para las diapositivas— y aquí solo se escribe su
# registro. Dos decisiones que no se ven en el resultado:
#
#   · three.js (600 KB) NO viaja con el capítulo ni se pide al abrirlo: se pide
#     cuando la animación está a 400 px de verse (`IntersectionObserver`), con
#     la versión fijada y su huella SRI. Quien no baja hasta ella no lo
#     descarga, y quien lo tiene bloqueado ve el aviso del motor en vez de un
#     hueco: el texto de los cinco pasos y la prosa dicen lo mismo.
#   · el registro devuelve `{ destroy() }` y no un Chart: es el contrato de
#     `destruirSimuladores()`, y destruir aquí libera el contexto WebGL.
# =====================================================================
NUCLEO3D_JS = (
    "\n    // --- Módulo 1 · la animación 3D: el motor y su registro ------------\n"
    "    // El motor es `precalculo/nucleo3d/nucleo3d.js`, el MISMO que cargan las diapositivas.\n"
    + leer_motor()
    + r"""
    function cargaThree() {
      if (window.THREE) return Promise.resolve();
      if (!cargaThree.promesa) {
        cargaThree.promesa = new Promise((ok, mal) => {
          const s = document.createElement('script');
          s.src = '@@URL@@'; s.integrity = '@@SRI@@'; s.crossOrigin = 'anonymous';
          s.onload = ok;
          s.onerror = () => { cargaThree.promesa = null; mal(new Error('three.js no llegó')); };
          document.head.appendChild(s);
        });
      }
      return cargaThree.promesa;
    }

    // Un solo registro para las dos escenas del motor: la del módulo 1 y la del módulo 4. Lo único que cambia es la opción `escena`.
    function registraNucleo3d(escena) {
      return function (raiz) {
      const sitio = raiz.querySelector('.n3d-montaje');
      let vivo = true, instancia = null, io = null;
      Nucleo3D.estilos(document);
      const monta = () => cargaThree().then(
        () => { if (vivo) { sitio.innerHTML = ''; instancia = sitio.animacion = Nucleo3D.montar(sitio, { THREE: window.THREE, escena }); } },
        () => { if (vivo) { sitio.innerHTML = ''; Nucleo3D.montar(sitio, { THREE: null, escena }); } });
      if ('IntersectionObserver' in window) {
        io = new IntersectionObserver(es => {
          if (es.some(e => e.isIntersecting)) { io.disconnect(); io = null; monta(); }
        }, { rootMargin: '400px 0px' });
        io.observe(sitio);
      } else {
        monta();
      }
      return [{ destroy() { vivo = false; if (io) io.disconnect(); if (instancia) instancia.destruir(); instancia = sitio.animacion = null; } }];
      };
    }
    SIMULADORES['cap5-nucleo3d'] = registraNucleo3d('conteo');
    SIMULADORES['cap5-nucleo3d-borde'] = registraNucleo3d('borde');
""").replace("@@URL@@", THREE_URL).replace("@@SRI@@", THREE_SRI)

SIMULADORES_JS += NUCLEO3D_JS


# =====================================================================
# LAS DOCE PREGUNTAS: cuatro en el módulo 6 y ocho en el 12.
#
# LA CLAVE DE LA RETROALIMENTACIÓN POR OPCIÓN ES `retro`, Y NO ES UN
# DETALLE DE ESTILO. El motor de la plantilla lee `op.retro`; los
# capítulos 3 y 4 escribieron `respuesta`, así que sus 68 explicaciones
# por opción NUNCA se dibujan —`cerrar()` tiene una guarda `|| ''` que
# convierte la ausencia en cadena vacía, así que el estudiante ve
# «Correcto.» a secas y la consola queda limpia—. Lo mismo con las
# numéricas: el motor lee `retroAcierto`/`retroFallo` y aquellos
# capítulos escribieron `explicacion`. Aquí se usan los nombres del
# motor, y `main()` lo COMPRUEBA: una clave equivocada para el
# ensamblado en vez de publicarse en silencio.
#
# Ninguna respuesta lleva cifras escritas: todas salen de D5.
# =====================================================================
QUIZ_JS = r"""
    AUTOEVALUACIONES['cap5-trampas'] = [
      {
        tipo: 'opcion',
        pista: 'Piensa en qué le pide cada selector al ancho de banda.',
        pregunta: 'Dos personas estiman la intensidad del mismo patrón y publican dos mapas distintos. Una usó <code>bw.diggle</code> y la otra <code>bw.scott</code>. ¿Quién se equivocó?',
        opciones: [
          { texto: 'Ninguna de las dos: cada selector optimiza una cosa distinta', correcta: true,
            retro: 'Eso es. Sobre Kennedy los cuatro selectores se abren en un factor de ' + n5(D5.m3.kennedy.razon, 2) + ', de ' + n5(D5.m3.kennedy.sigmas_m.diggle, 0) + ' m a ' + n5(D5.m3.kennedy.sigmas_m.scott, 0) + ' m, y los cuatro se pueden dibujar; sobre la ciudad, en uno de ' + n5(D5.m3.urbana.razon, 2) + ' —aunque allí la rejilla no puede dibujar los dos más estrechos, que es otra decisión (módulo 5)—. Lo que falta en los dos mapas no es corrección: es decir cuál se usó.' },
          { texto: 'La que usó bw.scott, porque es la regla más burda',
            retro: 'Es la más simple —forma cerrada, sd por n elevado a menos un sexto— pero eso no la hace incorrecta. Sobre Kennedy da ' + n5(D5.m3.kennedy.sigmas_m.scott, 0) + ' m, que está en el mismo orden que las otras tres.' },
          { texto: 'La que usó bw.diggle, porque la validación cruzada es inestable',
            retro: 'La validación cruzada puede ser inestable, pero aquí las dos dan valores razonables. El problema no es la estabilidad: es que optimizan criterios distintos.' },
          { texto: 'Ninguna, porque cualquier selector automático da el ancho óptimo',
            retro: 'Ninguna se equivocó, pero no por eso: ningún selector da «el ancho óptimo». Cada uno optimiza su propio criterio, y el mapa no dice cuál. Lo que falta es declarar cuál se usó.' }
        ] },
      {
        tipo: 'multiple',
        pista: 'Compruébalas contra la tabla del módulo 4: la integral a tres anchos, y los tres cronómetros.',
        pregunta: 'Marca <strong>todo</strong> lo que es cierto de la corrección de borde en la KDE.',
        retroAcierto: 'Las dos: solo la de Diggle conserva el conteo, y ninguna de las tres cuesta nada apreciable.',
        retroFallo: 'Las dos ciertas son que solo la de Diggle conserva el conteo y que ninguna de las tres cuesta nada apreciable.',
        opciones: [
          { texto: 'Solo <code>diggle = TRUE</code> hace que la integral devuelva n exactamente', correcta: true,
            retro: 'Divide en el punto donde ESTÁ el dato, así que cada punto aporta exactamente 1. Medido a σ = ' + n5(D5.m4.sigmas_m[2], 0) + ' m: ' + n5(D5.m4.tabla[2].masa_diggle, 2) + ' contra n = ' + D5.m4.n + '.' },
          { texto: 'Las tres correcciones cuestan prácticamente lo mismo', correcta: true,
            retro: 'Cronometrado sobre Kennedy: ' + n5(D5.m4.coste_segundos.defecto, 3) + ' s por defecto, ' + n5(D5.m4.coste_segundos.sin_corregir, 3) + ' s sin corregir y ' + n5(D5.m4.coste_segundos.diggle, 3) + ' s con Diggle: centésimas de segundo las tres. La KDE se paga por píxel, no por perímetro.' },
          { texto: 'Sin corregir, la desviación no depende del ancho de banda',
            retro: 'Depende, y mucho: la fuga pasa de ' + n5(D5.m4.tabla[0].fuga_sin_corregir_pct, 2) + ' % a σ = ' + n5(D5.m4.sigmas_m[0], 0) + ' m a ' + n5(D5.m4.tabla[2].fuga_sin_corregir_pct, 2) + ' % a σ = ' + n5(D5.m4.sigmas_m[2], 0) + ' m.' },
          { texto: 'Un mapa sin corregir se distingue del corregido a simple vista',
            retro: 'No se distingue: los tres mapas de calor salen plausibles. Por eso la comprobación es la integral y no la mirada.' }
        ] },
      {
        tipo: 'numerica',
        pista: 'Al partir las columnas por la mitad, la celda se duplica. Cuántas celdas por σ hace falta lo dice el módulo 2.',
        pregunta: 'El mapa de Kennedy se dibuja hoy en una rejilla de ' + D5.m2.familia.nx + ' columnas, con celdas de ' + n5(D5.m2.familia.celda_m, 1) + ' m. Si se rehiciera con <strong>la mitad</strong> de columnas, ¿cuál sería el σ más estrecho que podría dibujar sin que lo que se vea sea la rejilla, en metros?',
        // Redondeada a lo que se publica: al segundo fallo el motor escribe la respuesta tal cual.
        respuesta: Math.round(D5.m2.familia.sigmas_m[2] * 10) / 10, tolerancia: 2,
        unidad: 'm',
        retroAcierto: 'Con la mitad de columnas la celda pasa a ' + n5(2 * D5.m2.familia.celda_m, 1) + ' m, y el suelo son ' + D5.meta.rejilla.celdas_por_sigma + ' celdas por σ: ' + n5(D5.m2.familia.sigmas_m[2], 1) + ' m, que es la tercera parada del deslizador. El presupuesto del ráster no es presentación: decide qué selectores se pueden dibujar, y el módulo 5 descarta dos por esto.',
        retroFallo: 'Media rejilla es celda doble: ' + n5(2 * D5.m2.familia.celda_m, 1) + ' m. Y el suelo son ' + D5.meta.rejilla.celdas_por_sigma + ' celdas por σ —eso lo dice el módulo 2, no el enunciado—, así que ' + n5(2 * D5.m2.familia.celda_m, 1) + ' × ' + D5.meta.rejilla.celdas_por_sigma + ' = ' + n5(D5.m2.familia.sigmas_m[2], 1) + ' m.'
      },
      {
        tipo: 'opcion',
        pista: 'Los niveles de un factor se ordenan alfabéticamente.',
        pregunta: 'Se marca un patrón con <code>factor(c("oficial", "privado"))</code> y se llama a <code>relrisk</code>. El mapa que sale, ¿qué probabilidad pinta?',
        opciones: [
          { texto: 'P(privado), porque relrisk devuelve la del SEGUNDO nivel del factor', correcta: true,
            retro: 'Y es el defecto que casi publica el módulo 6 al revés: el mapa correcto con el título contrario, todo corriendo y sin un aviso. La guarda que lo caza no es leer la ayuda: es comprobar que donde el mapa es máximo los vecinos son de ese tipo. Medido sobre el mapa que el capítulo SÍ publica —P(oficial), con el orden de niveles fijado a mano—: en su máximo el ' + n5(100 * D5.m6.bogota.orientacion_verificada, 0) + ' % de los vecinos son oficiales, contra el ' + n5(100 * D5.m6.bogota.prop_global, 0) + ' % de toda la ciudad.' },
          { texto: 'P(oficial), porque el primer nivel es el que se pinta y el segundo la referencia',
            retro: 'Justo al revés. El primer nivel es la referencia; lo que se pinta es el segundo.' },
          { texto: 'Las dos a la vez, devueltas como dos superficies complementarias',
            retro: 'Con dos niveles devuelve una sola superficie: la otra es su complemento a uno, y no hace falta pintarla.' },
          { texto: 'Depende del σ, porque decide qué nivel domina el cociente',
            retro: 'El σ cambia lo suave que sale el mapa, no de qué nivel es la probabilidad. El nivel lo decide el factor, antes de suavizar nada.' }
        ] }
    ];

    AUTOEVALUACIONES['cap5-quiz'] = [
      {
        tipo: 'opcion',
        pista: 'El test de cuadrantes también estimaba intensidad local.',
        pregunta: 'Contar en cuadrantes ya estimaba la intensidad local. ¿Qué dos cosas le arregla el estimador por núcleos?',
        opciones: [
          { texto: 'Que las vecindades se solapen y que sus bordes no los ponga una rejilla', correcta: true,
            retro: 'Eso es. Contar en celdas ya era suavizar con un núcleo de caja y sin solapamiento; lo que cambia es el peso y la vecindad, no la idea. Sobre Kennedy los cuadrantes daban entre ' + n5(D5.m1.cuadrantes.intensidad_min_km2, 1) + ' y ' + n5(D5.m1.cuadrantes.intensidad_max_km2, 1) + ' sedes por km².' },
          { texto: 'Que la estimación sea insesgada y que deje de depender de la ventana',
            retro: 'Ni una ni otra. La KDE sigue dependiendo de la ventana —el módulo 4 va justo de eso—, y no es insesgada: lo que estima es la intensidad suavizada por el núcleo, así que aplana los picos y rellena los valles, y más cuanto mayor es σ (los módulos 1 y 2).' },
          { texto: 'Que no haga falta elegir ningún parámetro y que la integral devuelva n sin pedírselo',
            retro: 'Las dos al revés: el tamaño de celda se cambia por σ, que decide todavía más (módulo 2), y la corrección por defecto se pasa un ' + n5(D5.m4.tabla[2].exceso_defecto_pct, 2) + ' % (módulo 4).' },
          { texto: 'Que la marca de cada punto entre en la estimación y que el borde deje de importar',
            retro: 'Las marcas son otra cosa —el módulo 6— y el borde importa más, no menos: el módulo 4 va justo de eso.' }
        ] },
      {
        tipo: 'numerica',
        pista: 'Cada evento trae en media α/β descendientes, y cada descendiente los suyos, y así sucesivamente.',
        pregunta: 'Un proceso de Hawkes tiene tasa de fondo μ = ' + D5.m11.hawkes.pregunta.mu + ', salto α = ' + D5.m11.hawkes.pregunta.alpha + ' y decaimiento β = ' + D5.m11.hawkes.pregunta.beta + '. ¿Cuál es su tasa media de eventos por unidad de tiempo?',
        respuesta: Math.round(D5.m11.hawkes.pregunta.tasa_teorica * 1e4) / 1e4, tolerancia: 0.02,
        retroAcierto: 'μ es solo la tasa de los que llegan de fuera. Cada uno dispara en media α/β = ' + n5(D5.m11.hawkes.pregunta.razon_ramificacion, 4) + ' descendientes, y la cascada suma una serie geométrica: μ/(1 − α/β) = ' + n5(D5.m11.hawkes.pregunta.tasa_teorica, 4) + '. Con los parámetros del módulo 11 la misma cuenta da ' + n5(D5.m11.hawkes.tasa_teorica, 4) + ', y su simulación, ' + n5(D5.m11.hawkes.tasa_simulada, 4) + '.',
        retroFallo: 'No es μ: μ es solo la tasa de los eventos que llegan de fuera. Cada evento dispara en media α/β = ' + n5(D5.m11.hawkes.pregunta.razon_ramificacion, 4) + ' descendientes, cada uno de ellos los suyos, y la serie geométrica da μ/(1 − α/β) = ' + n5(D5.m11.hawkes.pregunta.tasa_teorica, 4) + '. Que α/β sea menor que 1 es justo lo que impide que el proceso explote.'
      },
      {
        tipo: 'opcion',
        pista: 'Compara las dos cifras que el módulo 2 mide.',
        pregunta: 'Entre elegir el núcleo y elegir el ancho de banda, ¿cuál mueve más el mapa, y cuánto?',
        opciones: [
          { texto: 'El ancho: cambiar de núcleo mueve el pico un ' + n5(D5.m2.nucleos.max_dif_pct, 1) + ' % y cambiar de ancho un ' + n5(D5.m2.familia.caida_pct, 0) + ' %', correcta: true,
            retro: 'Y las cuatro superficies de núcleo distinto correlacionan ' + n5(Math.min.apply(null, Object.values(D5.m2.nucleos.cor_con_gaussiano)), 4) + ' o más con la gaussiana: a efectos de lo que un lector ve, son el mismo mapa.' },
          { texto: 'El núcleo: cambiar de núcleo mueve el pico un ' + n5(D5.m2.familia.caida_pct, 0) + ' % y cambiar de ancho un ' + n5(D5.m2.nucleos.max_dif_pct, 1) + ' %',
            retro: 'Son las dos cifras del módulo 2, cambiadas de sitio. Al mismo σ las cuatro superficies de núcleo distinto son casi la misma: el pico se mueve solo un ' + n5(D5.m2.nucleos.max_dif_pct, 1) + ' %.' },
          { texto: 'Los dos por igual: cada uno mueve el pico alrededor de un ' + n5(D5.m2.familia.caida_pct / 2, 0) + ' %',
            retro: 'No se reparten: sobre el mismo patrón, cambiar de núcleo a un σ fijo mueve el pico un ' + n5(D5.m2.nucleos.max_dif_pct, 1) + ' %, y recorrer el abanico de anchos, un ' + n5(D5.m2.familia.caida_pct, 0) + ' %.' },
          { texto: 'Depende del número de puntos: con ' + D5.m4.n + ' sedes ninguna de las dos llega al 10 %',
            retro: 'El número de puntos afecta a la varianza de la estimación, no a cuál de las dos decisiones domina — y el ancho mueve el pico un ' + n5(D5.m2.familia.caida_pct, 0) + ' %.' }
        ] },
      {
        tipo: 'multiple',
        pista: 'Mira qué hizo R con el número y dónde quedó dicho que había pasado algo.',
        pregunta: 'Un selector devuelve exactamente ' + n5(D5.m3.topes[0].sigma, 4) + ' sobre una ventana cuadrada de lado 1, y R ha escrito un aviso en la consola. Marca <strong>todo</strong> lo que es cierto.',
        retroAcierto: 'Las dos: no ha encontrado un óptimo dentro del intervalo, y el valor devuelto no lo delata por sí solo.',
        retroFallo: 'Las dos ciertas son que no ha encontrado un óptimo dentro del intervalo y que el valor devuelto no lo delata por sí solo.',
        opciones: [
          { texto: 'No ha seleccionado nada: ha chocado con la pared del intervalo', correcta: true,
            retro: 'El criterio seguía subiendo cuando se acabó el rango. Publicar ese número como «el ancho óptimo» sería falso.' },
          { texto: 'El valor devuelto es NA o infinito',
            retro: 'No: es finito y tiene el aspecto de cualquier otro. Ese es exactamente el problema.' },
          { texto: 'R lo avisa por consola, pero el valor de retorno no', correcta: true,
            retro: 'El aviso va a la consola y el número va a la variable. En un guion que calcula veinte cosas, el aviso se pierde y el número llega hasta el mapa.' },
          { texto: 'Basta con ampliar el intervalo para que el problema desaparezca',
            retro: 'Amplía el rango, sí, pero el criterio puede seguir subiendo. Lo que hay que hacer es comprobar si el valor coincide con el borde, y decirlo.' }
        ] },
      {
        tipo: 'opcion',
        pista: 'Mira las unidades de cada uno de los tres mapas.',
        pregunta: 'De los tres mapas del módulo 5 —todas las sedes, las sedes con grado 11 y esas mismas pesadas por sus evaluados—, ¿cuál es «el mapa de la demanda educativa»?',
        opciones: [
          { texto: 'Ninguno por sí solo: llamarlo así es una decisión, y hay que escribirla', correcta: true,
            retro: 'Los tres se parecen —correlacionan ' + n5(D5.m5.cor_oferta_grado11, 3) + ', ' + n5(D5.m5.cor_oferta_estudiantes, 3) + ' y ' + n5(D5.m5.cor_grado11_estudiantes, 3) + '— y ninguno cuenta lo mismo. El tercero además cuenta a los estudiantes donde ESTUDIAN, no donde viven.' },
          { texto: 'El de las sedes pesadas por sus evaluados, porque cuenta estudiantes',
            retro: 'Es el más cercano, pero cuenta estudiantes ya matriculados: es demanda ATENDIDA, que es casi lo contrario de demanda insatisfecha.' },
          { texto: 'El de todas las sedes, porque incluye la oferta educativa completa',
            retro: 'Ese es oferta, no demanda: dice dónde hay colegio. Y además incluye sedes de primaria, que no tienen grado 11.' },
          { texto: 'El de las sedes con grado 11, porque restringe a quien puede atender bachillerato',
            retro: 'Sigue siendo oferta, solo que de bachillerato: son ' + n5(D5.m5.capas.grado_11.pct_de_las_sedes, 1) + ' % de las sedes, medidas en edificios.' },
          { texto: 'Ninguno, porque los tres cuentan lo mismo con otra escala',
            retro: 'Ninguno es «el» mapa de la demanda, pero no por eso: no cuentan lo mismo. Correlacionan ' + n5(D5.m5.cor_oferta_grado11, 3) + ', ' + n5(D5.m5.cor_oferta_estudiantes, 3) + ' y ' + n5(D5.m5.cor_grado11_estudiantes, 3) + ', y el tercero cuenta personas, no edificios.' }
        ] },
      {
        tipo: 'opcion',
        pista: 'Mira dónde caen el máximo y el mínimo de una curva rhohat.',
        pregunta: 'Una curva <code>rhohat</code> da una razón de ' + n5(D5.m7.bogota.curva.razon, 0) + ' entre su ρ máximo y su mínimo, pero el <code>ppm</code> lineal sobre la misma covariable da z = ' + n5(D5.m9.distancia.z[1], 2) + '. ¿Se contradicen?',
        opciones: [
          { texto: 'No: la razón de ' + n5(D5.m7.bogota.curva.razon, 0) + ' es casi toda cola, y en el bulto vale ' + n5(D5.m7.bogota.curva.razon_bulto, 2), correcta: true,
            retro: 'Restringida al tramo entre los percentiles 5 y 95 de la covariable observada en los puntos, la curva varía ' + n5(D5.m7.bogota.curva.razon_bulto, 2) + ' veces: la cola infla el titular ' + n5(D5.m7.bogota.curva.cola_infla, 1) + ' veces. Y no es del dato colombiano: sobre bei la elevación pasa de ' + n5(D5.m7.bei.elevacion.razon, 1) + ' a ' + n5(D5.m7.bei.elevacion.razon_bulto, 2) + '. Y la z tampoco mide el tamaño de la relación: impone una forma log-lineal que la curva no tiene (módulo 9), y con los conglomerados dentro ni la relación curva es evidencia (módulo 11).' },
          { texto: 'Sí: uno de los dos está mal calculado y hay que repetir el ajuste',
            retro: 'Los dos están bien calculados. Lo que pasa es que miden cosas distintas sobre tramos distintos de la covariable.' },
          { texto: 'No, porque el ppm es más fiable que rhohat y hay que quedarse con su z',
            retro: 'El ppm supone una forma —log-lineal— que la relación puede no tener. Ni más ni menos fiable: menos flexible.' },
          { texto: 'Sí, y hay que quedarse con la razón porque no supone nada',
            retro: 'rhohat supone menos, pero su mínimo cae en una cola, donde casi no hay puntos con los que estimarlo, y es el que infla la razón. Por eso este material publica las dos razones.' }
        ] },
      {
        tipo: 'multiple',
        pista: 'Van de decisiones que no se ven en la llamada.',
        pregunta: 'Sobre <code>ppm</code>, marca <strong>todo</strong> lo que es cierto.',
        retroAcierto: 'Las tres: el AIC depende de la cuadratura, con la integral bien hecha la distancia no gana al constante, y el ajuste con coordenadas crudas devuelve coeficientes sin errores estándar.',
        retroFallo: 'Las tres ciertas son que el AIC depende de la cuadratura, que con la integral bien hecha la distancia no gana al constante y que el ajuste con coordenadas crudas devuelve coeficientes sin errores estándar.',
        opciones: [
          { texto: 'Dos ppm ajustados con cuadraturas distintas no se pueden comparar por AIC', correcta: true,
            retro: 'El AIC sale de la verosimilitud APROXIMADA por la cuadratura, y cada cuadratura deja sin contar un trozo distinto de ciudad. De nd = ' + D5.m8.cuadratura.tabla[0].nd + ' a nd = ' + D5.m8.cuadratura.tabla[3].nd + ', el AIC se mueve ' + n5(D5.m8.cuadratura.rango_aic, 1) + ' puntos entre la cuadratura que más y la que menos, sin que cambie el modelo.' },
          { texto: 'Si la información de Fisher es singular, ppm falla y hay que atraparlo con try()',
            retro: 'No llega a fallar en tu guion: por dentro <code>solve()</code> no puede invertir la información de Fisher y la consola lo imprime, pero <code>vcov()</code> atrapa ese error, avisa y devuelve NULL, y <code>sqrt(diag(NULL))</code> da una matriz 0 × 0 sin quejarse. Un try() de fuera no ve nada.' },
          { texto: 'Con coordenadas en EPSG:9377 el ajuste devuelve coeficientes pero ningún error estándar', correcta: true,
            retro: 'El número de condición recíproco de la matriz de diseño es ' + D5.m9.crudo.cond_reciproco + '. Centrar y pasar a kilómetros lo sube a ' + D5.m9.centrado.cond_reciproco + ' sin cambiar el modelo: el AIC es el mismo.' },
          { texto: 'El coeficiente estimado también se mueve mucho con la cuadratura',
            retro: 'Se mueve poco en unidades de su propio error: ' + n5(D5.m8.cuadratura.rango_pendiente_en_ee, 2) + ' errores estándar entre la cuadratura que más da y la que menos. Lo que se mueve es el AIC.' },
          { texto: 'Con la integral bien hecha, la distancia al centro no mejora al modelo constante por AIC', correcta: true,
            retro: 'Por el AIC de <code>ppm</code> gana la distancia por ' + n5(D5.m8.comparacion.gana_distancia_ppm, 2) + ' puntos; con la integral bien hecha empatan, ' + n5(D5.m8.comparacion.gana_constante_exacta_max, 2) + ' puntos a favor del constante. Lo que ganaba era la ciudad que la cuadratura no contaba.' }
        ] },
      {
        tipo: 'opcion',
        pista: 'La banda del módulo 10 no se simula contra CSR.',
        pregunta: 'La K inhomogénea del patrón urbano se sale de la banda de su modelo ajustado en el ' + n5(D5.m10.pct_r_fuera_de_banda, 0) + ' % de los radios. ¿Qué se concluye?',
        opciones: [
          { texto: 'Que un gradiente log-lineal en x e y no explica por sí solo la agregación del patrón', correcta: true,
            retro: 'Esa es la bisagra del capítulo, con su alcance: se contrastó un plano, y un plano describe DÓNDE hay más colegios, no que estén cerca unos de otros más de lo que ese «dónde» implica. Con una tendencia de ' + D5.m10.tendencia_flexible[1].coeficientes + ' coeficientes la banda deja de rechazar: con un solo patrón, tendencia y agrupación no se separan. Y el módulo 11 enseña que el ajuste de conglomerado depende de con qué corrección se estimó K: sobre este patrón, μ pasa de ' + n5(D5.m11.ajustes[0].mu, 1) + ' a ' + n5(D5.m11.ajustes[1].mu, 1) + '.' },
          { texto: 'Que el modelo está mal ajustado y bastaría con añadirle covariables',
            retro: 'A medias. Un poco más de tendencia no basta: con un polinomio de grado ' + D5.m10.tendencia_flexible[0].grado + ' la banda sigue rechazando (DCLF p = ' + n5(D5.m10.tendencia_flexible[0].dclf_p, 3) + '). Una de grado ' + D5.m10.tendencia_flexible[1].grado + ' sí se traga la agregación (p = ' + n5(D5.m10.tendencia_flexible[1].dclf_p, 3) + '), pero porque dibuja los grupos como tendencia: describe el dato sin explicarlo. Una covariable de gran escala no arregla parejas cercanas.' },
          { texto: 'Que la banda es demasiado estrecha por usar ' + D5.m10.nsim + ' simulaciones',
            retro: 'Al revés: con ' + D5.m10.nsim + ' simulaciones y la banda por defecto el nivel puntual es ' + n5(D5.m10.nivel_puntual_pct, 1) + ' %, más exigente que el 5 % de una envolvente de 39. Y la conclusión no depende de leerla radio a radio: el test DCLF sobre la curva entera da p = ' + n5(D5.m10.test_global.dclf_p, 3) + '.' },
          { texto: 'Que el patrón no es un proceso puntual simple, y son los duplicados los que lo agregan',
            retro: 'Tiene duplicados —' + D5.m11.duplicados.repetidos + ' sedes que repiten la posición de otra, en ' + D5.m11.duplicados.sitios + ' sitios— pero quitarlos mueve los parámetros del ajuste como mucho un ' + n5(D5.m11.duplicados.cambio_maximo_pct, 1) + ' %. No son la explicación.' }
        ] }
    ];
"""
# =====================================================================
def reemplaza_region(texto, abre, cierra, nuevo, que, max_lineas, min_lineas=0):
    if texto.count(abre) != 1:
        sys.exit(f"PARADO: el ancla de apertura de {que} aparece {texto.count(abre)} veces")
    i = texto.index(abre)
    j = texto.find(cierra, i + len(abre))
    if j < 0:
        sys.exit(f"PARADO: no aparece el ancla de cierre de {que}")
    nl = texto[i:j + len(cierra)].count("\n")
    if nl > max_lineas:
        sys.exit(f"PARADO: la región de {que} tiene {nl} líneas y el tope es {max_lineas}")
    if nl < min_lineas:
        sys.exit(f"PARADO: la región de {que} tiene {nl} líneas y el mínimo es {min_lineas}")
    return texto[:i] + nuevo + texto[j + len(cierra):]


def sustituye(texto, ancla, nuevo, que):
    if texto.count(ancla) != 1:
        sys.exit(f"PARADO: el ancla de {que} aparece {texto.count(ancla)} veces")
    return texto.replace(ancla, nuevo)


# CUÁNTOS MÓDULOS HAY ESCRITOS, declarado y no supuesto. El capítulo son
# doce; mientras no lo sean, `main()` lo dice en voz alta y devuelve 1. Un
# ensamblador que informa «limpio» sobre un capítulo a medias es
# exactamente la falsa calma que este proyecto persigue.
MODULOS_ESCRITOS = 13
MODULOS_OBJETIVO = 13   # el 13, el simulacro del Quiz 2 (decisión del profesor, 2026-09-24)
# La desviación declarada del molde (decisión 1 de la Fase 3): el
# capítulo cubre tres semanas, así que van 12 preguntas y 5
# ejercicios en vez de 8 y 4. Escrito aquí para que se pueda
# comprobar en vez de contarse a mano.
N_PREGUNTAS = 12
N_EJERCICIOS = 5


def main() -> int:
    doc = PLANTILLA.read_text(encoding="utf-8")
    print(f"\n=== ensambla_cap5.py ===\nplantilla: {len(doc)/1024:.0f} KB\n")

    # LA CLAVE DEL DESLIZADOR, COMPROBADA ANTES DE ESCRIBIR NADA.
    # El mapa y el dato guardan el mismo sigma en dos archivos que se
    # escriben con precisiones distintas. Si dejaran de coincidir, el
    # `find()` del navegador devolvería `undefined` y el mapa saldría en
    # blanco con la consola limpia.
    sig_dato = D["m2"]["familia"]["sigmas_m"]
    sig_mapa = [g["sigma_m"] for g in M["kennedy_familia"]]
    if sig_dato != sig_mapa:
        sys.exit("PARADO: los sigmas del dato y los de los mapas no coinciden "
                 f"({sig_dato[:2]}… contra {sig_mapa[:2]}…): el deslizador buscaría por una "
                 "clave que no existe")

    doc = sustituye(doc, "<title>Plantilla de capítulo — Estadística Espacial</title>",
                    "<title>Capítulo 5 · Intensidad por núcleos — "
                    "Estadística Espacial</title>", "título")
    doc = sustituye(doc, "PLANTILLA BASE •\n              5 MÓDULOS DE DEMOSTRACIÓN • UNBOSQUE 2026-II",
                    "CAPÍTULO 5 • INTENSIDAD POR NÚCLEOS Y PROCESOS PUNTUALES •\n"
                    f"              SEMANAS {D['meta']['semanas']} • UNBOSQUE 2026-II",
                    "subtítulo de la cabecera")
    doc = sustituye(doc, "Estadística Espacial (20929) • Plantilla de\n          capítulo • UnBosque 2026-II",
                    "Estadística Espacial (20929) • Capítulo 5 de 10 •\n"
                    f"          Semanas {D['meta']['semanas']} • UnBosque 2026-II", "pie")

    doc = reemplaza_region(doc, "    const courseData = {", "\n    };\n", COURSE_DATA,
                           "courseData + DATOS_CAP5", max_lineas=20)

    # El módulo que se abre primero lo decide la URL (`#modulo-N`), no la plantilla.
    doc = sustituye(doc, ARRANQUE_PLANTILLA, ARRANQUE_CAP5,
                    "el arranque de la página (módulo inicial según #modulo-N)")

    doc = reemplaza_region(
        doc,
        "  <!-- ============================================================ -->\n"
        "  <!-- MÓDULO 1 · Cajas y tipografía",
        "\n  <script>", MODULOS.lstrip("\n") + "\n  <script>",
        "los módulos escritos", max_lineas=600)

    vieja = [l for l in doc.splitlines() if l.startswith("    GEOMAPAS['demo-mapa'] =")]
    if len(vieja) != 1:
        sys.exit(f"PARADO: {len(vieja)} registros de GEOMAPAS['demo-mapa'], se esperaba 1")
    doc = sustituye(doc, vieja[0], GEOMAPAS_JS.rstrip("\n"), "los .geomapa del capítulo")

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
        + "\n    // ================================================================\n"
          "    // Autoevaluación de demostración: una pregunta de cada tipo\n",
        "los simuladores de demostración", max_lineas=140, min_lineas=100)

    doc = reemplaza_region(doc, "    AUTOEVALUACIONES['demo'] = [", "\n    ];\n",
                           QUIZ_JS.lstrip("\n"), "AUTOEVALUACIONES", max_lineas=90)

    # La plantilla trae un simulacro de demostración desde 2026-09-18. Este
    # capítulo lo sustituye por el del Quiz 2 (módulo 13), como el 4 por el del Quiz 1.
    doc = reemplaza_region(doc, "    SIMULACROS['demo'] = {", "\n    };\n",
                           SIMULACRO_JS, "SIMULACROS", max_lineas=40)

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
    doc = baraja_documento(doc, "cap5")

    doc = aplica_boton(doc, PUBLICADO, RAIZ, "franja")
    DESTINO.write_text(doc, encoding="utf-8")

    marcado = doc[:doc.rindex("\n  <script>")]
    mods = doc.count('<template id="module-')
    sims = marcado.count('data-simulador="')
    mapas = marcado.count('data-geomapa="cap5-')
    bl_r = doc.count('class="language-r"')
    bl_py = doc.count('class="language-python"')
    cifras = doc.count("#&gt;")
    lienzos = marcado.count("<canvas")
    con_alt = sum(1 for c in marcado.split("<canvas")[1:] if "aria-label" in c.split(">")[0])
    ejercicios = marcado.count('class="ejercicio-guiado"')
    quices = marcado.count('data-quiz="cap5-')
    preguntas = QUIZ_JS.count("tipo: '")
    opciones_quiz = QUIZ_JS.count("{ texto: '")
    retros = QUIZ_JS.count("retro: '")
    kb = DESTINO.stat().st_size / 1024

    rasteres = ([M[k] for k in M if isinstance(M[k], dict) and M[k].get("modo") == "rejilla"]
                + list(M["kennedy_familia"]))
    crudo = sum(len(json.dumps(m, ensure_ascii=False)) for m in rasteres) / 1024
    # EL REPARTO DEL RÁSTER SE DECLARA, que es lo que pide la decisión 5:
    # el peso no recorta explicación, pero sí se dice de dónde sale.
    empacado = sum(len(json.dumps(_empaqueta(m), ensure_ascii=False))
                   for m in rasteres) / 1024
    puntos_kb = sum(len(json.dumps(M[k], ensure_ascii=False)) for k in M
                    if isinstance(M[k], dict) and M[k].get("modo") == "puntos") / 1024

    print(f"{DESTINO.relative_to(RAIZ) if DESTINO == PUBLICADO else DESTINO}  {kb:.0f} KB")
    print(f"  {mods} módulos · {sims} simuladores · {mapas} mapas · "
          f"{bl_r} bloques de R y {bl_py} de Python · {cifras} cifras anunciadas")
    print(f"  {lienzos} lienzos, {con_alt} con aria-label")
    print(f"  {preguntas} preguntas en {quices} autoevaluaciones "
          f"({opciones_quiz} opciones, {retros} con su retroalimentación) · "
          f"{ejercicios} ejercicios guiados")
    print(f"  ráster: {len(rasteres)} superficies · {crudo:.0f} KB sin empaquetar → "
          f"{empacado:.0f} KB con máscara aparte y deltas por fila "
          f"({100 * empacado / crudo:.0f} %), ida y vuelta comprobada en las "
          f"{len(rasteres)}")
    print(f"  reparto del documento: {empacado:.0f} KB de ráster + {puntos_kb:.0f} KB de "
          f"mapas de puntos + {kb - empacado - puntos_kb:.0f} KB de todo lo demás "
          f"= {kb:.0f} KB")

    simulacros = marcado.count('data-simulacro="')
    print(f"  {simulacros} simulacro con {N_SIM} preguntas (variante {SIM['variante']}, sin clave; "
          f"tipos: {', '.join(sorted(TIPOS_SIM))})")
    problemas = []
    if simulacros != 1:
        problemas.append(f"simulacros: {simulacros} (se espera 1, el del módulo 13)")
    # lo que se publica no puede llevar la clave: ni la marca, ni la retroalimentación
    reg = doc[doc.index("SIMULACROS['cap5-simulacro']"):]
    reg = reg[:reg.index("\n    };\n")]
    for pista in ("correcta", "retro", "Correcto", "Cierta.", "Falsa."):
        if pista in reg:
            problemas.append(f"el simulacro publica «{pista}»")
    if "\u0302" in reg:
        problemas.append("el simulacro publica un sombrero combinante sin pasar a TeX (ver _sombreros)")
    if mods != MODULOS_ESCRITOS:
        problemas.append(f"módulos: {mods} y hay {MODULOS_ESCRITOS} escritos")
    if bl_r != bl_py:
        problemas.append(f"R y Python descuadrados: {bl_r} y {bl_py}")
    if lienzos != con_alt:
        problemas.append(f"lienzos sin aria-label: {lienzos - con_alt}")
    # NI EL TÍTULO COMO ETIQUETA, NI UNA LECTURA QUE NO LO DESCRIBA (M9). Tener
    # `aria-label` no basta: hasta el 2026-10-27 los once lo tenían, y era el
    # título. Se mira el marcado tal como lo escribe `sim()`, y se exige que
    # lo cubra entero: un simulador con lectura que la expresión no reconozca
    # también para, porque sería uno que esta guarda no está mirando.
    _sims = list(_re.finditer(
        r'data-simulador="([^"]+)">\s*<h4>((?:(?!</h4>).)*)</h4>(?:(?!data-simulador=).)*?'
        r'<div class="grafico-wrapper"[^>]*>\s*<canvas([^>]*)></canvas>\s*</div>\s*'
        r'<div class="simulador-lectura"([^>]*)>', marcado, _re.S))
    _con_lectura = marcado.count('class="simulador-lectura"')
    if len(_sims) != _con_lectura:
        problemas.append(f"simuladores con lectura: {_con_lectura}, "
                         f"y la guarda de accesibilidad reconoce {len(_sims)}")
    for m in _sims:
        ident, lienzo, caja = m.group(1), m.group(3), m.group(4)
        titulo = _html.unescape(_re.sub(r"<[^>]+>", "", m.group(2))).strip()
        etq = _re.search(r'aria-label="([^"]*)"', lienzo)
        etq = _html.unescape(etq.group(1)).strip() if etq else ""
        if titulo in etq or len(etq) < 80:
            problemas.append(f"{ident}: el aria-label no describe el gráfico («{etq[:50]}»)")
        if (f'aria-describedby="lectura-{ident}"' not in lienzo
                or f'id="lectura-{ident}"' not in caja or 'aria-live="polite"' not in caja):
            problemas.append(f"{ident}: la lectura no es la descripción del lienzo")
    # «DESCRIBIR EL MAPA» (2026-11-02). Cada mapa que el documento usa trae su
    # descripción —la familia, una por sigma—, y lo que esas frases afirman de
    # la forma se comprueba contra el dato: una descripción que miente sobre
    # el mapa es peor que ninguna, porque quien la lee no tiene cómo verla.
    problemas += revisa_textos(marcado, GEOMAPAS_JS, DESCRIPCIONES)
    if len(DESC_FAMILIA) != len(FAM["sigmas_m"]):
        problemas.append("la familia no tiene una descripción por sigma")
    if not all(b < a for a, b in zip(FAM["max_km2"], FAM["max_km2"][1:])):
        problemas.append("«al abrir el núcleo el mapa se aclara»: el máximo no baja con sigma")
    if FAM["focos"][-1] != 1 or not FAM["foco"]["pico_una_sede_km2"] < FAM["foco"]["primer_corte_km2"]:
        problemas.append("la familia: o el σ más ancho no deja un solo foco, o una sede sola ya se ve")
    if _CQ["conteo_max"] < 3 * max(_CQ["conteo_min"], 1):
        problemas.append("Kennedy: «no se reparten parejo» y la celda más llena no triplica a la más vacía")
    _pk = {c: m5["capas"][c]["picos"] for c in ("oferta", "grado_11", "estudiantes")}
    if _pk["oferta"][2]["valor_km2"] < 0.5 * _pk["oferta"][0]["valor_km2"]:
        problemas.append("la oferta: «no tiene un solo centro» y el tercer pico no llega a la mitad del primero")
    if not (m5["capas"]["grado_11"]["max_km2"] < m5["capas"]["oferta"]["max_km2"]
            and m5["cor_oferta_grado11"] > 0.9):
        problemas.append("bachillerato: «el dibujo de la oferta, con los picos más bajos» ya no vale")
    if _pk["estudiantes"][0]["localidad"] == _pk["grado_11"][0]["localidad"]:
        problemas.append("estudiantes: el pico ya no se mueve de la localidad del mapa sin pesar")
    if (len(_MAY) < 3 or M["proporcion_oficial"]["rango"] != [0, 1]
            or not all(f["pct_area_mayoria"] > 50 for f in _MAY)):
        problemas.append("P(oficial): «el verde» pide tres localidades con mayoría en más de la mitad, "
                         "y una escala de 0 a 1")
    if not all(f["zona"].startswith("sur") for f in _MAY):
        problemas.append("P(oficial): «el verde está en el sur» y alguna de las tres no lo está: "
                         + ", ".join(f"{f['localidad']} {f['zona']}" for f in _MAY))
    # Los colores que nombran las descripciones: la paleta divergente va de
    # café (0, privado) a verde (1, oficial), y la cualitativa pinta el primer
    # nivel en naranja (#E69F00) y el segundo en azul (#56B4E9).
    if M["sector_puntos"]["niveles"] != ["privado", "oficial"]:
        problemas.append("sectores: «azul las oficiales, naranja las privadas» depende del orden de niveles")
    if ejercicios != N_EJERCICIOS:
        problemas.append(f"ejercicios: {ejercicios} (la desviación declarada son "
                         f"{N_EJERCICIOS})")
    if preguntas != N_PREGUNTAS:
        problemas.append(f"preguntas: {preguntas} (la desviación declarada son "
                         f"{N_PREGUNTAS})")
    if quices != 2:
        problemas.append(f"autoevaluaciones: {quices} y son dos, la del módulo 6 y la del 12")
    # EL ARRANQUE, COMPROBADO Y NO SUPUESTO. Si alguien reescribe ARRANQUE_CAP5 y
    # pierde la lectura del fragmento, los enlaces «Leer en el material» de las
    # diapositivas vuelven a caer en el módulo 1 y no falla nada que se vea.
    if (doc.count("function moduloDeLaUrl()") != 1
            or "loadModule(moduloDeLaUrl() || 1);" not in doc
            or "      loadModule(1);\n      setupEventListeners();" in doc):
        problemas.append("el arranque no abre el módulo que pide #modulo-N: los enlaces "
                         "«Leer en el material» de las diapositivas caerían en el módulo 1")
    # LA CLAVE DE LA RETROALIMENTACIÓN, COMPROBADA Y NO SUPUESTA.
    # El motor lee `op.retro`; los capítulos 3 y 4 escribieron `respuesta`
    # y sus 68 explicaciones por opción no se dibujan nunca, sin un solo
    # error en consola. Aquí para el ensamblado.
    if "respuesta: '" in doc or "explicacion: '" in doc:
        problemas.append("hay opciones con la clave `respuesta`/`explicacion`: "
                         "el motor lee `retro`, `retroAcierto` y `retroFallo`, "
                         "y lo que no lee no se dibuja")
    if retros != opciones_quiz:
        problemas.append(f"opciones de quiz sin `retro`: {opciones_quiz - retros} "
                         f"de {opciones_quiz}")
    if problemas:
        print("\n  PROBLEMAS:")
        for p in problemas:
            print(f"   - {p}")
        return 1

    if MODULOS_ESCRITOS < MODULOS_OBJETIVO:
        print(f"\n  EN CONSTRUCCIÓN: {MODULOS_ESCRITOS} de {MODULOS_OBJETIVO} módulos. "
              "No es publicable todavía.")
        return 1
    print("\n  Capítulo 5 ensamblado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
