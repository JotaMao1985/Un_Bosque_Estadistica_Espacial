#!/usr/bin/env python3
"""
ensambla_cap4.py — construye el capítulo 4 del material (T3.2)

Material de Estadística Espacial 2026-II (20929).
«Patrones puntuales: descripción, CSR y funciones de resumen» · semanas 6-7

MISMO REPARTO QUE LOS CAPÍTULOS 1, 2 Y 3 (Checkpoint 1: el capítulo 1 es
el molde):

  · La **prosa** vive en f-strings y se interpola aquí desde el JSON. Es
    lo que audita `audita_texto_cap4.py`, y `sin_aritmetica.py` vigila
    que ninguna de esas cifras se CALCULE aquí en vez de venir de R.
  · El **JavaScript** NO se interpola: recibe el JSON entero como
    `DATOS_CAP4` y saca de ahí sus cifras con `n5()`.
  · Los **mapas** se registran con su JSON LITERAL, no con una función.

LA DESVIACIÓN DEL MOLDE, DECLARADA (decisión 2 de Javier, 2026-08-21):
**12 preguntas y 11 ejercicios** en vez de 8 y 4 (desde R5,
un ejercicio por módulo de contenido). El capítulo cubre DOS
semanas de clase, igual que el 2, y por el mismo motivo. Las doce
preguntas se reparten en el quiz de 8 más un bloque intermedio de 4
«trampas de patrones puntuales» tras el módulo 6, que es donde el
capítulo ya ha dado suficiente cuerda para caer en ellas.

LO QUE ESTE CAPÍTULO ESTRENA, y va declarado:
  · Es el primero cuyos mapas son TODOS de modo `puntos`. Eso destapó un
    hueco en `audita_geomapa()`, que validaba la cuantización solo sobre
    `geom` (A.19).
  · La ventana que se DIBUJA está simplificada a 875 vértices y la que se
    ANALIZA tiene 13 767. Son dos usos distintos del mismo objeto y el
    capítulo lo dice en voz alta, en vez de dejar que el lector suponga
    que el contorno del mapa es el del cálculo.
  · Los bloques de Python NO traducen llamadas a spatstat, porque no
    existe equivalente: reimplementan la matemática con numpy y scipy.
    Es el mismo camino largo que recorre `audita_cap4.py`, y por eso se
    sabe que llega al mismo sitio.

Y LA REGLA DEL RITMO (§9.1 del plan): ningún módulo abre pidiendo trabajo
· todo componente interactivo va con dos párrafos, el que lo motiva y el
que lo cierra · el encabezado del módulo es un contrato.

Uso:  python3 precalculo/ensambla_cap4.py
      (desde la carpeta `Estadistica espacial/`)
"""
from __future__ import annotations

import hashlib
import html as _html
import json
import math
import os
import re
import pathlib
import sys
from baraja_opciones import _bloques, _fin, baraja_repartida, posiciones_cargadas
from motores import lee_motor
import genera_referencias  # noqa: E402  (R4: las citas y las listas, generadas)

RAIZ = pathlib.Path(__file__).resolve().parent.parent
from pon_boton_indice import aplica as aplica_boton
import mide_duraciones_cap1  # noqa: E402
PLANTILLA = RAIZ / "plantilla" / "plantilla-capitulo.html"
SALIDAS = RAIZ / "precalculo" / "salidas"
PUBLICADO = RAIZ / "Htmls_Espacial" / "capitulo-4-patrones-puntuales.html"
# `CAP4_DESTINO` manda la salida a otra parte, como en los capítulos 1, 2, 3
# y 5: el ensamblador escribe el HTML ANTES de correr sus guardas, y
# `prueba_ensambla_cap4.py` lo ejecuta con guardas rotas a propósito. El
# botón al índice se calcula siempre para la ruta publicada.
DESTINO = pathlib.Path(os.environ.get("CAP4_DESTINO") or PUBLICADO)

D = json.loads((SALIDAS / "cap4_datos.json").read_text(encoding="utf-8"))
M = json.loads((SALIDAS / "cap4_mapas.json").read_text(encoding="utf-8"))
S = json.loads((SALIDAS / "cap4_soluciones.json").read_text(encoding="utf-8"))
# El simulacro del módulo 13: una variante del quiz SIN CLAVE, generada por
# `Quiz Cap3-Cap4 (20929)/exporta_quiz.py`, que vive fuera de este repositorio porque el banco
# lleva las respuestas. Aquí solo llegan enunciados y opciones.
SIM = json.loads((SALIDAS / "cap4_simulacro.json").read_text(encoding="utf-8"))
MINUTOS_SIM = 40   # los del quiz (decisión del profesor, 2026-09-16)
# La animación de K y g de los módulos 8 y 9 (`genera_cap4_kanillo2d.R`): la página lleva de aquí solo las
# coordenadas CRUDAS de los tres canónicos (las de los mapas van cuantizadas, y en los nodos con empates eso
# decide de qué lado cae una pareja); K y las cuentas las calcula el navegador, y `prueba_kanillo2d.py` las mide
# contra estas cifras. Y el RESUMEN que cita la prosa, aparte: el auditor de cifras lee ese y no las coordenadas
# (la lección del capítulo 6: cientos de decimales nuevos dejan colar por azar enteros cortos inyectados).
KN = json.loads((SALIDAS / "cap4_kanillo2d.json").read_text(encoding="utf-8"))
KS = json.loads((SALIDAS / "cap4_kanillo2d_resumen.json").read_text(encoding="utf-8"))

m1, m2, m3, m4 = D["m1"], D["m2"], D["m3"], D["m4"]
m5, m6, m7 = D["m5"], D["m6"], D["m7"]
m8, m9, m10, m11 = D["m8"], D["m9"], D["m10"], D["m11"]
CORR = {c["correccion"]: c for c in m10["correcciones"]}
ESC = {z["nsim"]: z for z in m11["escala_nsim"]}


# ---------------------------------------------------------------------
# Ayudantes de formato. Los mismos que los capítulos 2 y 3: la regla de
# publicación de T0.5 son CINCO decimales para toda cifra de la que el
# texto argumente.
# ---------------------------------------------------------------------
def n(x, d=5):
    return f"{float(x):.{d}f}"


def ent(x):
    """Entero con espacio fino U+202F. NO usar dentro de KaTeX.

    El espacio ES el fino irrompible, y hubo que decirlo dos veces: la
    revisión del 2026-09-08 encontró que el docstring prometía U+202F y la
    línea de abajo escribía un U+0020 corriente, así que «2 209» podía
    partirse de renglón como «2» y «209». Los capítulos 1, 2 y 3 sí usaban
    el fino —38, 45 y 33 en lo publicado—; el 4 tenía UNO, y venía del
    ayudante de JavaScript. Los capítulos 5 y 6 heredaron la misma errata.
    """
    return f"{int(round(float(x))):,}".replace(",", "\u202f")


def ent_mate(x):
    """El mismo entero para DENTRO de una fórmula: KaTeX no entiende U+202F."""
    return f"{int(round(float(x))):,}".replace(",", r"\,")


def n_signo(x, d=5):
    """La cifra con su signo explícito y el menos tipográfico U+2212.

    Existe para el módulo 8, donde lo que se lee no es la magnitud sino el
    signo: «-0,08463» con guion corto, en un capítulo que escribe «L − r»
    con menos tipográfico, es la misma inconsistencia que el informe
    señalaba en los ejercicios.
    """
    return f"{float(x):+.{d}f}".replace("-", "\u2212")


def enumera(xs, conj="y"):
    """«a, b y c»: para las listas de las descripciones de los lienzos."""
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {conj} " + xs[-1]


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

# R4 · T4.1, el molde de los capítulos 1 a 3. La lista de fuentes de cada módulo que cita la escribe
# `genera_referencias.genera()` entre los dos marcadores, con las obras de las <cite class="cita"> de ESE módulo.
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


# ---------------------------------------------------------------------
# R3 · T3.3: CADA BLOQUE CORRE SOLO, copiado tal cual en una carpeta con
# `entrega/datos/` (verifica_bloques.py --fuera). Por eso cada uno vuelve a
# cargar sus paquetes y a leer sus datos; los prólogos comunes viven aquí
# una vez y se repiten en la página. Las direcciones, versiones y licencias
# de los archivos salen de `extracto` (genera_datos_cap4.R): aquí no se
# escribe ninguna.
# ---------------------------------------------------------------------
EX = D["extracto"]
PROC_EX = EX["procedencia"]


def enlace_datos(clave):
    f = EX[clave]
    return (f'<a href="../{f["ruta"]}" download target="_blank" rel="noopener">'
            f'<code>{f["archivo"]}</code></a> ({ent(f["kb"])}&nbsp;KB)')


def _fuente(clave):
    f = PROC_EX[clave]
    return (f'<a href="{f["url"]}" target="_blank" rel="noopener"><code>{f["id"]}</code></a>')


def nota_datos(*claves):
    """La nota de descarga de un módulo: enlaces, atribución, licencia y la ruta que el código busca."""
    enl = [enlace_datos(c) for c in claves]
    lista = enl[0] if len(enl) == 1 else ", ".join(enl[:-1]) + " y " + enl[-1]
    atr = []
    if "sedes" in claves:
        atr.append(f'Las sedes son de la <strong>{PROC_EX["sedes"]["fuente"]}</strong> ({_fuente("sedes")}, '
                   f'versión {PROC_EX["sedes"]["version"]}, {PROC_EX["sedes"]["licencia"]}).')
    if "urbana" in claves or "dc" in claves:
        que = []
        if "urbana" in claves:
            que.append(f'del perímetro urbano ({_fuente("urbana")})')
        if "dc" in claves:
            que.append(f'de las localidades ({_fuente("localidades")})')
        atr.append(("La ventana sale " if len(que) == 1 else "Las ventanas salen ") + " y ".join(que)
                   + f', de la <strong>{PROC_EX["urbana"]["fuente"]}</strong> ({PROC_EX["urbana"]["licencia"]}), '
                   + ('con cambios: ' + ('' if len(que) == 1 else 'cada capa ') + 'se unió en un solo polígono y se reproyectó a EPSG:')
                   + f'{PROC_EX["epsg"]}.')
    if "regimenes" in claves:
        pq = PROC_EX["paquete"]
        atr.append(f'Los patrones canónicos salen del paquete <code>{pq["nombre"]}</code> {pq["version"]} de R '
                   f'({_html.escape(pq["licencia"], quote=False)}).')
    ruta = "El código los busca" if len(claves) > 1 else "El código lo busca"
    return (f'      <p class="text-sm nota-datos" style="margin:0 0 0.5rem;">Para correr los bloques de abajo hace '
            f'falta {lista}. {" ".join(atr)} {ruta} en <code>entrega/datos/</code>.</p>\n\n')


# Los prólogos comunes de los bloques (sin llaves: se interpolan en los f-strings).
R_URB = """library(sf); library(spatstat)

cole  &lt;- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
v_urb &lt;- st_read("entrega/datos/cap4_ventana_urbana.gpkg", quiet = TRUE)
xy &lt;- st_coordinates(cole)
# ppp() descarta las sedes de fuera del perimetro, y lo avisa
p_urb &lt;- ppp(xy[, 1], xy[, 2], window = as.owin(st_union(v_urb)))
"""

PY_URB = """import geopandas as gpd, numpy as np

cole  = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
v_urb = gpd.read_file("entrega/datos/cap4_ventana_urbana.gpkg").union_all()
xy = np.c_[cole.geometry.x, cole.geometry.y]
XU = xy[cole.geometry.covered_by(v_urb).to_numpy()]   # las sedes urbanas
"""

PY_REG = """import numpy as np, pandas as pd

reg = pd.read_csv("entrega/datos/cap4_regimenes.csv")
"""

PY_CELDA = """# El binado de `quadratcount` es el de `cut()`: (a, b], con el mas
# bajo cerrado por los dos lados. Reproducirlo importa.
def celda(v, lo, hi, k):
    b = np.linspace(lo, hi, k + 1)
    return np.clip(np.searchsorted(b, v, side="left") - 1, 0, k - 1)
"""

PY_KTRAS = """# La formula del modulo 8, pieza a pieza, sobre una ventana RECTANGULAR
# a x b. El peso de traslacion es |W| entre el area de solape de la
# ventana con su copia desplazada por el vector que une los dos puntos, y
# en un rectangulo ese solape es exactamente (a-|dx|)(b-|dy|): aqui es
# exacto, sin la imagen que spatstat usa con los poligonos. El codigo suma
# 1/solape, que es w_ij / |W|, y por eso divide al final por n(n-1)/|W|^2:
# es el |W| que le falta a cada peso por el |W| / (n(n-1)) de delante.
def K_traslacion(x, y, a, b, r):
    n = len(x); W = a * b                                       # n y |W|
    dx = np.abs(x[:, None] - x[None, :]); dy = np.abs(y[:, None] - y[None, :])
    dist = np.hypot(dx, dy)                                     # d_ij
    sol = np.clip(a - dx, 0, None) * np.clip(b - dy, 0, None)   # el solape
    m = ~np.eye(n, dtype=bool)                                  # j distinto de i
    return np.array([float((1 / sol[m])[dist[m] <= rr].sum())  # el indicador
                     for rr in r]) / (n * (n - 1) / W ** 2)
"""

_CUADRADA = "max-width:420px;width:100%;margin:0 auto;"
ANCHOS = {"cap4-csr": _CUADRADA, "cap4-pesos": "max-width:480px;width:100%;margin:0 auto;",
          "cap4-rejilla": "max-width:440px;width:100%;margin:0 auto;",
          "cap4-rejilla-nx": "max-width:440px;width:100%;margin:0 auto;"}


def sim(ident, titulo, pie="", alto=260, mandos=True, *, aria):
    """Un simulador con su lienzo de Chart.js —o una figura fija, si no lleva mandos.

    `aria` ES OBLIGATORIO, y es lo que oye quien no ve el gráfico (M9 de la
    segunda revisión del capítulo 5, llevado aquí el 2026-10-27). Hasta
    entonces el lienzo llevaba el título como `aria-label`: «Contar en
    cuadrantes», sin ejes, sin series y sin datos. Ahora dice qué se dibuja
    —los ejes, las series con su color, qué cambian los botones—, y la
    lectura, que es donde están las cifras, es su descripción
    (`aria-describedby`) y se anuncia cuando cambia (`aria-live`). El
    ensamblado para si un lienzo vuelve a repetir su título.

    `mandos=False` es para los que no tienen ninguno. `cap4-cuadrantes` es una
    figura fija —la rejilla la fija el precálculo— y publicaba un contenedor de
    mandos vacío, un icono de deslizadores y un párrafo que decía «Elige el
    tamaño de la rejilla». Lo destapó la revisión del capítulo 5 (2026-09-02)
    buscando el gemelo de su módulo 8.

    `.grafico-wrapper` CON ALTURA EXPLÍCITA es el contrato de la
    plantilla: inventarse una clase deja el canvas a cero de alto,
    Chart.js crea el gráfico sin quejarse y el simulador sale en blanco
    con la consola limpia (defecto nº 5 de A.13).
    """
    icono = "fa-sliders" if mandos else "fa-chart-column"
    return f"""      <div class="simulador" data-simulador="{ident}">
        <h4><i class="fas {icono}" aria-hidden="true"></i> {titulo}</h4>
        {f'<p class="simulador-intro">{pie}</p>' if pie else ''}
{'        <div class="simulador-controles"></div>' + chr(10) if mandos else ''}\
        <div class="grafico-wrapper" style="height:{alto}px;{ANCHOS.get(ident, '')}">
          <canvas role="img" aria-label="{_html.escape(aria)}" aria-describedby="lectura-{ident}"></canvas>
        </div>
        <div class="simulador-lectura" id="lectura-{ident}" aria-live="polite"></div>
      </div>
"""


# Lo que ve quien tiene JavaScript bloqueado o el motor no monta: lo mismo que dice la animación, sin el lienzo.
ANIM_RESERVA = {
    "disco": ("La animación se carga al llegar aquí. Si no aparece, el texto de este módulo dice lo mismo: K cuenta, "
              "alrededor de cada punto, los otros que caen dentro de un disco de radio r, los promedia, los divide por "
              "la intensidad y lo compara con π r², lo que daría el azar."),
    "anillo": ("La animación se carga al llegar aquí. Si no aparece, el texto de este módulo dice lo mismo: K cuenta los "
               "vecinos de cada punto dentro de un disco de radio r, así que lo que encontró cerca lo sigue contando lejos; "
               "g mira solo el anillo de radio r, y por eso dice a qué distancia está la estructura."),
}


def anim2d_html(ident, titulo, pie, escena):
    """Una animación 2D (`anim2d.js` + `kanillo2d.js`): un contenedor vacío que el motor monta cuando se ve.

    Es un `.simulador` más —lo registra `SIMULADORES[ident]` y lo destruye `destruirSimuladores()`—, pero sin
    lienzo ni mandos en el marcado: los construye el motor. El `.a2d-cargando` reserva el sitio y es el texto
    que ve quien lo tenga bloqueado. Los lienzos que el motor crea no están en el marcado, así que no cuentan
    para el auditor de `aria-label`; cada uno lleva el suyo al crearse. (El mismo molde que el capítulo 6.)
    """
    return f"""      <div class="simulador" data-simulador="{ident}">
        <h4><i class="fas fa-diagram-project" aria-hidden="true"></i> {titulo}</h4>
        <p class="simulador-intro">{pie}</p>
        <div class="a2d-montaje" data-escena="{escena}"><p class="a2d-cargando">{ANIM_RESERVA[escena]}</p></div>
      </div>
"""


def sim_distancias():
    """Dos lienzos con los mismos mandos: el plano de los segmentos y la curva que suben."""
    return f"""      <div class="simulador" data-simulador="cap4-distancias">
        <h4><i class="fas fa-sliders" aria-hidden="true"></i> Las distancias que miden G y F</h4>
        <p class="simulador-intro">Elige patrón y función, y mueve r con el deslizador (o las flechas del teclado).</p>
        <div class="simulador-controles"></div>
        <div class="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div class="grafico-wrapper" style="min-width:0;height:300px;max-width:420px;width:100%;margin:0 auto;">
            <canvas role="img" aria-label="{_html.escape(_ARIA_DIST_P)}" aria-describedby="lectura-cap4-distancias"></canvas>
          </div>
          <div class="grafico-wrapper" style="min-width:0;height:300px;">
            <canvas role="img" aria-label="{_html.escape(_ARIA_DIST_C)}" aria-describedby="lectura-cap4-distancias"></canvas>
          </div>
        </div>
        <div class="simulador-lectura" id="lectura-cap4-distancias" aria-live="polite"></div>
      </div>
"""


def sci(x, unidad=""):
    """Una cifra muy pequeña en notación de potencia de diez, sin KaTeX."""
    m, e = f"{float(x):.1e}".split("e")
    return f"{m} × 10<sup>{int(e)}</sup> {unidad}".strip()


def sim_paneles(ident, titulo, pie, paneles, alto=200, *, aria):
    """Un simulador con VARIOS lienzos bajo los mismos mandos, en rejilla.

    `aria` es la lista de descripciones, una por panel y en su orden: lo que
    dibuja cada recuadro. Hasta el 2026-10-27 cada lienzo llevaba «título:
    etiqueta», que repetía lo que el lector de pantalla ya había leído en el
    `<h4>` y en la `.grafico-etiqueta`. Los seis lienzos se describen con la
    misma lectura, que es la del patrón elegido.

    Nace para `cap4-seis` (2026-09-24): las seis funciones del capítulo
    sobre el mismo patrón, para que la tabla de las direcciones se pueda
    comprobar de una vez. Cada panel lleva su `.grafico-etiqueta` encima,
    que es como la plantilla rotula un panel dentro de un simulador.

    LA REJILLA VA EN LÍNEA porque la plantilla no tiene una: dos columnas
    donde quepan y una en el teléfono. `min(100%, 300px)` es lo que impide
    que a 375 px una columna de 300 más el relleno del simulador desborde.
    Y `margin-top:0` en cada lienzo anula la regla `.grafico-wrapper +
    .grafico-wrapper`, pensada para paneles apilados: en rejilla desalinea
    la segunda columna.
    """
    if len(aria) != len(paneles):
        sys.exit(f"PARADO: {ident} tiene {len(paneles)} paneles y {len(aria)} descripciones")
    celdas = "".join(
        f"""          <div>
            <p class="grafico-etiqueta">{p}</p>
            <div class="grafico-wrapper" style="height:{alto}px; margin-top:0;">
              <canvas role="img" aria-label="{_html.escape(a)}" aria-describedby="lectura-{ident}"></canvas>
            </div>
          </div>
""" for p, a in zip(paneles, aria))
    return f"""      <div class="simulador" data-simulador="{ident}">
        <h4><i class="fas fa-sliders" aria-hidden="true"></i> {titulo}</h4>
        <p class="simulador-intro">{pie}</p>
        <div class="simulador-controles"></div>
        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(min(100%, 300px), 1fr)); column-gap:1rem;">
{celdas}        </div>
        <div class="simulador-lectura" id="lectura-{ident}" aria-live="polite"></div>
      </div>
"""


def fila(*celdas):
    cab, resto = celdas[0], celdas[1:]
    return ('            <tr><th scope="row">' + str(cab) + '</th>'
            + ''.join('<td>' + str(c) + '</td>' for c in resto) + '</tr>\n')


def quiz_html(ident, titulo, bajada):
    """El marcado ENTERO que `renderAutoevaluacion` espera (defecto nº 6 de A.13)."""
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


def simulacro_html(ident, titulo, bajada):
    """El marcado que `renderSimulacro` espera: mandos, preguntas y resumen, todos vacíos."""
    return f"""      <div class="simulacro" data-simulacro="{ident}">
        <h4><i class="fas fa-stopwatch" aria-hidden="true"></i> {titulo}</h4>
        <p class="text-sm" style="margin-bottom:0;">{bajada}</p>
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


def mapa_html(ident, titulo, controles=False):
    """El div de un `.geomapa`, y sus controles FUERA de él.

    `iniciarGeomapas()` REESCRIBE el `innerHTML` del div del mapa. Un
    `<div class="geomapa-controles">` puesto dentro desaparece en ese
    momento: el capítulo se ve perfecto, la consola está limpia y los
    botones no existen.
    """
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


# LAS DURACIONES SE MIDEN (R3, con el método del capítulo 1): las mide `precalculo/mide_duraciones_cap1.py`
# sobre el HTML ensamblado, y `guardas_de_r3()` para el ensamblado si una se sale de ±15 %. Son las del camino
# principal (sin los paneles de deducción ni resolver los ejercicios).
TITULOS = (
    ("Qué es un proceso puntual", "La ventana forma parte del estimador", "12 min"),
    ("La intensidad λ", "Homogénea, inhomogénea y el estimador por conteo", "16 min"),
    ("Los tres regímenes", "Aleatorio, regular, agregado", "16 min"),
    ("CSR", "El proceso de Poisson homogéneo y sus dos propiedades", "10 min"),
    ("El test de cuadrantes", "Y su ceguera: dos patrones con el mismo χ²", "10 min"),
    ("El tamaño del cuadrante", "Esto es el MAUP otra vez", "18 min"),
    ("Las funciones G y F", "Distancias al vecino y al espacio vacío, y su cociente J", "27 min"),
    ("La función K de Ripley", "Sus piezas, la L de Besag, y qué ve y qué no", "28 min"),
    ("La correlación de pares g(r)", "Por qué g es más legible que K, y los ocho resúmenes lado a lado", "28 min"),
    ("Efectos de borde", "Tres correcciones, y lo que cuestan", "19 min"),
    ("Envolventes de simulación", "Qué NO es un p-valor de envolvente", "25 min"),
    ("Autoevaluación y ejercicios", "Once preguntas y once ejercicios guiados", "26 min"),
    ("Simulacro del quiz", "Diez preguntas cronometradas, sin corrección", "2 min"),
)


# =====================================================================
# MÓDULO 1 · Qué es un proceso puntual
# =====================================================================
FIG = D["fig"]
_ARIA_CSR = (
    "Plano cuadrado con la ventana unidad marcada por un recuadro y los puntos de un patrón dentro. Los "
    "botones eligen una de las "
    f"{ent(len(FIG['csr']['realizaciones']))} realizaciones de un proceso de Poisson homogéneo, puntos negros, "
    "o las células del módulo 3, puntos azules, que son un patrón regular. La lectura da el número de puntos "
    "y la R de Clark-Evans del dibujo que se ve.")
_ARIA_REJILLA = (
    "Mapa de la ventana urbana de Bogotá con su contorno y una rejilla de diez por diez: cada celda se "
    "rellena solo en la parte que cae dentro del perímetro y lleva, si cabe, una cifra, que el primer grupo "
    "de botones cambia entre sedes observadas, sedes esperadas y residuo de Pearson, con su signo. La celda "
    "elegida con el deslizador va con un borde grueso y la lectura da sus cifras.")
_ARIA_REJILLA_NX = (
    "Mapa de la ventana urbana de Bogotá con su contorno y una rejilla cuyo lado se elige con los botones, "
    f"de {FIG['rejilla']['nxs'][0]} a {FIG['rejilla']['nxs'][-1]} celdas: cada celda se rellena solo en la parte "
    "que cae dentro del perímetro y lleva, si cabe, las sedes observadas, las esperadas o el residuo de "
    "Pearson. El deslizador marca una celda con un borde grueso y la lectura da sus cifras y el χ² de la rejilla.")
_ARIA_DIST_P = (
    "Plano cuadrado con la ventana y los puntos del patrón elegido. Segmentos unen, según el botón, cada "
    "punto con su vecino más próximo o cada sitio de una rejilla, marcado con una cruz, con el punto más "
    "cercano: continuos los de longitud r o menos y a trazos los demás, con r elegida en el deslizador.")
_ARIA_DIST_C = (
    "Gráfico de escalera contra la distancia r: la proporción de segmentos de longitud r o menos, que sube un "
    "escalón por cada punto o cada cruz, la curva de CSR en oscuro a rayas y una línea punteada vertical en la r elegida. "
    "La lectura da cuántos segmentos cuentan y la proporción.")
_ARIA_PESOS = (
    "Plano de la ventana unidad, con sus pinos en gris y una pareja A y B junto al borde derecho: el centro "
    "en negro y su vecina en blanco, unidos por un segmento. Según el botón se añade la ventana desplazada y "
    "su solape, la circunferencia centrada en el primero con su parte de fuera a trazos, o la zona donde un "
    "disco de radio d cabe entero. La lectura da el peso de la pareja.")
_ARIA_FORMACION = (
    "Gráfico de línea contra la distancia r, en L(r) − r, de los pinos japoneses: las curvas simuladas de "
    "CSR como líneas tenues, la banda entre los cuantiles 2.5 y 97.5 de las acumuladas sombreada en gris, la observada en verde "
    "grueso, el cero de CSR en oscuro a rayas y una simulación resaltada en morado de raya y punto. Los botones "
    "eligen cuántas simulaciones se acumulan.")

MOD1 = cabecera(
    1, "Qué es un proceso puntual", "What is a point process",
    "Entender que en un patrón puntual lo aleatorio es la LOCALIZACIÓN, y que "
    "la ventana de observación no acompaña al estimador: forma parte de él."
) + f"""      <p>En los tres capítulos anteriores el dato traía su sitio puesto: un municipio,
        una estación, un condado. Lo que variaba era el valor —la deserción, la
        temperatura— y el sitio estaba fijo. Aquí se invierte. Un <strong>patrón
        puntual</strong> es un conjunto de localizaciones, y lo aleatorio es
        <em>dónde</em> están. No hay valor que mapear: el dato es la posición.</p>

      <p>El capítulo 1 ya presentó el patrón puntual y su ventana (módulos 1 y 2), la intensidad λ
        (módulo 2), el índice de Clark-Evans (módulo 3) y el objeto <code>ppp</code> de
        <code>spatstat</code> (módulo 9). Aquí se retoman y se desarrollan.</p>

      <div class="definition" id="proceso-y-patron">
        <h3>Proceso puntual y patrón puntual</h3>
        <p><span data-afirma="c4-m1-01">Un <strong>proceso puntual</strong> es el mecanismo aleatorio que produce localizaciones en
          el plano: cada vez que actúa sale un conjunto de puntos y, en general, tanto dónde caen como cuántos
          son es aleatorio <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 129"></cite></span>. <span data-afirma="c4-m1-02">Un <strong>patrón puntual</strong> es una realización de ese proceso, es decir, un
          conjunto concreto de localizaciones observadas dentro de una región W <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 129; p. 144"></cite></span>.</p>
        <p style="margin-bottom:0;">Del proceso no se ve nada más que el patrón. Todo lo que se diga del
          mecanismo —con cuánta densidad reparte los puntos, si se atraen o se apartan— se infiere de un
          solo patrón, que es el problema de la única realización del módulo 6 del capítulo 1.</p>
      </div>

      <h3>Adónde va el capítulo</h3>

      <p>Primero la intensidad (módulo 2) y las tres maneras en que puede comportarse un patrón
        (módulo 3). Después, el modelo contra el que se compara, la aleatoriedad espacial completa o CSR
        (módulo 4), y las herramientas para comparar: cuadrantes (módulos 5 y 6), distancias (módulo 7)
        y las funciones K y g (módulos 8 y 9). Los módulos 10 y 11 enseñan a corregir el borde de la
        ventana y a saber cuánto mueve el azar cada curva, y los módulos 12 y 13 son de práctica.
        En ese recorrido hay que tomar <strong>cuatro decisiones</strong> que cambian el resultado y por
        eso se declaran junto con él:</p>
      <ol id="cuatro-decisiones">
        <li>la <strong>ventana</strong>: dónde se miró (este módulo);</li>
        <li>la <strong>referencia</strong>: contra qué se compara (módulo 4, y otra vez en el 11);</li>
        <li>la <strong>escala</strong>: el tamaño de la celda, cuánto se suaviza y qué distancias se
          miran (módulos 6, 9 y 11);</li>
        <li>la <strong>corrección del borde</strong> (módulo 10).</li>
      </ol>

      <p>El objeto que representa un patrón puntual en R es un <code>ppp</code>, y tiene dos partes que
        conviene no separar nunca: las coordenadas y la <strong>ventana de
        observación</strong>. <span data-afirma="c4-m1-03">La ventana es la región donde se buscó <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 144"></cite></span>. No es el marco del
        dibujo ni un adorno del mapa: es la afirmación de que en ese recinto, y solo en
        ese, se habría visto un punto de haberlo.</p>

      <p>El archivo trae {firma(ent(m1['sedes_total']))} sedes educativas de Bogotá georreferenciadas
        —las mismas del capítulo 1, ahora usadas como lo que son—. <span data-afirma="c4-m1-04">Las publica la Secretaría de
        Educación del Distrito en Datos Abiertos Bogotá, con licencia CC BY-SA 4.0 <cite class="cita" data-ref="datosbogota-colegios"></cite></span>. La pregunta que abre el
        capítulo no es sobre ellas sino sobre el recinto: ¿dónde se buscó? Hay dos
        respuestas defendibles, y las dos están dibujadas abajo: <span data-afirma="c4-m1-05">el perímetro urbano del plan de ordenamiento <cite class="cita" data-ref="datosbogota-perimetro"></cite></span>
        y el Distrito Capital completo, que aquí se arma uniendo sus localidades <cite class="cita" data-ref="datosbogota-localidad"></cite>.</p>

{mapa_html('cap4-urbano', 'Las sedes dentro del perímetro urbano')}
{mapa_html('cap4-dc', 'Las mismas sedes en el Distrito Capital completo')}

      <p>El perímetro urbano encierra {firma(n(m1['urbana']['area_km2'], 5), ' km²')} y deja
        {firma(ent(m1['urbana']['n']))} sedes dentro; el Distrito Capital,
        {firma(n(m1['dc']['area_km2'], 5), ' km²')} y {firma(ent(m1['dc']['n']))}.</p>

      <p><strong>Ninguna de las dos es {ent(m1['sedes_total'])}</strong>, y conviene entender
        por qué antes de seguir: elegir una ventana no es solo elegir un denominador, es
        elegir también <em>qué sedes cuentan</em>. Cada recinto se queda con las que caen
        dentro y descarta el resto —{firma(ent(m1['urbana']['fuera']))} quedan fuera del
        perímetro urbano y {firma(ent(m1['dc']['fuera']))} del Distrito Capital—, así que la
        n cambia con la ventana igual que cambia el área. Los tres números son correctos y
        son tres cosas distintas: las georreferenciadas, las del D.C. y las urbanas.</p>

      <p>Esos dos pares de números no cambian igual. Al pasar de una ventana a
        otra el numerador sube un {n(m1['aumento_n_pct'], 5)} %, porque el suelo rural del
        D.C. casi no tiene colegios; el denominador se multiplica por
        {n(m1['cociente_area'], 5)}.</p>

      <div class="key-insight">
        <p style="margin:0;">La misma ciudad, el mismo dato y dos intensidades que se llevan
        un factor de {firma(n(m1['factor_lambda'], 5))}:
        {firma(n(m1['urbana']['lambda_km2'], 5), ' sedes/km²')} contra
        {firma(n(m1['dc']['lambda_km2'], 5))}. Ninguna de las dos es un error. Lo que sería
        un error es publicar una sin decir cuál es la ventana, porque entonces la cifra no
        es ni verdadera ni falsa: está incompleta.</p>
      </div>

      <p>Y ese descarte tiene una propiedad que conviene tener presente: lo hace
        <code>ppp()</code> por su cuenta, con un aviso fácil de pasar por alto. <span data-afirma="c4-m1-06">Los cálculos ignoran esas
        sedes sin fallar, y solo <code>plot()</code> las sigue dibujando <cite class="cita" data-ref="baddeley2021spatstatgeom"></cite></span> —{ent(m1['plot_rechazados'])}
        sobre el perímetro urbano, con otro aviso—, así que el dibujo no delata que el recuento ya
        es otro. <strong>Cambia n sin que nada falle.</strong> Ahí empieza a decidirse el
        resultado, y es la primera de las cuatro decisiones: la ventana.</p>

      <div class="definition" id="entorno-cap4">
        <h3>Lo que este capítulo añade al entorno</h3>
        <p>El entorno es el del capítulo 1: el recuadro «Prepara tu entorno» de su
          <a href="capitulo-1-datos-espaciales.html#modulo-8">módulo 8</a> instala R, Python y los paquetes
          que usan sus bloques. Los de este capítulo cargan además @@LISTA_R@@ en R, y los de sus ejercicios, en
          Python, @@LISTA_PY@@ para dibujar. <code>spatstat</code> se instala así:</p>
        <pre><code class="language-r arranque"># Windows y macOS:
@@ORDEN_R@@,
  type = "binary")

# Linux:
@@ORDEN_R@@)</code></pre>
        <p>Y en Python:</p>
        <pre><code class="language-bash arranque">@@ORDEN_PIP@@</code></pre>
      </div>

      <p>Los bloques de R de este capítulo usan <code>spatstat</code>, un paquete para patrones
        puntuales, y su objeto <code>ppp</code>. La función <code>ppp()</code> no recibe un polígono de
        <code>sf</code> sino una ventana propia: <code>st_union()</code> junta las partes del polígono en una sola geometría y
        <code>as.owin()</code> la convierte. Las coordenadas están en metros (EPSG:{PROC_EX['epsg']},
        un sistema proyectado), así que las áreas salen en metros cuadrados y la intensidad en
        sedes por metro cuadrado: multiplicar por un millón la pasa a sedes por km².</p>

{nota_datos('sedes', 'urbana', 'dc')}{tabs('El objeto ppp y sus dos ventanas',
      '''library(sf); library(spatstat)

cole  &lt;- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
v_urb &lt;- st_read("entrega/datos/cap4_ventana_urbana.gpkg", quiet = TRUE)
v_dc  &lt;- st_read("entrega/datos/cap4_ventana_dc.gpkg",     quiet = TRUE)

xy &lt;- st_coordinates(cole)
p_urb &lt;- ppp(xy[, 1], xy[, 2], window = as.owin(st_union(v_urb)))
p_dc  &lt;- ppp(xy[, 1], xy[, 2], window = as.owin(st_union(v_dc)))
# OJO al aviso: `ppp()` DESCARTA los puntos de fuera y sigue.

c(n_urb = npoints(p_urb), n_dc = npoints(p_dc))
#&gt; n_urb  n_dc
#&gt;  2107  2208

# La intensidad, en sedes por km2 (las coordenadas van en metros)
round(c(urbana = intensity(p_urb), dc = intensity(p_dc)) * 1e6, 4)
#&gt; urbana     dc
#&gt; 5.6932 1.3520''',
      '''import geopandas as gpd, numpy as np

cole  = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
v_urb = gpd.read_file("entrega/datos/cap4_ventana_urbana.gpkg").union_all()
v_dc  = gpd.read_file("entrega/datos/cap4_ventana_dc.gpkg").union_all()

xy = np.c_[cole.geometry.x, cole.geometry.y]
# Python no tiene spatstat: aqui la "ventana" es el poligono, y
# pertenecer al patron es caer dentro de el.
dentro_urb = gpd.GeoSeries(cole.geometry).covered_by(v_urb).to_numpy()
dentro_dc  = gpd.GeoSeries(cole.geometry).covered_by(v_dc).to_numpy()

print([int(dentro_urb.sum()), int(dentro_dc.sum())])
#&gt; [2107, 2208]

print([round(float(dentro_urb.sum() / (v_urb.area / 1e6)), 4),
       round(float(dentro_dc.sum()  / (v_dc.area  / 1e6)), 4)])
#&gt; [5.6932, 1.352]''')}

      <p>Una última cosa sobre esa ventana urbana, porque va a costar tiempo de cómputo en el módulo
        10: no es un polígono cualquiera. Son {firma(ent(m1['urbana']['piezas']))} piezas
        disjuntas con {firma(ent(m1['urbana']['agujeros']))} agujeros y
        {firma(ent(m1['urbana']['vertices']))} vértices, y un perímetro de
        {firma(n(m1['urbana']['perimetro_km'], 5), ' km')} para
        {n(m1['urbana']['area_km2'], 5)} km² de superficie. Buena parte del tiempo de cómputo de
        este capítulo sale de esos vértices (módulo 10).</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 2 · La intensidad λ
# =====================================================================
# Lo que oye quien no ve los gráficos (M9): qué dibujan, con qué ejes y qué da
# la lectura. Las cifras salen del JSON, como las de la prosa. `_PAT` son los
# patrones como los rotulan los botones de los simuladores.
_PAT = {"cells": "Células", "swedishpines": "Pinos suecos", "japanesepines": "Pinos japoneses",
        "redwood": "Secuoyas", "bogota": "Sedes de Bogotá"}



def _botones(claves, partida):
    """«Células, Pinos japoneses, Secuoyas (el de partida) o Sedes de Bogotá»."""
    return enumera((_PAT[k] + (" (el de partida)" if k == partida else "") for k in claves), "o")


_q, _qh = m2["urbana"], m2["urbana_hist"]
_ARIA_CUADRANTES = (
    f"Gráfico combinado sobre la rejilla de {_q['nx']} × {_q['ny']} que cubre la ventana urbana de "
    f"Bogotá. Las barras verdes cuentan cuántas de sus {_q['celdas']} celdas vivas tienen cada número de "
    f"sedes, agrupado en {len(_qh['conteo'])} tramos de {ent(_qh['bordes'][0])} a "
    f"{ent(_qh['bordes'][-1])}, y cada rótulo del eje es un tramo; la línea oscura a rayas es el reparto que daría un Poisson "
    "homogéneo sobre esas mismas celdas, cada una con la esperanza de su área recortada; la gris "
    "punteada, el de una sola Poisson de media común, como si todas midieran igual. El eje vertical, en "
    "celdas, empieza en cero, y no hay mandos. La lectura "
    "da la rejilla, las celdas vivas, el índice de dispersión y lo que valdría bajo Poisson con celdas "
    "recortadas, el χ², la celda más poblada y cuántas celdas esperan menos de 5 sedes.")

# La cola derecha del reparto, que es lo que la prosa manda mirar desde
# que la línea del simulador es la de λ constante celda a celda (auditoría
# R2, V02). El precálculo ya comprueba que esas celdas superan todas la
# esperanza de la celda más grande; aquí se comprueba lo mismo con las
# cifras que la frase pone una junto a otra.
_cola = m2['urbana_hist']['cola']
if not (_cola['minimo'] > m2['urbana']['esperanza_max'] and _cola['maximo'] == m2['urbana']['maximo']):
    sys.exit(f"PARADO: el módulo 2 dice que las {_cola['celdas']} celdas de la cola superan lo que "
             f"esperaría la celda más grande y llegan hasta la más poblada; el precálculo dice {_cola}")
MOD2 = cabecera(
    2, "La intensidad λ", "Intensity",
    "Estimar la intensidad por conteo, y ver que un único número solo describe el "
    "patrón si λ es constante — cosa que casi nunca es."
) + f"""      <p><span data-afirma="c4-m2-01">La intensidad dice cuántos puntos cabe esperar por unidad de área, y puede cambiar de un
        sitio a otro, así que se define lugar por lugar <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 162"></cite> <cite class="cita" data-ref="cressie1993statistics" data-loc="p. 623"></cite></span>. Se llama N(A) al número de puntos que el
        proceso pone en una región A de área |A|, y se toma un trozo pequeño du, de área |du|,
        alrededor de un lugar u. La <strong>intensidad en u</strong> es</p>

      <div class="formula">
        $$\\lambda(u) = \\lim_{{|du| \\to 0}} \\frac{{\\mathbb{{E}}[N(du)]}}{{|du|}}$$
      </div>

      <p><span data-afirma="c4-m2-02">Sumada sobre una región da lo que se espera contar en ella,
        \\(\\mathbb{{E}}[N(A)] = \\int_A \\lambda(u)\\,du\\) <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 162"></cite></span>. Si la intensidad es la misma en todas
        partes, \\(\\lambda(u) = \\lambda\\), la integral vale \\(\\lambda|A|\\), <span data-afirma="c4-m2-03">y por eso la división de
        n entre el área |W| de la ventana W —los puntos observados por unidad de área— estima λ: su
        esperanza es λ <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 160"></cite></span>.
        Sobre el perímetro urbano da
        {firma(n(m2['lambda_urbana_km2'], 5), ' sedes/km²')}, que es la cifra que el módulo 1
        ya publicó.</p>

      <div class="definition" id="estacionariedad">
        <h3>Estacionariedad e isotropía</h3>
        <p><span data-afirma="c4-m2-04">Un proceso es <strong>estacionario</strong> si trasladarlo no cambia su distribución: las
          configuraciones de puntos que pueden aparecer en una región A, y con qué probabilidad, son las
          mismas que en A desplazada a cualquier otro sitio. Es <strong>isotrópico</strong> si tampoco
          cambia al girarlo <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 146–147"></cite> <cite class="cita" data-ref="cressie1993statistics" data-loc="p. 628"></cite></span>. Es la misma idea que el módulo 6 del capítulo 1 aplicó a un campo, pero
          aquí se pide más. Allí bastaba con que la media fuera la misma en todo el espacio y que la
          covarianza dependiera solo de la separación; aquí es todo el comportamiento del proceso el que
          no puede depender de dónde se mire (ni, con isotropía, de hacia dónde).</p>
        <p style="margin-bottom:0;"><span data-afirma="c4-m2-05">De la estacionariedad se sigue que λ es constante: una región y su
          desplazada esperan el mismo número de puntos <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 146–147"></cite></span>. Lo contrario no se sigue. Un plano cuya mitad
          izquierda sea un Poisson homogéneo y la derecha un proceso agrupado de la misma intensidad
          tiene λ constante en todas partes y no es estacionario, porque la manera de agruparse cambia
          de un lado al otro. <span data-afirma="c4-m2-06">El Poisson homogéneo del módulo 4 es estacionario e isotrópico <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 147"></cite></span>.</p>
      </div>

      <p>Esa misma intensidad se puede escribir en otras unidades:
        {n(m2['lambda_urbana_ha'], 5)} por hectárea, o {n(m2['lambda_urbana_m2'], 10)} por
        metro cuadrado. No son tres resultados: es uno solo medido con tres varas distintas, y
        conviene reconocerlo en las tres porque el código devuelve λ en la unidad del CRS,
        sin avisar de cuál es. El CRS de este capítulo mide en metros, así que lo que aparece en
        pantalla es la tercera —la que parece un cero—; el <code>* 1e6</code> del bloque del
        módulo 1 es justamente el paso a kilómetros cuadrados.</p>

      <div class="formula">
        $$\\begin{{aligned}}
          \\hat{{\\lambda}} &amp;= \\frac{{n}}{{|W|}} = \\frac{{{ent_mate(m1['urbana']['n'])}}}{{{n(m1['urbana']['area_km2'], 2)}\\ \\text{{km}}^2}} \\\\[4pt]
          &amp;= {n(m2['lambda_urbana_km2'], 4)}\\ \\text{{sedes/km}}^2
        \\end{{aligned}}$$
      </div>

      <p>Ese número describe el patrón <strong>solo si λ es constante</strong>; es decir,
        solo si la ventana está igual de poblada en todas partes. Una primera pista no
        necesita teoría: se parte la ventana en cuadrantes, se cuentan los puntos que caen en
        cada uno y se mira si los conteos se parecen entre sí, contando con que una celda que el
        borde recorta espera menos. Si el patrón fuera el más simple —λ constante y puntos que
        caen sin influirse unos a otros, el Poisson homogéneo que el módulo 4 presenta—, las
        celdas de igual área se parecerían salvo por el azar del propio conteo.</p>

      <p>Con una rejilla de {m2['urbana']['nx']}×{m2['urbana']['ny']} sobre el perímetro
        urbano quedan {firma(ent(m2['urbana']['celdas']))} celdas con algo de área dentro de
        la ventana —las que de aquí en adelante se llaman <em>celdas vivas</em>—, y el
        reparto no se parece a nada uniforme: salen {n(m2['urbana']['media'], 5)} sedes por
        celda de promedio, la celda más poblada tiene
        {firma(ent(m2['urbana']['maximo']))} y hay {firma(ent(m2['urbana']['vacios']))} con
        cero.</p>

      <p>El paso siguiente es el <span data-afirma="c4-m2-07"><strong>índice de
        dispersión</strong>: la varianza de los conteos dividida por su media <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 200–201"></cite></span>. Aquí vale
        {firma(n(m2['urbana']['dispersion'], 5))}, y la frase que suele venir detrás —«bajo
        Poisson valdría 1»— <strong>aquí sería falsa</strong>. Vale la pena ver por qué,
        porque el motivo reaparece en el resto del capítulo.</p>

      <p>Ese 1 sale de que en una distribución de Poisson la media y la varianza valen lo
        mismo, y solo se sostiene si todas las celdas son comparables entre sí: si en todas se
        espera el mismo número de puntos. Se llama <strong>esperanza de una celda</strong> a
        los puntos que caerían dentro de ella si λ fuera constante —la intensidad multiplicada
        por el área de la celda—. Sobre una rejilla dibujada en el aire, todas las celdas miden
        igual y todas tienen la misma esperanza. Sobre Bogotá no: el perímetro urbano es un
        contorno irregular que recorta las celdas del borde y deja a unas con apenas una
        esquina dentro de la ventana y a otras enteras. Sus esperanzas van de
        {n(m2['urbana']['esperanza_min'], 2)} a {n(m2['urbana']['esperanza_max'], 1)} sedes.
        Con celdas tan desiguales, un Poisson <em>homogéneo</em> no daría 1: daría
        {firma(n(m2['urbana']['dispersion_nula'], 5))}.</p>

      <p>Las esperanzas desiguales se ven. En el mapa de abajo, cada cuadrado de la rejilla está recortado
        contra el perímetro urbano, y solo se rellena el trozo que queda dentro: las celdas del centro están
        enteras y las del borde son astillas. La cifra de cada celda es la que diga el primer mando —las sedes
        observadas, las esperadas λ|A<sub>j</sub>| <span data-afirma="c4-m2-08">o el residuo de Pearson (O − E)/√E <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 166"></cite></span>, que es cuánto se aparta
        la celda en desviaciones típicas de Poisson—; el deslizador recorre las celdas y la marca con un borde
        grueso, y también se puede pulsar sobre el mapa. La cifra se escribe solo donde cabe dentro del trozo;
        la de las astillas se lee debajo, al marcarlas.</p>

{sim('cap4-rejilla', 'La rejilla 10×10 sobre Bogotá',
     'Elige qué cifra lleva cada celda y recorre las celdas con el deslizador. En «residuo», el signo dice si hay más sedes (+) o menos (−) de las esperadas.',
     300, aria=_ARIA_REJILLA)}

      <p>La celda más llena tiene {ent(m2['urbana']['maximo'])} sedes, cuando la esperanza más alta de
        cualquier celda es {n(m2['urbana']['esperanza_max'], 1)}; y la que menos espera,
        {n(m2['urbana']['esperanza_min'], 2)} sedes, es una esquina de cuadrado que apenas entra en la
        ventana. Sobre esta misma figura se calcula el χ² de más abajo: es la suma de los residuos al
        cuadrado.</p>

      <div class="key-insight">
        <p style="margin:0;">Buena parte del exceso sobre 1 no lo pone el patrón: lo pone la
        rejilla. Si las celdas tienen esperanzas E<sub>j</sub>, lo que un Poisson homogéneo da
        de media sobre esa misma rejilla es, <em>aproximadamente</em>,
        <strong>1 + S²(E)/Ē</strong>: uno, más la varianza
        de esas esperanzas dividida por su media. Cuando todas las celdas miden lo mismo esa
        varianza es cero y se recupera el 1 de Poisson; aquí no lo es, y la referencia sube
        hasta {n(m2['urbana']['dispersion_nula'], 2)}. Así que el
        {n(m2['urbana']['dispersion'], 2)} observado no se compara con 1, sino con ese
        {n(m2['urbana']['dispersion_nula'], 2)}, y lo único que el patrón tiene que explicar es
        lo que sobra por encima.</p>
      </div>

      <div class="derivacion">
        <button type="button" class="derivacion-boton" aria-expanded="false" aria-controls="der-dispersion-rejilla">
          <i class="fas fa-square-root-variable" aria-hidden="true"></i>
          <span class="derivacion-texto">Ver de dónde sale \\(1 + S^2(E)/\\bar{{E}}\\)</span>
          <i class="fas fa-chevron-down" aria-hidden="true"></i>
        </button>
        <div class="derivacion-panel" id="der-dispersion-rejilla" hidden>
          <ol class="derivacion-pasos">
            <li>
              <p>De un Poisson homogéneo se usan dos cosas. La primera es la primera propiedad del
                módulo 4: el conteo de una celda es Poisson de media \\(E_j = \\lambda|A_j|\\) —y
                en una Poisson la varianza vale lo mismo que la media—. La segunda es una
                consecuencia de las dos propiedades de ese módulo, que allí se demuestra:
                los conteos de celdas disjuntas son independientes. Nada más entra en el
                desarrollo.</p>
              $$O_j \\sim \\text{{Poisson}}(E_j), \\qquad \\sigma_j^2 = E_j$$
            </li>
            <li>
              <p>Aquí está el trabajo, y todavía no usa el proceso: vale para variables
                independientes cualesquiera, con medias \\(\\mu_j\\) y varianzas
                \\(\\sigma_j^2\\) <em>sin pedir que sean iguales</em>. Basta desarrollar la suma
                de cuadrados y quedarse con las esperanzas.</p>
              $$\\begin{{aligned}}
                \\mathbb{{E}}\\Bigl[\\sum_j (O_j - \\bar{{O}})^2\\Bigr]
                  &= \\sum_j \\mathbb{{E}}[O_j^2] - m\\,\\mathbb{{E}}[\\bar{{O}}^2] \\\\
                  &= \\sum_j (\\sigma_j^2 + \\mu_j^2)
                     - m\\Bigl(\\tfrac{{1}}{{m^2}}\\sum_j \\sigma_j^2 + \\bar{{\\mu}}^2\\Bigr)
              \\end{{aligned}}$$
              <p>Agrupando los dos sumandos que quedan repetidos:</p>
              $$= \\tfrac{{m-1}}{{m}}\\sum_j \\sigma_j^2 \;+\; (m-1)\\,S^2(\\mu)$$
              <p>y al dividir por \\(m-1\\) —el divisor de <code>var()</code>, que es justo el
                que deja esto limpio— queda una frase entera:</p>
              $$\\mathbb{{E}}[s^2] = \\overline{{\\sigma^2}} + S^2(\\mu)$$
              <p>la varianza que se espera medir es la varianza media <em>dentro</em> de las
                celdas, más la varianza <em>entre</em> lo que cada una espera.</p>
            </li>
            <li>
              <p>Ahora sí entra Poisson, y los dos términos se vuelven concretos. Con
                \\(\\sigma_j^2 = E_j\\) el primero es la media de las esperanzas; el segundo no
                tiene nada de aleatorio, porque las esperanzas tampoco lo son: las fija la
                rejilla al recortarse contra la ventana, antes de que caiga ningún punto.</p>
              $$\\mathbb{{E}}[s^2] = \\bar{{E}} + S^2(E), \\qquad \\mathbb{{E}}[\\bar{{O}}] = \\bar{{E}}$$
            </li>
            <li>
              <p>El índice divide lo uno por lo otro:</p>
              $$\\frac{{\\mathbb{{E}}[s^2]}}{{\\mathbb{{E}}[\\bar{{O}}]}}
                = \\frac{{\\bar{{E}} + S^2(E)}}{{\\bar{{E}}}}
                = 1 + \\frac{{S^2(E)}}{{\\bar{{E}}}}$$
              <p>Ese 1 no es una constante tabulada: es el trozo de varianza que pone el azar del
                conteo, que en una Poisson vale exactamente la media y por eso se cancela contra
                el denominador. Todo lo que sobra lo pone la rejilla.</p>
            </li>
          </ol>
          <p class="derivacion-resultado">Dos lecturas y una advertencia. La primera: si todas
            las celdas esperan lo mismo, \\(S^2(E) = 0\\) y vuelve el 1 de Poisson —la fórmula
            no sustituye a la regla conocida, la contiene—. La segunda: como cada punto cae en
            alguna celda viva, las esperanzas suman \\(n\\), y por tanto \\(\\bar{{E}}\\) es la
            media de los conteos, los {n(m2['urbana']['media'], 5)} de arriba; el primer sumando
            del reparto estaba a la vista desde el principio. Y la advertencia es la palabra
            «de media»: lo que esta cuenta iguala es el cociente de las dos esperanzas, mientras
            que el índice es un cociente de dos cantidades aleatorias, cuya media no es
            exactamente eso. Si además se condiciona a \\(n\\) —que es lo que hace el test de
            cuadrantes, porque estima \\(\\lambda\\) del propio patrón, y es también la razón de
            que sus grados de libertad sean \\(m-1\\) y no \\(m\\)—, los conteos dejan de ser
            Poisson independientes y pasan a ser multinomiales: ahí la media exacta del índice es
            \\(1 + (1 - 1/n)\\,S^2(E)/\\bar{{E}}\\). La diferencia entre las dos versiones,
            \\(S^2(E)/(n\\bar{{E}})\\), se encoge a medida que crece \\(n\\) y aquí no mueve
            ninguna conclusión; pero por eso la referencia se da por aproximada y no por
            exacta.</p>
        </div>
      </div>

      <p>El estadístico χ² del test de cuadrantes <strong>no</strong> arrastra ese problema,
        y por eso es el que se publica: en vez de comparar los conteos entre sí, <span data-afirma="c4-m2-09">compara cada
        conteo con la esperanza de su propia celda, λ|A<sub>j</sub>|, donde |A<sub>j</sub>| es
        el área de esa celda <em>ya recortada</em> contra la ventana <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 165"></cite></span>. Vale
        {firma(n(m2['urbana']['chi2'], 2))} con {ent(m2['urbana']['gl'])} grados de libertad y
        un p-valor de {sci(m2['urbana']['p_valor'])}: el test
        <strong>rechaza</strong>, y con un margen enorme. Ese p-valor, como todos los que este
        capítulo saca de <code>quadrat.test()</code>, <span data-afirma="c4-m2-10">es a <strong>dos colas</strong>, que es la
        opción por defecto <cite class="cita" data-ref="baddeley2022spatstatexplore"></cite></span>: cuenta como raros tanto unos conteos demasiado desiguales como unos
        demasiado parejos. Qué es exactamente lo que queda
        rechazado —y por qué no basta con decir «λ no es constante»— lo precisa el módulo 5.</p>

      <p>Antes de dar por bueno ese rechazo hay una advertencia, que el módulo 6 desarrolla. El χ²
        da por supuesto que ninguna celda tiene una esperanza minúscula —<span data-afirma="c4-m2-11">la regla tradicional pide más de 5 puntos esperados en cada una <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 165"></cite></span>—, y aquí
        {firma(ent(m2['urbana']['celdas_esperanza_baja']))} de las
        {ent(m2['urbana']['celdas'])} celdas vivas tienen esperanza menor que 5, otra vez
        porque la ventana las recorta. Esa regla no es una frontera exacta, como mide el módulo
        6; aquí el estadístico es enorme y la conclusión no cambia, pero conviene saber sobre qué
        se apoya.</p>

      <p>El simulador de abajo usa esa misma rejilla y pone una junto a otra las dos cosas
        que se acaban de comparar: en barras, cuántas celdas tienen cada conteo; en línea,
        cuántas lo tendrían bajo un Poisson homogéneo, contando con que cada celda espera
        según su área recortada. Donde más se separan es a la derecha, con
        {firma(ent(_cola['celdas']))} celdas de {ent(_cola['minimo'])} a
        {ent(_cola['maximo'])} sedes, cuando la esperanza más alta de todas las celdas es de
        {n(m2['urbana']['esperanza_max'], 1)}. La línea gris punteada es la
        referencia que el recuadro descartó: una sola Poisson de media común, como si todas
        las celdas midieran igual. La diferencia entre las dos líneas la pone entera el
        recorte de las celdas, no el patrón.</p>

{sim('cap4-cuadrantes', 'Contar en cuadrantes',
     'La rejilla es fija —la que declara la lectura—: la barra es el reparto observado de sedes por celda; la línea oscura a rayas, el que daría un Poisson homogéneo —λ constante y puntos independientes— sobre estas mismas celdas recortadas, y la gris punteada, el de una sola Poisson de media común, como si midieran igual.', 300, mandos=False,
     aria=_ARIA_CUADRANTES)}

      <p>Lo que muestra ese simulador no es que Bogotá tenga «mucha» o «poca» intensidad, sino que
        <strong>sus conteos no son los de un Poisson homogéneo</strong>. Puede ser que λ
        cambie de un sitio a otro —una λ así se llama <strong>inhomogénea</strong>, y en una
        ciudad es el caso normal, no la excepción— o que las sedes se agrupen aunque λ no
        cambie. Qué falla, λ o la independencia, los conteos no lo dicen, y el módulo 5
        explica por qué. En los dos casos un solo número deja de bastar y hay que describir el
        patrón con funciones: de eso se ocupan los módulos 7 a 9, y antes hace falta saber
        contra qué compararlas.</p>

{nota_datos('sedes', 'urbana')}{tabs('Contar en cuadrantes y contrastar',
      R_URB + '''
qc &lt;- quadratcount(p_urb, nx = 10, ny = 10)
te &lt;- quadrat.test(p_urb, nx = 10, ny = 10)
# Avisa de que algunas esperanzas son pequenas: la ventana recorta celdas.

round(c(chi2 = unname(te$statistic), gl = unname(te$parameter["df"])), 2)
#&gt;   chi2     gl
#&gt; 456.12  64.00

# El indice de dispersion. Con celdas iguales, bajo Poisson valdria 1;
# aqui las celdas estan recortadas y la referencia es 15.23, no 1.
round(var(as.vector(qc)) / mean(as.vector(qc)), 4)
#&gt; [1] 25.9097''',
      PY_URB + '''from shapely.geometry import box

''' + PY_CELDA + '''
x0, y0, x1, y1 = v_urb.bounds
ix, iy = celda(XU[:, 0], x0, x1, 10), celda(XU[:, 1], y0, y1, 10)
obs = np.zeros((10, 10), int); np.add.at(obs, (ix, iy), 1)

# La esperanza de cada celda es su area RECORTADA contra la ventana
bx, by = np.linspace(x0, x1, 11), np.linspace(y0, y1, 11)
area = np.array([[v_urb.intersection(box(bx[i], by[j], bx[i+1], by[j+1])).area
                  for j in range(10)] for i in range(10)])
esp = area / v_urb.area * obs.sum()
vivas = esp &gt; 0
chi2 = float(((obs[vivas] - esp[vivas]) ** 2 / esp[vivas]).sum())

print([round(chi2, 2), int(vivas.sum()) - 1])
#&gt; [456.12, 64]
print(round(obs[vivas].var(ddof=1) / obs[vivas].mean(), 4))
#&gt; 25.9097''')}

      <p>El comentario sobre el binado del bloque de Python importa. Para
        reproducir el χ² hay que reproducir antes el <strong>binado</strong>: la regla que
        decide a qué celda va un punto que cae justo sobre una línea de la rejilla. El de
        <code>quadratcount</code> es el de <code>cut()</code> —cada celda abierta por la
        izquierda y cerrada por la derecha, salvo la más baja, que se cierra por los dos
        lados—. Con otro convenio salen conteos <em>casi</em> iguales, que es la forma más cara
        de estar mal: el resultado parece correcto y no lo es. El módulo 5 vuelve sobre esto, y
        allí el convenio decide la demostración entera.</p>

""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 3 · Los tres regímenes
# =====================================================================
_ARIA_REGIMENES = (
    "Gráfico de barras con la distancia de cada punto a su vecino más próximo, medida en veces la distancia "
    "media que daría el azar, en tramos de 0.25 entre 0 y 3, el mismo eje para todos los patrones; el eje "
    "vertical, de 0 a 60, es el porcentaje de puntos de cada tramo. Una línea oscura a rayas da el porcentaje "
    "que daría CSR sin contar el borde. Los botones eligen el patrón: "
    f"{_botones(['cells', 'swedishpines', 'japanesepines', 'redwood', 'bogota'], 'cells')}. La leyenda dice "
    "con palabras el régimen y la lectura da n, la distancia media observada y la del azar, R, el régimen y "
    "cuántos puntos quedan fuera del eje.")
MOD3 = cabecera(
    3, "Los tres regímenes", "The three regimes",
    "Reconocer a ojo y con una cifra los tres comportamientos básicos —aleatorio, "
    "regular y agregado— sobre los patrones canónicos de la literatura."
) + f"""      <p>Antes de medir hace falta saber qué se está buscando. <span data-afirma="c4-m3-01">Un patrón puntual puede
        comportarse de tres maneras —<strong>regular</strong>, <strong>aleatorio</strong> y
        <strong>agregado</strong>— <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 199"></cite></span>, y esas tres palabras son las que el resto del capítulo va
        a usar para todo. Los tres conjuntos de abajo vienen con spatstat y se usan
        mucho para enseñarlas: <span data-afirma="c4-m3-02">su documentación llama a las células un ejemplo
        clásico de patrón ordenado, a las secuoyas un ejemplo clásico de agregado, y a los pinos
        japoneses, un ejemplo habitual del manual de Diggle <cite class="cita" data-ref="baddeley2017spatstatdata"></cite></span>. La diferencia se ve antes de leer
        cifra alguna.</p>

{mapa_html('cap4-cells', 'Regular: células biológicas')}
{mapa_html('cap4-japanesepines', 'Régimen aleatorio (compatibles con CSR): pinos japoneses')}
{mapa_html('cap4-redwood', 'Agregado: plántulas de secuoya')}

      <p>En el primero los puntos guardan distancia entre sí, como si cada uno apartara a los
        demás: quedan más separados de lo que el azar daría, y eso es un patrón
        <strong>regular</strong>. En el tercero aparecen grumos, como si unos puntos atrajeran a
        otros: ése es el <strong>agregado</strong>. El del medio no hace ni una cosa ni la otra: es el ejemplo
        del régimen <strong>aleatorio</strong>, en el que cada punto se coloca sin mirar dónde están los demás.
        De un patrón observado solo se puede decir que es <em>compatible</em> con eso, y el módulo 11 lo
        contrasta.
        Los «como si» importan: la figura enseña la forma del patrón, no el mecanismo que la
        produjo.</p>

      <p><span data-afirma="c4-m3-03">La cifra que los ordena es el índice de Clark-Evans: la distancia media al vecino
        más próximo, dividida por la que daría el azar. Bajo aleatoriedad esa distancia
        esperada vale 1/(2√λ) <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 258"></cite></span>, <span data-afirma="c4-m3-04">así que el cociente queda cerca de 1; por debajo hay agregación y por
        encima, regularidad <cite class="cita" data-ref="clark1954distance" data-loc="p. 447"></cite></span>.</p>

      <div class="formula">
        $$\\begin{{gathered}}
          R = \\frac{{\\bar{{d}}_{{\\min}}}}{{1 / (2\\sqrt{{\\lambda}})}} \\\\[8pt]
          \\begin{{aligned}}
            R &amp;&lt; 1 &amp;&amp; \\text{{agregado}} \\\\
            R &amp;\\approx 1 &amp;&amp; \\text{{aleatorio}} \\\\
            R &amp;&gt; 1 &amp;&amp; \\text{{regular}}
          \\end{{aligned}}
        \\end{{gathered}}$$
      </div>

      <p>Las células, los pinos japoneses y las secuoyas ya salieron en el módulo 3 del
        capítulo 1, con este mismo índice, la deducción de la distancia que daría el azar y su
        prueba. Lo nuevo de este módulo son los pinos suecos y las sedes de Bogotá, en la tabla
        de abajo. Lo que el capítulo añade después empieza en el módulo siguiente: cuánto se
        mueve R de una realización a otra de un mismo proceso y, en los módulos 7 a 9, las
        funciones G, F, K y g, que dicen a qué distancia ocurre cada cosa en vez de resumirlo
        todo en un número.</p>

      <p>La tabla de abajo lleva un cuarto canónico que no está dibujado arriba, los
        <strong>pinos suecos</strong>. Son un segundo
        patrón regular, y el único de los cuatro cuya ventana <em>no</em> es el cuadrado unidad: su
        superficie es de {ent(m3['swedishpines']['area'])} unidades cuadradas y no de 1
        —<span data-afirma="c4-m3-05">sus coordenadas vienen en decímetros <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 160"></cite></span>, así que son
        {ent(m3['swedishpines']['area_m2'])} m²—, y por
        eso sus distancias se leen en otra escala —{n(m3['swedishpines']['nn_media'], 3)} frente a las
        centésimas de los demás— sin que su R deje de ser comparable. Ahí se ve de un vistazo
        que R es un cociente entre dos distancias y por tanto <strong>no tiene unidades</strong>,
        mientras que la d̄ sí las tiene. Los pinos suecos vuelven en los ejercicios 6, 9 y 11 del módulo 12.</p>

      <table class="tabla-datos">
        <caption>Los cuatro canónicos y las sedes de Bogotá, con su distancia media al vecino
          más próximo, la que daría el azar y el cociente entre las dos.</caption>
        <thead><tr><th scope="col">Patrón</th><th scope="col">n</th>
          <th scope="col">d̄ observada</th><th scope="col">d̄ bajo azar</th>
          <th scope="col">R</th><th scope="col">Régimen</th></tr></thead>
        <tbody>
{fila('Células', ent(m3['cells']['n']), n(m3['cells']['nn_media'], 5),
      n(m3['cells']['nn_esperada'], 5), firma(n(m3['cells']['clark_evans'], 5)), 'regular')}{fila('Pinos suecos', ent(m3['swedishpines']['n']), n(m3['swedishpines']['nn_media'], 3),
      n(m3['swedishpines']['nn_esperada'], 3), firma(n(m3['swedishpines']['clark_evans'], 5)), 'regular')}{fila('Pinos japoneses', ent(m3['japanesepines']['n']), n(m3['japanesepines']['nn_media'], 5),
      n(m3['japanesepines']['nn_esperada'], 5), firma(n(m3['japanesepines']['clark_evans'], 5)), 'aleatorio')}{fila('Secuoyas', ent(m3['redwood']['n']), n(m3['redwood']['nn_media'], 5),
      n(m3['redwood']['nn_esperada'], 5), firma(n(m3['redwood']['clark_evans'], 5)), 'agregado')}{fila('Sedes de Bogotá', ent(m3['bogota']['n']), n(m3['bogota']['nn_media'], 2),
      n(m3['bogota']['nn_esperada'], 2), firma(n(m3['bogota']['clark_evans'], 5)), 'R &lt; 1: ' + m3['bogota']['regimen'])}        </tbody>
      </table>

      <p>La última fila es la que importa para el resto del capítulo: las sedes educativas
        de Bogotá tienen R = {firma(n(m3['bogota']['clark_evans'], 5))}, por debajo de 1, que
        es la dirección de la agregación. Es una sola R de una sola realización: falta saber
        cuánto se mueve el azar (módulo 4) y si λ es la misma en toda la ciudad, y ninguna de
        las dos cosas la contesta esta cifra. A qué escala se aparta el patrón, y cuánto, son
        los módulos 7 a 9.</p>

      <p>Cinco distancias medias no dejan ver de qué están hechas. El simulador de abajo pone la
        distribución entera de cada patrón en un mismo eje: cada distancia al vecino, dividida por la media
        que daría el azar con la n y la ventana de ese patrón, de modo que 1 significa «lo que daría el
        azar» en los cinco. Las barras son el porcentaje de puntos en cada tramo, y la línea oscura a
        rayas, lo que daría CSR si no existiera el borde. La leyenda dice con palabras el régimen que lleva
        cada patrón en la tabla.</p>

{sim('cap4-regimenes', 'Los tres regímenes, patrón por patrón',
     'Elige el patrón: las barras son el porcentaje de puntos cuya vecina está a cada distancia, contada en veces la que daría el azar; la línea oscura a rayas, la de CSR sin borde.', 300,
     aria=_ARIA_REGIMENES)}

      <p>En las células no hay ningún punto por debajo de la distancia del azar: las
        barras arrancan tarde y se concentran a la derecha de 1. En las secuoyas pasa lo contrario, más de la
        mitad de las plántulas tienen su vecina a menos de {n(FIG['regimenes']['bordes'][2], 2)} veces la
        distancia del azar. Los pinos japoneses siguen la línea de CSR más o menos de cerca. Las sedes de
        Bogotá tienen muchas en los primeros tramos y una cola larga: {ent(FIG['regimenes']['bogota']['fuera'])}
        de ellas tienen su vecina a más de {n(FIG['regimenes']['bordes'][-1], 0)} veces la distancia del azar y
        no caben en el eje; la mayor, a {n(FIG['regimenes']['bogota']['u_max'], 1)} veces. Lo que ninguno de
        los cinco puede enseñar, porque cada uno es una sola realización, es cuánto se mueve un patrón que NO
        cambia de naturaleza. Eso lo mide el módulo siguiente, y es el problema central del capítulo.</p>

      <p>Los pinos japoneses, el ejemplo del régimen aleatorio, no dan una R de 1 exacto. Podría
        ser que el patrón no sea del todo aleatorio, o podría ser que el azar, sin más, no
        entregue nunca un 1 clavado. Con una sola realización de cada proceso no hay manera
        de saber cuál de las dos. El módulo siguiente simula dos mil y lo zanja.</p>

{nota_datos('regimenes')}{tabs('El índice de Clark-Evans sobre los tres canónicos dibujados',
      '''library(spatstat)

data(cells); data(japanesepines); data(redwood)

round(sapply(list(cells = cells, japanesepines = japanesepines, redwood = redwood),
             function(p) clarkevans(p)[["naive"]]), 4)
#&gt;         cells japanesepines       redwood
#&gt;        1.6717        1.0640        0.6187''',
      PY_REG + '''from scipy.spatial import cKDTree

def clark_evans(x, y, area):
    d, _ = cKDTree(np.c_[x, y]).query(np.c_[x, y], k=2)
    return float(d[:, 1].mean() / (0.5 / np.sqrt(len(x) / area)))

for nm in ("cells", "japanesepines", "redwood"):
    d = reg[reg.patron == nm]
    print(nm, round(clark_evans(d.x.values, d.y.values, 1.0), 4))
#&gt; cells 1.6717
#&gt; japanesepines 1.064
#&gt; redwood 0.6187''')}

      <p>Las dos pestañas calculan lo mismo por caminos distintos —spatstat en R, un árbol k-d
        en Python— y llegan a la misma cifra hasta el cuarto decimal. Eso es lo que hace
        creíble una R, no que la imprima un paquete con buen nombre. La que se
        pide es <code>clarkevans(p)[["naive"]]</code>, la versión <em>sin corregir</em>: el
        módulo siguiente enseña que esa R no está centrada en 1, y el 10
        va a decir por qué.</p>

""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 4 · CSR
# =====================================================================
_ARIA_POISSON = (
    "Gráfico con dos vistas, una por botón, sobre las "
    f"{ent(m4['n_realizaciones'])} realizaciones de CSR con λ|W| = {ent(m4['lambda'])}, y el eje vertical, "
    "en realizaciones, desde cero. En «(1) el número de puntos», la de partida, las barras verdes cuentan "
    f"en cuántas salen k puntos, de {ent(m4['hist_k'][0])} a {ent(m4['hist_k'][-1])}, y la línea oscura "
    "a rayas es la Poisson teórica; en «(2) cuánto se mueve R», un histograma morado del índice R de "
    "Clark-Evans de cada una, con una raya continua en R = 1 y otra a trazos en la R de los pinos japoneses. La lectura da, en la primera, la media, la varianza y el recorrido del "
    "conteo; en la segunda, la media de R, su recorrido, su intervalo central del 95 % y cuántas "
    "realizaciones darían «agregado» leyendo R < 1.")
MOD4 = cabecera(
    4, "CSR", "Complete Spatial Randomness",
    "Separar las DOS propiedades que definen la aleatoriedad completa, y medir "
    "cuánto se mueve un patrón aleatorio sin dejar de serlo."
) + f"""      <p>«Aleatorio» no es una impresión visual: es un modelo, y tiene nombre. El proceso
        de Poisson homogéneo —<em>Complete Spatial Randomness</em>, CSR— <span data-afirma="c4-m4-01">es la referencia
        contra la que se compara un patrón <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 132"></cite></span>, y se define por <strong>dos</strong>
        cosas. La segunda se recuerda siempre; la primera se olvida siempre. Con este modelo se toma
        la segunda de las cuatro decisiones: la referencia contra la que se compara.</p>

      <div class="key-insight">
        <p style="margin:0;"><span data-afirma="c4-m4-02"><strong>(1)</strong> El <em>número</em> de puntos en cualquier
        región A sigue una Poisson de media λ|A|. <strong>(2)</strong> <em>Dado</em> ese
        número, las posiciones son uniformes e independientes <cite class="cita" data-ref="cressie1993statistics" data-loc="p. 634"></cite> <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 136"></cite></span>. La primera propiedad dice que
        dos realizaciones del mismo proceso <strong>no tienen por qué tener el mismo n</strong>.
        Quien solo recuerda la segunda espera patrones que siempre tengan el mismo número de
        puntos, y se sorprende de lo que ve.</p>
      </div>

      <p>Antes de contarlo conviene verlo. El mando de abajo pasa por
        {ent(len(FIG['csr']['realizaciones']))} realizaciones de un mismo proceso de Poisson homogéneo, con
        λ = {ent(FIG['csr']['lambda'])} en el cuadrado unidad: cada punto negro es un punto del patrón y el
        marco es la ventana. El último botón pone al lado, en azul, las células del módulo 3, un patrón
        regular, que no es CSR.</p>

{sim('cap4-csr', 'El azar puro, dibujado',
     'Elige una realización y compárala con las demás y con las células: la lectura da cuántos puntos salieron y su R.',
     300, aria=_ARIA_CSR)}

      <p>El azar puro tiene grumos y huecos: hay parejas casi encimadas y zonas sin ningún punto, y nada
        de eso es un mecanismo, es lo que hace una colocación que no mira a las demás. El número de puntos
        también cambia de un dibujo a otro, entre {ent(min(z['n'] for z in FIG['csr']['realizaciones']))} y
        {ent(max(z['n'] for z in FIG['csr']['realizaciones']))} en estas seis, con el mismo λ. Las células, en
        cambio, no dejan parejas pegadas ni claros grandes: su R es {n(m3['cells']['clark_evans'], 5)}.</p>

      <p>Ahora se comprueba con muchas más. {firma(ent(m4['n_realizaciones']))} realizaciones de CSR con
        λ = {ent(m4['lambda'])} en el cuadrado unidad dan una media de
        {firma(n(m4['conteo_media'], 3))} puntos y una varianza de
        {firma(n(m4['conteo_var'], 3))}. Que las dos valgan aproximadamente lo mismo, y que
        ese algo sea λ|W| —la intensidad por el área de la ventana, que es lo que abrevian
        esas dos barras verticales—, es la <strong>firma de Poisson</strong>. Otras dos distribuciones
        de conteos se apartan de ella hacia lados opuestos: la binomial tiene siempre la varianza
        <em>por debajo</em> de la media, y <span data-afirma="c4-m4-03">la binomial
        negativa —que resulta de una Poisson cuya media es a su vez aleatoria, con distribución gamma—,
        <em>por encima</em> <cite class="cita" data-ref="cressie1993statistics" data-loc="p. 432"></cite></span>. El recorrido va de
        {ent(m4['conteo_min'])} a {ent(m4['conteo_max'])} puntos.</p>

      <div class="derivacion">
        <button type="button" class="derivacion-boton" aria-expanded="false" aria-controls="der-binomial-poisson">
          <i class="fas fa-square-root-variable" aria-hidden="true"></i>
          <span class="derivacion-texto">Ver por qué un Poisson tiene la varianza igual a la media</span>
          <i class="fas fa-chevron-down" aria-hidden="true"></i>
        </button>
        <div class="derivacion-panel" id="der-binomial-poisson" hidden>
          <ol class="derivacion-pasos">
            <li>
              <p>Se ponen n puntos, uniformes e independientes, en una ventana W. Una región A de dentro
                recibe cada punto con probabilidad p = |A|/|W|, así que N(A) es binomial: su media es np y
                su varianza np(1 − p), menor que la media.</p>
            </li>
            <li>
              <p>Ahora se agranda la ventana y se ponen más puntos de modo que n/|W| = λ no cambie. La
                probabilidad p = λ|A|/n se hace pequeña y la media np = λ|A| se queda quieta.</p>
              $$\\begin{{aligned}} &P(N(A) = k) \\\\
                &= \\binom{{n}}{{k}} p^k (1-p)^{{n-k}} \\\\
                &= \\frac{{n(n-1)\\cdots(n-k+1)}}{{n^k}} \\\\
                &\\quad\\times \\frac{{(\\lambda|A|)^k}}{{k!}}\\,
                \\Bigl(1 - \\frac{{\\lambda|A|}}{{n}}\\Bigr)^{{n-k}} \\end{{aligned}}$$
            </li>
            <li>
              <p>Al crecer n, el primer cociente tiende a 1 y el último factor a
                \\(e^{{-\\lambda|A|}}\\). Queda la distribución de Poisson de media λ|A|.</p>
              $$P(N(A) = k) \\to \\frac{{(\\lambda|A|)^k}}{{k!}}\\,e^{{-\\lambda|A|}}$$
            </li>
          </ol>
          <p class="derivacion-resultado">La varianza binomial np(1 − p) tiende a np = λ|A|: la varianza se iguala a la media porque el factor 1 − p, que es el que la hacía menor, tiende a 1.</p>
        </div>
      </div>

      <div class="derivacion">
        <button type="button" class="derivacion-boton" aria-expanded="false" aria-controls="der-independencia">
          <i class="fas fa-square-root-variable" aria-hidden="true"></i>
          <span class="derivacion-texto">Ver por qué dos regiones disjuntas son independientes</span>
          <i class="fas fa-chevron-down" aria-hidden="true"></i>
        </button>
        <div class="derivacion-panel" id="der-independencia" hidden>
          <ol class="derivacion-pasos">
            <li>
              <p>Se toman dos regiones disjuntas A y B y se llama C a su unión. Por la primera propiedad,
                N(C) es Poisson de media λ|C|. Por la segunda, dado que N(C) = a + b, cada punto cae en A
                con probabilidad p = |A|/|C| y en B con 1 − p = |B|/|C|, sin que importe dónde cayeron los
                demás.</p>
            </li>
            <li>
              <p>La probabilidad de ver <em>a</em> puntos en A y <em>b</em> en B es la de ver <em>a</em> + <em>b</em> en C por la de que se
                repartan así:</p>
              $$\\begin{{aligned}} P(&N(A)=a,\\, N(B)=b) \\\\
                &= e^{{-\\lambda|C|}}\\frac{{(\\lambda|C|)^{{a+b}}}}{{(a+b)!}} \\\\
                &\\quad\\times \\frac{{(a+b)!}}{{a!\\,b!}}\\Bigl(\\frac{{|A|}}{{|C|}}\\Bigr)^a\\Bigl(\\frac{{|B|}}{{|C|}}\\Bigr)^b \\end{{aligned}}$$
            </li>
            <li>
              <p>Los factores |C| se cancelan y, como |C| = |A| + |B|, la exponencial se parte en dos:</p>
              $$= \\Bigl[e^{{-\\lambda|A|}}\\frac{{(\\lambda|A|)^a}}{{a!}}\\Bigr]
                \\Bigl[e^{{-\\lambda|B|}}\\frac{{(\\lambda|B|)^b}}{{b!}}\\Bigr]$$
            </li>
          </ol>
          <p class="derivacion-resultado">La probabilidad conjunta es el producto de dos Poisson: los conteos de dos regiones disjuntas son independientes. No es una tercera propiedad de CSR, se deduce de las dos.</p>
        </div>
      </div>

      <p>La segunda mitad del módulo es la que engancha con el 11. Sobre esas mismas
        realizaciones —todas de azar puro, todas CSR por construcción— el índice de
        Clark-Evans recorre de {firma(n(m4['R_csr']['min'], 5))} a
        {firma(n(m4['R_csr']['max'], 5))}, con media
        {n(m4['R_csr']['media'], 5)} y un intervalo central del 95 % entre
        {n(m4['R_csr']['q025'], 5)} y {n(m4['R_csr']['q975'], 5)}.</p>

      <p>Esa media no es 1 y debería serlo. El módulo 3 enseñó que bajo
        aleatoriedad R queda cerca de 1, y aquí dos mil realizaciones de aleatoriedad pura la dejan en
        {firma(n(m4['R_csr']['media'], 5))}. No es azar: es <strong>sesgo del
        estimador</strong>. <span data-afirma="c4-m4-04">R usa la distancia observada al vecino más próximo, y a un punto
        pegado al borde su vecino de verdad puede caer fuera de la ventana, donde nadie
        miró; entonces la distancia que se mide es más larga que la real y R sube <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 258–259"></cite> <cite class="cita" data-ref="cressie1993statistics" data-loc="p. 607"></cite></span>. El mismo
        mecanismo que el módulo 10 va a medir sobre K, visto aquí primero. Por eso los pinos
        japoneses del módulo 3, los del régimen aleatorio, dan
        {n(m3['japanesepines']['clark_evans'], 5)}: casi exactamente el centro de esta nube,
        y no el 1 del libro. Corregido el borde con la fórmula de Donnelly, esa misma R baja a
        {n(m3['japanesepines']['clark_evans_donnelly'], 5)}. Esa fórmula está escrita para una ventana
        rectangular: sobre el perímetro urbano de Bogotá, que no lo es, <code>clarkevans()</code> no la devuelve, así
        que no está disponible aquí.</p>

      <p>La consecuencia es seria. Si el criterio fuera «R menor que 1
        significa agregación», {firma(ent(m4['R_csr']['bajo_1']))} de las
        {ent(m4['R_csr']['n'])} realizaciones de azar puro darían veredicto de agregado. Una
        R sola, sin saber cuánto se mueve el azar, no dice nada.</p>

{sim('cap4-poisson', 'Las dos propiedades de CSR',
     'Conmuta entre las dos propiedades: la primera enseña el reparto de conteos contra la Poisson teórica y la segunda, cuánto se mueve la R del azar. En la segunda, la raya continua marca R = 1 y la raya a trazos, la R de los pinos japoneses, que tienen la misma n y la misma ventana.', 300,
     aria=_ARIA_POISSON)}

      <p>Ese temblor es la razón de ser de las envolventes de simulación, que llegan en el
        módulo 11. Reaparece con cada una de las funciones que vienen
        ahora: ninguna se lee sola.</p>

{tabs('Las dos propiedades, simuladas',
      '''library(spatstat)
set.seed(4026)
conteos &lt;- replicate(2000, npoints(rpoispp(65, win = owin())))

# Propiedad (1): media y varianza valen las dos lambda|W|
round(c(media = mean(conteos), varianza = var(conteos)), 3)
#&gt;    media varianza
#&gt;   64.979   67.673''',
      '''import numpy as np

rng = np.random.default_rng(4026)
conteos = rng.poisson(65, size=2000)

print([round(float(conteos.mean()), 3), round(float(conteos.var(ddof=1)), 3)])
#&gt; [64.829, 67.47]

# OJO: R y Python NO comparten generador de numeros aleatorios, asi que
# las cifras simuladas difieren aunque la semilla sea la misma. Lo que
# coincide es la PROPIEDAD: media y varianza rondan las dos lambda|W|.''')}

      <p>El aviso del bloque de Python es el que importa, y vale para todo el capítulo: R y
        Python <strong>no comparten generador de números aleatorios</strong>, así que la misma
        semilla no da las mismas simulaciones. Lo que se reproduce no es la cifra, es la
        <em>propiedad</em> —media y varianza rondando las dos λ|W|—, y por eso el capítulo
        publica las cifras de R y comprueba las propiedades en Python. Con eso ya está dicho
        contra qué se compara un patrón; lo que falta es con qué medirlo, y la herramienta más
        antigua es también la que peor ve.</p>

""" + CIERRE_FUENTES


# ---------------------------------------------------------------------
# LOS BLOQUES DE CÓDIGO SE ARMAN ANTES DE LA PROSA, y no dentro del
# f-string de cada módulo. Motivo técnico y no de estilo: hasta Python
# 3.12 una expresión de f-string no puede llevar barras invertidas ni
# comillas triples, y los bloques de este capítulo llevan las dos —un
# `sprintf("...\n")` en R, una cadena de documentación en Python—. Con el
# `tabs(...)` dentro del f-string, el archivo no compila; con el bloque
# ya armado en una variable, el problema no existe. El intérprete del
# proyecto es 3.10 (ver versiones_py.json).
# ---------------------------------------------------------------------
TABS_M5 = nota_datos('regimenes') + tabs(
    'Dos patrones con el mismo χ²',
    '''library(spatstat)
data(redwood)
set.seed(4027)
w  &lt;- redwood$window
bx &lt;- seq(w$xrange[1], w$xrange[2], length.out = 6)
by &lt;- seq(w$yrange[1], w$yrange[2], length.out = 6)
# `cut()` es el binado de quadratcount: (a, b], el mas bajo cerrado.
ix &lt;- cut(redwood$x, bx, include.lowest = TRUE)
iy &lt;- cut(redwood$y, by, include.lowest = TRUE)

xs &lt;- ys &lt;- numeric(0)
for (i in 1:5) for (j in 1:5) {
  k &lt;- sum(as.integer(ix) == i &amp; as.integer(iy) == j)
  if (k == 0) next
  xs &lt;- c(xs, runif(k, bx[i], bx[i + 1]))
  ys &lt;- c(ys, runif(k, by[j], by[j + 1]))
}
reb &lt;- ppp(xs, ys, window = w)

round(c(original   = unname(quadrat.test(redwood, nx = 5, ny = 5)$statistic),
        rebarajado = unname(quadrat.test(reb,     nx = 5, ny = 5)$statistic)), 6)
#&gt;   original rebarajado
#&gt;    64.6129    64.6129

round(c(nn_original = mean(nndist(redwood)), nn_rebarajado = mean(nndist(reb))), 4)
#&gt;   nn_original nn_rebarajado
#&gt;        0.0393        0.0575''',
    PY_REG + PY_CELDA + '''
d = reg[reg.patron == "redwood"]
xr, yr = (0.0, 1.0), (-1.0, 0.0)   # la ventana de redwood
ix5, iy5 = celda(d.x.values, *xr, 5), celda(d.y.values, *yr, 5)
c1 = np.zeros((5, 5), int); np.add.at(c1, (ix5, iy5), 1)

rng = np.random.default_rng(4027)
b5x, b5y = np.linspace(*xr, 6), np.linspace(*yr, 6)
xs, ys = [], []
for i in range(5):
    for j in range(5):
        k = int(c1[i, j])
        if k:
            xs += list(rng.uniform(b5x[i], b5x[i+1], k))
            ys += list(rng.uniform(b5y[j], b5y[j+1], k))
xs, ys = np.array(xs), np.array(ys)

c2 = np.zeros((5, 5), int)
np.add.at(c2, (celda(xs, *xr, 5), celda(ys, *yr, 5)), 1)
print(np.array_equal(c1, c2))
#&gt; True

chi = lambda c: float((((c - c.mean()) ** 2) / c.mean()).sum())
print([round(chi(c1), 4), round(chi(c2), 4)])
#&gt; [64.6129, 64.6129]''')

TABS_M6 = nota_datos('regimenes') + tabs(
    'El mismo patrón, cuatro rejillas',
    '''library(spatstat)
data(redwood)

for (k in c(2, 5, 10, 20)) {
  t &lt;- quadrat.test(redwood, nx = k, ny = k)
  cat(sprintf("nx=%2d  chi2=%8.2f  p=%.5f\\n", k, t$statistic, t$p.value))
}
#&gt; nx= 2  chi2=    6.52  p=0.17806
#&gt; nx= 5  chi2=   64.61  p=0.00003
#&gt; nx=10  chi2=  202.52  p=0.00000
#&gt; nx=20  chi2=  505.74  p=0.00045''',
    PY_REG + PY_CELDA + '''
d = reg[reg.patron == "redwood"]
xr, yr = (0.0, 1.0), (-1.0, 0.0)   # la ventana de redwood
chi = lambda c: float((((c - c.mean()) ** 2) / c.mean()).sum())

for k in (2, 5, 10, 20):
    cc = np.zeros((k, k), int)
    np.add.at(cc, (celda(d.x.values, *xr, k), celda(d.y.values, *yr, k)), 1)
    print(k, round(chi(cc), 2))
#&gt; 2 6.52
#&gt; 5 64.61
#&gt; 10 202.52
#&gt; 20 505.74''')

TABS_M7 = nota_datos('sedes', 'urbana', 'regimenes') + tabs(
    'G, F, J y el átomo de los duplicados',
    R_URB + '''data(redwood)

g &lt;- Gest(p_urb, correction = c("km", "none"))   # `none` da la columna `raw`

round(c(G_empirica_en_0 = g$raw[1], G_km_en_0 = g$km[1]), 6)
#&gt; G_empirica_en_0       G_km_en_0
#&gt;        0.037494        0.000000

# Y ese 0,037494 son exactamente las sedes con un vecino a distancia cero
sum(nndist(p_urb) == 0)
#&gt; [1] 79

# J A MANO SOBRE LAS SECUOYAS, sin Jest(): llama a Fest() por dentro.
# Los sitios van por ppp() SIN check = FALSE, y no es un detalle: que tire
# los que caen fuera de la ventana es justo lo que se quiere.
w  &lt;- Window(redwood)
s  &lt;- expand.grid(x = seq(w$xrange[1], w$xrange[2], length.out = 400),
                  y = seq(w$yrange[1], w$yrange[2], length.out = 400))
s  &lt;- ppp(s$x, s$y, window = w)
dF &lt;- nncross(s, redwood, what = "dist"); bF &lt;- bdist.points(s)
dG &lt;- nndist(redwood);                    bG &lt;- bdist.points(redwood)

# Muestra reducida en los DOS lados: solo cuenta lo que esta a mas de r del borde
J &lt;- function(r) (1 - mean(dG[bG &gt; r] &lt;= r)) / (1 - mean(dF[bF &gt; r] &lt;= r))
round(sapply(c(0.02, 0.05, 0.08), J), 4)
#&gt; [1] 1.0457 0.1708 0.1147''',
    PY_URB + PY_REG.replace("import numpy as np, pandas as pd", "import pandas as pd") + '''from scipy.spatial import cKDTree

dd, _ = cKDTree(XU).query(XU, k=2)
nn = dd[:, 1]

print([int((nn == 0).sum()), round(float((nn == 0).mean()), 6)])
#&gt; [79, 0.037494]

# La G empirica es la funcion de distribucion de esas distancias, y su
# salto en r = 0 es la fraccion de puntos coincidentes. No hay nada que
# corregir: hay algo que declarar.

# J A MANO SOBRE LAS SECUOYAS, con la muestra reducida en los dos lados.
# La ventana de redwood es [0, 1] x [-1, 0]: la distancia al borde de un
# rectangulo es la menor de las cuatro.
P = reg[reg.patron == "redwood"][["x", "y"]].to_numpy()
gx, gy = np.meshgrid(np.linspace(0, 1, 400), np.linspace(-1, 0, 400))
S = np.c_[gx.ravel(), gy.ravel()]
borde = lambda Q: np.minimum.reduce([Q[:, 0], 1 - Q[:, 0], Q[:, 1] + 1, -Q[:, 1]])
dF, bF = cKDTree(P).query(S, k=1)[0], borde(S)
dG, bG = cKDTree(P).query(P, k=2)[0][:, 1], borde(P)

J = lambda r: (1 - (dG[bG &gt; r] &lt;= r).mean()) / (1 - (dF[bF &gt; r] &lt;= r).mean())
print([round(float(J(r)), 4) for r in (0.02, 0.05, 0.08)])
#&gt; [1.0457, 0.1708, 0.1147]''')

TABS_M8 = nota_datos('sedes', 'urbana', 'regimenes') + tabs(
    'K, L y el desvío máximo',
    R_URB + '''
# LA TABLA DE LAS PIEZAS, HECHA CODIGO, a r = 1 km: las parejas
# ORDENADAS de sedes a esa distancia o menos, el peso de traslacion de
# cada una y el factor |W| / (n (n - 1)). Con una ventana poligonal,
# edge.Trans() mide el solape sobre una imagen de la ventana y no sobre
# el poligono exacto; es la misma aproximacion que usa Kest() por dentro.
cp &lt;- closepairs(p_urb, 1000)
w  &lt;- edge.Trans(p_urb[cp$i], p_urb[cp$j], paired = TRUE)
n  &lt;- npoints(p_urb)
K1 &lt;- area(Window(p_urb)) / (n * (n - 1)) * sum(w)
k1 &lt;- Kest(p_urb, correction = "translate", r = seq(0, 1000, length.out = 513))

c(parejas = length(w), suma_pesos = round(sum(w)))
#&gt;    parejas suma_pesos
#&gt;      50368      54511

# En km2: la suma a mano, la de Kest() en 1 km y pi r^2
round(c(a_mano = K1, Kest = tail(k1$trans, 1), pi_r2 = pi * 1000^2) / 1e6, 4)
#&gt; a_mano   Kest  pi_r2
#&gt; 4.5464 4.5464 3.1416

k &lt;- Kest(p_urb, correction = "translate")
L &lt;- sqrt(k$trans / pi)
i &lt;- which.max(abs(L - k$r))

# OJO: esto sale sobre la rejilla nativa de spatstat (513 distancias). El
# capitulo publica sus curvas en una de 101, asi que el maximo cae en
# una r vecina y el valor difiere en la cuarta cifra.
round(c(r = k$r[i], L_menos_r = (L - k$r)[i]), 2)
#&gt;         r L_menos_r
#&gt;   5088.76    331.98''',
    PY_REG + PY_KTRAS + '''
dc_ = reg[reg.patron == "cells"]
r = np.linspace(0, 0.25, 101)
K = K_traslacion(dc_.x.values, dc_.y.values, 1.0, 1.0, r)
L = np.sqrt(K / np.pi)
print(round(float(np.max(np.abs(L - r))), 4))
#&gt; 0.0846''')


# =====================================================================
# MÓDULO 5 · El test de cuadrantes y su ceguera
# =====================================================================
MOD5 = cabecera(
    5, "El test de cuadrantes", "The quadrat test",
    "Usar el χ² de cuadrantes, y ver EXACTAMENTE qué es lo que no mira, con dos "
    "patrones que comparten su χ² hasta el último decimal."
) + f"""      <p>El test de cuadrantes es el más fácil de explicar: <span data-afirma="c4-m5-01">se parte la
        ventana en celdas, se cuenta cuántos puntos caen en cada una y se compara ese reparto
        con el que daría el azar. El estadístico es el χ² de siempre <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 165"></cite></span>.</p>

      <p>Conviene decir contra qué se contrasta, porque casi todo el mundo lo dice mal. <span data-afirma="c4-m5-02">La
        hipótesis nula <strong>no</strong> es «λ es constante»: es el <strong>proceso de
        Poisson homogéneo</strong> del módulo 4, con sus <em>dos</em> propiedades —el número de
        puntos de cada región es Poisson de media λ|A|, con la misma λ en todas partes, y dado
        ese número las posiciones son uniformes e independientes—; en corto, λ constante
        <em>y</em> puntos que no se influyen. Un rechazo dice que algo de ese paquete falla, y
        <strong>no dice cuál de las dos cosas</strong> <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 165; p. 167; pp. 135–136"></cite></span>: un patrón con λ perfectamente constante
        cuyos puntos se agrupen rechaza igual. El módulo 6 se apoya en esto.</p>

      <div class="formula">
        $$\\begin{{aligned}}
          \\chi^2 &amp;= \\sum_{{j=1}}^{{m}} \\frac{{(O_j - E_j)^2}}{{E_j}} \\\\[4pt]
          E_j &amp;= \\lambda\\,|A_j|
        \\end{{aligned}}$$
      </div>

      <p>En esa suma, <em>O<sub>j</sub></em> es lo <strong>observado</strong> —los puntos
        que de verdad cayeron en la celda <em>j</em>—, <em>E<sub>j</sub></em> es lo
        <strong>esperado</strong> si la nula fuera cierta —la esperanza de esa celda, la del
        módulo 2: la intensidad por su área ya recortada— y <em>m</em> es cuántas celdas vivas
        hay. El estadístico es, literalmente, cuánto se aparta lo que hay de lo que tocaría,
        celda por celda.</p>

      <p>Funciona, y para el patrón de Bogotá rechaza con un margen enorme. Pero tiene una
        ceguera concreta, y la mejor manera de verla no es describirla: es construir dos
        patrones que el test <strong>no pueda distinguir</strong>, y comprobar que son
        distintos.</p>

      <p>Se toma <code>redwood</code> —las plántulas de secuoya del módulo 3, el patrón
        agregado— y se rehace conservando exactamente cuántas caen en cada celda de una
        rejilla {m5['nx']}×{m5['nx']} pero repartiéndolas <em>al azar dentro de la suya</em>.
        Los conteos por celda son los mismos, uno a uno. Luego el χ² es el mismo.</p>

{mapa_html('cap4-ceguera-original', 'El patrón original, con sus grumos')}
{mapa_html('cap4-ceguera-rebarajado', 'El mismo reparto por celda, sin grumos')}

      <div class="key-insight">
        <p style="margin:0;">Los dos dan χ² = {firma(n(m5['original']['chi2'], 6))} con
        {ent(m5['original']['gl'])} grados de libertad. No parecido: <strong>el mismo
        número</strong>, y por construcción, no por casualidad. Y sin embargo la distancia
        media al vecino más próximo pasa de {firma(n(m5['nn_original'], 5))} a
        {firma(n(m5['nn_rebarajado'], 5))} —se multiplica por
        {n(m5['nn_cociente'], 5)}— y el índice de Clark-Evans, de
        {n(m5['ce_original'], 5)} a {n(m5['ce_rebarajado'], 5)}.</p>
      </div>

      <p>Lo que el χ² no mira es <strong>dónde cae cada punto dentro de su celda</strong>:
        fijados los conteos, le da igual cómo se colocan dentro. La estructura de escala menor
        que la celda solo le llega por lo que hace con los conteos: unos grumos pequeños los
        vuelven más desiguales y el χ² los detecta, aunque quepan muchos en una celda; una
        regularidad suave a esa escala apenas los mueve, y esa sí se le escapa. Lo que no
        altera los conteos, como esta rebaraja, no lo ve. Por eso pasar el test de cuadrantes
        no certifica aleatoriedad; certifica que los <em>conteos</em> son compatibles con
        ella, que es bastante menos.</p>

{TABS_M5}
      <p>La rebaraja del código es la demostración entera: se conservan los conteos por celda y
        se tira todo lo demás.
        Que el χ² salga idéntico <strong>hasta el último decimal</strong> no es una coincidencia
        afortunada, es una consecuencia aritmética de que el estadístico solo lea esos conteos.
        Y deja una pregunta incómoda para el módulo siguiente: si el tamaño de la celda decide
        lo que el test puede ver, <strong>¿quién elige el tamaño?</strong> Y si al cambiarlo
        cambia el veredicto, ¿de quién es el veredicto?</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 6 · El tamaño del cuadrante
# =====================================================================
_nx_baja = m6['redwood_nx_esperanza_baja']
_n_tam = len(m6['nxs'])
# Por qué empeora el p de la rejilla más fina (auditoría R2, V05): las
# parejas que comparten celda y el p de Monte Carlo, del precálculo, que
# ya comprueba que ese p supera al asintótico y al de la rejilla de 10×10.
_rf = m6['redwood_fina']
# Por qué no rechaza la 2×2 de las secuoyas: le falta potencia, no vista.
# El precálculo comprueba que su índice pasa del doble y que no rechaza.
_rg = m6['redwood_gruesa']
if _rf['nx'] != m6['nxs'][-1] or m6['redwood']['nx'][-1] != _rf['nx']:
    sys.exit(f"PARADO: el módulo 6 lee la rejilla más fina como la de {_rf['nx']}×{_rf['nx']}, "
             f"y el barrido acaba en {m6['nxs'][-1]}")
# Bogotá rompe el supuesto a saltos: la ventana recorta las celdas, y la
# rejilla de 5×5 lo respeta después de que 3×3 y 4×4 lo rompieran. El
# párrafo que cierra el simulador lo cuenta con estas cuatro rejillas, así
# que si un precálculo nuevo lo deja de ser, el ensamblado para.
_bog = m6['bogota']
_kb = {nx: k for k, nx in enumerate(_bog['nx'])}
_bog_baja = {nx: _bog['celdas_esperanza_baja'][_kb[nx]] for nx in (3, 4, 5, 6)}
if not (_bog_baja[3] > 0 and _bog_baja[4] > 0 and _bog_baja[5] == 0 and _bog_baja[6] > 0):
    sys.exit(f"PARADO: el módulo 6 cuenta que Bogotá rompe el supuesto en 3×3 y 4×4, "
             f"lo respeta en 5×5 y lo vuelve a romper en 6×6, y el precálculo dice {_bog_baja}")
_nxs = m6["redwood"]["nx"]
_ARIA_BARRIDO = (
    "Gráfico de barras en escala logarítmica: el χ² del test de cuadrantes según el lado de la rejilla, "
    f"en {len(_nxs)} rejillas de {_nxs[0]} × {_nxs[0]} a {_nxs[-1]} × {_nxs[-1]} celdas, para el patrón "
    "que elijan los botones: Secuoyas (agregado), que es el de partida, Pinos japoneses (aleatorio) o "
    "Sedes de Bogotá. Bajo cada rejilla dice «sí» o «no» según rechace CSR al 5 %, con la barra en naranja si "
    "rechaza y en gris si no; la barra va pálida y con borde si alguna celda viva espera menos de 5 puntos. "
    "Dos líneas a trazos con marcas son los valores críticos superior e inferior del χ² con los grados de "
    "libertad de cada rejilla: rechaza la barra que queda por encima de la superior o por debajo de la "
    "inferior. La lectura da cuántas rechazan, qué rejillas respetan el supuesto y "
    "cuáles de ellas rechazan, y el χ² con la rejilla más gruesa y con la más fina.")
MOD6 = cabecera(
    6, "El tamaño del cuadrante", "Quadrat size",
    "Reconocer el MAUP del capítulo 3 dentro de un test de patrones puntuales: "
    "la misma pregunta, el mismo dato y un veredicto que depende de la celda."
) + f"""      <p>El módulo 5 dejó la pregunta abierta: si el χ² no ve lo que pasa dentro de cada
        celda, ¿qué tamaño se elige? No hay una respuesta técnica, y eso ya se vio en
        el capítulo 3 con otro nombre. Es la tercera de las cuatro decisiones: la escala, porque <span data-afirma="c4-m6-01">elegir el tamaño
        de la celda es elegir, sin decirlo, una escala espacial <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 167"></cite></span>. Es el <strong>efecto de escala</strong> del MAUP,
        ahora sobre un patrón puntual.</p>

      <p>Se repite el test sobre el mismo patrón con rejillas de 2×2 a 20×20 y se anota el χ² y su
        p-valor. Sobre las secuoyas (<code>redwood</code>), {firma(ent(m6['redwood_rechazos']))} de los
        {ent(_n_tam)} tamaños rechazan la hipótesis de Poisson homogéneo. El que no
        rechaza es el más grueso, y no porque el patrón sea distinto ni porque los grumos no
        se vean: con cuatro celdas el índice de dispersión ya vale
        {n(_rg['dispersion'], 2)}, más del doble del 1 que tocaría en un cuadrado, pero con
        {ent(_rg['gl'])} grados de libertad el azar da un χ² así de grande una vez de cada
        {ent(_rg['una_de_cada'])} (el p del bloque de abajo es el doble, porque
        <code>quadrat.test()</code> cuenta las dos colas). Con tan pocas celdas al test le
        falta potencia, no vista.</p>

      <p>Pero el simulador de abajo barre <strong>tres</strong> patrones, y conviene
        recorrerlos los tres antes de sacar la moraleja, porque solo uno se comporta así.
        Sobre los pinos japoneses —el ejemplo del régimen aleatorio— rechazan
        {firma(ent(m6['japanesepines_rechazos']))} de los {ent(_n_tam)} tamaños. Sobre las sedes
        de Bogotá rechazan los {ent(_n_tam)}, de la rejilla más gruesa a la más fina. En estos
        tres patrones el veredicto solo cambia donde al test le <strong>falta potencia</strong>,
        que es la rejilla de 2×2 de las secuoyas. Son tres patrones y no una ley: bajo CSR, cada
        rejilla rechaza por puro azar en torno a una vez de cada veinte.</p>

      <p>Y en el otro extremo aparece otro problema. El p-valor del test no es exacto: sale de
        aproximar el estadístico por una distribución χ², y la aproximación es buena cuando
        ninguna celda espera muy pocos puntos. <span data-afirma="c4-m6-02">La regla práctica que el módulo 2
        dejó anotada, la tradicional, pide más de 5 puntos esperados en cada celda <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 165"></cite></span>, y afinar la rejilla la incumple, porque
        reparte los mismos puntos entre más celdas. Sobre las secuoyas, a partir de la rejilla
        de {firma(ent(_nx_baja))}×{ent(_nx_baja)} —<code>nx</code> es el número de celdas por
        lado— aparecen celdas con esperanza menor que 5: de las {ent(_n_tam)} rejillas, solo las
        dos más gruesas la cumplen. Pero es una guía, no una frontera: protege sobre todo la
        <em>cifra</em> del p-valor, no necesariamente el veredicto. <span data-afirma="c4-m6-03">Calculado por Monte Carlo,
        que no usa la aproximación <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 166"></cite></span> —<code>quadrat.test(..., method = "MonteCarlo")</code>, con
        {ent(m6['redwood']['nsim_mc'])} simulaciones—, el p rechaza en
        {firma(ent(m6['redwood']['rechazos_mc']))} de las {ent(_n_tam)} rejillas de las
        secuoyas. No hay un tamaño «correcto» que la teoría entregue, porque <span data-afirma="c4-m6-04">la potencia del
        test depende del tamaño de las celdas y de la escala de lo que se busca <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 167"></cite></span>:
        hay una decisión del analista, que se declara junto con las esperanzas.</p>

{sim('cap4-barrido', 'El veredicto en función de la celda',
     'Cambia el tamaño de la rejilla sobre los tres patrones. Debajo de cada rejilla dice si rechaza al 5 %; las barras naranjas rechazan, las grises no, y las pálidas no cumplen la regla de las 5 esperadas. Las dos líneas a trazos son los valores críticos del test, que es a dos colas: se rechaza por encima de la superior o por debajo de la inferior. Mira en cuál de los tres cambia el veredicto, y en cuál una rejilla más fina vuelve a cumplir la regla.', 300,
     aria=_ARIA_BARRIDO)}

      <p>La rejilla del módulo 2 se puede mirar con cualquiera de esos tamaños. Las celdas y sus cifras salen
        del mismo cálculo que alimenta la tabla y el gráfico de arriba. Igual que allí, la cifra se escribe
        donde cabe dentro del trozo; la de las demás celdas se lee debajo, recorriéndolas con el deslizador.</p>

{sim('cap4-rejilla-nx', 'La rejilla sobre Bogotá, de 2×2 a 20×20',
     'Elige el lado de la rejilla y qué cifra mostrar; el deslizador recorre sus celdas vivas. Al cambiar de rejilla queda marcada la celda con más sedes.',
     300, aria=_ARIA_REJILLA_NX)}

      <p>El recorte pesa desde la rejilla más gruesa: en la de
        {ent(FIG['rejilla']['nxs'][0])}×{ent(FIG['rejilla']['nxs'][0])}, las esperanzas van de
        {n(min(FIG['rejilla']['por_nx'][0]['esp']), 0)} a {n(max(FIG['rejilla']['por_nx'][0]['esp']), 0)} sedes,
        aunque ninguna baja de 5. Al afinar, la rejilla deja en el borde celdas de las que
        casi nada entra en la ventana: con {ent(FIG['rejilla']['nxs'][-1])}×{ent(FIG['rejilla']['nxs'][-1])}
        hay {ent(m6['bogota']['celdas_esperanza_baja'][-1])} celdas vivas, de
        {ent(m6['bogota']['celdas'][-1])}, que esperan menos de 5 sedes. Es la misma geometría que rompe la
        regla del χ².</p>

      <p>Las sedes de Bogotá enseñan algo que las secuoyas no pueden enseñar. La ventana de
        las secuoyas es un cuadrado: todas sus celdas tienen la misma área, afinar la
        rejilla baja a la vez la esperanza de todas, y una vez incumplida la regla ya no se
        recupera. La ventana urbana no es un rectángulo, y recorta las celdas del borde. Bajo la
        nula, la esperanza de una celda es proporcional a su área <em>recortada</em>, y esa área
        depende de por dónde pasen las líneas de la rejilla, no solo de cuántas haya. Por eso
        la regla se incumple a saltos: la rejilla de 3×3 ya tiene celdas con esperanza menor
        que 5 ({ent(_bog_baja[3])} de {ent(_bog['celdas'][_kb[3]])}), la de 4×4 también
        ({ent(_bog_baja[4])} de {ent(_bog['celdas'][_kb[4]])}), la de 5×5 no tiene ninguna
        —su celda más pequeña espera {firma(n(_bog['esperanza_min'][_kb[5]], 2))} puntos— y la
        de 6×6 vuelve a romperlo ({ent(_bog_baja[6])} de {ent(_bog['celdas'][_kb[6]])}).
        «Afinar la incumple» es la tendencia, no una ley: con una ventana irregular,
        las esperanzas se comprueban rejilla por rejilla, mirando la esperanza mínima de cada
        una.</p>

      <p>La lectura del capítulo 3 vale palabra por palabra: la escala no es un detalle de
        implementación, es parte del resultado, y un test de cuadrantes sin su tamaño de
        celda en el pie está incompleto. Las funciones de resumen de los módulos 7 a 9
        quitan de en medio <em>esta</em> elección —no hay ninguna celda que partir—, pero no
        la elección: el módulo 9 traerá un ancho de banda y el 11, un intervalo de r y un
        estadístico. Lo que se gana no es librarse de decidir; es dejar de tener que trocear
        el espacio para poder mirar.</p>

{TABS_M6}
      <p>El bloque enseña cuatro de los {ent(_n_tam)} tamaños, y en esas cuatro líneas está
        la moraleja escrita en p-valores: {n(m6['redwood']['p_valor'][0], 5)} con la rejilla
        de 2×2, {n(m6['redwood']['p_valor'][3], 5)} con la de 5×5, un cero redondeado con la
        de 10×10 — y otra vez {firma(n(m6['redwood']['p_valor'][9], 5))} con la de 20×20. El
        p-valor <strong>deja de mejorar y empeora</strong>, y no es un artefacto. No es que el
        patrón se vuelva menos agregado cuando se mira más fino: con celdas iguales, el χ² solo
        cuenta cuántas parejas de plántulas comparten celda, y con celdas más pequeñas que los
        grumos quedan pocas —{firma(ent(_rf['parejas']))} en la rejilla de
        {_rf['nx']}×{_rf['nx']}, cuando el azar daría {n(_rf['parejas_azar'], 1)}—, así que le
        queda poca señal. Con {ent(m6['redwood']['celdas'][-1])} celdas y {ent(m5['n'])}
        plántulas, además, cada esperanza es minúscula y el χ² deja de seguir la distribución
        de la que sale su p-valor; pero ese error tira hacia el otro lado. Simulando la nula
        —<code>quadrat.test(..., method = "MonteCarlo")</code>, con
        {ent(_rf['nsim_mc'])} simulaciones—, el p de la rejilla de {_rf['nx']}×{_rf['nx']}
        sale {firma(n(_rf['p_mc'], 5))}, unas {n(_rf['veces_mc'], 0)} veces el de la tabla. La
        aproximación rota no explica que el p empeore: lo disimula.</p>

      <p>Con seis módulos hechos ya hay cuerda suficiente para caer en las trampas
        habituales de este material. Las @@N_TRAMPAS@@ de abajo se responden con lo visto hasta
        aquí; ninguna requiere lo que viene después.</p>

{quiz_html('cap4-trampas', 'Trampas de patrones puntuales',
           'Un bloque intermedio, no el examen: @@N_TRAMPAS@@ preguntas de los módulos @@M_TRAMPAS@@. Si fallas una, vuelve al módulo que la cubre.')}

      <p>Las @@N_OPCIONES@@ opciones traen su explicación, así que una fallada deja tanto como una
        acertada. Y con esto cierra la primera mitad del capítulo: hasta aquí se ha contado
        en cajas, y siempre ha habido que elegir la caja. Lo que viene deja de contar y
        empieza a medir distancias, que es lo que quita esa elección de en medio.</p>""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 7 · Las funciones G y F
# =====================================================================
# LO QUE ENTRÓ EL 2026-09-17, al contrastar el módulo con una explicación
# externa de G, F y J y verificar cada frase contra spatstat, contra los
# artículos originales y contra las curvas de este mismo JSON:
#   · la fórmula de las dos y su curva común bajo CSR, que el Taller 2
#     (T2c) ya daba por enseñada y el módulo no escribía;
#   · la tabla G/F, con el «otro» punto más cercano que la fuente omitía;
#   · de dónde salen los sitios de F, que el banco del Taller 2 pregunta, y
#     la F de Bogotá rehecha: contaba como hueco la caja entera;
#   · la J, con las dos advertencias verificadas que la fuente daba al
#     revés —«J = 1 significa CSR»— o no daba —que la estimada tiembla—.
# Y NO entra, a propósito, ningún patrón en que G y F apunten a regímenes
# distintos: construirlo es T2(c) del Taller 2, repartido el 21 de septiembre.
#
# LO QUE LA PROSA DE DESPUÉS DEL SIMULADOR AFIRMA DEL JSON (2026-09-23), al
# reescribirla porque se leía inconexa: que en los tres de libro cuentan
# todos los sitios de la rejilla y la G sin corregir vale 0 en r = 0; y que
# la G corregida de las sedes vale 0 ahí pero en el primer nodo ya cuenta
# las coincidentes y alguna más —la frase «no se pierden, pero van junto con
# las que tienen su vecina a unos pocos metros»—. Antes decía que el átomo
# «desaparece de la vista», y la verde sube a 0,0445 en los primeros 8 m.
_libro7 = [m7[c] for c in ('cells', 'japanesepines', 'redwood')]
_b7 = m7['bogota']
if not (all(d['f_sitios'] == d['f_rejilla'] and d['g_emp_en_cero'] == 0 for d in _libro7)
        and m7['duplicados']['g_km_en_cero'] == 0
        and _b7['g_obs'][1] > _b7['g_emp_en_cero'] and _b7['g_emp'][1] > _b7['g_emp_en_cero']):
    sys.exit("PARADO: el módulo 7 dice que en los tres de libro cuentan todos los sitios de F y "
             "la G sin corregir vale 0 en r = 0, y que la G corregida de las sedes vale 0 ahí y "
             "en el primer nodo ya supera la fracción de coincidentes; el JSON ya no lo sostiene")
_CUATRO = ["cells", "japanesepines", "redwood", "bogota"]
_ARIA_GF = (
    "Gráfico de línea contra la distancia r, en la unidad de cada ventana —metros en Bogotá—, con el eje "
    "vertical de probabilidad: la G corregida en verde, la F corregida en naranja, la curva que las dos "
    "tendrían bajo CSR en oscuro a rayas y la G sin corregir en morado punteado. Los botones eligen el "
    f"patrón: {_botones(_CUATRO, 'redwood')}. La lectura da n, la mediana de G, la de F y la de CSR, "
    "cuántos sitios de F caen dentro de la ventana, los puntos coincidentes y lo que vale la G sin "
    "corregir en r = 0.")
_ARIA_J = (
    "Gráfico de línea contra la distancia r: la J observada en morado y la recta J = 1 de CSR en oscuro "
    f"a rayas, solo en el tramo en que F no pasa de {n(m7['j_umbral_f'], 1)}. Los botones eligen el "
    f"patrón: {_botones(_CUATRO, 'japanesepines')}. Por debajo de 1 la J apunta a agregación y por encima "
    "a regularidad, pero sin banda del azar no da régimen. La lectura da el tramo dibujado, J en r = 0, "
    "su mínimo y su máximo con la distancia a la que caen y en cuántas distancias queda por debajo de 1.")
MOD7 = cabecera(
    7, "Las funciones G y F", "Nearest-neighbour and empty-space functions",
    "Describir el patrón con distancias en vez de con conteos, distinguir qué "
    "mira cada una de las dos funciones y leerlas juntas en la función J."
) + f"""      <p>Las funciones de resumen resuelven el problema del módulo 6 por la vía de no
        tener que elegir ninguna celda: en vez de contar en cajas, miden distancias. Las dos
        primeras son hermanas y se confunden constantemente, así que conviene fijar la
        diferencia antes de mirar ninguna curva.</p>

      <p><span data-afirma="c4-m7-01"><strong>G(r)</strong> mira desde los <em>puntos</em>: es la probabilidad de que el
        vecino más próximo de un punto típico del proceso esté a distancia r o menos <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 262"></cite></span>, y se estima con la
        proporción de puntos del patrón que lo tienen así de cerca. El vecino es el <em>otro</em> punto
        más cercano, porque cada punto está a distancia cero de sí mismo.
        <strong>F(r)</strong> mira desde el <em>espacio vacío</em>: se toman sitios
        cualesquiera de la ventana —no puntos del patrón—, se mide la distancia de cada uno al
        punto más cercano, y F(r) es la proporción de sitios que tienen un punto a r o menos.
        Dicho de otra manera, <span data-afirma="c4-m7-02">es la fracción de la ventana que cubren, en promedio, los
        discos de radio r centrados en los puntos <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 266"></cite></span>. Lo que le falta hasta 1 es el hueco.</p>

      <p><span data-afirma="c4-m7-03">Las dos se definen para un proceso estacionario, y así la distribución de esas
        distancias es la misma se mida donde se mida <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 262"></cite></span>. En Bogotá ese supuesto no se puede dar por hecho.
        Los conteos de las sedes no son los de un Poisson homogéneo (módulo 2), y eso admite dos
        lecturas: <span data-afirma="c4-m7-04">si lo que cambia es λ, el proceso no es estacionario; si lo que falla es la
        independencia entre las sedes, podría serlo <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 146; p. 167"></cite></span>. Los conteos no dicen cuál de las dos es, así que
        las curvas de las sedes se leen como un resumen de lo que hay en la ventana, no como la G y la F
        de un proceso.</p>

      <div class="formula">
        $$\\begin{{aligned}}
          \\hat{{G}}(r) &amp;= \\frac{{1}}{{n}} \\sum_{{i=1}}^{{n}} \\mathbf{{1}}\\{{d_i \\leq r\\}} \\\\[6pt]
          \\hat{{F}}(r) &amp;= \\frac{{1}}{{s}} \\sum_{{j=1}}^{{s}} \\mathbf{{1}}\\{{e_j \\leq r\\}}
        \\end{{aligned}}$$
      </div>

      <p>\\(d_i\\) es la distancia del punto \\(i\\) a su vecino más próximo, y \\(e_j\\) la del
        sitio \\(j\\), de los \\(s\\) que hay, al punto más cercano. El \\(\\mathbf{{1}}\\) en negrita vale 1 si se cumple
        lo que va entre llaves y 0 si no, así que cada suma cuenta. Son las versiones sin
        corregir el borde: las corregidas cambian qué casos se cuentan o cuánto pesa cada uno,
        no qué distancia se mide.</p>

      <p>La diferencia se ve dibujando los segmentos. En el panel de abajo, los puntos negros son el patrón; con
        «G» cada segmento va de un punto a su vecino más próximo, y con «F», de una cruz —un sitio de una
        rejilla de {ent(len(FIG['gf']['cells']['sx']))}— al punto más cercano. El deslizador elige r: los
        segmentos de longitud r o menos se dibujan continuos y los demás a trazos, y la curva de al lado sube
        un escalón por cada punto, o por cada cruz, que ya tiene el suyo. Para no complicar la figura, aquí no se corrige el borde y F usa solo esos
        sitios; las curvas del simulador de más abajo corrigen el borde y usan una rejilla mucho más fina.</p>

{sim_distancias()}

      <p>Cada punto aporta un escalón a G. Los trazos que se ven son menos, porque dos puntos que son vecinos el
        uno del otro comparten el suyo y los dos escalones suben a la vez: en las secuoyas hay
        {ent(FIG['gf']['redwood']['trazos'])} trazos para {ent(FIG['gf']['redwood']['n'])} puntos. Con las células, G no se mueve hasta que r alcanza la menor distancia
        entre dos células, {n(m3['cells']['nn_min'], 3)}, y después sube de golpe; con las secuoyas empieza a
        subir mucho antes. F hace lo contrario en las secuoyas: muchas cruces caen en los claros y quedan lejos
        de cualquier punto, así que sus segmentos largos tardan en contar.</p>

      <p>Las dos tienen una curva de referencia, y es <strong>la misma</strong>. Bajo CSR, que
        un sitio no tenga ningún punto a distancia r o menos es que el disco de radio r a su
        alrededor esté vacío. Por la primera propiedad del módulo 4, el número de puntos de ese
        disco es una Poisson de media λπr², y la probabilidad de que valga cero es
        e<sup>−λπr²</sup>. Para G el argumento es el mismo por la segunda propiedad: los demás
        puntos se colocan sin saber que ese está ahí, así que mirar desde un punto del patrón
        es mirar desde un sitio cualquiera. La consecuencia es que <span data-afirma="c4-m7-05">bajo CSR las dos funciones no se distinguen
        <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 264"></cite></span>:</p>

      <div class="formula">
        $$G_{{\\text{{CSR}}}}(r) = F_{{\\text{{CSR}}}}(r) = 1 - e^{{-\\lambda \\pi r^2}}$$
      </div>

      <p>Contra esa curva común separan los regímenes en direcciones opuestas, y por eso se
        enseñan juntas. <span data-afirma="c4-m7-06">Un patrón agregado deja mucho hueco: sus puntos tienen al vecino
        más cerca que bajo CSR, así que G sube antes, pero quedan zonas grandes sin nada y F sube después. Un patrón
        regular hace lo contrario: el vecino está más lejos que bajo CSR, así que G tarda en
        despegar, y los huecos son más pequeños, así que F sube antes <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 266–267"></cite></span>.</p>

      <table class="tabla-datos">
        <caption>Las dos funciones de distancia, frente a frente.</caption>
        <thead><tr><th scope="col"></th><th scope="col">G(r), vecino más próximo</th>
          <th scope="col">F(r), espacio vacío</th></tr></thead>
        <tbody>
{fila('Desde dónde mide', 'Desde cada punto del patrón', 'Desde sitios de la ventana que no son puntos del patrón')}{fila('Hasta dónde', 'Hasta el <em>otro</em> punto más cercano', 'Hasta el punto más cercano')}{fila('Qué ve', 'Lo cerca que tiene cada punto a su vecino', 'El tamaño de los huecos')}{fila('Patrón agregado', 'Sube antes que la de CSR', 'Sube después que la de CSR')}{fila('Patrón regular', 'Arranca después, y sube más empinada', 'Sube antes que la de CSR')}{fila('Bajo CSR', '1 − e<sup>−λπr²</sup>', 'La misma')}        </tbody>
      </table>

      <p>En la fila del patrón regular, lo que se lee es cuándo despega cada curva, no si queda encima o debajo en todo r. Una
        cifra por curva lo resume: la r a la que llega a la mitad, que es su
        <strong>mediana</strong>. La mediana de G es la distancia a la que la mitad de los
        puntos ya tiene su vecino; la de F, la distancia a la que la mitad de los sitios ya
        tiene un punto. Bajo CSR las dos curvas son la misma, así que sus medianas también, y
        esa mediana común es la vara de medir. El simulador de abajo da las tres en su
        lectura; la de G sale de las distancias al vecino tal como se miden, sin corregir el
        borde, y por eso puede no caer justo donde la curva corregida cruza 0.5.</p>

      <p>Falta una palabra de la leyenda del simulador de abajo: <em>corregida</em>. La ventana corta el
        patrón, y a un punto junto al borde le faltan vecinos por observar: el de verdad puede estar al
        otro lado, así que la distancia al más cercano de dentro sale más larga que la real. A un sitio de
        F le pasa lo mismo. <span data-afirma="c4-m7-07">Las curvas corregidas lo compensan —la F por <strong>muestra reducida</strong>
        y la G con el estimador de <strong>Kaplan-Meier</strong>, que se explican en el módulo 10 junto con
        las correcciones de K— <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 288–289"></cite></span>. En morado punteado va además la G sin corregir, para que se vea cuánto
        mueve la corrección y porque en Bogotá enseña algo que la corregida no.</p>

{sim('cap4-gf', 'G y F sobre los tres regímenes y sobre Bogotá',
     'Elige el patrón: se dibujan la G y la F corregidas contra la curva que las dos tendrían bajo CSR, y en morado punteado la G sin corregir. La lectura da la mediana de cada una y la de CSR, que es la misma para las dos.', 300,
     aria=_ARIA_GF)}

      <p>En los tres patrones de libro —células, pinos japoneses y secuoyas— cada mediana de la
        lectura se compara con la de CSR. En las células, la mitad tiene su vecina a menos de
        {firma(n(m7['cells']['g_mediana'], 5))} y la mitad de los sitios tiene una célula a
        menos de {firma(n(m7['cells']['f_mediana'], 5))}, cuando bajo CSR las dos medianas
        valdrían {n(m7['cells']['csr_mediana'], 5)}. La de G queda por encima de la de CSR y la
        de F por debajo: G llega tarde y F pronto, que es lo que la tabla dice del patrón
        regular. Además, la G de las células arranca tarde pero, cuando arranca,
        sube tan empinada que acaba por encima de la de CSR, porque todas tienen su vecina a una
        distancia parecida: es la segunda mitad de la fila «arranca después, y sube más
        empinada». En las secuoyas el orden se invierte: la mediana de G es
        {n(m7['redwood']['g_mediana'], 5)}, la de CSR {n(m7['redwood']['csr_mediana'], 5)} y la
        de F {n(m7['redwood']['f_mediana'], 5)}. G llega pronto y F tarde, que es lo que la
        tabla dice del agregado. Y en los pinos japoneses, los del régimen aleatorio, las tres casi
        coinciden: {n(m7['japanesepines']['g_mediana'], 5)} la de G,
        {n(m7['japanesepines']['f_mediana'], 5)} la de F y
        {n(m7['japanesepines']['csr_mediana'], 5)} la de CSR.</p>

      <p>Antes de pasar a Bogotá falta una fila de la lectura, la de los sitios de F, porque es
        la que separa a Bogotá de los otros tres. La definición de F dice «sitios cualesquiera»,
        y un ordenador necesita una lista: en la práctica es una rejilla regular y fina, aquí de
        {ent(m7['bogota']['f_rejilla'])} sitios sobre el rectángulo que encierra la ventana. En
        los tres patrones de libro la ventana <em>es</em> ese rectángulo, y cuentan todos. En
        Bogotá no: de los {ent(m7['bogota']['f_rejilla'])}, solo
        {firma(ent(m7['bogota']['f_sitios']))} caen dentro de la ventana urbana, y solo esos
        valen. <strong>Un sitio fuera de la ventana no está vacío: está sin observar</strong>, y
        contarlo como hueco hundiría la F. Es la lección del módulo 1 —la ventana forma parte del
        estimador— aplicada a los sitios. Sobre los de dentro trabaja después la muestra
        reducida, que va dejando fuera los que quedan cerca del borde a medida que crece r: a
        {n(m7['bogota']['r_f'][-1], 0)} m, la mayor distancia del simulador, sobreviven
        {ent(m7['bogota']['f_sitios_efectivos'])}.</p>

      <p>En las sedes de Bogotá, con los sitios bien contados, las sedes
        leen como un patrón agregado: la mitad de las sedes tiene otra a menos de
        {firma(n(m7['bogota']['g_mediana'], 2), ' m')} y la mitad de la ventana tiene una sede a
        menos de {firma(n(m7['bogota']['f_mediana'], 2), ' m')}, cuando bajo CSR las dos
        medianas serían {n(m7['bogota']['csr_mediana'], 2)} m. Pero nada de lo visto hasta
        aquí descarta que λ cambie de una zona a otra de Bogotá —el mapa del módulo 1 lo hace
        verosímil, y el capítulo 5 enseña a estimarla bajo supuestos declarados—, y una intensidad
        así deja exactamente esa huella:
        vecinos cerca donde hay muchas sedes y huecos donde hay pocas.
        Lo honesto es leerlo como <strong>exceso de vecinos cercanos y de huecos</strong>
        respecto de CSR, no como la prueba de que las sedes se atraigan.</p>

      <p>La última fila de la lectura del simulador es la G sin corregir en r = 0. En los tres
        patrones de libro vale cero; en las sedes, no, y conviene mirarlo de frente.</p>

      <div class="key-insight">
        <p style="margin:0;">La G sin corregir de las sedes no arranca en cero: vale
        {firma(n(m7['duplicados']['g_empirica_en_cero'], 6))} justo en r = 0. Eso solo puede
        pasar si hay puntos <strong>coincidentes</strong>, y los hay:
        {firma(ent(m7['bogota']['coincidentes']))} sedes —el
        {n(m7['bogota']['coincidentes_pct'], 5)} %— comparten coordenada exacta con otra,
        repartidas en {firma(ent(m7['duplicados']['sitios']))} sitios y hasta
        {ent(m7['duplicados']['maximo_por_sitio'])} en uno solo. Son sedes distintas —cada una
        con su código DANE y su nombre— registradas en la misma coordenada: puede que compartan
        edificio o que la coordenada sea aproximada, y el archivo no lo dice. A ese salto de la curva justo en r = 0 se le llama un
        <strong>átomo</strong>: probabilidad concentrada en un único valor, que aquí es el
        cero.</p>
      </div>

      <p><span data-afirma="c4-m7-08">Se llama <strong>simple</strong> a un proceso puntual que, con probabilidad 1, no pone dos puntos en el
        mismo sitio <cite class="cita" data-ref="cressie1993statistics" data-loc="p. 620"></cite></span>. <span data-afirma="c4-m7-09">CSR lo es, y muchos métodos de patrones puntuales exigen que no haya puntos
        duplicados <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 129; p. 134"></cite></span>. Los de este capítulo se pueden calcular con ellos, pero hay que saber qué les hacen.
        Dos sedes en la misma coordenada son vecinas a distancia cero. En r = 0 se ve a simple vista: la G sin
        corregir arranca por encima de cero y la J, por debajo de 1. Y pesan también más lejos, en G, en J y en los
        conteos de vecinos de los módulos 8 y 9. La R de Clark-Evans sale más baja: con todas las sedes es
        {n(m3['bogota']['clark_evans'], 5)} y con una sola por coordenada sería
        {n(m7['duplicados']['clark_evans_sin'], 5)}. La F no cambia, porque un sitio
        ocupado dos veces cubre lo mismo que ocupado una. Un patrón con puntos duplicados <strong>no es un proceso puntual simple</strong>. No se ha
        corregido —colapsarlos cambiaría n y con él la λ que el módulo 1 publicó— y por tanto
        se declara.</p>

      <p>Y aquí se ve para qué sirve la curva punteada. La G corregida, la verde, vale
        {n(m7['duplicados']['g_km_en_cero'], 6)} en r = 0 <em>por convenio</em> de spatstat, no
        por el dato. Las sedes coincidentes no se pierden: la verde las cuenta en cuanto r deja
        de ser cero, y a {n(m7['bogota']['r_g'][1], 2)} m, la primera distancia del simulador, ya vale
        {n(m7['bogota']['g_obs'][1], 6)}. Pero las cuenta junto con las que tienen su vecina a
        unos pocos metros, así que con la verde sola no se distingue una sede que comparte
        coordenada con otra de una que la tiene al lado. La punteada sí: lo que vale en r = 0 son
        exactamente las coincidentes. Por eso el simulador dibuja las dos.</p>

      <p>G y F se leen mejor juntas que por separado, y hay una función que las junta en una
        sola curva: <span data-afirma="c4-m7-10">la <strong>función J</strong>, que propusieron
        <cite class="cita" data-ref="vanlieshout1996nonparametric" data-via="baddeley2015spatial" data-loc="p. 275" data-modo="narrativa"></cite></span>. Es el
        cociente entre lo que le falta a cada una para llegar a 1.</p>

      <div class="formula">
        $$J(r) = \\frac{{1 - G(r)}}{{1 - F(r)}}$$
      </div>

      <p>Bajo CSR G y F son la misma curva, así que J vale 1 en todo r, y esa es su ventaja:
        una referencia plana, igual que la L − r del módulo siguiente, que bajo CSR vale cero. <span data-afirma="c4-m7-11">Un patrón
        agregado suele tener al vecino cerca y mucho hueco: el
        numerador es pequeño, el denominador grande y J queda por debajo de 1. En uno regular
        suele pasar lo contrario. Por eso una J menor que 1 es compatible con agregación y una mayor, con regularidad <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 276"></cite></span>. Para que el cociente compare lo mismo, las dos
        funciones se estiman igual: aquí por muestra reducida, contando solo los puntos y los
        sitios que quedan a más de r del borde. Y se dibuja solo mientras F no pasa de
        {n(m7['j_umbral_f'], 1)}, que es hasta donde <code>Jest()</code> la dibuja por defecto.</p>

{sim('cap4-j', 'La función J sobre los tres regímenes y sobre Bogotá',
     'Elige el patrón: se dibuja J(r) contra la recta J = 1 que da CSR. La lectura dice hacia dónde se aparta, no qué régimen es: eso necesita saber cuánto se aparta el azar.', 300,
     aria=_ARIA_J)}

      <p>Antes de creerle conviene recorrerlos. En las células J queda por encima de 1 en todo su tramo
        y llega a {firma(n(m7['cells']['j_max'], 5))}. En las secuoyas queda por debajo en
        {ent(m7['redwood']['j_bajo_1'])} de sus {ent(m7['redwood']['j_nodos'])} distancias y
        llega a {firma(ent(m7['redwood']['j_min']))}, cero exacto, en r = {n(m7['redwood']['r_j_min'], 5)}:
        a esa distancia todas las plántulas que cuentan tienen ya su vecina, y todavía queda
        hueco. Ahora los pinos japoneses, los del régimen aleatorio: su J va de
        {firma(n(m7['japanesepines']['j_min'], 5))} a
        {firma(n(m7['japanesepines']['j_max'], 5))}. Leída con la regla de arriba, llamaría
        regular a un patrón compatible con CSR en unas distancias y agregado en otras.</p>

      <p>Es el aviso del módulo 4 otra vez —ninguna función se lee sola—, y con J pesa más,
        porque es un cociente. Cuando F se acerca a su tope el denominador es un resto pequeño y
        cualquier temblor se agranda: el mínimo de los pinos está justo en la última distancia
        dibujada, r = {n(m7['japanesepines']['r_j_min'], 5)}. Por eso el tramo se corta, y por
        eso la manera de saber cuánto se aparta el azar —simular CSR y ver dónde cae la curva—
        es la del módulo 11.</p>

      <p>Y el aviso contrario, que es el del módulo 5 con otro estadístico: una J pegada a 1
        <strong>no certifica que el patrón sea CSR</strong>. CSR da J = 1, pero la implicación
        no va en la otra dirección. <span data-afirma="c4-m7-12"><cite class="cita" data-ref="bedford1997remark" data-via="baddeley2015spatial" data-loc="p. 276" data-modo="narrativa"></cite> construyeron, sobre la recta,
        un proceso que no es de Poisson y tiene J = 1 en todo r</span>; si en una dimensión no basta,
        no hay por qué suponer que baste en dos.</p>

      <p>Sobre las sedes de Bogotá, J queda por debajo de 1 en las
        {ent(m7['bogota']['j_nodos'])} distancias: exceso de vecinos cercanos y de huecos a la
        vez, con la misma cautela que antes sobre quién lo pone. Y no arranca en 1 sino en
        {firma(n(m7['bogota']['j_en_cero'], 6))}. La G de muestra reducida es un recuento sin
        convenio en r = 0, así que ve el átomo justo donde Kaplan-Meier marca cero: ese valor es 1
        menos la fracción de sedes coincidentes.</p>

{TABS_M7}
      <p>La primera parte de las dos pestañas cuenta el átomo de dos maneras, y las dos dan
        {ent(m7['bogota']['coincidentes'])}: en R, leyendo en r = 0 la G sin corregir —la columna
        <code>raw</code>, que el código rotula empírica—; en Python,
        contando cuántas distancias al vecino más próximo valen exactamente cero. Que la G
        de spatstat y un recuento directo den la misma cifra es lo que convierte el átomo en
        un hecho del dato y no en un artefacto del estimador. La segunda parte rehace la J de
        las secuoyas a mano, con los sitios dentro de la ventana y la muestra reducida en los
        dos lados del cociente, sin <code>Jest()</code>, que llama por dentro a
        <code>Fest()</code>, la función que en la instalación usada para calcular este capítulo
        (<code>spatstat.geom</code> {m7['control_distmap']['version']}) devuelve distancias
        falsas. No tiene por qué ocurrir en otra instalación, y se comprueba en una línea: con un solo punto en
        el centro del cuadrado unidad, <code>max(distmap(ppp(0.5, 0.5, window = owin())))</code>
        debe dar cerca de {n(m7['control_distmap']['exacto'], 3)}, la distancia a una esquina;
        en esa instalación da {n(m7['control_distmap']['visto'], 3)}. Si en otra instalación sale cerca
        de {n(m7['control_distmap']['exacto'], 2)}, <code>Fest()</code> y <code>Jest()</code>
        se pueden usar.</p>

      <p>Con eso queda descrito lo que pasa en el entorno inmediato de cada punto. G, F y J
        solo miran el punto más cercano: en cuanto r pasa de la mayor de esas distancias, G
        vale 1 y ya no dice nada más. Lo que pasa más allá necesita otra herramienta.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 8 · La función K de Ripley
# =====================================================================
# REESCRITO EL 2026-09-23 porque Javier señaló dos cosas: que no se
# entendía cuáles eran las componentes de K y que las expresiones no se
# renderizaban bien. Las dos tenían causa concreta:
#   · la única fórmula juntaba en una línea el estimador y su valor bajo
#     CSR («… \qquad bajo CSR K(r) = πr²»), y la definición —la K del
#     proceso, la que el estimador estima— no se escribía en ninguna
#     parte; y el factor de delante decía λ̂² sin decir que spatstat usa
#     n(n − 1)/|W|², que es lo que hacen los dos bloques de Python;
#   · la matemática en línea iba en HTML: «λ̂|W|» con un circunflejo
#     COMBINADO que la mayoría de las fuentes descoloca, «√(K(r)/π)»,
#     «w<sub>ij</sub>». Ahora va toda en KaTeX `\(…\)`, como el módulo 2.
# Y entró, a petición suya, la sección de ventajas y desventajas. Cada
# punto sale de una cifra del JSON o remite a un módulo que la enseña; lo
# que NO entra es la frase «L − r > 0 en r es agregación a la distancia
# r», porque refutarla es la tarea T3 del Taller 2 (ver el comentario de
# AFIRMACIONES_FALSAS en `ensambla_taller2.py`): la desventaja
# «acumulativa» se queda al nivel del módulo 9, sin el caso resuelto.
_pz, _pb, _ab = m8["piezas"], m8["pesos_borde"], m8["abanico"]
# Las filas de la tabla de piezas llevan KaTeX, y en Python 3.10 una
# expresión de f-string no admite barras invertidas: van aquí, fuera.
# UNA LISTA Y NO UNA TABLA, y es por el teléfono. A 768 px o menos la
# plantilla pone TODA tabla en `display: block` con desplazamiento
# horizontal, y sus celdas dejan de partir el texto: a 375 px esta tabla
# medía 2 224 px con tres columnas y 2 369 con dos, y el MathML de KaTeX,
# que va con posición absoluta, se escapaba del recorte y ensanchaba la
# página entera. Una tabla de cifras cortas lo aguanta; una de frases, no.
# El símbolo va primero, en negrita, y el valor en las sedes al final.
def _pieza(simbolo, que, sedes):
    return (f"          <li><strong>{simbolo}</strong> — {que} "
            f"<em>En las sedes:</em> {sedes}.</li>\n")


PIEZAS_K = (
    _pieza(r"\(r\)",
           "La distancia de la pregunta: el radio del disco alrededor de cada punto. Se "
           "recorre desde 0 hasta una \\(r\\) máxima que el final del módulo explica.",
           f"de 0 a {n(m8['bogota']['r'][-1], 0)} m")
    + _pieza(r"\(d_{ij}\)",
             "La distancia entre el punto \\(i\\) y el punto \\(j\\).",
             "en metros, porque las coordenadas están en el CRS de trabajo del capítulo 2")
    + _pieza(r"\({\mathbf{1}\{d_{ij} \leq r\}}\)",
             "El indicador: vale 1 si la pareja está a \\(r\\) o menos, y 0 si no. Sumado, "
             "cuenta las parejas cercanas.",
             f"a 1 km vale 1 en {ent(_pz['parejas_r'])} parejas")
    + _pieza(r"\(w_{ij}\)",
             "El peso de la pareja, que corrige el borde. Vale 1 o más, y más cuanto más le "
             "cuesta a la ventana dejar ver esa pareja entera. Con todos a 1 no se corrige "
             "nada: es la K sin corregir del módulo 10.",
             "corrección de traslación, <code>translate</code> en spatstat; a 1 km las "
             f"parejas pesan {n(_pz['peso_medio'], 5)} en promedio y "
             f"{n(_pz['peso_max'], 5)} como máximo")
    + _pieza(r"\({\sum_{i \neq j}}\)",
             "Recorre las parejas <strong>ordenadas</strong> de puntos distintos: para cada "
             "punto \\(i\\), todos los demás \\(j\\). Cada pareja entra dos veces, una desde "
             "cada punto, porque cada uno es vecino del otro. Son \\({n(n-1)}\\).",
             f"{ent(_pz['parejas'])} parejas ordenadas; a 1 km, la suma con sus pesos da "
             f"{ent(_pz['suma_pesos'])}")
    + _pieza(r"\(n\)", "El número de puntos del patrón.", f"{ent(_pz['n'])}")
    + _pieza(r"\(|W|\)", "El área de la ventana.", f"{n(m1['urbana']['area_km2'], 2)} km²")
    + _pieza(r"\(\dfrac{|W|}{n(n-1)}\)",
             "Divide la suma dos veces: entre \\(n\\), para tener vecinos por punto, y entre "
             "\\({(n-1)/|W|}\\), la intensidad de los <em>otros</em> puntos, que es la "
             "\\(\\lambda\\) de la definición.",
             f"\\({{(n-1)/|W|}}\\) = {n(_pz['lambda_otros_km2'], 5)} sedes por km²")
)
_ARIA_KL = (
    "Gráfico de línea contra la distancia r, con dos grupos de botones. El primero elige el patrón: "
    f"{_botones(_CUATRO, 'bogota')}. El segundo, la vista: con «Ver K», la K observada en verde contra la "
    "de CSR, π r², en oscuro a rayas; con «Ver L − r», la de partida, L(r) − r en naranja contra el cero "
    "de CSR en oscuro a rayas. La lectura da la corrección de borde, el mayor desvío de L − r con su "
    "signo y la distancia a la que ocurre, y si va por encima de la recta, hacia la agregación, o por "
    "debajo, hacia la regularidad; si es significativo lo dice la envolvente del módulo 11.")
MOD8 = cabecera(
    8, "La función K de Ripley", "Ripley's K function",
    "Medir la estructura a TODAS las escalas a la vez, saber qué hace cada pieza de su "
    "estimador, leerla con la transformación que la hace comparable contra una recta, y "
    "saber qué puede decir y qué no."
) + f"""      <p>G y F miran solo al vecino más próximo, que es una escala sola. <span data-afirma="c4-m8-01">La función K de
        Ripley mira todas: para cada distancia \\(r\\) cuenta, alrededor de cada punto del
        patrón, cuántos otros hay a esa distancia o menos <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 203–204"></cite></span>. Tiene tres partes que conviene separar
        antes de calcular nada —qué cuenta, contra qué se compara y con qué se estima—, y
        cada una lleva su fórmula.</p>

      <h3>Qué cuenta K</h3>

      <p>Se toma un punto del patrón sin mirar dónde está, lo que la teoría llama un
        <strong>punto típico</strong>, y se cuentan los <em>otros</em> puntos que quedan a
        distancia \\(r\\) o menos de él, es decir, dentro del disco de radio \\(r\\) centrado
        en él. Se llama \\(N(r)\\) a ese número: son sus <strong>vecinos</strong> a distancia
        \\(r\\). <span data-afirma="c4-m8-02">K es el promedio de \\(N(r)\\) dividido por la intensidad <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 205–206"></cite></span>:</p>

      <div class="formula">
        $$K(r) = \\frac{{\\mathbb{{E}}\\left[\\,N(r)\\,\\right]}}{{\\lambda}}$$
      </div>

      <p>\\(\\mathbb{{E}}\\) es la esperanza, el promedio sobre todos los puntos típicos
        posibles, y \\(\\lambda\\) la intensidad del módulo 2, en
        puntos por unidad de área. En el numerador hay un número de vecinos; al dividirlo por
        una intensidad, K queda en unidades de <strong>área</strong>: metros cuadrados en las
        sedes de Bogotá.</p>

      <p><span data-afirma="c4-m8-03">La definición supone un proceso estacionario, y con eso el número esperado de vecinos de un
        punto típico es el mismo esté donde esté <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 205"></cite></span>. En las sedes ese supuesto no se puede dar por hecho,
        como dijo el módulo 7, y lo que se calcula sobre ellas es un resumen de los vecinos que hay en la ventana.</p>

      <p>La división por \\(\\lambda\\) es lo que hace útil a K, y se ve al calcular su valor
        bajo CSR. <span data-afirma="c4-m8-04">Alrededor de un punto de un patrón CSR los demás siguen repartidos al azar
        con la misma intensidad —la independencia del módulo 4—, así que el número esperado de vecinos en un disco de radio \\(r\\) es la intensidad por el área del
        disco, \\(\\lambda \\pi r^2\\) <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 206"></cite></span>. Al dividir, \\(\\lambda\\) se cancela:</p>

      <div class="formula">
        $$K_{{\\text{{CSR}}}}(r) = \\frac{{\\lambda \\pi r^2}}{{\\lambda}} = \\pi r^2$$
      </div>

      <p><span data-afirma="c4-m8-05">La referencia es la misma con muchos puntos que con pocos, así que las curvas de
        patrones de densidades distintas se leen contra la misma parábola <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 206"></cite></span>. Y le da a K una
        lectura directa: \\(K(r)\\) es el área del disco que, bajo CSR, contendría en
        promedio los vecinos que el patrón tiene de verdad a distancia \\(r\\). Si
        \\({{K(r) &gt; \\pi r^2}}\\), cada punto tiene a esa distancia más vecinos de los que le
        daría el azar; si \\({{K(r) &lt; \\pi r^2}}\\), menos.</p>

      <h3>Las piezas del estimador</h3>

      <p>La definición promedia sobre todos los puntos típicos posibles; con un patrón
        observado se promedia sobre los que hay. El estimador es la definición contada a
        mano:</p>

      <div class="formula">
        $$\\hat{{K}}(r) = \\frac{{|W|}}{{n(n-1)}} \\sum_{{i \\neq j}}
          w_{{ij}}\\, \\mathbf{{1}}\\{{d_{{ij}} \\leq r\\}}$$
      </div>

      <p>El gorro de \\(\\hat{{K}}\\) separa la estimación, que se
        calcula con los datos, de la \\(K\\) del proceso, que no se observa. La
        <em>K observada</em> del simulador de más abajo es esta \\(\\hat{{K}}\\).</p>

      <p>La lista la desmonta pieza a pieza, de dentro hacia fuera, con lo que vale cada una
        en las {ent(m1['urbana']['n'])} sedes de la ventana urbana:</p>

      <div class="definition">
        <h4>Las piezas de \\(\\hat{{K}}(r)\\)</h4>
        <ul style="margin-bottom:0;">
{PIEZAS_K}        </ul>
      </div>

      <p><span data-afirma="c4-m8-06">A veces el factor de delante se escribe como \\({{1/(\\hat{{\\lambda}}^2 |W|)}}\\).
        Es el mismo con \\({{\\hat{{\\lambda}}^2 = n(n-1)/|W|^2}}\\), que es como lo calcula
        <code>Kest()</code>: los vecinos de un punto son los otros \\({{n-1}}\\), y su intensidad
        es \\({{(n-1)/|W|}}\\), no \\({{n/|W|}}\\) <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 204"></cite> <cite class="cita" data-ref="baddeley2022spatstatexplore"></cite></span>. En las sedes la diferencia no se ve
        —{n(_pz['lambda_otros_km2'], 5)} frente a la \\(\\hat{{\\lambda}}\\) =
        {n(m1['urbana']['lambda_km2'], 5)} del módulo 2—; en un patrón de pocos puntos, sí.</p>

      <p>Con las piezas a la vista, la cuenta a 1 km se lee de un tirón. Hay
        {firma(ent(_pz['parejas_r']))} parejas ordenadas de sedes a 1 km o menos, que son
        {n(_pz['vecinas_crudas'], 2)} vecinas por sede. Con sus pesos suman
        {ent(_pz['suma_pesos'])}, que son {firma(n(_pz['vecinas'], 2))} por sede: la corrección
        da más peso a cada pareja que la ventana tenía pocas posibilidades de dejar ver entera.
        Con eso supone que fuera de la ventana el patrón sigue igual que dentro, y el módulo 10
        discute si en Bogotá es así. Y el factor de delante lo convierte en área:</p>

      <div class="formula">
        $$\\begin{{aligned}}
          \\hat{{K}}(1\\ \\text{{km}}) &amp;= \\frac{{{n(m1['urbana']['area_km2'], 2)}}}{{{ent_mate(_pz['parejas'])}}}
            \\times {ent_mate(_pz['suma_pesos'])}\\ \\text{{km}}^2 \\\\
          &amp;= {n(_pz['k_km2'], 4)}\\ \\text{{km}}^2 \\\\
          \\pi\\,(1\\ \\text{{km}})^2 &amp;= {n(_pz['pir2_km2'], 4)}\\ \\text{{km}}^2
          \\end{{aligned}}$$
      </div>

      <p>Bajo CSR, con la misma intensidad, cada sede tendría a 1 km
        {n(_pz['vecinas_csr'], 2)} vecinas y no {n(_pz['vecinas'], 2)}: con ese supuesto, la
        sede típica tiene a esa distancia {firma(n(_pz['cociente'], 2))} veces las vecinas que le daría el
        azar, que es exactamente el cociente entre \\(\\hat{{K}}\\) y \\(\\pi r^2\\). Eso es
        un punto de la curva; K lo da para cada \\(r\\).</p>

      <h3>El disco, punto a punto</h3>

      <p>Las sedes son demasiadas para ver los discos de uno en uno. La animación de abajo hace la
        misma cuenta sobre los tres patrones canónicos del capítulo, que viven en un cuadrado de lado
        1, así que ahí \\(r\\) se mide en lados de la ventana. Empieza por un punto y su disco: los
        puntos que caen dentro son sus vecinos, y la lectura de debajo da lo que el azar pondría en un
        disco entero, \\({{(n-1)\\pi r^2/|W|}}\\). Después el disco crece hasta un cuarto del lado, que es la
        \\(r\\) máxima del final de este módulo, y la curva de debajo es \\(\\hat{{K}}\\) para todo el
        patrón. El paso 3 dibuja las parejas que suma la fórmula, y el 4 lleva el disco al borde,
        donde la ventana tapa una parte, para que se vea qué hace el peso \\(w_{{ij}}\\).</p>

{anim2d_html('cap4-kdisco', 'K, un disco alrededor de cada punto',
             'Elige un punto con un clic, con ‹ › o con las flechas; mueve r con el deslizador o arrastrando '
             'el borde del círculo; y cambia de patrón y de peso.', 'disco')}
      <p>En las secuoyas, sin el peso, \\(\\hat{{K}}\\) en \\(r\\) = {n(m8['cells']['r'][-1], 2)} se queda
        en {firma(n(KS['secuoyas_sin_sobre_con_final']))} veces la corregida: el borde solo puede
        esconder vecinos. Cuánto pesa eso en una ventana de verdad, y hacia dónde empuja la curva, es
        el módulo 10.</p>

      <h3>De la parábola a la recta: L</h3>

      <p>Bajo CSR, \\({{K(r) = \\pi r^2}}\\) es una parábola, y comparar una curva contra una
        parábola a ojo es incómodo: la vista juzga mal las curvaturas. <span data-afirma="c4-m8-07">De ahí la
        transformación de Besag, que deshace el cuadrado <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 207"></cite></span>:</p>

      <div class="formula">
        $$L(r) = \\sqrt{{\\frac{{K(r)}}{{\\pi}}}}$$
      </div>

      <p>Bajo CSR, \\({{L(r) = \\sqrt{{\\pi r^2 / \\pi}} = r}}\\), la
        recta de pendiente uno. \\(L\\) es una distancia, en las mismas unidades que
        \\(r\\).</p>

      <p><span data-afirma="c4-m8-08">Se dibuja \\({{L(r) - r}}\\) contra \\(r\\), y entonces CSR es el eje horizontal: por
        encima, cada punto tiene más vecinos de los que daría el azar, que es la dirección de
        la agregación; por debajo, menos, que es la de la regularidad <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 207"></cite></span>. El simulador enseña las
        dos vistas del mismo cálculo. Su lectura da el mayor apartamiento de \\({{L(r) - r}}\\)
        con su signo, la distancia a la que ocurre y la corrección con que se calculó, que es
        la de traslación de la lista de piezas.</p>

{sim('cap4-kl', 'K y L sobre el mismo patrón',
     'Conmuta entre K y L − r: es la misma información, y solo una de las dos se lee de un vistazo.', 300,
     aria=_ARIA_KL)}

      <p>Sobre las sedes de Bogotá, \\({{L(r) - r}}\\) alcanza su máximo de
        {firma(n(m8['bogota']['max_desvio'], 2), ' m')} a una distancia de
        {firma(n(m8['bogota']['r_max_desvio'], 0), ' m')}, y no baja de cero en ninguna de las
        distancias medidas. Eso es lo que la curva dice, y conviene no hacerle decir más. Que
        esté por encima de la recta en todo \\(r\\) no prueba que haya estructura a todas las
        escalas —el módulo siguiente enseña por qué K no puede decir <em>dónde</em>—, y
        tampoco prueba que los colegios se atraigan: <span data-afirma="c4-m8-09">contra CSR, puntos que se atraen y una
        intensidad que cambia de un barrio a otro pueden dejar la <strong>misma huella</strong> <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 151–152; p. 210"></cite></span>, y
        nada de lo visto hasta aquí descarta que \\(\\lambda\\) cambie sobre Bogotá. Es la
        advertencia del módulo 5 sobre el χ² —un rechazo no dice cuál de las dos condiciones
        falla—, y aquí vale igual.</p>

      <p>En los tres canónicos va escrito el <strong>signo</strong>, porque dice hacia dónde
        se aparta la curva: {n_signo(m8['cells']['desvio_con_signo'])} en las células,
        {n_signo(m8['japanesepines']['desvio_con_signo'])} en los pinos y
        {n_signo(m8['redwood']['desvio_con_signo'])} en las secuoyas. En los
        pinos, los del régimen aleatorio, el desvío es negativo, del mismo signo que el de las
        células regulares. El signo dice la <em>dirección</em>, no si el apartamiento
        significa algo, y el tamaño solo tampoco lo dice — es la lección del módulo 4, «una R
        sola, sin saber cuánto se mueve el azar, no dice nada», aplicada a una curva entera.
        Lo que decide es si la curva se sale de lo que produce el azar, y eso lo mide el
        módulo 11: allí el test global sobre los pinos da p =
        {n(m11['test_global']['dclf_japanesepines_p'], 5)}, nada que rechazar.</p>

      <p>El bloque de abajo hace primero la lista de las piezas en código, a 1 km, y después
        calcula K sobre las sedes con la corrección de traslación y busca la distancia a la
        que \\({{L(r) - r}}\\) se aparta más de cero.</p>

{TABS_M8}
      <p>La primera parte del bloque de R es la lista de arriba, línea a línea:
        <code>closepairs()</code> da las parejas ordenadas a 1 km o menos,
        <code>edge.Trans()</code> el peso de traslación de cada una, y el factor de delante
        hace el resto. Sale exactamente lo que da <code>Kest()</code> evaluada en 1 km. La segunda parte tiene un comentario que conviene no pasar por alto: la curva
        se calcula en las distancias que elige spatstat y se <em>publica</em> en 101 de ellas,
        así que el máximo cae en una \\(r\\) vecina y el valor difiere en la cuarta cifra. No
        es un error: la curva y su resumen se miden sobre distancias distintas. La
        pestaña de Python escribe la misma fórmula sobre un rectángulo, donde el solape de la
        ventana con su copia desplazada tiene fórmula exacta.</p>

      <h3>Ventajas y desventajas de K</h3>

      <p>Con la curva ya vista sobre cuatro patrones, se puede hacer el balance. Cada punto
        remite a la cifra o al módulo que lo enseña.</p>

      <h4>Lo que hace bien</h4>
      <ul>
        <li><strong>Mira más allá del vecino más próximo.</strong> G solo usa la distancia de
          cada punto al más cercano, y ninguna sede tiene el suyo a más de
          {n(m8['bogota']['vecino_max'], 0)} m: pasada esa distancia, G vale 1 y no tiene
          nada más que contar. K usa todas las parejas, y sobre las mismas sedes sigue
          midiendo hasta {n(m8['bogota']['r'][-1], 0)} m.</li>
        <li><strong>Una curva para todas las escalas, sin nada que suavizar.</strong> El
          resultado del test de cuadrantes depende del tamaño de la celda (módulo 6), y la g
          del módulo 9 depende de un ancho de banda. K sale directamente de las distancias
          entre parejas. Lo que sí hay que elegir —la corrección del borde y hasta qué
          \\(r\\) se mira— se declara.</li>
        <li><strong>Su referencia es exacta y no depende de la densidad.</strong> Bajo CSR vale
          \\(\\pi r^2\\) sea cual sea \\(\\lambda\\). Las células, los pinos y las secuoyas
          tienen {ent(m3['cells']['n'])}, {ent(m3['japanesepines']['n'])} y
          {ent(m3['redwood']['n'])} puntos, y en el simulador comparten la misma curva
          teórica.</li>
        <li><strong>Se lee en vecinos.</strong> Multiplicada por la intensidad dice cuántos
          vecinos tiene un punto típico: {n(_pz['vecinas'], 2)} sedes a 1 km de cada sede,
          frente a las {n(_pz['vecinas_csr'], 2)} que daría el azar. Es la cuenta corregida: supone
          que fuera de la ventana el patrón sigue igual, y el módulo 10 mira qué cambia eso.</li>
        <li><strong>Los modelos la tienen escrita.</strong> <span data-afirma="c4-m8-10">Para varios procesos de conglomerados
          habituales, como los de Thomas y Matérn, K tiene fórmula cerrada <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 481–482"></cite></span>, y eso permite ajustarlos
          buscando los parámetros cuya K teórica más se parece a la estimada. El módulo 11 del
          capítulo 5 lo hace con <code>kppm</code>.</li>
      </ul>

      <h4>Lo que no</h4>
      <ul>
        <li><strong>Es acumulativa.</strong> Lo que pasa a distancias cortas sigue contado a
          distancias largas, así que K no dice <em>a qué distancia</em> está la estructura. El
          módulo 9 lo enseña con las secuoyas y trae la función que sí lo dice.</li>
        <li><span data-afirma="c4-m8-11"><strong>Supone un proceso estacionario.</strong> Con uno que no lo es, por ejemplo
          porque \\(\\lambda\\) cambia de una zona a otra, la comparación con CSR no lo distingue <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 210"></cite></span>:
          esa intensidad puede dejar la misma huella que la atracción, y
          que la de las sedes cambie es verosímil, aunque nada de este capítulo lo pruebe. <span data-afirma="c4-m8-12">La
          K inhomogénea del módulo 10 del
          capítulo 5 compara contra una \\(\\lambda\\) que cambia <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 243"></cite></span>.</li>
        <li><strong>Esconde la dirección.</strong> <span data-afirma="c4-m8-16">K no pide que el proceso sea
          <em>isotrópico</em>, pero solo mira distancias <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 205; p. 241"></cite></span>, así que un patrón alineado en una
          dirección —uno que siguiera una avenida, por ejemplo— se promedia con todas las
          demás direcciones y la alineación no se ve.</li>
        <li><strong>El borde la sesga, y corregirlo cuesta.</strong> Sin los pesos
          \\(w_{{ij}}\\), la K de las sedes se queda hasta un
          {n(m10['sesgo_max_pct'], 1)} % por debajo, y la corrección isotrópica cuesta
          {n(m10['coste']['veces_isotropica_sobre_traslacion'], 0)} veces lo que la de
          traslación. Es el módulo 10.</li>
        <li><strong>Lo que se mueve crece con \\(r\\).</strong> K crece como un área, y lo
          que cambia de una realización a otra también crece. En las
          {ent(m11['nsim'])} simulaciones de CSR con que el módulo 11 construye su banda, la
          distancia entre la K más baja y la más alta es
          {n(_ab['japanesepines']['veces_k'], 2)} veces mayor en \\(r\\) =
          {n(_ab['japanesepines']['r_b'], 2)} que en {n(_ab['japanesepines']['r_a'], 3)} en
          los pinos, y {n(_ab['bogota']['veces_k'], 2)} veces mayor a
          {n(_ab['bogota']['r_b'], 0)} m que a {n(_ab['bogota']['r_a'], 0)} m en las sedes.
          Así, una misma separación entre curvas no pesa igual a todas las distancias, y esa
          es la segunda razón de L: con la raíz, ese ancho crece
          {n(_ab['japanesepines']['veces_l'], 2)} veces en los pinos y
          {n(_ab['redwood']['veces_l'], 2)} en las secuoyas, casi nada. En las sedes crece
          {n(_ab['bogota']['veces_l'], 2)} veces: <strong>la raíz lo contiene, no lo
          detiene</strong>.</li>
        <li><strong>No se puede mirar lejos.</strong> <code>Kest()</code> no pasa por
          defecto de un cuarto del lado corto del rectángulo que encierra la ventana
          —{n(m8['cells']['r'][-1], 2)} en el cuadrado unidad, {n(m8['bogota']['r'][-1], 0)} m
          en Bogotá—. <span data-afirma="c4-m8-13">spatstat acota a
          propósito las distancias que estima <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 219"></cite></span>: más allá de ese cuarto, la corrección del borde tendría que contar cada pareja por varias. El peso medio, que a 1 km es {n(_pz['peso_medio'], 2)}, llega a
          {n(_pb['hasta_rmax']['peso_medio'], 2)} en la última décima antes de ese límite, y
          al doble de distancia sería {n(_pb['al_doble']['peso_medio'], 2)}, con alguna pareja
          contada por {n(_pb['al_doble']['peso_max'], 1)}. Hay un segundo tope, que no viene del borde
          sino del número de puntos: con {ent(m8['tope']['puntos'])} en el cuadrado unidad, <code>Kest()</code> se
          detiene en {n(m8['tope']['r_max'], 3)}.</li>
        <li><strong>No identifica el proceso.</strong> <span data-afirma="c4-m8-14"><cite class="cita" data-ref="baddeley1984cautionary" data-via="baddeley2015spatial" data-loc="p. 211" data-modo="narrativa"></cite>
          construyeron un proceso que no es de Poisson y cuya K es exactamente
          \\(\\pi r^2\\): parte el plano en celdas iguales y pone en cada una, repartidos al azar, un número de puntos
          aleatorio cuya varianza es igual a su media</span> —<span data-afirma="c4-m8-17"><code>rcell()</code>, de spatstat, pone por defecto 0, 1 o 10 <cite class="cita" data-ref="baddeley2022spatstatrandom"></cite></span>—, de modo que
          las parejas a cada distancia son, en promedio, las de CSR. Una K pegada a \\(\\pi r^2\\) es compatible con CSR, no la
          prueba —la misma advertencia que la J del módulo 7—, y K solo mira parejas: lo que
          pase en grupos de tres o más puntos no lo ve.</li>
      </ul>

      <p>Casi todas tienen remedio, y el capítulo recorre esos remedios en orden: la acumulación, con g
        en el módulo 9; lo que se mueve con \\(r\\), con la L de este mismo módulo; el borde,
        con las correcciones del 10; la pregunta que el signo no respondía —si una desviación
        significa algo—, con la envolvente del 11; y la \\(\\lambda\\) que cambia, con la K
        inhomogénea del capítulo 5. <span data-afirma="c4-m8-15">La dirección se puede mirar contando solo las parejas de un
        sector de ángulos <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 237"></cite>; en spatstat lo hace <code>Ksector()</code> <cite class="cita" data-ref="baddeley2022spatstatexplore"></cite></span>, que este curso no usa. Dos no
        tienen remedio. El alcance lo pone la ventana: para mirar más lejos hace falta una
        ventana más grande, no otra fórmula. Y ninguna de las funciones de este capítulo
        identifica por sí sola el proceso que generó un patrón, así que un resultado se lee
        como compatible con un modelo, nunca como su prueba. La primera desventaja de la lista
        es la que más confunde al leer la curva, y por ella sigue el capítulo.</p>

      <div class="tip-box">
        <h4>Pausa</h4>
        <p style="margin-bottom:0;">Los módulos 7 a 9 son el tramo largo del capítulo, y éste es un buen
          punto para detenerse antes de la g.</p>
      </div>
""" + CIERRE_FUENTES


TABS_M9 = nota_datos('regimenes') + tabs(
    'La correlación de pares, y dónde está la estructura',
    '''library(spatstat)
data(redwood)

gg &lt;- pcf(redwood, correction = "translate")

round(c(g_max = max(gg$trans[-1]),
        r_en_el_max = gg$r[which.max(replace(gg$trans, 1, -Inf))]), 4)
#&gt;       g_max r_en_el_max
#&gt;      3.2802      0.0220''',
    PY_REG + '''
# spatstat suaviza g con un nucleo; aqui va la version cruda, que es
# la definicion: cuantas parejas caen en cada anillo, contra las que
# caerian bajo CSR. Sale MAS alta y mas ruidosa — y esa diferencia es
# justo lo que el suavizado compra.
dr = reg[reg.patron == "redwood"]
xx, yy = dr.x.values, dr.y.values
n = len(xx)
D2 = np.hypot(xx[:, None] - xx[None, :],
              yy[:, None] - yy[None, :])[~np.eye(n, dtype=bool)]

bordes = np.linspace(0, 0.25, 26)
cuenta, _ = np.histogram(D2, bins=bordes)
centros = (bordes[:-1] + bordes[1:]) / 2
anillo = np.pi * (bordes[1:] ** 2 - bordes[:-1] ** 2)
g = cuenta / (n * (n / 1.0) * anillo)

print([round(float(g.max()), 3), round(float(centros[g.argmax()]), 4)])
#&gt; [6.625, 0.025]''')

TABS_M10 = nota_datos('sedes', 'urbana') + tabs(
    'Las tres correcciones, y lo que cuesta ignorarlas',
    R_URB + '''
# La K sin corregir, contra la corregida por traslacion
k  &lt;- Kest(p_urb, correction = "translate")
kn &lt;- Kest(p_urb, correction = "none")

round(100 * max((k$trans - kn$un) / pmax(k$trans, 1e-9)), 1)
#&gt; [1] 29.6

# El coste NO se anuncia aqui como salida esperada: depende de la
# maquina. Midelo tu mismo y compara el orden de magnitud.
# system.time(Kest(p_urb, correction = "translate"))
# system.time(Kest(p_urb, correction = "isotropic"))''',
    PY_URB + '''from scipy.spatial import cKDTree

# Sin correccion de borde, K es puro conteo de parejas: el arbol k-d
# las cuenta para todas las r de una vez, sin materializar la matriz de
# distancias, que crece con el cuadrado del numero de puntos.
arbol = cKDTree(XU)
rr = np.linspace(0, 5868, 60)
pares = arbol.count_neighbors(arbol, rr) - len(XU)
K_sin = pares * v_urb.area / (len(XU) * (len(XU) - 1))

print([int(pares[-1]), round(float(K_sin[-1]) / 1e6, 2)])
#&gt; [1014516, 84.61]''')

TABS_M11 = tabs(
    'Una envolvente, y lo que su p-valor no dice',
    '''library(spatstat)
data(japanesepines)
set.seed(4028)
e &lt;- envelope(japanesepines, Kest, nsim = 39, correction = "translate",
              savefuns = TRUE, verbose = FALSE)

# Con nsim = 39 y nrank = 1, la banda es un contraste PUNTUAL al 5 %
round(c(nivel_puntual = 2 / (39 + 1), p_minimo = 1 / (39 + 1)), 4)
#&gt; nivel_puntual      p_minimo
#&gt;         0.050         0.025

# El test global reutiliza las MISMAS simulaciones: no hacen falta 39 mas
round(dclf.test(e)$p.value, 4)
#&gt; [1] 0.225''',
    '''import numpy as np

''' + PY_KTRAS + '''
rng = np.random.default_rng(4028)
r2 = np.linspace(0, 0.25, 51)
sims = np.empty((999, len(r2)))
for s in range(999):
    m = rng.poisson(65)                    # propiedad (1) de CSR
    px, py = rng.random(m), rng.random(m)  # propiedad (2)
    sims[s] = K_traslacion(px, py, 1.0, 1.0, r2)

lo, hi = np.nanpercentile(sims, 2.5, axis=0), np.nanpercentile(sims, 97.5, axis=0)
fuera = ((sims &lt; lo) | (sims &gt; hi)).any(axis=1)

# Cuantas simulaciones de CSR PURO se salen de su propia banda al 95 %
print([int(fuera.sum()), round(100 * float(fuera.mean()), 1)])
#&gt; [366, 36.6]''')


# =====================================================================
# MÓDULO 9 · La correlación de pares g(r)
# =====================================================================
# ---------------------------------------------------------------------
# LOS OCHO RESÚMENES, LADO A LADO (2026-09-24, a petición de Javier, que
# trajo un cuadro de otra fuente con K, L − r, J y g). Tres cosas cambian
# respecto de ese cuadro, y las tres son de fondo:
#   · Van los OCHO, en el orden del capítulo —R, χ², G, F, J, K, L, g—, y
#     no cuatro sueltos: sin G y F la J es un cociente de nada.
#   · J NO es «la razón G/F», que decía el cuadro: es (1 − G)/(1 − F).
#   · «L − r > 0: agregado» y «K evalúa múltiples escalas a la vez» leían
#     una función ACUMULATIVA como si fuera puntual, justo el error que
#     este módulo corrige. La tabla dice qué cuenta cada una (el disco, el
#     anillo) y deja las direcciones «a la escala de la estructura», con
#     su pie. Y la prosa no señala ningún caso en que G y F discrepen:
#     construirlo es trabajo del Taller 2.
# Las filas se construyen AQUÍ y no dentro del f-string del módulo porque
# llevan KaTeX, y Python 3.10 no admite barras invertidas dentro de las
# expresiones de un f-string (la misma razón que `PIEZAS_K`).
# ---------------------------------------------------------------------
# LA CABECERA DE FILA SE QUEDA FIJA AL DESPLAZAR. A 375 px la plantilla
# pone las tablas a `max-content` dentro de `.tabla-scroll`, y en una de
# cinco columnas la de «Resumen» se iba por la izquierda: al llegar a la
# última ya no se sabía de qué fila se leía, el defecto que la propia
# plantilla describe. `sticky` necesita que la tabla NO sea el contenedor
# de desplazamiento, y por eso la tabla lleva `overflow:visible`; y
# `position:relative` para que el MathML de KaTeX, que va en posición
# absoluta, quede dentro del envoltorio y no ensanche la página.
# Y EL ANCHO VA EN LÍNEA, `width:100%` más un `min-width`. El `max-content`
# de la plantilla deja cada frase en un solo renglón, y con frases de
# sesenta caracteres la tabla pasaba de mil quinientos píxeles; partirlas
# con `<br>` arreglaba el teléfono y rompía el escritorio, donde las
# columnas ya parten solas. `width:100%` anula el `max-content`, y el mínimo
# impide que en el teléfono cinco columnas se aplasten en 343 px: el texto
# parte dentro de su celda en los dos anchos y el envoltorio desplaza.
FIJA = "position:sticky; left:0; z-index:1;"


def fila_fija(*celdas):
    cab, resto = celdas[0], celdas[1:]
    return (f'            <tr><th scope="row" style="{FIJA}">' + str(cab) + '</th>'
            + ''.join('<td>' + str(c) + '</td>' for c in resto) + '</tr>\n')


FILAS_OCHO = "".join([
    fila_fija('Clark-Evans <em>R</em><br><small>módulo 3</small>',
              'La distancia media de cada punto a su vecino más próximo, dividida por la que daría el azar',
              'Cerca de 1', 'Por debajo de 1', 'Por encima de 1'),
    fila_fija('χ² de cuadrantes<br><small>módulos 5 y 6</small>',
              'Cuánto se apartan los conteos por celda de los que daría el azar',
              'Alrededor de sus grados de libertad, \\({m - 1}\\)',
              'Por encima: conteos más desiguales que los del azar',
              'Por debajo: conteos más parejos que los del azar'),
    fila_fija('G(r)<br><small>módulo 7</small>',
              'La fracción de puntos que tiene a su vecino más próximo a r o menos',
              '\\({1 - e^{-\\lambda \\pi r^2}}\\)', 'Sube antes que la de CSR', 'Arranca después'),
    fila_fija('F(r)<br><small>módulo 7</small>',
              'La fracción de sitios de la ventana con algún punto a r o menos: los huecos',
              'La misma que la de G', 'Sube después que la de CSR', 'Sube antes'),
    fila_fija('J(r)<br><small>módulo 7</small>',
              'El cociente \\({(1 - G)/(1 - F)}\\)', '1', 'Por debajo de 1', 'Por encima de 1'),
    fila_fija('K(r)<br><small>módulo 8</small>',
              'Los vecinos a r o menos de un punto típico, divididos por λ: el disco entero',
              '\\(\\pi r^2\\)', 'Por encima de \\(\\pi r^2\\)', 'Por debajo de \\(\\pi r^2\\)'),
    fila_fija('L(r) − r<br><small>módulo 8</small>',
              'K en la escala de r, con \\({L = \\sqrt{K/\\pi}}\\)', '0',
              'Por encima de 0', 'Por debajo de 0'),
    fila_fija('g(r)<br><small>módulo 9</small>',
              'Las parejas a distancia r, divididas por las que daría CSR: solo el anillo',
              '1', 'Por encima de 1',
              'Por debajo de 1 en las distancias cortas. La teórica vale 0 donde no cabe ninguna pareja; la estimada, suavizada, puede no valer 0'),
])

FILAS_VE = "".join([
    fila_fija('Clark-Evans <em>R</em>',
              'Ordena los regímenes con una cifra sin unidades',
              'La escala: todo el patrón en una cifra, y solo con el vecino más próximo',
              '<code>clarkevans()</code>'),
    fila_fija('χ² de cuadrantes',
              'Un contraste con p-valor, el más fácil de explicar',
              'Lo que pasa dentro de cada celda; y su veredicto cambia con el tamaño de la celda',
              '<code>quadrat.test()</code>'),
    fila_fija('G(r)', 'Lo cerca que tiene cada punto a su vecino',
              'Lo que pasa más allá del primer vecino', '<code>Gest()</code>'),
    fila_fija('F(r)', 'El tamaño de los huecos',
              'Lo que pasa más allá del punto más próximo a cada sitio', '<code>Fest()</code>'),
    fila_fija('J(r)', 'G y F en una sola curva, con referencia plana y sin λ',
              'Tiembla cuando F se acerca a 1, y J = 1 no certifica CSR', '<code>Jest()</code>'),
    fila_fija('K(r)', 'Todas las parejas hasta r, más allá del primer vecino',
              'Arrastra: el exceso de las distancias cortas sigue contado en las largas',
              '<code>Kest()</code>'),
    fila_fija('L(r) − r', 'Lo mismo que K, contra una recta en vez de una parábola',
              'Lo mismo que K: también arrastra', '<code>Lest()</code>'),
    fila_fija('g(r)', 'La distancia a la que está la estructura',
              'Necesita un ancho de banda, y un valor suelto no se lee sin la banda del azar',
              '<code>pcf()</code>'),
])

# LO QUE LA PROSA DE LA SECCIÓN AFIRMA DEL DATO. Si un precálculo nuevo
# deja de sostener alguna, el ensamblado para en vez de publicarla.
_b7, _b8, _b9 = m7['bogota'], m8['bogota'], m9['bogota']
_sec = m7['redwood']
_sec_corto = [j for r, j in zip(_sec['r_j'], _sec['j_obs']) if 0 < r < m3['redwood']['nn_min']]
_cuadro = {
    "Bogotá: R por debajo de 1": m3['bogota']['clark_evans'] < 1,
    "Bogotá: el χ² rechaza con todas las rejillas": all(m6['bogota']['rechaza']),
    "Bogotá: mediana de G < la de CSR < la de F":
        _b7['g_mediana'] < _b7['csr_mediana'] < _b7['f_mediana'],
    "Bogotá: J por debajo de 1 en todas las distancias": _b7['j_bajo_1'] == _b7['j_nodos'],
    "Bogotá: el mayor desvío de L − r es positivo": _b8['desvio_con_signo'] > 0,
    "Bogotá: g por encima de 1 en todo el barrido":
        _b9['r_vuelve_a_1'] is None and all(v is not None and v > 1 for v in _b9['g_obs']),
    "secuoyas: J por encima de 1 antes de su pareja más próxima":
        len(_sec_corto) > 0 and all(j > 1 for j in _sec_corto),
    "células: g pasa por encima de 1": m9['cells']['g_max'] > 1,
}
_rotas = [k for k, v in _cuadro.items() if not v]
if _rotas:
    sys.exit(f"PARADO: la sección de los ocho resúmenes del módulo 9 afirma lo que el "
             f"precálculo ya no sostiene: {_rotas}")

_ARIA_KG = (
    "Gráfico de línea contra la distancia r, con un solo eje vertical, la razón contra lo que valdría bajo "
    "CSR: g(r) en morado, la K observada entre la teórica en verde y, en oscuro a rayas, la recta del 1, "
    f"que vale para las dos. Los botones eligen el patrón: {_botones(_CUATRO, 'redwood')}. La g mira solo el anillo de "
    "radio r y en las secuoyas vuelve a 1 hacia donde deja de haber exceso de parejas; la razón de K sigue separada más lejos, porque "
    "arrastra lo que contó cerca. La lectura da la g máxima y su distancia, dónde vuelve g a 1, el último r "
    "con g lejos de 1 y el mayor desvío |L − r| de K.")
_SEIS = " en función de la distancia r, para el patrón que elijan los botones; la lectura es la de los seis."
_ARIA_SEIS = [
    "Gráfico de línea, el primero de seis: la G(r), la distribución de la distancia de cada punto a su "
    "vecino más próximo, en verde, contra su curva bajo CSR en oscuro a rayas," + _SEIS,
    "Gráfico de línea, el segundo de seis: la F(r), la de la distancia de un sitio cualquiera al punto "
    "más cercano, en naranja, contra su curva bajo CSR en oscuro a rayas," + _SEIS,
    "Gráfico de línea, el tercero de seis: la J(r), el cociente (1 − G) / (1 − F), en morado, contra la "
    "recta J = 1 de CSR en oscuro a rayas," + _SEIS,
    "Gráfico de línea, el cuarto de seis: la K(r), los vecinos que caben en un disco de radio r divididos "
    "por la intensidad, dividida a su vez por π r², en verde, contra el 1 de CSR en oscuro a rayas," + _SEIS,
    "Gráfico de línea, el quinto de seis: L(r) − r, la K en la escala de r, en naranja, contra el cero de "
    "CSR en oscuro a rayas," + _SEIS,
    "Gráfico de línea, el sexto de seis: la g(r), que mira solo el anillo de radio r, en morado, contra "
    "su valor bajo CSR en oscuro a rayas," + _SEIS,
]
MOD9 = cabecera(
    9, "La correlación de pares g(r)", "Pair correlation function",
    "Leer dónde está la estructura, entender por qué una función acumulativa "
    "no puede decirlo, y poner los ocho resúmenes del capítulo lado a lado."
) + f"""      <p>El primer defecto de la lista del módulo 8 es el que se ve en cuanto se busca: K es
        <strong>acumulativa</strong>.
        <span data-afirma="c4-m9-01">K(r) cuenta todos los vecinos hasta r, así que si un patrón se agrupa a 20 metros,
        K puede seguir por encima de la teórica a 500 metros aunque a 500 metros no pase
        nada, porque los vecinos de 20 metros siguen contados dentro <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 212"></cite></span>.</p>

      <p><span data-afirma="c4-m9-02">La correlación de pares g(r) es su derivada normalizada: mira solo el anillo de
        radio r, no el disco. Bajo CSR vale 1 en todo r, y por encima o por debajo indica
        más o menos parejas de las esperadas <em>a esa distancia concreta</em> <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 225–226"></cite></span>. Hereda de K el supuesto
        de estacionariedad, y sobre las sedes de Bogotá, donde no se puede dar por hecho, se lee como un
        resumen de las parejas que hay.</p>

      <div class="formula">
        $$\\begin{{aligned}}
          g(r) &amp;= \\frac{{1}}{{2\\pi r}}\\,\\frac{{dK(r)}}{{dr}} \\\\[4pt]
          \\text{{bajo CSR:}}\\quad g(r) &amp;= \\frac{{2\\pi r}}{{2\\pi r}} = 1
        \\end{{aligned}}$$
      </div>

      <p>La derivada de K mide cuánto crece K al pasar de r a un r un poco mayor, es decir,
        cuántos vecinos —divididos por λ— aparecen en el anillo que se añade. Dividirla por
        \\(2\\pi r\\), la longitud de la circunferencia de radio r, la pone en la escala de
        CSR: bajo CSR, K es la parábola \\(\\pi r^2\\), su derivada es justo \\(2\\pi r\\) y el
        cociente vale 1 en todo r.</p>

      <p>En un patrón observado la derivada no se puede tomar de la K escalonada: hay que suavizar, y eso
        pide elegir un <strong>ancho de banda</strong>. <code>pcf()</code> usa por defecto un núcleo de
        Epanechnikov con semiancho \\(h = {n(m9['ancho']['stoyan'], 2)}/\\sqrt{{\\lambda}}\\),
        <span data-afirma="c4-m9-03">la regla de Stoyan <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 228–229"></cite></span>:
        {n(m9['ancho']['redwood'], 3)} en las secuoyas y {n(m9['ancho']['bogota_m'], 0)} m en las sedes. Ese h no es lo
        que se suaviza a cada lado de r. <span data-afirma="c4-m9-08">La versión {m9['ancho']['version']} de
        <code>spatstat.explore</code>, la de este capítulo, suaviza en la escala del área del disco y no en la de
        r <cite class="cita" data-ref="baddeley2022spatstatexplore"></cite></span>. Pasada a distancias, la ventana mide unos ±h hacia la mitad del
        recorrido de r, es más estrecha al final y mucho más ancha al principio: en r = 0 mezcla las parejas que
        estén a menos de {n(m9['ancho']['redwood_cero'], 3)} en las secuoyas y a menos de
        {n(m9['ancho']['bogota_cero_m'], 0)} m en las sedes. Otra versión puede dibujar otra curva.</p>

      <p>Cerca de 0 la g es, además, la parte menos fiable: <span data-afirma="c4-m9-04">hay pocas parejas tan cortas, y con
        el estimador clásico, que divide por r, la varianza se va a infinito cuando r tiende a 0 en muchos
        procesos, CSR incluido <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 229"></cite></span>.</p>

{sim('cap4-kg', 'K contra g sobre el mismo patrón',
     'Las dos curvas del mismo dato, cada una dividida por lo que valdría bajo CSR, así que la línea oscura del 1 vale para las dos: mira hasta dónde sigue K separada de su teórica y dónde vuelve g a 1. A distancias más cortas que la pareja más próxima, g puede salir alta sin que haya ninguna pareja: es el suavizado.', 300,
     aria=_ARIA_KG)}

      <p>Sobre las secuoyas, g alcanza {firma(n(m9['redwood']['g_max'], 5))} a una distancia
        de {firma(n(m9['redwood']['r_g_max'], 5))} y ha vuelto a 1 en
        {firma(n(m9['redwood']['r_vuelve_a_1'], 4))}, <strong>mientras K sigue por encima
        de su teórica y no vuelve</strong>. Esa distancia es una estimación del
        <strong>alcance del exceso de parejas</strong>: hasta ahí hay más parejas que bajo CSR.
        No es el diámetro de un grumo, y ni siquiera tiene por qué existir. En un proceso de
        Thomas —grumos de puntos alrededor de centros al azar, aquí con
        {ent(m9['thomas']['kappa'])} centros por unidad de área y una dispersión σ =
        {n(m9['thomas']['sigma'], 2)}— <span data-afirma="c4-m9-05">la g teórica vale {n(m9['thomas']['g'][0], 2)} a una
        distancia σ, {n(m9['thomas']['g'][1], 2)} a 2σ y {n(m9['thomas']['g'][2], 2)} a 4σ: se
        acerca a 1 sin cruzarlo nunca <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 482"></cite></span>. En una curva estimada, el cruce depende además del azar y
        del suavizado. K, en cambio, no sabe decir hasta dónde llega el exceso: se despegó al
        principio y arrastra ese despegue hasta el final.</p>

      <p>Por qué K arrastra se ve en el mapa. La animación de abajo toma un punto de un grupo de
        secuoyas y su disco, y lo lleva hasta \\(r\\) = {n(m9['redwood']['r_vuelve_a_1'], 4)}, donde g ya
        ha vuelto a 1: el disco sigue conteniendo a los vecinos de cerca, porque un disco grande
        contiene a todos los pequeños, y para todo el patrón \\(\\hat{{K}}\\) vale allí todavía
        {firma(n(KS['secuoyas_k_razon_g_vuelve']))} veces \\(\\pi r^2\\), y
        {n(KS['secuoyas_k_razon_final'])} al final del recorrido de r. Después cambia el disco por el
        anillo de esa distancia, que solo ve las parejas que están a ella, y dibuja las de todos los
        puntos, en uno y en otro.</p>

{anim2d_html('cap4-kanillo', 'K contra g: el disco y el anillo',
             'Elige un punto con un clic, con ‹ › o con las flechas; mueve r con el deslizador o arrastrando '
             'el borde del círculo; y cambia entre el disco y el anillo, y de patrón.', 'anillo')}
      <p>La gráfica de la animación pone las dos razones frente a la misma referencia, 1: la del disco,
        \\(\\hat{{K}}/\\pi r^2\\), y la del anillo, g. El anillo que se dibuja va de \\(r\\) −
        {n(KS['h_anillo'], 2)} a \\(r\\) + {n(KS['h_anillo'], 2)} (desde 0 si \\(r\\) es más pequeño), solo para
        ver qué parejas están a esa distancia; la g de la gráfica es la de <code>pcf()</code>, que corrige el borde con el
        mismo peso de traslación —sin él, el anillo de un punto cerca del borde se queda corto— y además cuenta las
        parejas con un núcleo que suaviza, así que lo que hay en un anillo y el valor de g no tienen por qué coincidir.
        Y ninguna de las dos curvas lleva su banda del azar: si una desviación es más que ruido lo dice la envolvente del
        módulo 11, no la animación.</p>

      <p>Antes de mirar Bogotá conviene pasar el simulador de las dos curvas por las células y por los pinos, porque cada
        uno enseña algo que las secuoyas no. En las <strong>células</strong> g se queda pegada
        a 0 en las distancias cortas y no despega de verdad hasta rondar
        {n(m3['cells']['nn_min'], 5)}, que es la distancia de la pareja de células más
        próxima; después sube a {firma(n(m9['cells']['g_max'], 5))} en
        {n(m9['cells']['r_g_max'], 5)}. Ese hueco y ese pico son la regularidad del módulo 3
        vista distancia a distancia, y el «por debajo» de 1 que la definición anunciaba. En los
        <strong>pinos</strong>, los del régimen aleatorio, g cruza el 1 una y otra vez y acaba, en la
        última distancia, en {n(m9['japanesepines']['g_obs'][-1], 5)}: un patrón sin estructura ninguna
        puede quedar lejos de 1 en una distancia suelta, y por eso un valor aislado de g, sin
        saber cuánto lo mueve el azar, no se lee. Las distancias más cortas piden el mismo
        cuidado por otra razón: en las secuoyas no hay ninguna pareja a menos de
        {n(m9['redwood']['sin_parejas']['r_hasta'], 3)}, y sin embargo la g dibujada vale ahí
        entre {n(m9['redwood']['sin_parejas']['g_min'], 2)} y
        {n(m9['redwood']['sin_parejas']['g_max'], 2)}. No son parejas: es el suavizado de
        <code>pcf()</code>, que reparte a los lados lo que cuenta un poco más lejos.</p>

      <p>Sobre las sedes de Bogotá g no tiene pico: vale
        {firma(n(m9['bogota']['g_max'], 5))} en la primera distancia calculada
        —{n(m9['bogota']['r_g_max'], 0)} m— y de ahí en adelante baja, con vaivenes pequeños
        pero sin volver a acercarse a esa altura. Ese máximo en el borde
        izquierdo <strong>no es una escala característica</strong>: es donde empieza a
        mirarse, y la estructura fina que hubiera por debajo no se puede leer ahí, porque el
        suavizado mezcla en ese punto parejas de hasta unos {n(m9['ancho']['bogota_cero_m'], 0)} m.
        Para saber hasta dónde llega el exceso tampoco sirve el otro extremo: en la última distancia,
        {n(m9['bogota']['r'][-1], 0)} m, g vale {n(m9['bogota']['g_obs'][-1], 5)}, y los
        {ent(m9['bogota']['tramo']['nsim'])} patrones de CSR simulados en la misma ventana dan
        ahí entre {n(m9['bogota']['tramo']['sim_ultimo_min'], 3)} y
        {n(m9['bogota']['tramo']['sim_ultimo_max'], 3)}: un valor suelto como ése lo produce
        también el azar. Lo que se puede leer es un <strong>tramo</strong>: entre
        {n(m9['bogota']['tramo']['desde'], 0)} m y el final, la g observada vale en promedio
        {firma(n(m9['bogota']['tramo']['media'], 3))}, y ninguna de las
        {ent(m9['bogota']['tramo']['nsim'])} simulaciones llega a tanto (la mayor,
        {n(m9['bogota']['tramo']['sim_media_max'], 3)}). El tramo se eligió mirando la curva,
        así que esto no es un contraste formal —esos se arman como en el módulo 11—, pero basta
        para decir que todavía hay un exceso de parejas a escala de kilómetros, cosa que K, que
        arrastra, no podía separar.</p>

      <p>Y aquí hay que frenar, porque lo que la curva no puede decir es <em>por qué</em>.
        Puede ser que los colegios se atraigan —que donde hay uno sea más probable que se abra
        otro al lado—, o puede ser que simplemente haya zonas de la ciudad con muchas sedes y
        zonas con pocas, cada una repartida al azar dentro de la suya. Contra CSR las dos
        dejan exactamente esta huella, y nada de lo visto hasta aquí descarta que λ cambie
        sobre Bogotá: una intensidad que cambia a escala de kilómetros produce por sí sola un exceso
        de parejas a escala de kilómetros, sin que ningún colegio atraiga a otro. <span data-afirma="c4-m9-06">Con un solo
        patrón, las dos lecturas <strong>pueden ser imposibles de separar si no se añade un
        supuesto</strong> <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 151–152"></cite></span>: una λ estimada de las mismas sedes se queda con más o con menos
        agrupamiento según cuánto se suavice. El capítulo 5 estima cómo cambia λ y compara contra
        eso, declarando el supuesto. Hasta entonces, lo honesto es llamarlo exceso de parejas, no
        atracción.</p>

      <p>Las dos pestañas de abajo calculan g sobre las secuoyas y, a diferencia de casi todos
        los bloques del capítulo, no llegan a la misma cifra. Es a propósito, y la diferencia
        es la lección.</p>

{TABS_M9}
      <p>La pestaña de Python es aquí la interesante, porque no reproduce a spatstat: calcula la
        g <em>cruda</em>, contando parejas por anillo sin suavizar. Sale más alta y más
        dentada, y esa diferencia es lo que compra el suavizado —a cambio de un ancho de banda
        que hay que elegir, la misma clase de decisión que el capítulo 5 discute para λ—. La cruda
        tampoco corrige el borde y divide por n² en vez de por n(n − 1); la de R sí lo corrige. Con la
        corrección puesta y n(n − 1), el máximo de la cruda subiría de
        {n(m9['redwood_cruda']['g_max'], 3)} a {n(m9['redwood_cruda']['g_max_corregida'], 3)}, así que la
        distancia con <code>pcf()</code> no la explica el borde.</p>

      <h3>Los ocho resúmenes del capítulo, lado a lado</h3>

      <p>Con g se completa la lista de resúmenes del capítulo. Son ocho, repartidos entre los
        módulos 3 y 9, y cada uno mira una cosa distinta. El índice de Clark-Evans (módulo 3) resume
        el patrón entero en una sola cifra. El χ² de cuadrantes (módulos 5 y 6) cuenta puntos
        por celdas y no ve lo que pasa dentro de ellas. G, F y J (módulo 7) ya son curvas de la
        distancia r, pero solo miran al punto más próximo. K y L (módulo 8) cuentan todas las
        parejas hasta r, y por eso arrastran lo que encuentran. Y g mira solo el anillo, y deja
        de arrastrar.</p>

      <p>Todos contestan la misma pregunta —¿se aparta el patrón de CSR, y hacia qué lado?—, y
        no la contestan igual, porque cada uno cuenta otra cosa. La tabla de abajo los pone en
        fila, en ese orden. La segunda columna dice qué cuenta cada uno; la tercera, cuánto
        vale bajo CSR; las dos últimas, hacia dónde se aparta de ese valor un patrón agregado y
        uno regular.</p>

      <table class="tabla-datos" style="position:relative; overflow:visible; width:100%; min-width:44rem;">
        <caption>Los ocho resúmenes, en el orden en que aparecen, leídos contra CSR. Las dos
          últimas columnas dicen hacia dónde se aparta cada uno a la escala de la estructura del
          patrón; a otras distancias puede no apartarse, o apartarse hacia el otro lado.</caption>
        <thead><tr><th scope="col" style="{FIJA}">Resumen</th><th scope="col">Qué cuenta</th>
          <th scope="col">Bajo CSR</th><th scope="col">Si el patrón es agregado</th>
          <th scope="col">Si es regular</th></tr></thead>
        <tbody>
{FILAS_OCHO}        </tbody>
      </table>

      <p>Lo primero que enseña la tabla está en las dos últimas columnas: la agregación no
        mueve a todos hacia arriba. Suben el χ², G, K, L − r y g, que cuentan vecinos o
        desigualdad entre celdas. Bajan R y F, que miden distancias y huecos, y baja J, que
        divide los puntos que todavía no tienen vecino a r o menos por los sitios que todavía
        no tienen ningún punto. Antes de leer hacia dónde se va una curva hay que saber qué
        cuenta, y por eso esa columna va antes que las otras.</p>

      <p>Lo segundo lo dice el pie de la tabla: esas dos columnas describen el desvío a la
        escala de la estructura, no el de cada distancia. En las secuoyas, que son el agregado
        del capítulo, J pasa por encima de 1 en las distancias más cortas que la de su pareja
        de plántulas más próxima, {n(m3['redwood']['nn_min'], 5)}: ahí ningún punto tiene
        todavía vecino, G vale 0 y el cociente solo ve los huecos. En las células, que son las
        regulares, g no se queda por debajo de 1: sube hasta {n(m9['cells']['g_max'], 5)} en
        r = {n(m9['cells']['r_g_max'], 5)}, que es el pico que este módulo ya comentó. Una curva se
        lee entera, no en una sola distancia.</p>

      <p>Lo tercero está en la columna de CSR: solo la referencia de G y F lleva λ dentro. Para
        dibujarla hay que estimar antes la intensidad, y con ella, como enseñó el módulo 1, la
        ventana. Las demás la llevan por dentro —R divide por la distancia que daría la λ del
        patrón, el χ² reparte con ella los esperados, K divide por ella— y por eso su referencia
        es la misma para un patrón denso que para uno ralo. Y J no la necesita en ningún sitio:
        G y F se estiman sin λ —solo su referencia la usa—, y su cociente se compara con 1.</p>

      <p>El panel de abajo pone las seis curvas —G, F, J, K, L − r y g— sobre el mismo patrón,
        cada una en su recuadro —K dividida por π r², porque en sus unidades no se distingue nada a r pequeño—: en color la observada y en oscuro a rayas su referencia bajo
        CSR. Son las curvas de los simuladores de los módulos 7, 8 y 9, juntas. La lectura da
        para cada una la cifra que usaba su módulo: la mediana de G y la de F frente a la de
        CSR, en cuántas distancias queda J por debajo de 1, el mayor desvío de L − r, que
        resume también a K, y el máximo de g con el r en que vuelve a 1.</p>

{sim_paneles('cap4-seis', 'Las seis funciones sobre el mismo patrón',
             'Elige el patrón: cada recuadro dibuja una función en color contra su referencia bajo CSR, en oscuro a rayas.',
             ['G(r) · vecino más próximo', 'F(r) · espacio vacío', 'J(r) = (1 − G) / (1 − F)',
              'K(r) / πr² · el disco', 'L(r) − r · K en la escala de r', 'g(r) · el anillo'],
             aria=_ARIA_SEIS)}
      <p>Conviene empezar por las secuoyas y pasar después a las células, con la tabla al lado, y buscar
        en cada recuadro el tramo en que la curva se separa de la de rayas, y hacia qué lado. Las dos
        salvedades que se comentaron bajo la tabla se ven ahí: la J de las secuoyas arranca por encima de
        1, y la g de las células pasa por encima de 1 en su pico. Después vienen las sedes de
        Bogotá. La mediana de G es {n(_b7['g_mediana'], 2)} m, frente a
        los {n(_b7['csr_mediana'], 2)} de CSR, y la de F, {n(_b7['f_mediana'], 2)}; J queda por
        debajo de 1 en las {ent(_b7['j_nodos'])} distancias dibujadas; L − r llega a
        {n_signo(_b8['desvio_con_signo'], 2)} m, y g no baja de 1 en ninguna distancia calculada. Las dos
        filas de arriba de la tabla dicen lo mismo: R vale
        {n(m3['bogota']['clark_evans'], 5)}, y el χ² rechaza con las {ent(_n_tam)} rejillas del
        módulo 6. Los ocho resúmenes caen del mismo lado, el de la agregación.</p>

      <p>La segunda tabla dice qué ve cada uno, qué no ve y con qué función de R se calcula.</p>

      <table class="tabla-datos" style="position:relative; overflow:visible; width:100%; min-width:40rem;">
        <caption>Lo que aporta cada resumen, su punto ciego y la función de spatstat que lo
          calcula.</caption>
        <thead><tr><th scope="col" style="{FIJA}">Resumen</th><th scope="col">Lo que aporta</th>
          <th scope="col">Lo que no ve</th><th scope="col">En R</th></tr></thead>
        <tbody>
{FILAS_VE}        </tbody>
      </table>

      <p>La última columna lleva un aviso que viene del módulo 7: en la instalación usada para
        este capítulo <code>Fest()</code> devuelve distancias falsas, y <code>Jest()</code> la
        llama por dentro, así que el capítulo rehace las dos a mano. Antes de usarlas en otra instalación
        conviene hacer la comprobación de una línea de ese módulo o compararlas con la cuenta directa,
        como hace su código.</p>

      <p>Y hay tres cosas que ninguna de las ocho dice. La primera es <strong>por qué</strong>
        se aparta el patrón: sobre Bogotá lo explicó este mismo módulo más arriba, porque <span data-afirma="c4-m9-07">una
        intensidad que cambia de una zona a otra puede dejar la misma huella que unos colegios que se
        atraen, y con un solo patrón puede no haber manera de separarlas sin un supuesto <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 151–152"></cite></span>, que es por donde
        empieza el capítulo 5. La segunda es si el desvío es
        mayor que el que produce el azar: los pinos japoneses son compatibles con CSR y su L − r se
        aparta hacia el lado regular, como enseñó el módulo 8, y la manera de medir cuánto se
        mueve el azar es la envolvente del módulo 11. La tercera es cuánto les cambia el borde:
        las seis curvas se estiman dentro de una ventana que corta el patrón. Con los ocho
        resúmenes el patrón ya está descrito; lo que sigue es saber si las curvas son creíbles,
        y la respuesta empieza por el borde de la ventana.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 10 · Efectos de borde
# =====================================================================
_ARIA_BORDES = (
    "Gráfico de línea contra la distancia r, en metros, sobre las sedes de Bogotá: L(r) − r, también en "
    "metros, con cada corrección de borde que esté encendida —sin corregir en naranja continuo, de borde en "
    "morado punteado, de traslación en verde continuo e isotrópica en azul de raya y punto— y el cero de CSR en "
    "oscuro a rayas. Cada botón enciende o apaga una "
    "corrección; de partida van encendidas sin corregir y la de traslación. La lectura da el sesgo máximo "
    "sin corregir y a qué distancia, cuántas piezas y vértices tiene la ventana, cuántas veces más tarda "
    "la isotrópica que la de traslación y las horas que costaría su envolvente.")
MOD10 = cabecera(
    10, "Efectos de borde", "Edge effects",
    "Ver por qué ignorar el borde no añade ruido sino SESGO, en qué dirección y qué "
    "supone corregirlo; y cuánto cuesta sobre una ventana de verdad."
) + f"""      <p>Es la cuarta de las cuatro decisiones: la corrección del borde. Todo lo anterior tiene una
        grieta. Un punto pegado al borde de la ventana puede tener
        vecinos <em>fuera</em>, y lo que no entra en la ventana no se cuenta. <span data-afirma="c4-m10-01">Sin corregir, el
        estimador de K solo puede contar de menos: los vecinos que cuenta están, pero le faltan
        los de fuera <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 214"></cite></span>.</p>

      <div class="key-insight">
        <p style="margin:0;">Por eso ignorar el efecto de borde no añade ruido, <strong>añade
        dirección</strong>: en lo que cuenta vecinos —K, L, g, G y la R de Clark-Evans— empuja
        hacia «más regular de lo que es», si se supone, como hacen las correcciones, que el
        patrón sigue igual fuera de la ventana. Sobre las sedes de Bogotá, la K sin corregir se queda
        hasta un {firma(n(m10['sesgo_max_pct'], 5), ' %')} por debajo de la corregida por
        traslación, y el máximo se alcanza en r = {firma(n(m10['r_sesgo_max'], 0), ' m')},
        porque a r grande casi todos los discos tocan el borde.</p>
      </div>

      <div class="derivacion">
        <button type="button" class="derivacion-boton" aria-expanded="false" aria-controls="der-sesgo-borde">
          <i class="fas fa-square-root-variable" aria-hidden="true"></i>
          <span class="derivacion-texto">Ver cuánto pierde la K sin corregir en un cuadrado</span>
          <i class="fas fa-chevron-down" aria-hidden="true"></i>
        </button>
        <div class="derivacion-panel" id="der-sesgo-borde" hidden>
          <ol class="derivacion-pasos">
            <li>
              <p>Si hay n puntos uniformes en una ventana rectangular W, la media de la K sin corregir,
                \\(|W| \\sum_{{i\\neq j}}\\mathbf{{1}}\\{{d_{{ij}}\\leq r\\}} / [n(n-1)]\\), es |W| por la
                probabilidad de que dos puntos uniformes queden a r o menos. No depende de n porque se
                divide por las n(n − 1) parejas; con \\((n/|W|)^2\\) en el denominador sí dependería.</p>
            </li>
            <li>
              <p>Para calcular esa probabilidad se suma sobre el vector h que separa los dos puntos, y para
                cada h cuenta el área de la ventana que se solapa con su copia desplazada. Multiplicada por
                |W|, queda:</p>
              $$\\mathbb{{E}}[\\hat{{K}}(r)] = \\int_{{\\|h\\|\\leq r}} \\frac{{|W \\cap (W+h)|}}{{|W|}}\\,dh$$
            </li>
            <li>
              <p>En el cuadrado de lado 1 el solape es \\((1-|h_1|)(1-|h_2|)\\), y para r ≤ 1 la integral
                sobre el disco sale en tres términos:</p>
              $$\\mathbb{{E}}[\\hat{{K}}(r)] = \\pi r^2 - \\frac{{8r^3}}{{3}} + \\frac{{r^4}}{{2}}$$
            </li>
          </ol>
          <p class="derivacion-resultado">El primer término es la K de CSR; lo demás es lo que se pierde por el borde. Es negativo para todo r de ese intervalo y su parte relativa, (8r/3 − r²/2)/π, crece con r: a r = {n(m10['sesgo_teorico']['r'][1], 2)} la media es {n(m10['sesgo_teorico']['esperada'][1], 5)} contra πr² = {n(m10['sesgo_teorico']['teorica'][1], 5)}, un {n(m10['sesgo_teorico']['perdida_pct'][1], 1)} % menos. Se comprobó con {ent(m10['sesgo_teorico']['nsim'])} simulaciones de {ent(m10['sesgo_teorico']['n'])} puntos: su media es {n(m10['sesgo_teorico']['simulada'][1], 5)}.</p>
        </div>
      </div>

      <p>En lo que mide huecos el empujón no va hacia el mismo lado. Sobre
        {ent(m10['sin_corregir_csr']['nsim'])} patrones de CSR con λ =
        {ent(m10['sin_corregir_csr']['lambda'])} en el cuadrado unidad, a r =
        {n(m10['sin_corregir_csr']['r'], 2)} y sin corregir, la G media da
        {n(m10['sin_corregir_csr']['g'], 3)} y la F media {n(m10['sin_corregir_csr']['f'], 3)},
        las dos por debajo de la curva teórica, {n(m10['sin_corregir_csr']['teorica'], 3)}.
        En G, quedarse por debajo es parecer regular; en F, según el módulo 7, es parecer
        agregado. J, que divide una cosa por la otra, casi no se mueve:
        {n(m10['sin_corregir_csr']['j'], 3)}.</p>

      <p>Hay tres correcciones clásicas. La de <strong>traslación</strong> y la
        <strong>isotrópica</strong> eligen el peso w<sub>ij</sub> de la fórmula del módulo 8. <span data-afirma="c4-m10-02">La
        primera desplaza la ventana por el vector que une los dos puntos de la pareja y mide
        cuánto se solapa con la original: cuanto menos solape, más pesa la pareja <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 219"></cite></span>, porque parejas
        así tenían más difícil caer dentro. <span data-afirma="c4-m10-03">La isotrópica, de Ripley, traza el círculo centrado
        en uno de los dos puntos que pasa por el otro, y pesa según qué fracción de esa
        circunferencia queda dentro de la ventana <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 216–217"></cite></span>. <span data-afirma="c4-m10-04">La corrección <strong>de borde</strong> hace
        otra cosa y tiene su propia fórmula: solo toma como centros los puntos cuyo disco de
        radio r cabe entero en la ventana, y divide por cuántos son y por la intensidad <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 215; ec. 7.15"></cite></span>.</p>

      <div class="formula">
        $$\\begin{{aligned}} \\hat{{K}}_{{\\text{{borde}}}}(r) &amp;= \\frac{{|W|}}{{n\\,c(r)}} \\\\
          &amp;\\quad\\times \\sum_{{i\\,:\\,b_i > r}}
          \\sum_{{j \\neq i}} \\mathbf{{1}}\\{{d_{{ij}} \\leq r\\}} \\end{{aligned}}$$
      </div>

      <p>Aquí \\(b_i\\) es la distancia del punto \\(i\\) al borde y \\(c(r)\\) cuántos puntos
        cumplen \\({{b_i > r}}\\). Escrita como la del módulo 8, equivale a dar a las parejas de
        esos centros un peso \\({{(n-1)/c(r)}}\\) —en las secuoyas a r =
        {n(m10['borde_formula']['r'], 1)}, con {ent(m10['borde_formula']['centros'])} centros de
        {ent(m10['borde_formula']['n'])}, ese peso es {n(m10['borde_formula']['peso_equivalente'], 2)}—
        y a las demás cero; el peso cambia con r. Es lo que calcula
        <code>Kest(correction = "border")</code>. Las tres corrigen; no las tres cuestan lo
        mismo.</p>

      <p>Las tres correcciones se entienden mejor con una sola pareja. Abajo, dos de los pinos japoneses, A
        y B, separados {n(FIG['pesos']['d'], 3)} lados de la ventana: A está a
        {n(FIG['pesos']['desde_i']['b'], 2)} del borde derecho y B, a {n(FIG['pesos']['desde_j']['b'], 2)}. El
        primer mando elige la corrección y el segundo, cuál de los dos es el centro, el punto desde el que se
        cuenta. El disco negro es el centro, el blanco su vecina, y lo que cada corrección necesita para pesar
        la pareja se dibuja encima: la ventana desplazada y el solape (traslación), la circunferencia que pasa
        por la vecina, gruesa por dentro de la ventana (isotrópica), o el disco de radio d y la zona desde la
        que cabe entero (de borde).</p>

{sim('cap4-pesos', 'El peso de una pareja junto al borde',
     'Elige la corrección y el centro. La lectura da el peso de la pareja y lo que se usa para calcularlo.',
     300, aria=_ARIA_PESOS)}

      <p>La misma pareja pesa {n(1, 0)} sin corregir, {n(FIG['pesos']['peso_traslacion'], 3)} por traslación,
        y por la isotrópica {n(FIG['pesos']['desde_i']['iso']['peso'], 3)} con el centro en A —parte de la
        circunferencia se sale— y {n(FIG['pesos']['desde_j']['iso']['peso'], 3)} con el centro en B, cuya
        circunferencia cabe entera. La de borde, a r = d, no toma a A como centro, porque su disco se sale, y
        a B le da {n(FIG['pesos']['desde_j']['peso_borde'], 3)} = (n − 1)/c(r), con
        c(r) = {ent(FIG['pesos']['m_r'])} de {ent(FIG['pesos']['n'])} centros. Ninguna de las tres dibuja un
        vecino nuevo: suben el peso de las parejas que sí se vieron, suponiendo que fuera de la ventana el
        patrón sigue como dentro.</p>

{sim('cap4-bordes', 'Las tres correcciones, y la que no corrige',
     'Se dibuja L(r) − r, la K pasada a metros y medida desde CSR, con el cero de CSR a rayas. Activa y desactiva cada corrección sobre las sedes y mira cuánto se mueve la curva.', 300,
     aria=_ARIA_BORDES)}

      <p>Enciende a la vez las tres corregidas y la que no corrige. Las tres corregidas no
        coinciden del todo entre sí, pero las tres se despegan de la que no corrige, y cada
        vez más a medida que crece r. En L − r la distancia vertical se lee en metros: a
        {n(FIG['borde_l']['r'], 0)} m, la de traslación marca {n(FIG['borde_l']['traslacion'], 0)} m y la
        sin corregir, {n(FIG['borde_l']['sin'], 0)} m. La de borde se acaba antes que las otras: solo cuenta
        desde sedes que estén a más de r del borde, a 5000 m quedan
        {ent(m10['borde_formula']['centros_bogota'])} y a más de
        {n(m10['borde_formula']['r_sin_centros'], 0)} m no queda ninguna.</p>

      <h3>Las correcciones de G y de F</h3>

      <p>G y F, que miden una distancia por punto o por sitio, se corrigen de dos maneras. <span data-afirma="c4-m10-05">La primera
        descarta: para cada r cuenta solo los puntos, o los sitios, que quedan a más de r del borde,
        porque su disco de radio r cabe entero en la ventana y la respuesta no depende de lo que haya
        fuera <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 288"></cite></span>. Es la <strong>muestra reducida</strong>, la de la F del módulo 7. La segunda no descarta
        ninguno: de un punto cuyo vecino queda más lejos que el borde sabe al menos que su distancia
        verdadera es mayor que la del borde, y aprovecha ese dato a medias, como el análisis de
        supervivencia aprovecha a un paciente que deja el estudio antes del desenlace. <span data-afirma="c4-m10-06">Es el estimador
        de <strong>Kaplan-Meier</strong>, el de la G del módulo 7 <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 289"></cite></span>.</p>

      <h3>Qué supone la corrección: marco de muestreo o frontera real</h3>

      <p><span data-afirma="c4-m10-09">Las tres correcciones de K reparan lo mismo con el mismo supuesto de fondo: que fuera de la
        ventana el patrón sigue como dentro, con la misma intensidad y la misma manera de agruparse <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 218–219"></cite></span>. <span data-afirma="c4-m10-07">La
        isotrópica pide algo más, que el proceso sea isotrópico (módulo 2), porque da por hecho que en la
        parte del círculo que se sale hay lo mismo que en la que se ve, mire hacia donde mire <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 216"></cite></span>. No
        recuperan ninguna vecina concreta: estiman la K de un proceso que seguiría igual más
        allá del borde. <span data-afirma="c4-m10-08">Eso tiene sentido cuando la ventana es un <strong>marco de
        muestreo</strong>, como una parcela de bosque: se dejó de mirar en una línea que trazó
        quien midió, y al otro lado hay árboles que nadie contó <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 143; p. 145"></cite></span>. El perímetro urbano de Bogotá
        es otra cosa: es, en buena parte de su recorrido, una <strong>frontera real</strong>,
        donde la ciudad se acaba y empieza el suelo rural. Y lo que hay al otro lado sí está en
        el dato: son las {firma(ent(m10['frontera']['sedes_fuera']))} sedes que
        <code>ppp()</code> descartó.</p>

      <p>Se pueden comparar dos cuentas hechas igual, con parejas ordenadas cuyo centro es una
        sede de la ventana urbana. Las que <em>añade</em> la corrección son la suma de los pesos
        menos las parejas contadas; las <em>reales</em> son las que unen a esa sede con otra que
        está fuera del perímetro.</p>

      <table class="tabla-datos">
        <caption>Parejas que añade la corrección de traslación y parejas reales con sedes de fuera
          del perímetro urbano.</caption>
        <thead><tr><th scope="col">r</th><th scope="col">Añadidas</th>
          <th scope="col">Reales</th></tr></thead>
        <tbody>
{fila('1 km', firma(ent(m10['frontera']['a_1km']['anadidas'])), firma(ent(m10['frontera']['a_1km']['reales'])))}{fila(n(m10['frontera']['a_rmax']['r'], 0) + ' m', firma(ent(m10['frontera']['a_rmax']['anadidas'])), firma(ent(m10['frontera']['a_rmax']['reales'])))}        </tbody>
      </table>

      <p>A la distancia máxima, la corrección supone
        {n(m10['frontera']['a_rmax']['anadidas_por_sede'], 1)} vecinas más por sede, donde el
        archivo tiene {n(m10['frontera']['a_rmax']['reales_por_sede'], 1)}. La conclusión para
        Bogotá es que <strong>la K corregida no cuenta las vecinas que una sede tiene</strong>:
        es la de una ciudad que siguiera igual más allá de su perímetro. Para saber cuántas
        sedes hay de verdad a una distancia r de una sede, se cuentan sin peso e incluyendo las
        de fuera. Para contrastar contra CSR dentro de la ventana, como hace el módulo 11, la
        corrección no hace trampa, porque la curva observada y las simuladas se corrigen igual.
        Queda un matiz: un {n(m10['frontera']['pct_perimetro_en_limite'], 0)} % del perímetro
        urbano corre a menos de {ent(m10['frontera']['tolerancia_m'])} m del límite del Distrito
        Capital, y al otro lado de ese límite el archivo no pretende traer sedes (tiene
        {ent(m1['dc']['fuera'])}); en esos tramos sí falta
        información, y la cuenta de parejas reales se queda corta.</p>

      <p>En un rectángulo el solape de la traslación tiene una fórmula directa. La ventana urbana de
        Bogotá no es uno: tiene
        {firma(ent(m10['ventana']['piezas']))} piezas,
        {ent(m10['ventana']['agujeros'])} agujeros y
        {firma(ent(m10['ventana']['vertices']))} vértices. Sobre ella, una sola estimación de
        K cuesta esto:</p>

      <table class="tabla-datos">
        <caption>Segundos por estimación de K sobre las sedes, en el computador con que se calculó
          el capítulo ({m10['coste']['medido_en']}). Los tiempos absolutos dependen de la
          máquina; lo que no depende es el orden de magnitud entre ellos.</caption>
        <thead><tr><th scope="col">Corrección</th><th scope="col">Segundos</th>
          <th scope="col">Una envolvente de {ent(m11['nsim'])} simulaciones</th></tr></thead>
        <tbody>
{fila('Sin corregir', n(CORR['none']['segundos'], 2), '—')}{fila('De borde', n(CORR['border']['segundos'], 2), '—')}{fila('De traslación', firma(n(CORR['translate']['segundos'], 2)),
      firma(n(m10['coste']['minutos_envolvente_traslacion'], 1), ' minutos'))}{fila('Isotrópica', firma(n(CORR['isotropic']['segundos'], 2)),
      firma(n(m10['coste']['horas_envolvente_isotropica'], 1), ' horas'))}        </tbody>
      </table>

      <p>La isotrópica cuesta {firma(n(m10['coste']['veces_isotropica_sobre_traslacion'], 0))}
        veces lo que la de traslación, y no puede ser por el número de puntos: las dos
        corrigen el mismo patrón, con las mismas {ent(m1['urbana']['n'])} sedes y las mismas
        parejas. Lo que cambia es el borde: la isotrópica tiene que cortar, pareja a pareja,
        un círculo contra un contorno de {ent(m10['ventana']['vertices'])} vértices. Lo que
        se paga es el borde, no n.</p>

      <p>Por eso este capítulo <strong>precalcula sus envolventes con la corrección de
        traslación</strong> y calcula la isotrópica una sola vez por patrón, para poder
        publicar la diferencia. Es una decisión del analista, que se declara; la tabla de arriba da su
        coste.</p>

      <p>Un último aviso que enlaza con el módulo 7, sobre lo que pasa en r = 0. La fórmula del
        módulo 8 cuenta ahí las parejas a distancia exactamente cero, las sedes coincidentes,
        porque su indicador es \\({{d_{{ij}} \\leq r}}\\). Lo que <code>spatstat</code> entrega en ese
        primer punto de la curva depende de qué corrección se pida y de si se pide sola o con otras:</p>
      <ul>
        <li>la K sin corregir, pedida sola: {firma(n(m10['k_cero_sin_corregir'], 2), ' m²')};</li>
        <li>la de borde, pedida sola: {n(m10['k_cero_borde'], 2)} m²;</li>
        <li>la de traslación, pedida sola, que es la que publica el módulo 8: {ent(m10['k_cero_traslacion'])};</li>
        <li>la sin corregir y la de traslación, pedidas juntas: las dos valen {ent(m10['k_cero_juntas'])}.</li>
      </ul>
      <p>En el punto siguiente de la curva las coincidentes ya están contadas. Por eso el átomo conviene
        contarlo directamente, con las distancias al vecino como en el módulo 7, y no fiarse del primer
        valor de una curva. La G de Kaplan-Meier de aquel módulo es un caso distinto: su cero en r = 0
        es un convenio que <code>spatstat</code> aplica se pida como se pida. Y la F no ve el átomo
        nunca: que dos sedes compartan coordenada no cambia la distancia de un lugar vacío a la sede
        más cercana.</p>

{TABS_M10}
      <p>El bloque de R deja fuera, a propósito, los segundos que tarda cada corrección: no son
        reproducibles: dependen de la máquina. Se anuncia la <em>relación</em>, que es lo que el
        módulo afirma, y se invita a medir los tiempos en la máquina de cada cual. Con el borde
        corregido, las curvas ya son creíbles.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 11 · Envolventes de simulación
# =====================================================================
_e39, _e999 = ESC[39], ESC[999]
_ARIA_ENVOLVENTE = (
    "Gráfico de línea contra la distancia r, en L(r) − r: el 95 % central, en cada r, de las "
    f"{enumera(sorted({ent(m11[k]['nsim']) for k in ('japanesepines', 'redwood', 'bogota')}), 'o')} "
    "simulaciones de CSR, sombreado en gris entre su techo y su suelo, el L(r) − r observado en verde grueso y "
    "el cero de CSR en oscuro a rayas. Los botones eligen el patrón: "
    f"{_botones(['japanesepines', 'redwood', 'bogota'], 'japanesepines')}. La lectura da las "
    "simulaciones, la corrección, si la observada se sale de la banda, el p mínimo posible y qué parte de "
    "las simulaciones de CSR se sale también.")
_ARIA_NSIM = (
    "Gráfico de barras agrupadas, una pareja por número de simulaciones "
    f"—nsim = {enumera(z['nsim'] for z in m11['escala_nsim'])}—: el ancho medio de la banda por defecto, "
    "con nrank = 1, en naranja, y el de la banda con el rango más próximo al 5 %, en verde, con su nivel real "
    "bajo cada pareja y el eje desde cero. Los "
    "botones no cambian el gráfico: resaltan una pareja y apagan las demás. La lectura da, para la "
    "resaltada, el nivel de la banda por defecto, el nrank que daría el 5 %, si lo alcanza y el p mínimo.")

# Dónde se sale la observada de los pinos de la banda del 95 % (auditoría
# R2, V01): un tramo corto, que el precálculo mide en su rejilla fina y ya
# comprueba que el test global no rechaza. La frase da el centro del tramo.
_jp = m11['japanesepines']
if not (_jp['sale'] == 1 and _jp['sale_r_hasta'] - _jp['sale_r_desde'] < 0.02):
    sys.exit(f"PARADO: el módulo 11 dice que la observada de los pinos se sale de la banda "
             f"en un tramo corto; el precálculo dice {_jp['sale_r_desde']}–{_jp['sale_r_hasta']}")
_jp_sale = (_jp['sale_r_desde'] + _jp['sale_r_hasta']) / 2
# «No es ruido» y «menos de medio punto»: lo que la frase dice de la medición del nivel (R4).
_nv = m11['nivel']
if not (_nv['dif_en_ee'] > 3 and 0 < _nv['nominal_pct'] - _nv['libre_pct'] < 0.5
        and abs(_nv['fijo_pct'] - _nv['nominal_pct']) < 2 * _nv['ee_fijo_pct']):
    sys.exit(f"PARADO: el módulo 11 describe el nivel del DCLF con n libre y con n fijo; el precálculo dice {_nv}")
MOD11 = cabecera(
    11, "Envolventes de simulación", "Simulation envelopes",
    "Construir la banda de referencia que hace interpretable una curva, y saber "
    "exactamente qué NO dice el p-valor que se lee de ella."
) + f"""      <p>El módulo 4 dejó el problema planteado: una curva observada no se puede juzgar sin
        saber cuánto se mueve el azar. La solución es simular. Se generan
        {firma(ent(m11['nsim']))} patrones de CSR con la misma intensidad y la misma
        ventana, se calcula K para cada uno y, en cada r, se dibuja la banda que deja dentro
        el 95 % central de las simuladas. La lectura que tienta es inmediata: si la observada
        se sale de la banda, hay algo que CSR no explica.</p>

      <p>Es la herramienta estándar, y esa lectura, tal cual, está mal. Este módulo existe
        sobre todo para decir por qué, y el recuadro de más abajo mide cuánto.</p>

      <p>La figura se dibuja en L(r) − r y no en K, porque en K la curva y la banda se confunden a r pequeño.
        <span data-afirma="c4-m11-04">L crece con K, así que una curva que está por debajo de otra en K también lo está en L <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 392"></cite></span>: la banda que
        se dibuja es la de K transformada, y en cada r el veredicto es exactamente el mismo. (Recalcular los
        cuantiles sobre L − r en vez de transformarlos, que interpola entre otros valores, apartaría la banda
        como mucho {sci(FIG['lmr']['bogota']['dif_cuantil_max'], 'm')} en Bogotá y no cambiaría el veredicto
        en ningún r.) El test global del final del módulo sigue calculándose sobre K.</p>

{sim('cap4-envolvente', 'La envolvente y la curva observada',
     'Elige el patrón: la banda es, en cada r, el 95 % central de las simulaciones de CSR; la línea verde gruesa, el dato, y la de rayas, el cero de CSR.', 300,
     aria=_ARIA_ENVOLVENTE)}

      <div class="key-insight">
        <p style="margin:0;"><span data-afirma="c4-m11-05">La banda puntual es una banda de <strong>aceptación</strong> (de no rechazo)
        al 95 % <strong>para cada r por separado</strong>: reúne los valores que a esa distancia no se tendrían
        por distintos de CSR. No es un intervalo de confianza, que se centraría en la K estimada y diría con
        cuánta precisión se conoce la verdadera <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 208"></cite></span>. <span data-afirma="c4-m11-06">Mirar la curva entera y decir «se sale en algún sitio, luego
        p &lt; 0.05» es hacer {ent(m11['tasa_salida_bogota']['nodos_r'])} contrastes relacionados
        entre sí, uno por cada r evaluado, y quedarse con el peor <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 392"></cite></span>. ¿Cuánto
        importa? Se mide: de las {ent(m11['tasa_salida_bogota']['nsim'])} simulaciones de CSR
        <em>puro</em> usadas para construir la banda de las sedes,
        {firma(ent(m11['tasa_salida_bogota']['fuera']))} —el
        {firma(n(m11['tasa_salida_bogota']['pct'], 5), ' %')}— se salen de ella en algún r.
        Todas eran nulas por construcción.</p>
      </div>

      <p>La trampa se ve armando la banda. Abajo, las simulaciones de CSR de los pinos japoneses se van
        acumulando: cada línea tenue es un patrón de azar puro, la zona gris va, en cada r, del cuantil 2.5 al
        97.5 de las simulaciones acumuladas, la verde es la observada y la morada, de raya y punto, una simulación de
        CSR escogida porque se sale de la banda en algún r. El mando elige cuántas se acumulan.</p>

{sim('cap4-formacion', 'La envolvente se forma',
     'Elige cuántas simulaciones se acumulan. La lectura da cuántas de ellas, todas de CSR, se salen de su propia banda en algún r.',
     320, aria=_ARIA_FORMACION)}

      <p>En un r suelto, la banda deja fuera muy pocas curvas: con
        {ent(FIG['envolvente']['bandas'][3]['k'])} simulaciones, como mucho
        {ent(FIG['envolvente']['bandas'][3]['en_un_r'])}, el
        {n(FIG['envolvente']['bandas'][3]['en_un_r_pct'], 1)} %. Con
        {ent(FIG['envolvente']['bandas'][0]['k'])} no se puede afinar tanto: los cuantiles dejan fuera la más alta
        y la más baja, que ya son el {n(FIG['envolvente']['bandas'][0]['en_un_r_pct'], 1)} %. Pero en cada r se salen
        curvas distintas, y una curva entera tiene muchas oportunidades: con
        {ent(FIG['envolvente']['bandas'][0]['k'])} simulaciones, {ent(FIG['envolvente']['bandas'][0]['fuera'])} se
        salen en algún r; con {ent(FIG['envolvente']['bandas'][3]['k'])},
        {ent(FIG['envolvente']['bandas'][3]['fuera'])}
        ({n(FIG['envolvente']['bandas'][3]['pct'], 1)} %). La morada es una de ellas, y es azar puro. El 95 % es
        un nivel para cada r, el puntual; el nivel de la curva entera, el global, no lo controla la banda.</p>

      <p>El {n(m11['tasa_salida_bogota']['pct'], 1)} % de Bogotá tampoco es cosa de Bogotá. Las simulaciones de las secuoyas se salen
        de su banda un {n(m11['redwood']['tasa_salida']['pct'], 5)} % de las veces, y las de
        los pinos, un {n(m11['japanesepines']['tasa_salida']['pct'], 5)} %. Tres patrones sin
        nada en común —{ent(m3['redwood']['n'])} plántulas y {ent(m3['japanesepines']['n'])}
        pinos en un cuadrado, {ent(m1['urbana']['n'])} sedes en una ventana de
        {ent(m10['ventana']['piezas'])} piezas— y casi la misma tasa. La pone sobre todo el
        procedimiento, no el dato: mirar {ent(m11['tasa_salida_bogota']['nodos_r'])}
        distancias con una banda al 95 % en cada una. En los pinos, que el test global de abajo
        no rechaza (p = {n(m11['test_global']['dclf_japanesepines_p'], 5)}), la curva observada
        se sale de esa misma banda del 95 % en un tramo corto, cerca de
        r = {n(_jp_sale, 2)} —por tan poco que en la figura casi no se distingue: lo dice la
        fila «¿se sale la observada?» del simulador—, igual que la mitad de sus propias
        simulaciones nulas se sale en algún r.</p>

      <p>La salida correcta es un <strong>test de desviación global</strong>, que resume la
        curva entera en un número antes de compararla. <span data-afirma="c4-m11-07">El de Diggle-Cressie-Loosmore-Ford
        (DCLF) integra a lo largo de r el cuadrado de la separación entre la curva observada
        y la de referencia —contra CSR, <code>dclf.test()</code> usa la teórica
        \\(\\pi r^2\\) y no la media de las simuladas—; el MAD —máxima desviación absoluta— se queda con la
        mayor de esas separaciones <cite class="cita" data-ref="baddeley2015spatial" data-loc="pp. 392–394"></cite> <cite class="cita" data-ref="baddeley2022spatstatexplore"></cite></span>. Sobre las sedes, el DCLF da
        p = {firma(n(m11['test_global']['dclf_bogota_p'], 5))} y el MAD, {n(m11['test_global']['mad_bogota_p'], 5)}; sobre los pinos japoneses,
        {n(m11['test_global']['dclf_japanesepines_p'], 5)} y
        {n(m11['test_global']['mad_japanesepines_p'], 5)}.</p>

      <p><span data-afirma="c4-m11-08">El test global obliga a dos decisiones que la banda escondía: <strong>qué
        estadístico</strong> —el DCLF o el MAD, que no miden lo mismo— y <strong>sobre qué
        intervalo de r</strong> se calcula, porque la separación se integra o se maximiza
        entre dos distancias que alguien elige <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 408"></cite></span>. Aquí las dos versiones coinciden en lo que
        dicen; no tienen por qué, y por eso las dos elecciones se declaran. En las células (<code>cells</code>) se ve:
        sin cambiar el patrón ni sus
        {ent(S['m11_celulas']['nsim'])} simulaciones, el DCLF sobre K da
        p = {n(S['m11_celulas']['dclf_K_completo'], 5)} con todo el intervalo de r,
        {n(S['m11_celulas']['dclf_K_corto'], 5)} si se acorta a las distancias cortas
        y {n(S['m11_celulas']['dclf_L'], 5)} si se calcula sobre L en vez de sobre K. De no
        rechazar a rechazar al máximo, solo por dos elecciones.</p>

      <h3>Qué hipótesis se está simulando</h3>

      <p>Las simulaciones se hacen «con la misma intensidad», y eso esconde algo. La λ de la nula no se conoce: se estima del propio patrón,
        \\(n/|W|\\), y cada simulación saca además su propio número de puntos. CSR con λ estimada no es una
        hipótesis que fije del todo el proceso —se llama <strong>compuesta</strong>—, y entonces
        <span data-afirma="c4-m11-01">el contraste de Monte Carlo no es exacto: en rigor no tiene el nivel que
        anuncia, y suele ser <strong>conservador</strong>, es decir, rechaza CSR menos veces de lo que dice
        <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 388"></cite></span>. El remedio es simular con el mismo número de puntos que el dato,
        <code>envelope(..., fix.n = TRUE)</code>: <span data-afirma="c4-m11-02">dado n, las posiciones no
        dependen de λ, y el contraste condicionado a n sí es exacto <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 390"></cite></span>.</p>

      <p>Cuánto pesa se puede medir. Se generaron {ent(m11['nivel']['replicas'])} patrones de CSR del tamaño
        de los pinos japoneses ({ent(m11['nivel']['n'])} puntos en promedio) y a cada uno se le pasó el test
        DCLF al {n(m11['nivel']['nominal_pct'], 0)} %, con {ent(m11['nivel']['nsim'])}
        simulaciones, de las dos maneras. Con n libre rechaza CSR el
        {firma(n(m11['nivel']['libre_pct'], 2), ' %')} de las veces; con n fijo, el
        {firma(n(m11['nivel']['fijo_pct'], 2), ' %')} (el error de Monte Carlo de cada cifra es de
        {n(m11['nivel']['ee_libre_pct'], 2)} puntos, y el de su diferencia, que compara los mismos patrones,
        de {n(m11['nivel']['ee_dif_pct'], 2)}). La diferencia va en la dirección anunciada y
        no es ruido —{n(m11['nivel']['dif_en_ee'], 1)} veces su error—, pero aquí es pequeña: con λ estimada el test pierde menos de medio
        punto de su nivel. <span data-afirma="c4-m11-03">Con otros modelos y pocos datos el efecto
        puede ser severo <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 388"></cite></span>. Para leer un «no se rechaza» obtenido con n libre:
        el p publicado puede ser algo mayor que el verdadero, así que el test es un poco menos sensible de lo
        que anuncia; y, con cualquiera de las dos maneras, no rechazar no demuestra que el patrón sea CSR. Las
        envolventes y los contrastes DCLF y MAD de este capítulo simulan con n libre, <span data-afirma="c4-m11-12">que es lo que hace
        <code>envelope()</code> por defecto <cite class="cita" data-ref="baddeley2022spatstatexplore"></cite></span>.</p>

      <p>Queda el otro malentendido, el de cuántas simulaciones hacen falta. La respuesta
        empieza por una cifra que sorprende: con {ent(m11['nsim'])} simulaciones el p-valor
        más pequeño que existe es {firma(n(m11['p_minimo'], 5))}, y no hay separación de la
        curva que lo baje. Es exactamente el p que el DCLF daba sobre Bogotá: la curva
        observada quedó más lejos que todas las simulaciones, y el p ya no podía bajar más. El
        p-valor mínimo es 1/(nsim+1) —nsim es el número de simulaciones— y no es una
        convención: es aritmética.</p>

      <p>Y aquí está la trampa que casi todo el mundo pisa. <span data-afirma="c4-m11-09">La banda que <code>envelope()</code>
        dibuja por defecto es el <em>mínimo y el máximo</em> de las simulaciones <cite class="cita" data-ref="baddeley2022spatstatexplore"></cite></span>. La del
        simulador de arriba no es esa: es la del 95 % en cada r, la misma contra la que se
        midió el {n(m11['tasa_salida_bogota']['pct'], 1)} %. En general
        se puede tomar la k-ésima más baja y la k-ésima más alta en vez de los extremos: ese k
        es el <strong>rango</strong> —el argumento <code>nrank</code>—, y <span data-afirma="c4-m11-11">con rango k el nivel
        puntual de la banda es 2k/(nsim+1) <cite class="cita" data-ref="baddeley2022spatstatexplore"></cite></span>. <span data-afirma="c4-m11-10">Por defecto k vale 1, así que el nivel vale
        2/(nsim+1) <cite class="cita" data-ref="baddeley2015spatial" data-loc="p. 391; p. 397"></cite></span>. Con {ent(_e39['nsim'])} simulaciones eso es un contraste con nivel nominal de
        {n(_e39['nivel_defecto'], 5)}; con {ent(_e999['nsim'])}, de
        {n(_e999['nivel_defecto'], 5)}. <strong>Subir nsim sin tocar nada más no afina la
        misma banda: cambia de contraste</strong>, y por eso la banda se ENSANCHA
        —{n(m11['escala_resumen']['veces_defecto'], 5)} veces de {ent(ESC[19]['nsim'])} a {ent(_e999['nsim'])} simulaciones— en vez
        de estrecharse.</p>

      <p>Si se mantiene el nivel en el 5 %, que exige subir el rango con nsim, lo que se gana
        con más simulaciones es sobre todo una banda que <strong>deja de temblar</strong>;
        suele salir también algo más estrecha, pero no siempre. Con {ent(m11['semillas']['n'])} semillas distintas sobre los pinos,
        el ancho medio de la banda del 5 % va de {firma(n(m11['semillas']['fijo39_min'], 3))} a
        {firma(n(m11['semillas']['fijo39_max'], 3))} con {ent(_e39['nsim'])} simulaciones, y de
        {firma(n(m11['semillas']['fijo999_min'], 3))} a
        {firma(n(m11['semillas']['fijo999_max'], 3))} con {ent(_e999['nsim'])}. En
        {ent(m11['semillas']['estrecha'])} de las {ent(m11['semillas']['n'])} semillas la de
        {ent(_e999['nsim'])} sale más estrecha que la de {ent(_e39['nsim'])}, y en las demás
        más ancha. La banda por defecto, en cambio,
        se ensancha en las {ent(m11['semillas']['n'])}, entre
        {n(m11['semillas']['veces_defecto_min'], 2)} y
        {n(m11['semillas']['veces_defecto_max'], 2)} veces de {ent(ESC[19]['nsim'])} a
        {ent(_e999['nsim'])}. En las otras dos columnas del gráfico el 5 % <strong>no se
        alcanza</strong>: con {ent(ESC[19]['nsim'])} simulaciones el rango que haría falta es
        {n(ESC[19]['nrank_para_5pct'], 5)}, y los rangos son enteros. Con
        {ent(ESC[99]['nsim'])} tampoco: haría falta {n(ESC[99]['nrank_para_5pct'], 5)}, y hay
        que conformarse con rango {ent(ESC[99]['nrank_usado'])} y un contraste al
        {n(ESC[99]['nivel_real'], 5)}.</p>

{sim('cap4-nsim', 'Cuántas simulaciones, y a qué nivel',
     'Con la K de los pinos japoneses y una sola semilla. Cada pareja de barras es un número de simulaciones; el mando resalta una y la lee. En naranja, la banda por defecto; en verde, la del rango más próximo al 5 %, cuyo nivel real va bajo cada pareja.', 300,
     aria=_ARIA_NSIM)}

      <p>Con los cuatro valores, la naranja se ensancha de punta a punta. La verde no es
        comparable en las cuatro parejas, porque solo en dos está al 5 %, y es una sola semilla:
        su ancho suelto no prueba que más simulaciones estrechen la banda. Elegir nsim no es
        solo elegir precisión, es elegir qué contrastes existen.</p>

{TABS_M11}
      <p>La última línea del bloque de R muestra que el test global <strong>reutiliza las mismas
        simulaciones</strong> que la banda —el bloque lo hace con {ent(_e39['nsim'])} y no hacen falta otras
        tantas—, y esa es la razón práctica de que no haya excusa para leer la banda entera
        como si fuera un contraste: el contraste correcto ya está pagado. También se ve qué p da
        para los pinos: no es el {n(m11['test_global']['dclf_japanesepines_p'], 5)} de arriba,
        porque el bloque usa {ent(_e39['nsim'])} simulaciones y las cifras de arriba,
        {ent(_e999['nsim'])}. Con {ent(_e39['nsim'])}, el p solo puede valer múltiplos de
        {n(_e39['p_minimo'], 5)}; es la aritmética del p mínimo, aplicada a todos los demás
        valores.</p>

      <p>La pestaña de Python repite a mano la medición del recuadro —cuántas simulaciones de
        CSR puro se salen de su propia banda— sobre el cuadrado unidad y con muchas menos
        distancias. Sale una fracción menor —mira menos distancias y otro patrón—, pero ni de
        lejos el 5 %. Con esto están las cuatro decisiones del
        módulo 1 —ventana, referencia, escala y corrección del borde—, y lo que queda es usarlas.</p>

      <p>Antes de cerrar, un segundo bloque intermedio: ahora casi todo se responde mirando una curva.</p>

{quiz_html('cap4-curvas', 'Leer las curvas',
           'Otro bloque intermedio: @@N_CURVAS@@ preguntas de los módulos @@M_CURVAS@@, cada una con su figura. Si fallas una, vuelve al módulo que la cubre.')}
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 12 · Autoevaluación y ejercicios guiados
# =====================================================================
def valor_paso(v):
    """El valor de un paso de solución, formateado como el resto del capítulo.

    POR QUÉ AQUÍ Y NO EN R. `genera_soluciones.R` redondea a diez decimales
    con `r10()` y hace bien: el JSON es el precálculo, y el auditor numérico
    lo compara con esa precisión. Lo que estaba mal era volcarlo CRUDO a la
    página: el estudiante leía «Área urbana (km²) 370.0898165101» en un
    capítulo cuya regla de publicación son cinco decimales, y «2107» donde la
    prosa escribe «2 107». Lo destapó la revisión del 2026-09-08 (A.30.11).

    Y no rompe la comprobación de `audita_texto_base.soluciones()`, que es lo
    que había que mirar antes de tocar nada: esa comprobación **lee los
    decimales de la celda** y exige que el valor del JSON redondeado a esos
    mismos coincida, en vez de asumir una tolerancia. Publicar con cinco es
    una promesa que sabe verificar; los millares se los quita antes de
    interpretar el número, incluido el fino.
    """
    if isinstance(v, bool):
        return "sí" if v else "no"
    if isinstance(v, int):
        return ent(v)
    if isinstance(v, float):
        # Un flotante que es un entero se publica como entero: escribir
        # «513.00000» donde hay un conteo es la clase de cifra que
        # `mide_punto_ciego.py` señaló como peor protegida, pero al revés.
        # El menos tipográfico, como en el resto del capítulo. La
        # comprobación de `audita_texto_base` lo convierte a «-» antes de
        # interpretar el número, así que esto no la estorba.
        return (ent(v) if float(v).is_integer()
                else n(v, 5).replace("-", "\u2212"))
    return str(v)


def esc_celda(t):
    """El rótulo de un paso, escapado antes de entrar en el `<th>`.

    Los rótulos vienen de `genera_soluciones.R` y se volcaban crudos. Uno
    traía `r <= 20 % del rango`: se renderiza bien por pura suerte —el
    tokenizador de HTML5 no abre etiqueta con `<` seguido de un carácter que
    no es letra— y bastaba un rótulo que empezara por `<a` para partir la
    tabla. El rótulo ya dice `≤`; esto es el cinturón.
    """
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _codigo(texto):
    """El texto de un ejercicio, escapado, con sus `trozos de código` marcados como código."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", _html.escape(texto, quote=False))


# Las tablas de los ejercicios, con la receta del capítulo 3: el rótulo parte renglón y queda fijo, y una celda de
# frase o de lista parte en vez de ensanchar la tabla en el teléfono.
TABLA_EJERCICIO = ('<table class="tabla-ejercicio" style="position:relative; overflow:visible; width:100%;">')


def fila_ejercicio(paso, valor):
    return ('                <tr><th scope="row" style="position:sticky; left:0; z-index:1; max-width:none;">'
            f'<span style="display:block;">{esc_celda(paso)}</span></th>'
            f'<td><span style="display:block; max-width:44cqw;">{valor_paso(valor)}</span></td></tr>\n')


# Cada ejercicio dice de qué archivos sale, con su enlace. El 8 no lee ninguno: sus seis puntos van en el enunciado.
_DATOS_EJ = {
    1: ("sedes", "urbana", "dc"),
    2: ("sedes", "urbana", "dc"),
    3: ("sedes", "urbana"),
    4: ("regimenes",),
    5: ("sedes", "urbana"),
    6: ("regimenes",),
    7: ("sedes", "urbana"),
    8: (),
    9: ("regimenes",),
    10: ("sedes", "urbana", "dc"),
    11: ("regimenes",),
}


def _datos_ejercicio(k):
    fs = _DATOS_EJ[k]
    texto = ("Datos: " + enumera([enlace_datos(c) for c in fs]) + ", en <code>entrega/datos/</code>." if fs
             else "Datos: los seis puntos van en el enunciado; no hace falta ningún archivo.")
    return f'          <p class="text-sm ejercicio-datos" style="margin:0.25rem 0 0.5rem;">{texto}</p>\n'


def ejercicio(k, e, codigo):
    """El marcado de la CASA, no uno inventado.

    `cuenta_sitio.py` cuenta los ejercicios por `.ejercicio-guiado` y el
    desplegable se cablea por `.ejercicio-boton`; inventarse selectores
    deja un capítulo que se ve perfecto, con cero ejercicios contados y
    los botones muertos, sin un solo error en consola (A.13).

    R5 · T5.2: cada ejercicio dice de qué módulo es (`modulos`, que escribe R), trae una pista y, detrás de la
    lectura, el código en R y en Python que da las cifras de la tabla.
    """
    pasos = "".join(fila_ejercicio(p["paso"], p["valor"]) for p in e["pasos"])
    mods = e["modulos"] if isinstance(e["modulos"], list) else [e["modulos"]]
    de = f"{'Módulo' if len(mods) == 1 else 'Módulos'} {enumera([str(m) for m in mods])}"
    regla = ('<style>table.tabla-ejercicio.tabla-ejercicio > * > tr > * { padding: 0.5rem 0.4rem; }</style>\n'
             if k == 1 else "")
    return f"""
        <div class="ejercicio-guiado">
          <p class="ejercicio-enunciado"><span class="ejercicio-numero">{k}.</span><strong>{e['titulo']}{'' if e['titulo'].endswith(('?', '!')) else '.'}</strong>
            <span class="ejercicio-modulo text-sm">({de}.)</span>
            {_codigo(e['enunciado'])}</p>
{_datos_ejercicio(k)}          <div class="ejercicio-acciones">
            <button type="button" class="ejercicio-boton" aria-expanded="false" aria-controls="cap4-e{k}-pista">
              <i class="fas fa-lightbulb" aria-hidden="true"></i> Pista <i class="fas fa-chevron-down" aria-hidden="true"></i>
            </button>
            <button type="button" class="ejercicio-boton" aria-expanded="false" aria-controls="cap4-e{k}-sol">
              <i class="fas fa-key" aria-hidden="true"></i> Solución <i class="fas fa-chevron-down" aria-hidden="true"></i>
            </button>
          </div>
          <div class="ejercicio-panel pista" id="cap4-e{k}-pista" hidden>
            <p style="margin:0;">{_codigo(e['pista'])}</p>
          </div>
          <div class="ejercicio-panel solucion" id="cap4-e{k}-sol" hidden>
            {regla}{TABLA_EJERCICIO}
              <caption>Los pasos de la solución, calculados en R.</caption>
              <thead><tr><th scope="col" style="position:sticky; left:0; z-index:2;">Paso</th><th scope="col">Valor</th></tr></thead>
              <tbody>
{pasos}              </tbody>
            </table>
            <p class="ejercicio-lectura">{_codigo(e['lectura'])}</p>
{codigo}          </div>
        </div>
"""


# ---------------------------------------------------------------------
# R5 · T5.2: el código de cada ejercicio
# ---------------------------------------------------------------------
# Cada solución lleva, detrás de su lectura, el código que da las cifras de su tabla, en R y en Python. El de R
# hace las mismas operaciones que `genera_soluciones.R`, con la misma semilla, y sus `#>` son campos del JSON de
# soluciones: `verifica_bloques.py` los ejecuta y los contrasta, también con `--fuera`, que corre cada bloque solo
# y exige cada línea `#>` literal. Python anuncia solo lo que no depende de su generador de números aleatorios.
if S["m3_borde"]["donnelly_en_bogota"]:
    sys.exit("PARADO: el módulo 3 dice que `clarkevans()` no devuelve la corrección de Donnelly en Bogotá, y sí")


def codigo_ejercicio(etiqueta, r_code, py_code, **campos):
    def rellena(s):
        for k, v in campos.items():
            s = s.replace(f"«{k}»", str(v))
        if "«" in s:
            sys.exit(f"PARADO: queda un campo sin rellenar en el código de «{etiqueta}»: "
                     f"{s[s.index('«'):s.index('«') + 30]!r}")
        return _html.escape(s.strip("\n"), quote=False)
    return tabs(etiqueta, rellena(r_code), rellena(py_code))


def _dec(x, d):
    return f"{float(x):.{d}f}"


_SOL = {k: S[f"e{k}"]["solucion"] for k in range(1, 12)}
CODIGO = {}

# --- E1 -----------------------------------------------------------------
_s = _SOL[1]
_v = [(_s[k]["n"], _dec(_s[k]["area_km2"], 2), _dec(_s[k]["lambda_km2"], 4)) for k in ("urbana", "distrito", "convexa")]
_c = {f"{a}{i}": v for i, fila_v in enumerate(_v) for a, v in zip(("n", "a", "l"), fila_v)}
_c.update(raz=_dec(_s["razon_area"], 4), fuera=_dec(_s["fuera_dc_km2"], 2),
          est=_s["establecimientos"], le=_dec(_s["lambda_est_km2"], 4))
_A = """#> urbana: n = «n0»  area = «a0» km2  lambda = «l0»
#> distrito: n = «n1»  area = «a1» km2  lambda = «l1»
#> convexa: n = «n2»  area = «a2» km2  lambda = «l2»
"""
_B = """#> establecimientos en el perimetro: «est»  por km2: «le»
#> envolvente entre Distrito: «raz»  fuera del Distrito: «fuera» km2"""
CODIGO[1] = codigo_ejercicio(
    "El ejercicio 1: la intensidad de las sedes oficiales en tres ventanas",
    r"""
library(sf); library(spatstat)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
ofi <- st_coordinates(sedes[sedes$sector == "Oficial", ])
ventana <- function(f) as.owin(st_geometry(st_read(f, quiet = TRUE)))
W <- list(urbana   = ventana("entrega/datos/cap4_ventana_urbana.gpkg"),
          distrito = ventana("entrega/datos/cap4_ventana_dc.gpkg"),
          convexa  = convexhull.xy(ofi[, 1], ofi[, 2]))
for (nm in names(W)) {
  n <- sum(inside.owin(ofi[, 1], ofi[, 2], W[[nm]]))
  A <- area.owin(W[[nm]]) / 1e6
  cat(sprintf("%s: n = %d  area = %.2f km2  lambda = %.4f\n", nm, n, A, n / A))
}
""" + _A + r"""d <- sedes[sedes$sector == "Oficial", ]
est <- length(unique(d$dane_est[inside.owin(ofi[, 1], ofi[, 2], W$urbana)]))
cat(sprintf("establecimientos en el perimetro: %d  por km2: %.4f\n", est, est / (area.owin(W$urbana) / 1e6)))
fuera <- area.owin(W$convexa) - area.owin(intersect.owin(W$convexa, W$distrito))
cat(sprintf("envolvente entre Distrito: %.4f  fuera del Distrito: %.2f km2\n",
            area.owin(W$convexa) / area.owin(W$distrito), fuera / 1e6))
""" + _B,
    r"""
import geopandas as gpd, shapely

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
pts = sedes[sedes.sector == "Oficial"].geometry.values
W = {"urbana": gpd.read_file("entrega/datos/cap4_ventana_urbana.gpkg").union_all(),
     "distrito": gpd.read_file("entrega/datos/cap4_ventana_dc.gpkg").union_all(),
     "convexa": shapely.MultiPoint(list(pts)).convex_hull}
for nombre, w in W.items():
    n = int(shapely.intersects(w, pts).sum())
    A = w.area / 1e6
    print(f"{nombre}: n = {n}  area = {A:.2f} km2  lambda = {n / A:.4f}")
""" + _A + r"""d = sedes[sedes.sector == "Oficial"]
est = d.dane_est[shapely.intersects(W["urbana"], pts)].nunique()
print(f"establecimientos en el perimetro: {est}  por km2: {est / (W['urbana'].area / 1e6):.4f}")
fuera = W["convexa"].difference(W["distrito"]).area
print(f"envolvente entre Distrito: {W['convexa'].area / W['distrito'].area:.4f}  "
      f"fuera del Distrito: {fuera / 1e6:.2f} km2")
""" + _B, **_c)

# --- E2 -----------------------------------------------------------------
_s = _SOL[2]
_c = {}
for i in range(3):
    _c.update({f"n{i}": _s["n"][i], f"a{i}": _dec(_s["area_km2"][i], 2), f"l{i}": _dec(_s["lambda_km2"][i], 4)})
_c.update(coc=_dec(_s["lambda_km2"][0] / _s["lambda_km2"][1], 1), eu=_dec(_s["esperadas"][0], 1),
          er=_dec(_s["esperadas"][1], 1), obs=" ".join(str(v) for v in _s["observadas_celda"]),
          esp=" ".join(_dec(v, 1) for v in _s["esperadas_celda"]), ind=_dec(_s["indice"], 2),
          ref=_dec(_s["referencia"], 2), chi=_dec(_s["chi2"], 2), p=f"{_s['p_valor']:.1e}")
_A = """#> urbano: n = «n0»  area = «a0» km2  lambda = «l0»
#> resto: n = «n1»  area = «a1» km2  lambda = «l1»
#> distrito: n = «n2»  area = «a2» km2  lambda = «l2»
#> cociente urbano/resto: «coc»
#> esperadas con una sola lambda: urbano «eu»  resto «er»
"""
_B = """#> observadas por celda: «obs»
#> esperadas por celda: «esp»
#> indice de dispersion: «ind»  referencia: «ref»
#> chi2 = «chi»  p = «p»"""
CODIGO[2] = codigo_ejercicio(
    "El ejercicio 2: la intensidad por partes y el test de cuadrantes",
    r"""
library(sf); library(spatstat)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
ofi <- st_coordinates(sedes[sedes$sector == "Oficial", ])
ventana <- function(f) as.owin(st_geometry(st_read(f, quiet = TRUE)))
urb <- ventana("entrega/datos/cap4_ventana_urbana.gpkg")
dc  <- ventana("entrega/datos/cap4_ventana_dc.gpkg")
en_u <- inside.owin(ofi[, 1], ofi[, 2], urb); en_d <- inside.owin(ofi[, 1], ofi[, 2], dc)
Au <- area.owin(urb) / 1e6; Ad <- area.owin(dc) / 1e6
n <- c(urbano = sum(en_u), resto = sum(en_d) - sum(en_u), distrito = sum(en_d))
A <- c(urbano = Au, resto = Ad - Au, distrito = Ad)
cat(sprintf("%s: n = %d  area = %.2f km2  lambda = %.4f\n", names(n), n, A, n / A), sep = "")
cat(sprintf("cociente urbano/resto: %.1f\n", (n[[1]] / A[[1]]) / (n[[2]] / A[[2]])))
cat(sprintf("esperadas con una sola lambda: urbano %.1f  resto %.1f\n",
            n[[3]] * A[[1]] / Ad, n[[3]] * A[[2]] / Ad))
""" + _A + r"""p <- ppp(ofi[en_u, 1], ofi[en_u, 2], window = urb)
q <- quadrat.test(p, nx = 2, ny = 2)        # celdas: de arriba abajo, de izquierda a derecha
O <- as.vector(q$observed); E <- as.vector(q$expected)
cat("observadas por celda:", O, "\n")
cat("esperadas por celda:", sprintf("%.1f", E), "\n")
cat(sprintf("indice de dispersion: %.2f  referencia: %.2f\n", var(O) / mean(O), 1 + var(E) / mean(E)))
cat(sprintf("chi2 = %.2f  p = %.1e\n", q$statistic, q$p.value))
""" + _B,
    r"""
import geopandas as gpd, numpy as np, shapely
from scipy import stats

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
pts = sedes[sedes.sector == "Oficial"].geometry.values
urb = gpd.read_file("entrega/datos/cap4_ventana_urbana.gpkg").union_all()
dc = gpd.read_file("entrega/datos/cap4_ventana_dc.gpkg").union_all()
en_u = shapely.intersects(urb, pts); en_d = shapely.intersects(dc, pts)
Au, Ad = urb.area / 1e6, dc.area / 1e6
n = [int(en_u.sum()), int(en_d.sum() - en_u.sum()), int(en_d.sum())]
A = [Au, Ad - Au, Ad]
for nombre, k, a in zip(("urbano", "resto", "distrito"), n, A):
    print(f"{nombre}: n = {k}  area = {a:.2f} km2  lambda = {k / a:.4f}")
print(f"cociente urbano/resto: {(n[0] / A[0]) / (n[1] / A[1]):.1f}")
print(f"esperadas con una sola lambda: urbano {n[2] * A[0] / Ad:.1f}  resto {n[2] * A[1] / Ad:.1f}")
""" + _A + r"""# Rejilla 2x2 sobre el rectangulo que encierra el perimetro, cada celda recortada
x0, y0, x1, y1 = urb.bounds
xs, ys = np.linspace(x0, x1, 3), np.linspace(y0, y1, 3)
XY = shapely.get_coordinates(pts)[en_u]
O, areas = [], []
for j in (1, 0):                              # de arriba abajo
    for i in (0, 1):                          # de izquierda a derecha
        areas.append(urb.intersection(shapely.box(xs[i], ys[j], xs[i+1], ys[j+1])).area)
        dx = (XY[:, 0] <= xs[1]) if i == 0 else (XY[:, 0] > xs[1])
        dy = (XY[:, 1] <= ys[1]) if j == 0 else (XY[:, 1] > ys[1])
        O.append(int((dx & dy).sum()))
O = np.array(O); E = O.sum() * np.array(areas) / sum(areas)
print("observadas por celda:", " ".join(str(v) for v in O))
print("esperadas por celda:", " ".join(f"{v:.1f}" for v in E))
print(f"indice de dispersion: {O.var(ddof=1) / O.mean():.2f}  referencia: {1 + E.var(ddof=1) / E.mean():.2f}")
X2 = ((O - E) ** 2 / E).sum()
p = 2 * min(stats.chi2.sf(X2, len(O) - 1), stats.chi2.cdf(X2, len(O) - 1))
print(f"chi2 = {X2:.2f}  p = {p:.1e}")
""" + _B, **_c)

# --- E3 -----------------------------------------------------------------
_s = _SOL[3]
_c = {}
for i, k in enumerate(("estrato", "tecnico")):
    g = _s[k]
    _c.update({f"n{i}": g["n"], f"r{i}": _dec(g["R"], 4), f"b{i}": " ".join(_dec(v, 3) for v in g["banda"]),
               f"m{i}": g["menores"], f"s{i}": _dec(g["sin_borde"], 3),
               f"v{i}": ("por debajo" if g["R"] < g["banda"][0] else "por encima" if g["R"] > g["banda"][2]
                         else "dentro") + " de la banda"})
CODIGO[3] = codigo_ejercicio(
    "El ejercicio 3: la R de dos grupos contra el azar de su misma ventana",
    r"""
library(sf); library(spatstat)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
XY <- st_coordinates(sedes)
W <- as.owin(st_geometry(st_read("entrega/datos/cap4_ventana_urbana.gpkg", quiet = TRUE)))
R <- function(p) mean(nndist(p)) * 2 * sqrt(npoints(p) / area.owin(W))
grupos <- list("No indica estrato" = sedes$estrato_txt == "No indica estrato",
               "Tecnico" = sedes$caracter == "Tecnico")
for (nm in names(grupos)) {
  xy <- XY[which(grupos[[nm]]), ]
  xy <- xy[inside.owin(xy[, 1], xy[, 2], W), ]
  p <- ppp(xy[, 1], xy[, 2], window = W); n <- npoints(p)
  set.seed(2026)
  sim <- replicate(999, R(runifpoint(n, W)))
  banda <- quantile(sim, c(0.025, 0.5, 0.975))
  cat(sprintf("%s: n = %d  R = %.4f\n", nm, n, R(p)))
  cat("  CSR (2.5 %, mediana, 97.5 %):", sprintf("%.3f", banda), "\n")
  cat("  simulaciones con R <= la observada:", sum(sim <= R(p)), "de 999\n")
  cat("  veredicto:", if (R(p) < banda[1]) "por debajo de la banda" else
      if (R(p) > banda[3]) "por encima de la banda" else "dentro de la banda", "\n")
}
#> No indica estrato: n = «n0»  R = «r0»
#>   CSR (2.5 %, mediana, 97.5 %): «b0»
#>   simulaciones con R <= la observada: «m0» de 999
#>   veredicto: «v0»
#> Tecnico: n = «n1»  R = «r1»
#>   CSR (2.5 %, mediana, 97.5 %): «b1»
#>   simulaciones con R <= la observada: «m1» de 999
#>   veredicto: «v1»
# Es el borde? El mismo n en un cuadrado de igual area cuyos lados opuestos se tocan
lado <- sqrt(area.owin(W))
for (n in c(«n0», «n1»)) {
  set.seed(2026)
  sin_borde <- replicate(999, {
    q <- runifpoint(n, square(lado))
    d <- pairdist(q, periodic = TRUE); diag(d) <- Inf
    mean(apply(d, 1, min)) * 2 * sqrt(n / lado^2)
  })
  cat(sprintf("sin borde, n = %d: mediana de R = %.3f\n", n, median(sin_borde)))
}
#> sin borde, n = «n0»: mediana de R = «s0»
#> sin borde, n = «n1»: mediana de R = «s1»""",
    r"""
# Los sorteos de Python no son los de R: la banda, las cuentas de simulaciones y las medianas
# salen parecidas, no iguales. Las R observadas y los veredictos son los mismos.
import geopandas as gpd, numpy as np, shapely
from scipy.spatial import cKDTree

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
W = gpd.read_file("entrega/datos/cap4_ventana_urbana.gpkg").union_all()
shapely.prepare(W)
def R(xy):
    d, _ = cKDTree(xy).query(xy, k=2)
    return d[:, 1].mean() * 2 * np.sqrt(len(xy) / W.area)
x0, y0, x1, y1 = W.bounds
def azar(rng, n):                       # n puntos uniformes dentro de W, por rechazo
    pts = np.empty((0, 2))
    while len(pts) < n:
        c = rng.uniform((x0, y0), (x1, y1), size=(4 * n, 2))
        pts = np.vstack([pts, c[shapely.contains_xy(W, c[:, 0], c[:, 1])]])
    return pts[:n]
grupos = {"No indica estrato": sedes.estrato_txt == "No indica estrato",
          "Tecnico": sedes.caracter == "Tecnico"}
for nombre, sel in grupos.items():
    xy = shapely.get_coordinates(sedes[sel].geometry.values)
    xy = xy[shapely.intersects_xy(W, xy[:, 0], xy[:, 1])]
    rng = np.random.default_rng(2026)
    sim = np.array([R(azar(rng, len(xy))) for _ in range(999)])
    banda = np.quantile(sim, [0.025, 0.5, 0.975])
    print(f"{nombre}: n = {len(xy)}  R = {R(xy):.4f}")
    print("  CSR (2.5 %, mediana, 97.5 %):", " ".join(f"{v:.3f}" for v in banda))
    print("  simulaciones con R <= la observada:", int((sim <= R(xy)).sum()), "de 999")
    v = "por debajo" if R(xy) < banda[0] else "por encima" if R(xy) > banda[2] else "dentro"
    print("  veredicto:", v, "de la banda")
#> No indica estrato: n = «n0»  R = «r0»
#>   veredicto: «v0»
#> Tecnico: n = «n1»  R = «r1»
#>   veredicto: «v1»
# Es el borde? El mismo n en un cuadrado de igual area cuyos lados opuestos se tocan
lado = np.sqrt(W.area)
for n in («n0», «n1»):
    rng = np.random.default_rng(2026)
    sin_borde = []
    for _ in range(999):
        q = rng.uniform(0, lado, size=(n, 2))
        d, _ = cKDTree(q, boxsize=lado).query(q, k=2)
        sin_borde.append(d[:, 1].mean() * 2 * np.sqrt(n / lado**2))
    print(f"sin borde, n = {n}: mediana de R = {np.median(sin_borde):.3f}")""", **_c)

# --- E4 -----------------------------------------------------------------
_s = _SOL[4]
_o, _k = _s["original"], _s["contraido"]
_c = dict(conteos=" ".join(str(v) for v in sorted(_o["conteos"])), chi=_dec(_o["chi2"], 6),
          p=_dec(_o["p_valor"], 4), esp=_dec(_o["esperado"], 3), d0=_dec(_o["dist"], 4), r0=_dec(_o["R"], 4),
          d1=_dec(_k["dist"], 4), r1=_dec(_k["R"], 4), b=" ".join(_dec(v, 3) for v in _s["banda"]))
_A = """#> original: conteos ordenados «conteos»
#>   chi2 = «chi»  p = «p»  esperados por celda = «esp»
#>   distancia media al vecino = «d0»  R = «r0»
#> contraido: conteos ordenados «conteos»
#>   chi2 = «chi»  p = «p»  esperados por celda = «esp»
#>   distancia media al vecino = «d1»  R = «r1»
"""
CODIGO[4] = codigo_ejercicio(
    "El ejercicio 4: el mismo chi cuadrado en dos patrones",
    r"""
library(spatstat)

reg <- read.csv("entrega/datos/cap4_regimenes.csv")
d <- reg[reg$patron == "japanesepines", ]
a <- ppp(d$x, d$y, window = square(1))
centro <- function(v) (pmin(floor(3 * v), 2) + 0.5) / 3     # centro de la celda 3x3
b <- ppp(centro(d$x) + 0.5 * (d$x - centro(d$x)),
         centro(d$y) + 0.5 * (d$y - centro(d$y)), window = square(1))
pares <- list(original = a, contraido = b)
for (nm in names(pares)) {
  p <- pares[[nm]]
  q <- quadrat.test(p, nx = 3, ny = 3)
  dm <- mean(nndist(p))
  cat(nm, ": conteos ordenados ", paste(sort(as.vector(q$observed)), collapse = " "), "\n", sep = "")
  cat(sprintf("  chi2 = %.6f  p = %.4f  esperados por celda = %.3f\n", q$statistic, q$p.value, q$expected[1]))
  cat(sprintf("  distancia media al vecino = %.4f  R = %.4f\n", dm, dm * 2 * sqrt(npoints(p))))
}
""" + _A + r"""set.seed(2026)
sim <- replicate(999, { q <- runifpoint(npoints(a), square(1)); mean(nndist(q)) * 2 * sqrt(npoints(q)) })
banda <- quantile(sim, c(0.025, 0.975))
cat("R del azar (2.5 %, 97.5 %):", sprintf("%.3f", banda), "\n")
cat("la R del contraido queda por debajo:", mean(nndist(b)) * 2 * sqrt(npoints(b)) < banda[1], "\n")
#> R del azar (2.5 %, 97.5 %): «b»
#> la R del contraido queda por debajo: TRUE
par(mfrow = c(1, 2), pty = "s")              # paneles cuadrados
for (nm in names(pares)) {
  p <- pares[[nm]]
  plot(p$x, p$y, asp = 1, pch = 16, xlim = c(0, 1), ylim = c(0, 1), main = nm, xlab = "x", ylab = "y")
  abline(v = 0:3 / 3, h = 0:3 / 3, col = "gray")
}
par(mfrow = c(1, 1), pty = "m")""",
    r"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from scipy.spatial import cKDTree

reg = pd.read_csv("entrega/datos/cap4_regimenes.csv")
a = reg.loc[reg.patron == "japanesepines", ["x", "y"]].to_numpy()
centro = (np.minimum(np.floor(3 * a), 2) + 0.5) / 3         # centro de la celda 3x3
pares = {"original": a, "contraido": centro + 0.5 * (a - centro)}
for nombre, p in pares.items():
    O, _, _ = np.histogram2d(p[:, 0], p[:, 1], bins=3, range=[[0, 1], [0, 1]])
    E = len(p) / 9
    X2 = ((O - E) ** 2 / E).sum()
    pv = 2 * min(stats.chi2.sf(X2, 8), stats.chi2.cdf(X2, 8))
    dm = cKDTree(p).query(p, k=2)[0][:, 1].mean()
    print(f"{nombre}: conteos ordenados", " ".join(str(int(v)) for v in np.sort(O.ravel())))
    print(f"  chi2 = {X2:.6f}  p = {pv:.4f}  esperados por celda = {E:.3f}")
    print(f"  distancia media al vecino = {dm:.4f}  R = {dm * 2 * np.sqrt(len(p)):.4f}")
""" + _A + r"""# Los sorteos no son los de R: la banda sale parecida, no igual; el veredicto es el mismo.
rng = np.random.default_rng(2026)
sim = []
for _ in range(999):
    q = rng.uniform(0, 1, size=a.shape)
    sim.append(cKDTree(q).query(q, k=2)[0][:, 1].mean() * 2 * np.sqrt(len(q)))
banda = np.quantile(sim, [0.025, 0.975])
print("R del azar (2.5 %, 97.5 %):", " ".join(f"{v:.3f}" for v in banda))
b = pares["contraido"]
print("la R del contraido queda por debajo:", bool(cKDTree(b).query(b, k=2)[0][:, 1].mean() * 2 * np.sqrt(len(b)) < banda[0]))
#> la R del contraido queda por debajo: True
fig, ejes = plt.subplots(1, 2, figsize=(8, 4))
for eje, (nombre, p) in zip(ejes, pares.items()):
    eje.plot(p[:, 0], p[:, 1], "k."); eje.set_title(nombre); eje.set_aspect("equal")
    eje.set_xlim(0, 1); eje.set_ylim(0, 1)
    for v in (1/3, 2/3):
        eje.axvline(v, color="gray"); eje.axhline(v, color="gray")
plt.show()""", **_c)

# --- E5 -----------------------------------------------------------------
_s = _SOL[5]
_filas_r = [f"{k}x{k}  celdas {c:2d}  E min {e:5.2f}  chi2 {x:6.2f}  p {p:.4f}"
            for k, c, e, x, p in zip(_s["ks"], _s["celdas"], _s["emin"], _s["chi2"], _s["p"])]
_c = dict(n=_s["n"])
CODIGO[5] = codigo_ejercicio(
    "El ejercicio 5: cinco rejillas y dos maneras de calcular el p",
    r"""
library(sf); library(spatstat)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
W <- as.owin(st_geometry(st_read("entrega/datos/cap4_ventana_urbana.gpkg", quiet = TRUE)))
xy <- st_coordinates(sedes[sedes$caracter == "Tecnico", ])
xy <- xy[inside.owin(xy[, 1], xy[, 2], W), ]
p <- ppp(xy[, 1], xy[, 2], window = W)
cat("sedes:", npoints(p), "\n")
#> sedes: «n»
for (k in 2:6) {
  q <- suppressWarnings(quadrat.test(p, nx = k, ny = k))
  set.seed(2026)
  mc <- suppressWarnings(quadrat.test(p, nx = k, ny = k, method = "MonteCarlo",
                                      nsim = 9999, verbose = FALSE))
  cat(sprintf("%dx%d  celdas %2d  E min %5.2f  chi2 %6.2f  p %.4f  p Monte Carlo %.4f\n",
      k, k, length(q$observed), min(q$expected), q$statistic, q$p.value, mc$p.value))
}
""" + "\n".join(f"#> {f}  p Monte Carlo {m:.4f}" for f, m in zip(_filas_r, _s["p_mc"])),
    r"""
# El p por Monte Carlo sale parecido al de R, no igual: los sorteos son otros.
import geopandas as gpd, numpy as np, shapely
from scipy import stats

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
W = gpd.read_file("entrega/datos/cap4_ventana_urbana.gpkg").union_all()
xy = shapely.get_coordinates(sedes[sedes.caracter == "Tecnico"].geometry.values)
xy = xy[shapely.intersects_xy(W, xy[:, 0], xy[:, 1])]
print("sedes:", len(xy))
#> sedes: «n»
x0, y0, x1, y1 = W.bounds
for k in (2, 3, 4, 5, 6):
    xs, ys = np.linspace(x0, x1, k + 1), np.linspace(y0, y1, k + 1)
    # una sede sobre una linea va a la celda de la izquierda o de abajo
    ix = np.clip(np.searchsorted(xs, xy[:, 0], side="left") - 1, 0, k - 1)
    iy = np.clip(np.searchsorted(ys, xy[:, 1], side="left") - 1, 0, k - 1)
    O, A = [], []
    for i in range(k):
        for j in range(k):
            a = W.intersection(shapely.box(xs[i], ys[j], xs[i+1], ys[j+1])).area
            if a > 0:
                A.append(a); O.append(((ix == i) & (iy == j)).sum())
    O, A = np.array(O), np.array(A)
    E = len(xy) * A / A.sum()
    X2 = ((O - E) ** 2 / E).sum()
    gl = len(O) - 1
    pv = 2 * min(stats.chi2.sf(X2, gl), stats.chi2.cdf(X2, gl))
    rng = np.random.default_rng(2026)
    sim = ((rng.multinomial(len(xy), A / A.sum(), size=9999) - E) ** 2 / E).sum(axis=1)
    mc = min(1, 2 * min((1 + (sim >= X2 - 1e-9).sum()), (1 + (sim <= X2 + 1e-9).sum())) / 10000)
    print(f"{k}x{k}  celdas {len(O):2d}  E min {E.min():5.2f}  chi2 {X2:6.2f}  p {pv:.4f}")
    print(f"     p Monte Carlo {mc:.4f}")
""" + "\n".join(f"#> {f}" for f in _filas_r), **_c)

# --- E6 -----------------------------------------------------------------
_s = _SOL[6]
_men = lambda v: _dec(v, 4).replace("-", "\u2212")
_c = dict(rej=" ".join(str(v) for v in _s["rejillas_n"]), d2=" ".join(_dec(v, 4) for v in _s["dif_r2"]),
          d6=" ".join(_dec(v, 4) for v in _s["dif_r6"]), mg=_dec(_s["mediana_G"], 4), mf=_dec(_s["mediana_F"], 4),
          mc=_dec(_s["mediana_csr"], 4), dmin=_dec(_s["dmin"], 4))
_B = """#> medianas sin corregir: G «mg»  F «mf»  CSR «mc»
#> vecino mas cercano de todos: «dmin» dm
#> sitios de las tres rejillas: «rej»
#> F - CSR en r = 2: «d2»
#> F - CSR en r = 6: «d6»"""
# J se imprime en una línea aparte: la de r = 8 no está en la tabla
_A = "\n".join(f"#> r = {r}  G {g:.4f}  F {f:.4f}  CSR {c:.4f}"
               for r, g, f, c in zip(_s["r"], _s["G"], _s["F"], _s["csr"]))
_A += "\n#> J en r = 2, 4, 6: " + " ".join(f"{v:.2f}" for v in _s["J"]) + "\n"
CODIGO[6] = codigo_ejercicio(
    "El ejercicio 6: G, F y J por muestra reducida",
    r"""
library(spatstat)

reg <- read.csv("entrega/datos/cap4_regimenes.csv")
d <- reg[reg$patron == "swedishpines", ]
W <- owin(c(0, 96), c(0, 100))                       # decimetros
p <- ppp(d$x, d$y, window = W)
sitios <- expand.grid(x = seq(0.5, 95.5, 1), y = seq(0.5, 99.5, 1))
al_punto <- nncross(ppp(sitios$x, sitios$y, window = W), p, what = "dist")
al_vecino <- nndist(p)
borde_p <- bdist.points(p)
borde_s <- pmin(sitios$x, 96 - sitios$x, sitios$y, 100 - sitios$y)
lambda <- npoints(p) / area.owin(W)
r <- seq(0, 12, 0.25)
# Muestra reducida: en cada r, solo los que quedan a mas de r del borde
G <- sapply(r, function(u) mean(al_vecino[borde_p > u] <= u))
Fr <- sapply(r, function(u) mean(al_punto[borde_s > u] <= u))
csr <- 1 - exp(-lambda * pi * r^2)
plot(r, csr, type = "l", lty = 2, ylim = c(0, 1), xlab = "r (dm)", ylab = "probabilidad")
lines(r, G, col = "darkgreen", lwd = 2); lines(r, Fr, col = "darkorange", lwd = 2)
legend("topleft", c("G", "F", "CSR"), col = c("darkgreen", "darkorange", "black"), lty = c(1, 1, 2))
i <- match(c(2, 4, 6, 8), r)
cat(sprintf("r = %d  G %.4f  F %.4f  CSR %.4f\n", c(2, 4, 6, 8), G[i], Fr[i], csr[i]), sep = "")
cat("J en r = 2, 4, 6:", sprintf("%.2f", ((1 - G) / (1 - Fr))[i[1:3]]), "\n")
""" + _A + r"""cat(sprintf("medianas sin corregir: G %.4f  F %.4f  CSR %.4f\n", median(al_vecino), median(al_punto),
            sqrt(log(2) / (pi * lambda))))
cat(sprintf("vecino mas cercano de todos: %.4f dm\n", min(al_vecino)))
# F con dos rejillas de sitios mas: aguanta el signo de F - CSR?
rejillas <- list(sitios, expand.grid(x = seq(0.25, 95.75, 0.5), y = seq(0.25, 99.75, 0.5)),
                 expand.grid(x = 0:96, y = 0:100))
dif <- sapply(rejillas, function(s) {
  d <- nncross(ppp(s$x, s$y, window = W), p, what = "dist")
  b <- pmin(s$x, 96 - s$x, s$y, 100 - s$y)
  sapply(c(2, 6), function(u) mean(d[b > u] <= u) - (1 - exp(-lambda * pi * u^2)))
})
cat("sitios de las tres rejillas:", sapply(rejillas, nrow), "\n")
cat("F - CSR en r = 2:", sprintf("%.4f", dif[1, ]), "\n")
cat("F - CSR en r = 6:", sprintf("%.4f", dif[2, ]), "\n")
""" + _B,
    r"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree

reg = pd.read_csv("entrega/datos/cap4_regimenes.csv")
p = reg.loc[reg.patron == "swedishpines", ["x", "y"]].to_numpy()   # decimetros
gx, gy = np.meshgrid(np.arange(0.5, 96, 1), np.arange(0.5, 100, 1))
sitios = np.c_[gx.ravel(), gy.ravel()]
arbol = cKDTree(p)
al_punto = arbol.query(sitios)[0]
al_vecino = arbol.query(p, k=2)[0][:, 1]
borde = lambda z: np.minimum.reduce([z[:, 0], 96 - z[:, 0], z[:, 1], 100 - z[:, 1]])
bp, bs = borde(p), borde(sitios)
lam = len(p) / (96 * 100)
r = np.arange(0, 12.25, 0.25)
G = np.array([(al_vecino[bp > u] <= u).mean() for u in r])
F = np.array([(al_punto[bs > u] <= u).mean() for u in r])
csr = 1 - np.exp(-lam * np.pi * r**2)
plt.figure()
plt.plot(r, csr, "k--", label="CSR"); plt.plot(r, G, label="G"); plt.plot(r, F, label="F")
plt.xlabel("r (dm)"); plt.ylabel("probabilidad"); plt.legend()
i = [int(np.flatnonzero(r == u)[0]) for u in (2, 4, 6, 8)]
for u, k in zip((2, 4, 6, 8), i):
    print(f"r = {u}  G {G[k]:.4f}  F {F[k]:.4f}  CSR {csr[k]:.4f}")
print("J en r = 2, 4, 6:", " ".join(f"{(1 - G[k]) / (1 - F[k]):.2f}" for k in i[:3]))
""" + _A + r"""print(f"medianas sin corregir: G {np.median(al_vecino):.4f}  F {np.median(al_punto):.4f}  "
      f"CSR {np.sqrt(np.log(2) / (np.pi * lam)):.4f}")
print(f"vecino mas cercano de todos: {al_vecino.min():.4f} dm")
# F con dos rejillas de sitios mas: aguanta el signo de F - CSR?
malla = lambda xs, ys: np.array([(x, y) for y in ys for x in xs], float)
rejillas = [sitios, malla(np.arange(0.25, 96, 0.5), np.arange(0.25, 100, 0.5)), malla(range(97), range(101))]
dif = []
for s in rejillas:
    d, b = arbol.query(s)[0], borde(s)
    dif.append([(d[b > u] <= u).mean() - (1 - np.exp(-lam * np.pi * u**2)) for u in (2, 6)])
print("sitios de las tres rejillas:", " ".join(str(len(s)) for s in rejillas))
print("F - CSR en r = 2:", " ".join(f"{v[0]:.4f}" for v in dif))
print("F - CSR en r = 6:", " ".join(f"{v[1]:.4f}" for v in dif))
plt.show()
""" + _B, **_c)

# --- E7 -----------------------------------------------------------------
_s = _SOL[7]
_c = dict(n=_s["n"], comp=_s["compartidas"], sit=_s["sitios"], g0=_dec(_s["G0"], 6), dis=_s["distintos"],
          R=_dec(_s["R"], 4), m=_dec(_s["mediana"], 2), l=_dec(_s["lambda"], 4), ls=_dec(_s["lambda_sitios"], 4),
          nu=_s["n_unicas"], Ru=_dec(_s["R_unicas"], 4), mu=_dec(_s["mediana_unicas"], 2))
_A = """#> sedes: «n»  comparten coordenada: «comp»  en «sit» sitios
#> G sin corregir en r = 0: «g0»
#> sitios con establecimientos (dane_est) distintos: «dis»
"""
_B = """#> con todas: n «n»  R «R»  mediana del vecino «m» m
#> una por sitio: n «nu»  R «Ru»  mediana del vecino «mu» m
#> sedes por km2, contando sedes (o ponderando): «l»  contando sitios: «ls»"""
CODIGO[7] = codigo_ejercicio(
    "El ejercicio 7: las sedes que comparten coordenada",
    r"""
library(sf); library(spatstat)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
W <- as.owin(st_geometry(st_read("entrega/datos/cap4_ventana_urbana.gpkg", quiet = TRUE)))
s <- sedes[sedes$sector == "No oficial", ]
XY <- st_coordinates(s)
dentro <- inside.owin(XY[, 1], XY[, 2], W)
s <- s[dentro, ]; XY <- XY[dentro, ]
p <- ppp(XY[, 1], XY[, 2], window = W)
d <- nndist(p)
clave <- paste(XY[, 1], XY[, 2])
rep_ <- clave %in% clave[duplicated(clave)]
cat(sprintf("sedes: %d  comparten coordenada: %d  en %d sitios\n", npoints(p), sum(rep_),
            length(unique(clave[rep_]))))
cat(sprintf("G sin corregir en r = 0: %.6f\n", mean(d == 0)))
cat("sitios con establecimientos (dane_est) distintos:",
    sum(tapply(s$dane_est[rep_], clave[rep_], function(v) length(unique(v)) > 1)), "\n")
""" + _A + r"""u <- unique(p)
R <- function(z) mean(nndist(z)) * 2 * sqrt(npoints(z) / area.owin(W))
cat(sprintf("con todas: n %d  R %.4f  mediana del vecino %.2f m\n", npoints(p), R(p), median(d)))
cat(sprintf("una por sitio: n %d  R %.4f  mediana del vecino %.2f m\n", npoints(u), R(u), median(nndist(u))))
cat(sprintf("sedes por km2, contando sedes (o ponderando): %.4f  contando sitios: %.4f\n",
            npoints(p) / area.owin(W) * 1e6, npoints(u) / area.owin(W) * 1e6))
""" + _B,
    r"""
import geopandas as gpd, numpy as np, pandas as pd, shapely
from scipy.spatial import cKDTree

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
W = gpd.read_file("entrega/datos/cap4_ventana_urbana.gpkg").union_all()
s = sedes[sedes.sector == "No oficial"]
XY = shapely.get_coordinates(s.geometry.values)
dentro = shapely.intersects_xy(W, XY[:, 0], XY[:, 1])
s, XY = s[dentro], XY[dentro]
def vecino(z):
    return cKDTree(z).query(z, k=2)[0][:, 1]
d = vecino(XY)
t = pd.DataFrame({"x": XY[:, 0], "y": XY[:, 1], "est": s.dane_est.to_numpy()})
rep = t[t.duplicated(["x", "y"], keep=False)]
g = rep.groupby(["x", "y"]).est.nunique()
print(f"sedes: {len(t)}  comparten coordenada: {len(rep)}  en {len(g)} sitios")
print(f"G sin corregir en r = 0: {(d == 0).mean():.6f}")
print("sitios con establecimientos (dane_est) distintos:", int((g > 1).sum()))
""" + _A + r"""U = np.unique(XY, axis=0)
for nombre, z in (("con todas", XY), ("una por sitio", U)):
    dz = vecino(z)
    print(f"{nombre}: n {len(z)}  R {dz.mean() * 2 * np.sqrt(len(z) / W.area):.4f}  "
          f"mediana del vecino {np.median(dz):.2f} m")
print(f"sedes por km2, contando sedes (o ponderando): {len(XY) / W.area * 1e6:.4f}  "
      f"contando sitios: {len(U) / W.area * 1e6:.4f}")
""" + _B, **_c)

# --- E8 -----------------------------------------------------------------
_s = _SOL[8]
_suma_m = _s["movido_K"] * 30 / 60          # K = |W|/(n(n−1))·suma
_c = dict(np=_s["parejas"], su=_dec(_s["suma"], 4), k6=_dec(_s["K06"], 4), k15=_dec(_s["K15"], 4),
          l6=_dec(_s["L06"], 4), l15=_dec(_s["L15"], 4), mp=_s["movido_parejas"], ms=_dec(_suma_m, 4),
          mk=_dec(_s["movido_K"], 4), ml6=_dec(_s["movido_L06"], 4), ml15=_dec(_s["movido_L15"], 4),
          entre=_s["entre"], lm=_dec(_s["L_max"], 4), rm=_dec(_s["r_max"], 2), a0=_dec(_s["azar"][0], 4),
          a1=_dec(_s["azar"][1], 4), a2=_dec(_s["azar"][2], 4), c6=_dec(3.141592653589793 * 0.6**2, 4),
          c15=_dec(3.141592653589793 * 1.5**2, 4))
_A = """#> los seis puntos
#>   r = 0.6  parejas «np»  suma de pesos «su»  K «k6»  pi r^2 «c6»  L - r «l6»
#>   r = 1.5  parejas «np»  suma de pesos «su»  K «k15»  pi r^2 «c15»  L - r «l15»
#> con B en (3.5, 3)
#>   r = 0.6  parejas «mp»  suma de pesos «ms»  K «mk»  pi r^2 «c6»  L - r «ml6»
#>   r = 1.5  parejas «mp»  suma de pesos «ms»  K «mk»  pi r^2 «c15»  L - r «ml15»
#> parejas ordenadas entre 0.6 y 1.5 m: «entre»
"""
CODIGO[8] = codigo_ejercicio(
    "El ejercicio 8: la K de seis puntos, a mano",
    r"""
# Seis puntos (metros) en una ventana de 10 m x 6 m
a <- 10; b <- 6
curva <- function(x, y, r) {                          # K con peso de traslacion
  n <- length(x)
  dx <- abs(outer(x, x, "-")); dy <- abs(outer(y, y, "-"))
  d <- round(sqrt(dx^2 + dy^2), 9)                   # 0.5 es 0.5, y no 0.5000000000000002
  w <- a * b / ((a - dx) * (b - dy))
  s <- row(d) != col(d) & d <= r
  list(parejas = sum(s), suma = sum(w[s]), K = a * b / (n * (n - 1)) * sum(w[s]), d = d[row(d) != col(d)])
}
x <- c(2, 2.3, 7, 7.4, 5, 1); y <- c(2, 2.4, 4, 4.3, 1, 5)
x2 <- x; y2 <- y; x2[2] <- 3.5; y2[2] <- 3            # el mismo patron con B movido
for (caso in list(list("los seis puntos", x, y), list("con B en (3.5, 3)", x2, y2))) {
  cat(caso[[1]], "\n")
  for (r in c(0.6, 1.5)) {
    k <- curva(caso[[2]], caso[[3]], r)
    cat(sprintf("  r = %.1f  parejas %d  suma de pesos %.4f  K %.4f  pi r^2 %.4f  L - r %.4f\n",
                r, k$parejas, k$suma, k$K, pi * r^2, sqrt(k$K / pi) - r))
  }
}
d <- curva(x, y, 0.6)$d
cat("parejas ordenadas entre 0.6 y 1.5 m:", sum(d > 0.6 & d <= 1.5), "\n")
""" + _A + r"""rr <- round(seq(0.05, 1.5, 0.01), 2)
Lr <- function(x, y) sapply(rr, function(u) sqrt(curva(x, y, u)$K / pi) - u)
plot(rr, Lr(x, y), type = "l", lwd = 2, ylim = range(Lr(x, y), Lr(x2, y2)), xlab = "r (m)", ylab = "L(r) - r")
lines(rr, Lr(x2, y2), col = "darkorange", lwd = 2); abline(h = 0, lty = 2)
legend("topright", c("seis puntos", "con B movido"), col = c("black", "darkorange"), lwd = 2, bty = "n")
cat(sprintf("L - r maxima: %.4f en r = %.2f m\n", max(Lr(x, y)), rr[which.max(Lr(x, y))]))
#> L - r maxima: «lm» en r = «rm» m
# (c) Que hace el azar con seis puntos: 9999 patrones de CSR en la misma ventana
set.seed(2026)
r2 <- seq(0.51, 1.5, 0.01)
K6 <- curva(x, y, 0.6)$K; K15 <- curva(x, y, 1.5)$K
res <- replicate(9999, {
  u <- runif(6, 0, a); v <- runif(6, 0, b)
  dx <- abs(outer(u, u, "-")); dy <- abs(outer(v, v, "-")); d <- sqrt(dx^2 + dy^2)
  w <- a * b / ((a - dx) * (b - dy)); diag(d) <- Inf
  K <- a * b / 30 * cumsum(c(0, w[order(d)]))[findInterval(c(0.6, 1.5, r2), sort(d)) + 1]
  c(K[1] >= K6, K[2] >= K15, all(K[-(1:2)] > pi * r2^2))
})
cat(sprintf("azar con K en 0.6 m tan alta como la observada: %.4f\n", mean(res[1, ])))
cat(sprintf("azar con K en 1.5 m tan alta como la observada: %.4f\n", mean(res[2, ])))
cat(sprintf("azar con la curva sobre cero en todo [0.51, 1.5]: %.4f\n", mean(res[3, ])))
#> azar con K en 0.6 m tan alta como la observada: «a0»
#> azar con K en 1.5 m tan alta como la observada: «a1»
#> azar con la curva sobre cero en todo [0.51, 1.5]: «a2»""",
    r"""
# Las tres frecuencias del azar salen parecidas a las de R, no iguales: los sorteos son otros.
import numpy as np
import matplotlib.pyplot as plt

# Seis puntos (metros) en una ventana de 10 m x 6 m
a, b = 10, 6
def curva(x, y, r):                                    # K con peso de traslacion
    n = len(x)
    dx = np.abs(x[:, None] - x[None, :]); dy = np.abs(y[:, None] - y[None, :])
    d = np.round(np.hypot(dx, dy), 9)                  # 0.5 es 0.5, y no 0.5000000000000002
    w = a * b / ((a - dx) * (b - dy))
    pareja = ~np.eye(n, dtype=bool)
    s = pareja & (d <= r)
    return s.sum(), w[s].sum(), a * b / (n * (n - 1)) * w[s].sum(), d[pareja]
x = np.array([2, 2.3, 7, 7.4, 5, 1.]); y = np.array([2, 2.4, 4, 4.3, 1, 5.])
x2, y2 = x.copy(), y.copy(); x2[1], y2[1] = 3.5, 3     # el mismo patron con B movido
for nombre, px, py in (("los seis puntos", x, y), ("con B en (3.5, 3)", x2, y2)):
    print(nombre)
    for r in (0.6, 1.5):
        m, suma, K, _ = curva(px, py, r)
        print(f"  r = {r}  parejas {m}  suma de pesos {suma:.4f}  K {K:.4f}  pi r^2 {np.pi * r**2:.4f}  "
              f"L - r {np.sqrt(K / np.pi) - r:.4f}")
d = curva(x, y, 0.6)[3]
print("parejas ordenadas entre 0.6 y 1.5 m:", ((d > 0.6) & (d <= 1.5)).sum())
""" + _A + r"""rr = np.arange(5, 151) / 100
Lr = lambda px, py: np.array([np.sqrt(curva(px, py, u)[2] / np.pi) - u for u in rr])
plt.figure()
plt.plot(rr, Lr(x, y), "k", label="seis puntos"); plt.plot(rr, Lr(x2, y2), color="darkorange", label="con B movido")
plt.axhline(0, ls="--", color="gray"); plt.legend(); plt.xlabel("r (m)"); plt.ylabel("L(r) - r")
print(f"L - r maxima: {Lr(x, y).max():.4f} en r = {rr[Lr(x, y).argmax()]:.2f} m")
#> L - r maxima: «lm» en r = «rm» m
# (c) Que hace el azar con seis puntos: 9999 patrones de CSR en la misma ventana
rng = np.random.default_rng(2026)
r2 = np.arange(51, 151) / 100
K6, K15 = curva(x, y, 0.6)[2], curva(x, y, 1.5)[2]
res = np.zeros((9999, 3), bool)
pareja = ~np.eye(6, dtype=bool)
for k in range(9999):
    u, v = rng.uniform(0, a, 6), rng.uniform(0, b, 6)
    dx = np.abs(u[:, None] - u[None, :]); dy = np.abs(v[:, None] - v[None, :])
    d = np.hypot(dx, dy)[pareja]; w = (a * b / ((a - dx) * (b - dy)))[pareja]
    o = np.argsort(d)
    Ks = a * b / 30 * np.r_[0, np.cumsum(w[o])][np.searchsorted(d[o], np.r_[0.6, 1.5, r2], side="right")]
    res[k] = Ks[0] >= K6, Ks[1] >= K15, (Ks[2:] > np.pi * r2**2).all()
for texto, f in zip(("K en 0.6 m tan alta como la observada", "K en 1.5 m tan alta como la observada",
                     "la curva sobre cero en todo [0.51, 1.5]"), res.mean(axis=0)):
    print(f"azar con {texto}: {f:.4f}")
#> azar con K en 0.6 m tan alta como la observada: 0.0053
#> azar con K en 1.5 m tan alta como la observada: 0.3995
#> azar con la curva sobre cero en todo [0.51, 1.5]: 0.0822
plt.show()""", **_c)

# --- E9 -----------------------------------------------------------------
_s = _SOL[9]
_c = dict(g2=" ".join(_dec(v, 3) for v in _s["g2"]), dmin=_dec(_s["dmin"], 4), p5=_s["parejas5"],
          en3=" ".join(_dec(v, 3) for v in _s["en3"]), m9=" ".join(_dec(v, 3) for v in _s["max9"]))
_A = """#> g (anillos de 2 dm, hasta 24): «g2»
#> g en el anillo que contiene 3 dm, anchos 1, 2 y 3: «en3»
#> mayor g hasta 9 dm, anchos 1, 2 y 3: «m9»
#> distancia minima entre dos pinos: «dmin» dm
#> parejas (sin ordenar) a 5 dm o menos: «p5»"""
CODIGO[9] = codigo_ejercicio(
    "El ejercicio 9: g por anillos con tres anchos",
    r"""
reg <- read.csv("entrega/datos/cap4_regimenes.csv")
d <- reg[reg$patron == "swedishpines", ]                    # decimetros
a <- 96; b <- 100; n <- nrow(d)
i <- rep(1:n, n); j <- rep(1:n, each = n); dis <- i != j
dx <- abs(d$x[i] - d$x[j])[dis]; dy <- abs(d$y[i] - d$y[j])[dis]
r <- sqrt(dx^2 + dy^2)
w <- a * b / ((a - dx) * (b - dy))                          # traslacion
g_anillos <- function(cortes) {
  s <- cut(r, cortes, right = TRUE)
  suma <- tapply(w, s, sum); suma[is.na(suma)] <- 0
  K <- a * b / (n * (n - 1)) * suma                         # lo que cada anillo suma a K
  as.vector(K / (pi * diff(cortes^2)))
}
en3 <- c(); max9 <- c()
par(mfrow = c(1, 3))
for (ancho in 1:3) {
  cortes <- seq(0, 24, ancho); g <- g_anillos(cortes); h <- cortes[-1]
  plot(cortes, c(g, g[length(g)]), type = "s", ylim = c(0, 2.6), xlab = "r (dm)", ylab = "g por anillos",
       main = paste("anillos de", ancho, "dm"))
  abline(h = 1, lty = 2)
  en3 <- c(en3, g[h >= 3][1]); max9 <- c(max9, max(g[h <= 9]))
}
par(mfrow = c(1, 1))
cat("g (anillos de 2 dm, hasta 24):", sprintf("%.3f", g_anillos(seq(0, 24, 2))), "\n")
cat("g en el anillo que contiene 3 dm, anchos 1, 2 y 3:", sprintf("%.3f", en3), "\n")
cat("mayor g hasta 9 dm, anchos 1, 2 y 3:", sprintf("%.3f", max9), "\n")
cat(sprintf("distancia minima entre dos pinos: %.4f dm\n", min(r)))
cat("parejas (sin ordenar) a 5 dm o menos:", sum(r <= 5) / 2, "\n")
""" + _A,
    r"""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

reg = pd.read_csv("entrega/datos/cap4_regimenes.csv")
p = reg.loc[reg.patron == "swedishpines", ["x", "y"]].to_numpy()   # decimetros
a, b, n = 96, 100, len(p)
dx = np.abs(p[:, None, 0] - p[None, :, 0]); dy = np.abs(p[:, None, 1] - p[None, :, 1])
dis = ~np.eye(n, dtype=bool)
dx, dy = dx[dis], dy[dis]
r = np.hypot(dx, dy)
w = a * b / ((a - dx) * (b - dy))                                  # traslacion
def g_anillos(cortes):
    suma = np.array([w[(r > lo) & (r <= hi)].sum() for lo, hi in zip(cortes[:-1], cortes[1:])])
    return a * b / (n * (n - 1)) * suma / (np.pi * np.diff(cortes**2))
en3, max9 = [], []
fig, ejes = plt.subplots(1, 3, figsize=(12, 3.5), sharey=True)
for eje, ancho in zip(ejes, (1, 2, 3)):
    cortes = np.arange(0, 24 + ancho, ancho, dtype=float); g = g_anillos(cortes); h = cortes[1:]
    eje.step(cortes, np.r_[g, g[-1]], where="post"); eje.axhline(1, ls="--")
    eje.set_title(f"anillos de {ancho} dm"); eje.set_xlabel("r (dm)")
    en3.append(g[h >= 3][0]); max9.append(g[h <= 9].max())
ejes[0].set_ylabel("g por anillos")
print("g (anillos de 2 dm, hasta 24):", " ".join(f"{v:.3f}" for v in g_anillos(np.arange(0, 26, 2.))))
print("g en el anillo que contiene 3 dm, anchos 1, 2 y 3:", " ".join(f"{v:.3f}" for v in en3))
print("mayor g hasta 9 dm, anchos 1, 2 y 3:", " ".join(f"{v:.3f}" for v in max9))
print(f"distancia minima entre dos pinos: {r.min():.4f} dm")
print("parejas (sin ordenar) a 5 dm o menos:", int((r <= 5).sum() // 2))
plt.tight_layout()
plt.show()
""" + _A, **_c)

# --- E10 ----------------------------------------------------------------
_s = _SOL[10]
_cab = f"#> sedes oficiales en el perimetro: {_s['n']}  mayor distancia al perimetro: {_s['max_borde']:.0f} m"


_restr = (f"\n#> disco de 3 km dentro del perimetro: {_s['por_r'][2]['centros']} sedes  cuentan "
          f"{_s['por_r'][2]['borde']:.3f}  'traslacion' solo en ellas {_s['por_r'][2]['restringida']:.3f}")


def _lineas10(con_traslacion):
    fuera = []
    for q in _s["por_r"]:
        t = (lambda k: f"  traslacion {q[k]:.3f}") if con_traslacion else (lambda k: "")
        fuera += [f"#> r = {q['r']:4d}  disco entero en el D.C.: {q['completas']} sedes ({q['incompletas']} no)",
                  f"#>    en esas: sin corregir {q['crudo_c']:.3f}  reales {q['reales_c']:.3f}",
                  f"#>    de borde {q['borde']:.3f} con {q['centros']} centros; reales de esos centros "
                  f"{q['reales_borde']:.3f}",
                  f"#>    las {_s['n']} sedes: sin corregir {q['crudo']:.3f}{t('trans')}  reales que trae el archivo "
                  f"{q['archivo']:.3f}"]
    return "\n".join(fuera)


CODIGO[10] = codigo_ejercicio(
    "El ejercicio 10: vecinas vistas, corregidas y reales",
    r"""
library(sf); library(spatstat)

sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
ventana <- function(f) as.owin(st_geometry(st_read(f, quiet = TRUE)))
W  <- ventana("entrega/datos/cap4_ventana_urbana.gpkg")
DC <- ventana("entrega/datos/cap4_ventana_dc.gpkg")
todas <- st_coordinates(sedes[sedes$sector == "Oficial", ])          # las de dentro y las de fuera
XY <- todas[inside.owin(todas[, 1], todas[, 2], W), ]
p <- ppp(XY[, 1], XY[, 2], window = W); n <- npoints(p)
al_perimetro <- bdist.points(p)
al_limite_dc <- bdist.points(ppp(XY[, 1], XY[, 2], window = DC))
cat(sprintf("sedes oficiales en el perimetro: %d  mayor distancia al perimetro: %.0f m\n", n, max(al_perimetro)))
""" + _cab + r"""
for (r in c(500, 1000, 3000)) {
  completas <- al_limite_dc > r          # su disco de radio r cabe entero en el Distrito
  cp <- closepairs(p, r)                 # parejas ordenadas
  w <- edge.Trans(p[cp$i], p[cp$j], W = W, paired = TRUE)
  centros <- al_perimetro > r            # los de la correccion de borde
  dentro <- tabulate(cp$i, n)            # vecinas vistas dentro del perimetro
  real <- sapply(seq_len(n), function(k)
            sum((todas[, 1] - p$x[k])^2 + (todas[, 2] - p$y[k])^2 <= r^2) - 1)
  cat(sprintf("r = %4d  disco entero en el D.C.: %d sedes (%d no)\n", r, sum(completas), sum(!completas)))
  cat(sprintf("   en esas: sin corregir %.3f  reales %.3f\n",
      mean(dentro[completas]), mean(real[completas])))
  cat(sprintf("   de borde %.3f con %d centros; reales de esos centros %.3f\n",
      mean(dentro[centros]), sum(centros), mean(real[centros])))
  cat(sprintf("   las %d sedes: sin corregir %.3f  traslacion %.3f  reales que trae el archivo %.3f\n",
      n, mean(dentro), sum(w) / n, mean(real)))
}
# La traslacion, aplicada solo a unos centros: se prueba donde se sabe la respuesta (no les falta nada)
cp <- closepairs(p, 3000)
w <- edge.Trans(p[cp$i], p[cp$j], W = W, paired = TRUE)
centros <- al_perimetro > 3000
cat(sprintf("disco de 3 km dentro del perimetro: %d sedes  cuentan %.3f  'traslacion' solo en ellas %.3f\n",
    sum(centros), mean(tabulate(cp$i, n)[centros]), sum(w[centros[cp$i]]) / sum(centros)))
""" + _lineas10(True) + _restr,
    r"""
# Aqui la traslacion se calcula solo a 500 m: cortar el contorno pareja a pareja es lo que cuesta. Sus
# cifras difieren de las de R en el tercer decimal.
import geopandas as gpd, numpy as np, shapely
from shapely import affinity
from scipy.spatial import cKDTree

sedes = gpd.read_file("entrega/datos/taller2_sedes.gpkg")
W = gpd.read_file("entrega/datos/cap4_ventana_urbana.gpkg").union_all()
DC = gpd.read_file("entrega/datos/cap4_ventana_dc.gpkg").union_all()
shapely.prepare(W); shapely.prepare(DC)
todas = shapely.get_coordinates(sedes[sedes.sector == "Oficial"].geometry.values)
p = todas[shapely.intersects_xy(W, todas[:, 0], todas[:, 1])]
n = len(p)
al_perimetro = shapely.distance(W.boundary, shapely.points(p))
al_limite_dc = shapely.distance(DC.boundary, shapely.points(p))
print(f"sedes oficiales en el perimetro: {n}  mayor distancia al perimetro: {al_perimetro.max():.0f} m")
""" + _cab + r"""
arbol, arbol_todas = cKDTree(p), cKDTree(todas)
for r in (500, 1000, 3000):
    completas = al_limite_dc > r            # su disco de radio r cabe entero en el Distrito
    centros = al_perimetro > r              # los de la correccion de borde
    dentro = np.array([len(v) - 1 for v in arbol.query_ball_point(p, r)])
    real = np.array([len(v) - 1 for v in arbol_todas.query_ball_point(p, r)])
    print(f"r = {r:4d}  disco entero en el D.C.: {completas.sum()} sedes ({(~completas).sum()} no)")
    print(f"   en esas: sin corregir {dentro[completas].mean():.3f}  reales {real[completas].mean():.3f}")
    print(f"   de borde {dentro[centros].mean():.3f} con {centros.sum()} centros; "
          f"reales de esos centros {real[centros].mean():.3f}")
    print(f"   las {n} sedes: sin corregir {dentro.mean():.3f}  reales que trae el archivo {real.mean():.3f}")
""" + _lineas10(False) + r"""
def peso(i, j):                             # el peso de traslacion de la pareja (i, j)
    dx, dy = p[j] - p[i]
    return W.area / W.intersection(affinity.translate(W, dx, dy)).area
pesos = {}                                  # las parejas ordenadas a 500 m
for i, j in arbol.query_pairs(500):
    pesos[i, j], pesos[j, i] = peso(i, j), peso(j, i)
print(f"r =  500  traslacion, las {n} sedes: {sum(pesos.values()) / n:.3f}")
#> r =  500  traslacion, las 709 sedes: 2.301
# La traslacion, aplicada solo a unos centros: se prueba donde se sabe la respuesta (no les falta nada).
# A 500 m aqui; a 3000 m, que es la cifra de la tabla, son demasiadas parejas para Python y va en R.
centros = al_perimetro > 500
cuentan = np.mean([len(v) - 1 for v in arbol.query_ball_point(p[centros], 500)])
solo = sum(w for (i, j), w in pesos.items() if centros[i]) / centros.sum()
print(f"disco de 500 m dentro del perimetro: {centros.sum()} sedes  cuentan {cuentan:.3f}  "
      f"'traslacion' solo en ellas {solo:.3f}")
#> disco de 500 m dentro del perimetro: 592 sedes  cuentan 2.265  'traslacion' solo en ellas 2.374
print(f"disco de 3 km dentro del perimetro: {(al_perimetro > 3000).sum()} sedes  "
      f"cuentan {dentro[al_perimetro > 3000].mean():.3f}")
#> disco de 3 km dentro del perimetro: 209 sedes  cuentan 67.402
""")

# --- E11 ----------------------------------------------------------------
_s = _SOL[11]
_c = dict(f=_s["fuera"], pd=_s["por_debajo"], d=f"{_s['r_desde']:g}", h=f"{_s['r_hasta']:g}",
          a=_dec(_s["p_L12"], 3), b=_dec(_s["p_L24"], 3), c=_dec(_s["p_K12"], 3), e=_dec(_s["p_K24"], 3))
_lejos = (f"\n#> parte de la suma de K que ponen r > 12: observado {100 * _s['lejos_obs']:.0f} %  "
          f"simulaciones {100 * _s['lejos_sim']:.0f} %\n"
          f"#> cuantil 95 entre simulaciones: {_s['q95'][0]:.0f} y {_s['q95'][1]:.0f} "
          f"(por {_s['q95'][1] / _s['q95'][0]:.1f})  observada: {_s['suma_obs'][0]:.0f} y {_s['suma_obs'][1]:.0f} "
          f"(por {_s['suma_obs'][1] / _s['suma_obs'][0]:.2f})")
_azar = "\n".join(f"#> azar de {nombre} en r = {u}: sd {_s['sd_' + nombre][i]:.3f}\n"
                  f"#>   observada - teorica: {_s['desv_' + nombre][i]:.3f}"
                  for nombre in ("K", "L") for i, u in enumerate((3, 12, 24)))
# Lo que escribe el bloque de Python con su semilla (2026, numpy): no sale de R ni del JSON, y lo comprueba
# `verifica_bloques.py` al ejecutarlo. Si cambia el sorteo, se para allí.
_PY11 = """#> nodos: 97  fuera de la banda puntual: 30  por debajo: 30  entre 2.75 y 12 dm
#> dclf sobre L, r en [0, 12]: p = 0.001
#> dclf sobre L, r en [0, 24]: p = 0.013
#> dclf sobre K, r en [0, 12]: p = 0.007
#> dclf sobre K, r en [0, 24]: p = 0.328
#> azar de K en r = 3: sd 10.318
#>   observada - teorica: -16.239
#> azar de K en r = 12: sd 46.828
#>   observada - teorica: -90.816
#> azar de K en r = 24: sd 128.433
#>   observada - teorica: -23.344
#> azar de L en r = 3: sd 0.557
#>   observada - teorica: -1.043
#> azar de L en r = 12: sd 0.618
#>   observada - teorica: -1.272
#> azar de L en r = 24: sd 0.846
#>   observada - teorica: -0.155
#> parte de la suma de K que ponen r > 12: observado 20 %  simulaciones 91 %
#> cuantil 95 entre simulaciones: 103506 y 1283516 (por 12.4)  observada: 293823 y 365727 (por 1.24)"""
CODIGO[11] = codigo_ejercicio(
    "El ejercicio 11: el análisis fijado y sus variantes",
    r"""
library(spatstat)

reg <- read.csv("entrega/datos/cap4_regimenes.csv")
d <- reg[reg$patron == "swedishpines", ]                             # decimetros
p <- ppp(d$x, d$y, window = owin(c(0, 96), c(0, 100)))
r <- seq(0, 24, by = 0.25)
banda <- function(f) {
  set.seed(2026)
  envelope(p, f, nsim = 999, nrank = 25, correction = "translate", r = r,
           fix.n = TRUE, savefuns = TRUE, verbose = FALSE)
}
L <- banda(Lest); K <- banda(Kest)
plot(L, . - r ~ r, main = "L(r) - r, banda puntual del 95 %", xlab = "r (dm)", legend = FALSE)
fuera <- L$obs < L$lo | L$obs > L$hi
cat(sprintf("nodos: %d  fuera de la banda puntual: %d  por debajo: %d  entre %g y %g dm\n",
            length(r), sum(fuera), sum(L$obs < L$lo), min(r[fuera]), max(r[fuera])))
#> nodos: 97  fuera de la banda puntual: «f»  por debajo: «pd»  entre «d» y «h» dm
# Lo declarado antes de mirar: dclf sobre L, r entre 0 y 12 dm. Las otras tres, despues.
for (nombre in c("L", "K"))
  for (hasta in c(12, 24))
    cat(sprintf("dclf sobre %s, r en [0, %d]: p = %.3f\n", nombre, hasta,
        dclf.test(list(L = L, K = K)[[nombre]], rinterval = c(0, hasta), verbose = FALSE)$p.value))
#> dclf sobre L, r en [0, 12]: p = «a»
#> dclf sobre L, r en [0, 24]: p = «b»
#> dclf sobre K, r en [0, 12]: p = «c»
#> dclf sobre K, r en [0, 24]: p = «e»
# Cuanto se mueve el azar (desviacion tipica de las 999 simulaciones) y cuanto se aparta lo observado
for (nombre in c("K", "L")) {
  e <- list(K = K, L = L)[[nombre]]
  sim <- as.matrix(as.data.frame(attr(e, "simfuns")))[, -1]
  for (u in c(3, 12, 24))
    cat(sprintf("azar de %s en r = %d: sd %.3f\n  observada - teorica: %.3f\n",
                nombre, u, sd(sim[e$r == u, ]), (e$obs - e$theo)[e$r == u]))
}
# La suma de cuadrados de K, partida en r = 12: que ponen las r largas, en lo observado y en el azar
sim <- as.matrix(as.data.frame(attr(K, "simfuns")))[, -1]
suma <- function(f, hasta) sum((f[K$r <= hasta] - K$theo[K$r <= hasta])^2)
o12 <- suma(K$obs, 12); o24 <- suma(K$obs, 24)
s12 <- apply(sim, 2, suma, hasta = 12); s24 <- apply(sim, 2, suma, hasta = 24)
cat(sprintf("parte de la suma de K que ponen r > 12: observado %.0f %%  simulaciones %.0f %%\n",
    100 * (1 - o12 / o24), 100 * (1 - sum(s12) / sum(s24))))
q <- c(quantile(s12, 0.95), quantile(s24, 0.95))
cat(sprintf("cuantil 95 entre simulaciones: %.0f y %.0f (por %.1f)  observada: %.0f y %.0f (por %.2f)\n",
    q[1], q[2], q[2] / q[1], o12, o24, o24 / o12))
""" + _azar + _lejos,
    r"""
# Las simulaciones de Python no son las de R: la banda, los valores fuera de ella, los p y las
# desviaciones tipicas salen parecidos, no iguales. Lo observado menos lo teorico es lo mismo.
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

reg = pd.read_csv("entrega/datos/cap4_regimenes.csv")
p = reg.loc[reg.patron == "swedishpines", ["x", "y"]].to_numpy()     # decimetros
a, b, n = 96, 100, len(p)
r = np.arange(0, 24.25, 0.25)
def K(z):                                              # traslacion, rectangulo
    i, j = np.triu_indices(len(z), 1)
    dx, dy = np.abs(z[i, 0] - z[j, 0]), np.abs(z[i, 1] - z[j, 1])
    d = np.hypot(dx, dy); w = a * b / ((a - dx) * (b - dy))
    orden = np.argsort(d)
    ac = np.r_[0, np.cumsum(w[orden])]
    return 2 * a * b / (len(z) * (len(z) - 1)) * ac[np.searchsorted(d[orden], r, side="right")]
rng = np.random.default_rng(2026)
obs = K(p)
sim = np.array([K(rng.uniform((0, 0), (a, b), size=(n, 2))) for _ in range(999)])
L = lambda k: np.sqrt(k / np.pi)
orden = np.sort(L(sim) - r, axis=0)
lo, hi = orden[24], orden[-25]                          # rango 25 de 999
v = L(obs) - r
fuera = (v < lo) | (v > hi)
plt.figure()
plt.fill_between(r, lo, hi, color="0.85", label="banda puntual del 95 %")
plt.plot(r, v, label="observado"); plt.axhline(0, ls="--", color="gray", label="CSR")
plt.xlabel("r (dm)"); plt.ylabel("L(r) - r"); plt.legend()
print(f"nodos: {len(r)}  fuera de la banda puntual: {fuera.sum()}  por debajo: {(v < lo).sum()}  "
      f"entre {r[fuera].min():g} y {r[fuera].max():g} dm")
def dclf(obs_c, sim_c, ref, hasta):
    m = r <= hasta
    t = lambda c: ((c[..., m] - ref[m]) ** 2).sum(axis=-1)
    return (1 + (t(sim_c) >= t(obs_c)).sum()) / 1000
for nombre, f, ref in (("L", L, r), ("K", lambda k: k, np.pi * r**2)):
    for hasta in (12, 24):
        print(f"dclf sobre {nombre}, r en [0, {hasta}]: p = {dclf(f(obs), f(sim), ref, hasta):.3f}")
# Cuanto se mueve el azar (desviacion tipica de las 999 simulaciones) y cuanto se aparta lo observado
for nombre, m, o, ref in (("K", sim, obs, np.pi * r**2), ("L", L(sim), L(obs), r)):
    for u in (3, 12, 24):
        i = np.flatnonzero(r == u)[0]
        print(f"azar de {nombre} en r = {u}: sd {m[:, i].std(ddof=1):.3f}")
        print(f"  observada - teorica: {o[i] - ref[i]:.3f}")
# La suma de cuadrados de K, partida en r = 12: que ponen las r largas, en lo observado y en el azar
def suma(c, hasta):
    m = r <= hasta
    return ((c[..., m] - np.pi * r[m]**2) ** 2).sum(axis=-1)
o12, o24, s12, s24 = suma(obs, 12), suma(obs, 24), suma(sim, 12), suma(sim, 24)
print(f"parte de la suma de K que ponen r > 12: observado {100 * (1 - o12 / o24):.0f} %  "
      f"simulaciones {100 * (1 - s12.sum() / s24.sum()):.0f} %")
q = np.quantile(s12, 0.95), np.quantile(s24, 0.95)
print(f"cuantil 95 entre simulaciones: {q[0]:.0f} y {q[1]:.0f} (por {q[1] / q[0]:.1f})  "
      f"observada: {o12:.0f} y {o24:.0f} (por {o24 / o12:.2f})")
""" + _PY11 + "\nplt.show()", **_c)

if set(CODIGO) != set(range(1, S["meta"]["n_ejercicios"] + 1)):
    sys.exit("PARADO: hay un ejercicio sin su código en R y Python, o un código sin ejercicio")
# Las soluciones del capítulo 4 viajan como e1…e11 y no como una lista:
# cada ejercicio es una clave, para que el auditor pueda nombrarlos.
EJERCICIOS = [S[f"e{i}"] for i in range(1, S["meta"]["n_ejercicios"] + 1)]
EJ = "".join(ejercicio(i + 1, e, CODIGO[i + 1]) for i, e in enumerate(EJERCICIOS))

# Dónde se evalúa: solo lo que el repositorio publica. Si la fuente cambia, el ensamblado para.
def lee_evaluacion(textos: dict) -> dict:
    """Fechas y alcance del Taller 2, el parcial del Corte II y el Taller 3, leídos de sus páginas publicadas."""
    def exige_e(patron, doc):
        m = re.search(patron, textos[doc])
        if not m:
            sys.exit(f"PARADO: «{doc}» ya no dice «{patron}», y el recuadro «Dónde se evalúa» lo repite")
        return m.group(1) if m.groups() else m.group(0)
    fecha = r"(\w+ \d+ de \w+(?: de 2026)?)"
    exige_e(r"Este taller cubre el capítulo 4 entero —los once módulos de contenido—", "taller2")
    exige_e(r"Capítulo 4 · [^.]{0,80}? Entran sus 11 módulos de contenido", "preparcial2")
    exige_e(r"cuenta como uno de los quices del Corte III", "taller3")
    exige_e(r"Cubre el capítulo 4 entero", "taller3")
    return {"n": "once",
            "t2_escrito": exige_e(r"El escrito: un solo PDF, el " + fecha, "taller2"),
            "t2_sustenta": exige_e(r"La sustentación: " + fecha, "taller2"),
            "parcial": exige_e(r"El parcial del Corte II es el " + fecha, "preparcial2"),
            "t3": exige_e(r"Se entrega el " + fecha, "taller3")}


_EVALUACIONES = {"taller2": "taller-2-cap-4.html", "preparcial2": "preparcial-corte-2.html",
                 "taller3": "taller-3-sig-caps-1-5.html"}
_EV_TEXTOS = {}
for _k, _f in _EVALUACIONES.items():
    _r = RAIZ / "Htmls_Espacial" / _f
    if not _r.is_file():
        sys.exit(f"PARADO: no está {_f}, y el recuadro «Dónde se evalúa» lo cita")
    _EV_TEXTOS[_k] = " ".join(_html.unescape(re.sub(r"<script\b.*?</script>|<style\b.*?</style>|<[^>]+>", " ",
                                                    _r.read_text(encoding="utf-8"), flags=re.S)).split())
_EV = lee_evaluacion(_EV_TEXTOS)


MOD12 = cabecera(
    12, "Autoevaluación y ejercicios guiados", "Self-assessment and guided exercises",
    "Comprobar lo aprendido y practicar sobre datos reales las decisiones que este "
    "capítulo obliga a tomar y a declarar."
) + f"""      <p>El módulo 1 anunció cuatro decisiones, y cada una tiene su cifra:</p>
      <ul>
        <li><strong>La ventana</strong> (módulo 1): la intensidad de las sedes cambia en un factor de
          {n(m1['factor_lambda'], 5)} según se tome el perímetro urbano o el Distrito Capital.</li>
        <li><strong>La referencia</strong> (módulos 4 y 11): se compara contra CSR simulada, e importa cómo
          se lee. Si la banda de las sedes, hecha para mirar una sola distancia, se usa entera como un
          contraste, el {n(m11['tasa_salida_bogota']['pct'], 5)} % de las propias simulaciones de CSR
          «se sale» en algún r.</li>
        <li><strong>La escala</strong> (módulo 6): con rejillas de distinto tamaño, el χ² de las secuoyas
          rechaza CSR en {ent(m6['redwood_rechazos'])} de {ent(_n_tam)}.</li>
        <li><strong>La corrección del borde</strong> (módulo 10): sin ella, la K de las sedes se queda
          hasta un {n(m10['sesgo_max_pct'], 5)} % por debajo.</li>
      </ul>
      <p>Cuadrantes, G, F, K, g y envolventes son herramientas distintas, y todas obligan a fijar esas
        decisiones y a declararlas: sin ellas, la pregunta «¿está agrupado?» no tiene respuesta.</p>

      <p>Una pregunta por cada módulo de contenido, sin nota, además de los bloques de los módulos 6 y 11.
        Cada respuesta trae su explicación, así que equivocarse aquí vale tanto como acertar.</p>

{quiz_html('cap4-quiz', 'Autoevaluación del capítulo 4',
           'Son @@N_FINAL@@ preguntas de los módulos @@M_FINAL@@, con alguna figura que leer y alguna cuenta que hacer.')}

      <p>Y once ejercicios guiados, del módulo 1 al 11, cada uno con su pista, su solución calculada y
        el código en R y en Python. Los once terminan en una decisión que hay que defender, que es lo que este
        capítulo entrena de verdad.</p>

{nota_datos("sedes", "urbana", "dc", "regimenes")}{EJ}
      <div class="tip-box">
        <h4>Dónde se evalúa este capítulo</h4>
        <ul style="margin-bottom:0;">
          <li>El <a href="taller-2-cap-4.html">Taller 2</a> cubrió los {_EV['n']} módulos de contenido: el escrito se
            entregaba el {_EV['t2_escrito']} y la sustentación era el {_EV['t2_sustenta']}.</li>
          <li>El parcial del Corte II, del {_EV['parcial']}, tomaba los {_EV['n']} módulos de contenido; el
            <a href="preparcial-corte-2.html">preparcial 2</a> sigue abierto como práctica, sin nota.</li>
          <li>El <a href="taller-3-sig-caps-1-5.html">Taller 3</a>, en QGIS, recorrió los capítulos 1 a 5, con éste
            entero, y contaba como uno de los quices del Corte III: se entregaba el {_EV['t3']}.</li>
          <li>El módulo 13 trae el simulacro, con preguntas de los módulos 1 a 5 de éste.</li>
        </ul>
      </div>

      <div class="tip-box">
        <h4>Dónde sigue esto</h4>
        <p style="margin-bottom:0;">El capítulo 5 recoge el hilo donde éste lo deja: en vez
        de resumir el patrón con funciones, estima la <strong>intensidad como superficie</strong>
        —el suavizado por núcleos— y luego la modela con covariables. La pregunta que abre
        aquel capítulo es la que el módulo 9 dejó pendiente: si λ no es constante, ¿cómo es?
        Mientras no se conteste, el exceso de parejas de Bogotá no se puede llamar atracción; y
        después, solo declarando el supuesto con el que se estimó esa λ.
        Los anteriores son
        <a href="capitulo-1-datos-espaciales.html">Datos espaciales y la primera ley de la
        geografía</a>, <a href="capitulo-2-crs-georreferenciacion.html">SIG, sistemas de
        referencia y georreferenciación</a> y
        <a href="capitulo-3-cartografia-maup.html">Cartografía estadística y el MAUP</a>,
        cuyo efecto de escala reaparece en el módulo 6 de éste.</p>
      </div>
""" + CIERRE



# =====================================================================
# MÓDULO 13 · Simulacro del quiz
# Las preguntas salen de `cap4_simulacro.json`, que escribe el generador del quiz (fuera de
# este repositorio). Es una variante NUEVA, la 9: las ocho del banco no se publican, porque a
# uno de cada ocho estudiantes le tocarían en el quiz las preguntas que estudió con tiempo
# ilimitado. Y llega sin clave ni retroalimentación: este capítulo es público.
# =====================================================================
# El archivo del simulacro lo escribe un generador de fuera del repositorio. La ayuda del dato `lansing` de
# spatstat.data dice «hickories» y no nombra el género: si el generador vuelve a escribirlo, para.
if re.search(r"\bCarya\b", json.dumps(SIM, ensure_ascii=False)):
    sys.exit("PARADO: cap4_simulacro.json vuelve a decir «Carya», y la ayuda del dato solo dice «hickories»")
N_SIM = len(SIM["preguntas"])
SIM_C3 = [q for q in SIM["preguntas"] if q["capitulo"] == "3"]
SIM_C4 = [q for q in SIM["preguntas"] if q["capitulo"] == "4"]
# ojo al orden: como texto, «3.10» va antes que «3.3» y la frase salía «de 3.10 a 3.9»
MODS_C3 = sorted({m for q in SIM_C3 for m in q["modulos"].split("-")},
                 key=lambda m: [int(z) for z in m.split(".")])
MOD13 = cabecera(
    13, "Simulacro del quiz", "Mock quiz",
    "Practicar, con el reloj puesto, las decisiones de este capítulo y del anterior; y dejar por "
    "escrito las respuestas para contrastarlas."
) + f"""      <p>Es una práctica cronometrada con la forma del quiz que reunió los capítulos 3 y 4:
        <strong>{MINUTOS_SIM} minutos</strong>, con calculadora y fórmulas escritas o impresas. Son
        {N_SIM} preguntas: {len(SIM_C3)} del capítulo 3 —clasificación, color, el efecto de zonificación y la
        falacia ecológica, módulos {MODS_C3[0].split('.')[1]} a {MODS_C3[-1].split('.')[1]} de aquel— y {len(SIM_C4)} de éste,
        de los módulos 1 a 5.</p>

      <p><strong>No son las preguntas del quiz</strong>: es una variante aparte, con otros datos. Memorizar sus
        respuestas no sirve de nada; lo que se repite de una variante a otra es la
        <em>decisión</em> —qué ventana, qué esperanzas, contra qué referencia—, y esa es la que
        conviene tener automatizada.</p>

      <div class="warning">
        <h4>No se corrige aquí</h4>
        <p style="margin-bottom:0;">El simulacro no trae la clave ni la retroalimentación, y no
        las trae a propósito: esta página es pública, y una clave incrustada en ella la lee
        cualquiera desde el código fuente. Para comprobar las respuestas, anótalas y contrástalas con los
        módulos que cada pregunta nombra —los de este capítulo están aquí; los del capítulo 3, en
        <a href="capitulo-3-cartografia-maup.html">su página</a>— o en clase. Las cuentas se rehacen
        en R con los datos que da el enunciado.</p>
      </div>

{simulacro_html('cap4-simulacro', 'Simulacro del quiz · capítulos 3 y 4',
                f'{N_SIM} preguntas, {MINUTOS_SIM} minutos. Se marca y se cronometra; no se corrige.')}
      <div class="tip-box">
        <h4>Cómo aprovecharlo</h4>
        <p style="margin-bottom:0;">Hazlo una vez con el reloj y sin abrir nada: lo que falle
        ahí es lo que hay que repasar. Después repítelo con el material delante y mira cuánto
        tiempo te cuesta cada consulta. Las preguntas que más se demoran suelen ser las de cuenta a mano —la intensidad con dos
        ventanas y el χ² con celdas recortadas—, y esas se abrevian sabiendo de antemano qué
        entra en cada denominador.</p>
      </div>
""" + CIERRE


MODULOS = (MOD1 + MOD2 + MOD3 + MOD4 + MOD5 + MOD6
           + MOD7 + MOD8 + MOD9 + MOD10 + MOD11 + MOD12 + MOD13)


# =====================================================================
# El registro del simulacro: enunciados y opciones, sin clave
# =====================================================================
SIMULACRO_JS = (
    "    SIMULACROS['cap4-simulacro'] = "
    + json.dumps({"minutos": MINUTOS_SIM,
                  "preguntas": [{"n": q["n"],
                                 "etiqueta": f"cap. {q['capitulo']} · mód. {q['modulos'].replace('-', '–')}",
                                 "tipo": q["tipo"], "enunciado": q["enunciado"], "opciones": q["opciones"]}
                                for q in SIM["preguntas"]]},
                 ensure_ascii=False, indent=6).replace("\n", "\n    ")
    + ";\n")


# =====================================================================
# El bloque de datos del capítulo
# =====================================================================
COURSE_DATA = (
    "    const courseData = {\n      modules: [\n"
    + "".join(f"        {{ id: {i + 1}, title: {json.dumps(t, ensure_ascii=False)}, "
              f"subtitle: {json.dumps(s, ensure_ascii=False)}, duration: {json.dumps(d)} }},\n"
              for i, (t, s, d) in enumerate(TITULOS))
    + "      ]\n    };\n\n"
    + "    // Todas las cifras del capítulo, tal como salieron del precálculo.\n"
    + "    // El JavaScript no lleva ninguna escrita: las saca de aquí.\n"
    + "    const DATOS_CAP4 = " + json.dumps(D, ensure_ascii=False) + ";\n"
    + "    const SOL_CAP4 = " + json.dumps(S, ensure_ascii=False) + ";\n"
    + "    const D4 = DATOS_CAP4;\n"
)


# =====================================================================
# Los mapas, con su JSON LITERAL (no una función): `geomapas()` del
# auditor de prosa solo puede comprobar el n y el peso de un mapa cuya
# fuente sea un objeto.
# =====================================================================
def geomapa(ident, clave, extra=""):
    fuente = json.dumps(M[clave], ensure_ascii=False)
    capas = []
    if "urbano" in M[clave]:
        capas.append({"lineas": M[clave]["urbano"], "color": "#012820", "ancho": 1.4, "cierra": True,
                      "muestra": "linea", "etiqueta": "perímetro urbano"})
    if "escala" in M[clave]:
        capas.append({"lineas": M[clave]["escala"], "color": "#7B3FA0", "ancho": 2.4,
                      "muestra": "linea", "etiqueta": "barra de escala: 5 km"})
    if capas:
        extra += ", capasLineas: " + json.dumps(capas, ensure_ascii=False)
    return f"    GEOMAPAS['{ident}'] = {{ fuente: {fuente}{extra} }};\n"


def _etq(texto):
    return ", etiqueta: " + json.dumps(texto, ensure_ascii=False)


# ---------------------------------------------------------------------
# LA TABLA DE RESPALDO DE LOS DOS MAPAS DEL MÓDULO 5 (T3.3)
#
# Por qué solo estos dos, y por qué estos dos SÍ. El resto de los mapas
# del capítulo son patrones puntuales cuya tabla serían sus coordenadas,
# y una lista de 2 107 pares de metros no es la vía al dato de nadie: lo
# que esos mapas dicen —n, área, lambda, la R de cada régimen— ya está en
# la prosa y en sus tablas.
#
# El módulo 5 es el caso contrario. Afirma que la rebaraja conserva el
# conteo de cada celda «uno a uno» y remata con «Míralos». Quien no ve los
# dos lienzos no tiene dónde mirarlo: el chi² idéntico que la prosa
# publica es la CONSECUENCIA de esa igualdad, no la igualdad. Para ese
# lector, esta tabla es el módulo.
#
# La forma la fija el precedente de `TABLA_AGREGACION` del capítulo 1: las
# dos cantidades que hay que comparar van en COLUMNAS de la misma fila.
# Con una tabla por patrón habría que recordar 25 cifras de memoria para
# comprobar la afirmación, que es pedirle al lector justo lo que la tabla
# existe para ahorrarle.
#
# Las 25 cifras salen de `D4.m5.celdas`, que las calcula `quadratcount()`
# en R y recuenta `audita_cap4.py` con su propio binado. Aquí no se cuenta
# nada: se transcribe.
TABLA_CEGUERA = """, tabla: function () {
        const c = D4.m5.celdas;
        let filas = '';
        for (let k = 0; k < c.ny; k++) {
          for (let i = 0; i < c.nx; i++) {
            filas += `<tr><th scope="row">fila ${k + 1} (y en ${c.filas_y[k]}), `
              + `columna ${i + 1} (x en ${c.columnas_x[i]})</th>`
              + `<td>${c.original[k][i]}</td><td>${c.rebarajado[k][i]}</td></tr>`;
          }
        }
        return `<table><caption>Los cuadrantes de la rejilla ${c.nx}\u00d7${c.ny}: `
          + `cuántas plántulas caen en cada uno antes y después de rebarajar. `
          + `Las filas van de arriba abajo, como en el mapa.</caption>`
          + `<thead><tr><th scope="col">Celda</th><th scope="col">Original</th>`
          + `<th scope="col">Rebarajado</th></tr></thead><tbody>${filas}</tbody>`
          + `<tfoot><tr><th scope="row">Total</th><td>${D4.m5.n}</td>`
          + `<td>${D4.m5.n}</td></tr></tfoot></table>`;
      }"""


# =====================================================================
# «Describir el mapa» (2026-11-02)
# =====================================================================
# Lo que se VE en cada mapa, para quien no lo ve: la etiqueta dice qué es
# el mapa; esto, qué enseña. El motor lo pone en el desplegable «Describir
# el mapa» y lo enlaza al lienzo para el lector de pantalla (ver
# `describe_mapa.py`). Los tres regímenes y la ceguera de los cuadrantes se
# describen con lo que el módulo ya publica (la distancia al vecino,
# Clark-Evans, las celdas vacías); los dos mapas de sedes, con la densidad
# por zona del dibujo que R publica en `visto`. Cada frase sobre la forma
# tiene su guarda en `main()`.
from describe_mapa import lista_y, revisa_textos  # noqa: E402

_VI = D["visto"]
# Las zonas del mapa urbano con superficie de verdad: una cuña de la ventana
# que asoma a otra zona del dibujo (la del noroccidente mide 0.34 km² y no
# tiene sedes) no es una zona que se vea.
_AREA_MIN_KM2 = 20
_U = _VI["urbano"]
_zu = [(z, k, a, d) for z, k, a, d in zip(_U["zona"], _U["n"], _U["area_km2"], _U["dens_km2"])
       if a >= _AREA_MIN_KM2]
_densas, _ralas = _zu[:3], _zu[::-1][:2][::-1]
_cr, _cz = _U["claros_radio_km"], _U["claros_zona"]
DESC_URBANO = (
    f"Las {ent(m1['urbana']['n'])} sedes cubren casi todo el perímetro, pero con claros: los dos más "
    f"grandes, en el {_cz[0]} y en el {_cz[1]} del dibujo, dejan círculos de unos {n(_cr[0], 1)} y "
    f"{n(_cr[1], 1)} km de radio sin ninguna sede, y otro de {n(_cr[2], 1)} km se abre en el {_cz[2]}. "
    f"Tampoco tienen la misma densidad: por zonas del dibujo, la más apretada es el {_densas[0][0]}, con "
    f"{n(_densas[0][3], 1)} sedes por km², y le siguen el {_densas[1][0]} y el {_densas[2][0]} "
    f"({n(_densas[1][3], 1)} y {n(_densas[2][3], 1)}); las más ralas son el {_ralas[0][0]} y el "
    f"{_ralas[1][0]} ({n(_ralas[0][3], 1)} y {n(_ralas[1][3], 1)}).")
_DC = _VI["dc"]
_fr = dict(zip(_DC["franja"], zip(_DC["franja_n"], _DC["franja_area_km2"])))
DESC_DC = (
    f"Las mismas sedes dentro del Distrito Capital entero, que se alarga hacia el sur por su suelo "
    f"rural: {ent(_fr['norte'][0])} de las {ent(m1['dc']['n'])} caen en el tercio norte del dibujo. El "
    f"tercio del medio se queda con {ent(_fr['centro'][0])} y el del sur con {ent(_fr['sur'][0])}, en "
    f"{ent(_fr['centro'][1])} y {ent(_fr['sur'][1])} km²: casi todo el mapa está vacío.")
_C, _J, _R = m3["cells"], m3["japanesepines"], m3["redwood"]
DESC_CELLS = (
    f"Las {ent(_C['n'])} células se reparten casi como una rejilla, sin parejas pegadas ni huecos "
    f"grandes: ninguna tiene a su vecina más próxima a menos de {n(_C['nn_min'], 3)}, y esa distancia "
    f"va de {n(_C['nn_min'], 3)} a {n(_C['nn_max'], 3)}, con una media de {n(_C['nn_media'], 3)}, "
    f"cuando el azar daría {n(_C['nn_esperada'], 3)}.")
DESC_PINOS = (
    f"Los {ent(_J['n'])} pinos no siguen ningún orden: hay parejas casi pegadas —la más cercana, a "
    f"{n(_J['nn_min'], 3)}— y pinos apartados, con el vecino más próximo hasta a {n(_J['nn_max'], 3)}. "
    f"La distancia media al vecino, {n(_J['nn_media'], 3)}, es casi la que daría el azar, "
    f"{n(_J['nn_esperada'], 3)}.")
DESC_REDWOOD = (
    f"Las {ent(_R['n'])} plántulas se amontonan en grumos con mucho espacio vacío entre ellos: la "
    f"distancia media al vecino más próximo, {n(_R['nn_media'], 3)}, es poco más de la mitad de la que "
    f"daría el azar, {n(_R['nn_esperada'], 3)}, y las dos más cercanas están a {n(_R['nn_min'], 3)}.")
_O, _RB = m5["original"], m5["rebarajado"]
DESC_CEGUERA_O = (
    f"La rejilla de {ent(_O['nx'])} × {ent(_O['ny'])} cuadrantes sobre las plántulas: "
    f"{ent(_O['vacios'])} celdas se quedan vacías y la más llena tiene {ent(_O['maximo'])}. Dentro de las "
    f"celdas las plántulas no se reparten: se apiñan en grumos, con el vecino más próximo a "
    f"{n(m5['nn_original'], 3)} de media.")
DESC_CEGUERA_R = (
    f"Las mismas cuentas por celda —{ent(_RB['vacios'])} vacías, {ent(_RB['maximo'])} en la más "
    f"llena—, pero dentro de cada una los puntos caen al azar: los grumos desaparecen y la distancia "
    f"media al vecino más próximo sube de {n(m5['nn_original'], 3)} a {n(m5['nn_rebarajado'], 3)}. "
    f"El χ² no ve la diferencia.")
DESCRIPCIONES = {
    "cap4-urbano": [DESC_URBANO], "cap4-dc": [DESC_DC], "cap4-cells": [DESC_CELLS],
    "cap4-japanesepines": [DESC_PINOS], "cap4-redwood": [DESC_REDWOOD],
    "cap4-ceguera-original": [DESC_CEGUERA_O], "cap4-ceguera-rebarajado": [DESC_CEGUERA_R],
}


def guardas_de_las_descripciones() -> list[str]:
    """Lo que las descripciones afirman de la forma de cada mapa, contra el dato."""
    malos = []

    def exige(cond, que):
        if not cond:
            malos.append(que)

    exige(len(_cr) == 3 and _cr == sorted(_cr, reverse=True) and _cr[2] >= 1,
          "urbano: los claros no son tres, no van de mayor a menor, o el tercero no llega a 1 km")
    exige(len(_zu) >= 5 and sum(_U["n"]) == m1["urbana"]["n"]
          and all(d1 >= d2 for (_, _, _, d1), (_, _, _, d2) in zip(_zu, _zu[1:])),
          "urbano: las zonas no reparten las sedes, o no van de más densa a menos")
    exige(sum(_DC["n"]) == m1["dc"]["n"] and _fr["norte"][0] * 20 > m1["dc"]["n"] * 19
          and _fr["centro"][1] + _fr["sur"][1] > _fr["norte"][1],
          "D.C.: «casi todas en el tercio norte y casi todo el mapa vacío» ya no vale")
    exige(_C["clark_evans"] > 1.3 and _C["nn_min"] > _C["nn_esperada"],
          "células: «casi como una rejilla, ninguna más cerca de lo que daría el azar» ya no vale")
    exige(abs(_J["clark_evans"] - 1) < 0.15 and _J["nn_min"] * 4 < _J["nn_media"],
          "pinos: «casi lo que daría el azar, con parejas casi pegadas» ya no vale")
    exige(0.5 < _R["clark_evans"] < 0.75, "secuoyas: «poco más de la mitad de lo que daría el azar» ya no vale")
    exige(_O["vacios"] == _RB["vacios"] and _O["maximo"] == _RB["maximo"] and _O["chi2"] == _RB["chi2"]
          and m5["nn_rebarajado"] > m5["nn_original"],
          "ceguera: las cuentas por celda o el χ² ya no son las mismas, o los grumos no desaparecen")
    return malos


GEOMAPAS_JS = (
    geomapa('cap4-urbano', 'patron_urbano',
            _etq('Las 2 107 sedes educativas que caen dentro del perímetro urbano de '
                 'Bogotá, sobre el contorno del propio perímetro.')
            + ", descripcion: " + json.dumps(DESC_URBANO, ensure_ascii=False))
    + geomapa('cap4-dc', 'patron_dc',
              _etq('Las mismas sedes sobre el Distrito Capital completo, cuya superficie '
                   'es más de cuatro veces mayor.')
              + ", descripcion: " + json.dumps(DESC_DC, ensure_ascii=False))
    + geomapa('cap4-cells', 'cells',
              _etq('Patrón regular: 42 células biológicas, más separadas entre sí de lo '
                   'que daría el azar.')
              + ", descripcion: " + json.dumps(DESC_CELLS, ensure_ascii=False))
    + geomapa('cap4-japanesepines', 'japanesepines',
              _etq('Patrón aleatorio: 65 pinos japoneses, sin atracción ni repulsión '
                   'aparentes.')
              + ", descripcion: " + json.dumps(DESC_PINOS, ensure_ascii=False))
    + geomapa('cap4-redwood', 'redwood',
              _etq('Patrón agregado: 62 plántulas de secuoya, en grumos alrededor de los '
                   'árboles madre.')
              + ", descripcion: " + json.dumps(DESC_REDWOOD, ensure_ascii=False))
    + geomapa('cap4-ceguera-original', 'ceguera_original',
              _etq('Las plántulas de secuoya con la rejilla de cuadrantes encima: los '
                   'grumos se ven dentro de las celdas.') + TABLA_CEGUERA
              + ", descripcion: " + json.dumps(DESC_CEGUERA_O, ensure_ascii=False))
    + geomapa('cap4-ceguera-rebarajado', 'ceguera_rebarajado',
              _etq('El mismo número de puntos en cada celda, repartidos al azar dentro '
                   'de la suya: mismo χ², sin grumos.') + TABLA_CEGUERA
              + ", descripcion: " + json.dumps(DESC_CEGUERA_R, ensure_ascii=False))
)


# =====================================================================
# Los simuladores
#
# NO se interpola nada aquí: el JS lee `D4` en tiempo de ejecución. Es la
# regla de los capítulos 1 a 3 y tiene un motivo concreto — una cifra
# interpolada en el JS se queda vieja en cuanto el precálculo cambia, sin
# que nada falle.
# =====================================================================
SIMULADORES_JS = r"""
    // `n5` NO lo trae la plantilla: lo define cada capítulo. Suponerlo
    // costó un ReferenceError que se llevó por delante
    // `iniciarSimuladores()` entero (A.13, nº 4).
    const n5 = (x, d) => Number(x).toFixed(d == null ? 5 : d);
    // OJO A LOS CUATRO DÍGITOS. `toLocaleString('es-ES')` NO separa los
    // millares de cuatro cifras —«2000», pero «13 767»—, que es la regla del
    // español; `ent()`, en Python, los separa siempre. Con las dos convivían,
    // la prosa decía «2 000 realizaciones» y la lectura del gráfico de ese
    // mismo módulo «2000». Se agrupa a mano para que el navegador escriba lo
    // que escribe la prosa, y el fino es el mismo U+202F.
    const miles4 = x => String(Math.round(Number(x)))
      .replace(/\B(?=(\d{3})+(?!\d))/g, ' ');

    // CONTRATO DEL MOTOR: un simulador DEVUELVE sus gráficos. No existe
    // `registrarGrafico`.
    const C4 = { verde: '#1a7358', naranja: '#c2500a', gris: '#8a8a8a',
                 azul: '#0072B2', rojo: '#D55E00', morado: '#7B3FA0' };

    function lectura4(raiz, pares) {
      const c = raiz.querySelector('.simulador-lectura');
      if (!c) return;
      c.innerHTML = pares.map(([k, v]) =>
        `<span class="lectura-item"><span class="lectura-etiqueta">${k}</span> ` +
        `<span class="lectura-valor">${v}</span></span>`).join('');
    }

    // EL GRUPO ES PARTE DEL BOTÓN, y no lo era. `cap4-kl` mete DOS grupos
    // en el mismo contenedor —los cuatro patrones y las dos vistas— y al
    // limpiar `.sim-btn` a secas, elegir un patrón borraba la marca de la
    // vista: el gráfico seguía enseñando L − r y ningún botón lo decía.
    // Marcando el grupo, cada uno limpia el suyo. Los simuladores de un
    // solo grupo no notan la diferencia.
    function botones4(raiz, ops, alPulsar, activo, grupo) {
      const cont = raiz.querySelector('.simulador-controles');
      if (!cont) return;
      const g = grupo || 'principal';
      cont.innerHTML = '';
      ops.forEach((op, i) => {
        const b = document.createElement('button');
        b.className = 'sim-btn' + (i === (activo || 0) ? ' active' : '');
        b.dataset.grupo = g;
        b.setAttribute('aria-pressed', i === (activo || 0) ? 'true' : 'false');
        b.textContent = op.etiqueta;
        b.onclick = () => {
          cont.querySelectorAll(`.sim-btn[data-grupo="${g}"]`).forEach(x => {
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

    // Una curva (r, y) para Chart.js, saltando lo que no sea finito.
    const curva4 = (rs, ys) => rs.map((r, i) => ({ x: r, y: ys[i] }))
      .filter(p => Number.isFinite(p.x) && Number.isFinite(p.y));

    const ejesXY = (tx, ty) => ({
      x: { type: 'linear', title: { display: true, text: tx } },
      y: { title: { display: true, text: ty } }
    });

    // ================================================================
    // R2 · las convenciones comunes de las figuras y las figuras nuevas
    // ================================================================
    // CSR se dibuja SIEMPRE igual: trazo oscuro a rayas. Ninguna otra serie usa ese color con ese trazo.
    const CSR4 = { borderColor: '#3f4a55', backgroundColor: '#3f4a55', borderDash: [6, 4], borderWidth: 2, pointRadius: 0, pointStyle: 'line' };
    const TRAZO4 = { pointRadius: 0, tension: 0.2, pointStyle: 'line' };
    // La leyenda dibuja cada serie con SU trazo, no una caja.
    const LEYENDA4 = { labels: { usePointStyle: true, pointStyleWidth: 30, boxHeight: 8 } };
    // Las barras y las bandas, en la leyenda, como caja; las líneas, con su trazo.
    // La muestra de la leyenda es un dibujo del trazo: Chart.js no pinta las rayas de `pointStyle: 'line'`.
    const muestra4 = (color, rayas, ancho) => {
      const c = document.createElement('canvas'); c.width = 30; c.height = 8;
      const x = c.getContext('2d'); x.strokeStyle = color; x.lineWidth = Math.min(ancho, 3); x.setLineDash(rayas || []);
      x.beginPath(); x.moveTo(0, 4); x.lineTo(30, 4); x.stroke();
      return c;
    };
    const serie4 = d => {
      const o = Object.assign({}, TRAZO4, d, { backgroundColor: d.backgroundColor || d.borderColor });
      if (o.pointStyle === 'line' && !o.pointRadius && o.borderColor) o.pointStyle = muestra4(o.borderColor, o.borderDash, o.borderWidth || 3);
      return o;
    };
    const ejeR4 = k => k === 'bogota' ? 'r (metros)' : 'r (lados de la ventana)';
    const CORR4 = { translate: 'de traslación', isotropic: 'isotrópica', border: 'de borde', none: 'sin corregir' };

    function deslizador4(raiz, rotuloTxt, max, ini, texto, alCambiar) {
      const prim = raiz.querySelector('.simulador-controles');
      const cont = document.createElement('div');
      cont.className = 'simulador-controles deslizador4';
      prim.insertAdjacentElement('afterend', cont);
      raiz.querySelectorAll('.deslizador4').forEach(x => { if (x !== cont) x.remove(); });
      const caja = document.createElement('div');
      caja.className = 'control-slider';
      caja.style.gridColumn = '1 / -1';
      const id = 'des4-' + raiz.dataset.simulador;
      const lab = document.createElement('label');
      lab.setAttribute('for', id);
      lab.append(rotuloTxt + ' ');
      const out = document.createElement('output');
      lab.appendChild(out);
      const inp = document.createElement('input');
      inp.type = 'range'; inp.id = id; inp.min = 0; inp.max = max; inp.step = 1; inp.value = ini;
      const escribe = () => {
        const t = texto(+inp.value);
        out.textContent = t;
        inp.setAttribute('aria-valuetext', rotuloTxt + ': ' + t);
      };
      inp.addEventListener('input', () => { escribe(); alCambiar(+inp.value); });
      caja.append(lab, inp);
      cont.appendChild(caja);
      escribe();
      return { input: inp, pon(v, m) { if (m != null) inp.max = m; inp.value = v; escribe(); } };
    }

    // Una botonera más en el mismo contenedor, con su propio grupo.
    function grupo4(raiz, grupo, ops, activo, alPulsar) {
      const cont = raiz.querySelector('.simulador-controles');
      const sep = document.createElement('span');
      sep.className = 'sim-sep';
      cont.appendChild(sep);
      ops.forEach(([etq, v]) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'sim-btn' + (v === activo ? ' active' : '');
        b.dataset.grupo = grupo;
        b.setAttribute('aria-pressed', String(v === activo));
        b.textContent = etq;
        b.onclick = () => {
          cont.querySelectorAll(`.sim-btn[data-grupo="${grupo}"]`).forEach(x => {
            x.classList.remove('active'); x.setAttribute('aria-pressed', 'false');
          });
          b.classList.add('active'); b.setAttribute('aria-pressed', 'true');
          alPulsar(v);
        };
        cont.appendChild(b);
      });
    }

    // Un plano con las mismas unidades en los dos ejes: Chart.js pone el lienzo, el tamaño y el repintado,
    // y `dibuja(ctx, X, Y, s, ch)` pinta en las coordenadas del dato.
    function plano4(canvas, caja, dibuja, alClic) {
      const c = caja();
      const envoltorio = canvas.parentElement;
      envoltorio.style.height = 'auto';
      envoltorio.style.aspectRatio = String((c[2] - c[0]) / (c[3] - c[1]));
      envoltorio.style.overflow = 'hidden';
      const transforma = ch => {
        const k = caja(), m = 6;
        const s = Math.min((ch.width - 2 * m) / (k[2] - k[0]), (ch.height - 2 * m) / (k[3] - k[1]));
        const ox = (ch.width - s * (k[2] - k[0])) / 2, oy = (ch.height - s * (k[3] - k[1])) / 2;
        return { s, X: x => ox + (x - k[0]) * s, Y: y => oy + (k[3] - y) * s,
                 ix: px => k[0] + (px - ox) / s, iy: py => k[3] - (py - oy) / s };
      };
      const g = new Chart(canvas.getContext('2d'), {
        type: 'scatter', data: { datasets: [] },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          events: alClic ? ['click'] : [],
          onClick: (ev, el, ch) => { if (alClic) { const t = transforma(ch); alClic(t.ix(ev.x), t.iy(ev.y)); } },
          plugins: { legend: { display: false }, tooltip: { enabled: false } },
          scales: { x: { display: false }, y: { display: false } } },
        plugins: [{ id: 'plano4', afterDraw(ch) {
          const t = transforma(ch);
          ch.ctx.save();
          dibuja(ch.ctx, t.X, t.Y, t.s, ch);
          ch.ctx.restore();
        } }]
      });
      return g;
    }
    const linea4 = (ctx, pts) => {
      ctx.beginPath();
      pts.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]));
      ctx.stroke();
    };
    const punto4 = (ctx, x, y, r, color) => {
      ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fill();
    };
    const rotulo4 = (ctx, t, x, y, color, tam) => {
      ctx.font = 'bold ' + (tam || 13) + 'px Montserrat, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.lineWidth = 3; ctx.lineJoin = 'round'; ctx.strokeStyle = '#fff'; ctx.setLineDash([]); ctx.strokeText(t, x, y);
      ctx.fillStyle = color || '#012820'; ctx.fillText(t, x, y);
    };

    // --- Módulo 4 · realizaciones de CSR -----------------------------
    SIMULADORES['cap4-csr'] = function (raiz) {
      const f = D4.fig.csr, P = KANILLO_PATRONES.cells;
      let i = 0;                                  // 0..5: realizaciones; 6: las células
      const g = plano4(raiz.querySelector('canvas'), () => [0, 0, 1, 1], (ctx, X, Y) => {
        ctx.strokeStyle = 'rgba(1,40,32,.6)'; ctx.lineWidth = 1.2;
        ctx.strokeRect(X(0), Y(1), X(1) - X(0), Y(0) - Y(1));
        const d = i < 6 ? f.realizaciones[i] : P;
        d.x.forEach((x, k) => punto4(ctx, X(x), Y(d.y[k]), 3.6, i < 6 ? '#012820' : C4.azul));
      });
      const pinta = () => {
        g.draw();
        const d = i < 6 ? f.realizaciones[i] : null;
        lectura4(raiz, d ? [
          ['dibujo', 'realización ' + (i + 1) + ' de ' + f.realizaciones.length + ' de CSR'],
          ['puntos (n)', d.n], ['λ del proceso', f.lambda],
          ['R de Clark-Evans', n5(d.clark_evans)],
          ['en las ' + f.realizaciones.length + ' realizaciones', 'n de ' + Math.min(...f.realizaciones.map(z => z.n)) + ' a ' + Math.max(...f.realizaciones.map(z => z.n))]
        ] : [
          ['dibujo', 'las células del módulo 3, un patrón regular (no es CSR)'],
          ['puntos (n)', D4.m3.cells.n],
          ['R de Clark-Evans', n5(D4.m3.cells.clark_evans)]
        ]);
      };
      botones4(raiz, [1, 2, 3, 4, 5, 6].map(k => ({ etiqueta: 'realización ' + k, valor: k - 1 }))
        .concat([{ etiqueta: 'comparar: células (regular)', valor: 6 }]), k => { i = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulos 2 y 6 · la rejilla sobre Bogotá ----------------------
    // El contorno es el mismo que dibuja el mapa del módulo 1 (`GEOMAPAS['cap4-urbano']`); las celdas, sus
    // conteos, sus esperanzas y sus residuos los calculó R con `quadratcount()` y `quadrat.test()`.
    function contorno4() {
      const f = GEOMAPAS['cap4-urbano'].fuente;
      const c = f.caja, r = Math.max(c[2] - c[0], c[3] - c[1]);
      const cx = (c[0] + c[2]) / 2 - r / 2, cy = (c[1] + c[3]) / 2 - r / 2;
      return f.lineas.map(s => {
        const p = [];
        for (let k = 0; k < s.length; k += 2) p.push([s[k] / f.q * r + cx, s[k + 1] / f.q * r + cy]);
        return p;
      });
    }
    function montaRejilla(raiz, conSelector) {
      const R = D4.fig.rejilla, anillos = contorno4();
      let k = R.nxs.indexOf(10), vista = 'obs', sel = 0;
      const hoja = () => R.por_nx[k];
      const caja = () => { const h = R.por_nx[R.nxs.indexOf(10)]; return [h.xb[0], h.yb[0], h.xb[h.xb.length - 1], h.yb[h.yb.length - 1]]; };
      // De partida, la celda con más sedes.
      const masLlena = () => hoja().obs.indexOf(Math.max(...hoja().obs));
      const valor = (h, c) => vista === 'obs' ? h.obs[c] : (vista === 'esp' ? h.esp[c] : h.res[c]);
      const texto = (h, c) => vista === 'obs' ? String(h.obs[c]) : (vista === 'esp' ? n5(h.esp[c], h.esp[c] < 10 ? 1 : 0)
        : (h.res[c] < 0 ? '−' : '+') + n5(Math.abs(h.res[c]), Math.abs(h.res[c]) < 10 ? 1 : 0));
      const color = (h, c) => {
        if (vista === 'res') {
          const a = Math.min(1, Math.abs(h.res[c]) / 8) * 0.6 + 0.06;
          return h.res[c] < 0 ? `rgba(0,114,178,${a})` : `rgba(213,94,0,${a})`;
        }
        const tope = Math.max(...h.obs, ...h.esp);
        return `rgba(26,115,88,${0.06 + 0.55 * valor(h, c) / tope})`;
      };
      const g = plano4(raiz.querySelector('canvas'), caja, (ctx, X, Y) => {
        const h = hoja();
        const rect = c => [X(h.xb[h.i[c] - 1]), Y(h.yb[h.j[c]]), X(h.xb[h.i[c]]) - X(h.xb[h.i[c] - 1]), Y(h.yb[h.j[c] - 1]) - Y(h.yb[h.j[c]])];
        const contorno = () => {
          ctx.beginPath();
          anillos.forEach(a => { a.forEach((p, m) => m ? ctx.lineTo(X(p[0]), Y(p[1])) : ctx.moveTo(X(p[0]), Y(p[1]))); ctx.closePath(); });
        };
        // La rejilla entera, tenue: las celdas miden todas lo mismo sobre el papel.
        ctx.strokeStyle = 'rgba(1,40,32,.18)'; ctx.lineWidth = 1;
        h.xb.forEach(x => linea4(ctx, [[X(x), Y(h.yb[0])], [X(x), Y(h.yb[h.yb.length - 1])]]));
        h.yb.forEach(y => linea4(ctx, [[X(h.xb[0]), Y(y)], [X(h.xb[h.xb.length - 1]), Y(y)]]));
        // Cada celda, recortada contra la ventana: solo se rellena lo que cuenta.
        ctx.save(); contorno(); ctx.clip('evenodd');
        h.obs.forEach((v, c) => {
          const q = rect(c);
          ctx.fillStyle = color(h, c); ctx.fillRect(...q);
          ctx.strokeStyle = 'rgba(1,40,32,.55)'; ctx.strokeRect(...q);
        });
        ctx.restore();
        ctx.strokeStyle = '#012820'; ctx.lineWidth = 1; contorno(); ctx.stroke();
        // La cifra de cada celda, dentro de su trozo de ventana y solo si cabe: R da el centro y el radio
        // del mayor círculo que entra en él.
        const tam = rect(0)[2] >= 34 ? 11 : 9;
        ctx.font = 'bold ' + tam + 'px Montserrat, sans-serif';
        h.obs.forEach((v, c) => {
          const t = texto(h, c), hueco = 2 * h.rr[c] * (X(1) - X(0));
          if (Math.hypot(ctx.measureText(t).width, tam * 0.75) <= hueco + 3) rotulo4(ctx, t, X(h.rx[c]), Y(h.ry[c]), '#012820', tam);
        });
        const q = rect(sel);
        ctx.strokeStyle = '#fff'; ctx.lineWidth = 4; ctx.strokeRect(...q);
        ctx.strokeStyle = '#012820'; ctx.lineWidth = 2; ctx.strokeRect(...q);
      }, (x, y) => {
        const h = hoja();
        const c = h.obs.findIndex((v, m) => x >= h.xb[h.i[m] - 1] && x < h.xb[h.i[m]] && y >= h.yb[h.j[m] - 1] && y < h.yb[h.j[m]]);
        if (c >= 0) { sel = c; des.pon(sel); pinta(); }
      });
      // Las filas se cuentan de arriba abajo, como se ven.
      const nombre = c => { const h = hoja(); return 'fila ' + (h.nx - h.j[c] + 1) + ', columna ' + h.i[c]; };
      const pinta = () => {
        const h = hoja();
        g.draw();
        lectura4(raiz, [
          ['rejilla', h.nx + ' × ' + h.nx + ' · ' + h.celdas + ' celdas vivas'],
          ['en cada celda', vista === 'obs' ? 'sedes observadas' : (vista === 'esp' ? 'sedes esperadas, λ|A|' : 'residuo de Pearson')],
          ['celda marcada', nombre(sel)],
          ['dentro de la ventana', n5(h.dentro_pct[sel], 1) + ' % de la celda'],
          ['observadas', h.obs[sel]],
          ['esperadas', n5(h.esp[sel], 2)],
          ['residuo (O − E) / √E', (h.res[sel] < 0 ? '−' : '+') + n5(Math.abs(h.res[sel]), 2)],
          ['χ², la suma de los residuos al cuadrado', n5(h.chi2, 2)]
        ]);
      };
      const cont = raiz.querySelector('.simulador-controles');
      botones4(raiz, [{ etiqueta: 'observadas', valor: 'obs' }, { etiqueta: 'esperadas', valor: 'esp' },
                      { etiqueta: 'residuo de Pearson', valor: 'res' }], v => { vista = v; pinta(); }, 0);
      if (conSelector) {
        grupo4(raiz, 'nx', R.nxs.map((v, m) => [v + '×' + v, m]), k, v => {
          k = v; sel = masLlena(); des.pon(sel, hoja().obs.length - 1); pinta();
        });
      }
      sel = masLlena();
      const des = deslizador4(raiz, 'celda (flechas del teclado)', hoja().obs.length - 1, sel,
        c => nombre(c), c => { sel = c; pinta(); });
      pinta();
      return [g];
    }
    SIMULADORES['cap4-rejilla'] = function (raiz) { return montaRejilla(raiz, false); };
    SIMULADORES['cap4-rejilla-nx'] = function (raiz) { return montaRejilla(raiz, true); };

    // --- Módulo 7 · las distancias de G y de F ------------------------
    SIMULADORES['cap4-distancias'] = function (raiz) {
      const F = D4.fig.gf;
      let pat = 'redwood', fun = 'G', ir = 20;
      const lienzos = raiz.querySelectorAll('canvas');
      const d = () => F[pat];
      const plano = plano4(lienzos[0], () => { const v = d().ventana; return [v[0], v[1], v[2], v[3]]; }, (ctx, X, Y) => {
        const P = d(), r = P.r[ir], v = P.ventana;
        ctx.strokeStyle = 'rgba(1,40,32,.6)'; ctx.lineWidth = 1.2;
        ctx.strokeRect(X(v[0]), Y(v[3]), X(v[2]) - X(v[0]), Y(v[1]) - Y(v[3]));
        const desde = fun === 'G' ? [P.x, P.y] : [P.sx, P.sy];
        const hasta = fun === 'G' ? P.vecino : P.cercano;
        const dist = fun === 'G' ? P.d_g : P.d_f;
        dist.forEach((dd, k) => {
          const cuenta = dd <= r;
          const a = [X(desde[0][k]), Y(desde[1][k])], b = [X(P.x[hasta[k] - 1]), Y(P.y[hasta[k] - 1])];
          ctx.setLineDash(cuenta ? [] : [3, 4]);
          ctx.strokeStyle = cuenta ? (fun === 'G' ? '#1a7358' : '#c2500a') : 'rgba(90,100,110,.55)';
          ctx.lineWidth = cuenta ? 2.4 : 1;
          linea4(ctx, [a, b]);
        });
        ctx.setLineDash([]);
        P.x.forEach((x, k) => punto4(ctx, X(x), Y(P.y[k]), 3.4, '#012820'));
        if (fun === 'F') {
          P.sx.forEach((x, k) => {
            const a = X(x), b = Y(P.sy[k]), dentro = P.d_f[k] <= r;
            ctx.strokeStyle = dentro ? '#c2500a' : '#6b7280'; ctx.lineWidth = dentro ? 2.4 : 1.4;
            linea4(ctx, [[a - 4, b], [a + 4, b]]); linea4(ctx, [[a, b - 4], [a, b + 4]]);
          });
        }
      });
      const curva = new Chart(lienzos[1].getContext('2d'), {
        type: 'line', data: { datasets: [] },
        options: { responsive: true, maintainAspectRatio: false, parsing: false, animation: false,
          plugins: { legend: LEYENDA4 },
          scales: { x: { type: 'linear', title: { display: true, text: 'r (lados de la ventana)' } },
                    y: { min: 0, max: 1, title: { display: true, text: 'proporción' } } } }
      });
      const pinta = () => {
        const P = d(), r = P.r[ir];
        const total = fun === 'G' ? P.n : P.sx.length;
        const dist = (fun === 'G' ? P.d_g : P.d_f).slice().sort((a, b) => a - b);
        const escal = [{ x: 0, y: 0 }].concat(dist.map((dd, k) => ({ x: dd, y: (k + 1) / total })));
        escal.push({ x: P.r[P.r.length - 1], y: 1 });
        const cuenta = (fun === 'G' ? P.g_k : P.f_k)[ir];
        curva.data.datasets = [
          serie4({ label: fun + ' empírica de los segmentos', data: escal, stepped: true, tension: 0,
                   borderColor: fun === 'G' ? '#1a7358' : '#c2500a', borderWidth: 2.5 }),
          serie4(Object.assign({ label: 'CSR', data: curva4(P.r, P.csr) }, CSR4)),
          serie4({ label: 'r elegida', data: [{ x: r, y: 0 }, { x: r, y: 1 }], borderColor: '#7B3FA0', borderDash: [2, 3], tension: 0 })
        ];
        curva.options.scales.x.max = P.r[P.r.length - 1];
        curva.update();
        plano.draw();
        lectura4(raiz, [
          ['patrón', pat === 'cells' ? 'células (regular)' : 'secuoyas (agregado)'],
          ['se mide desde', fun === 'G' ? 'cada punto del patrón hasta su vecino' : 'cada sitio de la rejilla (cruces) hasta el punto más cercano'],
          ['r', n5(r, 4)],
          [fun === 'G' ? 'puntos con su vecino a r o menos' : 'cruces con un punto a r o menos', cuenta + ' de ' + total],
          [fun + '(r) sin corregir el borde', n5(cuenta / total, 3)],
          ['CSR a esa r', n5(P.csr[ir], 3)]
        ]);
      };
      botones4(raiz, [{ etiqueta: 'secuoyas', valor: 'redwood' }, { etiqueta: 'células', valor: 'cells' }], v => {
        pat = v; des.pon(ir); pinta();
      }, 0);
      grupo4(raiz, 'fun', [['G: punto → vecino', 'G'], ['F: sitio → punto', 'F']], 'G', v => { fun = v; pinta(); });
      const des = deslizador4(raiz, 'distancia r', d().r.length - 1, ir, k => n5(d().r[k], 4), k => { ir = k; pinta(); });
      pinta();
      return [plano, curva];
    };

    // --- Módulo 10 · los pesos de una pareja junto al borde -----------
    SIMULADORES['cap4-pesos'] = function (raiz) {
      const P = D4.fig.pesos;
      let corr = 'none', centro = 'i';
      const datos = () => centro === 'i'
        ? { c: [P.xi, P.yi], o: [P.xj, P.yj], lado: P.desde_i, nc: 'A', no: 'B' }
        : { c: [P.xj, P.yj], o: [P.xi, P.yi], lado: P.desde_j, nc: 'B', no: 'A' };
      const g = plano4(raiz.querySelector('canvas'), () => [-0.2, -0.2, 1.2, 1.2], (ctx, X, Y, s) => {
        const q = datos();
        const marco = (x0, y0, x1, y1) => ctx.strokeRect(X(x0), Y(y1), (x1 - x0) * s, (y1 - y0) * s);
        ctx.fillStyle = 'rgba(26,115,88,.05)'; ctx.fillRect(X(0), Y(1), s, s);
        ctx.strokeStyle = '#012820'; ctx.lineWidth = 1.6; marco(0, 0, 1, 1);
        P.x.forEach((x, k) => punto4(ctx, X(x), Y(P.y[k]), 2.2, 'rgba(100,116,139,.55)'));
        if (corr === 'translate') {
          // La ventana desplazada por el vector de A a B, y el solape de las dos.
          const hx = q.o[0] - q.c[0], hy = q.o[1] - q.c[1];
          const sx0 = Math.max(0, hx), sy0 = Math.max(0, hy), sx1 = Math.min(1, 1 + hx), sy1 = Math.min(1, 1 + hy);
          ctx.fillStyle = 'rgba(194,80,10,.16)'; ctx.fillRect(X(sx0), Y(sy1), (sx1 - sx0) * s, (sy1 - sy0) * s);
          ctx.setLineDash([6, 4]); ctx.strokeStyle = '#c2500a'; marco(hx, hy, 1 + hx, 1 + hy); ctx.setLineDash([]);
          rotulo4(ctx, 'solape', X((sx0 + sx1) / 2), Y(sy0) - 12, '#8a3a07', 12);
        }
        if (corr === 'isotropic') {
          const arco = (dentro) => {
            const N = 720;
            for (let m = 0; m < N; m++) {
              const a = m / N * 2 * Math.PI, b = (m + 1) / N * 2 * Math.PI;
              const x = q.c[0] + P.d * Math.cos((a + b) / 2), y = q.c[1] + P.d * Math.sin((a + b) / 2);
              const esta = x >= 0 && x <= 1 && y >= 0 && y <= 1;
              if (esta !== dentro || (!dentro && m % 8 > 3)) continue;
              linea4(ctx, [[X(q.c[0] + P.d * Math.cos(a)), Y(q.c[1] + P.d * Math.sin(a))],
                           [X(q.c[0] + P.d * Math.cos(b)), Y(q.c[1] + P.d * Math.sin(b))]]);
            }
          };
          ctx.strokeStyle = '#0072B2'; ctx.lineWidth = 4; arco(true);
          ctx.lineWidth = 1.5; arco(false);
        }
        if (corr === 'border') {
          ctx.setLineDash([6, 4]); ctx.strokeStyle = '#7B3FA0'; ctx.lineWidth = 1.6;
          marco(P.d, P.d, 1 - P.d, 1 - P.d);
          ctx.beginPath(); ctx.arc(X(q.c[0]), Y(q.c[1]), P.d * s, 0, 2 * Math.PI); ctx.stroke();
          ctx.setLineDash([]);
        }
        ctx.strokeStyle = '#012820'; ctx.lineWidth = 2; linea4(ctx, [[X(q.c[0]), Y(q.c[1])], [X(q.o[0]), Y(q.o[1])]]);
        punto4(ctx, X(q.c[0]), Y(q.c[1]), 6, '#012820');
        ctx.strokeStyle = '#012820'; ctx.lineWidth = 2; ctx.fillStyle = '#fff';
        ctx.beginPath(); ctx.arc(X(q.o[0]), Y(q.o[1]), 6, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
        rotulo4(ctx, 'A', X(P.xi) + 14, Y(P.yi) - 4);
        rotulo4(ctx, 'B', X(P.xj) - 14, Y(P.yj) - 4);
      });
      const pinta = () => {
        const q = datos(), L = q.lado;
        g.draw();
        const peso = corr === 'none' ? 1 : corr === 'translate' ? P.peso_traslacion : corr === 'isotropic' ? L.iso.peso : L.peso_borde;
        const comun = [
          ['corrección', CORR4[corr]], ['pareja', 'centro en ' + q.nc + ', vecina ' + q.no],
          ['distancia entre A y B', n5(P.d, 4)],
          ['distancia de ' + q.nc + ' al borde', n5(L.b, 4)]
        ];
        const propio = corr === 'none' ? [['qué mira', 'nada: la pareja se cuenta una vez']]
          : corr === 'translate' ? [['área del solape', n5(P.area_solape, 4) + ' de la ventana']]
          : corr === 'isotropic' ? [['circunferencia dentro de la ventana', n5(100 * L.iso.fraccion, 1) + ' %']]
          : [['¿sirve ' + q.nc + ' de centro a r = d?', L.dentro_de_borde ? 'sí: su disco cabe entero' : 'no: su disco se sale'],
             ['centros que quedan a esa r', P.m_r + ' de ' + P.n]];
        lectura4(raiz, comun.concat(propio, [['peso de la pareja', n5(peso, 3)]]));
      };
      botones4(raiz, ['none', 'translate', 'isotropic', 'border'].map(c => ({ etiqueta: CORR4[c], valor: c })),
               c => { corr = c; pinta(); }, 0);
      grupo4(raiz, 'centro', [['centro en A', 'i'], ['centro en B', 'j']], 'i', v => { centro = v; pinta(); });
      pinta();
      return [g];
    };

    // --- Módulo 11 · la envolvente se forma ---------------------------
    SIMULADORES['cap4-formacion'] = function (raiz) {
      const E = D4.fig.envolvente;
      let b = 0;
      const g = new Chart(raiz.querySelector('canvas').getContext('2d'), {
        type: 'line', data: { datasets: [] },
        options: { responsive: true, maintainAspectRatio: false, parsing: false, animation: false,
          plugins: { legend: { labels: Object.assign({}, LEYENDA4.labels,
                       { filter: it => !!it.text && it.text.charAt(0) !== ' ' }) },
                     tooltip: { enabled: false } },
          scales: ejesXY('r (lados de la ventana)', 'L(r) − r') }
      });
      const pinta = () => {
        const B = E.bandas[b], dib = Math.min(B.k, E.sims.length);
        const series = [
          serie4({ label: 'banda: cuantiles 2.5 a 97.5 de las ' + B.k, data: curva4(E.r, B.hi), borderColor: '#8a8a8a', borderWidth: 1,
                   fill: '+1', backgroundColor: 'rgba(138,138,138,0.28)', pointStyle: 'rect', tension: 0 }),
          serie4({ label: ' suelo', data: curva4(E.r, B.lo), borderColor: '#8a8a8a', borderWidth: 1, tension: 0 }),
          serie4({ label: 'observada (pinos)', data: curva4(E.r, E.obs), borderColor: '#1a7358', borderWidth: 3, tension: 0 }),
          serie4({ label: 'simulación nº ' + E.resaltada, data: curva4(E.r, E.sims[E.resaltada - 1]), borderColor: '#7B3FA0',
                   borderWidth: 3, borderDash: [9, 3, 2, 3], tension: 0 }),
          serie4(Object.assign({ label: 'CSR (teórica)', data: curva4(E.r, E.r.map(() => 0)) }, CSR4))
        ];
        for (let k = 0; k < dib; k++) {
          if (k === E.resaltada - 1) continue;
          series.push({ label: k === (E.resaltada === 1 ? 1 : 0) ? 'simulaciones de CSR' : ' ' + k,
            data: curva4(E.r, E.sims[k]), borderColor: 'rgba(63,74,85,' + (dib > 40 ? 0.16 : 0.34) + ')',
            backgroundColor: 'rgba(63,74,85,.34)', borderWidth: 1, pointRadius: 0, pointStyle: 'line', tension: 0 });
        }
        g.data.datasets = series;
        g.update();
        lectura4(raiz, [
          ['simulaciones acumuladas', miles4(B.k)],
          ['curvas dibujadas', dib + (B.k > dib ? ' (las demás no se dibujan: serían una mancha)' : '')],
          ['se salen de su banda en algún r', B.fuera + ' de ' + miles4(B.k) + ' (' + n5(B.pct, 1) + ' %)'],
          ['la banda deja fuera, en un mismo r', 'como mucho ' + B.en_un_r + ' de ' + miles4(B.k) + ' (' + n5(B.en_un_r_pct, 1) + ' %)'],
          ['la simulación nº ' + E.resaltada, 'es CSR y se sale; en r = ' + n5(E.r_sale, 3) + ' es donde más']
        ]);
      };
      botones4(raiz, E.bandas.map((z, k) => ({ etiqueta: z.k + ' simulaciones', valor: k })), k => { b = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 2 · contar en cuadrantes -----------------------------
    SIMULADORES['cap4-cuadrantes'] = function (raiz) {
      const q = D4.m2.urbana, h = D4.m2.urbana_hist;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        data: {
          // Cada rótulo es el TRAMO que cuenta la barra, no su punto medio.
          labels: h.centros.map((c, k) => n5(h.bordes[k], 0) + '–' + n5(h.bordes[k + 1], 0)),
          datasets: [
            // Las barras DETRÁS de las líneas (`order` mayor se pinta antes):
            // la primera clase espera 13 celdas y tiene 17, y con la barra
            // delante el arranque de la línea quedaba tapado.
            { type: 'bar', label: 'celdas observadas', pointStyle: 'rect', data: h.conteo,
              backgroundColor: C4.verde, order: 1 },
            // LA REFERENCIA DEL POISSON HOMOGÉNEO DE VERDAD: cada celda, una
            // Poisson de media su propia esperanza, la del área recortada
            // (auditoría R2, V02). Rotulada «Poisson homogéneo» y no «λ
            // constante»: una λ constante con puntos agrupados da otra cola. La de media común se queda, fina y en gris, rotulada
            // como lo que es: la referencia que el recuadro del módulo descarta.
            // Rótulos cortos: a 375 px los largos se cortaban, y el pie y la
            // prosa ya dicen qué es cada línea.
            serie4(Object.assign({ type: 'line', label: 'Poisson homogéneo, celda a celda',
              data: h.teorico, tension: 0.3, order: 0 }, CSR4)),
            serie4({ type: 'line', label: 'media común, que aquí no vale',
              data: h.teorico_media_comun, borderColor: '#8a8a8a', borderWidth: 2,
              borderDash: [2, 3], tension: 0.3, order: 0 })
          ]
        },
        options: { responsive: true, maintainAspectRatio: false,
          // La leyenda en el orden del pie, no en el de `order`.
          plugins: { legend: { labels: Object.assign({ sort: (a, b) => a.datasetIndex - b.datasetIndex }, LEYENDA4.labels) } },
          scales: { y: { beginAtZero: true, title: { display: true, text: 'celdas' } },
                    x: { title: { display: true, text: 'sedes en la celda (tramo)' },
                         ticks: { callback: function (v) { return this.getLabelForValue(v); } } } } }
      });
      lectura4(raiz, [
        ['rejilla', q.nx + ' × ' + q.ny],
        ['celdas vivas', q.celdas],
        ['índice de dispersión', n5(q.dispersion, 3)],
        // LA NULA CORRECTA, y no el 1 de Poisson. Esta fila decía «bajo
        // Poisson valdría 1» sobre una rejilla recortada donde vale 15,23: es
        // el defecto R1 del A.30.3, que se arregló en la prosa y en el quiz y
        // se quedó vivo AQUÍ. Tres superficies para una misma afirmación —el
        // párrafo, la lectura del simulador y la retroalimentación— y la del
        // medio no la mira ningún auditor.
        ['bajo Poisson valdría', n5(q.dispersion_nula, 2) + ' · no 1, porque las celdas no miden igual'],
        ['χ²', n5(q.chi2, 2)],
        ['la celda más poblada', q.maximo + ' sedes'],
        ['celdas con esperanza &lt; 5', q.celdas_esperanza_baja]
      ]);
      return [g];
    };

    // --- Módulo 3 · los tres regímenes -------------------------------
    // Los cinco en el MISMO eje: la distancia al vecino en veces la que daría el azar (u = d / d̄ de CSR),
    // en porcentaje de los puntos y con el eje vertical fijo. El color y el veredicto salen del campo
    // `regimen` que escribe R, y la leyenda lo dice con palabras.
    SIMULADORES['cap4-regimenes'] = function (raiz) {
      const CLAVES = ['cells', 'swedishpines', 'japanesepines', 'redwood', 'bogota'];
      const ETQ = ['Células', 'Pinos suecos', 'Pinos japoneses', 'Secuoyas', 'Sedes de Bogotá'];
      const COLOR = { regular: '#0072B2', aleatorio: '#1a7358', agregado: '#D55E00', 'hacia agregado': '#D55E00' };
      const F = D4.fig.regimenes, br = F.bordes;
      const num = x => String(x);
      let i = 0;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        data: { labels: F.csr_pct.map((c, k) => num(br[k]) + '–' + num(br[k + 1])), datasets: [] },
        options: { responsive: true, maintainAspectRatio: false,
          plugins: { legend: { labels: LEYENDA4.labels } },
          scales: { y: { beginAtZero: true, max: 60, title: { display: true, text: '% de los puntos' } },
                    x: { offset: true, title: { display: true, text: 'distancia al vecino ÷ la media del azar' },
                         ticks: { maxRotation: 90, callback: function (v) { return this.getLabelForValue(v); } } } } }
      });
      const pinta = () => {
        const d = D4.m3[CLAVES[i]], h = F[CLAVES[i]];
        g.data.datasets = [
          { type: 'bar', label: 'patrón: ' + d.regimen, data: h.pct, backgroundColor: COLOR[d.regimen], pointStyle: 'rect', order: 1 },
          serie4(Object.assign({ type: 'line', label: 'CSR, sin contar el borde', data: F.csr_pct, order: 0, tension: 0.3 }, CSR4))
        ];
        g.update();
        const dec = x => n5(x, x > 10 ? 1 : 4);
        lectura4(raiz, [
          ['patrón', d.nombre], ['n', miles4(d.n)],
          ['d̄ observada', dec(d.nn_media) + (CLAVES[i] === 'bogota' ? ' m' : '')],
          ['d̄ bajo azar', dec(d.nn_esperada) + (CLAVES[i] === 'bogota' ? ' m' : '')],
          ['R de Clark-Evans', n5(d.clark_evans)],
          ['régimen', d.regimen],
          ['fuera del eje (más de ' + num(br[br.length - 1]) + ' veces)', h.fuera + ' de ' + miles4(d.n) +
            (h.fuera ? '; la mayor, ' + n5(h.u_max, 1) + ' veces (' + miles4(h.d_max) + ' m)' : '')]
        ]);
      };
      botones4(raiz, CLAVES.map((c, k) => ({ etiqueta: ETQ[k], valor: k })),
               k => { i = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 4 · las dos propiedades de CSR -----------------------
    SIMULADORES['cap4-poisson'] = function (raiz) {
      const m = D4.m4;
      let vista = 'conteo';
      const ctx = raiz.querySelector('canvas').getContext('2d');
      // En la vista de R, dos rayas verticales: R = 1 y la R de los pinos japoneses, que son los de la
      // misma n que λ y la misma ventana. Se colocan interpolando entre los centros de las barras.
      const MARCAS = [{ v: 1, t: 'R = 1', trazo: [], color: '#012820' },
                      { v: D4.m3.japanesepines.clark_evans, t: 'pinos japoneses', trazo: [6, 4], color: '#c2500a' }];
      const rayas = { id: 'rayas4', afterDatasetsDraw(ch) {
        if (vista !== 'R') return;
        const c = m.R_csr.hist_centros, x = ch.scales.x, a = ch.chartArea;
        MARCAS.forEach((q, k) => {
          const i = c.findIndex(z => z >= q.v);
          if (i < 1) return;
          const px = x.getPixelForValue(i - 1) + (q.v - c[i - 1]) / (c[i] - c[i - 1]) * (x.getPixelForValue(i) - x.getPixelForValue(i - 1));
          const t = ch.ctx;
          t.save(); t.strokeStyle = q.color; t.lineWidth = 2; t.setLineDash(q.trazo);
          t.beginPath(); t.moveTo(px, a.top); t.lineTo(px, a.bottom); t.stroke();
          t.font = 'bold 11px Montserrat, sans-serif'; t.textAlign = k ? 'left' : 'right';
          rotulo4(t, q.t, px + (k ? 1 : -1) * (t.measureText(q.t).width / 2 + 5), a.top + 9 + 16 * k, q.color, 11);
          t.restore();
        });
      } };
      const g = new Chart(ctx, {
        data: { labels: [], datasets: [] },
        plugins: [rayas],
        options: { responsive: true, maintainAspectRatio: false,
          plugins: { legend: { labels: LEYENDA4.labels } },
          scales: { y: { beginAtZero: true, title: { display: true, text: 'realizaciones' } },
                    x: { type: 'category', offset: true, ticks: { callback: function (v) { return this.getLabelForValue(v); } }, title: { display: true, text: '' } } } }
      });
      const pinta = () => {
        if (vista === 'conteo') {
          g.data.labels = m.hist_k;
          g.data.datasets = [
            { type: 'bar', label: 'realizaciones', data: m.hist_obs, backgroundColor: C4.verde, pointStyle: 'rect' },
            serie4(Object.assign({ type: 'line', label: 'Poisson teórica', data: m.hist_teorico, tension: 0.3 }, CSR4))
          ];
          g.options.scales.x.title.text = 'puntos en la realización';
          lectura4(raiz, [
            ['realizaciones', miles4(m.n_realizaciones)],
            ['λ|W|', m.lambda],
            ['media del conteo', n5(m.conteo_media, 3)],
            ['varianza del conteo', n5(m.conteo_var, 3)],
            ['recorrido', m.conteo_min + ' – ' + m.conteo_max]
          ]);
        } else {
          g.data.labels = m.R_csr.hist_centros.map(c => n5(c, 3));
          g.data.datasets = [
            { type: 'bar', label: 'R de realizaciones de azar puro',
              data: m.R_csr.hist_conteo, backgroundColor: C4.morado, pointStyle: 'rect' }
          ];
          g.options.scales.x.title.text = 'índice de Clark-Evans';
          lectura4(raiz, [
            ['media de R', n5(m.R_csr.media)],
            ['recorrido', n5(m.R_csr.min, 3) + ' – ' + n5(m.R_csr.max, 3)],
            ['intervalo central 95 %', n5(m.R_csr.q025, 3) + ' – ' + n5(m.R_csr.q975, 3)],
            ['darían «agregado» leyendo R &lt; 1', miles4(m.R_csr.bajo_1) + ' de ' + miles4(m.R_csr.n)],
            ['raya continua', 'R = 1'],
            ['raya a trazos', 'pinos japoneses (n = ' + D4.m3.japanesepines.n + ', misma ventana): ' + n5(D4.m3.japanesepines.clark_evans)]
          ]);
        }
        g.update();
      };
      botones4(raiz, [{ etiqueta: '(1) el número de puntos', valor: 'conteo' },
                      { etiqueta: '(2) cuánto se mueve R', valor: 'R' }],
               v => { vista = v; pinta(); });
      pinta();
      return [g];
    };

    // --- Módulo 6 · el barrido del cuadrante -------------------------
    SIMULADORES['cap4-barrido'] = function (raiz) {
      const CLAVES = ['redwood', 'japanesepines', 'bogota'];
      const ETQ = ['Secuoyas (agregado)', 'Pinos japoneses (aleatorio)', 'Sedes de Bogotá'];
      let i = 0;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        data: { labels: [], datasets: [] },
        options: { responsive: true, maintainAspectRatio: false,
          // El color codifica «rechaza al 5 %» y una leyenda de un solo
          // recuadro gris rotulado «χ²» decía justo lo contrario. Se
          // apaga y el código de color va en el pie, en palabras.
          plugins: { legend: { display: false },
            // El tooltip dice el porqué de la barra pálida: cuántas de las
            // celdas vivas de ESA rejilla esperan menos de 5 puntos.
            tooltip: { callbacks: {
              // El rótulo del eje lleva dos líneas (lado y sí/no): el lado sale del dato.
              title: its => { const v = D4.m6[CLAVES[i]].nx[its[0].dataIndex]; return 'rejilla ' + v + '×' + v; },
              label: it => it.dataset.label + ' = ' + n5(it.raw, 2),
              afterLabel: it => {
                if (it.dataset.type !== 'bar') return [];
                const b = D4.m6[CLAVES[i]], k = it.dataIndex;
                const c = D4.fig.critico[CLAVES[i]];
                return [b.celdas_esperanza_baja[k] + ' de ' + b.celdas[k] + ' celdas vivas con esperanza < 5',
                        'rechaza si χ² < ' + n5(c.crit_inf[k], 2) + ' o > ' + n5(c.crit_sup[k], 2)];
              } } } },
          scales: { y: { type: 'logarithmic', title: { display: true, text: 'χ² (escala log)' } },
                    // `offset`: sin él, las barras de los extremos se dibujan a la mitad.
                    x: { type: 'category', offset: true, ticks: { maxRotation: 0, autoSkip: false,
                      // En el teléfono, diez «no» a tamaño normal se tocan.
                      font: c => ({ size: c.chart.width < 420 ? 9.5 : 12 }),
                      callback: function (v) { return this.getLabelForValue(v); } }, title: { display: true, text: 'lado de la rejilla (nx) · ¿rechaza?' } } } }
      });
      const pinta = () => {
        const b = D4.m6[CLAVES[i]];
        // El rótulo dice «sí» o «no» debajo de cada rejilla: el rechazo no se sabe solo por el color.
        g.data.labels = b.nx.map((v, k) => [String(v), b.rechaza[k] ? 'sí' : 'no']);
        // DOS CODIFICACIONES, una por cada pregunta del módulo. El color dice
        // si esa rejilla rechaza al 5 %; el relleno, si respeta el supuesto
        // del χ²: llena si ninguna celda viva espera menos de 5 puntos,
        // pálida con borde si alguna sí. La lectura decía «esperanza < 5
        // desde nx = 3» para Bogotá, y era falso: la ventana recorta las
        // celdas, y la de 5×5 lo respeta después de que 3×3 y 4×4 lo
        // rompieran. «Desde» solo vale con celdas iguales, así que la
        // lectura enumera las rejillas en vez de dar un umbral.
        const rompe = b.celdas_esperanza_baja.map(v => v > 0);
        const base = b.rechaza.map(r => r ? C4.rojo : C4.gris);
        const cr = D4.fig.critico[CLAVES[i]];
        const raya = (label, data) => ({ type: 'line', label: label, data: data, borderColor: '#012820', borderWidth: 1.5,
          borderDash: [6, 3], pointStyle: 'line', pointRadius: 6, pointBorderWidth: 2.5, pointBorderColor: '#012820', tension: 0, order: 0 });
        g.data.datasets = [{ type: 'bar', label: 'χ²', data: b.chi2, order: 1,
          backgroundColor: base.map((c, k) => rompe[k] ? c + '40' : c),
          borderColor: base, borderWidth: rompe.map(r => r ? 1.5 : 0) },
          raya('valor crítico superior', cr.crit_sup), raya('valor crítico inferior', cr.crit_inf)];
        g.options.scales.y.min = Math.min.apply(null, b.chi2.concat(cr.crit_inf)) / 2;
        g.update();
        const rech = b.rechaza.reduce((a, v) => a + v, 0);
        const rejillas = pred => {
          const ks = b.nx.filter((_, k) => pred(k)).map(v => v + '×' + v);
          return ks.length ? ks.join(', ') : 'ninguna';
        };
        lectura4(raiz, [
          ['patrón', ETQ[i]],
          ['rechazan al 5 %', rech + ' de ' + b.nx.length],
          ['las que no', rejillas(k => !b.rechaza[k])],
          ['respetan el supuesto', rejillas(k => !rompe[k])],
          ['lo respetan y rechazan', rejillas(k => !rompe[k] && b.rechaza[k])],
          ['χ² con nx = 2', n5(b.chi2[0], 2)],
          ['χ² con nx = 20', n5(b.chi2[b.chi2.length - 1], 2)]
        ]);
      };
      botones4(raiz, CLAVES.map((c, k) => ({ etiqueta: ETQ[k], valor: k })),
               k => { i = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 7 · G y F --------------------------------------------
    SIMULADORES['cap4-gf'] = function (raiz) {
      const CLAVES = ['cells', 'japanesepines', 'redwood', 'bogota'];
      const ETQ = ['Células', 'Pinos japoneses', 'Secuoyas', 'Sedes de Bogotá'];
      let i = 2;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'line', data: { datasets: [] },
        options: { responsive: true, maintainAspectRatio: false, parsing: false,
          plugins: { legend: LEYENDA4 }, scales: ejesXY('r', 'probabilidad') }
      });
      const pinta = () => {
        const d = D4.m7[CLAVES[i]];
        // UNA SOLA CURVA DE CSR, y no dos. Había una «G bajo CSR» y una
        // «F bajo CSR», cada una de su color, y el módulo dice que son la
        // misma función: dibujadas así parecían dos referencias. Se pinta
        // la de F, que es la fórmula evaluada en sus nodos exactos.
        // Y LA G SIN CORREGIR, que el párrafo de Kaplan-Meier decía dibujar
        // («por eso el capítulo dibuja las dos») y no se dibujaba: estaba
        // en el JSON y nada la leía. En los de libro enseña cuánto mueve la
        // corrección —en las células, más de una décima—; en Bogotá es la
        // única que enseña el átomo en r = 0.
        // Va la ÚLTIMA y punteada: Chart.js pinta en orden, y debajo de la
        // verde no se veía ni el salto que justifica dibujarla.
        g.data.datasets = [
          serie4({ label: 'G corregida', data: curva4(d.r_g, d.g_obs), borderColor: C4.verde }),
          serie4({ label: 'F corregida', data: curva4(d.r_f, d.f_obs), borderColor: C4.naranja }),
          serie4(Object.assign({ label: 'CSR, la de las dos', data: curva4(d.r_f, d.f_teo) }, CSR4)),
          serie4({ label: 'G sin corregir', data: curva4(d.r_g, d.g_emp), borderColor: C4.morado,
            borderWidth: 2.5, borderDash: [2, 3], tension: 0 })
        ];
        g.options.scales.x.title.text = ejeR4(CLAVES[i]);
        g.update();
        // LAS FILAS VAN EN EL ORDEN EN QUE LAS LEE LA PROSA —las tres
        // medianas, los sitios de F, el átomo— y se llaman como ella. Antes
        // la CSR salía como «las dos, bajo CSR», que sin el párrafo al lado
        // no decía qué eran esas dos.
        const dec = x => n5(x, x > 10 ? 2 : 5);
        lectura4(raiz, [
          ['patrón', d.nombre], ['n', miles4(d.n)],
          ['mediana de G, sin corregir', dec(d.g_mediana)],
          ['mediana de F', dec(d.f_mediana)],
          ['mediana de las dos bajo CSR', dec(d.csr_mediana)],
          ['sitios de F dentro de la ventana', miles4(d.f_sitios) + ' de ' + miles4(d.f_rejilla)],
          ['puntos coincidentes', d.coincidentes],
          ['G sin corregir en r = 0', n5(d.g_emp_en_cero, 6)]
        ]);
      };
      botones4(raiz, CLAVES.map((c, k) => ({ etiqueta: ETQ[k], valor: k })),
               k => { i = k; pinta(); }, 2);
      pinta();
      return [g];
    };

    // --- Módulo 7 · la función J -------------------------------------
    // La J viene hecha del precálculo, con G y F por muestra reducida y
    // solo donde F <= 0,9. Aquí no se divide nada: un cociente calculado en
    // el navegador sería una cifra que no auditó nadie.
    // EJE LINEAL, NO LOGARÍTMICO. En escala log J = 1 quedaría en el centro,
    // pero la J de las secuoyas llega a 0 —todas las plántulas que cuentan
    // tienen ya vecina— y el cero no existe en un eje log: la curva se
    // cortaría justo en el punto que el módulo comenta.
    // Y LA LECTURA NO DA RÉGIMEN, por la lección que ya dejó `cap4-kl`: sin
    // banda del azar, una J de 1,5 no distingue un patrón regular de unos
    // pinos aleatorios, y el módulo lo enseña con esos mismos pinos.
    SIMULADORES['cap4-j'] = function (raiz) {
      const CLAVES = ['cells', 'japanesepines', 'redwood', 'bogota'];
      const ETQ = ['Células', 'Pinos japoneses', 'Secuoyas', 'Sedes de Bogotá'];
      let i = 1;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'line', data: { datasets: [] },
        options: { responsive: true, maintainAspectRatio: false, parsing: false,
          plugins: { legend: LEYENDA4 }, scales: ejesXY('r', 'J(r)') }
      });
      const pinta = () => {
        const d = D4.m7[CLAVES[i]];
        g.data.datasets = [
          serie4({ label: 'J observada', data: curva4(d.r_j, d.j_obs), borderColor: C4.morado }),
          serie4(Object.assign({ label: 'CSR (J = 1)', data: curva4(d.r_j, d.r_j.map(() => 1)) }, CSR4))
        ];
        g.options.scales.x.title.text = ejeR4(CLAVES[i]);
        g.update();
        const dec = x => n5(x, x > 10 ? 1 : 4);
        lectura4(raiz, [
          ['patrón', d.nombre],
          ['tramo dibujado', 'r ≤ ' + dec(d.j_r_lim) + ', donde F ≤ ' + n5(D4.m7.j_umbral_f, 1)],
          ['J en r = 0', n5(d.j_en_cero, 4)],
          ['J mínima', n5(d.j_min, 4) + ' en r = ' + dec(d.r_j_min)],
          ['J máxima', n5(d.j_max, 4) + ' en r = ' + dec(d.r_j_max)],
          ['distancias con J &lt; 1', d.j_bajo_1 + ' de ' + d.j_nodos]
        ]);
      };
      botones4(raiz, CLAVES.map((c, k) => ({ etiqueta: ETQ[k], valor: k })),
               k => { i = k; pinta(); }, 1);
      pinta();
      return [g];
    };

    // --- Módulo 8 · K y L --------------------------------------------
    SIMULADORES['cap4-kl'] = function (raiz) {
      const CLAVES = ['cells', 'japanesepines', 'redwood', 'bogota'];
      const ETQ = ['Células', 'Pinos japoneses', 'Secuoyas', 'Sedes de Bogotá'];
      let i = 3, vista = 'L';
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'line', data: { datasets: [] },
        options: { responsive: true, maintainAspectRatio: false, parsing: false,
          plugins: { legend: LEYENDA4 }, scales: ejesXY('r', '') }
      });
      const pinta = () => {
        const d = D4.m8[CLAVES[i]];
        if (vista === 'K') {
          g.data.datasets = [
            serie4({ label: 'K observada', data: curva4(d.r, d.k_obs), borderColor: C4.verde }),
            serie4(Object.assign({ label: 'K bajo CSR (π r²)', data: curva4(d.r, d.k_teo) }, CSR4))
          ];
          g.options.scales.y.title.text = CLAVES[i] === 'bogota' ? 'K(r) (m²)' : 'K(r) (lados²)';
        } else {
          g.data.datasets = [
            serie4({ label: 'L(r) − r', data: curva4(d.r, d.l_menos_r), borderColor: C4.naranja }),
            serie4(Object.assign({ label: 'CSR', data: curva4(d.r, d.r.map(() => 0)) }, CSR4))
          ];
          g.options.scales.y.title.text = CLAVES[i] === 'bogota' ? 'L(r) − r (metros)' : 'L(r) − r (lados)';
        }
        g.options.scales.x.title.text = ejeR4(CLAVES[i]);
        g.update();
        // LO QUE ESTA LECTURA PUEDE DECIR Y LO QUE NO. Antes ponía
        // «regular» en cuanto L − r salía negativa, así que a los pinos
        // japoneses —los ALEATORIOS del capítulo— los llamaba regulares, y
        // ningún patrón podía salir compatible con CSR. Pero este simulador
        // no tiene banda del azar: una desviación sola no establece un
        // régimen, que es exactamente lo que enseña el módulo 4. Así que
        // dice hacia dónde se va la curva, con su signo, y deja el
        // veredicto para la envolvente del módulo 11.
        lectura4(raiz, [
          ['patrón', d.nombre], ['corrección', CORR4[d.correccion]],
          ['L − r en el máximo', (d.desvio_con_signo > 0 ? '+' : '−')
            + n5(Math.abs(d.desvio_con_signo), Math.abs(d.desvio_con_signo) > 10 ? 2 : 5)],
          ['a distancia r', n5(d.r_max_desvio, d.r_max_desvio > 10 ? 0 : 4)],
          ['hacia dónde', d.desvio_con_signo > 0
            ? 'por encima de la recta (agregación)'
            : 'por debajo de la recta (regularidad)'],
          ['¿es significativo?', 'hace falta la envolvente del módulo 11']
        ]);
      };
      const cont = raiz.querySelector('.simulador-controles');
      botones4(raiz, CLAVES.map((c, k) => ({ etiqueta: ETQ[k], valor: k })),
               k => { i = k; pinta(); }, 3);
      const sep = document.createElement('span');
      sep.className = 'sim-sep';
      cont.appendChild(sep);
      [['Ver K', 'K'], ['Ver L − r', 'L']].forEach(([etq, v], j) => {
        const b = document.createElement('button');
        b.className = 'sim-btn' + (v === vista ? ' active' : '');
        b.dataset.grupo = 'vista';
        b.setAttribute('aria-pressed', v === vista ? 'true' : 'false');
        b.textContent = etq;
        b.onclick = () => {
          cont.querySelectorAll('.sim-btn[data-grupo="vista"]').forEach(x => {
            x.classList.remove('active');
            x.setAttribute('aria-pressed', 'false');
          });
          b.classList.add('active');
          b.setAttribute('aria-pressed', 'true');
          vista = v; pinta();
        };
        cont.appendChild(b);
      });
      pinta();
      return [g];
    };

    // --- Módulo 9 · K contra g ---------------------------------------
    SIMULADORES['cap4-kg'] = function (raiz) {
      const CLAVES = ['cells', 'japanesepines', 'redwood', 'bogota'];
      const ETQ = ['Células', 'Pinos japoneses', 'Secuoyas', 'Sedes de Bogotá'];
      let i = 2;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'line', data: { datasets: [] },
        // UN SOLO EJE, el de la razón contra CSR (auditoría R2, V07). Hasta
        // entonces g iba en el izquierdo y K/K teórica en el derecho, cada
        // uno con su escala, y la única gris era g = 1: en los pinos, 62 de
        // los 100 nodos de K quedaban al otro lado de ella, y K parecía por
        // encima de CSR cuando el módulo 8 publica L − r negativa. Las dos
        // son razones contra lo que valdrían bajo CSR, y las dos valen 1
        // ahí, así que una sola gris sirve para las dos, como en la gráfica
        // de la animación `cap4-kanillo`.
        options: { responsive: true, maintainAspectRatio: false, parsing: false,
          scales: {
            x: { type: 'linear', title: { display: true, text: 'r' } },
            // (la unidad de r cambia con el patrón; la pone `pinta`)
            // `suggestedMin`: en Bogotá las dos razones no bajan de 1, y sin
            // esto la gris caía justo en el borde inferior del gráfico.
            y: { suggestedMin: 0.9, title: { display: true, text: 'razón contra CSR' } }
          }, plugins: { legend: LEYENDA4 } }
      });
      const pinta = () => {
        const gg = D4.m9[CLAVES[i]], kk = D4.m8[CLAVES[i]];
        const razon = kk.r.map((r, j) => kk.k_teo[j] > 0 ? kk.k_obs[j] / kk.k_teo[j] : null);
        const r0 = Math.min(gg.r[0], kk.r[0]);
        const r1 = Math.max(gg.r[gg.r.length - 1], kk.r[kk.r.length - 1]);
        g.data.datasets = [
          serie4({ label: 'g(r): mira solo el anillo', data: curva4(gg.r, gg.g_obs), borderColor: C4.morado }),
          serie4({ label: 'K observada / K teórica', data: curva4(kk.r, razon), borderColor: C4.verde }),
          serie4(Object.assign({ label: 'CSR: 1 (para las dos)', data: [{ x: r0, y: 1 }, { x: r1, y: 1 }] }, CSR4))
        ];
        g.options.scales.x.title.text = ejeR4(CLAVES[i]);
        g.update();
        lectura4(raiz, [
          ['patrón', gg.nombre],
          ['g máxima', n5(gg.g_max, 3)],
          ['a distancia r', n5(gg.r_g_max, gg.r_g_max > 10 ? 0 : 4)],
          // DOS CIFRAS, Y NO SON LA MISMA. Esta fila decía «g vuelve a 1
          // pasada r» y enseñaba `r_ultimo_cruce`, que es el último r en
          // que g se APARTA de 1 en cualquier dirección: sobre los pinos y
          // las secuoyas cae en el último nodo del barrido, donde g vale
          // 1.21 y 0.76. El regreso a 1 es `r_vuelve_a_1`, que es la que
          // usa la prosa y la que vale «hasta dónde llega el exceso»; y es
          // nula cuando g no vuelve dentro del rango medido.
          ['g vuelve a 1 en r', gg.r_vuelve_a_1 == null ? 'no vuelve en las distancias calculadas'
             : n5(gg.r_vuelve_a_1, gg.r_vuelve_a_1 > 10 ? 0 : 4)],
          ['último r con g lejos de 1', n5(gg.r_ultimo_cruce, gg.r_ultimo_cruce > 10 ? 0 : 4)],
          ['máx |L − r| de K', n5(kk.max_desvio, kk.max_desvio > 10 ? 2 : 5)]
        ]);
      };
      botones4(raiz, CLAVES.map((c, k) => ({ etiqueta: ETQ[k], valor: k })),
               k => { i = k; pinta(); }, 2);
      pinta();
      return [g];
    };

    // --- Módulo 9 · las seis funciones, lado a lado ------------------
    // LAS MISMAS CURVAS de `cap4-gf`, `cap4-j`, `cap4-kl` y `cap4-kg`, y
    // nada más: el panel no calcula ninguna, las pone juntas para que la
    // tabla de las direcciones se compruebe sobre un mismo patrón de una
    // vez. Cada recuadro lleva su curva en el color que tenía en su módulo
    // y su referencia de CSR siempre igual, gris punteada.
    // SIN LEYENDA: seis leyendas en seis recuadros pequeños se comen el
    // gráfico, y la prosa que precede al panel dice qué es cada trazo. El
    // nombre de cada función va en la etiqueta del recuadro.
    // Y LA LECTURA NO DA RÉGIMEN, por la misma razón que `cap4-kl` y
    // `cap4-j`: sin la banda del azar, una desviación sola no lo establece.
    SIMULADORES['cap4-seis'] = function (raiz) {
      const CLAVES = ['cells', 'japanesepines', 'redwood', 'bogota'];
      const ETQ = ['Células', 'Pinos japoneses', 'Secuoyas', 'Sedes de Bogotá'];
      let i = 2;
      const plana = (rs, v) => rs.map(() => v);
      const PANELES = [
        { eje: 'G(r)', color: C4.verde,
          obs: k => curva4(D4.m7[k].r_g, D4.m7[k].g_obs), csr: k => curva4(D4.m7[k].r_g, D4.m7[k].g_teo) },
        { eje: 'F(r)', color: C4.naranja,
          obs: k => curva4(D4.m7[k].r_f, D4.m7[k].f_obs), csr: k => curva4(D4.m7[k].r_f, D4.m7[k].f_teo) },
        { eje: 'J(r)', color: C4.morado,
          obs: k => curva4(D4.m7[k].r_j, D4.m7[k].j_obs), csr: k => curva4(D4.m7[k].r_j, plana(D4.m7[k].r_j, 1)) },
        // K contra πr², no en m²: contra la parábola no se distinguía nada a r pequeño.
        { eje: 'K(r) / πr²', color: C4.verde,
          obs: k => curva4(D4.m8[k].r, D4.m8[k].k_obs.map((v, j) => D4.m8[k].k_teo[j] > 0 ? v / D4.m8[k].k_teo[j] : null)),
          csr: k => curva4(D4.m8[k].r, plana(D4.m8[k].r, 1)) },
        { eje: 'L(r) − r', color: C4.naranja,
          obs: k => curva4(D4.m8[k].r, D4.m8[k].l_menos_r), csr: k => curva4(D4.m8[k].r, plana(D4.m8[k].r, 0)) },
        { eje: 'g(r)', color: C4.morado,
          obs: k => curva4(D4.m9[k].r, D4.m9[k].g_obs), csr: k => curva4(D4.m9[k].r, D4.m9[k].g_teo) }
      ];
      const lienzos = raiz.querySelectorAll('canvas');
      const graficos = PANELES.map((p, j) => new Chart(lienzos[j].getContext('2d'), {
        type: 'line', data: { datasets: [] },
        options: { responsive: true, maintainAspectRatio: false, parsing: false,
          plugins: { legend: { display: false } },
          scales: ejesXY('r', p.eje) }
      }));
      const pinta = () => {
        const k = CLAVES[i];
        PANELES.forEach((p, j) => {
          graficos[j].data.datasets = [
            serie4({ label: p.eje + ' observada', data: p.obs(k), borderColor: p.color }),
            serie4(Object.assign({ label: p.eje + ' bajo CSR', data: p.csr(k) }, CSR4))
          ];
          graficos[j].options.scales.x.title.text = ejeR4(k);
          graficos[j].options.scales.y.title.text = p.eje + (p.eje === 'L(r) − r' ? (k === 'bogota' ? ' (m)' : ' (lados)') : '');
          graficos[j].update();
        });
        const a = D4.m7[k], b = D4.m8[k], c = D4.m9[k];
        const dec = x => n5(x, x > 10 ? 2 : 5);
        const dr = x => n5(x, x > 10 ? 0 : 4);
        // LAS FILAS VAN EN EL ORDEN DE LOS RECUADROS y con los nombres de
        // la prosa. K no tiene fila propia: su desvío es el de L − r, que
        // es K en la escala de r, y así lo dice el párrafo de antes.
        lectura4(raiz, [
          ['patrón', a.nombre],
          ['mediana de G, sin corregir', dec(a.g_mediana)],
          ['mediana de F', dec(a.f_mediana)],
          ['mediana de las dos bajo CSR', dec(a.csr_mediana)],
          ['distancias con J &lt; 1', a.j_bajo_1 + ' de ' + a.j_nodos],
          ['mayor desvío de L − r', (b.desvio_con_signo > 0 ? '+' : '−')
            + dec(Math.abs(b.desvio_con_signo)) + ' en r = ' + dr(b.r_max_desvio)],
          ['g máxima', n5(c.g_max, 3) + ' en r = ' + dr(c.r_g_max)],
          ['g vuelve a 1 en r', c.r_vuelve_a_1 == null ? 'no vuelve en las distancias calculadas'
             : dr(c.r_vuelve_a_1)]
        ]);
      };
      botones4(raiz, CLAVES.map((c, k) => ({ etiqueta: ETQ[k], valor: k })),
               k => { i = k; pinta(); }, 2);
      pinta();
      return graficos;
    };

    // --- Módulo 10 · las correcciones de borde -----------------------
    SIMULADORES['cap4-bordes'] = function (raiz) {
      const m = D4.m10;
      const COL = { none: C4.rojo, border: C4.morado, translate: C4.verde, isotropic: C4.azul };
      const PUNTEADO = { none: [], border: [2, 3], translate: [], isotropic: [10, 3, 2, 3] };
      const ETQ = { none: 'sin corregir', border: 'de borde', translate: 'de traslación',
                    isotropic: 'isotrópica' };
      const activos = { none: true, border: false, translate: true, isotropic: false };
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'line', data: { datasets: [] },
        options: { responsive: true, maintainAspectRatio: false, parsing: false,
          plugins: { legend: LEYENDA4 }, scales: ejesXY('r (metros)', 'L(r) − r (metros)') }
      });
      const pinta = () => {
        g.data.datasets = m.correcciones.filter(c => activos[c.correccion]).map(c => serie4({
          label: ETQ[c.correccion], data: curva4(m.r, c.l_menos_r),
          borderColor: COL[c.correccion], borderDash: PUNTEADO[c.correccion]
        }));
        g.data.datasets.push(serie4(Object.assign({ label: 'CSR', data: curva4(m.r, m.r.map(() => 0)) }, CSR4)));
        g.update();
        const bl = D4.fig.borde_l;
        lectura4(raiz, [
          ['encendidas', m.correcciones.filter(c => activos[c.correccion]).map(c => ETQ[c.correccion]).join(', ') || 'ninguna'],
          ['sesgo máximo de K sin corregir', n5(m.sesgo_max_pct, 2) + ' %'],
          ['a distancia r', n5(m.r_sesgo_max, 0) + ' m'],
          ['allí, L − r de traslación y sin corregir', n5(bl.traslacion, 0) + ' m y ' + n5(bl.sin, 0) + ' m'],
          ['piezas de la ventana', m.ventana.piezas],
          ['vértices', miles4(m.ventana.vertices)],
          ['isotrópica / traslación', '×' + n5(m.coste.veces_isotropica_sobre_traslacion, 0)],
          ['envolvente isotrópica', n5(m.coste.horas_envolvente_isotropica, 1) + ' h']
        ]);
      };
      const cont = raiz.querySelector('.simulador-controles');
      cont.innerHTML = '';
      // Interruptores, no una botonera de uno-entre-varios: cada botón dice si su corrección está
      // encendida (aria-pressed), o el lector de pantalla no sabe qué curvas hay en el gráfico.
      Object.keys(ETQ).forEach(k => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'sim-btn' + (activos[k] ? ' active' : '');
        b.setAttribute('aria-pressed', String(activos[k]));
        b.textContent = ETQ[k];
        b.onclick = () => {
          activos[k] = !activos[k];
          b.classList.toggle('active', activos[k]);
          b.setAttribute('aria-pressed', String(activos[k]));
          pinta();
        };
        cont.appendChild(b);
      });
      pinta();
      return [g];
    };

    // --- Módulo 11 · la envolvente -----------------------------------
    SIMULADORES['cap4-envolvente'] = function (raiz) {
      const CLAVES = ['japanesepines', 'redwood', 'bogota'];
      const ETQ = ['Pinos japoneses', 'Secuoyas', 'Sedes de Bogotá'];
      let i = 0;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        type: 'line', data: { datasets: [] },
        options: { responsive: true, maintainAspectRatio: false, parsing: false,
          plugins: { legend: { labels: Object.assign({ filter: it => it.text.charAt(0) !== ' ' }, LEYENDA4.labels) } },
          scales: ejesXY('r', 'L(r) − r') }
      });
      const pinta = () => {
        const e = D4.m11[CLAVES[i]], l = D4.fig.lmr[CLAVES[i]];
        // LA BANDA DEL 95 %, la misma contra la que se mide la tasa de salida
        // de la última fila (auditoría R2, V01). Antes se dibujaba el mínimo y
        // el máximo de las 999 —un contraste puntual al 0,2 %, del que no se
        // sale ninguna simulación— con la tasa del 95 % debajo.
        const pct = n5(100 * D4.m11.nivel_puntual, 0) + ' %';
        g.data.datasets = [
          serie4({ label: 'banda del ' + pct + ' de CSR', data: curva4(e.r, l.hi95), borderColor: '#8a8a8a',
            pointStyle: 'rect', fill: '+1', backgroundColor: 'rgba(138,138,138,0.28)', tension: 0 }),
          serie4({ label: ' suelo', data: curva4(e.r, l.lo95), borderColor: '#8a8a8a', tension: 0 }),
          serie4({ label: 'observada', data: curva4(e.r, l.obs), borderColor: C4.verde, borderWidth: 3, tension: 0 }),
          serie4(Object.assign({ label: 'CSR', data: curva4(e.r, e.r.map(() => 0)) }, CSR4))
        ];
        g.options.scales.x.title.text = ejeR4(CLAVES[i]);
        g.options.scales.y.title.text = CLAVES[i] === 'bogota' ? 'L(r) − r (metros)' : 'L(r) − r (lados)';
        g.update();
        const ts = e.tasa_salida;   // la del patrón elegido, no una cableada
        lectura4(raiz, [
          ['patrón', e.nombre],
          ['simulaciones', miles4(e.nsim)],
          ['corrección', CORR4[e.correccion]],
          ['¿se sale la observada?', e.sale ? 'sí' : 'no'],
          ['p mínimo posible', n5(D4.m11.p_minimo)],
          ['simulaciones de CSR que se salen', n5(ts.pct, 1) + ' %']
        ]);
      };
      botones4(raiz, CLAVES.map((c, k) => ({ etiqueta: ETQ[k], valor: k })),
               k => { i = k; pinta(); }, 0);
      pinta();
      return [g];
    };

    // --- Módulo 11 · cuántas simulaciones ----------------------------
    SIMULADORES['cap4-nsim'] = function (raiz) {
      const esc = D4.m11.escala_nsim;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {
        data: {
          labels: esc.map(z => [String(z.nsim), n5(100 * z.nivel_real, 0) + ' %']),
          datasets: [
            { type: 'bar', label: 'banda por defecto (nrank = 1)',
              data: esc.map(z => z.ancho_defecto), backgroundColor: C4.rojo },
            { type: 'bar', label: 'rango más próximo al 5 %',
              data: esc.map(z => z.ancho_5pct), backgroundColor: C4.verde }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false,
          // El rótulo del eje lleva dos líneas; en la ventana emergente se leería «39,5 %».
          plugins: { tooltip: { callbacks: { title: its => 'nsim = ' + esc[its[0].dataIndex].nsim } } },
          scales: { x: { ticks: { maxRotation: 0 }, title: { display: true, text: 'nsim, y nivel de la verde' } },
                    y: { beginAtZero: true, title: { display: true, text: 'ancho medio de la banda de K (lados²)' } } } }
      });
      let i = 0;
      // El barrido entero ya está en el eje x, así que el mando no puede
      // «cambiar el gráfico»: lo que hace es señalar en él. Sin esto los
      // cuatro botones dejaban el lienzo idéntico mientras el pie mandaba
      // moverlos, que es el defecto que la revisión llamó «mando que no
      // mueve el dibujo».
      const apaga = c => c + '55';
      const pinta = () => {
        const z = esc[i];
        g.data.datasets[0].backgroundColor = esc.map((_, k) => k === i ? C4.rojo : apaga(C4.rojo));
        g.data.datasets[1].backgroundColor = esc.map((_, k) => k === i ? C4.verde : apaga(C4.verde));
        g.update();
        lectura4(raiz, [
          ['nsim', z.nsim],
          ['nivel de la banda por defecto', n5(z.nivel_defecto, 4)],
          ['nrank para el 5 %', n5(z.nrank_para_5pct, 2)],
          ['¿alcanza el 5 %?', z.alcanza_5pct ? 'sí' : 'no'],
          ['nivel de la verde', n5(z.nivel_real, 4)],
          ['p mínimo', n5(z.p_minimo)]
        ]);
      };
      botones4(raiz, esc.map((z, k) => ({ etiqueta: 'nsim = ' + z.nsim, valor: k })),
               k => { i = k; pinta(); }, 0);
      pinta();
      return [g];
    };
"""

# La animación 2D de los módulos 8 y 9: `anim2d.js` (la cáscara, la misma del capítulo 6) y `kanillo2d.js`, EN LÍNEA
# (un capítulo es un solo HTML): se editan en `precalculo/anim2d/` y nada más, y `comprueba_animaciones.py` comprueba
# que el capítulo lleve la versión vigente. Se CONCATENAN, no se interpolan: el JS lleva llaves y `${}`.
# Una sola función monta las dos escenas; cuál es lo dice el `data-escena` del contenedor.
KANILLO_PATRONES = {nm: {k: KN["patrones"][nm][k] for k in ("nombre", "n", "ventana", "x", "y")}
                    for nm in ("cells", "japanesepines", "redwood")}
KANILLO_JS = (
    "\n    // --- Módulos 8 y 9 · K como disco, g como anillo: `anim2d.js` y `kanillo2d.js`, en línea ------\n"
    "    // Las coordenadas CRUDAS de los tres canónicos: lo único que la animación trae de fuera, además de la g\n"
    "    // publicada (`D4.m9`). K y las cuentas de cada punto las calcula ella.\n"
    "    const KANILLO_PATRONES = " + json.dumps(KANILLO_PATRONES, ensure_ascii=False) + ";\n"
    + lee_motor(RAIZ / "precalculo" / "anim2d" / "anim2d.js") + "\n"
    + lee_motor(RAIZ / "precalculo" / "anim2d" / "kanillo2d.js") + "\n"
    + r"""
    const montaKAnillo = function (raiz) {
      const sitio = raiz.querySelector('.a2d-montaje');
      const escena = sitio.dataset.escena;
      let vivo = true, instancia = null, io = null;
      Anim2D.estilos(document);
      const monta = () => {
        if (!vivo) return;
        // Si el motor falla, vuelve el texto de reserva: el párrafo promete que el módulo dice lo mismo.
        const reserva = sitio.innerHTML;
        try {
          sitio.innerHTML = '';
          // `reserva`: lo que la cáscara devuelve al sitio si la animación falla DESPUÉS de montarse
          instancia = sitio.animacion = KAnillo2D.monta(sitio, { patrones: KANILLO_PATRONES, g: D4.m9 }, { escena, reserva });
        } catch (e) {
          sitio.innerHTML = reserva;
          instancia = sitio.animacion = null;
          console.error('kanillo2d (' + escena + '): la animación no se pudo montar', e);
        }
      };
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
    SIMULADORES['cap4-kdisco'] = montaKAnillo;
    SIMULADORES['cap4-kanillo'] = montaKAnillo;
""")

SIMULADORES_JS += KANILLO_JS


# =====================================================================
# Las doce preguntas: cuatro en el módulo 6 y ocho en el 12
#
# Los cuatro tipos que el motor conoce son 'opcion', 'multiple',
# 'numerica' y 'grafico'. Inventarse un tipo tumba media página (A.12).
# Ninguna respuesta lleva cifras escritas: salen de D4.
# =====================================================================
QUIZ_JS = r"""
    // Las figuras de las preguntas. Las series se distinguen por el trazo, no solo por el color.
    const opcionesQuiz4 = (escalas, razon) => ({
      responsive: true, maintainAspectRatio: !!razon, aspectRatio: razon || 2, parsing: false, animation: false,
      plugins: { legend: { labels: Object.assign({}, LEYENDA4.labels, { filter: it => !!(it.text || '').trim() }) },
                 tooltip: { enabled: false } },
      scales: escalas
    });
    // Las curvas llevan alto fijo (el de `alto` en la pregunta): con proporción fija, en el teléfono la leyenda y los
    // títulos de los ejes se comían el gráfico.
    const curvasQuiz4 = (canvas, series, ejeY, tope, limY) => {
      const caja = canvas.parentElement;
      caja.style.maxWidth = '540px';
      const escalas = ejesXY('r (lados de la ventana)', ejeY);
      escalas.x.min = 0; escalas.x.max = tope;
      if (limY) { escalas.y.min = limY[0]; escalas.y.max = limY[1]; }
      escalas.x.ticks = { stepSize: 0.05 };
      // En el teléfono el marco sale a ras de la pregunta y los rótulos se achican: el ancho es para el trazado.
      if (window.innerWidth < 640) {
        caja.style.margin = '0 -0.8rem 0.85rem';
        caja.style.padding = '0.2rem';
        [escalas.x, escalas.y].forEach(e => {
          e.ticks = Object.assign({}, e.ticks, { font: { size: 10 } });
          e.title = Object.assign({}, e.title, { font: { size: 10 }, padding: 1 });
        });
        escalas.y.ticks.maxTicksLimit = 6;
        escalas.x.ticks.maxRotation = 0;
      }
      return new Chart(canvas, { type: 'line', data: { datasets: series }, options: opcionesQuiz4(escalas) });
    };

    // Tres ventanas cuadradas en un mismo lienzo: dos arriba y una abajo.
    const MAPAS_QUIZ4 = () => {
      const jp = D4.fig.pesos, rw = D4.fig.gf.redwood, ce = D4.fig.gf.cells;
      return [
        { letra: 'A', dx: 0, dy: 1.2, x: jp.x, y: jp.y },
        { letra: 'B', dx: 1.15, dy: 1.2, x: rw.x, y: rw.y.map(v => v + 1) },
        { letra: 'C', dx: 0.575, dy: 0, x: ce.x, y: ce.y }
      ];
    };
    const mapasQuiz4 = canvas => {
      canvas.parentElement.style.height = 'auto';
      canvas.parentElement.style.maxWidth = '380px';
      const series = [];
      MAPAS_QUIZ4().forEach(m => {
        series.push({ data: [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]].map(p => ({ x: m.dx + p[0], y: m.dy + p[1] })),
          showLine: true, borderColor: '#3f4a55', borderWidth: 1, pointRadius: 0 });
        series.push({ data: m.x.map((v, i) => ({ x: m.dx + v, y: m.dy + m.y[i] })),
          backgroundColor: '#1f2937', borderColor: '#1f2937', pointRadius: 2 });
      });
      const oculto = (min, max) => ({ type: 'linear', display: false, min: min, max: max });
      const opciones = opcionesQuiz4({ x: oculto(-0.01, 2.16), y: oculto(-0.01, 2.36) }, 2.17 / 2.37);
      opciones.plugins.legend = { display: false };
      const rotulos = { id: 'letrasQuiz4', afterDatasetsDraw: g => {
        const c = g.ctx; c.save(); c.font = 'bold 14px sans-serif'; c.fillStyle = '#1f2937'; c.textAlign = 'left';
        MAPAS_QUIZ4().forEach(m => c.fillText(m.letra, g.scales.x.getPixelForValue(m.dx),
                                              g.scales.y.getPixelForValue(m.dy + 1) - 4));
        c.restore();
      } };
      return new Chart(canvas, { type: 'scatter', data: { datasets: series }, options: opciones, plugins: [rotulos] });
    };
    const descripcionMapasQuiz4 = () => {
      const cuadros = [['A', D4.m3.japanesepines], ['B', D4.m3.redwood], ['C', D4.m3.cells]];
      return 'Tres ventanas cuadradas de lado uno con los puntos de tres patrones. ' + cuadros.map(c => c[0] + ': '
        + c[1].n + ' puntos, a una distancia media de ' + n5(c[1].nn_media, 3) + ' lados de su vecino más próximo')
        .join('. ') + '.';
    };

    const gfQuiz4 = canvas => {
      const m = D4.m7.redwood;
      return curvasQuiz4(canvas, [
        serie4({ label: 'G observada', data: curva4(m.r_g, m.g_obs), borderColor: '#1a7358', borderWidth: 2.5 }),
        serie4({ label: 'F observada', data: curva4(m.r_f, m.f_obs), borderColor: '#7B3FA0', borderWidth: 2.5, borderDash: [2, 2] }),
        serie4(Object.assign({}, CSR4, { label: 'CSR (G y F)', data: curva4(m.r_g, m.g_teo) }))
      ], 'proporción', 0.15);
    };
    const descripcionGfQuiz4 = () => {
      const m = D4.m7.redwood, en = (rs, ys) => n5(ys[rs.findIndex(r => r >= 0.05)], 2);
      return 'Curvas G (línea continua), F (línea de puntos) y la referencia CSR (a rayas), contra la distancia r en lados '
        + 'de la ventana. En r = ' + n5(m.r_g[m.r_g.findIndex(r => r >= 0.05)], 3) + ', G vale ' + en(m.r_g, m.g_obs)
        + ', F vale ' + en(m.r_f, m.f_obs) + ' y la referencia ' + en(m.r_g, m.g_teo) + '. G vale cero hasta r = '
        + n5(D4.quiz.gf.g_desde, 3) + ' y desde ahí va por encima de la referencia en las distancias cortas; F queda por debajo.';
    };

    const lrQuiz4 = canvas => {
      const m = D4.m8.redwood;
      return curvasQuiz4(canvas, [
        serie4({ label: 'L(r) − r observada', data: curva4(m.r, m.l_menos_r), borderColor: '#1a7358', borderWidth: 2.5 }),
        serie4(Object.assign({}, CSR4, { label: 'CSR (cero)', data: [{ x: 0, y: 0 }, { x: m.r[m.r.length - 1], y: 0 }] }))
      ], 'L(r) − r', m.r[m.r.length - 1]);
    };
    const descripcionLrQuiz4 = () => {
      const m = D4.m8.redwood, alto = Math.max.apply(null, m.l_menos_r), i = m.l_menos_r.indexOf(alto);
      return 'Curva L(r) − r (línea continua) y su referencia bajo CSR, que es cero (a rayas). En las distancias '
        + 'más cortas baja de cero; luego sube hasta ' + n5(alto, 3) + ' en r = ' + n5(m.r[i], 3) + ', después baja y sigue positiva: en r = ' + n5(D4.quiz.lr.r, 2)
        + ' vale ' + n5(D4.quiz.lr.l_menos_r, 3) + '.';
    };

    const gAnilloQuiz4 = canvas => {
      const m = D4.m9.cells;
      return curvasQuiz4(canvas, [
        serie4({ label: 'g(r) observada', data: curva4(m.r, m.g_obs), borderColor: '#1a7358', borderWidth: 2.5 }),
        serie4(Object.assign({}, CSR4, { label: 'CSR (uno)', data: [{ x: 0, y: 1 }, { x: m.r[m.r.length - 1], y: 1 }] }))
      ], 'g(r)', m.r[m.r.length - 1]);
    };
    const descripcionGAnilloQuiz4 = () => {
      const m = D4.m9.cells;
      return 'Curva g(r) (línea continua) y su referencia bajo CSR, que es uno (a rayas), con r en lados de la ventana. '
        + 'Se mantiene casi en cero hasta r = ' + n5(D4.quiz.g_cells.r_hueco, 2) + ', sube hasta ' + n5(m.g_max, 2)
        + ' en r = ' + n5(m.r_g_max, 3) + ' y después oscila alrededor de uno.';
    };

    const bandaQuiz4 = canvas => {
      const E = D4.fig.envolvente, b = E.bandas[E.bandas.length - 1], s = E.sims[D4.quiz.envolvente.sim - 1];
      const borde = { borderColor: '#8a8a8a', borderWidth: 1.5 };
      return curvasQuiz4(canvas, [
        serie4(Object.assign({ label: 'Banda del azar', data: curva4(E.r, b.hi) }, borde)),
        Object.assign(serie4(Object.assign({ label: ' ', data: curva4(E.r, b.lo) }, borde)),
          { fill: 0, backgroundColor: 'rgba(138,138,138,0.22)' }),
        serie4({ label: 'Patrón observado', data: curva4(E.r, s), borderColor: '#111827', borderWidth: 2.5 }),
        { label: 'Fuera de la banda', data: curva4(E.r, s).filter((p, i) => s[i] > b.hi[i] || s[i] < b.lo[i]),
          showLine: false, pointStyle: 'triangle', pointRadius: 5, borderColor: '#111827', backgroundColor: '#fff',
          borderWidth: 1.5 }
      ], 'L(r) − r', E.r[E.r.length - 1], [-0.03, 0.03]);
    };
    const descripcionBandaQuiz4 = () => {
      const q = D4.quiz.envolvente;
      return 'Curva L(r) − r de un patrón (línea continua) y banda puntual del ' + D4.quiz.banda_pct + ' % del azar '
        + '(zona sombreada), con r en lados de la ventana. La curva va dentro de la banda casi todo el recorrido y queda '
        + 'por encima de ella en ' + q.nodos + ' de los ' + q.total + ' valores de r calculados, todos entre r = '
        + n5(q.desde, 3) + ' y r = ' + n5(q.hasta, 3) + ', marcados con triángulos.';
    };

    AUTOEVALUACIONES['cap4-trampas'] = [
      {
        tipo: 'opcion', modulo: 1,
        pregunta: 'Un informe dice «en Bogotá hay 5.7 sedes educativas por km²». ¿Qué le falta para ser una afirmación completa?',
        pista: 'La intensidad es un cociente: mira qué va debajo.',
        opciones: [
          { texto: 'Decir qué ventana de observación se usó para ello', correcta: true,
            retro: 'Eso es. Con el perímetro urbano salen ' + n5(D4.m1.urbana.lambda_km2, 4) + ' sedes/km²; con el Distrito Capital entero, ' + n5(D4.m1.dc.lambda_km2, 4) + '. La misma ciudad y el mismo dato, con un factor de ' + n5(D4.m1.factor_lambda, 2) + ' entre las dos.' },
          { texto: 'Nada, porque la intensidad es un rasgo del dato',
            retro: 'No lo es. La intensidad es n dividido por el área de la ventana, y la ventana la elige quien analiza.' },
          { texto: 'Decir cuántas sedes hay en total en la ciudad',
            retro: 'Ayuda, pero no arregla el problema: al pasar de la ventana urbana al Distrito Capital las sedes suben un ' + n5(D4.m1.aumento_n_pct, 1) + ' % y la intensidad se divide por ' + n5(D4.m1.factor_lambda, 2) + '.' },
          { texto: 'Usar hectáreas, que es la unidad de la escala urbana',
            retro: 'La unidad no cambia el problema: la misma cifra en hectáreas es ' + n5(D4.m2.lambda_urbana_ha, 4) + ', y sigue dependiendo de qué ventana se usó.' }
        ],
        retroFallo: 'Módulo 1: una intensidad sin ventana no dice nada.' },
      {
        tipo: 'opcion', modulo: 5,
        pregunta: 'Dos patrones tienen exactamente el mismo χ² en el test de cuadrantes. ¿Qué se puede concluir?',
        pista: 'El estadístico resume muchos conteos en un solo número.',
        opciones: [
          { texto: 'Poco: ni siquiera que sus conteos por celda coincidan', correcta: true,
            retro: 'El χ² resume los conteos en un número, y números iguales salen de conteos distintos: en una rejilla de celdas iguales, los conteos ' + D4.quiz.empate.a.join(', ') + ' y los conteos ' + D4.quiz.empate.b.join(', ') + ' dan el mismo χ² = ' + n5(D4.quiz.empate.chi2, 0) + '. Y el módulo 5 construye dos patrones con χ² = ' + n5(D4.m5.original.chi2, 4) + ' cuya distancia media al vecino se multiplica por ' + n5(D4.m5.nn_cociente, 2) + '.' },
          { texto: 'Poco: solo que los dos tienen la misma intensidad media',
            retro: 'No. El χ² no compara los dos patrones entre sí: cada uno se mide contra su propia esperanza, y dos patrones con n muy distintos pueden dar el mismo número.' },
          { texto: 'Que los dos colocan sus puntos de una manera muy parecida',
            retro: 'No: los dos patrones del módulo 5 dan el mismo χ², y su distancia media al vecino se multiplica por ' + n5(D4.m5.nn_cociente, 2) + '. Al estadístico solo le llegan los conteos, y ni siquiera estos quedan determinados por su valor.' },
          { texto: 'Que los dos son compatibles con una intensidad constante',
            retro: 'No se puede concluir, ni en un sentido ni en el otro. Que los dos χ² coincidan no dice si son grandes o pequeños; y aunque lo dijera, el test no separa una intensidad variable de un agrupamiento: rechazar no demuestra la primera, y no rechazar no demuestra una intensidad constante.' }
        ],
        retroFallo: 'Módulo 5: dos patrones distintos pueden dar el mismo estadístico.' },
      {
        tipo: 'multiple', modulo: 5,
        pregunta: 'El test de cuadrantes sobre las sedes de Bogotá con una rejilla 10×10 rechaza con un p-valor minúsculo, y R avisa de que algunas esperanzas son pequeñas. Con esa salida y nada más, ¿qué afirmaciones están justificadas?',
        pista: 'La nula que se rechaza pide dos cosas a la vez.',
        opciones: [
          { texto: 'El patrón no es compatible con un Poisson homogéneo', correcta: true,
            retro: 'Eso es exactamente lo que dice el test, ni más ni menos: la nula es el Poisson homogéneo, y se rechaza.' },
          { texto: 'Hay celdas con esperanza menor que ' + D4.quiz.regla_esperada + ', y ahí el χ² es discutible', correcta: true,
            retro: 'Cierto: son ' + D4.m2.urbana.celdas_esperanza_baja + ' de ' + D4.m2.urbana.celdas + ' celdas vivas, porque la ventana las recorta.' },
          { texto: 'La intensidad no es constante dentro de la ventana urbana observada',
            retro: 'No queda demostrado. La nula que se rechaza pide a la vez λ constante y puntos que no se influyen, así que el rechazo es compatible con una λ perfectamente constante cuyos puntos se agrupen. El test no reparte la culpa.' },
          { texto: 'Las sedes se atraen entre sí a las distancias más cortas',
            retro: 'No queda demostrado. La nula que se rechaza pide a la vez λ constante y puntos que no se influyen, así que el rechazo es igual de compatible con puntos independientes sobre una λ que cambia dentro de la ventana, sin atracción ninguna. El χ² solo cuenta puntos por celda; no mide distancias entre ellos, ni cortas ni largas.' }
        ],
        retroFallo: 'Módulo 5: rechazar el Poisson homogéneo no dice cuál de sus condiciones falla.' },
      {
        tipo: 'opcion', modulo: 6,
        pregunta: 'Sobre las secuoyas, el test de cuadrantes rechaza con rejilla de tres por tres y no rechaza con la de dos por dos. ¿Qué se hace con eso?',
        pista: 'La rejilla la elige quien analiza, y la aproximación del test tiene una condición.',
        opciones: [
          { texto: 'Declarar la rejilla y sus esperanzas, y dar el veredicto a esa escala', correcta: true,
            retro: 'Eso es. De los ' + D4.m6.nxs.length + ' tamaños probados rechazan ' + D4.m6.redwood_rechazos + '; el que no lo hace es el más grueso, y no porque el patrón cambie sino porque con tan pocas celdas al test le falta potencia. Es el efecto de escala del MAUP, con otro nombre.' },
          { texto: 'Quedarse con la rejilla fina, porque es la que mejor resuelve los grumos',
            retro: 'Es la que más resuelve y también la que incumple la regla de las esperadas: desde nx = ' + D4.m6.redwood_nx_esperanza_baja + ' aparecen celdas con esperanza menor que la pedida, y el p-valor de la aproximación deja de ser de fiar. Además, elegir la rejilla por el resultado que da no es declararla.' },
          { texto: 'Fiarse de la rejilla gruesa, que es la que respeta la aproximación del χ²',
            retro: 'Cumple la regla de las esperadas y no le basta lo que ve: con esa rejilla el índice de dispersión ya vale ' + n5(D4.m6.redwood.dispersion[0], 2) + ' y aun así no rechaza un patrón que otras rejillas y sus distancias al vecino ven agregado. La regla avisa sobre las rejillas demasiado finas, pero no elige entre las que quedan: la siguiente también la cumple, y rechaza.' },
          { texto: 'Promediar los p-valores de todos los tamaños y quedarse con esa media',
            retro: 'No existe tal cosa: los contrastes se hacen sobre el mismo dato, no son independientes, y su promedio no tiene distribución nula conocida. La salida no es aritmética: es declarar la escala.' }
        ],
        retroFallo: 'Módulo 6: el tamaño de celda forma parte del resultado.' }
    ];

    AUTOEVALUACIONES['cap4-curvas'] = [
      {
        tipo: 'grafico', modulo: 7,
        pregunta: 'Para un patrón en una ventana cuadrada, la figura da las curvas G y F junto a la de la aleatoriedad espacial completa. ¿Cómo se leen?',
        dibujar: gfQuiz4, alto: 320, descripcionGrafico: descripcionGfQuiz4(),
        pista: 'G parte de los puntos del patrón; F, de sitios cualesquiera de la ventana.',
        opciones: [
          { texto: 'Agregado: vecinos más cerca y huecos mayores que bajo el azar', correcta: true,
            retro: 'Eso es: desde r = ' + n5(D4.quiz.gf.g_desde, 3) + ', donde deja de valer cero, G sube antes que la referencia, porque muchos puntos hallan pronto un vecino, y F sube después, porque hay sitios lejos de todo punto. Las dos apuntan a lo mismo aunque vayan a lados opuestos.' },
          { texto: 'Regular: G va por encima del azar y los puntos se reparten bien',
            retro: 'G por encima significa que el vecino aparece antes que bajo el azar, que es lo contrario de un reparto parejo.' },
          { texto: 'No se concluye: G dice agregado y F, al revés, dice regular',
            retro: 'No se contradicen: en un patrón agregado G queda por encima y F por debajo, porque miden desde sitios distintos.' },
          { texto: 'Aleatorio: las dos curvas acaban subiendo igual que la del azar',
            retro: 'Las curvas acumuladas acaban todas en uno. Lo que distingue un régimen es en qué orden suben a las distancias cortas.' }
        ],
        retroFallo: 'Módulo 7: en qué lado de la referencia queda cada curva.' },
      {
        tipo: 'grafico', modulo: 8,
        pregunta: 'La figura da la curva L(r) − r de un patrón en una ventana cuadrada. ¿Qué dice el punto de la curva sobre el valor r = ' + n5(D4.quiz.lr.r, 2) + '?',
        dibujar: lrQuiz4, alto: 300, descripcionGrafico: descripcionLrQuiz4(),
        pista: 'La función K, de la que sale L, cuenta los vecinos hasta la distancia r.',
        opciones: [
          { texto: 'Que hasta esa distancia hay, en total, más parejas que bajo el azar', correcta: true,
            retro: 'Eso es. K es acumulativa: en r suma las parejas de todas las distancias menores, y el exceso de las cortas sigue dentro de la cuenta. Aquí, en ese mismo r, la función g vale ' + n5(D4.quiz.lr.g, 2) + ': alrededor de esa distancia no sobran parejas.' },
          { texto: 'Que a esa distancia precisa hay más parejas que bajo el azar',
            retro: 'La curva arrastra lo contado antes. Para mirar solo las distancias cercanas a r está la g del módulo 9, y aquí en ese punto vale ' + n5(D4.quiz.lr.g, 2) + '.' },
          { texto: 'Que los puntos se atraen entre sí hasta llegar a esa distancia',
            retro: 'Un exceso de parejas no dice por qué lo hay: puede venir de una intensidad que cambia dentro de la ventana, sin atracción ninguna.' },
          { texto: 'Que la intensidad del patrón va creciendo con la distancia r',
            retro: 'La intensidad es una propiedad de cada lugar de la ventana, no de la distancia a la que se mira. Lo que crece con r es el disco en el que K cuenta.' }
        ],
        retroFallo: 'Módulo 8: K y L acumulan desde cero hasta r.' },
      {
        tipo: 'grafico', modulo: 9,
        pregunta: 'La figura da la función g(r) de un patrón en una ventana cuadrada. ¿Qué describe esta curva?',
        dibujar: gAnilloQuiz4, alto: 300, descripcionGrafico: descripcionGAnilloQuiz4(),
        pista: 'Mira primero las distancias muy cortas y compara con la referencia.',
        opciones: [
          { texto: 'Casi no hay puntos muy juntos: es lo propio de un patrón regular', correcta: true,
            retro: 'Eso es: por debajo de r = ' + n5(D4.quiz.g_cells.r_hueco, 2) + ' casi no hay parejas, como si cada punto guardara un espacio. La cima que sigue, ' + n5(D4.m9.cells.g_max, 2) + ' en r = ' + n5(D4.m9.cells.r_g_max, 3) + ', es la separación a la que suelen quedar los vecinos.' },
          { texto: 'Hay grumos cuyo tamaño es la distancia en que la curva es máxima',
            retro: 'Una cima de g dice que a esa separación hay más parejas que bajo el azar, no que haya grumos: con un hueco a las distancias cortas, los puntos no están amontonados.' },
          { texto: 'Es azar puro: la curva acaba oscilando alrededor de la referencia',
            retro: 'A distancias largas vuelve a la referencia, pero a las cortas queda pegada a cero, y bajo el azar estaría cerca de uno en todo el recorrido.' },
          { texto: 'La intensidad es nula en una zona de la ventana y alta en el resto',
            retro: 'g no dice dónde están los puntos: el valor bajo al principio es falta de parejas cercanas, no un área vacía de la ventana.' }
        ],
        retroFallo: 'Módulo 9: g mira las parejas separadas aproximadamente r.' },
      {
        tipo: 'grafico', modulo: 11,
        pregunta: 'La figura compara la L(r) − r de un patrón con la banda puntual del ' + D4.quiz.banda_pct + ' % de ' + miles4(D4.quiz.envolvente.nsim) + ' simulaciones del azar. ¿Qué se puede afirmar?',
        dibujar: bandaQuiz4, alto: 370, descripcionGrafico: descripcionBandaQuiz4(),
        pista: 'Pregunta para cuántos valores de r se calculó el nivel de la banda.',
        opciones: [
          { texto: 'Poco aún: la banda es puntual y para la curva entera falta un test global', correcta: true,
            retro: 'Eso es. La curva de la figura es, de hecho, una de las simulaciones de azar puro: se sale sin que haya nada que explicar. En el caso de las sedes, el ' + n5(D4.m11.tasa_salida_bogota.pct, 1) + ' % de las simulaciones se sale de su propia banda en algún r.' },
          { texto: 'Que el patrón no es azar puro, porque la curva ya se ha salido de la banda',
            retro: 'El nivel de la banda es el de cada r por separado, no el de la curva entera: mirarla entera son muchos contrastes a la vez. La curva de la figura es una de las propias simulaciones del azar.' },
          { texto: 'Que los puntos se atraen a las distancias en que la curva queda por fuera',
            retro: 'Salirse de una banda puntual no demuestra exceso a esas distancias, y menos su causa. La curva de la figura es azar puro.' },
          { texto: 'Que conviene añadir simulaciones hasta que la curva quede fuera o dentro',
            retro: 'Fijar el número de simulaciones mirando el resultado es fabricarlo. Y con más simulaciones la banda seguiría siendo puntual.' }
        ],
        retroFallo: 'Módulo 11: una banda puntual no contrasta la curva entera.' }
    ];

    AUTOEVALUACIONES['cap4-quiz'] = [
      {
        tipo: 'opcion', modulo: 1,
        pregunta: 'Se llama a ppp() con las coordenadas de todas las sedes y la ventana del perímetro urbano, y algunas sedes caen fuera. ¿Qué pasa con ellas?',
        pista: 'La ventana dice dónde se ha mirado.',
        opciones: [
          { texto: 'Quedan fuera del patrón, y R lo avisa con una advertencia', correcta: true,
            retro: 'Eso es: el objeto se construye con las de dentro. La advertencia lo dice al construirlo, y al imprimir el patrón se anota cuántas quedaron en attr(, "rejects"). Por eso n depende de la ventana: aquí son ' + miles4(D4.m1.urbana.n) + ' de ' + miles4(D4.m1.sedes_total) + '.' },
          { texto: 'Se conservan en el patrón y cuentan para la intensidad',
            retro: 'No cuentan: un punto fuera de la ventana no entra en n ni en la intensidad.' },
          { texto: 'R se detiene con un error y no llega a construir el patrón',
            retro: 'No se detiene: sigue con las de dentro, así que conviene leer la advertencia y mirar cuántos puntos quedaron.' },
          { texto: 'Se desplazan al punto más cercano de la frontera urbana',
            retro: 'No se mueve ninguna coordenada: las de fuera se rechazan.' }
        ],
        retroFallo: 'Módulo 1: qué entra en el patrón cuando se fija la ventana.' },
      {
        tipo: 'numerica', modulo: 2,
        pregunta: 'El patrón de pinos suecos tiene ' + D4.quiz.lambda.n + ' árboles en una ventana de ' + miles4(D4.quiz.lambda.area_dm2) + ' decímetros cuadrados. ¿Cuál es su intensidad estimada, en árboles por metro cuadrado?',
        respuesta: D4.quiz.lambda.por_m2, tolerancia: 0.005, unidad: 'árboles/m²',
        pista: 'Pasa primero el área a la unidad que pide la respuesta.',
        retroAcierto: 'Son ' + D4.quiz.lambda.n + ' árboles entre ' + n5(D4.quiz.lambda.area_m2, 0) + ' m²: ' + n5(D4.quiz.lambda.por_m2, 3) + ' árboles/m². La intensidad lleva unidad, y sin ella la cifra no dice nada.',
        retroFallo: 'Módulo 2: n entre el área, con la unidad pedida: ' + D4.quiz.lambda.n + ' / ' + n5(D4.quiz.lambda.area_m2, 0) + ' = ' + n5(D4.quiz.lambda.por_m2, 3) + '. Si salió ' + n5(D4.quiz.lambda.por_dm2, 4) + ', se dividió por los decímetros cuadrados; si salió ' + n5(D4.quiz.lambda.entre_diez, 3) + ', se tomó un metro cuadrado como diez decímetros cuadrados, y son cien. La tolerancia admite redondear a tres o dos decimales.' },
      {
        tipo: 'grafico', modulo: 3,
        pregunta: 'Cada cuadro de la figura es la ventana de un patrón. ¿Qué índice de Clark-Evans corresponde a cada uno?',
        dibujar: mapasQuiz4, alto: 380, descripcionGrafico: descripcionMapasQuiz4(),
        pista: 'El índice compara la distancia al vecino con la que daría el azar.',
        opciones: [
          { texto: 'A: ' + n5(D4.m3.japanesepines.clark_evans, 2) + ' · B: ' + n5(D4.m3.redwood.clark_evans, 2) + ' · C: ' + n5(D4.m3.cells.clark_evans, 2), correcta: true,
            retro: 'Eso es. Grupos apretados dan vecinos cercanos y una R baja; puntos que se guardan distancia dan una R alta; el reparto sin orden queda cerca de uno, dentro de la banda del azar.' },
          { texto: 'A: ' + n5(D4.m3.japanesepines.clark_evans, 2) + ' · B: ' + n5(D4.m3.cells.clark_evans, 2) + ' · C: ' + n5(D4.m3.redwood.clark_evans, 2),
            retro: 'Están cambiados B y C: en los grumos el vecino está muy cerca, y eso baja la R.' },
          { texto: 'A: ' + n5(D4.m3.cells.clark_evans, 2) + ' · B: ' + n5(D4.m3.redwood.clark_evans, 2) + ' · C: ' + n5(D4.m3.japanesepines.clark_evans, 2),
            retro: 'La R más alta pide que los puntos se guarden distancia, y en A hay parejas casi pegadas.' },
          { texto: 'A: ' + n5(D4.m3.redwood.clark_evans, 2) + ' · B: ' + n5(D4.m3.japanesepines.clark_evans, 2) + ' · C: ' + n5(D4.m3.cells.clark_evans, 2),
            retro: 'La R más baja pide grumos, y los grumos están en B.' }
        ],
        retroFallo: 'Módulo 3: el índice de Clark-Evans crece cuando los vecinos están lejos.' },
      {
        tipo: 'opcion', modulo: 4,
        pregunta: 'Un patrón de ' + D4.quiz.csr.n + ' puntos en el cuadrado unidad da un índice de Clark-Evans de ' + n5(D4.quiz.csr.r, 2) + '. Como referencia se simularon ' + miles4(D4.m4.R_csr.n) + ' realizaciones de azar puro con λ = ' + D4.m4.lambda + ', cuyo número de puntos cambia de una a otra; en ellas el tramo central del ' + D4.quiz.banda_pct + ' % del índice va de ' + n5(D4.m4.R_csr.q025, 3) + ' a ' + n5(D4.m4.R_csr.q975, 3) + '. ¿Qué se decide?',
        pista: 'Compara el valor con lo que produce el azar, no con un número fijo.',
        opciones: [
          { texto: 'No hay motivo para rechazar el azar: el valor cae en la banda', correcta: true,
            retro: 'De esas realizaciones, ' + miles4(D4.m4.R_csr.bajo_1) + ' quedaron por debajo de uno. No rechazar tampoco demuestra que el patrón sea azar puro.' },
          { texto: 'El patrón está agregado, porque su índice quedó por debajo de uno',
            retro: 'Ese es justo el error que el módulo 4 desmonta: comparar el índice con uno sin saber cuánto se mueve el azar.' },
          { texto: 'La banda está mal calculada, porque no queda centrada en uno',
            retro: 'Sin corrección de borde, el índice medio bajo el azar queda algo por encima de uno: por eso la referencia se simula con la misma cuenta.' },
          { texto: 'No se puede decidir sin conocer el área que ocupa cada punto',
            retro: 'El índice y su banda ya usan el área de la ventana y el número de puntos: no falta ningún dato.' }
        ],
        retroFallo: 'Módulo 4: un índice se juzga contra la banda del azar.' },
      {
        tipo: 'numerica', modulo: 5,
        pregunta: 'En la rejilla de dos por dos sobre la ventana urbana, las celdas tienen ' + D4.fig.rejilla.por_nx[0].obs.join(', ') + ' sedes, y la parte de cada celda que cae dentro de la ventana es, en el mismo orden, el ' + D4.fig.rejilla.por_nx[0].dentro_pct.join(' %, el ') + ' %. Las celdas completas son iguales. ¿Cuánto vale el χ² del test de Poisson homogéneo?',
        respuesta: D4.quiz.chi.chi2, tolerancia: 0.5,
        pista: 'Bajo la nula, la esperanza de cada celda es proporcional al área que tiene dentro.',
        retroAcierto: 'La esperanza de cada celda es el total por su área dentro dividida por el área total dentro, y el χ² suma (observado − esperado)² sobre lo esperado: da ' + n5(D4.quiz.chi.chi2, 2) + '; con las fracciones redondeadas, ' + n5(D4.quiz.chi.chi2_redondeado, 2) + '.',
        retroFallo: 'Módulo 5: da ' + n5(D4.quiz.chi.chi2, 2) + ' (con las fracciones redondeadas, ' + n5(D4.quiz.chi.chi2_redondeado, 2) + ', dentro de la tolerancia). Repartir las esperanzas a partes iguales, sin recortar, da ' + n5(D4.quiz.chi.iguales, 0) + '; dividir por lo observado en vez de por lo esperado da ' + n5(D4.quiz.chi.sobre_observado, 2) + '.' },
      {
        tipo: 'opcion', modulo: 6,
        pregunta: 'Sobre la ventana urbana, la rejilla de ' + D4.quiz.rejillas.baja + '×' + D4.quiz.rejillas.baja + ' deja celdas con esperanza menor que ' + D4.quiz.regla_esperada + ' y la de ' + D4.quiz.rejillas.limpia + '×' + D4.quiz.rejillas.limpia + ', más fina, no deja ninguna. ¿Cómo es posible?',
        pista: 'La ventana no es un rectángulo.',
        opciones: [
          { texto: 'La esperanza sigue al área recortada, y esta cambia con las líneas', correcta: true,
            retro: 'Eso es. Afinar tiende a romper la regla, pero con una ventana irregular las esperanzas se comprueban rejilla por rejilla.' },
          { texto: 'La intensidad de las sedes sube al usar celdas más pequeñas',
            retro: 'La intensidad de la ventana no depende de la rejilla que se le ponga encima.' },
          { texto: 'La regla se aplica solo a las celdas que quedan enteras dentro',
            retro: 'Las celdas recortadas cuentan, y son justamente las que esperan poco.' },
          { texto: 'El test descarta las celdas recortadas si la rejilla es fina',
            retro: 'El test conserva toda celda que tenga algo de ventana, con su esperanza proporcional a esa área.' }
        ],
        retroFallo: 'Módulo 6: la esperanza de una celda depende de su área recortada.' },
      {
        tipo: 'numerica', modulo: 7,
        pregunta: 'La G sin corregir de las sedes de Bogotá en la ventana urbana vale ' + n5(D4.m7.duplicados.g_empirica_en_cero, 6) + ' en el origen. Hay ' + miles4(D4.m1.sedes_total) + ' sedes georreferenciadas y ppp() rechazó ' + D4.m1.urbana.fuera + ' por caer fuera de la ventana. ¿Cuántas de las sedes del patrón comparten coordenada exacta con otra?',
        respuesta: D4.m7.bogota.coincidentes, tolerancia: 0.5, unidad: 'sedes',
        pista: 'G es una proporción: piensa sobre qué total.',
        retroAcierto: 'Son ' + D4.m7.bogota.coincidentes + ' sedes, el ' + n5(D4.m7.bogota.coincidentes_pct, 2) + ' % del patrón, con hasta ' + D4.m7.duplicados.maximo_por_sitio + ' en un mismo punto: sedes distintas registradas en la misma coordenada. Un patrón con duplicados no es un proceso puntual simple, y el salto de la G sin corregir en el origen es exactamente esa fracción.',
        retroFallo: 'Módulo 7: son ' + D4.m7.bogota.coincidentes + ' = ' + n5(D4.m7.duplicados.g_empirica_en_cero, 6) + ' × ' + miles4(D4.m7.bogota.n) + ', las sedes que caen dentro de la ventana urbana. Si salió ' + D4.m7.duplicados.con_todas_las_sedes + ', se multiplicó por las ' + miles4(D4.m1.sedes_total) + ' georreferenciadas, sin restar las que ppp() descarta.' },
      {
        tipo: 'opcion', modulo: 8,
        pregunta: 'La L(r) − r de las sedes de Bogotá, estimada con Kest() en la ventana urbana, no baja de cero en todo el recorrido. Sin haber controlado si la intensidad cambia de un sitio a otro, ¿qué se puede afirmar?',
        pista: 'Qué supone K sobre la intensidad y qué no puede separar.',
        opciones: [
          { texto: 'Hay más parejas que en un Poisson homogéneo, sin saber por qué', correcta: true,
            retro: 'Eso es. Una intensidad desigual y una interacción entre sedes producen el mismo exceso, y esta curva no las separa.' },
          { texto: 'Las sedes se atraen entre sí en todo el recorrido de la curva',
            retro: 'La atracción es una de las explicaciones posibles, no la única: puntos independientes sobre una intensidad que cambia dan la misma señal.' },
          { texto: 'La intensidad de las sedes cambia de un barrio a otro de la ciudad',
            retro: 'Es plausible, pero la curva no lo demuestra: una intensidad constante con sedes que se agrupan daría también ese exceso.' },
          { texto: 'Las sedes se evitan de cerca y se juntan a distancias mayores',
            retro: 'Para leer eso la curva tendría que bajar de cero a las distancias cortas, y no lo hace.' }
        ],
        retroFallo: 'Módulo 8: K no distingue intensidad desigual de interacción.' },
      {
        tipo: 'multiple', modulo: 9,
        pregunta: 'Sobre la función g(r), ¿qué es cierto?',
        pista: 'Compárala con K, que acumula desde cero.',
        opciones: [
          { texto: 'Mira las parejas separadas cerca de r, no todas las de hasta r', correcta: true,
            retro: 'Es lo que la distingue de K.' },
          { texto: 'Por debajo de uno indica menos parejas que bajo el azar a esa distancia', correcta: true,
            retro: 'Uno es la referencia del azar puro, y por debajo faltan parejas.' },
          { texto: 'Por encima de uno demuestra que los puntos se atraen a esa distancia',
            retro: 'No: un exceso de parejas también sale de una intensidad desigual.' },
          { texto: 'Sale de los datos sin que haga falta elegir un ancho de suavizado',
            retro: 'Se estima suavizando, y el ancho es una elección que cambia la curva.' }
        ],
        retroFallo: 'Módulo 9: qué parejas cuenta g y contra qué se compara.' },
      {
        tipo: 'multiple', modulo: 10,
        pregunta: 'Sobre el efecto de borde en la estimación de K, ¿qué es cierto?',
        pista: 'Piensa en un punto pegado al límite de la ventana.',
        opciones: [
          { texto: 'Sin corregir, el patrón parece más regular de lo que es', correcta: true,
            retro: 'El sesgo va en una sola dirección: a un punto pegado al borde no se le cuentan los vecinos de fuera, así que K queda por debajo de la corregida, aquí hasta un ' + n5(D4.m10.sesgo_max_pct, 1) + ' %. La corregida, a su vez, supone que fuera de la ventana el patrón sigue igual.' },
          { texto: 'El sesgo crece con r, porque a r grande más discos tocan el borde', correcta: true,
            retro: 'Crece de forma monótona: el déficit llega a su máximo en el último r medido, ' + n5(D4.m10.r_sesgo_max, 0) + ' m.' },
          { texto: 'Es ruido: se compensa entre los puntos del centro y los del borde',
            retro: 'No se compensa: no añade ruido, añade dirección. A los puntos del centro no les sobran vecinos que cancelen los que le faltan al borde.' },
          { texto: 'La corrección recupera los vecinos que quedaron fuera de la ventana',
            retro: 'No los recupera: reponderar las parejas vistas supone que fuera el patrón sigue igual.' }
        ],
        retroFallo: 'Módulo 10: el borde quita vecinos, y la corrección los supone.' },
      {
        tipo: 'opcion', modulo: 11,
        pregunta: 'Se pasa de ' + D4.m11.escala_nsim[1].nsim + ' a ' + D4.m11.escala_nsim[3].nsim + ' simulaciones sin tocar nada más. ¿Qué le ocurre a la banda por defecto de envelope()?',
        pista: 'La banda por defecto es el mínimo y el máximo de las simulaciones.',
        opciones: [
          { texto: 'Se ensancha, porque su nivel puntual 2/(nsim+1) ha cambiado', correcta: true,
            retro: 'Eso es, y es contraintuitivo. En los pinos japoneses del módulo 11, el ancho medio de la banda de K(r), en unidades de área (lados de la ventana al cuadrado), pasa de ' + n5(D4.m11.escala_nsim[1].ancho_defecto, 3) + ' a ' + n5(D4.m11.escala_nsim[3].ancho_defecto, 3) + ', y en todo el recorrido desde ' + D4.m11.escala_nsim[0].nsim + ' simulaciones se ensancha ×' + n5(D4.m11.escala_resumen.veces_defecto, 2) + '. No es cosa de la semilla: con ' + D4.m11.semillas.n + ' semillas distintas se ensancha en todas. A nivel fijo lo que se gana es otra cosa: la banda deja de cambiar tanto de una semilla a otra.' },
          { texto: 'Se estrecha, porque hay más información sobre el azar puro',
            retro: 'Es lo que se espera y no es lo que pasa: con el ajuste por defecto el nivel pasa de ' + n5(D4.m11.escala_nsim[1].nivel_defecto, 3) + ' a ' + n5(D4.m11.escala_nsim[3].nivel_defecto, 3) + ', o sea que son contrastes distintos.' },
          { texto: 'No cambia, porque la fijan el patrón observado y su ventana',
            retro: 'Depende de las simulaciones, y por tanto de cuántas haya.' },
          { texto: 'Se estrecha, porque el error de simulación va disminuyendo',
            retro: 'El error de simulación sí baja, pero la banda por defecto no estima un cuantil fijo: son los extremos, y con más sorteos caen más lejos.' }
        ],
        retroFallo: 'Módulo 11: el nivel de la banda por defecto depende de nsim.' }
    ];
"""


# T5.1 · de qué módulo es cada pregunta, de qué habla y qué opción es la buena (en orden): la guarda lo lee del
# documento ya barajado. (módulo, palabra del tema, ancla del enunciado, trozo de cada opción correcta; en las
# numéricas, la expresión de `respuesta`)
TEMAS_QUIZ = {
    "cap4-trampas": [
        (1, "intensidad", "sedes educativas por km", ("Decir qué ventana",)),
        (5, "χ²", "exactamente el mismo χ²", ("ni siquiera que sus conteos",)),
        (5, "poisson", "Con esa salida y nada más", ("no es compatible con un Poisson", "con esperanza menor que")),
        (6, "rejilla", "rechaza con rejilla de tres por tres", ("Declarar la rejilla y sus esperanzas",)),
    ],
    "cap4-curvas": [
        (7, "azar", "curvas G y F", ("Agregado: vecinos más cerca",)),
        (8, "l(r)", "curva L(r) − r de un patrón", ("en total, más parejas",)),
        (9, "regular", "función g(r) de un patrón", ("propio de un patrón regular",)),
        (11, "puntual", "banda puntual", ("para la curva entera falta un test global",)),
    ],
    "cap4-quiz": [
        (1, "ventana", "Se llama a ppp()", ("lo avisa con una advertencia",)),
        (2, "intensidad", "pinos suecos", ("D4.quiz.lambda.por_m2",)),
        (3, "clark-evans", "índice de Clark-Evans corresponde",
         ("A: " + f"{m3['japanesepines']['clark_evans']:.2f}" + " · B: " + f"{m3['redwood']['clark_evans']:.2f}" + " · C: " + f"{m3['cells']['clark_evans']:.2f}",)),
        (4, "azar", "¿Qué se decide?", ("el valor cae en la banda",)),
        (5, "χ²", "rejilla de dos por dos", ("D4.quiz.chi.chi2",)),
        (6, "esperanza", "¿Cómo es posible?", ("al área recortada",)),
        (7, "coordenada", "comparten coordenada exacta", ("D4.m7.bogota.coincidentes",)),
        (8, "intensidad", "Sin haber controlado", ("sin saber por qué",)),
        (9, "g(r)", "Sobre la función g(r)", ("cerca de r, no todas", "menos parejas que bajo el azar")),
        (10, "borde", "efecto de borde", ("parece más regular", "El sesgo crece con r")),
        (11, "banda", "banda por defecto de envelope()", ("su nivel puntual",)),
    ],
}
MODULO_QUIZ = {"cap4-trampas": 6, "cap4-curvas": 11, "cap4-quiz": 12}
_N_CONTENIDO = 11


def _tramos(numeros) -> str:
    """«1, 5 y 6», «7 a 9 y 11», «1 a 11»."""
    ns = sorted(set(numeros))
    grupos = [[ns[0]]]
    for x in ns[1:]:
        if x == grupos[-1][-1] + 1:
            grupos[-1].append(x)
        else:
            grupos.append([x])
    trozos = []
    for g in grupos:
        trozos += [f"{g[0]} a {g[-1]}"] if len(g) > 2 else [str(x) for x in g]
    return trozos[0] if len(trozos) == 1 else ", ".join(trozos[:-1]) + " y " + trozos[-1]


# Las opciones del bloque de trampas se CUENTAN: el módulo 6 decía «doce»
# (las preguntas) donde son las opciones. Y las entradillas salen de TEMAS_QUIZ.
_EN_LETRA = {4: "cuatro", 5: "cinco", 11: "once", 12: "doce", 15: "quince", 16: "dieciséis", 17: "diecisiete"}
_N_OPC = QUIZ_JS.split("AUTOEVALUACIONES['cap4-trampas']")[1].split("AUTOEVALUACIONES['")[0].count("{ texto:")
_N_Q = {c: len(t) for c, t in TEMAS_QUIZ.items()}
_MARCAS_QUIZ = {
    "@@N_OPCIONES@@": _EN_LETRA.get(_N_OPC),
    "@@N_TRAMPAS@@": _EN_LETRA.get(_N_Q["cap4-trampas"]),
    "@@N_CURVAS@@": _EN_LETRA.get(_N_Q["cap4-curvas"]),
    "@@N_FINAL@@": _EN_LETRA.get(_N_Q["cap4-quiz"]),
    "@@M_TRAMPAS@@": _tramos(f[0] for f in TEMAS_QUIZ["cap4-trampas"]),
    "@@M_CURVAS@@": _tramos(f[0] for f in TEMAS_QUIZ["cap4-curvas"]),
    "@@M_FINAL@@": _tramos(f[0] for f in TEMAS_QUIZ["cap4-quiz"]),
}
for _marca, _valor in _MARCAS_QUIZ.items():
    if not _valor or _marca not in MODULOS:
        sys.exit(f"PARADO: no se pudo rellenar la marca {_marca} de las autoevaluaciones")
    MODULOS = MODULOS.replace(_marca, _valor)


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
        sys.exit(f"PARADO: la región de {que} tiene {nl} líneas y el mínimo es {min_lineas}; "
                 "el ancla de cierre casó demasiado pronto")
    return texto[:i] + nuevo + texto[j + len(cierra):]


def sustituye(texto, ancla, nuevo, que):
    if texto.count(ancla) != 1:
        sys.exit(f"PARADO: el ancla de {que} aparece {texto.count(ancla)} veces")
    return texto.replace(ancla, nuevo)


# ---------------------------------------------------------------------
# R3 · T3.3 · «Lo que este capítulo añade al entorno»
#
# LAS LISTAS NO SE ESCRIBEN (el capítulo 3 se olvidó de matplotlib): salen de los `library()`, `::` e `import` de los
# bloques ya ensamblados, menos lo que el recuadro «Prepara tu entorno» del capítulo 1 PUBLICADO ya instala.
# ---------------------------------------------------------------------
CAP1_HTML = RAIZ / "Htmls_Espacial" / "capitulo-1-datos-espaciales.html"
_PIP = {"geopandas", "shapely", "pandas", "numpy", "scipy", "libpysal", "mapclassify", "matplotlib"}
_R_BASE = {"base", "stats", "utils", "graphics", "grDevices", "methods", "datasets", "tools", "grid", "parallel"}


def paquetes_de_los_bloques(doc: str) -> tuple[list[str], list[str]]:
    r, py = [], []
    for lang, cuerpo in re.findall(r'<pre><code class="language-(r|python)">(.*?)</code></pre>', doc, re.S):
        c = "\n".join(l for l in _html.unescape(cuerpo).splitlines() if not l.lstrip().startswith("#"))
        if lang == "r":
            for m in re.finditer(r'\b(?:library|require|requireNamespace)\(\s*["\']?([A-Za-z][\w.]*)|\b([A-Za-z][\w.]*)::', c):
                pq = m.group(1) or m.group(2)
                if pq not in _R_BASE and pq not in r:
                    r.append(pq)
            continue
        if re.search(r"\.plot\(|\bplt\.|\bmatplotlib\b", c) and "matplotlib" not in py:
            py.append("matplotlib")
        for l in c.splitlines():
            de, im = re.match(r"\s*from\s+([\w.]+)\s+import\b", l), re.match(r"\s*import\s+(.+)", l)
            nombres = [de.group(1)] if de else ([x.strip().split(" as ")[0] for x in im.group(1).split(",")] if im else [])
            for x in nombres:
                top = x.split(".")[0].strip()
                if top and top not in sys.stdlib_module_names and top not in py:
                    py.append(top)
    return r, py


def entorno_nuevo(doc: str) -> tuple[list[str], list[str]]:
    """Lo que los bloques cargan y el capítulo 1 no instala."""
    r, py = paquetes_de_los_bloques(doc)
    if not CAP1_HTML.is_file():
        sys.exit("PARADO: no está el capítulo 1 publicado, y el recuadro del entorno se mide contra él")
    t = CAP1_HTML.read_text(encoding="utf-8")
    i = t.find('id="prepara-tu-entorno"')
    caja = t[i:t.find("</div>", i)] if i >= 0 else ""
    v = re.search(r"paq &lt;- c\((.*?)\)", caja, re.S)
    r1 = re.findall(r'"([^"]+)"', v.group(1)) if v else []
    pip1 = [x for l in re.findall(r"^pip install (.*)$", _html.unescape(caja), re.M) for x in l.split()]
    if not r1 or not pip1:
        sys.exit("PARADO: no se pudo leer del capítulo 1 lo que instala su recuadro «Prepara tu entorno»")
    raros = [m for m in py if m not in _PIP]
    if raros:
        sys.exit(f"PARADO: los bloques importan {raros}, sin nombre de pip declarado")
    return [x for x in r if x not in r1], [m for m in py if m not in pip1]


def completa_entorno(doc: str) -> str:
    r, py = entorno_nuevo(doc)
    # El texto del recuadro dice que en Python no hace falta nada más: si algún día sí, hay que reescribirlo.
    if not py or not r:
        sys.exit(f"PARADO: el recuadro del entorno está escrito para paquetes nuevos de R y de Python; "
                 f"ahora son R {r} y Python {py}")
    cs = [f"<code>{x}</code>" for x in r]
    lista = cs[0] if len(cs) == 1 else ", ".join(cs[:-1]) + " y " + cs[-1]
    vector = "install.packages(" + (f'"{r[0]}"' if len(r) == 1 else "c(" + ", ".join(f'"{x}"' for x in r) + ")")
    lista_py = enumera([f"<code>{x}</code>" for x in py])
    pip = "pip install " + " ".join(py)
    for marca, valor in (("@@LISTA_R@@", lista), ("@@ORDEN_R@@", vector), ("@@LISTA_PY@@", lista_py),
                         ("@@ORDEN_PIP@@", pip)):
        if doc.count(marca) != (1 if marca != "@@ORDEN_R@@" else 2):
            sys.exit(f"PARADO: la marca {marca} aparece {doc.count(marca)} veces")
        doc = doc.replace(marca, valor)
    return doc


# ---------------------------------------------------------------------
# R3 · T3.2: la crónica de producción (auditores, generadores, rondas) no se lee. La guarda es la del
# capítulo 3 (cronica_visible), con la misma lista.
# ---------------------------------------------------------------------
_CRONICA = re.compile(r"\bauditor(?:es|ía|ías)?\b|\bensamblad(?:or|ores|o)\b"
                      r"|\bgenerador(?:es)?\b(?!\s+de\s+números\s+(?:pseudo)?aleatorios)"
                      r"|(?<![\w./-])json\b"
                      r"|\b(?:primera|anterior)\s+versión\b|\bversión\s+anterior\b"
                      r"|\bfase\s+0\b|\bplan\s+del\s+curso\b|\bsyllabus\b|\bmodelos?\s+de\s+lenguaje\b"
                      r"|\bgenera_\w+|\bprecalculo/(?!FUENTES\.md)|\bel\s+curso\s+descartó\b"
                      r"|\bno\s+publica\s+impresiones\b|\bverificad[oa]s?\s+contra\s+el\s+paquete\s+instalado\b"
                      r"|\bcalculad[oa]s?\s+en\s+R\s+por\b|\bes\s+el\s+aviso,\s+no\s+el\s+ejemplo\b"
                      r"|\bUn\s+caso\s+de\s+aviso\b|\banexo\s+del\s+módulo\b"
                      r"|\bronda\s+\d\b|\bse\s+añadi[óo]\s+en\s+la\b", re.I)
_ATRIBUTOS_LEIDOS = re.compile(r'\b(?:aria-label|title|alt|placeholder)="([^"]*)"')
_AVISOS_JS = ("console.", "mal.push(", "throw new Error(")
_COMENTARIO_JS = re.compile(r"(^|[\s;,{}()\]])//.*$", re.M)


def _sin_avisos(js: str) -> str:
    """El JavaScript sin las llamadas cuyos textos solo ve quien depura."""
    trozos, i = [], 0
    while True:
        cand = [(js.find(pf, i), pf) for pf in _AVISOS_JS]
        cand = [(j, pf) for j, pf in cand if j >= 0]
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


def _plano(x: str) -> str:
    return " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", x)).split())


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


def guardas_de_r3(doc: str) -> list[str]:
    """R3: la crónica de producción fuera de lo que se lee, y las duraciones medidas."""
    problemas = [f"R3: crónica de producción en lo que lee el estudiante, {h}" for h in cronica_visible(doc)]
    try:
        medidas = mide_duraciones_cap1.mide(doc)
        decl = mide_duraciones_cap1.declaradas(doc)
    except (SystemExit, Exception) as ex:   # noqa: BLE001
        return problemas + [f"R3: no se pueden medir las duraciones del documento: {ex}"]
    if len(decl) != len(medidas):
        problemas.append(f"R3: la barra declara {len(decl)} duraciones para {len(medidas)} módulos")
    for e, d in zip(medidas, decl):
        med = e["min_principal"]
        # La barra declara minutos enteros: en un módulo de menos de tres minutos el redondeo solo ya pasa del
        # 15 % (el 13 mide 1.7), así que el margen nunca baja de medio minuto.
        if abs(d - med) > max(mide_duraciones_cap1.TOLERANCIA * med, 0.5):
            problemas.append(f"R3: la duración declarada del módulo {e['modulo']} ({d} min) se sale de "
                             f"±15 % de la medida ({med:.1f} min, mide_duraciones_cap1.py)")
    return problemas


# =====================================================================
# T5.1 · LAS GUARDAS DE LAS AUTOEVALUACIONES (molde: ensambla_cap3.py)
# Leen las preguntas ya barajadas y pintadas (las cifras resueltas contra el JSON):
#   · cada pregunta declara `modulo`, coincide con TEMAS_QUIZ, su tema está en la pregunta y en la prosa de ese
#     módulo, trae `pista`, y lo que se lee al fallarla manda sobre todo a ese módulo;
#   · la clave no se mueve; el cuestionario final cubre los módulos de contenido;
#   · la correcta no se delata por la longitud, la letra ni los absolutos; las de varias, dos ciertas y dos falsas;
#   · un `grafico` dibuja, trae texto alternativo y ese texto no copia la clave;
#   · las entradillas cuentan las preguntas y los módulos que hay;
#   · ninguna cifra escrita en QUIZ_JS, en número o en letra, salvo frases enteras;
#   · y las cifras que las claves juntan siguen diciendo lo que la clave dice.
# =====================================================================
HOLGURA_LONGITUD = 0.25
_LITERAL_JS = re.compile(r"'(?:[^'\\\n]|\\.)*'")
_ABSOLUTO = re.compile(r"\b(?:siempre|nunca|jamás|necesariamente|ning[úu]n[oa]?s?|tod[oa]s?|cualquier"
                       r"|cualquiera|únicamente|solo|sin\s+excepción|nada)\b", re.I)
_DIGITOS_PERMITIDOS = re.compile(r"[Mm]ódulos? \d+(?: y \d+)?|#[0-9A-Fa-f]{6}")
_CIFRA_SUELTA = re.compile(r"(?<![\w-])\d[\d.,]*")
_CIFRA_EN_LETRA = re.compile(
    r"\b(?:dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|dieci\w+|veint\w+|treinta"
    r"|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|cien|ciento|\w+cientos|quinientos|mil|miles|millar(?:es)?"
    r"|mill[oó]n(?:es)?|mitad|doble|triple|tercio|cuarto|quinto)\b", re.I)
# Literales ENTEROS con una cifra: se admiten tal como están escritos, y lo que afirman se comprueba en
# `_cifras_que_sostienen_las_claves()`. Un fragmento admitido dejaría pasar cualquier frase que lo contuviera.
_LITERALES_CON_CIFRA = frozenset((
    '. Y el módulo 5 construye dos patrones con χ² = ',
    ', donde deja de valer cero, G sube antes que la referencia, porque muchos puntos hallan pronto un vecino, y F sube después, porque hay sitios lejos de todo punto. Las dos apuntan a lo mismo aunque vayan a lados opuestos.',
    'Un informe dice «en Bogotá hay 5.7 sedes educativas por km²». ¿Qué le falta para ser una afirmación completa?',
    ' entre las dos.',
    'Ayuda, pero no arregla el problema: el número de sedes apenas cambia entre las dos ventanas, sube un ',
    'Dos patrones tienen exactamente el mismo χ² en el test de cuadrantes. ¿Qué se puede concluir?',
    'El χ² resume los conteos en un número, y números iguales salen de conteos distintos: intercambiar el contenido de dos celdas de igual área no lo mueve. Y con los mismos conteos tampoco dice nada de lo que hay dentro: el módulo 5 construye dos patrones con χ² = ',
    'Poco: solo que los dos tienen la misma intensidad media',
    'No. El χ² no compara los dos patrones entre sí: cada uno se mide contra su propia esperanza, y dos patrones con n muy distintos pueden dar el mismo número.',
    'Que los dos colocan sus puntos de una manera muy parecida',
    'No: los dos patrones del módulo 5 dan el mismo χ², y su distancia media al vecino se multiplica por ',
    'Que los dos son compatibles con una intensidad constante',
    'No se puede concluir, ni en un sentido ni en el otro. Que los dos χ² coincidan no dice si son grandes o pequeños; y aunque lo dijera, el test no separa una intensidad variable de un agrupamiento: rechazar no demuestra la primera, y no rechazar no demuestra una intensidad constante.',
    'Módulo 5: dos patrones distintos pueden dar el mismo estadístico.',
    'El test de cuadrantes sobre las sedes de Bogotá con una rejilla 10×10 rechaza con un p-valor minúsculo, y R avisa de que algunas esperanzas son pequeñas. Con esa salida y nada más, ¿qué afirmaciones están justificadas?',
    'La nula que se rechaza pide dos cosas a la vez.',
    'Sobre las secuoyas, el test de cuadrantes rechaza con rejilla de tres por tres y no rechaza con la de dos por dos. ¿Qué se hace con eso?',
    'Eso es: G sube antes que la referencia, porque cada punto halla pronto un vecino, y F sube después, porque hay sitios lejos de todo punto. Las dos apuntan a lo mismo aunque vayan a lados opuestos.',
    'Aleatorio: las dos curvas acaban subiendo igual que la del azar',
    ', se tomó un metro cuadrado como diez decímetros cuadrados, y son cien. La tolerancia admite redondear a tres o dos decimales.',
    'En la rejilla de dos por dos sobre la ventana urbana, las celdas tienen ',
    'Se ensancha, porque su nivel puntual 2/(nsim+1) ha cambiado',
))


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
    """`D4.a.b[0].c` o `D4.a.length`, leído de D."""
    m = re.fullmatch(r"D4((?:\.\w+|\[\d+\])+)", ruta.strip())
    if not m:
        raise ValueError(ruta)
    o = D
    for clave, indice in re.findall(r"\.(\w+)|\[(\d+)\]", m.group(1)):
        o = len(o) if clave == "length" else o[clave] if clave else o[int(indice)]
    return o


def _numero_js(v) -> str:
    return str(int(v)) if float(v).is_integer() else repr(float(v))


def _pinta_js(expr: str) -> str:
    """El texto que el navegador pinta para una expresión de las que usa el quiz."""
    fuera = []
    for t in _sumandos_js(expr):
        if len(t) >= 2 and t[0] == "'" and t[-1] == "'":
            fuera.append(re.sub(r"\\(.)", r"\1", t[1:-1]))
            continue
        m = re.fullmatch(r"n5\(([\w.\[\]]+)(?:,\s*(\d+))?\)", t)
        if m:
            fuera.append(f"{float(_dato_js(m.group(1))):.{int(m.group(2) or 5)}f}")
            continue
        m = re.fullmatch(r"miles4\(([\w.\[\]]+)\)", t)
        if m:
            fuera.append(f"{round(float(_dato_js(m.group(1)))):,}".replace(",", "\u202f"))
            continue
        m = re.fullmatch(r"([\w.\[\]]+)\.join\('([^']*)'\)", t)
        if m:
            fuera.append(m.group(2).join(_numero_js(x) for x in _dato_js(m.group(1))))
            continue
        v = _dato_js(t)
        if isinstance(v, (dict, list, bool)):
            raise ValueError(t)
        fuera.append(v if isinstance(v, str) else _numero_js(v))
    return _plano("".join(fuera))


def _modulos_de(doc: str) -> list[str]:
    return re.findall(r'<template id="module-\d+">(.*?)</template>', doc, re.S)


def preguntas_del_quiz(doc: str) -> tuple[dict[str, list[dict]], list[str]]:
    """Las preguntas de cada autoevaluación del documento, ya pintadas."""
    quices, problemas = {}, []
    for m in re.finditer(r"\n    AUTOEVALUACIONES\['([^']+)'\] = \[", doc):
        clave = m.group(1)
        ini = doc.index("[", m.end() - 1)
        region = "\n".join(l for l in doc[ini:_fin(doc, ini)].splitlines() if not l.lstrip().startswith("//"))
        lista = []
        for k, (a, b) in enumerate(_bloques(region, 1, len(region) - 1), 1):
            bloque = region[a:b]
            ref = f"{clave} #{k}"
            p = {"ref": ref, "bloque": bloque,
                 "tipo": (re.search(r"\btipo:\s*'(\w+)'", bloque) or [None, "opcion"])[1],
                 "modulo": int((re.search(r"\bmodulo:\s*(\d+)", bloque) or [0, 0])[1]),
                 "opciones": [], "retros": []}
            for campo in ("pregunta", "pista", "retroFallo", "retroAcierto"):
                expr = _expresion_js(bloque, campo)
                try:
                    p[campo] = _pinta_js(expr) if expr else ""
                except (ValueError, KeyError, IndexError, TypeError):
                    problemas.append(f"T5.1: {ref}: no sé pintar el campo {campo} (`{expr[:70]}`); solo entiendo "
                                     "literales, D4, n5(), miles4() y join()")
                    p[campo] = ""
            mo = re.search(r"\bopciones\s*:\s*\[", bloque)
            if mo:
                oi = bloque.index("[", mo.end() - 1)
                of = _fin(bloque, oi)
                for oa, ob in _bloques(bloque, oi + 1, of - 1):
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
    """Lo que lee quien falla, según el motor de la plantilla."""
    if p["tipo"] in ("opcion", "grafico"):
        return [r for ok, r in p["retros"] if not ok] + [p["retroFallo"]]
    if p["tipo"] == "multiple":
        return [p["retroFallo"]] + [r for _, r in p["retros"]]
    return [p["retroFallo"]]


def _cifras_que_sostienen_las_claves() -> list[str]:
    """Lo que cada clave y cada retroalimentación afirman, contra el dato que lo mide. Si R cambia, PARA aquí."""
    fallos = []

    def exige_q(cond, que):
        try:
            bien = bool(cond())
        except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError):
            bien = False
        if not bien:
            fallos.append(f"T5.1: la clave {que}, y el dato ya no lo sostiene")

    q = D["quiz"]
    banda = D["m4"]["R_csr"]
    m1, m3, m5, m6, m7 = D["m1"], D["m3"], D["m5"], D["m6"], D["m7"]
    m8, m9, m10, m11 = D["m8"], D["m9"], D["m10"], D["m11"]
    exige_q(lambda: f"{m1['urbana']['lambda_km2']:.1f}" == "5.7" and m1["urbana"]["n"] < m1["dc"]["n"]
            and m1["aumento_n_pct"] > 0 and m1["factor_lambda"] > 1 and m1["dc"]["lambda_km2"] < m1["urbana"]["lambda_km2"]
            and m1["urbana"]["n"] + m1["urbana"]["fuera"] == m1["sedes_total"],
            "de la ventana dice que hay 5.7 sedes por km² en la urbana y que al pasar al D.C. suben las sedes y baja λ")
    emp = q["empate"]
    exige_q(lambda: sum(emp["a"]) == sum(emp["b"]) and sorted(emp["a"]) != sorted(emp["b"])
            and all(abs(sum((o - sum(v) / len(v)) ** 2 for o in v) / (sum(v) / len(v)) - emp["chi2"]) < 1e-9
                    for v in (emp["a"], emp["b"])),
            "de la trampa del χ² da dos juegos de conteos distintos con el mismo valor")
    exige_q(lambda: m5["nn_cociente"] > 1.2 and m5["original"]["chi2"] == m5["rebarajado"]["chi2"],
            "de los dos patrones dice que comparten χ² y no la distancia al vecino")
    exige_q(lambda: D["m2"]["urbana"]["celdas_esperanza_baja"] > 0 and D["m2"]["urbana"]["p_valor"] < 1e-6
            and q["regla_esperada"] == 5,
            "de la salida del test sobre Bogotá dice que rechaza y que hay esperanzas pequeñas")
    r = m6["redwood"]
    exige_q(lambda: (r["nx"][0], r["nx"][1]) == (2, 3) and (r["rechaza"][0], r["rechaza"][1]) == (0, 1)
            and r["celdas_esperanza_baja"][1] == 0 and m6["redwood_rechazos"] == len(m6["nxs"]) - 1,
            "de las secuoyas dice que la rejilla de 2×2 no rechaza y la de 3×3, que cumple la regla, sí")
    g = _rama("gfQuiz4")
    exige_q(lambda: min(r for r, y in zip(g["r_g"], g["g_obs"]) if y > 0) == q["gf"]["g_desde"],
            "de la figura de G dice desde qué r deja de valer cero")
    exige_q(lambda: g["g_mediana"] < g["csr_mediana"] < g["f_mediana"],
            "de la figura de G y F dice que el patrón es agregado respecto del azar")
    k = _rama("lrQuiz4")
    en_r = lambda xs, ys: ys[min(range(len(xs)), key=lambda i: abs(xs[i] - q["lr"]["r"]))]
    exige_q(lambda: abs(en_r(k["r"], k["l_menos_r"]) - q["lr"]["l_menos_r"]) < 1e-5
            and abs(en_r(m9[FIGURAS_QUIZ["lrQuiz4"]["ramas"][0][0].rsplit(".", 1)[1]]["r"],
                          m9[FIGURAS_QUIZ["lrQuiz4"]["ramas"][0][0].rsplit(".", 1)[1]]["g_obs"]) - q["lr"]["g"]) < 1e-5,
            "de la figura de L − r cita los valores de la curva que se pinta")
    exige_q(lambda: q["lr"]["l_menos_r"] > 0.02 and q["lr"]["g"] < 1,
            "de la figura de L − r dice que hay más parejas acumuladas y no sobran parejas a esa distancia")
    exige_q(lambda: min(k["l_menos_r"]) < 0 and k["r"][k["l_menos_r"].index(min(k["l_menos_r"]))] < 0.05,
            "del texto alternativo de L − r dice que la curva baja de cero solo en las distancias más cortas")
    c = _rama("gAnilloQuiz4")
    exige_q(lambda: q["g_cells"]["r_hueco"] < c["r_g_max"] and c["g_max"] > 1.5
            and max(y for x, y in zip(c["r"], c["g_obs"]) if x <= q["g_cells"]["r_hueco"]) < 0.1,
            "de la figura de g dice que casi no hay parejas muy cercanas")
    e = q["envolvente"]
    ef = D["fig"]["envolvente"]
    exige_q(lambda: -0.03 < min(min(ef["sims"][e["sim"] - 1]), min(ef["bandas"][-1]["lo"]))
            and max(max(ef["sims"][e["sim"] - 1]), max(ef["bandas"][-1]["hi"])) < 0.03,
            "de la figura de la banda la pinta entera dentro del eje, de -0.03 a 0.03")
    exige_q(lambda: 0 < e["nodos"] < e["total"] / 3 and e["sim"] == D["fig"]["envolvente"]["resaltada"]
            and e["nsim"] == m11["nsim"] and q["banda_pct"] == 95,
            "de la figura de la banda dice que una simulación del azar se sale en un tramo corto")
    lam = q["lambda"]
    exige_q(lambda: abs(lam["por_m2"] - lam["n"] / lam["area_m2"]) < 1e-5 and abs(lam["area_dm2"] - 100 * lam["area_m2"]) < 1e-6,
            "de los pinos suecos da una intensidad por metro cuadrado")
    cuadros = [D["m3"][nombre] for _, nombre in FIGURAS_QUIZ["MAPAS_QUIZ4"]["ramas"]]
    exige_q(lambda: [len(_dato_js(rama + ".x")) for rama, _ in FIGURAS_QUIZ["MAPAS_QUIZ4"]["ramas"]]
            == [c["n"] for c in cuadros]
            and all(c["area"] == 1 and abs(c["nn_media"] * 2 * c["n"] ** 0.5 - c["clark_evans"]) < 1e-6 for c in cuadros),
            "de los tres mapas describe cada cuadro con el número de puntos y la distancia al vecino de su patrón")
    exige_q(lambda: m3["cells"]["clark_evans"] > banda["q975"] and m3["redwood"]["clark_evans"] < banda["q025"]
            < m3["japanesepines"]["clark_evans"] < banda["q975"],
            "de los tres mapas dice cuál R es de cuál y que la del reparto sin orden cae en la banda")
    exige_q(lambda: banda["q025"] < q["csr"]["r"] < 1 < banda["media"] and q["csr"]["n"] == D["m4"]["lambda"],
            "de la R menor que uno dice que cae dentro de la banda del azar")
    ch = q["chi"]
    exige_q(lambda: abs(ch["chi2"] - ch["chi2_redondeado"]) < 0.5 < abs(ch["chi2"] - ch["sobre_observado"])
            and abs(ch["chi2"] - ch["iguales"]) > 0.5,
            "del χ² sobre la rejilla de 2×2 da un valor que las fracciones redondeadas permiten")
    nx, baja = m6["nxs"], m6["bogota"]["celdas_esperanza_baja"]
    exige_q(lambda: baja[nx.index(q["rejillas"]["baja"])] > 0 and baja[nx.index(q["rejillas"]["limpia"])] == 0
            and q["rejillas"]["baja"] < q["rejillas"]["limpia"],
            "de la rejilla sobre Bogotá dice que la más gruesa rompe la regla y la más fina no")
    exige_q(lambda: abs(m7["duplicados"]["g_empirica_en_cero"] * m7["bogota"]["n"] - m7["bogota"]["coincidentes"]) < 0.5,
            "de los duplicados dice que la G en el origen es su fracción")
    exige_q(lambda: min(m8["bogota"]["l_menos_r"]) >= 0 and max(m8["bogota"]["l_menos_r"]) > 0,
            "de la L − r de Bogotá dice que no baja de cero")
    exige_q(lambda: m10["sesgo_max_pct"] > 0 and abs(m10["r_sesgo_max"] - m10["r"][-1]) < 1,
            "del borde dice que el déficit es máximo en el último r")
    esc = m11["escala_nsim"]
    exige_q(lambda: all(x["nrank_defecto"] == 1 and abs(x["nivel_defecto"] - 2 / (x["nsim"] + 1)) < 1e-4 for x in esc)
            and esc[3]["ancho_defecto"] > esc[1]["ancho_defecto"] > esc[0]["ancho_defecto"],
            "de envelope() dice que la banda por defecto es el mínimo-máximo y se ensancha")
    return fallos


# Qué rama del JSON pinta cada figura con pregunta, y la huella del código que la pinta: si cambia cualquiera de las
# dos, el ensamblado para, porque la clave se escribió mirando ESA figura. Tras revisarla, se actualiza aquí.
# En los mapas la rama va con el patrón cuyas cifras usan la clave y el texto alternativo (cuadros A, B y C).
FIGURAS_QUIZ = {
    "MAPAS_QUIZ4": {"ramas": (("D4.fig.pesos", "japanesepines"), ("D4.fig.gf.redwood", "redwood"),
                              ("D4.fig.gf.cells", "cells")), "huella": "9c6f61ed798f"},
    "mapasQuiz4": {"ramas": (), "huella": "7a2feba9ef88"},
    "gfQuiz4": {"ramas": (("D4.m7.redwood", ""),), "huella": "8169bd105a97"},
    "lrQuiz4": {"ramas": (("D4.m8.redwood", ""),), "huella": "50afb891b3d3"},
    "gAnilloQuiz4": {"ramas": (("D4.m9.cells", ""),), "huella": "8d7f90bc6c58"},
    "bandaQuiz4": {"ramas": (("D4.fig.envolvente", ""), ("D4.quiz.envolvente.sim", "")), "huella": "a993ba816a2d"},
}
# La función que dibuja cada pregunta con figura: (autoevaluación, posición).
FIGURA_DE = {("cap4-curvas", 0): "gfQuiz4", ("cap4-curvas", 1): "lrQuiz4", ("cap4-curvas", 2): "gAnilloQuiz4",
             ("cap4-curvas", 3): "bandaQuiz4", ("cap4-quiz", 2): "mapasQuiz4"}
# Una clave no atribuye causa: si una retro de opción correcta habla de atracción o de demostrar, tiene que negarlo.
_CAUSA = re.compile(r"\b(?:atraen|atracci[óo]n|demuestran?|prueba\s+que|a\s+causa\s+de)\b", re.I)
_NEGACION = re.compile(r"\b(?:no|ni|sin|tampoco|ning[úu]n[oa]?)\b", re.I)


def _rama(figura: str):
    """El bloque del JSON que pinta `figura`, según FIGURAS_QUIZ."""
    return _dato_js(FIGURAS_QUIZ[figura]["ramas"][0][0])


def _funcion_js(doc: str, nombre: str) -> str:
    m = re.search(rf"\n    const {nombre} = .*?\n    \}};\n", doc, re.S)
    return m.group(0) if m else ""


def _huella(fuente: str) -> str:
    return hashlib.sha1(" ".join(fuente.split()).encode("utf-8")).hexdigest()[:12]


def guardas_de_las_figuras(doc: str, quices: dict) -> list[str]:
    fallos = []
    for nombre, f in FIGURAS_QUIZ.items():
        fuente = _funcion_js(doc, nombre)
        leidas = [r for r in re.findall(r"D4(?:\.\w+|\[[^\]]*\])+", fuente)]
        dichas = [r for r, _ in f["ramas"]]
        if any(not any(l == d or l.startswith(d + ".") for l in leidas) for d in dichas) or \
           any(not any(l == d or l.startswith(d + ".") for d in dichas) for l in leidas):
            fallos.append(f"T5.1: la figura `{nombre}` lee {leidas} y FIGURAS_QUIZ declara {dichas}")
        if _huella(fuente) != f["huella"]:
            fallos.append(f"T5.1: el código de la figura `{nombre}` cambió (huella {_huella(fuente)}): comprueba que la "
                          "clave y el texto alternativo sigan valiendo y actualiza FIGURAS_QUIZ")
    for (clave, i), nombre in FIGURA_DE.items():
        pregs = quices.get(clave, [])
        if len(pregs) <= i or not re.search(rf"\bdibujar:\s*{nombre}\b", pregs[i]["bloque"]):
            fallos.append(f"T5.1: {clave} #{i + 1} ya no dibuja con `{nombre}`")
    for pregs in quices.values():
        for p in pregs:
            textos = [r for ok, r in p["retros"] if ok] + [t for t, ok in p["opciones"] if ok] + [p["retroAcierto"]]
            for frase in (x for t in textos for x in re.split(r"(?<=[.;:?!])\s+", t)):
                if _CAUSA.search(frase) and not _NEGACION.search(frase):
                    fallos.append(f"T5.1: {p['ref']}: lo que se da por cierto atribuye una causa: «{frase[:80]}»")
    return fallos


def _en_escalera(quices: dict) -> list[str]:
    """Las autoevaluaciones cuyas claves de una sola respuesta salen en orden seguido."""
    malas = []
    for clave, pregs in quices.items():
        pos = [next((i for i, (_, ok) in enumerate(p["opciones"]) if ok), -1)
               for p in pregs if p["tipo"] not in ("multiple", "numerica")]
        pasos = {b - a for a, b in zip(pos, pos[1:])}
        if len(pos) >= 3 and pasos in ({1}, {-1}):
            malas.append(clave)
    return malas


def _buen_reparto(candidato: str) -> bool:
    quices = preguntas_del_quiz(candidato)[0]
    return not posiciones_cargadas(quices) and not _en_escalera(quices)


def guardas_del_quiz(doc: str) -> list[str]:
    quices, problemas = preguntas_del_quiz(doc)
    mods = _modulos_de(doc)
    prosa = {k + 1: _plano(re.sub(r"<pre\b.*?</pre>", " ", c, flags=re.S)).lower() for k, c in enumerate(mods)}
    if set(quices) != set(TEMAS_QUIZ):
        problemas.append(f"T5.1: las autoevaluaciones son {sorted(quices)} y TEMAS_QUIZ declara {sorted(TEMAS_QUIZ)}")
    for clave, temas in TEMAS_QUIZ.items():
        pregs = quices.get(clave, [])
        if len(pregs) != len(temas):
            problemas.append(f"T5.1: «{clave}» tiene {len(pregs)} preguntas y TEMAS_QUIZ declara el tema de {len(temas)}")
        larga = corta = unas = 0
        for p, (modulo, tema, ancla, claves) in zip(pregs, temas):
            ref = p["ref"]
            if not p["modulo"]:
                problemas.append(f"T5.1: {ref} no declara `modulo`")
            elif p["modulo"] != modulo:
                problemas.append(f"T5.1: {ref} declara `modulo: {p['modulo']}` y TEMAS_QUIZ la pone en el módulo {modulo}")
            if not p["pista"]:
                problemas.append(f"T5.1: {ref} no trae `pista`")
            if any(r.rstrip().endswith(f"Módulo {p['modulo']}.") for _, r in p["retros"]):
                problemas.append(f"T5.1: una retro de {ref} repite la etiqueta «Módulo {p['modulo']}» que ya da la "
                                 "frase de fallo, y se leen seguidas")
            if f"Módulo {p['modulo']}" not in p["retroFallo"]:
                problemas.append(f"T5.1: la frase de fallo de {ref} no nombra el módulo {p['modulo']} que declara")
            manda: dict[int, int] = {}
            for texto in _al_fallar(p):
                for g in re.findall(r"módulos?\s+(\d+(?:\s+y\s+\d+)?)", texto, re.I):
                    for k in re.findall(r"\d+", g):
                        manda[int(k)] = manda.get(int(k), 0) + 1
            if not manda:
                problemas.append(f"T5.1: nada de lo que se lee al fallar {ref} manda repasar un módulo")
            elif p["tipo"] == "multiple":
                if f"Módulo {p['modulo']}" not in p["retroFallo"]:
                    problemas.append(f"T5.1: la frase de fallo de {ref} no nombra el módulo {p['modulo']} que declara")
            elif manda.get(p["modulo"], 0) < max(manda.values()):
                problemas.append(f"T5.1: {ref} declara `modulo: {p['modulo']}` y lo que se lee al fallarla manda sobre "
                                 f"todo al módulo {max(manda, key=manda.get)}: «módulos por repasar» apuntaría mal")
            if tema.lower() not in p["se_pregunta"]:
                problemas.append(f"T5.1: ni el enunciado ni las opciones de {ref} hablan ya de «{tema}»")
            if ancla.lower() not in p["pregunta"].lower():
                problemas.append(f"T5.1: el enunciado de {ref} ya no dice «{ancla}»: si cambió de caso, hay que revisar "
                                 f"su clave y su fila de TEMAS_QUIZ")
            if tema.lower() not in prosa.get(p["modulo"], ""):
                problemas.append(f"T5.1: {ref} remite al módulo {p['modulo']}, que no trata «{tema}»")
            if p["modulo"] > MODULO_QUIZ.get(clave, 0):
                problemas.append(f"T5.1: {ref} pregunta por el módulo {p['modulo']} antes de que se haya leído")
            if p["tipo"] == "grafico":
                if not re.search(r"\bdibujar\s*:", p["bloque"]):
                    problemas.append(f"T5.1: {ref} es de tipo «grafico» y no trae `dibujar`: no se pinta ningún gráfico")
                if not re.search(r"\bdescripcionGrafico\s*:", p["bloque"]):
                    problemas.append(f"T5.1: {ref} es de tipo «grafico» y no trae `descripcionGrafico`")
            ops = p["opciones"]
            if p["tipo"] == "numerica":
                if (_expresion_js(p["bloque"], "respuesta"),) != claves:
                    problemas.append(f"T5.1: la clave de {ref} se movió: responde `{_expresion_js(p['bloque'], 'respuesta')}` "
                                     f"y TEMAS_QUIZ declara {list(claves)}")
                continue
            buenas = [t for t, ok in ops if ok]
            malas_t = [t for t, ok in ops if not ok]
            if (len(buenas) != len(claves) or any(sum(c in t for t in buenas) != 1 for c in claves)
                    or any(c in t for c in claves for t in malas_t)):
                problemas.append(f"T5.1: la clave de {ref} se movió: las marcadas como correctas son "
                                 f"{[t[:40] for t in buenas]} y TEMAS_QUIZ declara {list(claves)}")
            if p["tipo"] == "multiple" and (len(malas_t) < 2 or len(buenas) < 2):
                problemas.append(f"T5.1: {ref} es de varias respuestas con {len(buenas)} ciertas y {len(malas_t)} falsas: "
                                 f"hacen falta al menos dos de cada")
            if len(ops) < 3 or not malas_t or not buenas:
                continue
            malas = sorted(len(t) for t in malas_t)
            mediana = (malas[len(malas) // 2] if len(malas) % 2
                       else (malas[len(malas) // 2 - 1] + malas[len(malas) // 2]) / 2)
            for t in buenas:
                if abs(len(t) - mediana) > HOLGURA_LONGITUD * mediana:
                    problemas.append(f"T5.1: {ref}: la opción correcta «{t[:50]}» mide {len(t)} caracteres y la mediana "
                                     f"de las incorrectas es {mediana:g}: delata por su longitud")
            con_abs = [t for t in malas_t if _ABSOLUTO.search(t)]
            if len(con_abs) >= 2 and not any(_ABSOLUTO.search(t) for t in buenas):
                problemas.append(f"T5.1: {ref}: {len(con_abs)} opciones falsas llevan un absoluto y ninguna cierta")
            if p["tipo"] in ("opcion", "grafico") and len(buenas) == 1:
                unas += 1
                larga += len(buenas[0]) > malas[-1]
                corta += len(buenas[0]) < malas[0]
        for veces, cual in ((larga, "larga"), (corta, "corta")):
            if unas and veces * 3 > unas:
                problemas.append(f"T5.1: en «{clave}» la correcta es la opción más {cual} en {veces} de las {unas} "
                                 f"preguntas de una respuesta (tope: un tercio)")
    problemas += posiciones_cargadas(quices)
    problemas += [f"T5.1: en «{c}» las claves salen en escalera (a, b, c, d…)" for c in _en_escalera(quices)]

    final = {p["modulo"] for p in quices.get("cap4-quiz", [])}
    if final != set(range(1, _N_CONTENIDO + 1)):
        problemas.append(f"T5.1: el cuestionario final cubre los módulos {sorted(final)} y los de contenido son del 1 "
                         f"al {_N_CONTENIDO}")

    en_letra = {v: q for q, v in _EN_LETRA.items()}
    for clave, k in MODULO_QUIZ.items():
        pregs = quices.get(clave, [])
        cubre = _tramos(p["modulo"] for p in pregs) if pregs else ""
        cuerpo = mods[k - 1] if len(mods) >= k else ""
        m = re.search(rf'<div class="quiz" data-quiz="{clave}">\s*<h4>(.*?)</h4>.*?<p[^>]*>(.*?)</p>', cuerpo, re.S)
        if not m:
            problemas.append(f"T5.1: no encuentro la entradilla de «{clave}» en el módulo {k}")
            continue
        anuncio = _plano(m.group(2))
        dichas = [int(w) if w.isdigit() else en_letra[w.lower()]
                  for w in re.findall(r"\b(\d+|[a-záéíóú]+)\s+(?:preguntas|trampas)\b", anuncio, re.I)
                  if w.isdigit() or w.lower() in en_letra]
        if not dichas or any(x != len(pregs) for x in dichas):
            problemas.append(f"T5.1: el módulo {k} anuncia {dichas or 'sin número'} preguntas y «{clave}» tiene {len(pregs)}")
        if f"módulos {cubre}" not in anuncio:
            problemas.append(f"T5.1: la entradilla de «{clave}» no dice qué módulos cubre, que son {cubre}: «{anuncio}»")

    dicho = TITULOS[11][1].split()[0].lower()
    if dicho != _EN_LETRA.get(len(quices.get("cap4-quiz", []))):
        problemas.append(f"T5.1: el menú anuncia «{dicho}» preguntas en el módulo 12 y «cap4-quiz» tiene "
                         f"{len(quices.get('cap4-quiz', []))}")

    js = "\n".join(l for l in QUIZ_JS.splitlines() if not l.lstrip().startswith("//"))
    cuerpos = [js[js.index("[", m.end() - 1):_fin(js, js.index("[", m.end() - 1))]
               for m in re.finditer(r"\n    AUTOEVALUACIONES\['[^']+'\] = \[", js)]
    for cuerpo in cuerpos:
        for lit in _LITERAL_JS.findall(cuerpo):
            texto = lit[1:-1]
            if texto in _LITERALES_CON_CIFRA:
                continue
            if _CIFRA_SUELTA.search(_DIGITOS_PERMITIDOS.sub(" ", texto)):
                problemas.append(f"T5.1: un texto del quiz lleva una cifra escrita a mano: «{texto[:80]}»")
            hallada = _CIFRA_EN_LETRA.search(texto)
            if hallada:
                problemas.append(f"T5.1: un texto del quiz lleva la cifra en letra «{hallada.group(0)}» fuera de las "
                                 f"frases comprobadas: «{texto[:80]}»")
        sin_lit = _LITERAL_JS.sub("''", cuerpo)
        sin_lit = re.sub(r"\b(?:modulo|alto|tolerancia):\s*[\d.]+|\[\d+\]|,\s*\d+\)", " ", sin_lit)
        for num in re.findall(r"(?<![\w.])\d[\d.]*", sin_lit):
            problemas.append(f"T5.1: el quiz calcula o escribe el número {num} fuera de un texto")
    problemas += _cifras_que_sostienen_las_claves()
    problemas += guardas_de_las_figuras(doc, quices)
    return problemas


SEMILLA_CONOCIDA = "cap4-r5-35"


# ---------------------------------------------------------------------
# R5 · T5.2: los once ejercicios
# ---------------------------------------------------------------------
def _ya_contestado() -> dict[int, list[str]]:
    """Las cifras con las que el módulo de cada ejercicio ya contesta su pregunta, sobre el mismo dato o sobre el que
    el ejercicio no debe repetir. Ninguna puede salir en el enunciado, la pista, la tabla ni la lectura."""
    m1, m2, m3, m6, m7, m10, m11 = D["m1"], D["m2"], D["m3"], D["m6"], D["m7"], D["m10"], D["m11"]
    return {
        1: [n(m1["factor_lambda"]), n(m1["urbana"]["lambda_km2"]), n(m1["dc"]["lambda_km2"])],
        2: [n(m2["urbana"]["dispersion"], 2), n(m2["urbana"]["dispersion_nula"], 2), n(m2["urbana"]["chi2"], 2)],
        3: [n(m3["japanesepines"]["clark_evans"]), n(m3["japanesepines"]["clark_evans"], 2)],
        5: [n(m6["bogota"]["chi2"][0], 2)] if isinstance(m6["bogota"].get("chi2"), list) else [],
        7: [n(m7["duplicados"]["clark_evans_sin"], 4), n(m7["bogota"]["coincidentes_pct"], 2)],
        10: [n(m10["sesgo_max_pct"], 1), n(m10["sesgo_max_pct"], 5)],
        11: [n(m11["tasa_salida_bogota"]["pct"], 5), n(m11["tasa_salida_bogota"]["pct"], 1)],
    }


# Cuántas líneas `#>` anuncia cada bloque de ejercicio, (R, Python): si alguien borra un anuncio,
# `verifica_bloques` no lo nota (solo mira que lo anunciado salga) y esta cuenta sí.
_ANUNCIOS_T52 = {1: (5, 5), 2: (9, 9), 3: (10, 4), 4: (8, 7), 5: (6, 6), 6: (10, 10), 7: (6, 6), 8: (11, 11),
                 9: (5, 5), 10: (14, 16), 11: (19, 19)}
_LEE = re.compile(r"""["']([^"'\n]*\.(?:gpkg|csv|gal|shp|geojson|rds|json|parquet|tif))["']""")
_RUTA_POR_TROZOS = re.compile(r"""file\.path\(|os\.path\.join|Path\(|["'](?:\.\./)?(?:entrega/)?datos/?["']|datos/\{""")


def guardas_de_t52(doc: str) -> list[str]:
    """Cada ejercicio trae pista no vacía, módulo, código en R y Python con su salida anunciada y una fila por
    apartado; no publica la cifra con la que su módulo ya lo contesta; y el código lee exactamente los archivos que
    la línea de datos declara, todos del extracto y escritos con la ruta entera. Solo el 8 no lee ninguno."""
    problemas = []
    mod = _modulos_de(doc)[11]
    trozos = mod.split('<div class="ejercicio-guiado">')[1:]
    if len(trozos) != 11:
        return [f"T5.2: {len(trozos)} ejercicios en el módulo 12 y son 11"]
    publicados = {EX[c]["ruta"] for c in ("sedes", "urbana", "dc", "regimenes")}
    vedadas = _ya_contestado()
    for k, t in enumerate(trozos, 1):
        t = t.split('<div class="tip-box">')[0]
        pista = re.search(rf'id="cap4-e{k}-pista" hidden>\s*<p[^>]*>(.*?)</p>', t, re.S)
        if not pista or len(re.sub(r"<[^>]+>|\s+", "", pista.group(1))) < 40:
            problemas.append(f"T5.2: el ejercicio {k} no tiene pista")
        if not re.search(r'class="ejercicio-modulo[^"]*">\(Módulos? [\d ,y]+\.\)<', t):
            problemas.append(f"T5.2: el ejercicio {k} no dice de qué módulo es")
        codigo = {}
        for leng in ("r", "python"):
            c = re.search(rf'<code class="language-{leng}">(.*?)</code></pre>', t, re.S)
            codigo[leng] = _html.unescape(c.group(1)) if c else ""
        anuncios = tuple(sum(l.lstrip().startswith("#>") for l in codigo[x].splitlines()) for x in ("r", "python"))
        if not all(anuncios) or anuncios != _ANUNCIOS_T52[k]:
            problemas.append(f"T5.2: el ejercicio {k} anuncia {anuncios} líneas de salida en R y Python y son "
                             f"{_ANUNCIOS_T52[k]}")
        enun = re.search(r'<p class="ejercicio-enunciado">(.*?)</p>', t, re.S)
        letras = set(re.findall(r"(?<![\w])\(([a-e])\) [¿A-ZÁ]", enun.group(1) if enun else ""))
        filas = set(re.findall(r'<th scope="row"[^>]*><span[^>]*>\(([a-e])\)', t))
        if not letras or letras - filas:
            problemas.append(f"T5.2: el ejercicio {k} pregunta apartados sin fila en la solución: "
                             f"{sorted(letras - filas) or 'ninguno declarado'}")
        sin_codigo = re.sub(r'<div class="code-tabs">.*', "", t, flags=re.S)
        for cifra in vedadas.get(k, []):
            if re.search(rf"(?<![\d.]){re.escape(cifra)}(?!\d)", sin_codigo):
                problemas.append(f"T5.2: el ejercicio {k} publica {cifra}, con la que su módulo ya lo contesta")
        if k == 2:
            lectura = re.search(r'<p class="ejercicio-lectura">(.*?)</p>', t, re.S)
            lectura = lectura.group(1) if lectura else ""
            if "cambie de un lugar a otro" not in lectura or "se agrupen" not in lectura or "Lo que falta" in lectura:
                problemas.append("T5.2: la lectura del ejercicio 2 no nombra las dos explicaciones del rechazo")
        if k == 11:
            if "lo, hi = orden[24], orden[-25]" not in codigo["python"]:
                problemas.append("T5.2: la banda de Python del ejercicio 11 no es la del rango 25 de 999")
            if not re.search(r"plot\(L, \. - r ~ r,", codigo["r"]):
                problemas.append("T5.2: la figura de R del ejercicio 11 no dibuja L(r) − r")
        lee = set()
        for leng, c in codigo.items():
            lee |= set(_LEE.findall(c))
            if _RUTA_POR_TROZOS.search(c):
                problemas.append(f"T5.2: el código de {leng} del ejercicio {k} arma rutas por trozos")
        if lee - publicados:
            problemas.append(f"T5.2: el ejercicio {k} lee {sorted(lee - publicados)}, que no está en el extracto")
        datos = re.search(r'class="text-sm ejercicio-datos".*?</p>', t, re.S)
        nombra = set(re.findall(r'href="\.\./(entrega/datos/[^"]+)"', datos.group(0) if datos else ""))
        if lee != nombra:
            problemas.append(f"T5.2: el ejercicio {k} lee {sorted(lee)} y declara {sorted(nombra)}")
        if (not lee) != (k == 8):
            problemas.append(f"T5.2: solo el ejercicio 8 puede no leer archivos, y el {k} "
                             + ("no lee ninguno" if not lee else "lee datos"))
    return problemas


def main() -> int:
    doc = PLANTILLA.read_text(encoding="utf-8")
    print(f"\n=== ensambla_cap4.py ===\nplantilla: {len(doc)/1024:.0f} KB\n")

    doc = sustituye(doc, "<title>Plantilla de capítulo — Estadística Espacial</title>",
                    "<title>Capítulo 4 · Patrones puntuales — "
                    "Estadística Espacial</title>", "título")
    doc = sustituye(doc, "PLANTILLA BASE •\n              5 MÓDULOS DE DEMOSTRACIÓN • UNBOSQUE 2026-II",
                    "CAPÍTULO 4 • PATRONES PUNTUALES: CSR Y FUNCIONES DE RESUMEN •\n"
                    f"              SEMANAS {D['meta']['semanas']} • UNBOSQUE 2026-II",
                    "subtítulo de la cabecera")
    doc = sustituye(doc, "Estadística Espacial (20929) • Plantilla de\n          capítulo • UnBosque 2026-II",
                    "Estadística Espacial (20929) • Capítulo 4 de 10 •\n"
                    f"          Semanas {D['meta']['semanas']} • UnBosque 2026-II", "pie")

    doc = reemplaza_region(doc, "    const courseData = {", "\n    };\n", COURSE_DATA,
                           "courseData + DATOS_CAP4", max_lineas=20)

    doc = reemplaza_region(
        doc,
        "  <!-- ============================================================ -->\n"
        "  <!-- MÓDULO 1 · Cajas y tipografía",
        "\n  <script>", MODULOS.lstrip("\n") + "\n  <script>",
        "los trece módulos", max_lineas=700)

    vieja = [l for l in doc.splitlines() if l.startswith("    GEOMAPAS['demo-mapa'] =")]
    if len(vieja) != 1:
        sys.exit(f"PARADO: {len(vieja)} registros de GEOMAPAS['demo-mapa'], se esperaba 1")
    doc = sustituye(doc, vieja[0], GEOMAPAS_JS.rstrip("\n"), "los siete .geomapa")

    # El glosario de notación es del capítulo 1; aquí se retira sin sustituto.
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
                           QUIZ_JS, "AUTOEVALUACIONES", max_lineas=90)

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
    doc = baraja_repartida(doc, "cap4", semilla_conocida=SEMILLA_CONOCIDA, donde="ensambla_cap4.py",
                           reparte=_buen_reparto)

    doc = aplica_boton(doc, PUBLICADO, RAIZ, "franja")
    doc = completa_entorno(doc)
    # Capa de fuentes (R4 · T4.1): el texto de las <cite class="cita"> y las listas de fuentes de cada módulo los
    # escribe genera_referencias.py desde la instantánea de Zotero; audita_citas.py (F02) vigila que no se desfasen.
    doc = genera_referencias.genera(doc, *genera_referencias.carga_biblioteca())
    DESTINO.write_text(doc, encoding="utf-8")

    # --- El recuento, contado y no recordado --------------------------
    marcado = doc[:doc.rindex("\n  <script>")]
    mods = doc.count('<template id="module-')
    sims = marcado.count('data-simulador="')
    mapas = marcado.count('data-geomapa="cap4-')
    bl_r = doc.count('class="language-r"')
    bl_py = doc.count('class="language-python"')
    cifras = doc.count("#&gt;")
    lienzos = marcado.count("<canvas")
    con_alt = sum(1 for c in marcado.split("<canvas")[1:] if "aria-label" in c.split(">")[0])
    ejercicios = marcado.count('class="ejercicio-guiado"')
    quices = marcado.count('data-quiz="')
    kb = DESTINO.stat().st_size / 1024

    print(f"{DESTINO.relative_to(RAIZ) if DESTINO == PUBLICADO else DESTINO}  {kb:.0f} KB")
    print(f"  {mods} módulos · {sims} simuladores · {mapas} mapas · "
          f"{bl_r} bloques de R y {bl_py} de Python · {cifras} cifras anunciadas")
    print(f"  {lienzos} lienzos, {con_alt} con aria-label · "
          f"{ejercicios} ejercicios guiados · {quices} autoevaluaciones")

    simulacros = marcado.count('data-simulacro="')
    preguntas_sim = len(SIM["preguntas"])
    print(f"  {simulacros} simulacro con {preguntas_sim} preguntas (variante {SIM['variante']}, sin clave)")

    problemas = guardas_de_r3(doc) + guardas_del_quiz(doc) + guardas_de_t52(doc)
    if mods != 13:
        problemas.append(f"módulos: {mods} (se esperan 13)")
    if simulacros != 1:
        problemas.append(f"simulacros: {simulacros} (se espera 1, el del módulo 13)")
    # lo que se publica no puede llevar la clave: ni la marca, ni la retroalimentación
    reg = doc[doc.index("SIMULACROS['cap4-simulacro']"):]
    reg = reg[:reg.index("\n    };\n")]
    for pista in ("correcta", "retro", "Correcto"):
        if pista in reg:
            problemas.append(f"el simulacro publica «{pista}»")
    if ejercicios != 11:
        problemas.append(f"ejercicios: {ejercicios} (se esperan 11)")
    if quices != 3:
        problemas.append(f"autoevaluaciones: {quices} (se esperan 3: trampas, curvas y quiz)")
    if bl_r != bl_py:
        problemas.append(f"R y Python descuadrados: {bl_r} y {bl_py}")
    if lienzos != con_alt:
        problemas.append(f"lienzos sin aria-label: {lienzos - con_alt}")
    # NI EL TÍTULO COMO ETIQUETA, NI UNA LECTURA QUE NO LO DESCRIBA (M9). Tener
    # `aria-label` no basta: hasta el 2026-10-27 los once lo tenían, y era el
    # título (y los seis recuadros de `cap4-seis`, «título: etiqueta»). Se mira
    # el marcado tal como lo escriben `sim()` y `sim_paneles()` —todos los
    # lienzos entre el título y la lectura—, y se exige que lo cubra entero:
    # un simulador con lectura que la expresión no reconozca también para,
    # porque sería uno que esta guarda no está mirando.
    _sims = [(m, re.findall(r'<canvas([^>]*)></canvas>', m.group(3))) for m in re.finditer(
        r'data-simulador="([^"]+)">\s*<h4>((?:(?!</h4>).)*)</h4>((?:(?!data-simulador=).)*?)'
        r'<div class="simulador-lectura"([^>]*)>', marcado, re.S)]
    _sims = [(m, lienzos_sim) for m, lienzos_sim in _sims if lienzos_sim]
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
    for m, lienzos_sim in _sims:
        ident, caja = m.group(1), m.group(4)
        titulo = _html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        for lienzo in lienzos_sim:
            etq = re.search(r'aria-label="([^"]*)"', lienzo)
            etq = _html.unescape(etq.group(1)).strip() if etq else ""
            if titulo in etq or len(etq) < 80:
                problemas.append(f"{ident}: el aria-label no describe el gráfico («{etq[:50]}»)")
            if f'aria-describedby="lectura-{ident}"' not in lienzo:
                problemas.append(f"{ident}: la lectura no es la descripción del lienzo")
        if f'id="lectura-{ident}"' not in caja or 'aria-live="polite"' not in caja:
            problemas.append(f"{ident}: la lectura no es la descripción del lienzo")
    # LA CLAVE DE LA RETROALIMENTACIÓN, COMPROBADA Y NO SUPUESTA (A.23.2).
    # Este capítulo escribió `respuesta` y `explicacion` donde el motor lee
    # `retro`, `retroAcierto` y `retroFallo`, y sus explicaciones por opción NO
    # SE DIBUJARON NUNCA: quien acertaba veía «Correcto.» y nada más, y quien
    # fallaba una numérica veía «La respuesta es N. undefined», porque la
    # guarda de `cerrar()` no puede salvar una plantilla que ya interpoló el
    # valor ausente. Se saldó el 2026-09-03; esto es para que no vuelva.
    opciones_quiz = doc.count("{ texto:")
    retros = doc.count("retro: '")
    if "respuesta: '" in doc or "explicacion: '" in doc:
        problemas.append("hay opciones con la clave `respuesta`/`explicacion`: "
                         "el motor lee `retro`, `retroAcierto` y `retroFallo`, "
                         "y lo que no lee no se dibuja")
    if retros != opciones_quiz:
        problemas.append(f"opciones de quiz sin `retro`: {opciones_quiz - retros} "
                         f"de {opciones_quiz}")
    for q in re.finditer(r"tipo: 'numerica'", doc):
        bloque = doc[q.start():q.start() + 1600]
        corte = bloque.find("tipo: '", 12)
        bloque = bloque[:corte] if corte > 0 else bloque
        if "retroAcierto:" not in bloque or "retroFallo:" not in bloque:
            problemas.append("una numérica sin `retroAcierto` o sin `retroFallo`: "
                             "quien falle verá «undefined» detrás de la respuesta")
    # «DESCRIBIR EL MAPA» (2026-11-02). Cada mapa que el documento usa trae
    # su descripción, y lo que esas frases afirman de la forma se comprueba
    # contra el dato.
    problemas += revisa_textos(marcado, GEOMAPAS_JS, DESCRIPCIONES)
    problemas += guardas_de_las_descripciones()
    if problemas:
        print("\n  PROBLEMAS:")
        for p in problemas:
            print(f"   - {p}")
        return 1
    print("\n  Capítulo 4 ensamblado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
