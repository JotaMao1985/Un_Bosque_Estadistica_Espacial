#!/usr/bin/env python3
"""
ensambla_cap3.py — construye el capítulo 3 del material (T2.5)

Material de Estadística Espacial 2026-II (20929).
«Cartografía estadística y el MAUP» · semana 4

MISMO REPARTO QUE LOS CAPÍTULOS 1 Y 2 (Checkpoint 1: el capítulo 1 es el
molde):

  · La **prosa** vive en f-strings y se interpola aquí desde el JSON. Es
    lo que audita `audita_texto_cap3.py`.
  · El **JavaScript** NO se interpola: recibe el JSON entero como
    `DATOS_CAP3` y saca de ahí sus cifras con `n5()`. Así una pregunta
    del quiz no puede quedarse con un número viejo.
  · Los **mapas** se registran con su JSON LITERAL, no con una función:
    `audita_texto_base.geomapas()` solo puede comprobar los cortes, el n
    y el peso de un mapa cuya fuente sea un objeto.

VUELTA AL MOLDE, y por eso NO hay desviaciones que declarar: el capítulo
2 subió a 12 preguntas y 5 ejercicios porque cubría dos semanas. El 3
cubre **una sola** (la semana 4), así que volvió a 4 ejercicios, que es lo
que el §6 del plan fija; la R5 (T5.2) los subió a 10, como en el capítulo 2. El quiz sí se apartó en la R5 (T5.1): tres
autoevaluaciones (trampas en el módulo 5, unidades en el 10 y final en el 12).

LO QUE SÍ ESTRENA, y va declarado:
  · Un mapa con **cuatro capas sobre una sola geometría** —los 1 122
    municipios—, porque pagar esa geometría cuatro veces se lleva el
    presupuesto entero del capítulo. Ver A.14.
  · El **conmutador de daltonismo del motor**, que alcanza a los mapas de
    todos los mapas de la página y no solo a los de este módulo.

Y LA REGLA DEL RITMO (§9.1 del plan), que aquí rige entera: ningún módulo
abre pidiendo trabajo · todo componente interactivo va con dos párrafos,
el que lo motiva y **el que lo cierra** · el encabezado del módulo es un
contrato.

Uso:  python3 precalculo/ensambla_cap3.py
      (desde la carpeta `Estadistica espacial/`)
"""
from __future__ import annotations

import html as _html
import json
import os
import pathlib
import re
import sys
import subprocess
from baraja_opciones import _bloques, _fin, baraja_repartida, posiciones_cargadas

RAIZ = pathlib.Path(__file__).resolve().parent.parent
from pon_boton_indice import aplica as aplica_boton
import genera_referencias  # noqa: E402  (R4: las citas y las listas, generadas)
import mide_duraciones_cap1  # noqa: E402
PLANTILLA = RAIZ / "plantilla" / "plantilla-capitulo.html"
SALIDAS = RAIZ / "precalculo" / "salidas"
PUBLICADO = RAIZ / "Htmls_Espacial" / "capitulo-3-cartografia-maup.html"
# `CAP3_DESTINO` manda la salida a otra parte, como en los capítulos 1, 2 y
# 5: el ensamblador escribe el HTML ANTES de correr sus guardas, y
# `prueba_ensambla_cap3.py` lo ejecuta con guardas rotas a propósito. El
# botón al índice se calcula siempre para la ruta publicada.
DESTINO = pathlib.Path(os.environ.get("CAP3_DESTINO") or PUBLICADO)

D = json.loads((SALIDAS / "cap3_datos.json").read_text(encoding="utf-8"))
M = json.loads((SALIDAS / "cap3_mapas.json").read_text(encoding="utf-8"))
S = json.loads((SALIDAS / "cap3_soluciones.json").read_text(encoding="utf-8"))

m1, m2, m3, m4 = D["m1"], D["m2"], D["m3"], D["m4"]
m5, m6, m7, m8 = D["m5"], D["m6"], D["m7"], D["m8"]
m9, m10, m11 = D["m9"], D["m10"], D["m11"]
GY = m9["gerrymandering"]


# ---------------------------------------------------------------------
# Ayudantes de formato. Los mismos que el capítulo 2, y por el mismo
# motivo: la regla de publicación de T0.5 son CINCO decimales para toda
# cifra de la que el texto argumente.
# ---------------------------------------------------------------------
def n(x, d=5):
    return f"{float(x):.{d}f}"


def ent(x):
    """Entero con espacio fino U+202F. NO usar dentro de KaTeX."""
    return f"{int(round(float(x))):,}".replace(",", " ")


def ent_mate(x):
    """El mismo entero para DENTRO de una fórmula: KaTeX no entiende U+202F."""
    return f"{int(round(float(x))):,}".replace(",", r"\,")


# Las cuentas que los títulos de las figuras decían como literales (R2 · C3-33): si el dato cambia, cambian ellas.
N_CONF = ent(m1["n_configuraciones"])
N_MUN = ent(M["municipios"]["n"])
N_DEP = ent(m7["n_departamentos"])
N_COND = ent(M["nc_esquemas"]["n"])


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

# R4 · T4.2 (2026-12-21), el molde del capítulo 2. La lista de fuentes de cada módulo que cita: la escribe
# `genera_referencias.genera()` entre los dos marcadores, con las obras de las <cite class="cita"> de ESE módulo, y
# cada cita enlaza a su entrada (`#ref-mN-clave`), porque solo el módulo abierto está en el DOM. Va en los módulos
# que citan y no en `CIERRE`: un módulo sin citas se quedaría con el título y la lista vacía.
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
# R3 · T3.3 (D5; lec:C3-05; par:C3-22): el extracto de datos
# =====================================================================
# Los bloques leían `datos/procesado/…` y `precalculo/salidas/…`, llamaban a
# `carga_municipios()`, hacían `source("precalculo/…")`, leían una caché `.rds` y el
# de Python del módulo 5 importaba el auditor. Nada de eso viaja a GitHub Pages: quien
# copiaba un bloque desde el sitio no lo podía ejecutar. Ahora cada bloque se ejecuta
# solo y lee `entrega/datos/`, que escribe `genera_datos_cap3.R` (lo llama genera_cap3.R)
# o que ya publicaron los capítulos 1 y 2. Los tamaños y los conteos que se publican
# junto a cada enlace vienen de `D["extracto"]`. Cada módulo que lee datos lleva UNA
# nota, delante de su primer bloque, con los enlaces y la frase de la ruta, como los
# capítulos 1 y 2. `guardas_de_t33()` lo comprueba.
EX = D["extracto"]
CARPETA_DATOS = EX["carpeta"]
# La licencia del paquete del que sale Carolina del Norte la declara el capítulo 1 (`ecosistema.licencias_datos`,
# que le pregunta al paquete su campo License); aquí se lee de ese JSON y no se vuelve a escribir.
_C1 = json.loads((SALIDAS / "cap1_datos.json").read_text(encoding="utf-8"))
_LIC_NC = next((l for l in _C1["ecosistema"]["licencias_datos"] if l["archivo"] == "cap1_nc.gpkg"), None)
if _LIC_NC is None:
    sys.exit("PARADO: el JSON del capítulo 1 ya no declara la licencia del paquete de cap1_nc.gpkg")
_PROC = D["fuente"]["procedencia"]   # lo que `datos/procesado/procedencia.json` dice de cada fuente (R lo copia)
# La atribución, con la frase que los capítulos 1 y 2 ya usan para estos datos y las
# licencias de `datos/procesado/procedencia.json` y `precalculo/FUENTES.md`.
# R3 · V-05 (iv): NINGUNA LICENCIA SE ESCRIBE AQUÍ. Salen de `fuente.procedencia` (procedencia.json, FUENTES.md, el
# JSON del capítulo 1), y `guarda_licencias()` comprueba que el documento no nombra otra.
if _PROC["men"]["licencia"] != _PROC["saber11"]["licencia"]:
    sys.exit("PARADO: la nota dice que los archivos cap3_* derivan de datos del MEN y del ICFES bajo UNA licencia, y "
             "`fuente.procedencia` ya trae dos distintas")
ATRIB_DANE = ("del <strong>DANE</strong> (Marco Geoestadístico Nacional) por vía de "
              f"geoBoundaries ({_PROC['adm2']['licencia']})")
ATRIB_MEN = (f"la deserción es del <strong>Ministerio de Educación Nacional</strong> ({_PROC['men']['licencia']})")
ATRIB_ICFES = f"los resultados de Saber 11 son del <strong>ICFES</strong> ({_PROC['saber11']['licencia']})"
FRASE_TERCEROS = "Son datos de terceros que se redistribuyen <strong>con atribución</strong>:"
# Los cinco archivos `cap3_*` derivan de datos del MEN y del ICFES, que llevan la misma licencia, y se publican con ella.
LICENCIA_EXTRACTO = f"se publican bajo la licencia <strong>{_PROC['saber11']['licencia']}</strong>"

# R3 · V-02 (verificación): el código del municipio empieza por 0 en Antioquia (05) y Atlántico (08). Leído como número,
# 05001 es 5001 y el cruce con los polígonos deja fuera esos municipios sin error ni aviso. Todo número de la frase sale
# de `extracto.codigo_texto`, que mide R con el `read.csv` a secas y el `merge` de un lector sin cuidado.
_CT = EX["codigo_texto"]
if not (_CT["n_con_puntaje"] - _CT["n_cruzan_leido_como_numero"] == _CT["n_pierde"] > 0
        and _CT["n_pierde_edu_madre"] == _CT["n_pierde"]
        and _CT["ejemplo"]["texto"].startswith("0") and _CT["ejemplo"]["numero"] == int(_CT["ejemplo"]["texto"])
        and len(_CT["departamentos_con_cero"]) == _CT["n_departamentos_con_cero"] == 2):
    sys.exit("PARADO: la advertencia del cero inicial del DIVIPOLA dice que leerlo como número deja fuera, sin aviso, "
             "a los municipios de dos departamentos, y `extracto.codigo_texto` ya no lo sostiene")
_DEPS_CERO = enumera(_CT["departamentos_con_cero"])
AVISO_CODIGO = (
    f"El código del municipio es un <strong>texto de cinco dígitos</strong>: el de {_CT['ejemplo']['municipio']} es "
    f"<code>{_CT['ejemplo']['texto']}</code> y no <code>{_CT['ejemplo']['numero']}</code>. Por eso los bloques lo leen "
    "como texto (<code>colClasses</code> en R, <code>dtype</code> en Python): leído como número pierde el cero de la "
    "izquierda, no casa con el código de los polígonos y el cruce deja fuera, <strong>sin error ni aviso</strong>, "
    f"{ent(_CT['n_pierde'])} de los {ent(_CT['n_con_puntaje'])} municipios, los de {_DEPS_CERO}.")
AVISO_CODIGO_CORTO = (
    "El código del municipio se lee como texto (<code>colClasses</code> en R, <code>dtype</code> en Python): "
    f"leído como número pierde el cero inicial, y el cruce con los polígonos deja fuera sin aviso {ent(_CT['n_pierde'])} "
    f"municipios, los de {_DEPS_CERO}.")
AVISO_CODIGO_DEP = (
    f"El código del departamento (<code>cod_dep</code>) también se lee como texto: leído como número, {_DEPS_CERO} "
    "pierden el cero inicial y no casan con el código de sus municipios.")


_EN_LETRA = {1: "una", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve",
             10: "diez", 11: "once", 12: "doce"}
N_EJERCICIOS = len(S["ejercicios"])
# R5 · T5.1: de qué trata cada pregunta de las tres autoevaluaciones. Una fila por pregunta, en el orden de QUIZ_JS:
# el módulo al que remite, el tema que aparece en lo que se pregunta (enunciado u opciones) y en la prosa de ese
# módulo, una frase del enunciado que la ancla al caso y un trozo de cada opción correcta, para que la clave no se
# pueda mover en silencio. Las entradillas y los contadores se escriben desde aquí.
TEMAS_QUIZ = {
    "cap3-trampas": [
        (1, "head/tails", "aguanta otro número de clases", ("no lo ha comprobado",)),
        (3, "cuantiles", "por mil nacimientos", ("La misma partición: el lado cerrado",)),
        (4, "clase más alta", "se corte como se corte", ("con otro esquema puede bajar",)),
        (5, "deuteranopía", "YlOrRd", ("YlOrRd: pierde más",)),
    ],
    "cap3-unidades": [
        (8, "correlación", "entre municipios", ("unidades distintas, y agregar puede",)),
        (9, "zonas", "se redibujan las fronteras", ("Varía bastante de un trazado",)),
        (10, "departamentos", "madres más educadas", ("sin haber medido la relación",)),
    ],
    "cap3-quiz": [
        (1, "clase", "sin que su dato cambie", ("El esquema de clasificación", "El número de clases", "El paquete que clasifica")),
        (2, "error de muestreo", "muy pocos estudiantes", ("Medir el error de muestreo",)),
        (3, "fisher-jenks", "se parezcan lo más posible", ("Fisher-Jenks, que busca",)),
        (4, "cuantiles", "en tres mapas", ("El mapa B es el de cuantiles y el C",)),
        (5, "secuencial", "fotocopiado", ("en gris sus dos lados se confunden",)),
        (6, "tmap", "tutorial antiguo", ("Dibuja las clases por cuantiles",)),
        (7, "cartograma", "correlación entre área y valor", ("Cuánto se desvía cada unidad",)),
        (7, "hexbin", "alternativas al coropleto", ("otra semilla mueve los puntos", "El hexbin reparte el valor por área")),
        (8, "error de la media", "experimento de escala", ("El error de la media, y no",)),
        (9, "percentil", "cae en el percentil", ("del muestreador usado",)),
        (10, "municipios", "estrato medio", ("la cifra habla de municipios",)),
        (11, "polígono", "sin polígono", ("el mapa los salta",)),
    ],
}
# En qué módulo cierra cada autoevaluación.
MODULO_QUIZ = {"cap3-trampas": 5, "cap3-unidades": 10, "cap3-quiz": 12}


def _tramos(modulos) -> str:
    """«1, 3 a 5 y 8»: los módulos, en tramos seguidos."""
    ms, tramos = sorted(set(modulos)), []
    for m in ms:
        if tramos and m == tramos[-1][1] + 1:
            tramos[-1][1] = m
        else:
            tramos.append([m, m])
    piezas = [f"{a}" if a == b else f"{a} y {b}" if b == a + 1 else f"{a} a {b}" for a, b in tramos]
    return piezas[0] if len(piezas) == 1 else ", ".join(piezas[:-1]) + " y " + piezas[-1]


def _cubre(clave: str) -> list[int]:
    return [fila[0] for fila in TEMAS_QUIZ[clave]]


_N_Q = {k: len(v) for k, v in TEMAS_QUIZ.items()}
N_PREG = sum(_N_Q.values())
N_FINAL = _N_Q["cap3-quiz"]


def tam_archivo(f):
    """El tamaño de un archivo del extracto, en bytes, KB o MB, tal como lo midió R."""
    if f["bytes"] < 1024:
        return f"{f['bytes']}&nbsp;bytes"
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
    entonces el lienzo llevaba el título como `aria-label`: «La matriz de
    discordancia», sin ejes, sin series y sin datos. Ahora dice qué se dibuja
    —los ejes, las series con su color, qué cambian los botones—, y la
    lectura, que es donde están las cifras, es su descripción
    (`aria-describedby`) y se anuncia cuando cambia (`aria-live`). El
    ensamblado para si un lienzo vuelve a repetir su título.

    `.grafico-wrapper` CON ALTURA EXPLÍCITA es el contrato de la
    plantilla: inventarse una clase deja el canvas a cero de alto,
    Chart.js crea el gráfico sin quejarse y el simulador sale en blanco
    con la consola limpia (defecto nº 5 de A.13).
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


def tablero_gerry(ident, titulo, pie):
    """El tablero del gerrymandering: dos `<table>` que rellena el simulador, sin lienzo.

    La rejilla es una tabla de verdad (letra del partido y distrito en cada casilla, también para
    un lector de pantalla) y la segunda tabla trae la cuenta de cada distrito: lo que un gráfico de
    barras decía, y lo que la rejilla sola obligaría a contar con el dedo.

    Las dos tablas van YA envueltas en un `.tabla-scroll` a propósito: el script de la plantilla
    envuelve toda tabla que no lo esté, y lo hace con `tabindex="0"` y `role="region"` para poder
    desplazarla con el teclado. Una tabla de ancho fijo en `rem` no desborda nunca, y esa parada de
    Tab no llevaría a nada. La de distritos se dejaba al script, y la auditoría del 2026-10-02 midió
    que tampoco desborda a ningún ancho (210 de 210 px a 340, 414 y 600; 240 de 240 de 768 en adelante).
    """
    return f"""      <div class="simulador" data-simulador="{ident}">
        <h4><i class="fas fa-table-cells" aria-hidden="true"></i> {titulo}</h4>
        <p class="simulador-intro">{pie}</p>
        <div class="simulador-controles"></div>
        <div class="gerry">
          <div class="tabla-scroll">
            <table class="gerry-tablero">
              <caption class="sr-only">Rejilla de casillas: partido (A o B) y distrito de cada una</caption>
              <tbody></tbody>
            </table>
          </div>
          <div class="tabla-scroll">
            <table class="gerry-distritos">
              <caption>Casillas de cada partido en cada distrito</caption>
              <thead><tr><th scope="col">Distrito</th><th scope="col">A</th><th scope="col">B</th><th scope="col">Gana</th></tr></thead>
              <tbody></tbody>
            </table>
          </div>
        </div>
        <div class="simulador-lectura" aria-live="polite"></div>
      </div>
"""


CSS_GERRY = """
    /* --- El tablero del gerrymandering (módulo 9 del capítulo 3) ---
       La plantilla pinta TODA `table`: ancho 100 %, rayas, resaltado al pasar el ratón, relleno de 1 rem,
       cabeceras verdes y, en el teléfono, `display: block` con desplazamiento. El tablero lo neutraliza regla
       a regla, y por eso cada selector cuelga de `.gerry` (pesa más que los de la plantilla sin recurrir a
       `!important`). Va aquí y no en la plantilla porque es de este capítulo: ningún otro lo usa. */
    .gerry {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-start;
      justify-content: center;
      gap: 1rem 1.75rem;
      margin: 0.75rem 0 0.5rem;
    }

    /* La plantilla envuelve cada tabla en un `.tabla-scroll` (a propósito: también las de dentro de un
       simulador) y ese envoltorio es `container-type: inline-size`, así que su ancho no depende del
       contenido: sin un ancho explícito el tablero se ensancha hasta el 100 % y las casillas dejan de ser
       cuadradas. 13.75rem son las cinco casillas; 15rem, la tabla de distritos; juntas caben en una fila
       en el cuerpo del módulo (498 px) y en el teléfono se apilan. */
    .gerry .tabla-scroll {
      flex: 0 0 auto;
      width: 15rem;
      max-width: 100%;
      margin: 0;
    }

    .gerry .tabla-scroll:has(.gerry-tablero) {
      width: 13.75rem;
    }

    .gerry .tabla-scroll .gerry-tablero,
    .gerry .tabla-scroll .gerry-distritos {
      display: table;
      width: 100%;
      min-width: 0;
      margin: 0;
    }

    .gerry .gerry-tablero {
      border-collapse: separate;
      border-spacing: 0;
      border-radius: 0;
      overflow: visible;
      box-shadow: none;
    }

    .gerry .gerry-tablero tr,
    .gerry .gerry-tablero tr:nth-child(n),
    .gerry .gerry-tablero tr:hover {
      background: none;
    }

    /* Los cuatro bordes gruesos van como `box-shadow` interior y no como `border`: con cuatro sombras siempre
       (las que no tocan, de 0 px) el navegador las interpola al cambiar de trazado, y cada borde crece o se
       apaga en su sitio en vez de saltar. Con `prefers-reduced-motion` la plantilla ya recorta toda
       transición. Los colores forzados y la impresión quitan las sombras: ahí van bordes de verdad (abajo). */
    .gerry .gerry-tablero td {
      --t: 0px;
      --r: 0px;
      --b: 0px;
      --l: 0px;
      position: relative;
      width: 2.75rem;
      height: 2.75rem;
      padding: 0;
      text-align: center;
      vertical-align: middle;
      font-size: 1.1rem;
      font-weight: 700;
      line-height: 1;
      border: 1px solid #ffffff;
      box-shadow:
        inset 0 var(--t) 0 0 #1f2937,
        inset calc(var(--r) * -1) 0 0 0 #1f2937,
        inset 0 calc(var(--b) * -1) 0 0 #1f2937,
        inset var(--l) 0 0 0 #1f2937;
      transition: box-shadow 0.35s ease;
    }

    /* `!important`: en el teléfono la plantilla pega la primera columna de toda tabla ancha y le da fondo blanco, y aquí la
       primera columna no es de rótulos sino de casillas: las cinco de la izquierda perdían el color del partido. */
    .gerry .gerry-tablero td.gerry-a,
    .gerry .gerry-distritos td.gerry-gana-a {
      background: #ffe3d1 !important;
      color: #8a3300;
    }

    /* B más oscuro que A, y no solo de otro tono: con #d4e9f7 los dos fondos quedaban a 0.8 de L* y en gris
       (acromatopsia, o la fotocopia en blanco y negro) eran el mismo. #a8d1ee los separa 10.2 y la letra,
       #003a5e, sigue a 7.4 : 1. */
    .gerry .gerry-tablero td.gerry-b,
    .gerry .gerry-distritos td.gerry-gana-b {
      background: #a8d1ee !important;
      color: #003a5e;
    }

    .gerry .gerry-num {
      position: absolute;
      top: 0.25rem;
      left: 0.3rem;
      font-size: 0.75rem;
      font-weight: 600;
    }

    .gerry .gerry-distritos caption {
      caption-side: top;
      padding-bottom: 0.35rem;
      font-size: 0.9rem;
      font-weight: 600;
      color: #374151;
      text-align: left;
    }

    .gerry .gerry-distritos th,
    .gerry .gerry-distritos td {
      padding: 0.4rem 0.8rem;
      text-align: center;
    }

    .gerry .gerry-distritos tbody th {
      background: none;
      color: #374151;
      border-bottom: 1px solid #f3f4f6;
    }

    .gerry .gerry-distritos td.gerry-gana-a,
    .gerry .gerry-distritos td.gerry-gana-b {
      font-weight: 700;
    }

    /* Con colores forzados (el alto contraste de Windows) el navegador quita sombras y fondos: se iban los
       bordes de distrito, y el botón del trazado puesto solo se distinguía de los otros por un borde de 1 px
       casi del mismo negro. Un `border` sí sobrevive, así que los distritos pasan a bordes de verdad (3 px a
       cada lado de una frontera, 1 px dentro), y el botón puesto toma los colores de selección del sistema.
       Va acotado a este simulador: el `.sim-btn.active` de la plantilla tiene el mismo defecto en todos. */
    @media (forced-colors: active) {
      .gerry .gerry-tablero td {
        border-style: solid;
        border-color: CanvasText;
        border-width: calc(1px + var(--t)) calc(1px + var(--r)) calc(1px + var(--b)) calc(1px + var(--l));
      }

      [data-simulador="cap3-gerry"] .sim-btn.active {
        forced-color-adjust: none;
        background: Highlight;
        border-color: Highlight;
        color: HighlightText;
      }
    }

    /* Al imprimir, el tablero no se parte entre dos páginas; los fondos de A y de B salen (son el dato, no
       adorno), los distritos van con bordes de verdad como arriba, y el botón puesto, que era blanco sobre un
       degradado que no se imprime, se marca con su borde. */
    @media print {
      [data-simulador="cap3-gerry"] {
        break-inside: avoid;
      }

      .gerry .gerry-tablero td,
      .gerry .gerry-distritos td.gerry-gana-a,
      .gerry .gerry-distritos td.gerry-gana-b {
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
      }

      .gerry .gerry-tablero td {
        box-shadow: none;
        border-style: solid;
        border-color: #000000;
        border-width: calc(1px + var(--t)) calc(1px + var(--r)) calc(1px + var(--b)) calc(1px + var(--l));
      }

      [data-simulador="cap3-gerry"] .sim-btn {
        background: none;
        border: 1px solid #9ca3af;
        color: #000000;
      }

      [data-simulador="cap3-gerry"] .sim-btn.active {
        border: 2px solid #000000;
        font-weight: 800;
      }
    }
"""


def fila(*celdas):
    cab, resto = celdas[0], celdas[1:]
    return ('            <tr><th scope="row">' + str(cab) + '</th>'
            + ''.join('<td>' + str(c) + '</td>' for c in resto) + '</tr>\n')


# En el teléfono la caja mide 303 px. Una primera columna de etiquetas largas la
# llena ella sola (la de «Cuenta y familia» medía 246, la del módulo 4, 327) y la
# tabla se abre sin una sola cifra a la vista. La etiqueta se parte en renglones al
# llegar al 42 % de la caja, y la columna se queda fija al desplazar. La receta de
# `position` y `overflow` es la de la tabla de paletas del módulo 5.
TABLA_ROTULOS = '<table style="position:relative; overflow:visible;">'


def cab_rotulo(texto):
    return f'<th scope="col" style="position:sticky; left:0; z-index:2;">{texto}</th>'


def fila_rotulo(rotulo, *resto):
    return fila(f'<span style="display:block; max-width:42cqw;">{rotulo}</span>', *resto).replace(
        '<th scope="row">', '<th scope="row" style="position:sticky; left:0; z-index:1;">', 1)


def celda_ancha(texto, ancho="62cqw"):
    """R3 · V-18: una celda de frase larga que PARTE el renglón en el teléfono. La tabla ancha es `max-content` (la
    plantilla no deja que una celda salte de línea), así que una oración de 90 caracteres hacía de la tabla de la tesis
    una de 1 379 px a 375 px. El tope es el de `fila_rotulo()` (un bloque con `max-width` en unidades de la caja de
    la tabla, `cqw`), con el ancho de una celda de datos; no se toca la plantilla."""
    return f'<span style="display:block; max-width:{ancho};">{texto}</span>'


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


def mapa_html(ident, titulo, controles=False):
    """El div de un `.geomapa`, y sus controles FUERA de él.

    `iniciarGeomapas()` REESCRIBE el `innerHTML` del div del mapa para
    montar su marco, su lienzo, su leyenda y su tabla de respaldo. Un
    `<div class="geomapa-controles">` puesto dentro desaparece en ese
    momento: el capítulo se ve perfecto, la consola está limpia y los
    botones no existen. Por eso el banco de pruebas los pone como
    HERMANO del mapa, y aquí se hace igual.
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


# =====================================================================
# MÓDULO 1 · Del dato al mapa
# =====================================================================
# k ES LO QUE SE PIDE, NO LO QUE SALE (2026-10-27). Hasta entonces el módulo decía que 7 configuraciones
# «dejan alguna clase sin un solo municipio»: eran las siete de Head/tails, que no tienen ninguna vacía
# —salen con 2 clases pida uno las que pida— y que `geo_cortes` rellenaba con ceros hasta k. Lo que pasa
# de verdad es que dos esquemas no respetan k. La frase se arma con lo que cada uno da (`salen`).
_kno = m1["k_no_respetado"]
def _salen(e):
    s_ = e["salen"]
    return (f"{e['etiqueta']} da con este dato {ent(s_[0])}, pida uno las que pida" if len(s_) == 1
            else f"{e['etiqueta']} da {enumera((ent(x) for x in s_), 'o')} clases según la k que se pida")
if len(_kno) != 2:
    sys.exit(f"PARADO: la prosa del módulo 1 habla de «esos dos esquemas» que no respetan k, y son {len(_kno)}")
_K_NO = ", y ".join(_salen(e) for e in _kno)
# R4 · fase 3: la prosa separa las dos razones, y de Desviación estándar da las dos cantidades de clases que salen.
_SD_SALEN = next(e["salen"] for e in _kno if e["esquema"] == "sd")
if len(_SD_SALEN) != 2:
    sys.exit("PARADO: la prosa del módulo 1 dice que Desviación estándar da dos cantidades de clases según la k, "
             f"y da {len(_SD_SALEN)}")
# De dónde salen las repeticiones (D2): de los dos esquemas que no respetan k, y solo de ellos.
_dist = {d["esquema"]: d["n_distintos"] for d in m1["distintos_por_esquema"]}
_NO_K = [e["esquema"] for e in _kno]
if (m1["n_distintos_respetan_k"] != m1["n_config_respetan_k"]
        or sum(_dist.values()) != m1["n_mapas_distintos"] or set(_NO_K) != {"sd", "headtails"}):
    sys.exit("PARADO: el módulo 1 dice que las particiones repetidas salen solo de Desviación estándar y Head/tails")
_N_KS = m1["ks"][1] - m1["ks"][0] + 1
# El ejemplo que se propone mover en el simulador: el que más clases pone de más.
_ej = max(((e, k, c) for e in _kno for k, c in zip(e["ks"], e["n_clases"])), key=lambda t: t[2] - t[1])
if m1["n_con_clase_vacia"]:
    sys.exit("PARADO: la prosa del módulo 1 dice que ninguna configuración deja una clase vacía, y alguna la deja")
# Lo que oye quien no ve el gráfico (M9): qué dibuja, con qué ejes y qué da la
# lectura. Las cifras salen del JSON, como las de la prosa.
# Los cinco esquemas de R; la sexta vista de la capa, la de Python, es del mapa del módulo 6.
_vistas_des = [v for v in next(c for c in M["municipios"]["capas"] if c["id"] == "desercion")["vistas"]
               if v["estilo"] != "quantile_python"]
# El simulador parte de Cuantiles con k = 5, el mismo esquema y la misma k que el mapa de abajo.
_K_INI = 5
_ini = next(r for r in m1["rejilla"] if r["esquema"] == "quantile" and r["k"] == _K_INI)
if max(_ini["tam"]) > 1.1 * min(_ini["tam"]):
    sys.exit("PARADO: la descripción de cap3-config dice que con Cuantiles las barras salen casi iguales, y no")
_ARIA_CONFIG = (
    "Gráfico de barras: cuántos municipios caen en cada clase del mapa de deserción escolar, con el eje "
    "desde cero, para la configuración elegida. Los botones eligen el esquema de clasificación "
    f"—{enumera((v['etiqueta'] for v in _vistas_des), 'o')}— y el deslizador, el número de clases que se "
    f"pide, k, de {m1['ks'][0]} a {m1['ks'][1]}. De partida, {_vistas_des[1]['etiqueta']} con k = {_K_INI}, "
    "con las barras casi iguales; con los demás esquemas se descompensan. El número de barras es el de "
    f"clases que SALEN, que no siempre es k: {_K_NO}. La lectura da el esquema, la k pedida y las clases "
    "que salen, cuántos municipios quedan en la clase más alta, y las "
    f"{ent(m1['n_configuraciones'])} configuraciones del capítulo frente a los "
    f"{ent(m1['n_mapas_distintos'])} mapas realmente distintos.")
MOD1 = cabecera(
    1, "Del dato al mapa", "From data to map",
    "Ver cuántas decisiones hay dentro de un coropleto, y cuántos mapas distintos admite un mismo dato."
) + f"""      <p>El <a href="capitulo-2-crs-georreferenciacion.html">capítulo 2</a> cerró con el dato en su sitio y
        bien medido: cada capa lleva su sistema de referencia declarado, y el curso trabaja desde ahí en
        <strong>EPSG:9377</strong>, el sistema en que se miden las áreas y las distancias de este capítulo. Toca
        <em>dibujarlo</em>, y dibujar un dato tiene su propia trampa. El
        <a href="capitulo-1-datos-espaciales.html">capítulo 1</a> la dejó anunciada: los cortes de clase de sus
        mapas de Carolina del Norte y de la deserción los calcula <code>classInt</code> y son una decisión, y
        este capítulo empieza por cuántos mapas distintos admite un mismo dato según cómo se corte.</p>

      <p>Un coropleto parece una fotografía del dato: se toma una variable, se pinta cada
        unidad del color que le toca y ya está. No es eso. Entre el dato y el mapa hay una
        cadena de decisiones —qué variable, normalizada o no, en cuántas clases, con qué
        regla de corte, con qué colores, sobre qué unidades territoriales— y ninguna de
        ellas es neutra. Este capítulo entero trata de esa cadena.</p>

      <p>Primero, el tamaño del problema. La variable es la <strong>deserción escolar</strong> de
        {_PROC['men']['anio']} que el Ministerio de Educación Nacional reporta por municipio, como un porcentaje.
        <span data-afirma="c3-m1-01">La ficha del archivo la define como la tasa de deserción intra-anual del
        sector oficial: la proporción de alumnos matriculados que abandonan sus estudios durante el año lectivo
        <cite class="cita" data-ref="datosgov-nudc7mev"></cite></span>. <span data-afirma="c3-m1-02">Dice también que
        los indicadores vienen «sin atípicos», y no dice con qué criterio se descartaron
        <cite class="cita" data-ref="datosgov-nudc7mev"></cite></span>: el capítulo usa el archivo tal como llega. La
        reportan {firma(ent(m1['n_con_dato']))} de los {N_MUN} municipios y áreas del mapa
        —media {firma(n(m1['desercion']['media'], 5), ' %')}, mediana
        {firma(n(m1['desercion']['mediana'], 5), ' %')}, y un recorrido que va de
        {n(m1['desercion']['min'], 5)} a {firma(n(m1['desercion']['max'], 5), ' %')}—. El archivo no trae la
        matrícula, así que esa media es la de los porcentajes, con cada municipio contando lo mismo.
        Con cinco esquemas de clasificación y valores de <em>k</em> —el número de clases que se pide— entre
        {m1['ks'][0]} y {m1['ks'][1]} hay {firma(ent(m1['n_configuraciones']))}
        formas de dibujar ese mismo dato. Los cinco esquemas se definen uno a uno en el módulo 3; aquí basta con
        saber que cada uno corta el mismo vector con otra regla.</p>

      <div class="key-insight">
        <p style="margin:0;">De esas {ent(m1['n_configuraciones'])} configuraciones,
        {firma(ent(m1['n_mapas_distintos']))} producen una partición <em>realmente</em>
        distinta de los municipios —el {firma(n(m1['pct_distintos'], 5), ' %')}—. No son
        {ent(m1['n_configuraciones'])} variantes de un mapa: son
        {ent(m1['n_mapas_distintos'])} mapas distintos de un mismo dato. No todos son igual de
        defendibles —el módulo 3 dice cuándo cada esquema tiene sentido—, pero cualquiera de ellos
        se puede publicar sin cambiar una cifra.</p>
      </div>

      <p>Lo que se compara es <strong>a qué clase va cada municipio</strong>, no los cortes
        impresos, y las repeticiones tienen dueño. Intervalos iguales, Cuantiles y Fisher-Jenks
        entregan siempre las <em>k</em> clases que se piden, y sus
        {firma(ent(m1['n_config_respetan_k']))} configuraciones dan
        {ent(m1['n_distintos_respetan_k'])} particiones distintas: ninguna se repite. Las demás
        vienen de los otros dos esquemas, que en los {ent(_N_KS)} valores de <em>k</em> dan solo
        {ent(_dist['sd'])} particiones (Desviación estándar) y {ent(_dist['headtails'])}
        (Head/tails).</p>

      <p>De ahí sale una patología que conviene ver ya: en {firma(ent(m1['n_k_no_respetado']))}
        de las configuraciones <strong>el mapa no sale con las <em>k</em> clases que se
        pidieron</strong>. {_K_NO}. Son dos razones distintas, y la ayuda de <code>classInt</code> da cada una:
        <span data-afirma="c3-m1-04">en Desviación estándar, el número de clases puede ser distinto del pedido
        <cite class="cita" data-ref="bivand2006classint"></cite></span> (los cortes salen de <code>pretty</code> aplicada a la
        variable centrada y escalada, y de ahí las {firma(ent(_SD_SALEN[0]))} o {firma(ent(_SD_SALEN[1]))}
        clases de arriba), y <span data-afirma="c3-m1-03">en Head/tails, tal como lo implementa
        <code>classInt</code>, el número de clases y los cortes los determina el dato
        <cite class="cita" data-ref="bivand2006classint"></cite></span>. En los dos, <em>k</em> es, como mucho,
        una sugerencia. La función no avisa, y quien no cuente las cajas de la leyenda no se
        entera. (Clases vacías, en cambio, no deja ninguna de las
        {ent(m1['n_configuraciones'])}.)</p>

      <p>El simulador de abajo recorre las {ent(m1['n_configuraciones'])} configuraciones y
        cuenta cuántos municipios caen en cada clase. Conviene mirar sobre todo la clase más alta
        —la que un titular llamaría «los peores del país»— y cómo su tamaño salta al cambiar
        de esquema; y pedir <em>k</em> = {_ej[1]} con {_ej[0]['etiqueta']}: salen
        {ent(_ej[2])}.</p>

{sim('cap3-config', f'Las {N_CONF} formas de dibujar el mismo dato',
     'Elige el esquema y el número de clases: la barra muestra cuántos municipios caen en cada una.', 300,
     aria=_ARIA_CONFIG)}

      <p>Lo que se acaba de mover no es una preferencia estética. Al cambiar de esquema cambia
        quién está en el grupo de alarma, y con él cambia a quién señala el mapa. Por eso
        el resto del capítulo trata cada una de esas decisiones por separado, y el orden es el de la
        cadena: la variable y su normalización (módulo 2), la regla de corte (módulos 3 y 4), el color (5),
        cómo se escribe el mapa (6) y qué hay más allá del coropleto (7), sobre qué unidades se agrega
        (8 y 9), y qué se concluye del mapa (10 y 11). El primer eslabón, y el más consecuente, es qué
        variable se pinta.</p>

      <div class="definition" id="entorno-cap3">
        <h3>Lo que este capítulo añade al entorno</h3>
        <p>El entorno es el del capítulo 1: el recuadro «Prepara tu entorno» del módulo 8 del
          <a href="capitulo-1-datos-espaciales.html">capítulo 1</a> instala R, Python y los paquetes que usan sus
          bloques. Los bloques de este capítulo cargan, además de los que ese recuadro instala, @@LISTA_R@@ en R y
          @@LISTA_PY@@ en Python. Estas órdenes los instalan:</p>
        <pre><code class="language-r arranque"># Windows y macOS:
@@VECTOR_R@@
install.packages(paq3,
  type = "binary")

# Linux:
install.packages(paq3)</code></pre>
        <pre><code class="language-bash">@@ORDEN_PIP3@@</code></pre>
      </div>

{nota_datos(
    f"Los dos bloques de abajo leen {enlace_datos('municipios_puntos')}, el archivo de los municipios del "
    "capítulo 1: un punto por municipio, con su código y la deserción. "
    f"{FRASE_TERCEROS} {ATRIB_MEN}; los municipios son {ATRIB_DANE}.", varios=False)}
{tabs('El mismo dato bajo dos esquemas',
      '''library(sf); library(classInt)

mun &lt;- st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE)
des &lt;- mun$desercion[is.finite(mun$desercion)]

# Dos esquemas, mismo k, mismo dato
q &lt;- classIntervals(des, n = 5, style = "quantile")
e &lt;- classIntervals(des, n = 5, style = "equal")

table(findCols(q))
#&gt;
#&gt;   1   2   3   4   5
#&gt; 224 219 230 223 225
table(findCols(e))
#&gt;
#&gt;   1   2   3   4   5
#&gt; 482 545  89   3   2''',
      '''import geopandas as gpd, mapclassify as mc, numpy as np

mun = gpd.read_file("entrega/datos/cap1_municipios.gpkg")
des = mun["desercion"].dropna().to_numpy()

q = mc.Quantiles(des, k=5)
e = mc.EqualInterval(des, k=5)
print(np.bincount(q.yb, minlength=5))
#&gt; [226 224 223 225 223]
print(np.bincount(e.yb, minlength=5))
#&gt; [482 545  89   3   2]

# OJO: los cuantiles NO dan lo mismo que en R (224/219/230/223/225).
# Los intervalos iguales SÍ. Es el hallazgo del módulo 3, ocurriendo aquí
# sobre la deserción: classInt cierra [a, b) y mapclassify (a, b].''')}
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 2 · Normalizar o mentir
# =====================================================================
_c10, _p10 = m2["top10_conteo"][0], m2["top10_tasa"][0]
# R3 · T3.2 (lec:C3-14): las poblaciones del capítulo, conciliadas. Todo sale de `fuente.poblaciones`, que
# publica R, y `genera_cap3.R` comprueba (`exige`) que cada una es la anterior menos lo que le falta.
_PB = D["fuente"]["poblaciones"]
# R3 · V-12 (verificación): las filas se rotulan con NÚMEROS, no con letras (la G era también el número de zonas de los
# módulos 8 a 10), y TODA remisión de la prosa a una fila sale de este diccionario: el rótulo de la tabla y el de la
# frase no pueden separarse. `guarda_filas()` (abajo) comprueba que cada «fila N» del documento es una fila de la tabla.
_ORDEN_PB = ("cohorte", "con_municipio", "con_puntaje_en_mapa", "sin_poligono", "con_educacion_madre",
             "con_educacion_madre_sin_poligono", "con_educacion_madre_en_mapa", "con_estrato")
if tuple(_PB) != _ORDEN_PB:
    sys.exit("PARADO: la tabla «Quién entra» del módulo 2 se rotula fila por fila desde `fuente.poblaciones`, y sus "
             f"claves ya no son las ocho de siempre: {list(_PB)}")
_FILA = {k: str(i) for i, k in enumerate(_ORDEN_PB, 1)}


def _F(k):
    """El número de la fila `k` de la tabla «Quién entra», ATADO a su clave: `<span data-fila="clave">N</span>`.
    `audita_texto_cap3.remisiones()` comprueba que el número que lleva cada marca es el rótulo de la fila de esa clave,
    y que ninguna «fila N» queda sin marca (un número tecleado a mano en la prosa)."""
    return f'<span data-fila="{k}">{_FILA[k]}</span>'
_PE, _PH = _PB["con_educacion_madre"]["pierde"], _PB["con_estrato"]["pierde"]
if not (_PE["n"] == _PE["sin_dato"] + _PE["no_sabe"] + _PE["no_aplica"] == _PB["cohorte"]["n"] - _PB["con_educacion_madre"]["n"]
        and _PH["n"] == _PH["sin_dato"] + _PH["sin_estrato"] == _PB["cohorte"]["n"] - _PB["con_estrato"]["n"]
        and 0 < _PE["pct"] < 100 and 0 < _PH["pct"] < 100):
    sys.exit("PARADO: el párrafo bajo la tabla «Quién entra» dice qué categorías dejan fuera a los de las filas 5 y 8, y "
             "que sumadas son lo que falta frente a la fila 1; `fuente.poblaciones.*.pierde` ya no lo sostiene")
if not (_PB["cohorte"]["n"] - _PB["con_municipio"]["n"] == _PB["con_municipio"]["sin_municipio"]
        and _PB["sin_poligono"]["n_codigos"] == 1
        and 0 < _PB["con_educacion_madre_sin_poligono"]["n"] <= _PB["sin_poligono"]["n"]
        and _PB["con_educacion_madre"]["n"] - _PB["con_educacion_madre_sin_poligono"]["n"]
        == _PB["con_educacion_madre_en_mapa"]["n"]
        and _PB["con_puntaje_en_mapa"]["n"] + _PB["sin_poligono"]["n"] <= _PB["con_municipio"]["n"]
        and _PB["con_educacion_madre"]["n"] <= _PB["con_municipio"]["n"]
        and _PB["con_estrato"]["n"] <= _PB["con_municipio"]["n"]):
    sys.exit("PARADO: la tabla «Quién entra» del módulo 2 y su párrafo dicen de dónde salen las filas (los sin código, "
             "el código sin polígono, los que no contestaron); `fuente.poblaciones` ya no lo sostiene")
_poblaciones = (
    (f"{_FILA['cohorte']} · Cohorte, con estado «PUBLICAR»", _PB["cohorte"]["n"], "—", "punto de partida"),
    (f"{_FILA['con_municipio']} · Con código de municipio", _PB["con_municipio"]["n"], "—", "módulo 7, por departamento"),
    (f"{_FILA['con_puntaje_en_mapa']} · Con puntaje, en un municipio con polígono", _PB["con_puntaje_en_mapa"]["n"],
     _PB["con_puntaje_en_mapa"]["n_municipios"], "módulo 2 y ejercicios 1 y 8"),
    (f"{_FILA['sin_poligono']} · Con puntaje, en un código sin polígono", _PB["sin_poligono"]["n"],
     _PB["sin_poligono"]["n_codigos"], "módulo 11"),
    (f"{_FILA['con_educacion_madre']} · Con una de las diez categorías de educación de la madre",
     _PB["con_educacion_madre"]["n"], _PB["con_educacion_madre"]["n_municipios"], "módulos 8 a 10"),
    (f"{_FILA['con_educacion_madre_sin_poligono']} · De las de la fila {_F('con_educacion_madre')}, en el código sin polígono",
     _PB["con_educacion_madre_sin_poligono"]["n"], _PB["sin_poligono"]["n_codigos"], "módulo 11"),
    (f"{_FILA['con_educacion_madre_en_mapa']} · De las de la fila {_F('con_educacion_madre')}, en un municipio con polígono",
     _PB["con_educacion_madre_en_mapa"]["n"], _PB["con_educacion_madre_en_mapa"]["n_municipios"],
     "mapas y zonas de los módulos 8 y 9, y tabla por tipo del módulo 11"),
    (f"{_FILA['con_estrato']} · Con estrato, de 1 a 6", _PB["con_estrato"]["n"], _PB["con_estrato"]["n_municipios"],
     "módulos 10 y 11"),
)
_FILAS_EDU = "".join(fila_rotulo(c["categoria"], ent(c["codigo"]), ent(c["n"])) for c in D["m8"]["codificacion_edu"])
_FILAS_POBLACION = "".join(fila_rotulo(r, ent(e) if not isinstance(e, str) else e,
                                       ent(c) if not isinstance(c, str) else c, celda_ancha(d, "48cqw"))
                           for r, e, c, d in _poblaciones)
_ARIA_CONTEO = (
    f"Gráfico de barras horizontales: los {len(m2['top10_conteo'])} primeros municipios del país según la "
    "variable que elijan los botones, con el eje desde cero. Con «Conteo de estudiantes», en verde, el "
    f"número de evaluados, que encabeza {_c10['municipio']} con {ent(_c10['n'])}; con «Puntaje medio», en "
    f"naranja, el puntaje medio, que encabeza {_p10['municipio']} con {n(_p10['punt'], 1)}. Los botones "
    "cambian también el mapa de abajo. La lectura da la correlación de Pearson y la de Spearman entre las "
    "dos variables, cuántos municipios comparten los dos top-20 y qué parte de los estudiantes reúnen los "
    "diez mayores.")
# Lo que el tamaño le hace al puntaje medio, medido (D4): hasta el 2026-12-14 el módulo decía que
# los extremos del mapa «los ocupan unidades con muy pocos datos», y arriba pasa lo contrario.
_tm = m2["tamano"]
_q1, _q5 = _tm["quintiles"][0], _tm["quintiles"][-1]
_sds = [q["sd"] for q in _tm["quintiles"]]
_br = _tm["bajos_ruido"]
if not (_tm["altos"]["n_mediana"] > _tm["n_mediana"] > _tm["bajos"]["n_mediana"]
        and _tm["altos"]["n_pocos"] < _tm["bajos"]["n_pocos"]
        and max(_sds) < 1.15 * min(_sds) and _q1["ee"] > 4 * _q5["ee"] and _q1["pct_muestreo"] < 15
        and _br["distancia_min"] > 4 * _br["ee_max"] and m2["rho_p"] > 0.05):
    sys.exit("PARADO: la prosa del módulo 2 sobre el tamaño y el puntaje medio ya no es lo que dice el dato")
_t10 = "".join(fila(t["municipio"], t["depto"], ent(t["n"]), n(t["punt"], 2))
               for t in m2["top10_conteo"][:6])
# El embudo (R2 · T2.3): un punto por municipio con dato, puntaje medio contra n, con la banda de error de
# muestreo del grupo de tamaño al que pertenece. Todo sale de `m2.embudo`; aquí solo se ata la prosa.
_EM = m2["embudo"]
_emb_ext = {l: [x for x in _EM["extremos"] if x["lado"] == l] for l in ("alto", "bajo")}
_emb_fuera = _EM["fuera_n"]
if not (_EM["fuera_pct"] > 50 and _emb_fuera["abajo"] > _emb_fuera["arriba"] > 0
        and sum(_emb_fuera.values()) == len(_EM["n"]) == len(_EM["punt"])
        and len(_EM["banda"]) == 5
        and all(a["sd_dentro"] < 60 for a in _EM["banda"])
        and _EM["fuera_pct_por_quintil"][0] < _EM["fuera_pct_por_quintil"][-1]):
    sys.exit("PARADO: la prosa del embudo del módulo 2 (más de la mitad fuera de la banda, más abajo que "
             "arriba, y la fracción creciendo con el tamaño) ya no es lo que dice `m2.embudo`")
_ARIA_EMBUDO = (
    f"Gráfico de dispersión de {ent(len(_EM['n']))} municipios con puntaje: en el eje horizontal el número "
    "de estudiantes, en escala logarítmica, y en el vertical el puntaje global medio. Los puntos no forman un "
    f"embudo: la desviación típica del puntaje medio va de {n(min(_sds), 1)} a {n(max(_sds), 1)} puntos en los "
    "cinco grupos de tamaño, casi la misma en los municipios pequeños que en los grandes. El embudo lo dibujan dos "
    "líneas naranjas, calculadas con la desviación de cada quinto de tamaño, que marcan la media de los "
    f"estudiantes, {n(_EM['centro'], 0)}, más y menos dos errores de muestreo, y se cierran hacia la derecha. "
    f"{ent(_emb_fuera['arriba'])} municipios quedan por encima de la banda y {ent(_emb_fuera['abajo'])} por "
    f"debajo; {ent(_emb_fuera['dentro'])} caen dentro. Diez municipios de puntaje alto y diez de puntaje "
    "bajo van marcados en azul. El botón «Solo los puntos» oculta las bandas.")
_CAL = D["fuente"]["calendario"]
MOD2 = cabecera(
    2, "Normalizar o mentir", "Counts versus means and rates",
    "Entender por qué el mapa de conteos es casi siempre el mapa de la población, y qué hacer en su lugar."
) + f"""      <p>La primera decisión de la cadena es qué número se pinta. Y hay una respuesta que
        parece obvia y casi siempre está mal: pintar el conteo. Un conteo, como el «número de casos» o el
        «número de estudiantes», sigue de cerca el tamaño de la población de cada unidad, y su mapa tiende a ser
        <strong>un mapa de dónde vive la gente</strong>: el capítulo lo mide con los estudiantes de Saber 11, aquí, y con las
        muertes súbitas de Carolina del Norte, en el módulo 3. Es el vocabulario del
        <a href="capitulo-1-datos-espaciales.html">capítulo 1</a>: <span data-afirma="c3-m2-01">un conteo es una variable
        <em>extensiva</em> —crece con la unidad: más gente, más casos—
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§5.3"></cite></span> y llevarla tal cual a un coropleto
        deja ver el tamaño de las unidades; <span data-afirma="c3-m2-02">una variable <em>intensiva</em> no tiene valores
        proporcionales al soporte: si el área se parte, sus valores pueden variar, pero en promedio siguen siendo los mismos,
        como la densidad de población <cite class="cita" data-ref="pebesma2023spatial" data-loc="§5.3"></cite></span>.
        Un promedio es de esa familia: no crece con el número de estudiantes. La tasa, en cambio, pide un matiz:
        <span data-afirma="c3-m2-06">las tasas de incidencia suelen obtenerse dividiendo por el tamaño de la población de
        cada polígono y, aun así, su soporte sigue ligado al total de población
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§10.2"></cite></span>. Dividir quita el tamaño del
        valor que se pinta, pero no hace desaparecer el total que hay debajo: de ese total depende cuánto cabe
        fiarse de la tasa, y de eso trata el final del módulo.</p>

      <p>Se mide sobre Saber 11 de {D['fuente']['anio']}. <span data-afirma="c3-m2-03">La ficha del conjunto en
        datos.gov.co describe resultados de Saber 11 de 2010 a 2022
        <cite class="cita" data-ref="datosgov-kgxf-xxbe"></cite></span>; el archivo del capítulo es el que el ICFES
        archiva como periodo {D['fuente']['periodo']}, código que la ficha no explica. Lo que sí dice el propio archivo es el
        calendario de cada colegio: el {firma(n(_CAL['pct_A'], 2), ' %')} de los estudiantes publicables estudia en uno
        de calendario A ({ent(_CAL['n_B'])} en calendario B, {ent(_CAL['n_otro'])} en «OTRO» y {ent(_CAL['n_vacio'])} sin
        dato). De ellos, {firma(ent(m2['n_estudiantes']))} tienen puntaje y estudian en un municipio con polígono
        (la fila {_F('con_puntaje_en_mapa')} de la tabla de abajo), repartidos en {firma(ent(m2['n_municipios']))}
        municipios, y hay dos formas de mirarlos:
        el <em>conteo</em> de estudiantes por municipio y su <em>puntaje global medio</em>.
        Son dos mapas del mismo archivo. Aquí el conteo <em>es</em> la población, sin disfraz:
        cada estudiante cuenta uno. Y el puntaje medio no es una tasa —casos por cada tantos
        habitantes— sino un promedio: una variable intensiva, que divide por el tamaño del municipio y por eso
        deja de medirlo. En el resto del capítulo «tasa» se reserva para un cociente de verdad, como las muertes súbitas
        por mil nacimientos o la deserción.</p>

      <p>El <strong>puntaje global</strong> de Saber 11 va, en este archivo, de {ent(D['fuente']['puntaje_global']['min'])} a
        {ent(D['fuente']['puntaje_global']['max'])}, con una media de {n(D['fuente']['puntaje_global']['media'], 4)} y una
        desviación típica de {n(D['fuente']['puntaje_global']['sd'], 4)} entre estudiantes; el puntaje medio de un
        municipio es el promedio de los puntajes de sus estudiantes.</p>

      <p>Las cifras de estudiantes del capítulo no son todas la misma, y la tabla de abajo las concilia: cada
        módulo exige una variable distinta, y cada exigencia deja fuera a alguien. Conviene tenerla a mano, porque
        los módulos posteriores remiten a ella con el número de su fila.</p>

      <div class="table-wrapper">
        {TABLA_ROTULOS}
          <caption>Quién entra en cada cifra de estudiantes del capítulo.</caption>
          <thead><tr>{cab_rotulo('Población')}<th scope="col">Estudiantes</th>
            <th scope="col">Códigos de municipio</th><th scope="col">Dónde se usa</th></tr></thead>
          <tbody>
{_FILAS_POBLACION}          </tbody>
        </table>
      </div>

      <p>La tabla se lee en dos tramos. En el primero, de la fila {_F('cohorte')} a la {_F('sin_poligono')}, las
        diferencias son pocas: {ent(_PB['con_municipio']['sin_municipio'])} registros no traen el código del municipio
        (de la fila {_F('cohorte')} a la {_F('con_municipio')}), y {ent(_PB['sin_poligono']['n'])} estudiantes con
        puntaje corresponden a {_PB['sin_poligono']['n_codigos']} código que el mapa no tiene, el
        {_PB['sin_poligono']['codigo']} (la fila {_F('sin_poligono')}, aparte de la {_F('con_puntaje_en_mapa')}).
        El código es el del municipio <strong>del colegio</strong>, no el de residencia: se dice «estudian en», porque
        el archivo no trae dónde vive cada estudiante. De los {ent(_PB['sin_poligono']['n'])} se vuelve en el módulo 11,
        porque el municipio que no tiene polígono, el de Belén de Bajirá, no sale en ningún mapa.</p>

      <p>En el segundo tramo, las filas {_F('con_educacion_madre')} y {_F('con_estrato')}, las diferencias
        <strong>no son pocas</strong>, y la causa es otra: la educación de la madre y el estrato los declara cada
        estudiante, y quien no lo hizo queda fuera. La fila {_F('con_educacion_madre')} deja fuera a
        {firma(ent(_PE['n']))} de los {ent(_PB['cohorte']['n'])} de la fila {_F('cohorte')}, el
        {firma(n(_PE['pct'], 1), ' %')}: {ent(_PE['sin_dato'])} sin dato (la casilla viene vacía en el archivo),
        {ent(_PE['no_sabe'])} que contestaron «No sabe» y {ent(_PE['no_aplica'])} «No Aplica». La fila
        {_F('con_estrato')} deja fuera a {firma(ent(_PH['n']))}, el {firma(n(_PH['pct'], 1), ' %')}:
        {ent(_PH['sin_dato'])} sin dato y {ent(_PH['sin_estrato'])} con «Sin Estrato». En los dos casos las categorías
        suman exactamente lo que falta frente a la fila {_F('cohorte')}. De la fila {_F('con_educacion_madre')}
        salen después las dos que siguen: la {_F('con_educacion_madre_sin_poligono')}, los
        {ent(_PB['con_educacion_madre_sin_poligono']['n'])} que estudian en el código sin polígono, y la
        {_F('con_educacion_madre_en_mapa')}, el resto, la que dibujan los mapas de los módulos 8 y 9.</p>

      <p>Lo que el módulo 8 dice de la educación de la madre vale entonces para los de la fila
        {_F('con_educacion_madre')}, y lo que el módulo 10 dice del estrato, para los de la fila
        {_F('con_estrato')}: este capítulo no mide si los que quedaron fuera puntúan como los que se quedaron, y no
        lo afirma.</p>

      <div class="key-insight">
        <p style="margin:0;">Los diez municipios con más estudiantes son el
        {firma(n(m2['pct_municipios_top10'], 5), ' %')} de los municipios con dato y
        concentran el {firma(n(m2['pct_estudiantes_top10'], 5), ' %')} de los estudiantes.
        Ese mapa no responde «dónde les va peor»: responde «dónde hay gente».</p>
      </div>

      <div class="table-wrapper">
        <table>
          <caption>Los seis municipios que encabezan el mapa de conteos, con su puntaje medio.</caption>
          <thead><tr><th scope="col">Municipio</th><th scope="col">Departamento</th>
            <th scope="col">Estudiantes</th><th scope="col">Puntaje medio</th></tr></thead>
          <tbody>
{_t10}          </tbody>
        </table>
      </div>

      <p>Y las dos listas casi no se tocan. La correlación de Pearson entre conteo y puntaje
        medio es {firma(n(m2['r_conteo_tasa'], 5))} —prácticamente nada— y la de Spearman,
        que mira el orden, {firma(n(m2['rho_conteo_tasa'], 5))}, que no se distingue de cero
        (p = {n(m2['rho_p'], 2)}): cuántos estudiantes tiene un municipio no dice casi nada de
        cómo puntúan. De los veinte primeros de cada lista, comparten
        {firma(ent(m2['solape_top20']))} municipio.</p>

{sim('cap3-conteo-tasa', 'Conteo contra puntaje medio: dos mapas del mismo archivo',
     'Cada botón elige una variable: el país se reordena.', 300, aria=_ARIA_CONTEO)}

{mapa_html('cap3-conteo-tasa-mapa', f'Los {N_MUN} municipios y áreas del mapa, {ent(m2["n_municipios"])} con estudiantes con puntaje: conteo de estudiantes contra puntaje medio')}

      <p>La lección no es «usar siempre la tasa». Dividir por el tamaño trae otro problema, el de
        los <strong>números pequeños</strong>: una tasa o una media calculada con pocos casos
        depende de quiénes cayeron en ella. <span data-afirma="c3-m2-04">Es el problema que Moraga describe para las
        razones de incidencia estandarizadas de las regiones de poca población, que pueden ser engañosas y poco fiables
        <cite class="cita" data-ref="moraga2019geospatial" data-loc="§5.3"></cite></span>. Cuánto pesa eso no se
        supone, se mide. El error de muestreo de una media es la desviación típica
        de los estudiantes dentro del municipio, dividida por la raíz de <em>n</em>. En el quinto de
        municipios con menos estudiantes (mediana {ent(_q1['n_mediana'])}; desviación de dentro,
        {n(_q1['sd_dentro'], 1)}) es de {firma(n(_q1['ee'], 1), ' puntos')} para el conjunto del
        grupo, contando el <em>n</em> de cada municipio y no la mediana; en el quinto con más (mediana
        {ent(_q5['n_mediana'])}), de {firma(n(_q5['ee'], 1))}.</p>

      <p>Con este puntaje el efecto existe y es pequeño. La desviación típica de las medias
        municipales va de {n(min(_sds), 1)} a {n(max(_sds), 1)} puntos en los cinco grupos de
        tamaño, casi la misma en los pequeños que en los grandes, y entre los más pequeños el ruido
        de muestreo explica el {n(_q1['pct_muestreo'], 1)} % de esa varianza. Los extremos del mapa
        tampoco son cosa de municipios diminutos: los veinte de puntaje más alto tienen una mediana
        de {firma(ent(_tm['altos']['n_mediana']))} estudiantes, por encima de la del país
        ({ent(_tm['n_mediana'])}), y solo {ent(_tm['altos']['n_pocos'])} baja de
        {ent(_tm['pocos'])}. Abajo hay más pequeños: los veinte de puntaje más bajo
        tienen una mediana de {firma(ent(_tm['bajos']['n_mediana']))}, y
        {ent(_tm['bajos']['n_pocos'])} no llegan a {ent(_tm['pocos'])}. Pero tampoco ahí los pone el
        ruido: su media está {n(_br['distancia'], 0)} puntos por debajo de la de los municipios, y el
        error de muestreo de ninguno pasa de {n(_br['ee_max'], 1)}. De los veinte,
        {ent(_br['n_depto'])} son de {_br['depto']}.</p>

      <p>El <strong>gráfico de embudo</strong> pone todo eso en una sola figura. Cada punto es un
        municipio, con su número de estudiantes en el eje horizontal (en escala logarítmica, porque
        los municipios van de {ent(min(_EM['n']))} estudiantes a {ent(max(_EM['n']))}) y su puntaje
        medio en el vertical. Si el tamaño no hiciera nada más que sumar ruido, los puntos formarían un
        embudo alrededor de la media de los estudiantes, {firma(n(_EM['centro'], 0))}, ancho a la
        izquierda y cada vez más estrecho a la derecha: las dos líneas naranjas marcan esa media más
        y menos dos errores de muestreo, con la desviación de dentro del quinto de tamaño al que
        pertenece cada municipio. Y los puntos
        se salen: {firma(ent(_EM['fuera_total']))} de los
        {ent(len(_EM['n']))} municipios, el {firma(n(_EM['fuera_pct'], 1), ' %')}, caen fuera de la
        banda, {ent(_emb_fuera['abajo'])} por debajo y {ent(_emb_fuera['arriba'])} por encima. En el quinto
        con menos estudiantes son el {n(_EM['fuera_pct_por_quintil'][0], 1)} % y en el de más, el
        {n(_EM['fuera_pct_por_quintil'][-1], 1)} %: cuanto más grande el municipio, más se nota que
        su diferencia con el resto del país no es azar.</p>

{sim('cap3-embudo', 'El embudo: puntaje medio contra número de estudiantes',
     'Cada punto es un municipio. Con «Puntos y banda» se ven además las líneas naranjas: la media de los '
     'estudiantes más y menos dos errores de muestreo, con la desviación de dentro del quinto de tamaño al '
     'que pertenece cada municipio, no la de cada municipio por separado.', 360, aria=_ARIA_EMBUDO)}

      <p>Por eso la respuesta es <strong>la tasa o la media con algo que controle el tamaño</strong> —un
        umbral de <em>n</em> declarado, un intervalo por unidad o un suavizado— y decirlo en el pie
        del mapa, también cuando el efecto resulta pequeño: solo se sabe después de medirlo.
        <span data-afirma="c3-m2-05">Para las áreas pequeñas, se prefiere estimar el riesgo de una enfermedad con modelos
        bayesianos jerárquicos, que toman información de las áreas vecinas y suavizan o encogen los valores extremos
        <cite class="cita" data-ref="moraga2019geospatial" data-loc="cap. 5"></cite></span>, y a eso
        se refiere aquí «suavizado». Y para
        medirlo hace falta el denominador. La deserción escolar de los módulos 1 y 4 es una tasa, y
        el archivo que la trae no incluye cuántos estudiantes hay detrás de cada una; el capítulo 7
        vuelve a ella y dice qué deja de poder afirmarse por esa falta.</p>

{nota_datos(
    f"Los dos bloques de abajo leen {enlace_datos('conteo_puntaje')}: el número de estudiantes de Saber 11 y su "
    f"puntaje global medio en cada uno de los {ent(EX['conteo_puntaje']['filas'])} municipios con estudiantes "
    f"con puntaje (la fila {_F('con_puntaje_en_mapa')} de la tabla de arriba). {FRASE_TERCEROS} {ATRIB_ICFES}.",
    varios=False, cola=AVISO_CODIGO)}{tabs('Conteo contra puntaje medio',
      '''s11 &lt;- read.csv("entrega/datos/cap3_municipios_conteo_puntaje.csv",
                colClasses = c(divipola = "character"))

cor(s11$n, s11$punt)
#&gt; [1] 0.1002125
cor(s11$n, s11$punt, method = "spearman")
#&gt; [1] -0.03833912

# Los veinte primeros de cada lista, y cuántos comparten
top_n &lt;- head(s11[order(-s11$n), "divipola"], 20)
top_p &lt;- head(s11[order(-s11$punt), "divipola"], 20)
length(intersect(top_n, top_p))
#&gt; [1] 1''',
      '''import pandas as pd
s11 = pd.read_csv("entrega/datos/cap3_municipios_conteo_puntaje.csv",
                  dtype={"divipola": str})

print(round(s11["n"].corr(s11["punt"]), 7))
#&gt; 0.1002125
print(round(s11["n"].corr(s11["punt"], method="spearman"), 8))
#&gt; -0.03833912

top_n = set(s11.nlargest(20, "n")["divipola"])
top_p = set(s11.nlargest(20, "punt")["divipola"])
print(len(top_n & top_p))
#&gt; 1''')}
      <p>Con la variable elegida y con algo que controle el tamaño, queda <strong>cortarla en clases</strong>, y ahí
        la cadena vuelve a bifurcarse: cada regla de corte reparte distinto los mismos municipios. El módulo
        siguiente enseña qué optimiza cada una.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 3 · Esquemas de clasificación
# =====================================================================
# Pedir k = 5 no da cinco clases en todos los esquemas: «sd» pone los cortes donde caen las desviaciones
# y sobre SID74 salen seis. La frase sale de los propios tamaños (una cifra por clase que sale).
_m3_otro = [e for e in m3["esquemas"] if len(e["tam"]) != m3["k"]]
if ([e["esquema"] for e in _m3_otro] != ["sd"]
        or any(sum(e["tam"]) != m3["n"] for e in m3["esquemas"])):
    sys.exit("PARADO: el módulo 3 dice que solo Desviación estándar se sale de las k clases pedidas sobre "
             "SID74, y por qué, y que todos reparten los condados; la tabla ya no lo sostiene")
_M3_OTRO = enumera(f"{e['etiqueta']} da {ent(len(e['tam']))} clases" for e in _m3_otro)
# Los colores de la barra de Desviación estándar son los de su mapa, una divergente centrada en la media: la primera
# clase es la única que queda por debajo de ella, y por eso la única en durazno.
_m3_sd = next(e for e in m3["esquemas"] if e["esquema"] == "sd")
if (abs(_m3_sd["cortes"][1] - m3["sid_resumen"]["media"]) > 1e-6):
    sys.exit("PARADO: el pie del módulo 3 dice que en la barra de Desviación estándar el durazno es lo que queda bajo la "
             "media y el verde lo que queda encima, y el primer corte interior ya no es la media")
_PIE_ESQUEMAS = (f"Los tamaños de clase que produce cada esquema sobre SID74, pidiendo k = {m3['k']}: "
                 f"{_M3_OTRO}. Cada barra lleva los colores de su mapa, el de abajo, con la clase más baja en "
                 "la base: de verde claro a verde oscuro y, en la de Desviación estándar, en "
                 "durazno lo que queda bajo la media y en verdes lo que queda encima.")
_ARIA_ESQUEMAS = (
    f"Gráfico de barras apiladas, una por esquema —{enumera(e['etiqueta'] for e in m3['esquemas'])}—: "
    f"cada barra reparte los {ent(m3['n'])} condados de Carolina del Norte entre las clases de SID74 que "
    f"salen pidiendo {m3['k']} —{_M3_OTRO}—, con la más baja en la base, los colores del mapa de abajo y "
    "el eje en condados desde cero: de verde claro a verde oscuro y, en la de Desviación "
    "estándar, en durazno la clase que queda bajo la media y en verdes las de encima. La lectura da cuántos "
    "condados son, cuántos están empatados en un corte y cómo cierra el intervalo cada paquete: classInt, "
    f"{m3['convenio_r']}, y mapclassify, {m3['convenio_python']}.")
_esq = "".join(fila(e["etiqueta"], "/".join(str(t) for t in e["tam"]),
                    " · ".join(n(c, 2) for c in e["cortes"]))
               for e in m3["esquemas"])
_emp = ", ".join(f"{ent(e['n_iguales'])} en {n(e['corte'], 2)}"
                 for e in m3["empates_en_cortes"])
# Lo que hace cada PROGRAMA (D7). «R clasifica con…» y «Python con…» era una propiedad de classInt y de
# mapclassify; y dos esquemas no son ni siquiera el mismo algoritmo. Todo sale de `m3.programas`: lo de R lo
# ejecuta genera_cap3.R, y lo de mapclassify lo vuelve a medir el auditor en el paquete.
_PR = m3["programas"]
_HTP, _SDP = _PR["headtails"], _PR["desv"]
_b = lambda t: "/".join(ent(x) for x in t)
if not (_HTP["cabeza_pct_desercion"] > _HTP["umbral_pct"] > _HTP["cabeza_pct_sid"]
        and _PR["cierre"]["classInt"] == _PR["cierre"]["tmap"] == m3["convenio_r"]
        and _PR["cierre"]["ggplot2"] == _PR["cierre"]["mapclassify"] == m3["convenio_python"]):
    sys.exit("PARADO: el módulo 3 explica por el umbral de classInt las clases de Head/tails, y agrupa los "
             "paquetes por el lado que cierran; `m3.programas` ya no lo sostiene")
# Los PASOS de Head/tails sobre SID74 (R4 · fase 3, A1 de la verificación general): classInt mide la cabeza contra lo que
# se acaba de partir, no contra los datos enteros; el último paso es el único que pasa del umbral y es donde se detiene.
_PASOS = _HTP["pasos_sid"]
if not (_PASOS and _PASOS[0]["parte"] == m3["n"] and len(_HTP["classint_sid"]) == len(_PASOS) + 1
        and all(p_["pct"] <= _HTP["umbral_pct"] for p_ in _PASOS[:-1]) and _PASOS[-1]["pct"] > _HTP["umbral_pct"]
        and 100 * _PASOS[-1]["cabeza"] <= _HTP["umbral_pct"] * m3["n"]
        and all(p_["parte"] == q_["cabeza"] for p_, q_ in zip(_PASOS[1:], _PASOS[:-1]))):
    sys.exit("PARADO: la prosa del módulo 3 cuenta los pasos de Head/tails sobre SID74 (la cabeza se mide contra lo "
             "que se parte; solo el último pasa del umbral); `m3.programas.headtails.pasos_sid` ya no lo sostiene")
_paso_ht = lambda p_: f"{ent(p_['cabeza'])} de {ent(p_['parte'])} ({n(p_['pct'], 1)} %)"
_NCM, _NT, _PYM = m3["condado_mayor"], m3["tasa"], m3["python"]
if not (_NT["n_empatados"] == 0 and _NT["n_cambian"] == 0 and _NT["tam"] == [20] * 5
        and _NCM["rho_sid_nacimientos"] > 0.8 and _PYM["n_cambian"] == m3["n_empatados"]
        and sum(c["n"] for c in _PYM["cambian_por_corte"]) == _PYM["n_cambian"]):
    sys.exit("PARADO: el módulo 3 dice que la tasa no tiene empates en los cortes, que el conteo sí, y que "
             "los condados que cambian entre R y Python son los empatados; `m3.tasa`/`m3.python` ya no lo sostienen")
MOD3 = cabecera(
    3, "Esquemas de clasificación", "Class interval schemes",
    "Conocer los cinco esquemas, qué optimiza cada uno, y por qué dos programas pueden discrepar sobre el mismo."
) + f"""      <p>Clasificar es partir un recorrido continuo en <em>k</em> cajones: <em>k</em> es, en todo el capítulo, el
        <strong>número de clases</strong> que se pide. Hay muchas reglas para hacerlo y cada una optimiza algo
        distinto, así que la pregunta no es cuál es «la buena» sino <strong>qué pregunta debe contestar el
        mapa</strong>. El módulo 1 puso a trabajar a los cinco esquemas sin decir qué hace cada uno; aquí se definen.</p>

      <ul>
        <li><strong>Intervalos iguales</strong> <span data-afirma="c3-m3-01">divide el recorrido de la variable en
          <em>k</em> partes <cite class="cita" data-ref="bivand2006classint"></cite></span>, del mismo ancho.
          Conserva la escala del dato, y por eso con una variable asimétrica amontona casi
          todo en la primera clase.</li>
        <li><strong>Cuantiles</strong> <span data-afirma="c3-m3-02">corta la variable en los cuantiles
          <code>seq(0, 1, 1/k)</code> <cite class="cita" data-ref="bivand2006classint"></cite></span>, de modo que busca
          el mismo número de unidades en cada clase, y lo
          consigue hasta donde dejan los empates: dos valores iguales van siempre juntos. El mapa
          sale bien repartido de color, pero los anchos de clase son arbitrarios: dos valores
          casi idénticos pueden caer a lados distintos de un corte.</li>
        <li><strong>Fisher-Jenks</strong> <span data-afirma="c3-m3-03">usa el algoritmo que la ayuda de
          <code>classInt</code> atribuye a W. D. Fisher <cite class="cita" data-ref="bivand2006classint"></cite></span>.
          Busca los cortes que minimizan la varianza dentro de las clases: es una propiedad del algoritmo que esa ayuda
          no enuncia, y el capítulo la comprueba, no la cita. Con la deserción y con <code>SID74</code>, la suma de
          cuadrados dentro de las cinco clases que da Fisher-Jenks es la de la partición óptima, la menor que admite
          cualquier forma de cortar los valores ordenados en cinco tramos; el óptimo se calcula aparte, por
          programación dinámica, y los dos valores coinciden. Forma los grupos más compactos posibles, los haya o no en
          el dato.</li>
        <li><strong>Desviación estándar</strong> <span data-afirma="c3-m3-04">pone los cortes sobre la variable centrada
          y escalada <cite class="cita" data-ref="bivand2006classint"></cite></span>, es decir, por distancia a la media
          medida en desviaciones, y se lee bien cuando la variable es aproximadamente simétrica. El ancho de las clases lo redondea el
          programa: con la deserción, <code>classInt</code> las hace de
          {ent(_SDP['ancho_k5'])} desviaciones si se piden 5 y de {ent(_SDP['ancho_k6'])} si se
          piden 6, así que conviene mirar los cortes antes de leer la leyenda.</li>
        <li><strong>Head/tails</strong> parte por la media y mira lo que queda por encima, la cabeza. Si la cabeza no
          pasa del {ent(_HTP['umbral_pct'])} % <em>de lo que se acaba de partir</em> y tiene más de un valor, repite el
          paso con ella; si pasa, se detiene ahí, con el corte por la media de ese paso ya hecho. Con <code>SID74</code>
          los pasos dejan cabezas de {enumera((_paso_ht(p_) for p_ in _PASOS), 'y')}: el último pasa del
          {ent(_HTP['umbral_pct'])} % y el proceso acaba, con {ent(len(_PASOS))} cortes por la media y
          {ent(len(_HTP['classint_sid']))} clases. Medir cada cabeza contra los {ent(m3['n'])} condados enteros, y no
          contra lo que se parte en ese paso, no da lo mismo: la última, de {ent(_PASOS[-1]['cabeza'])} condados, no
          pasaría del {ent(_HTP['umbral_pct'])} % de los {ent(m3['n'])}, y el proceso seguiría un paso más.
          <span data-afirma="c3-m3-05">Está pensado para distribuciones de cola pesada, y
          <strong>no tiene <em>k</em></strong>: el número de clases y sus cortes quedan determinados por el dato
          <cite class="cita" data-ref="bivand2006classint"></cite></span>.</li>
      </ul>

      <p>Los cinco se aplican a las muertes súbitas de lactantes (<code>SID74</code>) en los
        {firma(ent(m3['n']))} condados de Carolina del Norte, el conjunto <code>nc</code> del paquete
        <code>sf</code> <span data-afirma="c3-m3-06">—datos de muerte súbita del lactante de los condados de Carolina del
        Norte en dos periodos <cite class="cita" data-ref="pebesma2016sf"></cite>—</span>, con
        <em>k</em> = {m3['k']}. Media {firma(n(m3['sid_resumen']['media'], 2))},
        máximo {firma(ent(m3['sid_resumen']['max']))}, y
        {firma(ent(m3['sid_resumen']['n_ceros']))} condados con cero casos. Y una advertencia
        que la tabla deja ver: pedir {m3['k']} clases no las garantiza. {_M3_OTRO}, porque pone
        los cortes donde caen las desviaciones y no donde caben {m3['k']}.</p>

      <div class="table-wrapper">
        <table>
          <caption>Los cinco esquemas sobre <code>SID74</code>: tamaños de clase y cortes.</caption>
          <thead><tr><th scope="col">Esquema</th><th scope="col">Tamaños</th>
            <th scope="col">Cortes</th></tr></thead>
          <tbody>
{_esq}          </tbody>
        </table>
      </div>

{sim('cap3-esquemas', 'Los cinco esquemas sobre el mismo conteo de nc', _PIE_ESQUEMAS, 280,
     mandos=False, aria=_ARIA_ESQUEMAS)}

      <p>El mapa de abajo se queda con el conteo <code>SID74</code> de <code>nc</code>,
        <strong>a propósito</strong>: es el que tiene empates justo en los cortes,
        y por eso es el que enseña la discrepancia entre R y Python. Pero ese conteo es otra vez un
        mapa de dónde nacen niños: el condado con más muertes súbitas, {firma(_NCM['nombre'])}, con
        {ent(_NCM['sid'])}, es también el de más nacimientos ({firma(ent(_NCM['nacimientos']))}), y la
        correlación de orden entre muertes y nacimientos es de {n(_NCM['rho_sid_nacimientos'], 2)}. El
        segundo botón de la primera fila pinta la tasa por mil nacimientos, que es lo que se mapea de
        verdad. Con ella ningún condado empata en un corte, y R y Python dan la misma partición,
        {firma('/'.join(ent(t) for t in _NT['tam']))}.</p>

{mapa_html('cap3-nc', f'Los {N_COND} condados de Carolina del Norte · muertes súbitas y tasa por mil nacimientos, bajo los cinco esquemas', controles=True)}

      <p>Los tamaños de clase de la tabla de arriba lo muestran: con intervalos iguales las clases quedan en
        {firma("/".join(str(t) for t in m3['esquemas'][0]['tam']))} condados y con cuantiles en
        {firma("/".join(str(t) for t in m3['esquemas'][1]['tam']))}: es el mismo dato.</p>

      <div class="warning-box">
        <h4>El caso que rompe la confianza: R y Python no clasifican igual por cuantiles</h4>
        <p>Sobre este mismo <code>SID74</code>, con los mismos cinco cuantiles,
        <code>classInt</code> (R) y <code>mapclassify</code> (Python) producen
        <strong>particiones distintas</strong>. No es un fallo de ninguno de los dos, ni un
        problema de redondeo: <strong>es el lado cerrado del intervalo</strong>.
        <code>classInt</code> usa por defecto <code>{m3['convenio_r']}</code> y
        <code>mapclassify</code>, <code>{m3['convenio_python']}</code>. Es cosa del paquete y no del
        lenguaje: <span data-afirma="c3-m3-07"><code>classInt</code> y <code>tmap</code> declaran en su ayuda que
        cierran por la izquierda <cite class="cita" data-ref="bivand2006classint"></cite>
        <cite class="cita" data-ref="tennekes2014tmap"></cite></span>, y <span data-afirma="c3-m3-08">las escalas
        «binned» de <code>ggplot2</code> traen <code>right = TRUE</code> por defecto
        <cite class="cita" data-ref="wickham2007ggplot2"></cite></span>: <code>scale_fill_fermenter()</code> cierra
        por la derecha como <code>mapclassify</code>, y el capítulo lo ejecuta en vez de suponerlo. Con <code>intervalClosure = "right"</code>, <code>classInt</code>
        da {firma(_b(_PR['cuantiles_derecha']['sid']))}, lo mismo que Python.</p>
        <p style="margin-bottom:0;">La diferencia solo se nota si hay <em>empates justo en un
        corte</em>, y aquí los hay: {firma(ent(m3['n_empatados']))} condados
        ({_emp}). De los {ent(m3['n'])} condados, {firma(ent(_PYM['n_cambian']))} cambian de clase
        entre R y Python, y los dos mapas se rotulan igual, «clasificación por cuantiles».
        Al conmutar «Cuantiles (R)» y «Cuantiles (Python)» en el mapa de arriba, o al elegir «Quiénes
        cambian entre R y Python», los {ent(_PYM['n_cambian'])} salen en naranja.
        <strong>Fisher-Jenks, en cambio, coincide exactamente</strong>
        en los dos programas: lo que cambia allí es solo cómo se imprime la frontera.</p>
      </div>

      <div class="warning-box">
        <h4>Con Head/tails y Desviación estándar no basta con cambiar el lado: son otro algoritmo</h4>
        <p><strong>Head/tails</strong> vuelve a partir la cabeza mientras no pase de cierto tamaño, y cada
        paquete entiende esa condición a su manera. <code>classInt</code> se detiene en cuanto la
        cabeza pasa del {ent(_HTP['umbral_pct'])} % de lo que acaba de partir (su argumento <code>thr</code>);
        <code>mapclassify</code> no tiene umbral y sigue hasta agotar la cola. Sobre
        <code>SID74</code>, donde la primera cabeza es el {n(_HTP['cabeza_pct_sid'], 1)} %, salen
        {ent(len(_HTP['classint_sid']))} clases en R y {ent(len(_HTP['mapclassify_sid']))} en Python.
        Sobre la deserción municipal, donde es el {n(_HTP['cabeza_pct_desercion'], 1)} %,
        <code>classInt</code> se detiene en el primer corte y da
        {firma(ent(len(_HTP['classint_desercion'])))} clases ({_b(_HTP['classint_desercion'])});
        <code>mapclassify</code> da {firma(ent(len(_HTP['mapclassify_desercion'])))}
        ({_b(_HTP['mapclassify_desercion'])}).</p>
        <p style="margin-bottom:0;"><strong>Desviación estándar</strong>: <code>classInt</code>
        redondea los cortes para que salgan cerca de <em>k</em>, y la clase
        <code>StdMean</code> de <code>mapclassify</code> no tiene <em>k</em>: si no se le dice otra
        cosa, corta a una y dos desviaciones de la media. Sobre la deserción, {_b(_SDP['classint_desercion'])} en un
        programa y {_b(_SDP['mapclassify_desercion'])} en el otro, con la primera clase vacía.
        Decir «Head/tails» o «desviación estándar» en la leyenda no alcanza para repetir el mapa:
        hay que decir también el paquete.</p>
      </div>

{nota_datos(
    f"El bloque de Python lee {enlace_datos('nc')}, los {EX['nc']['filas']} condados de Carolina del Norte con la "
    "variable <code>SID74</code>; el de R los toma del paquete, con <code>system.file()</code>. Es un conjunto que "
    f"trae el paquete <code>{_LIC_NC['paquete']}</code> {_LIC_NC['version']}, y el archivo se publica con la "
    f"licencia que el paquete declara, {_html.escape(_LIC_NC['licencia'], quote=False)}; qué permite esa licencia "
    "sobre los datos no se afirma aquí.", varios=False)}
{tabs('La discrepancia de cuantiles, medida',
      '''library(sf); library(classInt)
nc  &lt;- st_read(system.file("shape/nc.shp", package = "sf"), quiet = TRUE)
sid &lt;- nc$SID74

q &lt;- classIntervals(sid, n = 5, style = "quantile")
as.vector(table(findCols(q)))
#&gt; [1] 13 25 13 26 23

# La causa: cuántos condados EMPATAN justo en un corte
cortes &lt;- q$brks[-c(1, length(q$brks))]
sum(sapply(cortes, function(c0) sum(sid == c0)))
#&gt; [1] 39

# Cerrando por la derecha sale lo mismo que en mapclassify
qd &lt;- classIntervals(sid, n = 5, style = "quantile", intervalClosure = "right")
as.vector(table(findCols(qd)))
#&gt; [1] 24 27 11 19 19''',
      '''import geopandas as gpd, mapclassify as mc, numpy as np
sid = gpd.read_file("entrega/datos/cap1_nc.gpkg")["SID74"].to_numpy()

q = mc.Quantiles(sid, k=5)
print(np.bincount(q.yb, minlength=5))
#&gt; [24 27 11 19 19]

# Fisher-Jenks SÍ coincide con R
f = mc.FisherJenks(sid, k=5)
print(np.bincount(f.yb, minlength=5))
#&gt; [32 34 19 11  4]

# Head/tails NO: aquí son seis clases, y en classInt cinco
print(np.bincount(mc.HeadTailBreaks(sid).yb))
#&gt; [66 22  8  2  1  1]''')}

      <p>La consecuencia práctica es una regla de higiene: <strong>el esquema, el <em>k</em> y
        el programa forman parte del resultado</strong>, y un mapa que no los declara en su
        leyenda está incompleto. El módulo siguiente enseña cuánto cuesta callarlos.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 4 · El mismo dato, cinco mapas
# =====================================================================
_ESQ_CORTO_M4 = {"Intervalos iguales": "Iguales", "Cuantiles": "Cuantiles", "Fisher-Jenks": "Fisher",
                 "Desviación estándar": "Desv. est."}
if set(m4["esquemas"]) != set(_ESQ_CORTO_M4) or {p["etiqueta_a"] for p in m4["pares"]} | \
        {p["etiqueta_b"] for p in m4["pares"]} != set(_ESQ_CORTO_M4):
    sys.exit("PARADO: la matriz del módulo 4 abrevia los nombres de los cuatro esquemas y ahora son otros")
_ARIA_DISCORDANCIA = (
    f"Matriz de {ent(m4['n_esquemas'])} por {ent(m4['n_esquemas'])}: cada fila y cada columna es un esquema "
    f"—{enumera(m4['esquemas'])}— y cada celda, el porcentaje de municipios que cambian de clase al pasar "
    "de uno al otro, entre "
    f"{n(m4['pct_min'], 1)} y {n(m4['pct_max'], 1)} %. Más oscura es más discordancia; la diagonal queda "
    "vacía y la pareja que más coincide lleva un borde naranja. El segundo botón la cambia por seis barras "
    "horizontales ordenadas de mayor a menor, con el nombre de cada pareja. La lectura da la pareja más y "
    f"menos discordante, cuántos municipios quedan en la misma clase con los {ent(m4['n_esquemas'])} "
    "esquemas y cuántos caen en la clase más alta con cada uno.")
_pares = "".join(fila_rotulo(f"{p['etiqueta_a']} vs. {p['etiqueta_b']}", n(p["pct_cambian"], 5) + " %")
                 for p in sorted(m4["pares"], key=lambda z: -z["pct_cambian"]))
_alta = " / ".join(ent(v) for v in m4["n_en_clase_alta"])
_mv = m4["municipio_volatil"]
_ht4 = m4["headtails"]
if not (len(m4["n_en_clase_alta"]) == m4["n_esquemas"] == len(m4["esquemas"]) and m4["n_esquemas"] == 4
        and len(set(_mv["clases"])) == m4["n_clases_distintas_max"] == 4
        and m4["estables_por_clase"][0] + m4["estables_por_clase"][-1] == m4["n_estables"]
        and m4["estables_por_clase"][-1] == 1 and _ht4["n_clases"] == 2
        and _ht4["tam"] == _HTP["classint_desercion"]):
    sys.exit("PARADO: la prosa del módulo 4 sobre los estables, el municipio volátil o Head/tails ya no vale")
MOD4 = cabecera(
    4, "El mismo dato, cinco mapas", "One dataset, five maps",
    "Medir cuántas unidades cambian de clase al cambiar de esquema, y ver que elegir el mapa es una decisión de modelado."
) + f"""      <p>El módulo anterior mostró que los esquemas dan particiones distintas. Ahora hay que
        ponerle un número a «distintas»: «el mapa cambia» es una impresión, y un porcentaje de municipios
        que cambian de clase se puede comparar entre parejas de esquemas.</p>

      <p>Se toma la deserción de los {firma(ent(m4['n']))} municipios con dato, se fija
        <em>k</em> = {m4['k']} y se clasifica con los {ent(m4['n_esquemas'])} esquemas que con ese
        <em>k</em> entregan {m4['k']} clases. Después se cuenta, para cada pareja, qué porcentaje
        de municipios recibe una clase distinta. Head/tails queda fuera de la cuenta: con
        <code>classInt</code> da {ent(_ht4['n_clases'])} clases, y la «clase 2» de un mapa de
        {ent(_ht4['n_clases'])} no es la «clase 2» de uno de {m4['k']}. Va aparte, al final.</p>

      <div class="table-wrapper">
        {TABLA_ROTULOS}
          <caption>Municipios que cambian de clase entre esquemas (k = {m4['k']}, n = {ent(m4['n'])}).</caption>
          <thead><tr>{cab_rotulo('Pareja de esquemas')}
            <th scope="col">Cambian de clase</th></tr></thead>
          <tbody>
{_pares}          </tbody>
        </table>
      </div>

      <div class="key-insight">
        <p style="margin:0;">Entre {m4['par_mas_discordante']['etiqueta_a'].lower()} y
        {m4['par_mas_discordante']['etiqueta_b'].lower()} cambian de clase el
        {firma(n(m4['pct_max'], 5), ' %')} de los municipios. Solo
        {firma(ent(m4['n_estables']))} de {ent(m4['n'])} —el
        {firma(n(m4['pct_estables'], 5), ' %')}— reciben la misma clase en los
        {ent(m4['n_esquemas'])} esquemas, y {ent(m4['estables_por_clase'][0])} de ellos la
        comparten en la clase más baja. Los esquemas coinciden en quién tiene poca deserción; en la
        clase más alta solo coinciden en {ent(m4['estables_por_clase'][-1])} municipio.</p>
      </div>

      <p>Y el dato que cierra el argumento: <strong>cuántos municipios acaban en la clase más
        alta</strong>, la que un mapa de alarma pintaría de rojo. Según el esquema, son
        {firma(_alta)} ({enumera(m4['esquemas'])}). El mismo país, la misma variable, el mismo
        número de clases: de {ent(min(m4['n_en_clase_alta']))} municipio en alerta a
        {ent(max(m4['n_en_clase_alta']))}.</p>

      <p>Un caso concreto: {firma(_mv['municipio'])} ({_mv['depto']}), con una deserción de
        {firma(n(_mv['desercion'], 2), ' %')}, recibe las clases
        {firma(", ".join(str(c) for c in _mv['clases']))}, en el mismo orden: una distinta con cada
        esquema. Les pasa lo mismo a {firma(ent(m4['n_con_clases_distintas_max']))} municipios, y
        en {firma(ent(m4['n_con_rango_max']))} la clase más baja y la más alta que reciben distan
        {ent(m4['rango_max'])} escalones.</p>

{sim('cap3-discordancia', 'La matriz de discordancia',
     'Cada celda es una pareja de esquemas y su número, el porcentaje de municipios que cambian de clase al '
     'pasar de uno al otro; más oscura, más discordancia. La pareja que más coincide va con un borde naranja. '
     'El otro botón ordena las seis parejas en barras.', 320, aria=_ARIA_DISCORDANCIA)}

{mapa_html('cap3-desercion', 'Colombia · deserción escolar municipal bajo los cinco esquemas', controles=True)}

      <p>Al conmutar el esquema en el mapa, el norte del país cambia de aspecto. La quinta vista es Head/tails, con
        sus {ent(_ht4['n_clases'])} clases partidas en la media, {n(_ht4['corte'], 2)} %: la oscura
        tiene {firma(ent(_ht4['tam'][-1]))} municipios, el {n(_ht4['pct_alta'], 1)} % del país, y
        significa «por encima de la media», no «entre los peores».</p>

      <p>No son cinco versiones de un mapa: son cinco respuestas a preguntas distintas —qué
        valores están lejos en la escala, quién está en el quinto más alto, dónde hay un salto, a
        cuántas desviaciones de la media, quién la supera— y cada una deja fuera lo que contestan las
        otras. Por eso el capítulo insiste en que
        <strong>elegir el mapa es una decisión de modelado, no de presentación</strong>, y en
        que la honestidad no consiste en elegir bien sino en <em>declarar</em> lo que se eligió
        —y, cuando importa, publicar el mapa junto a su sensibilidad—.</p>

{nota_datos(
    f"Los dos bloques de abajo leen {enlace_datos('clases')}: el código de cada uno de los "
    f"{ent(EX['clases']['filas'])} municipios con deserción y la clase que recibe con cada esquema, con "
    f"<em>k</em> = {m4['k']}. Las clases las calculó <code>classInt</code>, en R, sobre la deserción del "
    f"archivo del módulo 1 y con el código del módulo 3; el bloque solo las compara. {FRASE_TERCEROS} "
    f"{ATRIB_MEN}; los municipios son {ATRIB_DANE}.", varios=False)}{tabs('La matriz de discordancia',
      '''d &lt;- read.csv("entrega/datos/cap3_desercion_clases.csv",
              colClasses = c(divipola = "character"))
cl &lt;- d[, c("clase_equal", "clase_quantile", "clase_fisher", "clase_sd")]

# Antes de comparar: ¿tienen todos cinco clases?
sapply(cl, max)
#&gt;    clase_equal clase_quantile   clase_fisher       clase_sd
#&gt;              5              5              5              5
max(d$clase_headtails)      # head/tails no: por eso queda fuera
#&gt; [1] 2

# Cuántos municipios reciben la MISMA clase en los cuatro
sum(apply(cl, 1, function(v) length(unique(v)) == 1))
#&gt; [1] 225

# Y cuántos van a la clase más alta según el esquema
sapply(cl, function(v) sum(v == 5))
#&gt;    clase_equal clase_quantile   clase_fisher       clase_sd
#&gt;              2            225             48              1''',
      '''import pandas as pd, numpy as np
d = pd.read_csv("entrega/datos/cap3_desercion_clases.csv", dtype={"divipola": str})
cols = ["clase_equal", "clase_quantile", "clase_fisher", "clase_sd"]
cl = d[cols].to_numpy()

# Antes de comparar: ¿tienen todos cinco clases? Head/tails, no
print([int(d[c].max()) for c in cols], int(d["clase_headtails"].max()))
#&gt; [5, 5, 5, 5] 2

print(int((cl.max(axis=1) == cl.min(axis=1)).sum()))
#&gt; 225

print([int((d[c] == 5).sum()) for c in cols])
#&gt; [2, 225, 48, 1]''')}
""" + CIERRE


# =====================================================================
# MÓDULO 5 · Color
# =====================================================================
# La columna «Deuteranopía» de la tabla y todas las cifras de la prosa leen
# `simulaciones[0]`: que sea de verdad la deuteranopía no se supone.
if m5["tipos"][0] != "deuteranopia" or any(p["simulaciones"][0]["tipo"] != "deuteranopia"
                                           for p in m5["paletas"]):
    sys.exit("PARADO: el módulo 5 lee la deuteranopía en simulaciones[0] y ahí hay otra cosa")
_P5 = {p["id"]: p for p in m5["paletas"]}
# Siete columnas no caben en la caja del texto por debajo de unos 1 200 px de
# pantalla: la tabla se desplaza, y la columna de la paleta se queda pegada a
# la izquierda para que al llegar a «En gris» se sepa de qué fila se lee. Es
# la receta de la tabla ancha del módulo 9 del capítulo 4: `width:100%` anula
# el `max-content` de la plantilla en el teléfono, y `overflow:visible` deja
# que el `sticky` se agarre al envoltorio que desplaza.
#
# El suelo es `min-content` y no los 44rem del capítulo 4: la rejilla de
# siete columnas pide ella sola unos 46rem (646 px en el teléfono), así que
# 44rem nunca mandaba, y dejaba el bloque de la tabla 30 px más estrecho que
# su rejilla. Eso no se veía hasta que el pie de tabla pasó a quedarse fijo
# al desplazar: un `sticky` no sale de su bloque, y el pie se quedaba 30 px
# corto al llegar a «Recorrido de L*». Con `min-content` la rejilla mide lo
# mismo que antes a cualquier ancho y el bloque la contiene.
def fila_fija(*celdas):
    return fila(*celdas).replace('<th scope="row">',
                                 '<th scope="row" style="position:sticky; left:0; z-index:1;">', 1)


_pal = "".join(fila_fija(p["id"], p["tipo"], n(p["dpar_normal"], 3),
                    n(p["simulaciones"][0]["dpar"], 3),
                    n(p["simulaciones"][0]["caida_pct"], 2) + "&nbsp;%",
                    n(p["gris"]["dpar"], 3),
                    n(p["rango_luminosidad"], 2))
               for p in m5["paletas"])
_rv = m5["rojo_verde"]
_os = m5["orden_set1"]
_set1, _dark2, _rdylgn = _P5["Set1"], _P5["Dark2"], _P5["RdYlGn"]
_ylorrd, _blues, _rdbu = _P5["YlOrRd"], _P5["Blues"], _P5["RdBu"]
_par_rg = _rdylgn["simulaciones"][0]["par"]
_suelo = m5["suelo_secuenciales"]
_NOMBRE_VISTA = {"deuteranopia": "deuteranopía", "protanopia": "protanopía",
                 "tritanopia": "tritanopía", "gris": "en gris"}
_ARIA_PALETAS = (
    f"Gráfico de barras agrupadas: para cada una de las {len(m5['paletas'])} paletas "
    f"—{enumera(p['id'] for p in m5['paletas'])}—, la distancia de color ΔE entre sus dos clases más "
    "parecidas, con el eje desde cero: en verde con visión normal, y en naranja en la vista que elijan los "
    f"botones, {enumera((_NOMBRE_VISTA[v['vista']] for v in m5['vistas']), 'o')}. Cuanto más baja la "
    "naranja respecto a la verde, más se confunden esas dos clases. La lectura da la paleta que más cae y "
    "su familia, la secuencial más baja y cuánto cae, bajo deuteranopía, un rojo y un verde de la misma "
    "luminosidad. Encima del gráfico, una tira de colores por paleta, con visión normal y en la vista "
    "elegida, y las dos clases más parecidas marcadas con un anillo.")
# La prosa dice «bajo protanopía» del suelo de las secuenciales, y nombra a
# Blues: si R elige otra vista u otra paleta, la frase miente.
if _suelo["tipo"] != "protanopia" or _suelo["id"] != "Blues":
    sys.exit(f"PARADO: el suelo de las secuenciales es ahora {_suelo['id']} bajo {_suelo['tipo']}, "
             "y la prosa del módulo 5 dice Blues bajo protanopía")
# «Las únicas que aguantan en gris», y bajo daltonismo NO son las que más conservan (T1.4): las no
# secuenciales que quedan por encima de la secuencial más baja, vista a vista, salen de R.
_V5 = {v["vista"]: v for v in m5["vistas"]}
_prot = _V5["protanopia"]
if (_V5["gris"]["otras_por_encima"] or _prot["peor"] != "Set1"
        or "Set1" not in {o["id"] for o in _prot["otras_por_encima"]}
        or any(max(m5["paletas"], key=lambda p: p["simulaciones"][i]["dpar"])["id"] != "RdBu"
               for i in range(len(m5["tipos"])))):
    sys.exit("PARADO: el módulo 5 dice que en gris solo aguantan las secuenciales, que Set1 cae y sigue por "
             "encima de Blues bajo protanopía, y que RdBu es la que más conserva con daltonismo")
MOD5 = cabecera(
    5, "Color", "Colour in thematic mapping",
    "Elegir la familia de paleta que corresponde al dato, y medir —no suponer— si sobrevive al daltonismo."
) + f"""      <p>Con la variable elegida y el esquema declarado, falta el color. El color de un mapa no es
        decoración: es el eje que el lector usa para leer el dato. Hay tres familias y elegir la que no toca
        desinforma con eficacia.</p>

      <ul>
        <li><strong>Secuencial</strong> <span data-afirma="c3-m5-01">para variables ordenadas sin punto medio natural
          (densidad, tasa, conteo): una rampa de claro a oscuro
          <cite class="cita" data-ref="neuwirth2002rcolorbrewer"></cite></span>.</li>
        <li><strong>Divergente</strong> <span data-afirma="c3-m5-02">cuando hay un punto medio con significado (la media,
          el cero, un objetivo): dos rampas que salen de un centro neutro
          <cite class="cita" data-ref="neuwirth2002rcolorbrewer"></cite></span>.</li>
        <li><strong>Cualitativa</strong> <span data-afirma="c3-m5-03">para categorías sin orden
          <cite class="cita" data-ref="neuwirth2002rcolorbrewer"></cite></span>: matices distintos y
          luminosidad parecida.</li>
      </ul>

      <p>Las paletas de este capítulo salen de <strong>ColorBrewer</strong>, <span data-afirma="c3-m5-04">el sitio de
        Cynthia Brewer, Mark Harrower y la Pennsylvania State University, que se presenta como «color advice for
        cartography» <cite class="cita" data-ref="brewer-colorbrewer2"></cite></span>. <span data-afirma="c3-m5-05">El
        paquete <code>RColorBrewer</code>, que las lleva a R, las clasifica justo en esas tres familias: secuenciales,
        divergentes y cualitativas <cite class="cita" data-ref="neuwirth2002rcolorbrewer"></cite></span>.</p>

      <p>La primera trampa es usar una divergente para un dato sin centro: el mapa inventa un
        punto de inflexión que el dato no tiene. Y la segunda trampa, menos conocida, es
        suponer que una paleta que se ve bien se ve bien <em>para todo el mundo</em>.
        <span data-afirma="c3-m5-06">Cerca de 1 de cada 12 hombres tiene alguna deficiencia de la visión del color
        <cite class="cita" data-ref="nei-color-blindness"></cite></span>, así que eso hay que medirlo.</p>

      <p>Se mide con la <strong>distancia perceptual entre las dos clases más parecidas</strong>
        de la paleta, en CIELAB: una paleta no se rompe cuando «se ve rara», se rompe cuando dos
        de sus clases dejan de distinguirse. Y son dos clases <em>cualesquiera</em>, no solo las
        vecinas en la leyenda. Leer un coropleto es buscar el color de cada polígono en la
        leyenda, así que cada clase tiene que distinguirse de todas las demás; y en una
        cualitativa el orden de la leyenda ni siquiera significa nada. Medida solo entre
        vecinas, Set1 daría entre {firma(n(_os['contiguas_min']))} y
        {firma(n(_os['contiguas_max']))} según en cuál de sus {ent(_os['n_ordenes'])} órdenes
        posibles se listaran sus cinco colores —{n(_os['contiguas_brewer'])} en el de
        ColorBrewer—. La distancia entre las dos más parecidas es la del peor de esos órdenes, y
        no depende de ninguno.</p>

      <p><span data-afirma="c3-m5-07">CIELAB describe cada color con tres números: <strong>L*</strong>, la
        luminosidad, que va de 0 a 100, y dos ejes de color, uno de verde a rojo y otro de azul a
        amarillo <cite class="cita" data-ref="ihaka2005colorspace"></cite></span>. La distancia entre dos colores es la
        euclídea entre sus tres números —la que la tabla llama <strong>ΔE</strong>—: cuanto mayor, más se
        distinguen. El capítulo simula tres tipos de daltonismo, que <span data-afirma="c3-m5-08">la ayuda de
        <code>colorspace</code> describe por el tipo de cono defectuoso: la <strong>deuteranopía</strong> (conos del
        verde), la <strong>protanopía</strong> (conos del rojo) y la <strong>tritanopía</strong> (conos del azul)
        <cite class="cita" data-ref="ihaka2005colorspace"></cite></span>.
        Con la deuteranopía el rojo se confunde con el verde, como se mide más abajo. La tabla da esa distancia con visión normal, bajo deuteranopía y <strong>en gris</strong>, que es la
        paleta fotocopiada en blanco y negro: un gris conserva la L* del color y pierde los
        otros dos ejes, así que en gris dos clases solo se distinguen por su claro-oscuro. La
        última columna es cuánta L* recorre cada paleta, de su clase más clara a la más
        oscura.</p>

      <div class="table-wrapper">
        <table style="position:relative; overflow:visible; width:100%; min-width:min-content;">
          <caption>Distancia perceptual entre las dos clases más parecidas de cada paleta (ΔE en CIELAB), k = 5.</caption>
          <thead><tr><th scope="col" style="position:sticky; left:0; z-index:2;">Paleta</th><th scope="col">Familia</th>
            <th scope="col">Normal</th><th scope="col">Deuteranopía</th>
            <th scope="col">Caída</th><th scope="col">En gris</th>
            <th scope="col">Recorrido de L*</th></tr></thead>
          <tbody>
{_pal}          </tbody>
        </table>
      </div>

      <div class="key-insight">
        <p style="margin:0;">En gris solo queda el claro-oscuro, y solo las
        <strong>secuenciales</strong> lo recorren <strong>en un único sentido</strong>, de la
        primera clase a la última. Por eso son las únicas que aguantan <strong>en gris</strong>.
        Con daltonismo la cuenta es otra: las que más caen son las <strong>cualitativas</strong>,
        que casi no recorren luminosidad, y con ellas, bajo deuteranopía y protanopía,
        <strong>RdYlGn</strong>, una divergente cuyos dos brazos solo se distinguen por el matiz, rojo
        o verde; pero la que más distancia conserva
        no es una secuencial, es RdBu.</p>
      </div>

      <p>La tabla lo dice con cifras. En gris, la peor secuencial conserva
        {firma(n(m5['gris_secuenciales_min']), ' ΔE')} y todas las demás paletas quedan entre
        {n(m5['gris_otras_min'])} y {firma(n(m5['gris_otras_max']))}. Bajo deuteranopía, las
        dos cualitativas —Set1 recorre {n(_set1['rango_luminosidad'])} puntos de L*, y Dark2
        {n(_dark2['rango_luminosidad'])}— bajan a {firma(n(_set1['simulaciones'][0]['dpar']))}
        y {firma(n(_dark2['simulaciones'][0]['dpar']))}. RdYlGn baja a
        {firma(n(_rdylgn['simulaciones'][0]['dpar']))}, y el par que pierde es el de sus clases
        {ent(_par_rg[0])} y {ent(_par_rg[1])}: una a cada lado del centro, con casi la misma
        luminosidad, y distintas solo en ese rojo y ese verde.</p>

      <p>Que una secuencial aguante en gris no quiere decir que no pierda nada. YlOrRd pierde el
        {firma(n(_ylorrd['simulaciones'][0]['caida_pct']), ' %')} bajo deuteranopía, porque su
        amarillo-naranja-rojo es justo el matiz que la deuteranopía confunde. Pero se queda en
        {firma(n(_ylorrd['simulaciones'][0]['dpar']))}, casi lo mismo que Blues con visión normal
        ({n(_blues['dpar_normal'])}): lo que conserva es su rampa de claro a oscuro. Y no toda
        divergente se hunde: RdBu va del rojo al azul, un eje que la deuteranopía no toca, y
        aguanta ({n(_rdbu['simulaciones'][0]['dpar'])} frente a {n(_rdbu['dpar_normal'])} con
        visión normal). En gris, en cambio, cae a {firma(n(_rdbu['gris']['dpar']))} como las
        otras dos divergentes, porque la luminosidad de una divergente dice cuán lejos del centro
        está una clase, no de qué lado.</p>

      <p>El caso extremo se construye a propósito: un rojo y un verde <strong>a la misma
        luminosidad</strong> (L* = {n(_rv['luminosidad'][0], 2)} y
        {n(_rv['luminosidad'][1], 2)}). Con visión normal distan
        {firma(n(_rv['dE_normal'], 5), ' ΔE')}; bajo deuteranopía,
        {firma(n(_rv['dE_deuteranopia'], 5), ' ΔE')}. Un
        {firma(n(_rv['caida_pct'], 5), ' %')} menos: dejan de ser dos colores.</p>

{sim('cap3-paletas', 'Las paletas bajo los tres tipos de daltonismo, y en gris',
     'Elige la vista. Cada par de barras es una paleta: en verde, la distancia entre sus dos clases más parecidas con visión normal; en naranja, la misma distancia en la vista elegida.', 300,
     aria=_ARIA_PALETAS)}

      <p>En las cuatro vistas, la que más cae es siempre una cualitativa, y ninguna
        secuencial baja de {firma(n(_suelo['dpar']), ' ΔE')}, que es lo que le queda a Blues bajo
        protanopía. Pero caer más no es quedar más abajo. En esa misma vista Set1 pierde el
        {n(_prot['peor_caida_pct'], 1)} % y aun así conserva {firma(n(_prot['peor_dpar']))}, algo
        más que Blues, que partía de mucho menos. Para saber si dos clases se distinguen cuenta la
        distancia que queda, no la que se perdió.</p>

      <div class="tip-box">
        <h4>El conmutador vale para todos los mapas de la página</h4>
        <p style="margin-bottom:0;">Los botones de abajo no simulan el daltonismo en este
        simulador: lo simulan <strong>en el motor de mapas</strong>. Con él conmutado,
        cualquier mapa de este capítulo se ve como lo vería
        un lector con esa visión. <span data-afirma="c3-m5-09">La simulación es la de
        <cite class="cita" data-ref="machado2009physiologically" data-loc="§4.2; §4.3" data-modo="narrativa"></cite>, la que
        calcula <code>colorspace</code> en R <cite class="cita" data-ref="ihaka2005colorspace"></cite></span>, y el
        capítulo trae {firma(ent(m5['n_comparaciones_cvd']))}
        anclas para comprobar que las dos implementaciones coinciden color a color.</p>
      </div>

      <p>Dos precisiones sobre esa simulación. <span data-afirma="c3-m5-10">El artículo dice que su modelo de
        dicromacía no está pensado para la tritanopía, que considera por lo general una condición adquirida y no
        heredada <cite class="cita" data-ref="machado2009physiologically" data-loc="§4.2.1"></cite></span>; el botón
        de tritanopía es, entonces, lo que calcula la función <code>tritan()</code> de <code>colorspace</code>, y se
        lee como una simulación y no como un resultado del artículo. <span data-afirma="c3-m5-11">Y desde la versión
        2.1-0 de <code>colorspace</code> la transformación se aplica por defecto sobre RGB lineal
        (<code>linear = TRUE</code>), porque el artículo supone implícitamente ese espacio
        <cite class="cita" data-ref="ihaka2005colorspace"></cite></span>: el bloque de Python de más abajo hace lo
        mismo, con la gamma de sRGB deshecha antes de aplicar la matriz y vuelta a poner después.</p>

      <p>Y para ver cómo se sienten, el mismo dato de deserción municipal en cinco clases de cuantiles,
        con una secuencial y con una divergente. YlOrRd es la secuencial de la tabla y RdYlGn la
        divergente que se hunde. El dato no tiene un centro con significado, de modo que la divergente
        inventa uno, y bajo deuteranopía su par más parecido cae a
        {firma(n(_rdylgn['simulaciones'][0]['dpar'], 1), ' ΔE')}, frente a los
        {n(_ylorrd['simulaciones'][0]['dpar'], 1)} de YlOrRd. Elige una paleta, y después una vista con
        los botones de más abajo.</p>

{mapa_html('cap3-paleta-mapa', 'Colombia · deserción escolar con una paleta secuencial y con una divergente', controles=True)}

      <div class="geomapa-controles" id="cap3-ctrl-cvd">
        <button type="button" class="geomapa-boton activo" aria-pressed="true" data-cvd="">Visión normal</button>
        <button type="button" class="geomapa-boton" aria-pressed="false" data-cvd="deuteranopia">Deuteranopía</button>
        <button type="button" class="geomapa-boton" aria-pressed="false" data-cvd="protanopia">Protanopía</button>
        <button type="button" class="geomapa-boton" aria-pressed="false" data-cvd="tritanopia">Tritanopía</button>
      </div>

      <p>Tres reglas prácticas para cerrar. Si el dato es ordenado, una secuencial: es la única
        familia que se lee también en gris, y en ninguna vista su par más parecido baja de
        {n(min(v['secuencial_min_dpar'] for v in m5['vistas']), 1)} ΔE. Si hace falta una divergente, que sus dos brazos no sean
        rojo y verde —RdBu, no RdYlGn—, y si el mapa va a imprimirse en gris, sus
        dos lados se confunden. Y el matiz no debe ser el único portador de información: si
        el mapa deja de leerse al conmutar el botón de arriba, el mapa está mal, no el
        lector.</p>

{tabs('Medir si una paleta sobrevive',
      '''library(colorspace); library(RColorBrewer)

# Todas las clases contra todas: dist() da la distancia de cada par
dpar  &lt;- function(hex) min(dist(as(hex2RGB(hex), "LAB")@coords))
# En gris solo queda L*, la primera columna de CIELAB
dgris &lt;- function(hex) min(dist(as(hex2RGB(hex), "LAB")@coords[, 1]))

p &lt;- brewer.pal(5, "Set1")
round(dpar(p), 3)
#&gt; [1] 39.321
round(dpar(deutan(p, severity = 1)), 3)
#&gt; [1] 9.546
round(dgris(p), 3)
#&gt; [1] 2.248''',
      '''import numpy as np

def a_rgb(hexes):
    return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in hexes]) / 255.0

def lineal(u):           # sRGB con gamma -&gt; sRGB lineal
    return np.where(u &lt;= 0.04045, u / 12.92, ((u + 0.055) / 1.055) ** 2.4)

def con_gamma(u):        # y de vuelta
    return np.where(u &lt;= 0.0031308, u * 12.92, 1.055 * np.power(u, 1 / 2.4) - 0.055)

def a_lab(hexes):        # sRGB lineal -&gt; XYZ (blanco D65) -&gt; CIELAB
    xyz = lineal(a_rgb(hexes)) @ np.array([[0.4124564, 0.3575761, 0.1804375],
                                          [0.2126729, 0.7151522, 0.0721750],
                                          [0.0193339, 0.1191920, 0.9503041]]).T
    t = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(t &gt; (6 / 29) ** 3, np.cbrt(t), t / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.column_stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]),
                            200 * (f[:, 1] - f[:, 2])])

def dpar(lab):           # la menor distancia entre dos clases cualesquiera
    d = np.sqrt(((lab[:, None, :] - lab[None, :, :]) ** 2).sum(axis=2))
    return d[np.triu_indices(len(lab), k=1)].min()

# Deuteranopía con severidad 1, sobre sRGB lineal: la matriz que usa
# colorspace::deutan(severity = 1) (el auditor del capítulo compara las dos
# implementaciones color a color)
DEUTAN = np.array([[0.367322, 0.860646, -0.227968],
                   [0.280085, 0.672501, 0.047413],
                   [-0.011820, 0.042940, 0.968881]])

def deutan(hexes):
    rgb = np.clip(con_gamma(np.clip(lineal(a_rgb(hexes)) @ DEUTAN.T, 0, 1)), 0, 1)
    return ["#%02X%02X%02X" % tuple(int(round(c * 255)) for c in fila) for fila in rgb]

p = ["#E41A1C", "#377EB8", "#4DAF4A", "#984EA3", "#FF7F00"]    # Set1, k = 5
print(round(dpar(a_lab(p)), 3))
#&gt; 39.321
print(round(dpar(a_lab(deutan(p))), 3))
#&gt; 9.546
print(round(dpar(a_lab(p)[:, :1]), 3))     # en gris solo queda L*
#&gt; 2.248''')}

      <p>La función es una línea porque <code>dist()</code> ya calcula la distancia de cada
        clase con todas las demás, y basta con quedarse con la menor. Para el gris no hace falta
        convertir ningún color: se le pasa a <code>dist()</code> solo la primera columna, la L*.
        Las tres cifras son las de la fila de Set1 en la tabla. El bloque de Python no importa ningún paquete de
        color: escribe a mano lo que en R pone <code>colorspace</code> —el paso de sRGB a CIELAB y la matriz de la
        deuteranopía—, y las dos implementaciones dan las mismas tres cifras.</p>

{quiz_html('cap3-trampas', f'{_EN_LETRA[_N_Q["cap3-trampas"]].capitalize()} trampas de mapa',
           f'{_EN_LETRA[_N_Q["cap3-trampas"]].capitalize()} trampas sobre los módulos {_tramos(_cubre("cap3-trampas"))}.')}
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 6 · tmap
# =====================================================================
_dfT, _dfG, _dfP = m6["defecto"]["tmap"], m6["defecto"]["ggplot2"], m6["defecto"]["geopandas"]
_ggq = m6["ggplot2_cuantiles"]
if not (_dfT["estilo"] == "pretty" and _dfT["n_clases_desercion"] != _dfT["n"] and m6["codigo_tmap3"]["corre"]
        and _dfP["scheme"] == "None" and _ggq["tam"] == m3["programas"]["cuantiles_derecha"]["desercion"]):
    sys.exit("PARADO: lo que el módulo 6 dice que hacen tmap, ggplot2 y GeoPandas por defecto ya no es lo medido")
_DPY = m6["desercion_py"]
_DES_CAPA = next(c for c in M["municipios"]["capas"] if c["id"] == "desercion")
_DC_CAPA = next(c for c in M["municipios"]["capas"] if c["id"] == "des_cambian")
_VDES = {v["estilo"]: v for v in _DES_CAPA["vistas"]}
if not (_DPY["tam_python"] == _ggq["tam"] and _DPY["tam_tmap"] == _VDES["quantile"]["tam"]
        and _DPY["tam_python"] == _VDES["quantile_python"]["tam"] and 0 < _DPY["n_cambian"] < 0.1 * _DPY["n_con_dato"]
        and _DPY["tam_tmap"] != _DPY["tam_python"]
        and len(_DPY["cambian"]) == _DPY["n_cambian"] == _DPY["empates"]["n_exactos"]
        and all(x["clase_tmap"] == x["clase_python"] + 1 for x in _DPY["cambian"])
        and _DPY["empates"]["n_por_ruido"] > 0):
    sys.exit("PARADO: el módulo 6 dice que tmap y los otros dos dan casi el mismo coropleto de la deserción, con "
             "algunas clases distintas, que cambian los empatados exactamente en un corte y que otros quedan a 1e-15 de él, "
             "y `m6.desercion_py` ya no lo sostiene")
# Los que valen casi un corte y NO cambian (R2 · V-18): el corte de classInt trae ruido de coma flotante.
_RUIDO = next(c for c in _DPY["empates"]["cortes"] if c["n_en_el_corte"] > c["n_exactos"])
MOD6 = cabecera(
    6, "La gramática del mapa temático", "tmap and the grammar of maps",
    "Escribir mapas con una gramática por capas en R y en Python, y reconocer qué versión de tmap se está leyendo."
) + f"""      <p>Los módulos anteriores trataron de decisiones: qué variable, qué regla de corte, qué color. Falta
        escribirlas. <span data-afirma="c3-m6-01"><code>tmap</code> se parece a <code>ggplot2</code> en que
        compone el mapa sumando elementos con un <code>+</code>, aunque es independiente de él e incompatible con él
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§8.5"></cite></span>. Es una
        gramática por capas, y cada decisión del capítulo tiene en ella su propia ranura explícita —la variable, la
        escala de clases, la paleta, la leyenda—. En el bloque de más abajo
        cada término hace una sola cosa. <code>tm_shape()</code> dice qué capa se dibuja; <code>tm_polygons()</code>,
        cómo se pinta cada polígono, y su argumento <code>fill=</code> nombra la variable que da el color;
        <code>tm_scale_intervals()</code> es el esquema de clases, con su <code>n</code> y su paleta;
        <code>tm_legend()</code> pone el título de la leyenda; y <code>tm_layout()</code> compone la página, y aquí
        solo le quita el marco. Lo que no se escribe en ninguno de esos términos lo decide el paquete, y la última
        fila de la tabla de abajo da lo que decide cada uno.</p>

      <div class="warning-box">
        <h4>La versión importa: la 4 cambió la manera de escribir el mapa</h4>
        <p style="margin-bottom:0;">Este material usa <strong>tmap {m6['version_tmap']}</strong>.
        <span data-afirma="c3-m6-02">La versión 4 cambió la API respecto de la 3: es una versión mayor, reescrita desde
        cero <cite class="cita" data-ref="tennekes2014tmap"></cite></span>. La estética va en
        <code>fill=</code> y la clasificación en un objeto <code>tm_scale_*()</code>, donde
        antes había <code>col=</code> y <code>style=</code>. <span data-afirma="c3-m6-03">Según las notas de la versión, todo el código
        escrito para la 3 debería seguir funcionando, y la 4 añade mensajes para facilitar la migración
        <cite class="cita" data-ref="tennekes2014tmap"></cite></span>. Aquí el código antiguo
        <strong>todavía se ejecuta</strong>: tmap 4 lo reconoce, dibuja el mapa y avisa de lo que
        hay que cambiar. Un coropleto escrito a la manera antigua (<code>col=</code>,
        <code>style=</code>) deja {ent(m6['codigo_tmap3']['n_mensajes'])} mensajes; el primero empieza por
        «{m6['codigo_tmap3']['primer_aviso']}». Son la guía de migración, y conviene leerlos en vez
        de silenciarlos.</p>
      </div>

      <p>El código de abajo dibuja <strong>casi</strong> el mismo coropleto de tres formas: en la pestaña
        de R, con la gramática de <code>tmap</code> y con <code>ggplot2</code> —<span data-afirma="c3-m6-04">que
        también sabe dibujar objetos <code>sf</code>, con una geometría <code>geom_sf</code> desarrollada a la par que el
        paquete <code>sf</code> <cite class="cita" data-ref="pebesma2023spatial" data-loc="§8.4"></cite></span>—; en la de Python, con GeoPandas. Los tres parten por los mismos
        cortes. Donde difieren es en el lado que cierran (módulo 3): <code>tmap</code> por la
        izquierda, y los otros dos por la derecha. Por eso no sale exactamente el mismo mapa:
        <code>tmap</code> deja {firma('/'.join(ent(t) for t in _DPY['tam_tmap']))} municipios en sus cinco
        clases, y <code>ggplot2</code> y GeoPandas, {firma('/'.join(ent(t) for t in _DPY['tam_python']))};
        cambian de clase {firma(ent(_DPY['n_cambian']))} de los {ent(_DPY['n_con_dato'])} municipios con
        dato. Es la discrepancia del módulo 3 a otra escala: cambian los que valen exactamente lo que un corte,
        y el mapa de más abajo los marca en su tercera vista. Otros {ent(_DPY['empates']['n_por_ruido'])}, con
        {n(_RUIDO['corte'], 2)} %, valen casi un corte y no cambian: el corte que calcula <code>classInt</code> es
        {_RUIDO['corte_completo']}, un poco por encima de {n(_RUIDO['corte'], 2)}, y los dos quedan en la misma clase con
        los dos cierres.</p>

{nota_datos(
    f"Los bloques de abajo leen {enlace_datos('municipios_poligonos')}, los límites de los "
    f"{ent(EX['municipios_poligonos']['filas'])} municipios del capítulo 2, y {enlace_datos('municipios_puntos')}, "
    "de donde sale la deserción. "
    f"{FRASE_TERCEROS} la deserción es del <strong>Ministerio de Educación Nacional</strong> (CC BY-SA 4.0) y los "
    f"límites municipales son {ATRIB_DANE}.")}{tabs('El mismo mapa con tmap 4, con ggplot2 y con GeoPandas',
      '''library(tmap); library(sf)

# Los polígonos son los del capítulo 2; la deserción viaja con los puntos del capítulo 1
pol    &lt;- st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)
des_df &lt;- st_drop_geometry(st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE))
mun    &lt;- merge(pol, des_df[, c("divipola", "desercion")], by = "divipola", all.x = TRUE)

tm_shape(mun) +
  tm_polygons(
    fill = "desercion",
    fill.scale = tm_scale_intervals(n = 5, style = "quantile",
                                    values = "brewer.yl_or_rd"),
    fill.legend = tm_legend(title = "Deserción (%)"),
    col = "white", lwd = 0.2) +
  tm_layout(frame = FALSE)

as.character(packageVersion("tmap"))
#&gt; [1] "4.2"

# Con ggplot2 los cortes se calculan aparte: su escala no sabe de
# cuantiles ni de Fisher-Jenks, solo recibe los cortes en `breaks=`
library(ggplot2); library(classInt)
des &lt;- mun$desercion[is.finite(mun$desercion)]
cortes &lt;- classIntervals(des, n = 5, style = "quantile")$brks

ggplot(mun) +
  geom_sf(aes(fill = desercion), colour = "white", linewidth = 0.1) +
  scale_fill_fermenter(palette = "YlOrRd", direction = 1,
                       breaks = cortes[2:5], na.value = "grey85") +
  labs(fill = "Deserción (%)") +
  theme_void()

round(cortes, 2)
#&gt; [1]  0.00  1.92  2.83  3.61  4.79 14.81''',
      '''import geopandas as gpd, mapclassify as mc

# Los polígonos son los del capítulo 2; la deserción viaja con los puntos del capítulo 1
mun = gpd.read_file("entrega/datos/cap2_municipios.gpkg")
des = gpd.read_file("entrega/datos/cap1_municipios.gpkg")[["divipola", "desercion"]]
mun = mun.merge(des, on="divipola", how="left")

mun.plot(column="desercion", scheme="quantiles", k=5,
         cmap="YlOrRd", edgecolor="white", linewidth=0.2,
         legend=True, legend_kwds={"title": "Deserción (%)"})

# Los cortes que usa por dentro: los mismos que en R
print(mc.Quantiles(mun["desercion"].dropna(), k=5).bins.round(2))
#&gt; [ 1.92  2.83  3.61  4.79 14.81]''')}

      <div class="table-wrapper">
        <table>
          <caption>La misma decisión, en los tres vocabularios.</caption>
          <thead><tr><th scope="col">Decisión</th><th scope="col">tmap 4</th>
            <th scope="col">ggplot2</th><th scope="col">GeoPandas</th></tr></thead>
          <tbody>
{fila("Qué variable", "<code>fill=</code>", "<code>aes(fill=)</code>", "<code>column=</code>")}{fila("Esquema de clases", "<code>tm_scale_intervals(style=)</code>", "cortes de <code>classIntervals(style=)</code>, en <code>breaks=</code>", "<code>scheme=</code>")}{fila("Número de clases", "<code>n=</code>", "cortes de <code>classIntervals(n=)</code>", "<code>k=</code>")}{fila("Paleta", "<code>values=</code>", "<code>scale_fill_fermenter(palette=)</code>", "<code>cmap=</code>")}{fila("Leyenda", "<code>tm_legend()</code>", "<code>labs(fill=)</code>", "<code>legend_kwds=</code>")}{fila("Si no se declara nada", f"clases «{_dfT['estilo']}», <code>n = {_dfT['n']}</code>", "rampa continua, sin clases", "rampa continua, sin clases")}          </tbody>
        </table>
      </div>

{mapa_html('cap3-tmap-mapa', 'Colombia · la deserción por cuantiles, con el intervalo cerrado por un lado o por el otro', controles=True)}

      <p>La última fila es la que importa: <strong>ninguno de los tres obliga a declarar el esquema
        ni el número de clases</strong>. Si no se dice nada, deciden ellos, y el mapa sale igual.
        <span data-afirma="c3-m6-05">Por defecto, <code>tmap</code> pide <code>n = {_dfT['n']}</code> con el estilo
        «{_dfT['estilo']}», que toma <em>n</em> como un número preferido, no exacto
        <cite class="cita" data-ref="tennekes2014tmap"></cite>, y busca cortes legibles, sin que su número
        coincida necesariamente con <em>n</em> <cite class="cita" data-ref="bivand2006classint"></cite></span>. Con la deserción dibuja
        {ent(_dfT['n_clases_desercion'])} clases, con cortes en
        {enumera(ent(c) for c in _dfT['cortes_desercion'])}. <span data-afirma="c3-m6-06">Las escalas «binned» de
        <code>ggplot2</code> piden por defecto cortes redondos (<code>nice.breaks = TRUE</code>), y eso puede dar otro
        número de cortes que el pedido <cite class="cita" data-ref="wickham2007ggplot2"></cite></span>:
        <code>scale_fill_fermenter()</code> sin
        <code>breaks=</code> también elige los suyos: {enumera(ent(c) for c in _dfG['cortes_desercion'])}.
        Y a GeoPandas le basta con <code>scheme=</code> para poner él <code>k = {_dfP['k']}</code>.
        Por eso hay que escribirlo siempre, en el código y en la leyenda: el problema del módulo 4
        empieza en un valor por defecto que nadie eligió.</p>

      <p>La misma tabla sirve para leer el mapa de otra persona, porque sus decisiones son las que el mapa
        calla. Ante un coropleto ajeno, hay cinco cosas que averiguar, y casi nunca vienen juntas:
        <strong>qué variable</strong> es y de qué tipo —un conteo, una media o una tasa, el módulo 2—;
        <strong>qué esquema y cuántas clases</strong>, que se leen en los cortes de la leyenda y no en su título;
        <strong>qué programa</strong> lo dibujó, porque de él depende el lado que cierra el intervalo (módulo 3);
        <strong>qué familia de color</strong> usa, y si el dato tiene el centro que una divergente supone (módulo 5);
        y <strong>qué unidades</strong> agrega, que es lo que tratan los módulos 8 y 9. Si el mapa no lo
        dice, no se puede repetir, y esa es la medida de cuánto se calló.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 7 · Más allá del coropleto
# =====================================================================
_ARIA_CARTO = (
    "Gráfico de barras: la correlación entre el área que cada departamento ocupa en el cartograma y su "
    f"valor, sobre un eje de 0 a 1, para los {len(m7['cartogramas'])} cartogramas, rotulados "
    f"{enumera(c['nombre'] for c in m7['cartogramas'])}: "
    + "; ".join(f"{c['nombre']}, {n(c['corr'], 3)}" for c in m7["cartogramas"]) + ". Los que llegan a 1 "
    "van en verde y el que no, en naranja. La lectura da las tres correlaciones y el error relativo máximo "
    f"del contiguo tras {ent(m7['barrido_contiguo'][-1]['itermax'])} iteraciones. El segundo botón cambia el "
    "gráfico por una línea que sigue al cartograma contiguo con "
    f"{enumera(ent(b['itermax']) for b in m7['barrido_contiguo'])} iteraciones: la correlación, en verde, "
    "y el error relativo máximo, en naranja discontinuo, sobre un segundo eje a la derecha.")
_ct = "".join(fila_rotulo(c["nombre"], c["origen"], n(c["corr"], 6), n(c["max_error_rel"], 5))
              for c in m7["cartogramas"])
_bc = " → ".join(f"{b['itermax']}: {n(b['corr'], 4)}" for b in m7["barrido_contiguo"])
# Lo que estanca al contiguo es una opción del paquete, no la contigüidad (T1.5): medido con las dos.
_pp = m7["prepare_contiguo"]
# R3 · T3.3: las cifras de los bloques de este módulo, medidas por R sobre el extracto (polígonos del capítulo 2)
# y sobre los polígonos completos con las operaciones del bloque (`extracto.cifras`).
_CE, _CC = EX["cifras"]["extracto"], EX["cifras"]["completo"]
if not (abs(_CC["r_contiguo_60"] - m7["cartogramas"][2]["corr"]) < 1e-8 and m7["cartogramas"][2]["itermax"] == 60
        and abs(_CE["r_olson"] - 1) < 1e-9 and round(_CE["r_sin_recorte"], 4) == round(_CC["r_sin_recorte"], 4)
        and round(_CE["bogota_est_pct"], 2) == round(_CC["bogota_est_pct"], 2)
        and round(_CE["bogota_area_pct"], 2) == round(_CC["bogota_area_pct"], 2)
        and round(_CE["bogota_olson_pct"], 2) == round(_CC["bogota_olson_pct"], 2)
        and round(_CE["r_contiguo_60"], 6) != round(_CC["r_contiguo_60"], 6)):
    sys.exit("PARADO: la nota del módulo 7 dice que con el extracto solo cambia el cartograma contiguo de 60 "
             "iteraciones, y `extracto.cifras` ya no lo sostiene")
_pn = {b["itermax"]: b for b in _pp["none"]}
_pa = {b["itermax"]: b for b in _pp["adjust"]}
_itp = m7["barrido_contiguo"][-1]["itermax"]
_itu = _pp["none"][-1]["itermax"]
_bogA = dict(zip(D["visto"]["m7"]["departamento"], D["visto"]["m7"]["area_pct_cont"]))["Bogotá, D.C."]
if not (_itp in _pn and _pn[_itp]["corr"] > 0.999 > 0.9 > _pa[_itu]["corr"]
        and "San Andrés" in _pn[_itu]["peor"] and _pn[_itu]["peor_razon_pct"] < 5
        and _bogA < _pp["bogota_est_pct"] / 3):
    sys.exit("PARADO: el módulo 7 dice que el contiguo se estanca por `prepare` y que sin él roza 1")
_hx, _dd7 = m7["hexbin"], m7["dot_density"]
# El Olson, con un factor común a todos los lados (R2 · C3-03): lo que dice la prosa de su tamaño sale de aquí.
_OL = m7["olson"]
if not (_OL["corr"] > 0.999999 and _OL["factor"] > 1 and _OL["area_pct_pais"] > 2 * _OL["area_pct_pais_sin_factor"]
        and sorted(_OL["par_solapado"]) == ["Bogotá, D.C.", "Cundinamarca"]):
    sys.exit("PARADO: el módulo 7 dice que el Olson, con un factor común, sigue siendo proporcional, ocupa más "
             "del doble del área que con Bogotá como referencia y solo se pisan Bogotá y Cundinamarca, y "
             "`m7.olson` ya no lo sostiene")
# En una lista, «Bogotá, D.C.» y «Archipiélago de San Andrés, Providencia y
# Santa Catalina» traen sus propias comas y su propia «y», y la enumeración
# se deshace al oído. Y en una frase, «Bogotá, D.C.» deja un doble punto al cerrarla («su valor de Bogotá, D.C..»).
# Se nombran corto; el dato no cambia. (R4 · fase 3, B12: antes vivía más abajo, en el bloque del módulo 7 de las
# descripciones; la prosa del módulo 7 la necesita antes.)
_CORTO = {"Bogotá, D.C.": "Bogotá",
          "Archipiélago de San Andrés, Providencia y Santa Catalina": "el archipiélago de San Andrés"}
_c = lambda d: _CORTO.get(d, d)
# El único par que se pisa en el dibujo (R2 · V-02): la prosa y la descripción lo nombran; no dicen «ningún par».
_MIN_DD = m7["dot_density"]["minimo"]
if not (_MIN_DD["n_bajo_valor"] >= _MIN_DD["n_anadidos"] > 0 and 2 * _MIN_DD["menor_n"] < m7["dot_density"]["por_punto"]):
    sys.exit("PARADO: el módulo 7 dice que el mapa pone al menos un punto por departamento y que el del menor vale más "
             "del doble de sus estudiantes; `m7.dot_density.minimo` ya no lo sostiene")
_PAR_OL = " y ".join(x.replace(", D.C.", "") for x in _OL["par_solapado"])
MOD7 = cabecera(
    7, "Más allá del coropleto", "Beyond the choropleth",
    "Conocer cuatro alternativas al coropleto y la propiedad exacta que juzga a cada una."
) + f"""      <p>Con todas las decisiones de la cadena declaradas, el coropleto conserva un sesgo estructural que no se
        arregla con ninguna paleta: <span data-afirma="c3-m7-01"><strong>pinta área, y el área no es la variable</strong>: con una variable extensiva,
        el color de cada polígono mezcla la cantidad con el tamaño del área
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§8.2"></cite></span>. Un municipio enorme
        y vacío ocupa más tinta que una ciudad entera, así que el mapa da más peso a las unidades grandes que a las
        pequeñas, valgan lo que valgan. Hay
        cuatro familias de respuesta, y cada una compra algo a cambio de algo.</p>

      <p>Se prueban sobre los {firma(ent(m7['n_departamentos']))} departamentos con el número
        de estudiantes de Saber 11 ({firma(ent(m7['total_estudiantes']))} en total: la fila {_F('con_municipio')} de la tabla de
        estudiantes del módulo 2, los que traen el código del municipio del colegio), una
        variable donde el departamento mayor tiene {firma(n(m7['simbolos']['razon_valor'], 2))}
        veces el valor del menor. Todas las áreas y las distancias de este módulo —las de los cartogramas, la
        separación entre puntos del dot density, el tamaño del hexágono— se miden en
        <strong>EPSG:{m7['crs_epsg']}</strong>, el sistema que el
        <a href="capitulo-2-crs-georreferenciacion.html">capítulo 2</a> fijó para el curso, cuya unidad es el metro.
        Es un conteo a propósito: los símbolos, los puntos y los cartogramas dibujan cantidades, y una cantidad es una
        variable extensiva (módulo 2). El coropleto de ese mismo conteo, el primer mapa del módulo, queda como
        referencia de lo que el módulo 2 desaconsejó.</p>

      <p>Y elegir una de las cuatro es elegir cómo se trata el dato, que es lo que el
        <a href="capitulo-1-datos-espaciales.html">capítulo 1</a> llamó elegir el modelo. El dato de Saber 11 por
        departamento es un dato de área: un valor por cada unidad, y ninguna alternativa lo convierte en un dato puntual:
        los símbolos proporcionales lo dibujan en un punto de la unidad; el dot density lo reparte en puntos
        puestos al azar dentro de ella, que no son observaciones de nadie; el hexbin lo reasigna a unidades
        nuevas que nadie delimitó; y el cartograma conserva las unidades y deforma su tamaño. Lo que cada una
        cambia del dato es lo que miden los apartados que siguen.</p>

      <h3>Símbolos proporcionales</h3>
      <p>Un círculo sobre cada unidad, con el <strong>área</strong> proporcional al valor —no el
        radio: con el radio proporcional, el área crece con el cuadrado del valor y exagera las diferencias—. Con
        esta variable el círculo mayor tiene {firma(n(m7['simbolos']['radio_max_rel'], 5))} veces
        el radio del menor. Rompe el sesgo de área pero se solapa donde las unidades son
        pequeñas.</p>

      <h3>Dot density</h3>
      <p>Un punto por cada {firma(ent(m7['dot_density']['por_punto']))} estudiantes, colocado
        <strong>al azar</strong> dentro de su unidad, y <strong>al menos uno por departamento</strong>:
        {firma(ent(_MIN_DD['n_bajo_valor']))} departamentos no llegan a esos estudiantes, y a
        {firma(ent(_MIN_DD['n_anadidos']))} de ellos el redondeo no les daría ningún punto. El que menos tiene es
        {_MIN_DD['menor']}, con {firma(ent(_MIN_DD['menor_n']))}: su punto vale más del doble de los estudiantes que
        tiene. Da una sensación de densidad muy legible,
        y trae una propiedad que hay que decir en voz alta: <strong>el mapa depende de la
        semilla</strong>. Los puntos de dos sorteos no se corresponden uno a uno, pero se puede medir
        cuánto se parecen los dos mapas: desde un punto del primero, el más próximo del segundo queda
        a unos {firma(n(_dd7['proximo_media_km'], 1), ' km')} de media (entre
        {n(_dd7['proximo_min_km'], 1)} y {n(_dd7['proximo_max_km'], 1)} km en
        {ent(_dd7['n_parejas'])} parejas de sorteos). El punto no dice dónde está nadie.</p>

      <h3>Hexbin</h3>
      <p>Se sustituyen las unidades administrativas por una rejilla regular de
        {firma(ent(_hx['n_hexagonos']))} hexágonos de {ent(_hx['entre_lados_km'])} km entre lados
        opuestos —cada lado mide {n(_hx['lado_km'], 1)} km, y el hexágono,
        {ent(_hx['area_km2'])} km²— y se reparte el valor <span data-afirma="c3-m7-02">proporcionalmente al área
        de cada trozo, que es la interpolación ponderada por área de una variable extensiva
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§5.3"></cite></span>. <span data-afirma="c3-m7-03">Ese
        reparto supone que, dentro de cada departamento, los estudiantes se distribuyen de manera uniforme sobre el
        área, y con valores agregados ese supuesto es muy poco realista
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="§5.3; §5.4"></cite></span>. Es un supuesto, no un
        dato, y decide lo que se ve: los de una ciudad quedan esparcidos por todo su departamento, y el hexágono más
        oscuro del mapa de abajo recibe el {n(D['visto']['m7']['hex_max_aporta_pct'], 1)} % de su valor de
        {_c(D['visto']['m7']['hex_max_aporta'])}. Elimina el sesgo de las unidades
        desiguales… <strong>creando unas nuevas</strong>: es el MAUP otra vez
        <span data-afirma="c3-m7-04">—las conclusiones pueden cambiar si los mismos datos se agregan a otro nivel de
        unidades <cite class="cita" data-ref="moraga2019geospatial" data-loc="§5.5"></cite>—</span>, y los módulos
        siguientes tratan justo de eso.</p>

      <h3>Cartogramas</h3>
      <p>Se deforma la geometría hasta que el área <em>sea</em> la variable. Hay tres, y los
        juzga una propiedad exacta: si el área es proporcional al valor, la correlación entre
        las dos tiene que valer 1.</p>

      <p>Los años del rótulo de la tabla son los de las obras que cada algoritmo tiene detrás.
        <span data-afirma="c3-m7-05">La ayuda del paquete <code>cartogram</code> cita a Olson (1976) para el cartograma
        no contiguo y a Dougenik et al. (1985) para el contiguo
        <cite class="cita" data-ref="jeworutzki2016cartogram"></cite></span>, y
        <span data-afirma="c3-m7-06"><cite class="cita" data-ref="dorling1996area" data-loc="p. 32" data-modo="narrativa"></cite>
        describe un algoritmo de círculos de área proporcional a la población, que se repelen si se solapan y se
        atraen hacia los círculos que eran sus vecinos en el mapa original</span>. La implementación de este capítulo
        conserva la repulsión y no usa la atracción: es una versión propia y más simple.</p>

      <div class="table-wrapper">
        {TABLA_ROTULOS}
          <caption>Los tres cartogramas y su proporcionalidad, medida.</caption>
          <thead><tr>{cab_rotulo('Cartograma')}<th scope="col">Origen</th>
            <th scope="col">corr(área, valor)</th><th scope="col">Error relativo máx.</th></tr></thead>
          <tbody>
{_ct}          </tbody>
        </table>
      </div>

      <div class="key-insight">
        <p style="margin:0;">Los dos primeros dan <strong>1 exacta</strong>: son
        proporcionales por construcción. El contiguo, dibujado con <code>cartogram_cont()</code> y
        sus opciones por defecto, mejora con las primeras iteraciones y <strong>se estanca</strong>
        ({_bc}). No es que conservar la vecindad lo impida: es una opción del paquete.</p>
      </div>

      <p>Antes de deformar nada, <code>cartogram_cont()</code> limita cuánto puede pedir crecer o
        encoger cada unidad: recorta la razón entre el área que le toca y la que tiene a los cuantiles
        del {ent(_pp['umbral_pct'])} y del {ent(_pp['umbral_alto_pct'])} % (es
        <code>prepare = "adjust"</code>, el valor por defecto). Bogotá es la que más área pide por la
        que tiene, así que entra recortada, y acaba con el {firma(n(_bogA, 2), ' %')} del área
        teniendo el {n(_pp['bogota_est_pct'], 2)} % de los estudiantes. Sin ese recorte
        (<code>prepare = "none"</code>), y sobre los mismos departamentos simplificados a
        {ent(_pp['tolerancia_km'])} km para que la cuenta tarde segundos, con
        {ent(_itp)} iteraciones la correlación llega a {firma(n(_pn[_itp]['corr'], 4))} y Bogotá al
        {n(_pn[_itp]['bogota_area_pct'], 2)} %; con el recorte, esa misma geometría se queda en
        {n(_pa[_itp]['corr'], 4)}.</p>

      <p>Y una correlación de casi 1 todavía no es proporcionalidad. Sin recorte y con
        {ent(_itu)} iteraciones vale {n(_pn[_itu]['corr'], 5)}, y el archipiélago de San Andrés
        sigue ocupando el {n(_pn[_itu]['peor_razon_pct'], 1)} % del área que le tocaría: es tan
        pequeño que la correlación no lo nota. Por eso la tabla da también el error relativo máximo,
        que delata a la unidad más desviada, sobre todo si le sobra área: a la que le falta, ese error
        no puede pasarle de 1.</p>

{sim('cap3-carto-sim', 'Hasta dónde llega cada cartograma',
     'La correlación entre área y valor: exacta en los dos propios; en el contiguo, la que da el paquete con sus opciones por defecto. El segundo botón sigue al contiguo iteración a iteración.', 300,
     aria=_ARIA_CARTO)}

{mapa_html('cap3-carto', f'Los {N_DEP} departamentos · coropleto, símbolos proporcionales y dot density', controles=True)}

{mapa_html('cap3-carto-ncont', 'Cartograma no contiguo (Olson): el área ES el número de estudiantes')}

{mapa_html('cap3-carto-dorling', 'Cartograma de Dorling: círculos proporcionales con repulsión')}

{mapa_html('cap3-carto-cont', 'Cartograma contiguo (Dougenik): conserva la vecindad; con las opciones por defecto, Bogotá se queda corta')}

{mapa_html('cap3-hexbin', 'Hexbin: se cambian las unidades administrativas por una rejilla regular')}

      <p>Cuatro de los mapas comparten la caja de referencia: lo que se ve encoger o crecer es área de
        verdad, no un cambio de encuadre. El de Olson es la excepción: se pinta en un encuadre propio, algo más
        ceñido que el de los otros, de modo que su área absoluta no se compara con la de los
        otros mapas, solo la de unos departamentos con la de otros. Bogotá, que en el coropleto es un punto, en los
        dos cartogramas exactos ocupa el {n(_pp['bogota_est_pct'], 1)} % del dibujo y en el contiguo
        se queda en el {n(_bogA, 1)} %. El de Olson se dibuja, además, con todos los lados multiplicados
        por un mismo factor, {firma(n(_OL['factor'], 3))}, el mayor con el que no se solapa ningún par de
        departamentos, salvo {_PAR_OL}, que ya se pisan con la escala de Olson tal cual, antes de ampliar nada: ocupa el {n(_OL['area_pct_pais'], 2)} % del área del país y no el
        {n(_OL['area_pct_pais_sin_factor'], 2)} % que le daría tomar a Bogotá como referencia, y la
        proporcionalidad no se pierde, porque el factor es el mismo para todos. Ninguna de las
        vistas es «la correcta»: cada una contesta una pregunta distinta, y la elección vuelve a ser
        de modelado.</p>

{nota_datos(
    f"Los dos bloques de abajo leen {enlace_datos('municipios_poligonos')}, la capa municipal del capítulo 2, y "
    f"{enlace_datos('departamentos')}, los estudiantes de Saber 11 por departamento. {FRASE_TERCEROS} los límites "
    f"municipales son {ATRIB_DANE} y {ATRIB_ICFES}. Con esos polígonos simplificados, el cartograma contiguo con "
    f"{ent(_itp)} iteraciones da {n(_CE['r_contiguo_60'], 6)} y no {n(_CC['r_contiguo_60'], 6)}, el de la tabla de "
    f"arriba, que sale de los polígonos completos: el extracto tiene {ent(_CE['n_vertices'])} vértices y no "
    f"{ent(_CC['n_vertices'])}. El cartograma de Olson, el contiguo sin recorte y las partes de Bogotá dan, con las cifras "
    "que imprimen los bloques, lo mismo con los dos.", cola=AVISO_CODIGO_DEP)}{tabs('Los tres cartogramas y su propiedad exacta',
      '''library(sf); library(cartogram); library(dplyr)

mun &lt;- st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)
# La capa de departamentos no trae el código del DANE: se disuelven los
# municipios, cuyo código empieza por el de su departamento
dep &lt;- mun |> mutate(cod_dep = substr(divipola, 1, 2)) |>
  group_by(cod_dep) |> summarise()
val &lt;- read.csv("entrega/datos/cap3_departamentos.csv",
                colClasses = c(cod_dep = "character"))
# Se casa por CÓDIGO, nunca por posición: las filas pueden ir en otro orden
dep$n_est &lt;- val$n_est[match(dep$cod_dep, val$cod_dep)]

# Olson, a mano: cada polígono se escala alrededor de su centroide, de modo
# que su área queda proporcional al valor POR CONSTRUCCIÓN
olson &lt;- function(x, v) {
  d &lt;- v / as.numeric(st_area(x))
  k &lt;- sqrt(d / max(d))
  g &lt;- st_geometry(x)
  ctr &lt;- st_centroid(g, of_largest_polygon = TRUE)
  st_geometry(x) &lt;- st_sfc(lapply(seq_along(g), function(i)
    (g[[i]] - ctr[[i]]) * k[i] + ctr[[i]]), crs = st_crs(x))
  x
}
o &lt;- olson(dep, dep$n_est)
round(cor(as.numeric(st_area(o)), dep$n_est), 10)
#&gt; [1] 1

# El contiguo, con las opciones por defecto, se estanca
c60 &lt;- cartogram_cont(dep, "n_est", itermax = 60, verbose = FALSE)
round(cor(as.numeric(st_area(c60)), dep$n_est), 6)
#&gt; [1] ''' + n(_CE['r_contiguo_60'], 6) + '''

# Sin el recorte previo, no (sobre la geometría simplificada a 2 km)
dep2 &lt;- st_simplify(dep, dTolerance = 2000, preserveTopology = TRUE)
n60 &lt;- cartogram_cont(dep2, "n_est", itermax = 60, prepare = "none",
                      verbose = FALSE)
round(cor(as.numeric(st_area(n60)), dep$n_est), 4)
#&gt; [1] ''' + n(_CE['r_sin_recorte'], 4),
      '''import geopandas as gpd, numpy as np, pandas as pd
from shapely import affinity

mun = gpd.read_file("entrega/datos/cap2_municipios.gpkg")
# La capa de departamentos no trae el código del DANE: se disuelven los
# municipios, cuyo código empieza por el de su departamento
mun["cod_dep"] = mun["divipola"].str[:2]
dep = mun.dissolve("cod_dep")

# Se casa por CÓDIGO, nunca por posición: las filas van en otro orden
n_est = pd.read_csv("entrega/datos/cap3_departamentos.csv",
                    dtype={"cod_dep": str}).set_index("cod_dep")["n_est"]
val = n_est.loc[dep.index].to_numpy()

# Olson a mano: escalar cada polígono alrededor de su centroide.
# `scale` no acepta un vector, así que se aplica UNO A UNO — y ese
# detalle es justo el que hace que la propiedad exacta se cumpla.
d = val / dep.geometry.area.to_numpy()
k = np.sqrt(d / d.max())
carto = [affinity.scale(g, xfact=f, yfact=f, origin="centroid")
         for g, f in zip(dep.geometry, k)]
a = np.array([g.area for g in carto])
print(round(float(np.corrcoef(a, val)[0, 1]), 10))
#&gt; 1.0

# Esa correlación saldría 1 aunque los valores estuvieran cambiados de
# departamento. Lo que lo delataría es un caso conocido: Bogotá (11),
# su parte del área antes y después, y su parte de los estudiantes
b = dep.index.get_loc("11")
a0 = dep.geometry.area.to_numpy()
print(round(100 * a0[b] / a0.sum(), 2), round(100 * a[b] / a.sum(), 2),
      round(100 * n_est["11"] / n_est.sum(), 2))
#&gt; ''' + n(_CE['bogota_area_pct'], 2) + " " + n(_CE['bogota_olson_pct'], 2) + " " + n(_CE['bogota_est_pct'], 2))}
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 8 · MAUP I — el efecto escala
# =====================================================================
# Cuatro columnas de cinco decimales tampoco caben en el teléfono: la de las
# zonas se queda fija al desplazar, con la misma receta que la del módulo 5.
_curva = "".join(fila_fija(ent(c["zonas"]), n(c["media"], 5), n(c["sd"], 5), n(c["ee"], 5))
                 for c in m8["curva"])
_ca = m8["cartografica"]
_fo, _f30, _coh = m8["forma"], m8["forma_30"], m9["coherencia_curva"]
_c5 = m8["curva"][0]
_zon = [c["zonas"] for c in m8["curva"]]
# La banda ancha RESUME la nube de particiones, no la encierra (R2 · V-10): R cuenta qué parte de cada escala deja dentro,
# y la banda se dibuja cortada en 1 porque una correlación no pasa de 1. La prosa dice las dos cosas con estas cifras.
_pb = [c["pct_en_banda"] for c in m8["curva"]]
_c_hi = max(m8["curva"], key=lambda c: c["hi_sd"])
if not (all(90 < x < 100 for x in _pb) and _c_hi["hi_sd"] > 1 and _c5["min"] < _c5["lo_sd"]):
    sys.exit("PARADO: el módulo 8 dice que la banda de ±2 desviaciones deja dentro a casi todas las particiones de cada "
             "escala y no a todas, que con pocas zonas se pasa de 1 y que hay una partición bajo la banda; `m8.curva` ya no lo sostiene")
_Z8 = m8["mapa_zonas"]
_ARIA_ESCALA = (
    "Gráfico de línea: la correlación entre la educación de la madre y el puntaje, calculada sobre "
    f"particiones contiguas del país en {len(_zon)} escalas, de {ent(_zon[0])} a {ent(_zon[-1])} zonas, con el "
    "eje horizontal en escala logarítmica y una marca en cada escala. En verde, la media de las particiones, "
    f"con un punto por escala y el de las {ent(m9['n_zonas'])} zonas, que son los departamentos, más grande; alrededor, dos "
    "bandas: una verde estrecha, de más y menos dos errores de la media, que es lo que falla por haber "
    "sorteado un número finito de particiones, y una naranja pálida mucho más ancha, de más y menos dos "
    "desviaciones típicas, que es cuánto cambia la correlación de una partición a otra y que se corta en 1, porque una "
    "correlación no pasa de 1. En naranja "
    f"discontinuo, la de los {m8['n_departamentos']} departamentos reales, y en gris punteado, la de los "
    f"estudiantes uno a uno. Con {ent(_zon[-1])} zonas, a la derecha, la media es la más baja, y crece hacia "
    f"la izquierda hasta una cima. Los botones eligen cuántas particiones se promedian por escala, "
    f"{ent(m8['n_rep'])} o {ent(m8['n_rep_30'])}. La lectura da dónde está la cima, lo justo que es el paso "
    f"más corto de la subida —o, con {ent(m8['n_rep_30'])}, el bache—, la desviación entre particiones con "
    f"{ent(_zon[0])} y con {ent(m8['n_departamentos'])} zonas y las dos referencias.")
# La prosa nombra escalas concretas: la cima con las 33 zonas del módulo 9, el
# bache de la curva de 30 en esa misma escala, y los extremos de la dispersión
# en la primera y la última fila de la tabla. Si una regeneración los mueve,
# el texto diría una escala por otra.
if not (_fo["cima_zonas"] == m9["n_zonas"] == _f30["bache_zonas"]
        and _f30["cima_zonas"] != _fo["cima_zonas"]
        and _fo["sd_max_zonas"] == _c5["zonas"] == m8["escalas"][0]
        and _fo["sd_min_zonas"] == _fo["inicio_zonas"] == m8["escalas"][-1]
        and _coh["n_rep_curva"] == m8["n_rep"]):
    sys.exit("PARADO: la curva del módulo 8 cambió de forma y la prosa nombra sus escalas")
# Por qué cambia r al agregar (T1.2): la identidad de las tres partes y el contraste al azar, de R.
_me, _po = m8["mecanismo"], m8["ponderada"]
_mm, _md, _mz = _me["municipios"], _me["departamentos"], _me["azar"]
if not (m8["r_municipio"] < m8["r_individuo"] < m8["r_departamento"]
        and _po["r_municipio"] > _po["r_departamento"] > m8["r_individuo"]
        and _mm["cov"] > max(_mm["edu"], _mm["puntaje"]) and _md["cov"] > max(_md["edu"], _md["puntaje"])
        and _md["cov"] - _md["puntaje"] < 0.3 and _md["cov"] > 2 * _md["edu"]
        and abs(_mz["r_media"] - m8["r_individuo"]) < 0.5 * _mz["r_sd"] and max(_mz["edu"], _mz["puntaje"], _mz["cov"]) < 0.5):
    sys.exit("PARADO: el módulo 8 explica la escalera con las partes entre unidades y ya no cuadran con la prosa")
_partes8 = "".join(fila_rotulo(q, n(d["edu"], 2) + "&nbsp;%", n(d["puntaje"], 2) + "&nbsp;%", n(d["cov"], 2) + "&nbsp;%", n(rr, 5))
                   for q, d, rr in (
    (f"Los {ent(m8['n_municipios'])} municipios", _mm, _mm["r_entre"]),
    (f"Los {ent(m8['n_departamentos'])} departamentos", _md, _md["r_entre"]),
    (f"{ent(_mz['n_grupos'])} grupos al azar (media de {ent(_mz['n_rep'])})", _mz, _mz["r_media"])))
_ARIA_DESCOMP = (
    "Gráfico de barras horizontales con tres barras: el porcentaje de la varianza de la educación de la madre (a), "
    "de la varianza del puntaje (b) y de su covarianza (c) que queda entre unidades, para la partición que "
    f"elijan los botones: los {ent(m8['n_municipios'])} municipios, los {ent(m8['n_departamentos'])} departamentos "
    f"o {ent(_mz['n_grupos'])} grupos de estudiantes repartidos al azar. Cada unidad cuenta por sus estudiantes. "
    "La lectura da las tres cifras, el factor c sobre la raíz de a por b, la correlación entre estudiantes y "
    "la que queda entre las medias de las unidades, que es la primera por ese factor.")
if not (abs(_mm["factor"] - _mm["cov"] / (_mm["edu"] * _mm["puntaje"]) ** .5) < 1e-3
        and abs(_md["factor"] - _md["cov"] / (_md["edu"] * _md["puntaje"]) ** .5) < 1e-3
        and abs(_mz["r_entre"] - m8["r_individuo"] * _mz["factor"]) < 1e-3
        and abs(_mm["r_entre"] - m8["r_individuo"] * _mm["factor"]) < 1e-3):
    sys.exit("PARADO: la figura de la descomposición del módulo 8 dibuja las partes a, b y c y el factor, y "
             "`m8.mecanismo` ya no cumple r_entre = r_individuo · c / sqrt(a·b)")
MOD8 = cabecera(
    8, "MAUP I · el efecto escala", "MAUP: the scale effect",
    "Medir cómo cambia una correlación al cambiar el nivel de agregación, y entender por qué cambia."
) + f"""      <p>Aquí empieza la mitad del capítulo que trata de las unidades. El
        <strong>problema de la unidad de área modificable</strong> (MAUP) ya apareció en el módulo 7 del
        <a href="capitulo-1-datos-espaciales.html">capítulo 1</a>: <span data-afirma="c3-m8-01">las
        conclusiones pueden cambiar si los mismos datos se agregan a otro nivel de unidades territoriales
        <cite class="cita" data-ref="moraga2019geospatial" data-loc="§5.5"></cite></span>, y <span data-afirma="c3-m8-02">esas
        unidades son, por lo general, arbitrarias <cite class="cita" data-ref="pebesma2023spatial" data-loc="cap. 14"></cite></span>.
        Allí se vio con la autocorrelación (la I de Moran, municipal contra departamental) y con un campo simulado, y se le
        distinguieron dos caras: <span data-afirma="c3-m8-03">el <em>efecto escala</em> —las inferencias cambian al agrupar los mismos datos en
        áreas cada vez mayores— y el <em>efecto zonificación</em> —los resultados varían según cómo se formen las áreas, a
        la misma escala o a una parecida <cite class="cita" data-ref="moraga2019geospatial" data-loc="§5.5"></cite></span>—. Este módulo mide la primera con datos reales, y el siguiente, la segunda.</p>

      <p>El experimento necesita un dato con niveles reales: Saber 11 relaciona, para
        {firma(ent(m8['n_estudiantes']))} estudiantes —la fila {_F('con_educacion_madre')} de la tabla del módulo 2—, la educación de la madre
        con el puntaje global. La correlación se mide a nivel de <strong>estudiante</strong>, y después se agrega a los
        {ent(m8['n_municipios'])} municipios y a los {ent(m8['n_departamentos'])} departamentos y se vuelve a medir.
        La educación de la madre entra en las cuentas como un código, de 0 a 9, que el análisis asigna a las diez
        categorías del archivo en este orden:</p>

      <div class="table-wrapper">
        {TABLA_ROTULOS}
          <caption>La educación de la madre tal como entra en las cuentas: la categoría, su código y los estudiantes de cada una.</caption>
          <thead><tr>{cab_rotulo('Categoría')}<th scope="col">Código</th><th scope="col">Estudiantes</th></tr></thead>
          <tbody>
{_FILAS_EDU}          </tbody>
        </table>
      </div>

      <p>El código es un <strong>orden</strong>, y las cuentas lo tratan como un número: la educación media de un
        municipio es el promedio de los códigos de sus estudiantes. Eso supone que un escalón vale lo mismo en
        todos los tramos —que pasar de «Ninguno» a «Primaria incompleta» equivale a pasar de «Educación profesional
        completa» a «Postgrado»—, y nada en el archivo lo garantiza. Tratar un ordinal como si fuera de intervalo es
        otra decisión de modelado, del tipo de las del módulo 1, y está detrás de cada correlación de este módulo y
        de los siguientes.</p>

      <div class="key-insight">
        <p style="margin:0;">Individuo {firma(n(m8['r_individuo'], 5))} →
        municipio {firma(n(m8['r_municipio'], 5))} →
        departamento {firma(n(m8['r_departamento'], 5))}. Es el mismo dato y la misma pareja de
        variables, y la correlación baja al pasar a municipios y sube al pasar a departamentos,
        hasta un {firma(n(m8['subida_ind_dep_pct'], 5), ' %')} más que entre estudiantes.</p>
      </div>

      <p>Que la correlación cambie con la agregación no es un hallazgo de este capítulo.
        <span data-afirma="c3-m8-04"><cite class="cita" data-ref="gehlke1934certain" data-loc="p. 170" data-modo="narrativa"></cite>
        lo observaron con mil condados rurales: la correlación cambia con el tamaño de la unidad y con el modo de
        agrupar, y al agrupar más puede volver a bajar</span>; y <span data-afirma="c3-m8-05"><cite class="cita"
        data-ref="cressie1993statistics" data-loc="p. 285" data-modo="narrativa"></cite> resume que, típicamente, cuanto
        mayor es la agregación, más lejos de cero queda la correlación entre las variables agregadas</span>. «Típicamente»
        no es «siempre»: la tabla de más abajo muestra una cima y una bajada.</p>

      <p>Con tres peldaños no se ve la forma del cambio. Para ver escalas que no existen en ningún
        mapa administrativo se construyen zonas intermedias: se agrupan municipios contiguos al azar
        hasta tener <em>G</em> zonas, se mide la correlación y se repite
        {firma(ent(m8['n_rep']))} veces por escala. Leída de abajo arriba, de muchas zonas a
        pocas, la correlación media sube de {n(_fo['inicio_media'])} con
        {ent(_fo['inicio_zonas'])} zonas a una <strong>cima</strong> de
        {firma(n(_fo['cima_media']))} con {ent(_fo['cima_zonas'])}, y por debajo de ahí vuelve a
        bajar:</p>

      <div class="table-wrapper">
        <table style="position:relative; overflow:visible;">
          <caption>Correlación media según el número de zonas <em>G</em> ({ent(m8['n_rep'])} particiones contiguas por escala).</caption>
          <thead><tr><th scope="col" style="position:sticky; left:0; z-index:2;">Zonas</th><th scope="col">r medio</th>
            <th scope="col">Desv. típica</th><th scope="col">Error de la media</th></tr></thead>
          <tbody>
{_curva}          </tbody>
        </table>
      </div>

      <p>Las dos últimas columnas miden cosas distintas, y confundirlas es el error más fácil de
        este módulo. La <strong>desviación típica</strong> es cuánto cambia la correlación de una
        partición a otra: es real, y no baja por repetir más. El <strong>error de la
        media</strong> es cuánto puede equivocarse la media por haber sorteado solo
        {ent(m8['n_rep'])} particiones: es la desviación típica dividida por la raíz de ese
        número, y ese sí baja al repetir. Una diferencia entre dos escalas que no llega a dos o
        tres errores es ruido del sorteo, no forma de la curva. Aquí, cada paso de la subida mide
        al menos {firma(n(_fo['z_subida_min']))} errores, y la bajada que sigue a la cima,
        {firma(n(_fo['z_bajada']))}.</p>

      <div class="warning-box">
        <h4>Con {ent(m8['n_rep_30'])} particiones, la misma curva tiene otra forma</h4>
        <p style="margin-bottom:0;">Si se repite el experimento con solo {ent(m8['n_rep_30'])}
        particiones por escala, la tabla dice otra cosa: la cima cae en
        {ent(_f30['cima_zonas'])} zonas ({n(_f30['cima_media'])}), y en
        {ent(_f30['bache_zonas'])} aparece un bache ({n(_f30['bache_media'])}). Es ruido. Con
        tan pocas particiones, el error de la media en ese tramo va de {n(_f30['ee_min'])} a
        {firma(n(_f30['ee_max']))}, y el bache mide {firma(n(_f30['z_bache_min']))} y
        {firma(n(_f30['z_bache_max']))} errores hacia cada lado: ni siquiera dos. El módulo 9
        mide las {ent(m9['n_zonas'])} zonas por su lado, con otras {ent(m9['n_particiones'])}
        particiones, y da {firma(n(m9['contiguas']['media']))}, a
        {n(_coh['z'])} errores de la curva buena. El simulador enseña las dos curvas: al
        conmutarlas se ve cómo la banda de la de {ent(m8['n_rep_30'])} se traga el bache entero.</p>
      </div>

{sim('cap3-escala', 'La correlación en función del número de zonas',
     'Cada punto es la correlación media de las particiones contiguas con ese número de zonas, '
     'y las dos bandas: la estrecha, esa media más y menos dos errores —lo que falla por sortear un número finito de '
     'particiones—, y la ancha, más y menos dos desviaciones —lo que cambia la correlación de una partición a otra—, '
     'cortada en 1 porque una correlación no pasa de 1. Conmuta entre '
     + ent(m8['n_rep_30']) + ' y ' + ent(m8['n_rep']) + ' particiones por escala.', 340, aria=_ARIA_ESCALA)}

      <p>Para que las zonas intermedias no sean solo una cifra, el mapa siguiente dibuja una partición
        de cada una de tres escalas: {enumera(ent(z['zonas']) for z in _Z8)} zonas. Cada mancha de un
        mismo color es una zona, y el color se repite en zonas que no se tocan; al señalar un municipio, la
        lectura dice su zona y cuántos municipios tiene. En el título de cada dibujo va la correlación de
        <em>esa</em> partición y la media de su escala en la curva. Con
        {ent(_Z8[0]['zonas'])} zonas esa partición da {firma(n(_Z8[0]['r'], 2))},
        frente a {n(_Z8[0]['media_escala'], 2)} de media; con
        {ent(_Z8[2]['zonas'])}, {firma(n(_Z8[2]['r'], 2))} frente a
        {n(_Z8[2]['media_escala'], 2)}. Una partición no es la curva: es un punto de la nube
        que la banda ancha resume. Esa banda deja dentro entre el {n(min(_pb), 1)} % y el {n(max(_pb), 1)} % de las
        particiones de cada escala, y las demás caen fuera de ella; y se dibuja cortada en 1, porque una
        correlación no pasa de 1: con {ent(_c_hi['zonas'])} zonas llegaría a {n(_c_hi['hi_sd'], 2)}.</p>

{mapa_html('cap3-zonas8', f"Colombia · una partición contigua al azar de {enumera((ent(z['zonas']) for z in _Z8), 'o')} zonas", controles=True)}

      <p>Por debajo de la cima, la media ya dice poco. Se mueve entre
        {n(_fo['izq_media_min'])} y {n(_fo['izq_media_max'])}, pero la desviación típica entre
        particiones pasa de {n(_fo['sd_min'])} con {ent(_fo['sd_min_zonas'])} zonas a
        {firma(n(_fo['sd_max']))} con {ent(_fo['sd_max_zonas'])}, {firma(n(_fo['razon_sd']))}
        veces más. Con {ent(_c5['zonas'])} zonas hay particiones que dan
        {firma(n(_c5['max']))} y otras que dan {firma(n(_c5['min']))}, con los mismos
        estudiantes: hasta el signo depende de por dónde pasen las fronteras. Con tan pocos puntos, además, una
        correlación se mueve mucho de un trazado a otro: con {ent(_c5['zonas'])} zonas la correlación se calcula sobre
        {ent(_c5['zonas'])} puntos, así que mover una frontera la cambia mucho. Con pocas zonas
        importa más <em>cuáles</em> sean que <em>cuántas</em>, y esa es la segunda cara del
        MAUP, la del módulo 9. Que el signo se mueva tampoco es nuevo:
        <span data-afirma="c3-m8-06"><cite class="cita" data-ref="cressie1993statistics" data-loc="p. 285"
        data-modo="narrativa"></cite> recoge experimentos que, agregando de varias maneras unas mismas observaciones,
        dieron coeficientes positivos y negativos</span>.</p>

      <h3>Por qué cambia la correlación</h3>
      <p>Una primera explicación es que al agregar se destruye la variación <em>dentro</em> de cada
        unidad y solo queda la que hay <em>entre</em> unidades. Es verdad, y no basta: si bastara,
        agregar subiría la correlación siempre. Se comprueba repartiendo a los mismos estudiantes
        <strong>al azar</strong> en {ent(_mz['n_grupos'])} grupos con los tamaños de los municipios.
        La variación de dentro se destruye igual —entre grupos queda el
        {n(_mz['puntaje'], 2)} % de la varianza del puntaje— y la correlación entre las medias,
        promediada sobre {ent(_mz['n_rep'])} repartos, es {firma(n(_mz['r_media'], 5))}: la de los
        estudiantes, {n(m8['r_individuo'], 5)}, sin moverse.</p>

      <p>Lo que la mueve es <strong>cómo están repartidas en el territorio</strong> las dos variables
        y lo que tienen en común. La varianza de cada una y su covarianza se parten en un trozo entre
        unidades y otro dentro. Si \(a\) y \(b\) son las fracciones de las dos varianzas que quedan
        entre unidades, y \(c\) la de la covarianza, la correlación entre las medias, contando cada
        unidad por sus estudiantes, es exactamente</p>

      <p>\( r_{{\\text{{entre}}}} = r_{{\\text{{individuo}}}} \cdot \dfrac{{c}}{{\sqrt{{a\,b}}}} \)</p>

      <div class="table-wrapper">
        {TABLA_ROTULOS}
          <caption>Qué parte de cada cantidad queda entre unidades, y la correlación entre sus medias ponderada por estudiantes.</caption>
          <thead><tr>{cab_rotulo('Unidades')}<th scope="col">Educación (a)</th>
            <th scope="col">Puntaje (b)</th><th scope="col">Covarianza (c)</th>
            <th scope="col">r entre medias</th></tr></thead>
          <tbody>
{_partes8}          </tbody>
        </table>
      </div>

{sim('cap3-descomposicion', 'Qué parte queda entre unidades',
     'Para cada partición, qué parte de la varianza de la educación (a), de la del puntaje (b) y de su covarianza (c) '
     'queda entre unidades. Cada unidad cuenta por sus estudiantes. El factor c/√(ab) es el que multiplica a la '
     'correlación entre estudiantes para dar la correlación entre las medias.', 260, aria=_ARIA_DESCOMP)}

      <p>Si las tres fracciones son iguales, como al repartir estudiantes al azar, \(r\) no cambia. Aquí la covarianza está
        más concentrada entre municipios que cualquiera de las dos varianzas, y la correlación entre
        medias sube hasta {firma(n(_po['r_municipio'], 5))}. Con una covarianza menos concentrada
        bajaría: agregar no tiene un sentido fijo, y el que tenga depende de la geografía del dato. El
        {firma(n(m10['pct_var_dentro'], 5), ' %')} de la varianza del puntaje que vive dentro de los
        municipios ya no se ve en ninguna de estas cifras, y la relación que queda está
        <strong>referida a otra cosa</strong>: a las unidades, no a las personas.</p>

      <p>Es la misma cuenta que el módulo 7 del capítulo 1 hizo con un campo simulado. Allí cada variable era un
        componente compartido más un ruido propio de cada celda, y al promediar el ruido perdía casi toda su
        varianza mientras el compartido perdía poco; como la covarianza es solo la del componente compartido,
        conservaba una fracción mayor que la de las varianzas, y esa es justo la condición <em>c</em> &gt;
        √(<em>a</em>·<em>b</em>) de la identidad de arriba. Con datos reales no se supone ningún ruido: las tres
        fracciones se miden, y lo que las reparte es cómo están distribuidas las dos variables en el territorio.</p>

      <div class="warning-box">
        <h4>Dos escaleras con los mismos datos</h4>
        <p style="margin-bottom:0;">Ese {n(_po['r_municipio'], 5)} no es el {n(m8['r_municipio'], 5)}
        del principio, y las dos cuentas están bien. La primera escalera cuenta cada unidad una vez,
        como un mapa: {n(m8['r_individuo'], 5)} → {n(m8['r_municipio'], 5)} →
        {n(m8['r_departamento'], 5)}. La de la identidad cuenta cada unidad por sus estudiantes:
        {n(m8['r_individuo'], 5)} → {firma(n(_po['r_municipio'], 5))} →
        {firma(n(_po['r_departamento'], 5))}. En una el peldaño municipal es el más bajo y en la otra,
        el más alto. Sin pesos mandan los municipios pequeños, que son muchos puntos y pocos
        estudiantes; el módulo 10 enseña cuánto se mueve la cifra al quitarlos. En la curva de este
        módulo, y en el 9, la media de cada zona pesa a sus estudiantes y después cada zona cuenta
        una vez.</p>
      </div>

      <div class="warning-box">
        <h4>Un detalle que no es un detalle: quién entra en el mapa</h4>
        <p style="margin-bottom:0;">La escalera de arriba usa los {ent(_PB['con_educacion_madre']['n'])} estudiantes de la
        fila {_F('con_educacion_madre')}. Pero {firma(ent(_ca['n_fuera_del_mapa']))} de ellos estudian en colegios cuyo
        municipio <strong>el mapa no tiene</strong> —son los estudiantes de la fila
        {_F('con_educacion_madre_sin_poligono')} de la tabla del módulo 2, los
        que además de tener puntaje contestaron la educación de la madre, y por eso no son los {ent(_PB['sin_poligono']['n'])}
        de la fila {_F('sin_poligono')}, que el módulo 11 cuenta entera— y en cuanto el análisis pasa por la geometría
        desaparecen. La correlación departamental pasa de {n(m8['r_departamento'], 5)} a
        {firma(n(_ca['r_departamento'], 5))}: un desvío de
        {firma(n(_ca['desvio_departamental'], 5))}. Es pequeño y aquí no cambia ninguna
        conclusión, pero se mide y se publica — y el módulo 11 cuenta a quién pertenecen esos
        estudiantes.</p>
      </div>

{nota_datos(
    f"Los dos bloques de abajo leen {enlace_datos('edu_madre')}: para cada uno de los "
    f"{ent(EX['edu_madre']['filas'])} municipios con estudiantes que contestaron la educación de la madre, "
    "cuántos son, su educación media (el código de 0 a 9) y su puntaje medio. Los códigos de los municipios que "
    f"tienen mapa salen de {enlace_datos('municipios_puntos')}. {FRASE_TERCEROS} {ATRIB_ICFES}; los municipios son "
    f"{ATRIB_DANE}.", cola=AVISO_CODIGO_CORTO)}{tabs('La escalera, medida',
      '''library(data.table); library(sf)
v &lt;- fread("entrega/datos/cap3_municipios_edu_madre.csv",
           colClasses = c(divipola = "character"))

# A nivel de municipio (los agregados ya vienen del microdato)
round(cor(v$x, v$p), 7)
#&gt; [1] 0.3033294

# Y agregando esos municipios a departamento, ponderando por n
dep &lt;- v[, .(x = sum(n * x) / sum(n), p = sum(n * p) / sum(n)),
         by = .(dpto = substr(divipola, 1, 2))]
round(cor(dep$x, dep$p), 7)
#&gt; [1] 0.5126097

# La MISMA cuenta, solo con los municipios que existen en el mapa: los
# huérfanos se caen y la cifra se mueve. Es la medida del módulo 11.
mapa &lt;- st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE)$divipola
dm &lt;- v[divipola %chin% mapa,
        .(x = sum(n * x) / sum(n), p = sum(n * p) / sum(n)),
        by = .(dpto = substr(divipola, 1, 2))]
round(cor(dm$x, dm$p), 7)
#&gt; [1] 0.5076394''',
      '''import geopandas as gpd, pandas as pd, numpy as np
v = pd.read_csv("entrega/datos/cap3_municipios_edu_madre.csv",
                dtype={"divipola": str})

print(round(v["x"].corr(v["p"]), 7))
#&gt; 0.3033294

v["dpto"] = v["divipola"].str[:2]
pond = lambda s: pd.Series({"x": np.average(s.x, weights=s.n),
                            "p": np.average(s.p, weights=s.n)})
g = v.groupby("dpto")[["x", "p", "n"]].apply(pond)
print(round(g["x"].corr(g["p"]), 7))
#&gt; 0.5126097

mapa = set(gpd.read_file("entrega/datos/cap1_municipios.gpkg")["divipola"])
gm = v[v["divipola"].isin(mapa)].groupby("dpto")[["x", "p", "n"]].apply(pond)
print(round(gm["x"].corr(gm["p"]), 7))
#&gt; 0.5076394''')}
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 9 · MAUP II — el efecto zonificación
# =====================================================================
_co, _ar, _sp = m9["contiguas"], m9["arbitrarias"], m9["sin_ponderar"]
_ARIA_ZONIFICACION = (
    f"Histograma doble: cuántas de las {ent(m9['n_particiones'])} particiones del país en {m9['n_zonas']} zonas "
    "dan cada correlación, con la correlación en el eje horizontal y el conteo, desde cero, en el vertical. "
    "Las dos familias van sobre el mismo eje y con las mismas clases, una encima de la otra: las zonas "
    f"contiguas, en verde, de {n(_co['min'], 2)} a {n(_co['max'], 2)}, y las zonas arbitrarias —los "
    "municipios repartidos al azar, sin mirar dónde están—, en azul semitransparente, de "
    f"{n(_ar['min'], 2)} a {n(_ar['max'], 2)}. Una línea vertical naranja discontinua marca el trazado "
    f"departamental real, r = {n(m9['r_real'], 2)}, que cae en el percentil {n(_co['percentil_real'], 1)} del "
    f"reparto contiguo y en el {n(_ar['percentil_real'], 1)} del arbitrario. Los botones eligen la cuenta: con "
    "las medias de zona ponderadas por estudiantes, o sin ponderar, con cada zona una vez; sin ponderar las "
    f"dos distribuciones se desplazan hacia abajo y el real queda en {n(_sp['real'], 2)}. La lectura da el "
    "real, las dos medias y su posición.")
# EN QUÉ SE DIFERENCIAN LAS DOS FAMILIAS, con las tres cuentas separadas (V-01 a V-03, 2026-12-15). Las r
# publicadas cuentan cada zona UNA VEZ; la identidad del módulo 8 pesa cada zona por sus estudiantes o por sus
# municipios. La tabla compara familias dentro de cada cuenta, y la prosa no pasa de una a otra.
_pz, _pie9 = m9["partes_entre_zonas"], m9["piezas"]
_ce, _cm = _pz["contiguas"]["por_estudiantes"], _pz["contiguas"]["por_municipios"]
_ae, _am = _pz["arbitrarias"]["por_estudiantes"], _pz["arbitrarias"]["por_municipios"]
_apz = m9["arbitrarias_por_zonas"]
if not (_sp["brecha_sin_ponderar"] > 1.5 * _sp["brecha_ponderada"] > 0
        and _ae["factor"] - _ce["factor"] > 0.15 and _am["factor"] - _cm["factor"] > 0.15
        and _ce["factor"] < 1 < _ae["factor"] and 50 < _ce["pct_factor_menor_1"] < 95
        and abs(_sp["arbitrarias_media"] - _pie9["r_sin_ponderar"]) < 0.05
        and _apz[0]["media"] - _apz[-1]["media"] > 0.15
        and _sp["real"] > 0.3 and abs(_pz["real"]["por_municipios"]["r_identidad"]) < 0.1
        and _sp["real_desviaciones"] > 2):
    sys.exit("PARADO: el módulo 9 compara las contiguas y las arbitrarias con las partes entre zonas, "
             "y `partes_entre_zonas`, `arbitrarias_por_zonas` o `sin_ponderar` ya no lo sostienen")
_partes9 = "".join(fila_rotulo(q, n(d["edu"], 1) + "&nbsp;%", n(d["puntaje"], 1) + "&nbsp;%", n(d["cov"], 1) + "&nbsp;%",
                        n(d["factor"], 2))
                   for q, d in (("Por estudiantes · contiguas", _ce), ("Por estudiantes · al azar", _ae),
                                ("Uno por municipio · contiguas", _cm), ("Uno por municipio · al azar", _am)))
_dist = "".join(fila(ent(d["escanos"]), ent(d["n"]), n(d["pct"], 2) + " %")
                for d in GY["distribucion"] if d["n"])
_ARIA_DESCOMP9 = (
    "Gráfico de barras horizontales con tres barras: el porcentaje de la varianza de la educación de la madre (a), "
    f"de la del puntaje (b) y de su covarianza (c) que queda entre las {ent(m9['n_zonas'])} zonas. Un primer grupo de "
    "botones elige la partición —los departamentos reales, la media de las contiguas o la de las arbitrarias— y un "
    "segundo, cómo cuenta cada zona: por sus estudiantes o por sus municipios, que dan cifras distintas y no se "
    "comparan entre sí. La lectura da las tres cifras, el factor c sobre la raíz de a por b, la correlación entre "
    "los municipios con esa misma cuenta y la que queda entre las medias de las zonas, que es la primera por el factor.")
# La base de la identidad son los municipios CON estudiantes Y con mapa (los que se agrupan en zonas), no los
# {m8.n_municipios} con puntaje: 0.67424 y no 0.67462 (R2 · V-22). Con ella la identidad es exacta en los departamentos reales.
_base9 = {"por_estudiantes": m9["piezas"]["r_ponderada"], "por_municipios": m9["piezas"]["r_sin_ponderar"]}
if not (all(abs(_pz[f][k]["r_identidad"] - _base9[k] * _pz[f][k]["factor"]) < 0.01
            for f in ("real", "contiguas", "arbitrarias") for k in ("por_estudiantes", "por_municipios"))
        and all(abs(_pz["real"][k]["r_identidad"] - _base9[k] * _pz["real"][k]["factor"]) < 1e-6
                for k in ("por_estudiantes", "por_municipios"))
        and m9["piezas"]["n_municipios"] < m8["n_municipios"]):
    sys.exit("PARADO: la figura de la descomposición del módulo 9 dibuja las partes y el factor, y "
             "`partes_entre_zonas` ya no cumple r_zonas = r_municipios · c / sqrt(a·b) con la misma cuenta")
MOD9 = cabecera(
    9, "MAUP II · el efecto zonificación", "MAUP: the zoning effect",
    "Ver que a igual número de zonas el trazado de las fronteras cambia el resultado, y medir cuánto."
) + f"""      <p>La segunda cara del MAUP es más incómoda que la primera. El efecto escala al menos
        se ve venir: nadie espera que un análisis municipal y uno departamental den lo mismo.
        El efecto zonificación dice algo peor: <span data-afirma="c3-m9-01"><strong>a igual número de zonas, mover las
        fronteras cambia el resultado</strong>: es la variabilidad de los resultados por formar las áreas de otra
        manera, con la misma escala o una parecida <cite class="cita" data-ref="moraga2019geospatial" data-loc="§5.5"></cite></span>.</p>

      <p>Se mide así. Colombia tiene {firma(ent(m9['n_zonas']))} departamentos, con tamaños
        que van de {ent(m9['tam_zonas_reales']['min'])} a
        {ent(m9['tam_zonas_reales']['max'])} municipios. Se generan
        {firma(ent(m9['n_particiones']))} particiones alternativas de los mismos municipios en
        {m9['n_zonas']} zonas <strong>contiguas</strong> —de reina: dos municipios son vecinos si comparten aunque
        sea un punto de frontera—, y para cada una se recalcula la correlación entre educación de la madre y
        puntaje. Con el número de zonas fijo, solo cambia dónde pasan las fronteras.</p>

      <div class="key-insight">
        <p style="margin:0;">Con la partición departamental real, r =
        {firma(n(m9['r_real'], 5))}. Con {ent(m9['n_particiones'])} particiones contiguas del
        mismo número de zonas, r va de {firma(n(_co['min'], 5))} a
        {firma(n(_co['max'], 5))}, con media {n(_co['media'], 5)} y desviación típica
        {n(_co['sd'], 5)}; nueve de cada diez quedan entre {firma(n(_co['q05'], 3))} y
        {firma(n(_co['q95'], 3))}. La partición real cae en el
        <strong>percentil {n(_co['percentil_real'], 5)}</strong>: es una más.</p>
      </div>

      <p>Así se ven cuatro particiones en {ent(m9['n_zonas'])} zonas. En las tres contiguas, cada mancha de un
        mismo color es una zona, y el color se repite en zonas que no se tocan: los departamentos reales, con
        r = {n(m9['mapa_zonas'][0]['r'], 4)} entre los estudiantes de los municipios que tienen mapa (con todos los
        estudiantes, {n(m9['r_real_todos'], 4)}); la partición contigua de r más baja,
        {n(m9['mapa_zonas'][1]['r'], 2)}; y la de r más alta, {n(m9['mapa_zonas'][2]['r'], 2)}. La cuarta es una
        arbitraria, de r {n(m9['mapa_zonas'][3]['r'], 2)}, con los tamaños de los departamentos pero los
        municipios repartidos al azar: ahí los colores solo separan, a veces, zonas vecinas, y el dibujo es
        una mezcla sin manchas.</p>

{mapa_html('cap3-zonas9', f"Colombia · cuatro formas de partir el país en {ent(m9['n_zonas'])} zonas", controles=True)}

      <p>Ese percentil es respecto de un muestreador, no de «todos los trazados». Las particiones salen de
        hacer crecer {m9['n_zonas']} regiones contiguas desde semillas al azar: no son todas las posibles —son
        incontables— ni salen todas con la misma frecuencia, y otro muestreador podría poner la partición real
        en otro sitio. Y los dos extremos crecen con el número de sorteos —las primeras 200 particiones
        abarcan {n(m9['recorrido_200'], 2)} y las {ent(m9['n_particiones'])}, {n(m9['recorrido_contiguas'], 2)}—,
        así que para comparar conviene usar el tramo central. Al final del módulo, en una rejilla donde sí se pueden contar todos los trazados, se
        cuentan en vez de sortearlos.</p>

{sim('cap3-zonificacion', f"{ent(m9['n_particiones'])} trazados distintos del mismo país",
     f"La distribución de la correlación sobre {ent(m9['n_particiones'])} particiones de cada familia, en el mismo eje, con el trazado departamental real marcado. El segundo botón calcula las medias de zona sin ponderar.", 320,
     aria=_ARIA_ZONIFICACION)}

      <p>Y hay una segunda distribución con la que comparar. Si en vez de zonas contiguas
        se reparten los municipios <strong>al azar</strong>, sin mirar dónde están —conservando
        los tamaños reales—, la correlación media no es menor sino <strong>mayor</strong>:
        {firma(n(_ar['media'], 5))}, y la real cae en su percentil {firma(n(_ar['percentil_real'], 5))}.</p>

      <h3>En qué se diferencian las dos familias</h3>
      <p>La cuenta del módulo 8 sirve también aquí, ahora de municipios a zonas: qué parte de la
        varianza de la educación (<em>a</em>), de la del puntaje (<em>b</em>) y de su covarianza
        (<em>c</em>) queda entre zonas. Las partes dependen de cuánto
        cuente cada municipio, y la tabla da las dos maneras: por sus estudiantes, o uno por municipio.
        Dentro de una misma cuenta, si \(c/\sqrt{{ab}}\) es menor que 1, la correlación entre zonas
        sale más baja que entre municipios; si es mayor que 1, más alta.</p>

      <div class="table-wrapper">
        {TABLA_ROTULOS}
          <caption>Parte que queda entre las {ent(m9['n_zonas'])} zonas. Cada cifra es la media de {ent(m9['n_particiones'])} particiones.</caption>
          <thead><tr>{cab_rotulo('Cuenta y familia')}<th scope="col">Educación (a)</th>
            <th scope="col">Puntaje (b)</th><th scope="col">Covarianza (c)</th>
            <th scope="col">c/√(ab)</th></tr></thead>
          <tbody>
{_partes9}          </tbody>
        </table>
      </div>

{sim('cap3-descomposicion-zonas', f"Qué parte queda entre las {ent(m9['n_zonas'])} zonas",
     'La misma descomposición del módulo 8, ahora para las zonas: los departamentos reales, y la media de las contiguas y de las arbitrarias. '
     'El segundo grupo de botones elige cómo cuenta cada zona, por sus estudiantes o por sus municipios; las dos cuentas no se comparan entre sí.', 260,
     aria=_ARIA_DESCOMP9)}

      <p>Con las dos cuentas pasa lo mismo: las zonas de vecinos dejan entre ellas
        <strong>menos covarianza, en proporción a las dos varianzas</strong>, que las zonas al azar. La
        brecha entre {n(_co['media'], 3)} y {n(_ar['media'], 3)} va en ese mismo sentido. La tabla
        describe la diferencia; no demuestra su causa. Y habla de medias: por estudiantes,
        \(c/\sqrt{{ab}}\) es menor que 1 en el {firma(n(_ce['pct_factor_menor_1'], 1), ' %')} de las
        particiones contiguas, no en todas. La parte negativa de la covarianza quiere decir que, entre esas
        zonas, las dos variables se mueven de media en sentido contrario a como lo hacen entre
        municipios.</p>

      <div class="warning-box">
        <h4>Tres cuentas que no son la misma</h4>
        <p>Las correlaciones de este módulo cuentan <strong>cada zona una vez</strong>, grande o
        pequeña. Las partes de la tabla, en cambio, cuentan cada zona por sus estudiantes o por sus
        municipios. No dan lo mismo: con los departamentos reales y sin pesar a los estudiantes, la correlación es
        {firma(n(_sp['real'], 3))} si cada departamento cuenta una vez, y
        {firma(n(_pz['real']['por_municipios']['r_identidad'], 3))} si cuenta por sus municipios. Por
        eso la tabla sirve para comparar las dos familias, no para reconstruir una cifra del
        módulo.</p>
        <p>Repartir al azar tampoco conserva siempre la relación que había. En el módulo 8 la conservaba
        porque se repartían estudiantes, que cuentan todos igual. Aquí se reparten municipios. Si cada
        uno cuenta una vez, pasa casi lo mismo: la media de las arbitrarias es
        {firma(n(_sp['arbitrarias_media'], 3))} y la correlación entre los municipios sin agrupar,
        {n(_pie9['r_sin_ponderar'], 3)}. Contados por sus estudiantes pesan muy distinto: las tres
        partes ya no son iguales, y la media depende de cuántas zonas se hagan. Con {ent(_apz[0]['zonas'])} zonas al azar del mismo número
        de municipios, la media es {firma(n(_apz[0]['media'], 2))}; con {ent(_apz[-1]['zonas'])},
        {firma(n(_apz[-1]['media'], 2))}.</p>
        <p style="margin-bottom:0;"><strong>El ponderador no es lo que separa a las dos familias.</strong>
        Si las medias de zona se calculan sin pesar a los estudiantes, la brecha no se cierra: crece, de
        {firma(n(_sp['brecha_ponderada'], 3))} a {firma(n(_sp['brecha_sin_ponderar'], 3))}. Lo que sí
        hace es mover todas las cifras: las contiguas caen a {firma(n(_sp['contiguas_media'], 3))}, las
        arbitrarias a {n(_sp['arbitrarias_media'], 3)}, y la partición real, con
        {n(_sp['real'], 3)}, deja de ser una más y queda
        {n(_sp['real_desviaciones'], 1)} desviaciones típicas por encima de la media de las
        contiguas. <strong>Cómo se pesa es parte del trazado aunque no se dibuje.</strong></p>
      </div>

      <h3>El caso donde el trazado se elige a propósito</h3>
      <p>Si mover fronteras cambia resultados, alguien acabará moviéndolas a conveniencia. Eso
        tiene nombre —<em>gerrymandering</em>— y se ve mejor en una rejilla de juguete que en un
        mapa real, porque en la rejilla la aritmética queda a la vista y no hay que discutir
        ninguna política concreta.</p>

      <p>Una rejilla de {GY['lado']}×{GY['lado']} casillas, cada una un voto: {firma(ent(GY['n_A']))} del
        partido A y {firma(ent(GY['n_B']))} del B —el {firma(ent(GY['pct_A']), ' %')} para A—, repartida
        en {GY['n_distritos']} distritos <strong>contiguos</strong> de {GY['casillas_por_distrito']}
        casillas: cada distrito es de una sola pieza, y dos casillas son vecinas si comparten un lado,
        no solo una esquina —la contigüidad de torre del capítulo 6; los municipios de arriba usaban la de
        reina—. Proporcionalmente le tocarían {firma(n(GY['escanos_proporcionales'], 2))}
        escaños. Cortar la rejilla así se puede hacer de {firma(ent(GY['n_trazados']))} maneras (el mismo
        corte con los distritos numerados de otra forma es el mismo trazado), y están contadas todas:
        se enumeran, no se sortean. Con ellas A saca:</p>

      <div class="table-wrapper">
        <table>
          <caption>Escaños de A en los {ent(GY['n_trazados'])} trazados contiguos posibles.</caption>
          <thead><tr><th scope="col">Escaños de A</th><th scope="col">Trazados</th>
            <th scope="col">%</th></tr></thead>
          <tbody>
{_dist}          </tbody>
        </table>
      </div>

      <p>Con los mismos votos, el trazado decide entre {firma(ent(GY['escanos_min']))} y
        {firma(ent(GY['escanos_max']))} escaños de {GY['n_distritos']}. Nadie cambió un voto.
        Los porcentajes cuentan trazados posibles, no probabilidades: el mapa no se sortea, lo
        dibuja alguien.</p>

{tablero_gerry('cap3-gerry', 'La misma votación, tres trazados',
     f"Tres de los {ent(GY['n_trazados'])} trazados, uno por cada resultado posible, sobre las mismas casillas: {ent(GY['n_A'])} de A y {ent(GY['n_B'])} de B. Pulsa uno y mira qué distritos gana cada partido.")}

      <p>La conclusión del módulo no es que los mapas mientan, sino que <strong>la unidad
        geográfica es un parámetro del análisis</strong>, y como todo parámetro hay que
        declararlo, justificarlo y —cuando se puede— comprobar que el resultado no depende de
        él. Publicar un solo trazado sin decir que hay muchos más es publicar media conclusión.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 10 · La falacia ecológica
# =====================================================================
_nu = m10["nube_individual"]
# LAS TRES ESCALAS, DIBUJADAS (2026-10-27). El título promete «la nube individual contra la nube agregada» y el
# pie, «la misma relación vista entre municipios»; hasta entonces solo se dibujaba la curva individual y las
# otras escalas eran una r en la lectura. Las dos nubes vienen ahora del JSON (`nube_municipal`,
# `nube_departamental`), y el auditor rehace sus r desde los puntos.
_NM, _ND = m10["nube_municipal"], m10["nube_departamental"]
_niv0, _niv9 = m10["niveles_edu"][_nu[0]["nivel"]], m10["niveles_edu"][_nu[-1]["nivel"]]
_PIE_FALACIA = ("Los mismos estudiantes a tres escalas y sobre los mismos ejes: la media de cada nivel "
                "educativo de la madre, con una desviación típica a cada lado; cada municipio como un "
                "punto; cada departamento como otro. El tamaño del punto es el número de estudiantes.")
_ARIA_FALACIA = (
    "Gráfico de dispersión con el nivel educativo de la madre en el eje horizontal, de "
    f"{_nu[0]['nivel']} («{_niv0}») a {_nu[-1]['nivel']} («{_niv9}»), y el puntaje global medio en el "
    "vertical, con los mismos ejes en las tres vistas. Los botones eligen la escala. Estudiantes: la "
    f"media de cada uno de los {len(_nu)} niveles, en verde, de {ent(_nu[0]['media'])} a "
    f"{ent(_nu[-1]['media'])} puntos, con una banda verde pálida de una desviación típica a cada lado, de "
    f"{ent(min(f['sd'] for f in _nu))} a {ent(max(f['sd'] for f in _nu))} puntos, que es lo que la media "
    f"esconde. Municipios: {ent(len(_NM['x']))} puntos azules, uno por municipio y del tamaño de sus "
    f"estudiantes, entre {n(min(_NM['x']), 1)} y {n(max(_NM['x']), 1)} de nivel medio, con la curva "
    f"individual de fondo en gris discontinuo. Departamentos: {ent(len(_ND['x']))} puntos naranjas, "
    "igual. La lectura da la escala, cuántos puntos hay y la correlación medida a cuatro escalas: entre "
    "estudiantes, entre municipios, entre municipios ponderados por sus estudiantes y entre "
    "departamentos.")
_barr = "".join(fila(ent(b["umbral"]), ent(b["n_municipios"]), n(b["r"], 5))
                for b in m10["barrido"])
# Lo que imprimen los bloques del barrido sale de la misma tabla (R3 · T3.3): cuatro umbrales de los seis.
_BM10 = {b["umbral"]: b for b in m10["barrido"]}
_sal_m10 = "\n".join(f"#&gt; n &gt;= {u:5d}  {_BM10[u]['n_municipios']:4d} municipios  r = {_BM10[u]['r']:+.4f}"
                     for u in (0, 30, 300, 1000))
_TABS_M10 = tabs(
    'El barrido de umbral',
    """library(data.table)
v &lt;- fread("entrega/datos/cap3_municipios_edu_madre.csv",
           colClasses = c(divipola = "character"))

for (u in c(0, 30, 300, 1000)) {
  s &lt;- v[n &gt;= u]
  cat(sprintf("n &gt;= %5d  %4d municipios  r = %+.4f\\n",
              u, nrow(s), cor(s$x, s$p)))
}
""" + _sal_m10,
    """import pandas as pd
v = pd.read_csv("entrega/datos/cap3_municipios_edu_madre.csv",
                dtype={"divipola": str})

for u in (0, 30, 300, 1000):
    s = v[v["n"] >= u]
    print(f"n >= {u:5d}  {len(s):4d} municipios  r = {s.x.corr(s.p):+.4f}")
""" + _sal_m10)
# R3 · T3.1 (lec:C3-22, lec:C3-26): el caso del estrato, con las cifras del propio capítulo. Sale de `m11.estrato`,
# que publica R: la r entre estudiantes, las tres cuentas municipales y el intervalo de la primera.
_EST10 = m11["estrato"]
_B0_10, _B1_10 = _EST10["barrido"][0], _EST10["barrido"][-1]
if not (_EST10["r_individuo"] > 0 > _EST10["r_sin_umbral"] and _B0_10["lo"] < 0 < _B0_10["hi"]
        and 0.05 < _B0_10["p"] < 0.10 and _B1_10["p"] < 0.05
        and _EST10["r_ponderada"] > 0.5 and _EST10["r_umbral_1000"] > 0.5 and _B1_10["umbral"] == 1000
        and [x["n"] for x in _EST10["niveles"]] and sum(x["n"] for x in _EST10["niveles"]) == _EST10["n_estudiantes"]
        and all(_EST10["barrido"][i]["r"] <= _EST10["barrido"][i + 1]["r"] + 0.06
                for i in range(len(_EST10["barrido"]) - 1))):
    sys.exit("PARADO: el caso del estrato del módulo 10 dice que la r entre estudiantes es positiva y la municipal "
             "sin filtrar es negativa y no se distingue de cero, y que ponderando o quitando los pequeños es fuerte; "
             "`m11.estrato` ya no lo sostiene")
_barr_est = "".join(fila(ent(b["umbral"]), ent(b["n_municipios"]), n(b["r"], 5), f"{n(b['lo'], 3)} a {n(b['hi'], 3)}")
                    for b in _EST10["barrido"])


MOD10 = cabecera(
    10, "La falacia ecológica", "The ecological fallacy",
    "Distinguir una correlación entre agregados de una correlación entre individuos, y saber por qué no se deducen."
) + f"""      <p>El módulo 8 dejó una escalera: la misma relación mide
        {n(m10['r_individuo'], 5)} entre estudiantes, {n(m10['r_municipio'], 5)} entre
        municipios y {n(m10['r_departamento'], 5)} entre departamentos. La pregunta que queda
        es qué se puede decir con cada una, y la respuesta es una cautela con nombre propio:
        <strong>una correlación entre agregados no se deduce, sin más, a los individuos que los
        componen</strong>. <span data-afirma="c3-m10-02">Los estudios ecológicos son los que se basan en datos agregados
        <cite class="cita" data-ref="robinson1950ecological" data-via="moraga2019geospatial" data-loc="§5.5"></cite></span>,
        y <span data-afirma="c3-m10-01">esos estudios pueden incurrir en la falacia ecológica, que ocurre cuando las asociaciones
        estimadas con variables medidas a nivel agregado llevan a conclusiones distintas de las del mismo análisis con
        las variables medidas por individuo <cite class="cita" data-ref="moraga2019geospatial" data-loc="§5.5"></cite></span>.
        Caer en ella es incurrir en un error de inferencia —la explicación es del capítulo, no de esa fuente—: dar por
        válido para las personas que componen los agregados lo que solo se midió entre agregados. Ya
        <span data-afirma="c3-m10-03"><cite class="cita" data-ref="gehlke1934certain" data-loc="p. 170" data-modo="narrativa"></cite>
        advirtieron que una correlación relativamente alta por sectores censales podría darse con los rasgos
        completamente disociados en los individuos</span>.</p>

      <p>Es un límite emparentado con el que el <a href="capitulo-1-datos-espaciales.html">módulo 1 del capítulo 1</a>
        trata a propósito de un mapa de puntos. Aquí pasa algo análogo con una correlación entre agregados:
        <em>documenta</em> una relación entre unidades, y de ella no se <em>deduce</em> lo que ocurre dentro de ellas.
        La diferencia es que aquí se puede medir qué se pierde.</p>

      <p>Aquí las tres cifras son positivas, así que la falacia no salta a la vista
        —más abajo, con el estrato, la <em>r</em> municipal sin ponderar cambia de signo,
        aunque su intervalo contiene el cero—. Pero la magnitud cambia lo
        bastante como para que una política dimensionada con la cifra departamental esté
        hablando de otra cosa que una dimensionada con la individual.</p>

{sim('cap3-falacia', 'La nube individual contra la nube agregada', _PIE_FALACIA, 340,
     aria=_ARIA_FALACIA)}

      <p>Y hay una variante del error que es más sutil y más frecuente: <strong>la cifra
        agregada depende de a quién se deja entrar</strong>. Si se filtran los municipios por
        tamaño, la correlación se mueve sola:</p>

      <div class="table-wrapper">
        <table>
          <caption>Correlación municipal según el umbral de estudiantes por municipio.</caption>
          <thead><tr><th scope="col">Umbral (n ≥)</th><th scope="col">Municipios</th>
            <th scope="col">r</th></tr></thead>
          <tbody>
{_barr}          </tbody>
        </table>
      </div>

      <p>De {firma(n(m10['barrido'][0]['r'], 5))} sin filtrar a
        {firma(n(m10['barrido'][-1]['r'], 5))} con los municipios de mil estudiantes o más. Y
        ponderando por el número de estudiantes en vez de filtrar,
        {firma(n(m10['r_municipio_ponderado'], 5))}. Ninguna de las tres está mal calculada;
        las tres responden preguntas distintas, y <strong>publicar una sola sin decir cuál
        convierte una decisión metodológica en un hecho</strong>.</p>

      <h3>Un caso donde el signo cambia: el estrato</h3>
      <p>Con la educación de la madre las cifras de arriba son todas positivas, y la falacia cabe en una
        diferencia de tamaño. Con otra pareja de variables del mismo archivo cabe en el signo. A cada estudiante el
        archivo le asigna el estrato de su vivienda, de {_EST10['niveles'][0]['estrato']} a
        {_EST10['niveles'][-1]['estrato']}, y la pregunta es si el estrato y el puntaje van juntos. La respuesta se
        deduce en cuatro pasos, sobre {firma(ent(_EST10['n_estudiantes']))} estudiantes que tienen estrato y puntaje.</p>

      <ol>
        <li><strong>Entre estudiantes</strong>, el estrato de la vivienda y el puntaje se mueven juntos, y poco:
          r = {firma(n(_EST10['r_individuo'], 5))}.</li>
        <li><strong>Un punto por municipio.</strong> El estrato medio de un municipio es el promedio de los
          números de estrato, de 1 a 6, de sus estudiantes, y su puntaje medio es el promedio de sus puntajes
          (tratar el estrato, una categoría ordenada, como un número es la misma convención que el módulo 8 aplica a
          la educación de la madre). Con esa pareja de promedios en cada uno de los
          {ent(_EST10['n_municipios'])} municipios con estudiantes, se correlacionan los promedios contando cada
          municipio una vez: r = {firma(n(_EST10['r_sin_umbral'], 5))}, con un intervalo del 95 % de
          {n(_B0_10['lo'], 3)} a {n(_B0_10['hi'], 3)}, que contiene el cero por muy poco (p = {n(_B0_10['p'], 3)}). Entre
          municipios, tomados así, la correlación no se distingue de cero al nivel del 5 %, aunque casi.</li>
        <li><strong>Los mismos municipios, pesados por sus estudiantes</strong>: r =
          {firma(n(_EST10['r_ponderada'], 5))}.</li>
        <li><strong>Solo los {ent(_EST10['n_municipios_umbral_1000'])} municipios de mil estudiantes o más</strong>: r =
          {firma(n(_EST10['r_umbral_1000'], 5))}, con un intervalo de {n(_B1_10['lo'], 3)} a {n(_B1_10['hi'], 3)}.</li>
      </ol>

      <p>Las tres cuentas municipales están bien hechas y no coinciden entre sí ni con la de los estudiantes. De las
        cuatro cifras sale lo que se puede deducir y lo que no. Se puede deducir que la correlación entre promedios
        municipales depende de cómo se cuenta cada municipio y de cuáles entran, porque tres cuentas correctas dan
        {n(_EST10['r_sin_umbral'], 3)}, {n(_EST10['r_ponderada'], 3)} y {n(_EST10['r_umbral_1000'], 3)} sobre las
        mismas variables. No se puede deducir, de ninguna de las tres, lo que pasa entre estudiantes: sigue en
        {n(_EST10['r_individuo'], 3)}, y con la primera cuenta ni el signo coincide. Y el barrido de umbrales de la tabla de abajo
        muestra que la cifra municipal sube al quitar municipios pequeños; por qué se comportan así los pequeños no
        lo mide este capítulo, y no se afirma. Es la falacia ecológica sin necesidad de ninguna historia que la
        explique: basta con ver que el agregado y el individuo no cuentan lo mismo.</p>

      <div class="table-wrapper">
        <table>
          <caption>Correlación municipal entre el estrato medio y el puntaje medio, según el umbral de estudiantes por municipio.</caption>
          <thead><tr><th scope="col">Umbral (n ≥)</th><th scope="col">Municipios</th>
            <th scope="col">r</th><th scope="col">Intervalo del 95 %</th></tr></thead>
          <tbody>
{_barr_est}          </tbody>
        </table>
      </div>

      <div class="key-insight">
        <p style="margin:0;">La regla práctica: una correlación ecológica es válida como
        afirmación <em>sobre las unidades</em> —«los departamentos con madres más educadas
        puntúan más»— y no como afirmación sobre personas. Para lo segundo hace falta el dato
        individual, o un modelo que declare explícitamente cómo salta de un nivel al otro.</p>
      </div>

{nota_datos(
    f"Los dos bloques de abajo leen {enlace_datos('edu_madre')}, el archivo del módulo 8. {FRASE_TERCEROS} "
    f"{ATRIB_ICFES}; los municipios son {ATRIB_DANE}.", varios=False, cola=AVISO_CODIGO_CORTO)}{_TABS_M10}

{quiz_html('cap3-unidades', f'{_EN_LETRA[_N_Q["cap3-unidades"]].capitalize()} preguntas sobre las unidades',
           f'{_EN_LETRA[_N_Q["cap3-unidades"]].capitalize()} preguntas sobre los módulos {_tramos(_cubre("cap3-unidades"))}: '
           'la escala, la zonificación y lo que se concluye.')}
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 11 · Cartografía y ética
# =====================================================================
_tipo = "".join(fila_rotulo(t["tipo"], ent(t["unidades"]), ent(t["n"]), n(t["media"], 5))
                for t in m11["por_tipo"])
_PT = {t["tipo"]: t for t in m11["por_tipo"]}
_TM, _TI, _TA, _TS = (_PT["Municipio"], _PT["Isla"], _PT["Área no municipalizada"],
                      _PT["Sin clasificar en DIVIPOLA vigente"])
_SINE = {x["tipo"]: x["n"] for x in m11["sin_estudiantes"]}
if not (_TI["unidades"] == _TS["unidades"] == 1 and _TA["unidades"] - _TA["con_estudiantes"] == _SINE["Área no municipalizada"]
        and _TM["unidades"] - _TM["con_estudiantes"] == _SINE["Municipio"]
        and sum(_SINE.values()) == len(D["visto"]["m11"]["sin_estudiantes"])
        and _TM["media"] > _TI["media"] > _TA["media"] > _TS["media"]
        and sum(t["n"] for t in m11["por_tipo"]) == _PB["con_educacion_madre_en_mapa"]["n"]
        and m11["sin_poligono"]["casos_documentados"][1]["nombre"] == "Mapiripana"
        and m11["sin_poligono"]["casos_documentados"][1]["codigo_usado_por_icfes"] == "94663"
        and m11["sin_poligono"]["casos_documentados"][0]["nombre"] == "Belen de Bajira"
        and m11["sin_poligono"]["casos_documentados"][0]["codigo_divipola_oficial"] == "27493"
        and m11["sin_poligono"]["casos_documentados"][0]["nombre_oficial"] == "NUEVO BELEN DE BAJIRA"):
    sys.exit("PARADO: el módulo 11 define los cuatro tipos (una isla, un municipio sin clasificar que es Mapiripana) "
             "y dice cuántas áreas y municipios no aportan estudiantes; `m11.por_tipo` ya no lo sostiene")
_est = m11["estrato"]
_sp11 = m11["sin_poligono"]
_b0, _b1 = _est["barrido"][0], _est["barrido"][-1]
if not (_b0["lo"] < 0 < _b0["hi"] and 0.05 < _b0["p"] < 0.10 and _b1["lo"] > 0.4
        and _b1["n_fuera"] > 0.8 * _est["n_municipios"]):
    sys.exit("PARADO: el módulo 11 dice que sin filtrar la r del estrato no se distingue de cero, y que la fuerte "
             "exige quitar casi nueve de cada diez municipios")
# R4 · T4.2: son LECTURAS RECOMENDADAS (cita sin localizador, sin `data-afirma`): lo que dice de cada una `que_es` es
# lo que la ficha leída anuncia (la página de inicio de Mapping Inequality, el resumen de Lum e Isaac en Crossref).
_CLAVE_CASO = {"redlining": "nelson2023mapping", "predictiva": "lum2016predict"}
if set(_CLAVE_CASO) != {c["id"] for c in m11["casos_citados"]}:
    sys.exit("PARADO: las lecturas recomendadas del módulo 11 ya no son las dos que tienen cita")
_casos = "".join(
    f"""        <li><strong>{c['titulo']}</strong>. {c['que_es']}
          <cite class="cita" data-ref="{_CLAVE_CASO[c['id']]}"></cite>.
          <br><span class="text-sm text-gray-500">{c['fuente']} · <a href="{c['url']}">{c['url']}</a></span></li>\n"""
    for c in m11["casos_citados"])
# Las unidades sin un solo estudiante (el mapa de presencia): las cuenta R y las nombra `visto.m11`.
_SIN = D["visto"]["m11"]["sin_estudiantes"]
_PRES = next(c for c in M["municipios"]["capas"] if c["id"] == "presencia")
# El color que una descripción NOMBRA sale del color que la capa PINTA (R2 · V-06): el marrón de la presencia pasó a
# naranja y la descripción siguió diciendo «café». Un hex que no esté aquí para el ensamblado: se añade con su nombre.
_COLOR_NOMBRE = {"#FF6600": "naranja", "#1a7358": "verde", "#c7d8d0": "gris verdoso"}
def _cn(capa, k):
    h = capa["colores"][k]
    if h not in _COLOR_NOMBRE:
        sys.exit(f"PARADO: la capa «{capa['id']}» pinta {h} y ninguna descripción sabe cómo se llama ese color")
    return _COLOR_NOMBRE[h]
_dep_sin = []
for x in _SIN:
    if x["depto"] not in _dep_sin:
        _dep_sin.append(x["depto"])
if _PRES["tam"][0] != len(_SIN):
    sys.exit("PARADO: el mapa de presencia cuenta unas unidades sin estudiantes y `visto.m11` nombra otras")
MOD11 = cabecera(
    11, "Cartografía y ética", "Maps, classification and consequence",
    "Reconocer que el sesgo entra por la unidad geográfica, y qué obligaciones impone eso al que dibuja el mapa."
) + f"""      <p>Los diez módulos anteriores han establecido una cosa técnica: la unidad geográfica y
        el esquema de clases son parámetros del análisis, y moverlos mueve el resultado. Este
        módulo saca la consecuencia. Cuando un mapa se usa para decidir —dónde va el
        presupuesto, quién recibe crédito, dónde patrulla la policía—, <strong>esos parámetros
        dejan de ser técnicos</strong>.</p>

      <p>El orden importa: primero la medida, después el juicio. La medida es la del módulo 10, con un caso
        colombiano donde el dato está a mano.</p>

      <h3>El estrato: la misma variable, según a quién se deja entrar</h3>
      <p>La estratificación socioeconómica es una clasificación oficial que se dibuja en mapas:
        <span data-afirma="c3-m11-01">clasifica en estratos los inmuebles residenciales que deben recibir servicios
        públicos, y su unidad es el inmueble residencial, aunque el resultado se georreferencia, en las áreas urbanas,
        por manzana, lado de manzana o vivienda y, en las rurales, por predio con vivienda
        <cite class="cita" data-ref="dane-estratificacion"></cite></span>.
        <span data-afirma="c3-m11-02">Permite cobrar de manera diferencial los servicios públicos, asignar subsidios y
        cobrar contribuciones, pero no determina el valor de las tarifas <cite class="cita" data-ref="dane-estratificacion"></cite></span>.
        Es cartografía estadística con consecuencia material. El módulo 10 la correlacionó con el puntaje de Saber 11
        entre estudiantes y entre municipios; aquí interesa qué significa esa diferencia para quien escribe un informe. El estrato medio
        municipal y el puntaje, sobre {firma(ent(_est['n_estudiantes']))} estudiantes en
        {firma(ent(_est['n_municipios']))} municipios, dan:</p>

      <div class="warning-box">
        <h4>La misma variable: de una r que no se distingue de cero a una fuerte</h4>
        <p>Sin filtrar, r = {firma(n(_est['r_sin_umbral'], 5))}, con un intervalo del 95 % de
        {n(_b0['lo'], 3)} a {n(_b0['hi'], 3)} y p = {n(_b0['p'], 3)}: no se distingue de cero al nivel del 5 %,
        aunque casi. Con los
        {ent(_est['n_municipios_umbral_1000'])} municipios de mil estudiantes o más,
        r = {firma(n(_est['r_umbral_1000'], 5))} (de {n(_b1['lo'], 3)} a {n(_b1['hi'], 3)}):
        positiva y fuerte.</p>
        <p style="margin-bottom:0;">Para pasar de una a otra hay que dejar fuera
        {firma(ent(_b1['n_fuera']))} de los {ent(_est['n_municipios'])} municipios, el
        {n(_est['pct_fuera_umbral_1000'], 1)} %. Un informe que citara la primera cifra diría que el
        estrato y el puntaje no tienen que ver; otro que citara la segunda, que van de la mano; y
        ninguno mentiría en un número. Lo que cambia es de qué municipios se habla, y eso es lo que
        el informe tiene que decir.</p>
      </div>

      <h3>Quien no tiene polígono no sale en el mapa</h3>
      <p>Hay un sesgo anterior a cualquier clasificación: existir en la capa. La cohorte trae
        {firma(ent(_sp11['n_estudiantes']))} estudiantes —el
        {firma(n(_sp11['pct_cohorte'], 5), ' %')}— cuyo código de municipio
        <strong>no corresponde a ningún polígono</strong> del marco geoestadístico:
        <strong>no salen en el mapa</strong>. Estudian en colegios de
        Belén de Bajirá, <span data-afirma="c3-m11-05">un territorio que Chocó y Antioquia se han disputado: una sentencia
        del Consejo de Estado, Sección Primera, del 22 de noviembre de 2007, vio en la creación del municipio un intento
        de poner fin a esa controversia limítrofe, que le corresponde definir al Congreso, y declaró la nulidad de la
        ordenanza que lo creó
        <cite class="cita" data-ref="consejoestado2007bajira" data-loc="p. 2; p. 9; pp. 11–12"></cite></span>. Esa
        sentencia es de 2007 y el DIVIPOLA vigente lista hoy un municipio con el código
        {m11['sin_poligono']['casos_documentados'][0]['codigo_divipola_oficial']} y el nombre «{m11['sin_poligono']['casos_documentados'][0]['nombre_oficial']}»:
        este capítulo no reconstruye lo que ocurrió entre una cosa y otra, porque ninguna fuente de las que se
        leyeron lo cuenta. Hoy tres
        registros dan tres respuestas distintas: el DIVIPOLA lo reconoce con un código, el ICFES codifica a sus
        estudiantes con otro, y la cartografía no tiene polígono para él. Son los de la fila {_F('sin_poligono')} de la tabla del
        módulo 2; los {ent(_sp11['n_estudiantes_perdidos_escalera'])} del módulo 8 son una parte de ellos: los que
        además contestaron la educación de la madre.</p>

      <p>El efecto sobre las cifras es pequeño —al quitar a esos {ent(_sp11['n_estudiantes_perdidos_escalera'])}, la
        correlación departamental se mueve {firma(n(_sp11['desvio_departamental'], 5))}— y el efecto sobre las personas no lo es:
        esos estudiantes existen en la tabla y no en el mapa, así que cualquier política
        asignada cartográficamente los salta.</p>

      <p>El mapa que sigue enseña lo contrario. Belén de Bajirá no sale en él, porque no tiene polígono; lo
        que dibuja son las unidades que <strong>sí están en el mapa y no aportan ni un estudiante</strong>:
        {firma(ent(_PRES['tam'][0]))} áreas y municipios de {enumera(_dep_sin)}, de los cuales
        {ent(_SINE['Área no municipalizada'])} son áreas no municipalizadas y {ent(_SINE['Municipio'])}, municipios.
        Es una variable de dos valores —hay estudiantes o no los hay—, así que se pinta con dos colores sin orden, y no
        con una rampa.</p>

{mapa_html('cap3-presencia', f"Municipios y áreas no municipalizadas sin un solo estudiante en Saber 11 de {D['fuente']['anio']} (periodo {D['fuente']['periodo']})")}

      <p>Que falten estudiantes no se reparte por igual entre los tipos de unidad: de las {ent(_TA['unidades'])} áreas
        no municipalizadas, {ent(_SINE['Área no municipalizada'])} no aportan ninguno, y de los
        {ent(_TM['unidades'])} municipios, {ent(_SINE['Municipio'])}. La capa se clasifica en cuatro tipos. Un <strong>municipio</strong> es la unidad corriente. Una <strong>isla</strong> es la de San Andrés,
        una sola unidad <span data-afirma="c3-m11-03">que el DANE no cuenta como municipio
        <cite class="cita" data-ref="dane-divipola-metodologia" data-loc="p. 14"></cite></span>. Un <strong>área no
        municipalizada</strong> <span data-afirma="c3-m11-04">es una división del departamento que no forma parte de ningún
        municipio determinado, y antes se llamaba «corregimiento departamental»
        <cite class="cita" data-ref="dane-divipola-metodologia" data-loc="p. 14; p. 18"></cite></span>.
        Y <strong>sin clasificar en DIVIPOLA vigente</strong> es Mapiripana, que el ICFES registra con el código
        {m11['sin_poligono']['casos_documentados'][1]['codigo_usado_por_icfes']}, un código que el DIVIPOLA vigente
        no lista; este capítulo no averigua en qué unidad del DIVIPOLA vigente está ese territorio. Con esa clasificación, la misma capa permite ver otra
        brecha, esta sí grande: el puntaje medio no es igual en todos los tipos.</p>

      <div class="table-wrapper">
        {TABLA_ROTULOS}
          <caption>Puntaje global medio por tipo de entidad territorial, sobre los estudiantes que contestaron la educación de la madre y estudian en una unidad del mapa (fila {_F('con_educacion_madre_en_mapa')} de la tabla del módulo 2).</caption>
          <thead><tr>{cab_rotulo('Tipo')}<th scope="col">Unidades</th><th scope="col">Estudiantes</th>
            <th scope="col">Puntaje medio</th></tr></thead>
          <tbody>
{_tipo}          </tbody>
        </table>
      </div>

      <p>La brecha es la de un municipio, con {n(_TM['media'], 2)} puntos de media sobre {ent(_TM['n'])}
        estudiantes, frente a un área no municipalizada, con {n(_TA['media'], 2)} sobre {ent(_TA['n'])}, repartidos
        en {ent(_TA['con_estudiantes'])} áreas de las {ent(_TA['unidades'])} que hay. La media es la de los
        estudiantes, cada uno contado una vez, y no la media de las medias de las unidades. Y los
        {ent(_TS['n'])} de «sin clasificar» no son los {ent(_sp11['n_estudiantes'])} de Belén de Bajirá: son
        estudiantes de una unidad que sí tiene polígono y cuyo código el DIVIPOLA vigente no reconoce, mientras que
        los de Belén de Bajirá estudian en un código que no tiene polígono.</p>

      <h3>Dos lecturas para seguir el patrón</h3>
      <p>Una clasificación por zonas que acaba usándose para decidir sobre personas no es un problema
        solo de este dato. Dos lecturas recomendadas para seguirlo en otros campos, el crédito y la
        vigilancia policial:</p>

      <ul>
{_casos}      </ul>

      <div class="key-insight">
        <p style="margin:0;">No hace falta mala fe: basta con que
        <strong>la unidad geográfica sustituya al individuo</strong>. Un mapa asigna a cada
        persona el valor de su zona, y a partir de ahí la zona decide. Eso es la falacia
        ecológica del módulo 10 convertida en política, y es el motivo por el que el MAUP no es
        una curiosidad metodológica.</p>
      </div>

      <p>Las obligaciones que se derivan son técnicas, no morales, y por eso se pueden exigir:
        <strong>declarar</strong> la unidad, el esquema, el <em>k</em> y el filtro;
        <strong>comprobar</strong> que la conclusión aguanta otras elecciones razonables; y
        <strong>decir quién falta</strong> del mapa. Las tres se han hecho en este capítulo, y
        las tres se pueden pedir a cualquier mapa que llegue con una decisión detrás.</p>
""" + CIERRE_FUENTES


# =====================================================================
# MÓDULO 12 · Autoevaluación y ejercicios guiados
# =====================================================================
def valor_paso(v):
    """El valor de un paso de solución, formateado SEGÚN SU TIPO (R3 · T3.4, lec:C3-30).

    Las soluciones traían los reales con diez decimales («0.1002125012») porque el valor del JSON se
    imprimía tal cual. La regla del capítulo son cinco decimales —decisión de Javier, y no se cambia— y
    los conteos van enteros: ni «43.00000» sobre un conteo ni diez cifras sobre una medida."""
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return ", ".join(valor_paso(x) for x in v)
    if isinstance(v, int):
        return ent(v)
    if isinstance(v, float):
        return n(v)
    return str(v)


def _codigo(texto):
    """El texto de un ejercicio con sus `trozos de código` marcados como código."""
    return re.sub(r"`([^`]+)`", lambda m: "<code>" + _html.escape(m.group(1)) + "</code>", texto)


def ejercicio(k, e, datos="", codigo=""):
    """El marcado de la CASA, no uno inventado.

    La primera versión usaba `data-ejercicio` y `.ejercicio-solucion`, que
    no existen: `cuenta_sitio.py` contaba **cero ejercicios** sobre un
    capítulo que tenía cuatro, el desplegable no se cableaba, y el
    Checkpoint 2 exige que los tres capítulos del Corte I compartan el
    mismo conjunto de selectores. Es el mismo modo de fallo que la clase
    `.simulador-lienzo` inventada de A.13: marcado plausible que no
    existe, sin ningún error en consola.

    R5 · T5.2: como en los capítulos 1 y 2, cada ejercicio dice de qué módulo es (`modulos`, que escribe R), trae
    una pista y, detrás de la lectura, el código en R y en Python que da las cifras de la tabla.
    """
    pasos = "".join(fila_rotulo(p["paso"], celda_ancha(valor_paso(p["valor"]), "44cqw")) for p in e["pasos"])
    # T5.2 (verificación): en el teléfono la caja mide 238 px, y con el relleno de la plantilla la columna «Paso» se
    # quedaba en una tercera parte y partía palabras. La tabla de un ejercicio tiene dos columnas: ocupa el ancho, con
    # menos relleno, y el rótulo toma lo que la celda del valor no usa. Sin tocar la plantilla.
    # El relleno va en una regla, y no celda a celda: el auditor de texto lee cada `<td>` sin atributos.
    pasos = (pasos.replace('z-index:1;">', 'z-index:1; max-width:none;">')
             .replace('<span style="display:block; max-width:42cqw;">', '<span style="display:block;">'))
    regla = ('<style>table.tabla-ejercicio.tabla-ejercicio > * > tr > * { padding: 0.5rem 0.4rem; }</style>\n'
             if k == 1 else "")
    mods = e["modulos"] if isinstance(e["modulos"], list) else [e["modulos"]]
    de = f"{'Módulo' if len(mods) == 1 else 'Módulos'} {enumera([str(m) for m in mods])}"
    return f"""
        <div class="ejercicio-guiado">
          <p class="ejercicio-enunciado"><span class="ejercicio-numero">{k}.</span><strong>{e['titulo']}.</strong>
            <span class="ejercicio-modulo text-sm">({de}.)</span>
            {_codigo(e['enunciado'])}</p>
{datos}          <div class="ejercicio-acciones">
            <button type="button" class="ejercicio-boton" aria-expanded="false" aria-controls="cap3-e{k}-pista">
              <i class="fas fa-lightbulb" aria-hidden="true"></i> Pista <i class="fas fa-chevron-down" aria-hidden="true"></i>
            </button>
            <button type="button" class="ejercicio-boton" aria-expanded="false" aria-controls="cap3-e{k}-sol">
              <i class="fas fa-key" aria-hidden="true"></i> Solución <i class="fas fa-chevron-down" aria-hidden="true"></i>
            </button>
          </div>
          <div class="ejercicio-panel pista" id="cap3-e{k}-pista" hidden>
            <p style="margin:0;">{_codigo(e['pista'])}</p>
          </div>
          <div class="ejercicio-panel solucion" id="cap3-e{k}-sol" hidden>
            {regla}{TABLA_ROTULOS.replace('<table ', '<table class="tabla-ejercicio" ').replace('overflow:visible;', 'overflow:visible; width:100%;')}
              <caption>Los pasos de la solución, calculados en R.</caption>
              <thead><tr>{cab_rotulo('Paso')}<th scope="col">Valor</th></tr></thead>
              <tbody>
{pasos}
              </tbody>
            </table>
            <p class="ejercicio-lectura">{_codigo(e['lectura'])}</p>
{codigo}          </div>
        </div>
"""


# Cada ejercicio dice de qué archivos sale (R3 · T3.3): los del extracto, con su enlace de descarga. Los nombres que
# se enlazan salen de `EX`; el orden es el de los ejercicios de `genera_soluciones.R`.
_DATOS_EJ = {
    1: ("cap3_municipios_conteo_puntaje.csv",),
    2: ("cap1_nc.gpkg",),
    3: ("cap1_municipios.gpkg", "cap2_municipios.gpkg"),
    4: ("cap1_municipios.gpkg",),
    5: ("cap1_municipios.gpkg", "cap2_municipios.gpkg"),
    6: ("cap3_departamentos.csv", "cap2_municipios.gpkg"),
    7: ("cap1_municipios.gpkg",),
    8: ("cap3_municipios_conteo_puntaje.csv", "cap1_municipios_reina.gal", "cap2_municipios.gpkg",
        "cap1_municipios.gpkg"),
    9: ("cap3_saber11_submuestra.csv",),
    10: ("cap1_municipios.gpkg", "cap2_municipios.gpkg"),
}
_CLAVE_ARCHIVO = {EX[c]["archivo"]: c for c in EX if isinstance(EX[c], dict) and "archivo" in EX[c]}
if any(a not in _CLAVE_ARCHIVO for fs in _DATOS_EJ.values() for a in fs):
    sys.exit("PARADO: un ejercicio lee un archivo que `extracto` no publica")
# R3 · V-02: los ejercicios que CRUZAN por el código del municipio (o del departamento) un CSV que lo trae llevan la
# advertencia del cero inicial. Uno que lee solo capas, con el código ya como texto, o que agrupa sin cruzar, no.
_EJ_CON_CODIGO = {k for k, fs in _DATOS_EJ.items()
                  if any(a.endswith(".csv") and "divipola" in EX[_CLAVE_ARCHIVO[a]]["columnas"] for a in fs)
                  and any(a.endswith((".gpkg", ".gal")) for a in fs)}
_EJ_CON_COD_DEP = {k for k, fs in _DATOS_EJ.items() if "cap3_departamentos.csv" in fs}
if _EJ_CON_CODIGO != {8} or _EJ_CON_COD_DEP != {6}:
    sys.exit("PARADO: la advertencia del cero inicial va en los ejercicios que cruzan un CSV con código por ese código "
             f"(el 8; el 6 con el del departamento), y ahora son {sorted(_EJ_CON_CODIGO)} y "
             f"{sorted(_EJ_CON_COD_DEP)}")


def _datos_ejercicio(k):
    fs = _DATOS_EJ[k]
    extra = ""
    if k == 9:
        sm = EX["submuestra"]
        extra = (f" Son {ent(sm['filas'])} estudiantes de Saber 11 sin ningún identificador: solo el código del "
                 "municipio del colegio, el estrato de la vivienda y el puntaje global. "
                 f"{FRASE_TERCEROS} {ATRIB_ICFES}, y la submuestra se publica bajo la misma licencia.")
    if k in _EJ_CON_CODIGO:
        extra += " " + AVISO_CODIGO_CORTO
    if k in _EJ_CON_COD_DEP:
        extra += " " + AVISO_CODIGO_DEP
    enl = [enlace_datos(_CLAVE_ARCHIVO[a]) for a in fs]
    return (f'          <p class="text-sm ejercicio-datos" style="margin:0.25rem 0 0.5rem;">Datos: '
            f'{enumera(enl)}, en <code>{CARPETA_DATOS}/</code>.{extra}</p>\n')


# ---------------------------------------------------------------------
# R5 · T5.2: el código de cada ejercicio
# ---------------------------------------------------------------------
# Cada solución lleva, detrás de su lectura, el código que da las cifras de su tabla, en R y en Python. El de R
# hace las mismas operaciones que `genera_soluciones.R`, con la misma semilla, y sus `#>` son campos del JSON de
# soluciones: `verifica_bloques.py` los ejecuta y los contrasta, también con `--fuera`, que corre cada bloque solo
# y sin más datos que `entrega/datos/`. En Python, lo que no sortea nada da las mismas cifras; lo que sortea (E8)
# da otras particiones —numpy y R no comparten generador—, y entonces se imprime la conclusión, que es la misma.
#
# El código se escribe tal cual, con «campo» donde va un valor del JSON. `codigo_ejercicio()` para el ensamblado si
# queda un «campo» sin rellenar.
def codigo_ejercicio(etiqueta, r_code, py_code, **campos):
    def rellena(s):
        for k, v in campos.items():
            s = s.replace(f"«{k}»", str(v))
        if "«" in s:
            sys.exit(f"PARADO: queda un campo sin rellenar en el código de «{etiqueta}»: "
                     f"{s[s.index('«'):s.index('«') + 30]!r}")
        return _html.escape(s.strip("\n"), quote=False)
    return tabs(etiqueta, rellena(r_code), rellena(py_code))


_SOL = {k: S["ejercicios"][k - 1]["solucion"] for k in range(1, 11)}
_f5 = lambda x: f"{float(x):.5f}"
_f1 = lambda x: f"{float(x):.1f}"

# --- E1 -----------------------------------------------------------------
_um = _SOL[1]["umbrales"]
_campos1 = {f"{a}{i}": (_f5(u[c]) if c == "pct_estudiantes" else u[c])
            for i, u in enumerate(_um) for a, c in (("f", "fuera"), ("p", "pct_estudiantes"), ("a", "sigue_alto"),
                                                    ("b", "sigue_bajo"))}
CODIGO_E1 = codigo_ejercicio(
    "El ejercicio 1: el umbral de estudiantes y las dos listas de veinte",
    r"""
library(data.table)

s <- fread("entrega/datos/cap3_municipios_conteo_puntaje.csv", colClasses = list(character = "divipola"))
altos <- function(x) x[order(-punt, divipola)][1:20]$divipola     # empates: por código
bajos <- function(x) x[order(punt, divipola)][1:20]$divipola
for (u in c(30, 100, 300)) {
  q <- s[n >= u]
  cat(sprintf("n >= %d | sin color %d | estudiantes %.5f %% | altos %d | bajos %d\n", u, nrow(s) - nrow(q),
              100 * (1 - sum(q$n) / sum(s$n)), length(intersect(altos(s), altos(q))),
              length(intersect(bajos(s), bajos(q)))))
}
#> n >= 30 | sin color «f0» | estudiantes «p0» % | altos «a0» | bajos «b0»
#> n >= 100 | sin color «f1» | estudiantes «p1» % | altos «a1» | bajos «b1»
#> n >= 300 | sin color «f2» | estudiantes «p2» % | altos «a2» | bajos «b2»
cat("Estudiantes del municipio de menor puntaje:", s[order(punt, divipola)]$n[1], "\n")
#> Estudiantes del municipio de menor puntaje: «np»
""",
    r"""
import pandas as pd

s = pd.read_csv("entrega/datos/cap3_municipios_conteo_puntaje.csv", dtype={"divipola": str})
altos = lambda x: set(x.sort_values(["punt", "divipola"], ascending=[False, True]).divipola.head(20))
bajos = lambda x: set(x.sort_values(["punt", "divipola"]).divipola.head(20))
for u in (30, 100, 300):
    q = s[s.n >= u]
    print(f"n >= {u} | sin color {len(s) - len(q)} | estudiantes {100 * (1 - q.n.sum() / s.n.sum()):.5f} % "
          f"| altos {len(altos(s) & altos(q))} | bajos {len(bajos(s) & bajos(q))}")
#> n >= 30 | sin color «f0» | estudiantes «p0» % | altos «a0» | bajos «b0»
#> n >= 100 | sin color «f1» | estudiantes «p1» % | altos «a1» | bajos «b1»
#> n >= 300 | sin color «f2» | estudiantes «p2» % | altos «a2» | bajos «b2»
print("Estudiantes del municipio de menor puntaje:", s.sort_values(["punt", "divipola"]).n.iloc[0])
#> Estudiantes del municipio de menor puntaje: «np»
""", np=_SOL[1]["n_peor"], **_campos1)

# --- E2 -----------------------------------------------------------------
_e2 = _SOL[2]
_lista = lambda v: " ".join(str(x) for x in v)
CODIGO_E2 = codigo_ejercicio(
    "El ejercicio 2: cuántos condados cambian de clase con el conteo y con la tasa",
    r"""
library(sf); library(classInt)

nc <- st_drop_geometry(st_read("entrega/datos/cap1_nc.gpkg", quiet = TRUE))
cambian <- function(x, k) {
  a <- classIntervals(x, n = k, style = "quantile")                        # cerrado por la izquierda
  b <- classIntervals(x, n = k, style = "quantile", intervalClosure = "right")
  sum(findCols(a) != findCols(b))
}
cat("conteo 1979, k = 5:", cambian(nc$SID79, 5), "| tasa:", cambian(1000 * nc$SID79 / nc$BIR79, 5),
    "| valen un corte:", sum(nc$SID79 %in% quantile(nc$SID79, 1:4 / 5)), "\n")
#> conteo 1979, k = 5: «cn» | tasa: «tn» | valen un corte: «vc»
for (a in c("74", "79")) {
  tasa <- 1000 * nc[[paste0("SID", a)]] / nc[[paste0("BIR", a)]]
  cat("19", a, ", k de 3 a 8: ", paste(sapply(3:8, function(k) cambian(tasa, k)), collapse = " "), "\n", sep = "")
}
#> 1974, k de 3 a 8: «b74»
#> 1979, k de 3 a 8: «b79»
cat("condados con tasa 0:", sum(nc$SID74 == 0), "y", sum(nc$SID79 == 0), "\n")
#> condados con tasa 0: «z74» y «z79»
""",
    r"""
import geopandas as gpd
import mapclassify
import numpy as np

nc = gpd.read_file("entrega/datos/cap1_nc.gpkg")


def cambian(x, k):
    x = np.asarray(x, dtype=float)
    cortes = np.quantile(x, np.arange(1, k) / k)
    izquierda = np.searchsorted(cortes, x, side="right")    # cada intervalo incluye su límite inferior
    return int((mapclassify.Quantiles(x, k=k).yb != izquierda).sum())   # mapclassify cierra por la derecha


print("conteo 1979, k = 5:", cambian(nc.SID79, 5), "| tasa:", cambian(1000 * nc.SID79 / nc.BIR79, 5),
      "| valen un corte:", nc.SID79.isin(nc.SID79.quantile([0.2, 0.4, 0.6, 0.8])).sum())
#> conteo 1979, k = 5: «cn» | tasa: «tn» | valen un corte: «vc»
for a in ("74", "79"):
    tasa = 1000 * nc["SID" + a] / nc["BIR" + a]
    print(f"19{a}, k de 3 a 8:", *[cambian(tasa, k) for k in range(3, 9)])
#> 1974, k de 3 a 8: «b74»
#> 1979, k de 3 a 8: «b79»
print("condados con tasa 0:", (nc.SID74 == 0).sum(), "y", (nc.SID79 == 0).sum())
#> condados con tasa 0: «z74» y «z79»
""", cn=_e2["conteo_1979"]["cambian"], vc=_e2["conteo_1979"]["empatan"], tn=_e2["tasa_1979"]["cambian"], b74=_lista(_e2["cambian_74"]),
    b79=_lista(_e2["cambian_79"]), z74=_e2["ceros"][0], z79=_e2["ceros"][1])

# --- E3 -----------------------------------------------------------------
_e3 = _SOL[3]
_ej3 = _e3["ejemplo"]
CODIGO_E3 = codigo_ejercicio(
    "El ejercicio 3: veintiocho configuraciones y los municipios que admiten las dos etiquetas",
    r"""
library(sf); library(classInt)

d <- st_drop_geometry(st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE))
g <- st_drop_geometry(st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE))
d <- d[is.finite(d$desercion), ]
des <- d$desercion
rel <- NULL; talta <- tbaja <- cfg <- c(); probadas <- 0
for (e in c("equal", "quantile", "fisher", "sd")) for (k in 3:9) {
  cl <- classIntervals(des, n = k, style = e)
  probadas <- probadas + 1
  if (length(cl$brks) - 1 != k) next                     # no entregó las k pedidas
  cc <- findCols(cl)
  rel <- cbind(rel, (cc - 1) / (k - 1))
  cfg <- c(cfg, sprintf("%s/k=%d", e, k))
  talta <- c(talta, sum(cc == k)); tbaja <- c(tbaja, sum(cc == 1))
}
alta <- apply(rel == 1, 1, any); baja <- apply(rel == 0, 1, any)
dos <- alta & baja
cat("probadas", probadas, "| con k clases", length(cfg), "\n")
#> probadas «pr» | con k clases «nc»
cat("en la más alta", sum(alta), "| en la más baja", sum(baja), "| en las dos", sum(dos), "\n")
#> en la más alta «al» | en la más baja «ba» | en las dos «ca»
i <- which(dos)[which.max(des[dos])]
cat(g$municipio[match(d$divipola[i], g$divipola)], des[i], "| cuantiles k=3:", talta[cfg == "quantile/k=3"],
    "| iguales k=3:", tbaja[cfg == "equal/k=3"], "\n")
#> «mu» «dv» | cuantiles k=3: «ta» | iguales k=3: «tb»
cuarto <- 0.25 * length(des)
a4 <- apply(rel[, talta <= cuarto, drop = FALSE] == 1, 1, any)
b4 <- apply(rel[, tbaja <= cuarto, drop = FALSE] == 0, 1, any)
cat("con clases de un cuarto: alta", sum(a4), "| baja", sum(b4), "| las dos", sum(a4 & b4), "\n")
#> con clases de un cuarto: alta «a4» | baja «b4» | las dos «c4»
""",
    r"""
import geopandas as gpd
import mapclassify
import numpy as np

d = gpd.read_file("entrega/datos/cap1_municipios.gpkg")
des = d.desercion.dropna().to_numpy()

# Con mapclassify bastan los tres esquemas que siempre entregan k clases: la desviación estándar de classInt
# no añade ningún municipio a las dos listas.
alta, baja = np.zeros(len(des), bool), np.zeros(len(des), bool)
alta4, baja4 = alta.copy(), baja.copy()
for esquema in (mapclassify.EqualInterval, mapclassify.Quantiles, mapclassify.FisherJenks):
    for k in range(3, 10):
        cc = esquema(des, k=k).yb
        alta |= cc == k - 1
        baja |= cc == 0
        if (cc == k - 1).sum() <= 0.25 * len(des):
            alta4 |= cc == k - 1
        if (cc == 0).sum() <= 0.25 * len(des):
            baja4 |= cc == 0
print("en la más alta", alta.sum(), "| en la más baja", baja.sum(), "| en las dos", (alta & baja).sum())
#> en la más alta «al» | en la más baja «ba» | en las dos «ca»
print("con clases de un cuarto: alta", alta4.sum(), "| baja", baja4.sum(), "| las dos", (alta4 & baja4).sum())   # mapclassify cierra por la derecha
#> con clases de un cuarto: alta «a4py» | baja «b4py» | las dos «c4»
""", pr=_e3["n_probadas"], nc=_e3["n_configuraciones"], al=_e3["n_alcanza_alta"], ba=_e3["n_alcanza_baja"],
    ca=_e3["n_camaleon"], mu=_ej3["municipio"], dv=_ej3["desercion"], ta=_ej3["tam_clase_alta"],
    tb=_ej3["tam_clase_baja"], c4=_e3["n_camaleon_cuarto"],
    a4=_e3["n_alta_cuarto"], b4=_e3["n_baja_cuarto"],
    a4py=_e3["n_alta_cuarto_py"], b4py=_e3["n_baja_cuarto_py"])

# --- E4 -----------------------------------------------------------------
_e4 = _SOL[4]
_PALS = ("BrBG", "PiYG", "viridis")
_campos4 = {}
for _p in _PALS:
    for _que in ("deut", "gris", "espejo_15", "espejo_24"):
        _campos4[f"{_p}_{_que}"] = _f1(_e4["medidas"][_p][_que])
    _campos4[f"h_{_p}"] = ", ".join(f'"{h}"' for h in _e4["colores"][_p])
CODIGO_E4 = codigo_ejercicio(
    "El ejercicio 4: tres paletas medidas en deuteranopía y en gris",
    r"""
library(sf); library(colorspace); library(RColorBrewer)

des <- st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE)$desercion
des <- des[is.finite(des)]
clase <- cut(des - median(des), c(-Inf, -2, -0.5, 0.5, 2, Inf), right = FALSE, labels = FALSE)
cat("municipios por clase:", tabulate(clase, 5), "\n")
#> municipios por clase: «tam»

pal <- list(BrBG = brewer.pal(5, "BrBG"), PiYG = brewer.pal(5, "PiYG"), viridis = hcl.colors(5, "viridis"))
lab <- function(h) as(hex2RGB(h), "LAB")@coords
for (n in names(pal)) {
  L <- lab(pal[[n]])[, 1]
  cat(sprintf("%s | deuteranopía %.1f | gris %.1f | 1-5 %.1f | 2-4 %.1f\n", n,
              min(dist(lab(deutan(pal[[n]], severity = 1)))), min(dist(L)), abs(L[1] - L[5]), abs(L[2] - L[4])))
}
#> BrBG | deuteranopía «BrBG_deut» | gris «BrBG_gris» | 1-5 «BrBG_espejo_15» | 2-4 «BrBG_espejo_24»
#> PiYG | deuteranopía «PiYG_deut» | gris «PiYG_gris» | 1-5 «PiYG_espejo_15» | 2-4 «PiYG_espejo_24»
#> viridis | deuteranopía «viridis_deut» | gris «viridis_gris» | 1-5 «viridis_espejo_15» | 2-4 «viridis_espejo_24»
""",
    r"""
import geopandas as gpd
import numpy as np

des = gpd.read_file("entrega/datos/cap1_municipios.gpkg").desercion.dropna().to_numpy()
clase = np.searchsorted([-2, -0.5, 0.5, 2], des - np.median(des), side="right")
print("municipios por clase:", *np.bincount(clase, minlength=5))
#> municipios por clase: «tam»

paletas = {"BrBG": [«h_BrBG»],
           "PiYG": [«h_PiYG»],
           "viridis": [«h_viridis»]}     # las mismas que da R
DEUTAN = np.array([[0.367322, 0.860646, -0.227968],
                   [0.280085, 0.672501, 0.047413],
                   [-0.011820, 0.042940, 0.968881]])
XYZ = np.array([[0.4124564, 0.3575761, 0.1804375],
                [0.2126729, 0.7151522, 0.0721750],
                [0.0193339, 0.1191920, 0.9503041]])


def lineal(h):
    rgb = np.array([[int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)] for x in h])
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def a_lab(lin):
    t = lin @ XYZ.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(t > (6 / 29) ** 3, np.cbrt(t), t / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.c_[116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])]


def minima(v):
    d = np.sqrt(((v[:, None, :] - v[None, :, :]) ** 2).sum(axis=2))
    return d[np.triu_indices(len(v), k=1)].min()


def deutan(h):                  # el color simulado, redondeado a 8 bits como en R
    u = np.clip(lineal(h) @ DEUTAN.T, 0, 1)
    rgb = np.round(np.clip(np.where(u <= 0.0031308, 12.92 * u, 1.055 * u ** (1 / 2.4) - 0.055), 0, 1) * 255)
    return ["#%02X%02X%02X" % tuple(int(c) for c in fila) for fila in rgb]


for n, h in paletas.items():
    L = a_lab(lineal(h))[:, 0]
    deut = a_lab(lineal(deutan(h)))
    print(f"{n} | deuteranopía {minima(deut):.1f} | gris {minima(L[:, None]):.1f} "
          f"| 1-5 {abs(L[0] - L[4]):.1f} | 2-4 {abs(L[1] - L[3]):.1f}")
#> BrBG | deuteranopía «BrBG_deut» | gris «BrBG_gris» | 1-5 «BrBG_espejo_15» | 2-4 «BrBG_espejo_24»
#> PiYG | deuteranopía «PiYG_deut» | gris «PiYG_gris» | 1-5 «PiYG_espejo_15» | 2-4 «PiYG_espejo_24»
#> viridis | deuteranopía «viridis_deut» | gris «viridis_gris» | 1-5 «viridis_espejo_15» | 2-4 «viridis_espejo_24»
""", tam=_lista(_e4["tam"]), **_campos4)

# --- E5 -----------------------------------------------------------------
_e5 = _SOL[5]
_cortes5 = " ".join(_f5(c) for c in _e5["cortes"])
CODIGO_E5 = codigo_ejercicio(
    "El ejercicio 5: el mapa con huecos en tmap y en GeoPandas",
    r"""
library(sf); library(classInt); library(tmap)

p <- st_drop_geometry(st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE))[, c("divipola", "s11_punt_medio")]
m <- merge(st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)[, "divipola"], p, by = "divipola")
# (a) primero sin decir nada sobre los municipios sin dato: tmap los pinta de gris y los rotula en inglés
mapa <- tm_shape(m) +
  tm_polygons(fill = "s11_punt_medio", fill.scale = tm_scale_intervals(n = 5, style = "quantile"))
mapa
x <- m$s11_punt_medio[is.finite(m$s11_punt_medio)]
cat("con puntaje", length(x), "| sin puntaje", sum(!is.finite(m$s11_punt_medio)),
    "| tmap los rotula", tmap_options()$label.na, "\n")
#> con puntaje «cd» | sin puntaje «sd» | tmap los rotula «et»
for (k in 5:6) {
  a <- classIntervals(x, n = k, style = "quantile")
  b <- classIntervals(x, n = k, style = "quantile", intervalClosure = "right")
  cat(sprintf("k = %d: cambian %d\n", k, sum(findCols(a) != findCols(b))))
}
#> k = 5: cambian «c5»
#> k = 6: cambian «c6»
cat("cortes:", sprintf("%.5f", classIntervals(x, n = 5, style = "quantile")$brks), "\n")
#> cortes: «br»

# (c) el mapa que se publica: leyenda con variable, año, esquema, k, programa y sin dato, y fuera del mapa
publicado <- tm_shape(m) +
  tm_polygons(fill = "s11_punt_medio",
    fill.scale = tm_scale_intervals(n = 5, style = "quantile", value.na = "grey70",
                                    label.na = "Sin estudiantes con puntaje"),
    fill.legend = tm_legend(title = "Puntaje global medio, Saber 11 de «anio»\nCuantiles, k = 5 (tmap 4)",
                            position = tm_pos_out("right", "center")))
publicado
""",
    r"""
import geopandas as gpd
import mapclassify
import matplotlib.pyplot as plt
import numpy as np

p = gpd.read_file("entrega/datos/cap1_municipios.gpkg")[["divipola", "s11_punt_medio"]]
m = gpd.read_file("entrega/datos/cap2_municipios.gpkg")[["divipola", "geometry"]].merge(p, on="divipola")
x = m.s11_punt_medio.dropna().to_numpy()
print("con puntaje", len(x), "| sin puntaje", m.s11_punt_medio.isna().sum())
#> con puntaje «cd» | sin puntaje «sd»

# (a) sin decir nada: los municipios sin dato no se dibujan
a1 = m.plot("s11_punt_medio", scheme="quantiles", k=5, legend=True)
# (c) el que se publica: los sin dato, pintados y rotulados; la leyenda, con su título y fuera del mapa
titulo = "Puntaje global medio, Saber 11 de «anio»\nCuantiles, k = 5 (GeoPandas)"
a2 = m.plot("s11_punt_medio", scheme="quantiles", k=5, legend=True, figsize=(11, 8),
            missing_kwds={"color": "lightgrey", "label": "Sin estudiantes con puntaje"},
            legend_kwds={"title": titulo, "loc": "center left", "bbox_to_anchor": (1.02, 0.5)})
a2.set_axis_off()
a2.figure.subplots_adjust(left=0, right=0.68)     # deja sitio a la leyenda, a la derecha
print("capas dibujadas sin y con missing_kwds:", len(a1.collections), "y", len(a2.collections))
#> capas dibujadas sin y con missing_kwds: 1 y 2
plt.show()

for k in (5, 6):
    cortes = np.quantile(x, np.arange(1, k) / k)
    izquierda = np.searchsorted(cortes, x, side="right")   # como classInt y tmap
    print(f"k = {k}: cambian {(mapclassify.Quantiles(x, k=k).yb != izquierda).sum()}")
#> k = 5: cambian «c5»
#> k = 6: cambian «c6»
print("cortes:", " ".join(f"{c:.5f}" for c in np.quantile(x, np.arange(6) / 5)))
#> cortes: «br»
""", cd=_e5["n_con_dato"], sd=_e5["n_sin_dato"], et=_e5["etiqueta_tmap"], c5=_e5["cambian_k5"],
    c6=_e5["cambian_k6"], br=_cortes5, anio=D["fuente"]["anio"])

# --- E6 -----------------------------------------------------------------
_e6 = _SOL[6]
_bar = _e6["barrido"]
CODIGO_E6 = codigo_ejercicio(
    "El ejercicio 6: el valor del punto, los departamentos que desaparecen y la superficie",
    r"""
library(sf); library(data.table)

dp <- fread("entrega/datos/cap3_departamentos.csv", colClasses = list(character = "cod_dep"))
g <- st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)
a <- tapply(as.numeric(st_area(g)), substr(g$divipola, 1, 2), sum)       # m²
dp[, km2 := as.numeric(a[cod_dep]) / 1e6]
for (v in c(500, 2000, 10000)) {
  pts <- round(dp$n_est / v)
  cat(sprintf("%d por punto: %d puntos, %d sin ninguno\n", v, sum(pts), sum(pts == 0)))
}
#> 500 por punto: «p0» puntos, «z0» sin ninguno
#> 2000 por punto: «p1» puntos, «z1» sin ninguno
#> 10000 por punto: «p2» puntos, «z2» sin ninguno
cat(sprintf("el que menos tiene suma %d; forzar un punto de 10000 lo multiplica por %.5f\n", min(dp$n_est),
            10000 / min(dp$n_est)))
#> el que menos tiene suma «nchico»; forzar un punto de 10000 lo multiplica por «fc»
kp <- dp[cod_dep %in% c("05", "11")][order(cod_dep)]
cat(sprintf("%s: %.5f km² por punto de 2000, %d estudiantes\n", c("Antioquia", "Bogotá"),
            kp$km2 / round(kp$n_est / 2000), kp$n_est), sep = "")
#> Antioquia: «ka» km² por punto de 2000, «na» estudiantes
#> Bogotá: «kb» km² por punto de 2000, «nb» estudiantes
top <- dp[order(-km2)][1:5]
cat(sprintf("cinco más extensos: %.5f %% del área, %.5f %% de los estudiantes\n", 100 * sum(top$km2) / sum(dp$km2),
            100 * sum(top$n_est) / sum(dp$n_est)))
#> cinco más extensos: «pa» % del área, «pe» % de los estudiantes
""",
    r"""
import geopandas as gpd
import numpy as np
import pandas as pd

dp = pd.read_csv("entrega/datos/cap3_departamentos.csv", dtype={"cod_dep": str}).set_index("cod_dep")
g = gpd.read_file("entrega/datos/cap2_municipios.gpkg")
dp["km2"] = g.area.groupby(g.divipola.str[:2]).sum() / 1e6
for v in (500, 2000, 10000):
    pts = np.round(dp.n_est / v).astype(int)
    print(f"{v} por punto: {pts.sum()} puntos, {(pts == 0).sum()} sin ninguno")
#> 500 por punto: «p0» puntos, «z0» sin ninguno
#> 2000 por punto: «p1» puntos, «z1» sin ninguno
#> 10000 por punto: «p2» puntos, «z2» sin ninguno
print(f"el que menos tiene suma {dp.n_est.min()}; forzar un punto de 10000 lo multiplica por {10000 / dp.n_est.min():.5f}")
#> el que menos tiene suma «nchico»; forzar un punto de 10000 lo multiplica por «fc»
kp = dp.km2 / np.round(dp.n_est / 2000)
for cod, dep in (("05", "Antioquia"), ("11", "Bogotá")):
    print(f"{dep}: {kp[cod]:.5f} km² por punto de 2000, {dp.n_est[cod]} estudiantes")
#> Antioquia: «ka» km² por punto de 2000, «na» estudiantes
#> Bogotá: «kb» km² por punto de 2000, «nb» estudiantes
top = dp.nlargest(5, "km2")
print(f"cinco más extensos: {100 * top.km2.sum() / dp.km2.sum():.5f} % del área, "
      f"{100 * top.n_est.sum() / dp.n_est.sum():.5f} % de los estudiantes")
#> cinco más extensos: «pa» % del área, «pe» % de los estudiantes
""", p0=_bar[0]["puntos"], p1=_bar[1]["puntos"], p2=_bar[2]["puntos"], z0=_bar[0]["sin_puntos"],
    z1=_bar[1]["sin_puntos"], z2=_bar[2]["sin_puntos"], nchico=_e6["pequeno"]["n"], fc=_f5(_e6["factor_pequeno"]),
    ka=_f5(_e6["km2_antioquia"]), kb=_f5(_e6["km2_bogota"]), na=_e6["n_antioquia"], nb=_e6["n_bogota"], pa=_f5(_e6["pct_area"]), pe=_f5(_e6["pct_estudiantes"]))

# --- E7 -----------------------------------------------------------------
_e7 = _SOL[7]
_mu7, _d7 = _e7["municipal"], _e7["departamental"]
CODIGO_E7 = codigo_ejercicio(
    "El ejercicio 7: la correlación entre municipios y entre departamentos, con su intervalo",
    r"""
library(sf)

d <- st_drop_geometry(st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE))
d <- d[is.finite(d$desercion) & is.finite(d$s11_punt_medio), ]
dep <- aggregate(d[, c("desercion", "s11_punt_medio")], by = list(dep = substr(d$divipola, 1, 2)), FUN = mean)
nivel <- function(a, que) {
  ct <- cor.test(a$desercion, a$s11_punt_medio)
  cat(sprintf("%s (n = %d): r = %.5f [%.5f, %.5f], Spearman %.5f\n", que, nrow(a), ct$estimate, ct$conf.int[1],
              ct$conf.int[2], cor(a$desercion, a$s11_punt_medio, method = "spearman")))
}
nivel(d, "municipios")
#> municipios (n = «mn»): r = «mr» [«ml», «mh»], Spearman «ms»
nivel(dep, "departamentos")
#> departamentos (n = «dn»): r = «dr» [«dl», «dh»], Spearman «ds»
loo <- sapply(seq_len(nrow(dep)), function(i) cor(dep$desercion[-i], dep$s11_punt_medio[-i]))
cat(sprintf("sin un departamento: de %.5f a %.5f\n", min(loo), max(loo)))
#> sin un departamento: de «lo» a «hi»
""",
    r"""
import geopandas as gpd
import numpy as np
from scipy import stats

d = gpd.read_file("entrega/datos/cap1_municipios.gpkg").dropna(subset=["desercion", "s11_punt_medio"])
dep = d.groupby(d.divipola.str[:2])[["desercion", "s11_punt_medio"]].mean()


def nivel(a, que):
    r = stats.pearsonr(a.desercion, a.s11_punt_medio)
    ic = r.confidence_interval(0.95)
    rs = stats.spearmanr(a.desercion, a.s11_punt_medio).statistic
    print(f"{que} (n = {len(a)}): r = {r.statistic:.5f} [{ic.low:.5f}, {ic.high:.5f}], Spearman {rs:.5f}")


nivel(d, "municipios")
#> municipios (n = «mn»): r = «mr» [«ml», «mh»], Spearman «ms»
nivel(dep, "departamentos")
#> departamentos (n = «dn»): r = «dr» [«dl», «dh»], Spearman «ds»
loo = [np.corrcoef(*dep.drop(i).to_numpy().T)[0, 1] for i in dep.index]
print(f"sin un departamento: de {min(loo):.5f} a {max(loo):.5f}")
#> sin un departamento: de «lo» a «hi»
""", mn=_mu7["n"], mr=_f5(_mu7["r"]), ml=_f5(_mu7["lo"]), mh=_f5(_mu7["hi"]), ms=_f5(_mu7["spearman"]), dn=_d7["n"],
    dr=_f5(_d7["r"]), dl=_f5(_d7["lo"]), dh=_f5(_d7["hi"]), ds=_f5(_d7["spearman"]), lo=_f5(_e7["loo_min"]),
    hi=_f5(_e7["loo_max"]))

# --- E8 -----------------------------------------------------------------
_e8 = _SOL[8]
CODIGO_E8 = codigo_ejercicio(
    "El ejercicio 8: las cinco zonas de menor puntaje, con departamentos y con doscientas particiones",
    r"""
library(sf); library(spdep); library(data.table)

d <- st_drop_geometry(st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE))
g <- st_drop_geometry(st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE))
s <- fread("entrega/datos/cap3_municipios_conteo_puntaje.csv", colClasses = list(character = "divipola"))
i <- match(d$divipola, s$divipola)
n <- s$n[i]; p <- s$punt[i]                             # NA: municipio sin estudiantes
nb <- suppressWarnings(read.gal("entrega/datos/cap1_municipios_reina.gal", override.id = TRUE))

cubre <- function(z) {                                  # z: la zona de cada municipio
  dt <- data.table(z = z, n = n, p = p)[!is.na(z) & !is.na(p)]
  ag <- dt[, .(p = sum(n * p) / sum(n)), by = z][order(p, z)]
  !is.na(z) & z %in% ag$z[1:5]
}
crecer <- function(k) {                                 # crece k semillas en zonas contiguas
  z <- rep(NA_integer_, length(nb))
  sem <- sample(length(nb), k); z[sem] <- seq_len(k)
  fr <- lapply(seq_len(k), function(j) { v <- nb[[sem[j]]]; v[v > 0 & is.na(z[v])] })
  repeat {
    vivos <- which(lengths(fr) > 0)
    if (!length(vivos)) break
    for (j in sample(vivos)) {
      cand <- fr[[j]][is.na(z[fr[[j]]])]
      if (!length(cand)) { fr[[j]] <- integer(0); next }
      a <- cand[sample.int(length(cand), 1)]; z[a] <- j
      nv <- nb[[a]]; nv <- nv[nv > 0]
      fr[[j]] <- unique(c(setdiff(fr[[j]], a), nv[is.na(z[nv])]))
    }
  }
  z
}
pct <- function(sel) 100 * sum(n[sel], na.rm = TRUE) / sum(n, na.rm = TRUE)

dep <- cubre(as.integer(factor(substr(d$divipola, 1, 2))))
cat(paste(unique(g$departamento[match(d$divipola[dep], g$divipola)]), collapse = "; "), "\n")
#> «deps»
cat(sprintf("cubre %d municipios, %.5f %% de los estudiantes\n", sum(dep), pct(dep)))
#> cubre «ncub» municipios, «pe» % de los estudiantes

set.seed(«sem»)
frac <- rowSums(vapply(seq_len(«rep»), function(r) cubre(crecer(33)), logical(length(nb)))) / «rep»
cat("al menos una vez", sum(frac > 0), "| en más de la mitad", sum(frac > 0.5), "\n")
#> al menos una vez «au» | en más de la mitad «mm»
cat("departamentales en más de la mitad", sum(dep & frac > 0.5), "\n")
#> departamentales en más de la mitad «dmm»

directo <- order(p, d$divipola, na.last = NA)[seq_len(sum(dep))]
cat(sprintf("por puntaje propio coinciden %d, con %.5f %% de los estudiantes\n", sum(dep[directo]),
            pct(seq_along(n) %in% directo)))
#> por puntaje propio coinciden «com», con «ped» % de los estudiantes
cat("de los elegidos por puntaje propio, con menos de 30 estudiantes:", sum(n[directo] < 30), "\n")
#> de los elegidos por puntaje propio, con menos de 30 estudiantes: «poc»
""",
    r"""
import geopandas as gpd
import libpysal
import numpy as np
import pandas as pd

d = gpd.read_file("entrega/datos/cap1_municipios.gpkg")[["divipola"]]
g = gpd.read_file("entrega/datos/cap2_municipios.gpkg")[["divipola", "departamento"]]
s = pd.read_csv("entrega/datos/cap3_municipios_conteo_puntaje.csv", dtype={"divipola": str})
t = d.merge(s, on="divipola", how="left").merge(g, on="divipola", how="left")
w = libpysal.io.open("entrega/datos/cap1_municipios_reina.gal").read()
pos = {c: i for i, c in enumerate(t.divipola)}
nb = [[pos[v] for v in w.neighbors.get(c, [])] for c in t.divipola]


def cubre(z):                                            # z: la zona de cada municipio (-1: ninguna)
    a = t.assign(z=z, np_=t.n * t.punt)[(z >= 0) & t.punt.notna()]
    suma = a.groupby("z")[["np_", "n"]].sum()
    zonas = (suma.np_ / suma.n).sort_values().index[:5]
    return np.isin(z, zonas)


def crecer(rng, k):                                      # la misma regla que en R
    z = np.full(len(nb), -1)
    sem = rng.choice(len(nb), k, replace=False)
    z[sem] = np.arange(k)
    fr = [[v for v in nb[s_] if z[v] < 0] for s_ in sem]
    while any(fr):
        for j in rng.permutation([j for j in range(k) if fr[j]]):
            cand = [v for v in fr[j] if z[v] < 0]
            if not cand:
                fr[j] = []
                continue
            a = cand[rng.integers(len(cand))]
            z[a] = j
            fr[j] = list(dict.fromkeys([v for v in fr[j] if v != a] + [v for v in nb[a] if z[v] < 0]))
    return z


pct = lambda sel: 100 * t.n[sel].sum() / t.n.sum()
dep = cubre(pd.factorize(t.divipola.str[:2], sort=True)[0])
print("; ".join(dict.fromkeys(t.departamento[dep])))
#> «deps»
print(f"cubre {dep.sum()} municipios, {pct(dep):.5f} % de los estudiantes")
#> cubre «ncub» municipios, «pe» % de los estudiantes

rng = np.random.default_rng(«sem»)                      # otro generador: otras particiones que en R
frac = sum(cubre(crecer(rng, 33)).astype(int) for r in range(«rep»)) / «rep»
print("al menos una vez, más del doble que con departamentos:", bool((frac > 0).sum() > 2 * dep.sum()))
#> al menos una vez, más del doble que con departamentos: True
print("no todos los departamentales salen en más de la mitad:", bool((dep & (frac > 0.5)).sum() < dep.sum()))
#> no todos los departamentales salen en más de la mitad: True

directo = t.dropna(subset=["punt"]).sort_values(["punt", "divipola"]).index[:dep.sum()]
sel = t.index.isin(directo)
print(f"por puntaje propio coinciden {(dep & sel).sum()}, con {pct(sel):.5f} % de los estudiantes")
#> por puntaje propio coinciden «com», con «ped» % de los estudiantes
print(f"de los elegidos por puntaje propio, con menos de 30 estudiantes: {(t.n[sel] < 30).sum()}")
#> de los elegidos por puntaje propio, con menos de 30 estudiantes: «poc»
""", deps="; ".join(_e8["departamentos"]), ncub=_e8["n_cubiertos"], pe=_f5(_e8["pct_estudiantes"]),
    sem=_e8["semilla"], rep=_e8["n_replicas"], au=_e8["al_menos_una"], mm=_e8["mas_de_mitad"],
    dmm=_e8["dep_mas_de_mitad"], poc=_e8["pocos_directo"], com=_e8["comunes_directo"],
    ped=_f5(_e8["pct_estudiantes_directo"]))

# --- E9 -----------------------------------------------------------------
_e9 = _SOL[9]
CODIGO_E9 = codigo_ejercicio(
    "El ejercicio 9: estrato y puntaje entre estudiantes, entre municipios y dentro de ellos",
    r"""
library(data.table)

ve <- fread("entrega/datos/cap3_saber11_submuestra.csv", colClasses = list(character = "divipola"))
ve <- ve[!is.na(estrato) & !is.na(punt_global)]
ve[, `:=`(n = .N, mx = mean(estrato), my = mean(punt_global)), by = divipola]
m <- unique(ve[, .(divipola, n, mx, my)])
ct <- cor.test(m$mx, m$my)
cat(sprintf("estudiantes %.5f | municipios %.5f [%.5f, %.5f]\n", cor(ve$estrato, ve$punt_global), ct$estimate,
            ct$conf.int[1], ct$conf.int[2]))
#> estudiantes «ri» | municipios «rm» [«lo», «hi»]
cat(sprintf("ponderada %.5f | dentro %.5f | con un solo estudiante %d de %d\n",
            cov.wt(cbind(m$mx, m$my), wt = m$n, cor = TRUE)$cor[1, 2],
            cor(ve$estrato - ve$mx, ve$punt_global - ve$my), sum(m$n == 1), nrow(m)))
#> ponderada «rp» | dentro «rd» | con un solo estudiante «un» de «nm»
rg <- ve[n >= 20, .(r = cor(estrato, punt_global)), by = divipola]$r
cat(sprintf("con 20 o más: %d de %d positivas, de %.5f a %.5f\n", sum(rg > 0), length(rg), min(rg), max(rg)))
#> con 20 o más: «gp» de «ng» positivas, de «gmin» a «gmax»
""",
    r"""
import numpy as np
import pandas as pd
from scipy import stats

ve = pd.read_csv("entrega/datos/cap3_saber11_submuestra.csv", dtype={"divipola": str}).dropna()
g = ve.groupby("divipola")
m = g.agg(n=("estrato", "size"), mx=("estrato", "mean"), my=("punt_global", "mean"))
r = stats.pearsonr(m.mx, m.my)
ic = r.confidence_interval(0.95)
print(f"estudiantes {ve.estrato.corr(ve.punt_global):.5f} | municipios {r.statistic:.5f} [{ic.low:.5f}, {ic.high:.5f}]")
#> estudiantes «ri» | municipios «rm» [«lo», «hi»]
c = np.cov(m.mx, m.my, aweights=m.n)
dx = ve.estrato - g.estrato.transform("mean")
dy = ve.punt_global - g.punt_global.transform("mean")
print(f"ponderada {c[0, 1] / np.sqrt(c[0, 0] * c[1, 1]):.5f} | dentro {dx.corr(dy):.5f} "
      f"| con un solo estudiante {(m.n == 1).sum()} de {len(m)}")
#> ponderada «rp» | dentro «rd» | con un solo estudiante «un» de «nm»
rg = np.array([q.estrato.corr(q.punt_global) for _, q in g if len(q) >= 20])
print(f"con 20 o más: {(rg > 0).sum()} de {len(rg)} positivas, de {rg.min():.5f} a {rg.max():.5f}")
#> con 20 o más: «gp» de «ng» positivas, de «gmin» a «gmax»
""", ri=_f5(_e9["r_individuo"]), rm=_f5(_e9["r_municipio"]), lo=_f5(_e9["ic"][0]), hi=_f5(_e9["ic"][1]),
    rp=_f5(_e9["r_ponderada"]), rd=_f5(_e9["r_dentro"]), un=_e9["n_con_un_estudiante"], nm=_e9["n_municipios"],
    gp=_e9["n_grandes_positivas"], ng=_e9["n_grandes"], gmin=_f5(_e9["r_min_grandes"]),
    gmax=_f5(_e9["r_max_grandes"]))

# --- E10 ----------------------------------------------------------------
_eA = _SOL[10]
CODIGO_E10 = codigo_ejercicio(
    "El ejercicio 10: el área sin color y lo que cambia al rellenar con cero",
    r"""
library(sf); library(classInt)

d <- st_drop_geometry(st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE))
g <- st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)
area <- as.numeric(st_area(g))[match(d$divipola, g$divipola)]
x <- d$s11_punt_medio
falta <- !is.finite(x)
pct <- function(m) 100 * sum(area[m]) / sum(area)
cat(sprintf("área sin color: puntaje %.5f %%, deserción %.5f %%\n", pct(falta), pct(!is.finite(d$desercion))))
#> área sin color: puntaje «ap» %, deserción «ad» %
x0 <- x; x0[falta] <- 0
clase <- function(v, e) findCols(classIntervals(v, n = 5, style = e))
for (e in c("quantile", "equal")) cat(e, sum(clase(x[!falta], e) != clase(x0, e)[!falta]), "\n")
#> quantile «cq»
#> equal «ci»
cat("los rellenados caen en la clase", unique(clase(x0, "quantile")[falta]), "\n")
#> los rellenados caen en la clase «ch»
cat(sprintf("media municipal %.5f; con ceros %.5f\n", mean(x, na.rm = TRUE), mean(x0)))
#> media municipal «ms»; con ceros «mc»
cat("en la clase 1:", sum(clase(x[!falta], "quantile") == 1), "y", sum(clase(x0, "quantile") == 1), "\n")
#> en la clase 1: «u1» y «u2»
""",
    r"""
import geopandas as gpd
import numpy as np

d = gpd.read_file("entrega/datos/cap1_municipios.gpkg")
g = gpd.read_file("entrega/datos/cap2_municipios.gpkg")
area = d.divipola.map(dict(zip(g.divipola, g.area))).to_numpy()
x = d.s11_punt_medio.to_numpy()
falta = ~np.isfinite(x)
pct = lambda m: 100 * area[m].sum() / area.sum()
print(f"área sin color: puntaje {pct(falta):.5f} %, deserción {pct(d.desercion.isna().to_numpy()):.5f} %")
#> área sin color: puntaje «ap» %, deserción «ad» %
x0 = np.where(falta, 0, x)


def clase(v, esquema):          # como classInt: cada intervalo incluye su límite inferior
    if esquema == "quantile":
        cortes = np.quantile(v, np.arange(1, 5) / 5)
    else:
        cortes = np.linspace(v.min(), v.max(), 6)[1:-1]
    return np.searchsorted(cortes, v, side="right") + 1


for e in ("quantile", "equal"):
    print(e, int((clase(x[~falta], e) != clase(x0, e)[~falta]).sum()))
#> quantile «cq»
#> equal «ci»
print("los rellenados caen en la clase", *np.unique(clase(x0, "quantile")[falta]))
#> los rellenados caen en la clase «ch»
print(f"media municipal {x[~falta].mean():.5f}; con ceros {x0.mean():.5f}")
#> media municipal «ms»; con ceros «mc»
print("en la clase 1:", (clase(x[~falta], "quantile") == 1).sum(), "y", (clase(x0, "quantile") == 1).sum())
#> en la clase 1: «u1» y «u2»
""", ap=_f5(_eA["pct_area_puntaje"]), ad=_f5(_eA["pct_area_desercion"]), cq=_eA["cambian_cuantiles"],
    ci=_eA["cambian_iguales"], ch=_eA["clase_huecos"][0] if isinstance(_eA["clase_huecos"], list) else _eA["clase_huecos"],
    ms=_f5(_eA["media_sin"]), mc=_f5(_eA["media_con"]), u1=_eA["clase1_sin"], u2=_eA["clase1_con"])

# R3 · T3.3: el módulo que lee datos lleva una nota de descarga antes de su primer bloque. Los archivos son los de
# `_DATOS_EJ`; el .gpkg de Carolina del Norte viene de un paquete y lleva además su licencia.
_ARCHIVOS_EJ = list(dict.fromkeys(a for fs in _DATOS_EJ.values() for a in fs))
_NOTA_EJ = nota_datos(
    f"Los bloques de estos ejercicios leen {enumera([enlace_datos(_CLAVE_ARCHIVO[a]) for a in _ARCHIVOS_EJ])}. "
    f"{FRASE_TERCEROS} {ATRIB_ICFES}. <code>cap1_nc.gpkg</code> sale del paquete <code>{_LIC_NC['paquete']}</code>, "
    f"con licencia {_html.escape(_LIC_NC['licencia'], quote=False)}.")

CODIGOS = [CODIGO_E1, CODIGO_E2, CODIGO_E3, CODIGO_E4, CODIGO_E5, CODIGO_E6, CODIGO_E7, CODIGO_E8, CODIGO_E9,
           CODIGO_E10]
EJ = "".join(ejercicio(i + 1, e, _datos_ejercicio(i + 1), CODIGOS[i]) for i, e in enumerate(S["ejercicios"]))


# R3 · T3.4: la procedencia de los datos del capítulo, con lo que dicen `datos/procesado/procedencia.json` (R lo
# copia a `fuente.procedencia`), `precalculo/FUENTES.md` y los capítulos 1 y 2. Ninguna licencia que no esté ahí.
_PM, _PS, _PA, _PD = _PROC["men"], _PROC["saber11"], _PROC["adm2"], _PROC["divipola"]
_PROCEDENCIA = f"""
      <div class="definition">
        <h3>De dónde sale cada dato de este capítulo</h3>
        <p>La procedencia de lo que el capítulo mapea, con la licencia con que se publica. La hoja larga, con URL,
          huella SHA-256 y fecha de descarga, está en <code>precalculo/FUENTES.md</code>, y la de los conjuntos del
          capítulo 1, en el módulo 12 de ese capítulo.</p>
        <table>
          <caption>Procedencia de los datos del capítulo 3.</caption>
          <thead>
            <tr><th scope="col">Dato</th><th scope="col">n</th><th scope="col">Origen</th>
              <th scope="col">Licencia</th></tr>
          </thead>
          <tbody>
            <tr><th scope="row">Deserción, {_PM['anio']}</th><td>{celda_ancha(f"{ent(_PM['n'])} municipios, {ent(m1['n_con_dato'])} con dato", "40cqw")}</td>
              <td>{celda_ancha(f"La deserción escolar municipal. <strong>Ministerio de Educación Nacional</strong>, por {_PM['redistribuidor']} (recurso <code>{_PM['recurso']}</code>)")}</td><td>{_PM['licencia']}</td></tr>
            <tr><th scope="row">Saber 11</th>
              <td>{ent(_PS['n'])}</td>
              <td>{celda_ancha(f"Periodo {_PS['periodo']} (de {D['fuente']['anio']}). <strong>ICFES</strong>, por {_PS['redistribuidor']} (recurso <code>{_PS['recurso']}</code>)")}</td>
              <td>{_PS['licencia']}</td></tr>
            <tr><th scope="row">Límites</th><td>{ent(D['fuente']['n_municipios'])}</td>
              <td>{celda_ancha(f"Los límites municipales y departamentales. <strong>DANE</strong>, Marco Geoestadístico Nacional, por {_PA['redistribuidor']}")}</td>
              <td>{_PA['licencia']}</td></tr>
            <tr><th scope="row">Tipo de unidad</th><td>{ent(D['fuente']['n_municipios'])}</td>
              <td>{celda_ancha(f"El código y el tipo de cada unidad territorial (municipio, isla, área no municipalizada), del que sale la tabla del módulo 11. DIVIPOLA oficial del <strong>{_PD['fuente']}</strong>, en {_PD['portal']} (recurso <code>{_PD['recurso']}</code>)")}</td>
              <td>{_PD['licencia']}</td></tr>
            <tr><th scope="row">Carolina del Norte</th><td>{ent(m3['n'])}</td>
              <td>{celda_ancha(f"Las muertes súbitas por condado: el conjunto <code>nc</code> del paquete <code>{_LIC_NC['paquete']}</code> {_LIC_NC['version']}, tal como lo presenta el capítulo 1")}</td><td>{celda_ancha(_html.escape(_LIC_NC['licencia'], quote=False) + ", la del paquete", "40cqw")}</td></tr>
          </tbody>
        </table>
        <p style="margin-bottom:0;">Los archivos <code>cap3_*</code> que el capítulo publica derivan de los datos del
          Ministerio de Educación Nacional y del ICFES, ambos {_PM['licencia']}, y {LICENCIA_EXTRACTO}, con la atribución
          de sus fuentes. Los límites municipales, los de los capítulos 1 y 2, van con la licencia con que los
          redistribuye geoBoundaries, la que dice la tabla. De Carolina del Norte, cuya licencia es la del paquete, el capítulo no
          afirma qué permite sobre los datos.</p>
      </div>
"""

# R3 · T3.1 (lec:C3-18): la tesis del capítulo, con UNA cifra por eslabón de la cadena del módulo 1. Todas salen
# del JSON, y las guardas de abajo comprueban que cada frase sigue siendo cierta de la serie que cita.
_S5 = next(pl for pl in m5["paletas"] if pl["id"] == "Set1")
_alta = m4["n_en_clase_alta"]
_CZ = m9["contiguas"]
if not (m1["n_mapas_distintos"] < m1["n_configuraciones"] and min(_alta) < max(_alta)
        and _S5["simulaciones"][0]["tipo"] == "deuteranopia" and _S5["simulaciones"][0]["dpar"] < 0.5 * _S5["dpar_normal"]
        and 0 < _DPY["n_cambian"] < _DPY["n_con_dato"]
        and _CC["bogota_olson_pct"] > 50 * _CC["bogota_area_pct"]
        and m8["r_individuo"] < m8["r_departamento"] and m8["r_municipio"] < m8["r_individuo"]
        and _CZ["min"] < m9["r_real"] < _CZ["max"]
        and m10["barrido"][0]["r"] < m10["barrido"][-1]["r"] and _sp11["n_estudiantes"] > 0):
    sys.exit("PARADO: la síntesis del módulo 12 dice que cada eslabón de la cadena mueve la cifra (mapas distintos, "
             "clase alta, color, programa, escala, trazado, umbral, quién falta), y el JSON ya no lo sostiene")
_filas_tesis = "".join(fila_rotulo(f[0], f[1], celda_ancha(f[2])) for f in (
    ("Qué variable", "módulo 2",
     f"los diez municipios con más estudiantes reúnen el {n(m2['pct_estudiantes_top10'], 5)} % de ellos, y las listas "
     f"de los veinte primeros por conteo y por puntaje medio se solapan en {ent(m2['solape_top20'])} de 20"),
    ("Qué esquema y cuántas clases", "módulos 3 y 4",
     f"{ent(m1['n_mapas_distintos'])} mapas distintos con {ent(m1['n_configuraciones'])} configuraciones, y una clase más "
     f"alta que va de {ent(min(_alta))} a {ent(max(_alta))} municipios según el esquema"),
    ("Qué programa", "módulos 3 y 6",
     f"{ent(_DPY['n_cambian'])} de {ent(_DPY['n_con_dato'])} municipios cambian de clase entre tmap y GeoPandas con los mismos cuantiles"),
    ("Qué color", "módulo 5",
     f"las dos clases más parecidas de Set1 distan {n(_S5['dpar_normal'], 5)} ΔE, y bajo deuteranopía "
     f"{n(_S5['simulaciones'][0]['dpar'], 5)}"),
    ("Qué área se dibuja", "módulo 7",
     f"Bogotá ocupa el {n(_CC['bogota_area_pct'], 2)} % del área del país en el coropleto y el "
     f"{n(_CC['bogota_olson_pct'], 2)} % del dibujo en el cartograma de Olson"),
    ("Cuántas unidades", "módulo 8",
     f"r = {n(m8['r_individuo'], 5)} entre estudiantes, {n(m8['r_municipio'], 5)} entre municipios y "
     f"{n(m8['r_departamento'], 5)} entre departamentos"),
    ("Dónde van las fronteras", "módulo 9",
     f"con {ent(m9['n_zonas'])} zonas, r va de {n(_CZ['min'], 5)} a {n(_CZ['max'], 5)} según el trazado, y el real "
     f"da {n(m9['r_real'], 5)}"),
    ("A quién se deja entrar", "módulo 10",
     f"r municipal de {n(m10['barrido'][0]['r'], 5)} sin filtrar a {n(m10['barrido'][-1]['r'], 5)} con los municipios de "
     "mil estudiantes o más"),
    ("Quién falta del mapa", "módulo 11",
     f"{ent(_sp11['n_estudiantes'])} estudiantes sin polígono, y {ent(_SINE['Área no municipalizada'])} de las "
     f"{ent(_TA['unidades'])} áreas no municipalizadas sin ninguno"),
))

# El quiz del corte, como lo cuenta el módulo 13 del capítulo 4 (la misma fuente: el simulacro).
_SIM4 = json.loads((SALIDAS / "cap4_simulacro.json").read_text(encoding="utf-8"))
_SIM_C3 = [q for q in _SIM4["preguntas"] if q["capitulo"] == "3"]
_MODS_C3 = sorted({int(m.split(".")[1]) for q in _SIM_C3 for m in q["modulos"].split("-")})
if not _SIM_C3:
    sys.exit("PARADO: el módulo 12 dice dónde se evalúa el capítulo y el simulacro del capítulo 4 ya no trae preguntas de él")

# R3 · V-04 (verificación): «DÓNDE SE EVALÚA» SE LEE DEL PREPARCIAL, no se recuerda. El parcial del Corte I evalúa hasta
# cierto módulo de este capítulo y deja fuera los últimos (que entran en el Corte II); el preparcial 1, que lo anuncia
# a los estudiantes, tiene la tabla de los módulos que entran y la lista de los que no. Aquí se lee de ese documento, se
# comprueba que las dos listas son 1..k y k+1..último, y la prosa dice lo que ellas dicen. Sin fechas.
NOMBRES_MODULOS = [
    "Del dato al mapa", "Normalizar o mentir", "Esquemas de clasificación",
    "El mismo dato, cinco mapas", "Color", "La gramática del mapa temático",
    "Más allá del coropleto", "MAUP I · escala", "MAUP II · zonificación",
    "La falacia ecológica", "Cartografía y ética", "Autoevaluación y ejercicios"]
_N_CONTENIDO = len(NOMBRES_MODULOS) - 1


def lee_parcial_corte_1(texto: str) -> tuple[list[int], list[int]]:
    """(módulos del capítulo 3 que evalúa el parcial del Corte I, módulos que anuncia como fuera) según el preparcial."""
    i = texto.find("<h3>Capítulo 3 ·")
    j = texto.find('<div class="warning">', i)
    if i < 0 or j < 0:
        sys.exit("PARADO: el preparcial 1 ya no trae la sección «Capítulo 3» seguida de «Lo que NO entra»")
    entra = [int(x) for x in re.findall(r"<li><a [^>]*>Módulo (\d+) ·", texto[i:j])]
    k = texto.find("</div>", j)
    sale = [int(x) for x in re.findall(r"<li><strong>Módulo (\d+) ·", texto[j:k])]
    return entra, sale


_PRE1 = RAIZ / "Htmls_Espacial" / "preparcial-corte-1.html"
if not _PRE1.is_file():
    sys.exit("PARADO: no está el preparcial 1, y el módulo 12 dice qué módulos evalúa el parcial del Corte I según él")
_P1_ENTRA, _P1_SALE = lee_parcial_corte_1(_PRE1.read_text(encoding="utf-8"))
if not (_P1_ENTRA and _P1_ENTRA == list(range(1, _P1_ENTRA[-1] + 1)) and _P1_SALE
        and _P1_SALE == list(range(_P1_ENTRA[-1] + 1, _N_CONTENIDO + 1))):
    sys.exit("PARADO: el preparcial 1 ya no evalúa los módulos 1 a k de este capítulo y deja fuera de k + 1 al último de "
             f"contenido: entran {_P1_ENTRA}, quedan fuera {_P1_SALE}")
_P1_K = _P1_ENTRA[-1]
# Entre los que quedan fuera del parcial, los que el quiz sí cubre (el quiz del capítulo 4 lo dice: módulos 3 a 10).
_Q_FUERA = [m for m in _MODS_C3 if m in _P1_SALE]
if not _Q_FUERA:
    sys.exit("PARADO: el módulo 12 dice qué módulos del Corte II entran en el quiz, y el simulacro del capítulo 4 ya no "
             "trae preguntas de ninguno")

MOD12 = cabecera(
    12, "Autoevaluación y ejercicios guiados", "Self-assessment and guided exercises",
    "Comprobar lo aprendido y practicar sobre datos reales las decisiones de los módulos 2 a 11."
) + f"""      <p>El capítulo ha defendido una sola idea desde el módulo 1: el mismo dato produce mapas
        que dicen cosas distintas, y elegir el mapa es una decisión de modelado. La defiende con una cifra por
        eslabón de la cadena de decisiones, y la tabla las reúne:</p>

      <div class="table-wrapper">
        {TABLA_ROTULOS}
          <caption>La tesis del capítulo, eslabón por eslabón: lo que cambió al mover cada decisión.</caption>
          <thead><tr>{cab_rotulo('Decisión')}<th scope="col">Dónde</th><th scope="col">Lo que se midió</th></tr></thead>
          <tbody>
{_filas_tesis}          </tbody>
        </table>
      </div>

      <p>Antes de pasar a los patrones puntuales conviene comprobar que la idea quedó, y sobre todo que quedaron
        sus consecuencias prácticas.</p>

      <p>{_EN_LETRA[N_FINAL].capitalize()} preguntas, sin nota. Cada opción trae su explicación, así que equivocarse aquí
        vale tanto como acertar.</p>

{quiz_html('cap3-quiz', 'Autoevaluación del capítulo 3',
           f'{_EN_LETRA[N_FINAL].capitalize()} preguntas sobre los módulos {_tramos(_cubre("cap3-quiz"))}. Las trampas '
           f'del módulo {MODULO_QUIZ["cap3-trampas"]} y las preguntas del módulo {MODULO_QUIZ["cap3-unidades"]} preguntan otros casos.')}

      <p>Y {_EN_LETRA[N_EJERCICIOS]} ejercicios guiados con su solución calculada. Los {_EN_LETRA[N_EJERCICIOS]} terminan en una
        decisión —qué publicar, qué exigir, qué declarar—, que es lo que este capítulo entrena
        de verdad.</p>

{_NOTA_EJ}{EJ}
{_PROCEDENCIA}
      <div class="tip-box">
        <h4>Para seguir leyendo</h4>
        <p style="margin-bottom:0;"><span data-afirma="c3-m12-01">Sobre el MAUP y la falacia ecológica,
        <cite class="cita" data-ref="moraga2019geospatial" data-loc="§5.5" data-modo="narrativa"></cite></span>;
        <span data-afirma="c3-m12-02">sobre los atributos de las áreas, su interpolación y su dibujo en R,
        <cite class="cita" data-ref="pebesma2023spatial" data-loc="cap. 5; cap. 8" data-modo="narrativa"></cite></span>;
        sobre los cartogramas de círculos, <cite class="cita" data-ref="dorling1996area" data-modo="narrativa"></cite>; y,
        sobre los estudios ecológicos, que se basan en datos agregados, <cite class="cita" data-ref="robinson1950ecological"
        data-modo="narrativa"></cite>.</p>
      </div>

      <div class="tip-box">
        <h4>Los otros capítulos del Corte I</h4>
        <p style="margin-bottom:0;">Los dos anteriores son
        <a href="capitulo-1-datos-espaciales.html">Datos espaciales y la primera ley de la
        geografía</a> y <a href="capitulo-2-crs-georreferenciacion.html">SIG, sistemas de
        referencia y georreferenciación con <code>sf</code></a>.</p>
      </div>

      <div class="tip-box">
        <h4>Lo que viene</h4>
        <p>Con esto se cierra el Corte I.
        <a href="capitulo-4-patrones-puntuales.html">El capítulo 4</a> cambia de tipo
        de dato: deja los polígonos y pasa a los <strong>patrones puntuales</strong>, donde lo
        aleatorio no es el valor sino <em>la posición</em>. Y allí reaparece el MAUP con otro
        disfraz: el tamaño del cuadrante con que se cuenta un patrón cambia lo que el test concluye, como el número de
        zonas cambiaba la correlación en el módulo 8, y la lectura de este capítulo —la escala es parte del resultado
        y va en el pie del mapa— vale también ahí.</p>
        <p style="margin-bottom:0;"><strong>Dónde se evalúa este capítulo.</strong> El parcial del Corte I evalúa
        los módulos {ent(_P1_ENTRA[0])} a {ent(_P1_K)}, hasta el efecto escala del MAUP. Los módulos
        {ent(_P1_SALE[0])} a {ent(_P1_SALE[-1])} —{enumera('«' + NOMBRES_MODULOS[m - 1] + '»' for m in _P1_SALE)}— son materia del
        Corte II, y de ellos {'los módulos' if len(_Q_FUERA) > 1 else 'el módulo'} {enumera(ent(m) for m in _Q_FUERA)}
        entran en el quiz de Brightspace que reúne
        preguntas de este capítulo, sobre sus módulos {ent(_MODS_C3[0])} a {ent(_MODS_C3[-1])}, y del capítulo 4. El módulo
        13 del <a href="capitulo-4-patrones-puntuales.html">capítulo 4</a> trae un simulacro con esa forma, con
        {ent(len(_SIM_C3))} preguntas de este capítulo; no son las del quiz. La autoevaluación de este módulo no
        lleva nota.</p>
      </div>
""" + CIERRE_FUENTES


MODULOS = (MOD1 + MOD2 + MOD3 + MOD4 + MOD5 + MOD6
           + MOD7 + MOD8 + MOD9 + MOD10 + MOD11 + MOD12)

NAV = "".join(
    f"""                <button type="button" class="nav-item{' active' if i == 1 else ''}" onclick="loadModule({i})"{' aria-current="page"' if i == 1 else ''}>
                    {t}
                </button>\n"""
    for i, t in enumerate(NOMBRES_MODULOS, 1))


# =====================================================================
# EL JAVASCRIPT
#
# Ni una cifra escrita aquí: todo sale de DATOS_CAP3 con n5(). Los mapas
# se registran con su JSON LITERAL —no con una función— porque
# `audita_texto_base.geomapas()` solo puede comprobar los cortes, el n y
# el peso de un mapa cuya fuente sea un objeto.
# =====================================================================
def geomapa(ident, clave, paleta=None, extra=""):
    fuente = json.dumps(M[clave], ensure_ascii=False)
    p = f", paleta: '{paleta}'" if paleta else ""
    return f"    GEOMAPAS['{ident}'] = {{ fuente: {fuente}{p}{extra} }};\n"


# LAS DURACIONES SE MIDEN (R3 · T3.1, con el método del capítulo 1). Las mide `precalculo/mide_duraciones_cap1.py`
# sobre el HTML ensamblado, con las tasas de su cabecera (200 palabras/min, ×1.4 en los bloques con fórmula, 2.5 min
# por simulador, 1 min por mapa, tabla o figura, 7.5 líneas de código por minuto en un solo lenguaje, 1.2 min por
# pregunta), y `guardas_de_t34()` para el ensamblado si una se sale de ±15 % de su medida. Cada cifra es la medida
# redondeada al minuto (R4 · fase 3, B3: la ronda 4 añadió texto, las doce medidas subieron y se redeclararon todas a su
# medida, no solo la que se salía de la tolerancia):
#
#     python3 precalculo/mide_duraciones_cap1.py Htmls_Espacial/capitulo-3-cartografia-maup.html
#
# Son las del CAMINO PRINCIPAL: sin los paneles plegables de deducción, que el medidor da aparte, y, en el módulo 12,
# leer y hacer el cuestionario y leer los enunciados de los ejercicios, no resolverlos.
TITULOS = [
    ("Del dato al mapa", "Qué decisiones hay dentro de un coropleto", "11 min"),
    ("Normalizar o mentir", "Conteos, tasas y puntajes medios", "21 min"),
    ("Esquemas de clasificación", "Y por qué R y Python discrepan", "15 min"),
    ("El mismo dato, cinco mapas", "La matriz de discordancia", "11 min"),
    ("Color", "Paletas, luminosidad y daltonismo", "20 min"),
    ("La gramática del mapa temático", "tmap 4, ggplot2 y GeoPandas", "12 min"),
    ("Más allá del coropleto", "Símbolos, dot density, hexbin, cartogramas", "26 min"),
    ("MAUP I · el efecto escala", "La correlación cambia al agregar", "24 min"),
    ("MAUP II · el efecto zonificación", "Mil trazados del mismo país", "19 min"),
    ("La falacia ecológica", "Agregados no son individuos", "16 min"),
    ("Cartografía y ética", "El sesgo entra por la unidad geográfica", "10 min"),
    ("Autoevaluación y ejercicios", f"{N_FINAL} preguntas y {N_EJERCICIOS} ejercicios", "30 min"),
]

COURSE_DATA = (
    "    const courseData = {\n      modules: [\n"
    + "".join(f"        {{ id: {i + 1}, title: {json.dumps(t, ensure_ascii=False)}, "
              f"subtitle: {json.dumps(s, ensure_ascii=False)}, duration: {json.dumps(d, ensure_ascii=False)} }},\n"
              for i, (t, s, d) in enumerate(TITULOS))
    + "      ]\n    };\n\n"
    + "    // Todas las cifras del capítulo, tal como salieron del precálculo.\n"
    + "    // El JavaScript no lleva ninguna escrita: las saca de aquí.\n"
    + "    const DATOS_CAP3 = " + json.dumps(D, ensure_ascii=False) + ";\n"
    + "    const SOL_CAP3 = " + json.dumps(S, ensure_ascii=False) + ";\n"
    + "    const D3 = DATOS_CAP3;\n"
)


# =====================================================================
# Los mapas, con su JSON LITERAL (no una función): `geomapas()` del
# auditor de prosa solo puede comprobar los cortes, el n y el peso de un
# mapa cuya fuente sea un objeto.
# =====================================================================
def geomapa(ident, clave, paleta=None, extra=""):
    fuente = json.dumps(M[clave], ensure_ascii=False)
    pal = f", paleta: '{paleta}'" if paleta else ""
    return f"    GEOMAPAS['{ident}'] = {{ fuente: {fuente}{pal}{extra} }};\n"


# LA GEOMETRÍA MUNICIPAL SE INCRUSTA UNA SOLA VEZ, también aquí.
# El precálculo ya la comparte entre las cuatro capas; registrarla luego
# tres veces en el JS —una por cada div que la usa— la volvía a duplicar
# y el capítulo pesaba 954 KB en vez de 610. Es el mismo error dos
# capas más arriba, y solo se ve mirando el tamaño del archivo.
#
# `fuente` sigue siendo un OBJETO y no una función, que es lo que
# `audita_texto_base.geomapas()` necesita para poder comprobar los
# cortes, el n y el peso.
TABLA_RESPALDO = """    // La tabla de respaldo de los mapas de capas. Para quien no ve el
    // mapa, ESTO es el mapa: por eso describe la capa y el esquema que
    // están activos, y no una vista fija. Los rótulos de clase son los que R
    // escribió (`rotulos`: rangos de enteros con el lado que cierra cada
    // programa); sin ellos, los cortes. Una capa categórica lista sus niveles.
    function tablaCapa(d, capa, vista) {
      const cp = (d.capas && d.capas.length)
        ? (typeof capa === 'string' ? d.capas.find(c => c.id === capa) : d.capas[capa || 0])
        : d;
      const base = cp || d;
      const v = (base.vistas && vista != null && base.vistas[vista]) || base;
      const pct = k => n5(100 * k / d.n, 2) + ' %';
      let filas, cuerpo, esquema = '';
      if (base.tipo === 'categoria') {
        filas = base.niveles.map((nv, i) => `<tr><th scope="row">${nv}</th><td>${miles3(base.tam[i])}</td><td>${pct(base.tam[i])}</td></tr>`).join('');
        if (base.sin_clases) filas = '';
      } else {
        filas = (v.tam || []).map((t, i) =>
          `<tr><th scope="row">${(v.rotulos && v.rotulos[i]) || (n5(v.cortes[i], 2) + ' – ' + n5(v.cortes[i + 1], 2))}</th>` +
          `<td>${miles3(t)}</td><td>${pct(t)}</td></tr>`).join('');
        esquema = ' · ' + (v.etiqueta || v.estilo);
      }
      const nSin = v.n_sin_dato != null ? v.n_sin_dato : (base.n_sin_dato || 0);
      const sin = nSin ? `<tr><th scope="row">sin dato</th><td>${miles3(nSin)}</td><td>${pct(nSin)}</td></tr>` : '';
      return `<table><caption>${base.etiqueta || d.titulo}${esquema} (n = ${miles3(d.n)}).</caption><thead><tr>` +
        `<th scope="col">Clase</th><th scope="col">Unidades</th>` +
        `<th scope="col">%</th></tr></thead><tbody>${filas}${sin}</tbody></table>`;
    }

"""


# =====================================================================
# «Describir el mapa» (2026-11-02)
# =====================================================================
# Lo que se VE en cada mapa, para quien no lo ve: la etiqueta dice qué es
# el mapa; esto, qué enseña. El motor lo pone en el desplegable «Describir
# el mapa» y lo enlaza al lienzo para el lector de pantalla (ver
# `describe_mapa.py`). Los mapas que cambian de esquema, de capa o de
# superposición llevan un texto por estado, y el registro lo elige con la
# misma variable que elige lo que se pinta. Las cifras y los nombres salen
# del JSON —lo que faltaba lo publica R en `visto`—, y cada frase sobre la
# forma tiene su guarda en `main()`: una descripción que miente sobre el
# mapa es peor que ninguna, porque quien la lee no tiene cómo verlo.
from describe_mapa import lista_y, revisa_textos  # noqa: E402

_VI = D["visto"]
# --- Módulo 3: Carolina del Norte, un texto por esquema ----------------
# Lo que cambia de un esquema a otro es cuántos condados caen en cada clase
# y cuáles quedan en la más oscura: las dos cosas están en las vistas del
# mapa (`tam` y `clase`), y los nombres en sus `etiquetas`.
_NC = M["nc_esquemas"]
_NX_CAPA = next(c for c in _NC["capas"] if c["id"] == "cambian")
# Desde R2 el mapa lleva tres capas: el conteo (SID74), su tasa por mil nacimientos y los condados que
# cambian de clase entre R y Python. Las vistas de las dos primeras son los cinco esquemas de R y, al
# final, la partición de Python.
_NCC = {c["id"]: c for c in _NC["capas"]}
_NCV, _NCT, _NCX = _NCC["conteo"], _NCC["tasa"], _NCC["cambian"]
_NC_PY = "quantile_python"


def _oscuros_nc(v, cp=None):
    """Los condados de la clase más alta de una vista, del mayor valor al menor."""
    cp = cp or _NCV
    top = max(v["clase"])
    return sorted(((cp["valor"][i], _NC["etiquetas"][i]) for i, c in enumerate(v["clase"]) if c == top),
                  key=lambda t: (-t[0], t[1]))


def _nombres_nc(osc):
    """«Mecklenburg (44 muertes) y Cumberland (38)»: la unidad, una vez y junto a la primera cifra."""
    return lista_y([f"{nom} ({ent(val)}{' muertes' if k == 0 else ''})" for k, (val, nom) in enumerate(osc)])


_VNC = {v["estilo"]: v for v in _NCV["vistas"]}
_VNT = {v["estilo"]: v for v in _NCT["vistas"]}
_o_nc = {e: _oscuros_nc(v) for e, v in _VNC.items()}
_o_nt = {e: _oscuros_nc(v, _NCT) for e, v in _VNT.items()}
_D_NC = {
    "equal": (
        f"Con intervalos iguales casi todo el estado sale del verde más claro: "
        f"{ent(_VNC['equal']['tam'][0])} de los {ent(_NC['n'])} condados caen en la primera clase, y en la "
        f"más oscura solo quedan {ent(len(_o_nc['equal']))}, {_nombres_nc(_o_nc['equal'])}. El mapa enseña "
        f"esos dos y un fondo casi uniforme."),
    "quantile": (
        f"Con cuantiles las clases salen parejas —entre {ent(min(_VNC['quantile']['tam']))} y "
        f"{ent(max(_VNC['quantile']['tam']))} condados cada una— y el verde oscuro se extiende: "
        f"{ent(len(_o_nc['quantile']))} condados en la clase más alta, de {ent(_VNC['quantile']['cortes'][-2])} a "
        f"{ent(_VNC['quantile']['cortes'][-1])} muertes, donde con intervalos iguales había "
        f"{ent(len(_o_nc['equal']))}."),
    "fisher": (
        f"Con Fisher-Jenks las clases siguen los saltos del dato —"
        + ", ".join(ent(t) for t in _VNC["fisher"]["tam"][:-1]) + f" y {ent(_VNC['fisher']['tam'][-1])} "
        f"condados, de la más clara a la más oscura— y en la más oscura quedan "
        f"{ent(len(_o_nc['fisher']))}: {_nombres_nc(_o_nc['fisher'])}."),
    "sd": (
        f"Con desviación estándar salen {ent(len(_VNC['sd']['tam']))} clases y no las "
        f"{ent(_VNC['sd']['n'])} pedidas, contadas desde la media: {ent(_VNC['sd']['tam'][0])} condados por "
        f"debajo de ella, en durazno, y {ent(len(_o_nc['sd']))} en la más oscura, {_nombres_nc(_o_nc['sd'])}."),
    "headtails": (
        f"Con head/tails cada clase separa la cola de la anterior: "
        + ", ".join(ent(t) for t in _VNC["headtails"]["tam"][:-1]) + f" y {ent(_VNC['headtails']['tam'][-1])} "
        f"condados, y en la más oscura otra vez {_nombres_nc(_o_nc['headtails'])}."),
}
# La partición de Python sobre el conteo: los mismos cortes, cerrados por la derecha.
_cpc = _PYM["cambian_por_corte"]
_D_NC[_NC_PY] = (
    f"Con los mismos cinco cuantiles pero el intervalo cerrado por la derecha, como en mapclassify, las "
    f"clases dejan " + "/".join(ent(t) for t in _VNC[_NC_PY]["tam"]) + f" condados, y no "
    + "/".join(ent(t) for t in _VNC["quantile"]["tam"]) + f": los {ent(_PYM['n_cambian'])} condados "
    f"empatados justo en un corte caen en la clase de abajo.")
DESC_NC = [_D_NC[v["estilo"]] for v in _NCV["vistas"]]


def _y_esquema(etiqueta):
    """«y cuantiles», «e intervalos iguales» (la «y» ante «i» es «e»), «y Fisher-Jenks» (nombre propio, con mayúscula): R2 · V-25."""
    nombre = etiqueta if etiqueta.startswith("Fisher") else etiqueta[:1].lower() + etiqueta[1:]
    return ("e " if nombre[:1] == "i" else "y ") + nombre


_RES_NT = {o["estilo"]: o["n_sin_nombrar"] for o in _NT["oscura"]}


def _desc_tasa(v):
    """Una vista de la tasa por mil nacimientos: cuántos condados por clase y quiénes quedan arriba."""
    osc = _o_nt[v["estilo"]]
    quedan = "queda" if len(osc) == 1 else "quedan"
    if v["estilo"] == _NC_PY:
        return ("Con la tasa por mil nacimientos y los cuantiles cerrados por la derecha, como en mapclassify, "
                "las clases son las mismas que con el lado izquierdo, de "
                + "/".join(ent(t) for t in v["tam"]) + " condados: ningún condado empata en un corte.")
    return (f"Con la tasa por mil nacimientos {_y_esquema(v['etiqueta'])}, las clases dejan "
            + "/".join(ent(t) for t in v["tam"]) + f" condados, de la "
            + ("más baja a la más alta, en durazno las que quedan bajo la media" if v["estilo"] == "sd"
               else "más clara a la más oscura")
            + f"; en la más oscura {quedan} {ent(len(osc))}: "
            + lista_y([f"{nom} ({n(val, 2)} por mil)" for val, nom in osc[:3]])
            + (f" y {ent(_RES_NT[v['estilo']])} más" if _RES_NT[v["estilo"]] else "") + ".")


DESC_NT = [_desc_tasa(v) for v in _NCT["vistas"]]
DESC_NX = (
    f"En {_cn(_NX_CAPA, 1)}, los {ent(_PYM['n_cambian'])} condados que cambian de clase entre R y Python con los "
    f"cuantiles del conteo; los otros {ent(_PYM['n_iguales'])} salen en {_cn(_NX_CAPA, 0)}. Son los "
    f"empatados justo en un corte: "
    + lista_y([f"{ent(c['n'])} con {ent(c['corte'])} {'muerte' if c['corte'] == 1 else 'muertes'}"
               for c in _cpc]) + ". R los pone una clase más arriba que Python.")

# --- Módulo 2: el conteo y el puntaje medio ------------------------------
_CAPAS = {c["id"]: c for c in M["municipios"]["capas"]}
_CT, _TS = _CAPAS["conteo"], _CAPAS["tasa"]
_m2v = _VI["m2"]
_top = D["m2"]["top10_conteo"]
_alt, _baj = _m2v["tasa_altos"], _m2v["tasa_bajos"]
_D_CONTEO = (
    f"Con el conteo, el color sigue a la población. La clase más oscura, {ent(_m2v['conteo_alta_n'])} "
    f"municipios con {ent(_CT['cortes'][-2])} estudiantes o más, reúne el "
    f"{n(_m2v['conteo_alta_pct_estudiantes'], 1)} % de los estudiantes del país; ahí están "
    + lista_y([f"{x['municipio']} ({ent(x['n'])})" for x in _top[:3]])
    + f". Los {ent(_PRES['tam'][0])} municipios sin un solo estudiante valen 0 y están en la clase más clara.")
_D_TASA = (
    f"Con el puntaje medio el país se reordena y las ciudades grandes dejan de dominar. Los puntajes "
    f"más altos son los de "
    + lista_y([f"{x['municipio']} ({x['depto']}, {n(x['punt'], 1)})" for x in _alt])
    + f"; los más bajos, los de tres municipios de {_baj[0]['depto']}: "
    + lista_y([f"{x['municipio']} ({n(x['punt'], 1)})" for x in _baj]) + ".")
DESC_CT = {"conteo": _D_CONTEO, "tasa": _D_TASA}

# --- Módulo 4: la deserción bajo los cinco esquemas ----------------------
_DES = _CAPAS["desercion"]
_OSC = {o["estilo"]: o for o in _VI["m4"]["oscura"]}
_VDES = {v["estilo"]: v for v in _DES["vistas"]}


def _en_zona(o, z):
    """Cuántos municipios de la clase más oscura caen en la zona `z` del dibujo (0 si ninguno)."""
    return dict(zip(o["zonas"], o["zonas_n"])).get(z, 0)


def _deptos(o):
    return lista_y([f"{d} ({ent(k)})" for d, k in zip(o["deptos"], o["deptos_n"])])


def _pocos(o):
    return lista_y([f"{m} ({d})" for m, d in zip(o["municipios"], o["municipios_depto"])])


_o, _v = _OSC["equal"], _VDES["equal"]
_D_DES = {"equal": (
    f"Con intervalos iguales el país sale casi entero en los dos tonos más claros —"
    f"{ent(_v['tam'][0])} y {ent(_v['tam'][1])} municipios— y la clase más oscura, de "
    f"{n(_v['cortes'][-2], 2)} a {n(_v['cortes'][-1], 2)} %, la ocupan {ent(_o['n'])}: {_pocos(_o)}. "
    f"En el norte del dibujo no queda ninguno en ella.")}
_o, _v = _OSC["quantile"], _VDES["quantile"]
_D_DES["quantile"] = (
    f"Con cuantiles cada clase tiene unos {ent(_v['tam'][-1])} municipios, y la más oscura, de "
    f"{n(_v['cortes'][-2], 2)} a {n(_v['cortes'][-1], 2)} %, se reparte por todo el país: "
    f"{ent(_en_zona(_o, 'centro'))} de sus {ent(_o['n'])} municipios están en el centro del dibujo y "
    f"{ent(_en_zona(_o, 'norte'))} en el norte. Los departamentos que más ponen son {_deptos(_o)}.")
_o, _v = _OSC["fisher"], _VDES["fisher"]
_D_DES["fisher"] = (
    f"Con Fisher-Jenks la clase más oscura, de {n(_v['cortes'][-2], 2)} a {n(_v['cortes'][-1], 2)} %, "
    f"se queda en {ent(_o['n'])} municipios: {ent(_en_zona(_o, 'centro'))} en el centro del dibujo y "
    f"apenas {ent(_en_zona(_o, 'norte'))} en el norte. Los departamentos que más ponen son {_deptos(_o)}.")
_o, _v = _OSC["sd"], _VDES["sd"]
_D_DES["sd"] = (
    f"Con desviación estándar casi todo el país sale claro —{ent(_v['tam'][0])} y {ent(_v['tam'][1])} "
    f"municipios en las dos primeras clases— y la más oscura la ocupa un solo municipio, {_pocos(_o)}, con "
    f"{n(max(x for x in _DES['valor'] if x is not None), 2)} %. En el norte no queda ninguno en ella.")
_o, _v = _OSC["headtails"], _VDES["headtails"]
_D_DES["headtails"] = (
    f"Con head/tails el mapa se queda en {ent(len(_v['tam']))} clases, partidas en "
    f"{n(_v['cortes'][1], 2)} %, la media: {ent(_v['tam'][0])} municipios claros y {ent(_v['tam'][1])} oscuros. "
    f"Casi medio país sale del naranja más oscuro, {ent(_en_zona(_o, 'centro'))} de esos municipios en el "
    f"centro del dibujo y {ent(_en_zona(_o, 'norte'))} en el norte.")
DESC_DES = [_D_DES[v["estilo"]] for v in _DES["vistas"] if v["estilo"] != "quantile_python"]

# --- Módulo 7: el coropleto, sus dos superposiciones y los cartogramas --
_m7 = _VI["m7"]
_m7d = D["m7"]
_COR = M["dep_coropleto"]
_ix = {d: i for i, d in enumerate(_m7["departamento"])}
_por_est = sorted(range(len(_m7["departamento"])), key=lambda i: -_m7["est_pct"][i])
_claro = [_COR["etiquetas"][i] for i, c in enumerate(_COR["clase"]) if c == min(_COR["clase"])]
_claro = sorted(_claro, key=lambda d: _m7["est_pct"][_ix[d]])
_g = lambda d, k: _m7[k][_ix[d]]
_B, _AMZ = "Bogotá, D.C.", "Amazonas"
_dd = dict(zip(_m7["puntos_zonas"], _m7["puntos_zonas_n"]))
_D_CARTO = {
    "nada": (
        f"Los {ent(_m7d['n_departamentos'])} departamentos, coloreados por sus estudiantes. Lo más oscuro "
        f"son " + lista_y([_c(_m7["departamento"][i]) for i in _por_est[:3]]) + ", y Bogotá apenas se ve: "
        f"tiene el {n(_g(_B, 'est_pct'), 2)} % de los estudiantes en el {n(_g(_B, 'area_pct_mapa'), 2)} % "
        f"del área. Los {ent(len(_claro))} de la clase más clara —" + lista_y([_c(d) for d in _claro]) + "— ocupan el "
        f"{n(_m7['clase_baja_area_pct'], 1)} % del país con el {n(_m7['clase_baja_est_pct'], 2)} % de los "
        f"estudiantes: un tercio del mapa, en el color más claro, para lo que menos pesa."),
    "simbolos": (
        f"Sobre un fondo neutro, un círculo por departamento con el área proporcional a sus estudiantes. El "
        f"de Bogotá es el más grande, con un radio {n(_m7d['simbolos']['radio_max_rel'], 1)} veces el del "
        f"más pequeño, el de {_m7['departamento'][_por_est[-1]]}, que es apenas un punto: el tamaño "
        f"devuelve a Bogotá el peso que el color le quitaba."),
    "densidad": (
        f"Sobre un fondo neutro, {ent(_m7d['dot_density']['n_puntos'])} puntos, uno por cada "
        f"{ent(_m7d['dot_density']['por_punto'])} estudiantes, sorteados al azar dentro de cada "
        f"departamento, y al menos uno en cada uno, aunque no llegue a esa cifra: {ent(_dd.get('centro', 0))} caen en el centro del dibujo y {ent(_dd.get('norte', 0))} "
        f"en el norte, y el oriente y el sur quedan casi vacíos, con {ent(_dd.get('oriente', 0))} y "
        f"{ent(_dd.get('sur', 0))}."),
}
DESC_CARTO = _D_CARTO
DESC_NCONT = (
    f"Cada departamento se escala alrededor de su centro, sin moverse de su sitio, hasta que su área es "
    f"proporcional a sus estudiantes, y todos con el mismo factor de ampliación, {n(_OL['factor'], 3)}, el mayor "
    f"con el que no se solapa ningún par de departamentos, salvo {_PAR_OL}, que ya se pisan con la escala de Olson "
    f"tal cual, antes de ampliar nada. Así el dibujo ocupa el {n(_OL['area_pct_pais'], 2)} % del "
    f"área del país, y no el {n(_OL['area_pct_pais_sin_factor'], 2)} % que ocuparía tomando a Bogotá como "
    f"referencia. Bogotá, la que más estudiantes tiene por kilómetro cuadrado, pasa de ser el "
    f"{n(_g(_B, 'area_pct_mapa'), 2)} % del mapa a ser el {n(_g(_B, 'area_pct_ncont'), 2)} % del dibujo, y el "
    f"{_AMZ}, que ocupa el {n(_g(_AMZ, 'area_pct_mapa'), 2)} % del mapa, queda en el "
    f"{n(_g(_AMZ, 'area_pct_ncont'), 2)} %.")
DESC_DORLING = (
    f"Un círculo por departamento, de área proporcional a sus estudiantes, empujado hasta que no se "
    f"solape con los vecinos. Los más grandes son " + lista_y(
        [f"{_c(_m7['departamento'][i])} ({n(_m7['area_pct_dorling'][i], 2)} %{' del área' if k == 0 else ''})"
         for k, i in enumerate(_por_est[:2])])
    + "; el mapa pierde la forma del país y solo conserva, más o menos, dónde está cada uno.")
DESC_CONT = (
    f"El país se deforma sin romperse: cada departamento sigue tocando a sus vecinos, pero cambia de "
    f"tamaño. " + lista_y([_c(_m7["departamento"][i]) for i in _por_est[1:4]]) + " crecen, y la Amazonía "
    f"encoge: el {_AMZ} pasa del {n(_g(_AMZ, 'area_pct_mapa'), 2)} % del área al "
    f"{n(_g(_AMZ, 'area_pct_cont'), 2)} %. Con las opciones por defecto del paquete no es exacto: Bogotá, con el "
    f"{n(_g(_B, 'est_pct'), 2)} % de los estudiantes, se queda en el {n(_g(_B, 'area_pct_cont'), 2)} % del "
    f"área.")
_HX = M["dep_hexbin"]
DESC_HEXBIN = (
    f"Son {ent(_m7d['hexbin']['n_hexagonos'])} hexágonos iguales, de {ent(_m7d['hexbin']['entre_lados_km'])} km "
    f"entre lados opuestos, con los estudiantes de cada departamento repartidos según el área que cae en cada uno. El más "
    f"oscuro suma {ent(_m7['hex_max'])} estudiantes, el {n(_m7['hex_max_aporta_pct'], 1)} % de ellos de "
    f"{_c(_m7['hex_max_aporta'])}, y los {ent(_HX['tam'][0])} de la clase más clara no llegan a "
    f"{ent(_HX['cortes'][1])}.")

# --- Módulo 11: los municipios sin un solo estudiante --------------------
DESC_PRESENCIA = (
    f"Casi todo el mapa es {_cn(_PRES, 1)}: {ent(_PRES['tam'][1])} unidades aportan al menos un estudiante. Las "
    f"{ent(_PRES['tam'][0])} que no aportan ninguno —municipios y áreas no municipalizadas— salen en {_cn(_PRES, 0)}, todas en el sur y el oriente del "
    f"dibujo, en la Amazonía: "
    + "; ".join(lista_y([x["municipio"] for x in _SIN if x["depto"] == d]) + f", en {d}" for d in _dep_sin)
    + ".")

# --- Módulo 5: la deserción con una secuencial y con una divergente ------
_PAL_Y, _PAL_R = _CAPAS["pal_ylorrd"], _CAPAS["pal_rdylgn"]
_DES5 = ("Los {n} municipios con dato de deserción, en cinco clases de cuantiles de {a} a {b} municipios cada "
         "una, de {lo} a {hi} %. ")
_base5 = _DES5.format(n=ent(sum(_PAL_Y["tam"])), a=ent(min(_PAL_Y["tam"])), b=ent(max(_PAL_Y["tam"])),
                      lo=_PAL_Y["niveles"][0].split(" – ")[0], hi=_PAL_Y["niveles"][-1].split(" – ")[1].replace(" %", ""))
DESC_PAL = [
    _base5 + "Con YlOrRd, una secuencial, la clase más baja es la más clara y la más alta la más oscura: cada "
    "clase se distingue de la anterior por su claro-oscuro, y por eso la rampa se lee también en gris.",
    _base5 + "Con RdYlGn, una divergente, la clase más baja sale en verde y la más alta en rojo, con el amarillo "
    "en medio. El dato no tiene un centro con significado, así que el mapa inventa uno, y el rojo y el verde "
    "solo se distinguen por su matiz.",
]

# --- Módulos 8 y 9: las zonificaciones dibujadas -------------------------
_Z8 = m8["mapa_zonas"]
_Z9 = {z["id"]: z for z in m9["mapa_zonas"]}
# Quién queda sin zona: en las contiguas, las islas (San Andrés y Providencia), que ninguna zona alcanza por tierra;
# en la arbitraria, los municipios sin un solo estudiante, que no entran en el reparto. El auditor lo comprueba por nombre.
_sin_z = lambda z: (f" {ent(z['n_sin_zona'])} {'municipio queda' if z['n_sin_zona'] == 1 else 'municipios quedan'}"
                    + (" sin zona, por no tener un solo estudiante, y " if z.get("id") == "arbitraria" else
                       " sin zona, por ser isla que ninguna zona alcanza por tierra, y ")
                    + ("se dibuja rayado." if z["n_sin_zona"] == 1 else "se dibujan rayados.")
                    if z["n_sin_zona"] else "")
DESC_Z8 = [
    (f"Una partición contigua al azar en {ent(z['zonas'])} zonas, cada una de un color distinto del de sus vecinas "
     f"(el color se repite en zonas que no se tocan). "
     f"Su correlación es {n(z['r'], 2)}, y la media de las particiones de esta escala, {n(z['media_escala'], 2)}."
     + _sin_z(z)) for z in _Z8]
DESC_Z9 = [
    (f"Los {ent(z['zonas'])} departamentos reales, cada uno de un color distinto del de sus vecinos (el color se "
     f"repite en departamentos que no se tocan); la correlación entre sus medias es {n(z['r'], 4)}, con los "
     f"estudiantes de los municipios que tiene el mapa, y {n(m9['r_real_todos'], 4)} con todos los estudiantes."
     if z["id"] == "real" else
     f"{z['etiqueta'].capitalize()}: {ent(z['zonas'])} zonas contiguas, cada una de un color distinto del de sus "
     f"vecinas (el color se repite en zonas que no se tocan), con una correlación de {n(z['r'], 2)}."
     if z["id"] in ("min", "max") else
     f"Una de las particiones arbitrarias: {ent(z['zonas'])} zonas con los tamaños de los departamentos reales, "
     f"pero repartiendo los municipios al azar, sin contigüidad; los colores se repiten entre las {ent(z['zonas'])} "
     f"y no separan zonas vecinas. Su correlación es {n(z['r'], 2)}.") + _sin_z(z)
    for z in (_Z9[i] for i in ("real", "min", "max", "arbitraria"))]

DESC_TMAP = [
    (f"Los {ent(_DPY['n_con_dato'])} municipios con dato de deserción en cinco clases de cuantiles, con el intervalo "
     f"cerrado por la izquierda, como <code>tmap</code> y <code>classInt</code>: las clases dejan "
     + "/".join(ent(t) for t in _DPY['tam_tmap']) + " municipios.").replace("<code>", "").replace("</code>", ""),
    (f"Los mismos cortes con el intervalo cerrado por la derecha, como <code>ggplot2</code> y GeoPandas: las clases "
     f"dejan " + "/".join(ent(t) for t in _DPY['tam_python']) + f" municipios, y {ent(_DPY['n_cambian'])} cambian de "
     "clase respecto al mapa anterior.").replace("<code>", "").replace("</code>", ""),
    # La tercera vista (R2 · V-13): quiénes son. Los once se nombran, con su departamento y su deserción.
    (f"De los {ent(_DPY['n_con_dato'])} municipios con dato, {ent(_DPY['n_iguales'])} quedan en la "
     f"misma clase con los dos cierres, en {_cn(_DC_CAPA, 0)}, y {ent(_DPY['n_cambian'])} cambian de clase entre tmap y "
     f"ggplot2 o GeoPandas, en {_cn(_DC_CAPA, 1)}: " + lista_y([f"{x['municipio']} ({x['depto']}, {n(x['valor'], 2)} %)"
                                                    for x in _DPY['cambian']])
     + f". Valen exactamente lo que un corte: con el cierre por la izquierda caen en la clase de arriba y con el cierre por la derecha, "
       f"en la de abajo. Otros {ent(_DPY['empates']['n_por_ruido'])}, con {n(_RUIDO['corte'], 2)} %, valen casi un corte y no "
       f"cambian: el corte que calcula classInt es {_RUIDO['corte_completo']}."),
]
DESCRIPCIONES = {
    "cap3-tmap-mapa": DESC_TMAP,
    "cap3-nc": DESC_NC + DESC_NT + [DESC_NX], "cap3-desercion": DESC_DES,
    "cap3-paleta-mapa": DESC_PAL, "cap3-zonas8": DESC_Z8, "cap3-zonas9": DESC_Z9,
    "cap3-conteo-tasa-mapa": [DESC_CT["conteo"], DESC_CT["tasa"]],
    "cap3-carto": [DESC_CARTO["nada"], DESC_CARTO["simbolos"], DESC_CARTO["densidad"]],
    "cap3-carto-ncont": [DESC_NCONT], "cap3-carto-dorling": [DESC_DORLING],
    "cap3-carto-cont": [DESC_CONT], "cap3-hexbin": [DESC_HEXBIN], "cap3-presencia": [DESC_PRESENCIA],
}


def guardas_de_las_descripciones() -> list[str]:
    """Lo que las descripciones afirman de la forma de cada mapa, contra el dato."""
    malos = []

    def exige(cond, que):
        if not cond:
            malos.append(que)

    # Carolina del Norte: la clase más oscura es la última de cada vista.
    for e, v in _VNC.items():
        exige(max(v["clase"]) == len(v["cortes"]) - 1 and len(_o_nc[e]) == v["tam"][-1],
              f"Carolina del Norte, {e}: la clase más oscura no es la última, o no tiene los condados nombrados")
    exige(_VNC["equal"]["tam"][0] * 2 > _NC["n"] and len(_o_nc["equal"]) == 2,
          "Carolina del Norte, intervalos iguales: «casi todo el estado en la primera clase y esos dos» ya no vale")
    exige(max(_VNC["quantile"]["tam"]) <= 2 * min(_VNC["quantile"]["tam"]),
          "Carolina del Norte, cuantiles: «las clases salen parejas» ya no vale")
    exige(len(_VNC["sd"]["tam"]) != _VNC["sd"]["n"],
          "Carolina del Norte, desviación estándar: «salen N clases y no las pedidas» ya no vale")
    # Conteo y puntaje medio.
    exige(_m2v["conteo_alta_n"] == _CT["tam"][-1], "conteo: la clase más oscura no tiene los municipios que se dicen")
    _vt = [x for x in _TS["valor"] if x is not None]
    exige(abs(max(_vt) - _alt[0]["punt"]) < 1e-6 and abs(min(_vt) - _baj[0]["punt"]) < 1e-6
          and len({x["depto"] for x in _baj}) == 1,
          "puntaje medio: los extremos nombrados no son los del mapa, o los tres más bajos no son de un departamento")
    # Deserción: la clase más oscura de cada esquema, y el norte.
    for e, v in _VDES.items():
        o = _OSC[e]
        exige(o["clase"] == len(v["cortes"]) - 1 and o["n"] == v["tam"][-1],
              f"deserción, {e}: la clase más oscura no es la última, o no tiene los municipios que se dicen")
    exige(_OSC["equal"]["n"] == 2 and "norte" not in _OSC["equal"]["zonas"],
          "deserción, intervalos iguales: «dos municipios y ninguno en el norte» ya no vale")
    exige(len(_OSC["quantile"]["zonas"]) >= 6, "deserción, cuantiles: «se reparte por todo el país» ya no vale")
    exige(_en_zona(_OSC["fisher"], "norte") * 3 < _en_zona(_OSC["fisher"], "centro"),
          "deserción, Fisher-Jenks: «apenas N en el norte» frente al centro ya no vale")
    _vd = [(x, i) for i, x in enumerate(_DES["valor"]) if x is not None]
    exige(_OSC["sd"]["n"] == 1 and "norte" not in _OSC["sd"]["zonas"]
          and M["municipios"]["etiquetas"][max(_vd)[1]] == _OSC["sd"]["municipios"][0],
          "deserción, desviación estándar: «un solo municipio, el de más deserción, fuera del norte» ya no vale")
    _ht = _VDES["headtails"]["tam"]
    exige(len(_ht) == 2 and 0.35 < _ht[1] / sum(_ht) < 0.65,
          "deserción, head/tails: «dos clases y medio país oscuro» ya no vale")
    # El coropleto departamental y sus superposiciones.
    _alta = max(_COR["clase"])
    exige(all(_COR["clase"][_COR["etiquetas"].index(_m7["departamento"][i])] == _alta for i in _por_est[:3]),
          "coropleto: los tres de más estudiantes no están en la clase más oscura")
    exige(_g(_B, "area_pct_mapa") < 0.5 and len(_claro) == _COR["tam"][0]
          and 25 < _m7["clase_baja_area_pct"] < 45,
          "coropleto: «Bogotá apenas se ve» o «un tercio del mapa con lo que menos pesa» ya no vale")
    exige(_m7["departamento"][_por_est[0]] == _B, "símbolos: el círculo más grande ya no es el de Bogotá")
    exige(_dd.get("centro", 0) > _dd.get("oriente", 0) + _dd.get("sur", 0)
          and _dd.get("norte", 0) > _dd.get("oriente", 0) + _dd.get("sur", 0)
          and (_dd.get("oriente", 0) + _dd.get("sur", 0)) * 20 < _m7d["dot_density"]["n_puntos"],
          "dot density: «el oriente y el sur casi vacíos» ya no vale")
    _dens = max(range(len(_m7["departamento"])), key=lambda i: _m7["est_pct"][i] / max(_m7["area_pct_mapa"][i], 1e-12))
    exige(_m7["departamento"][_dens] == _B
          and all(abs(a - b) < 1e-6 for a, b in zip(_m7["area_pct_ncont"], _m7["est_pct"])),
          "Olson: Bogotá ya no es la más densa, o el área deja de ser exacta")
    exige(all(abs(_m7["area_pct_dorling"][i] - _m7["est_pct"][i]) < 1e-6 for i in _por_est[:2]),
          "Dorling: el área de los dos más grandes no es su parte de los estudiantes")
    exige(all(_m7["area_pct_cont"][i] > _m7["area_pct_mapa"][i] for i in _por_est[1:4])
          and _g(_AMZ, "area_pct_cont") < _g(_AMZ, "area_pct_mapa") and _g(_B, "area_pct_cont") < _g(_B, "est_pct"),
          "contiguo: «crecen», «la Amazonía encoge» o «no es exacto» ya no vale")
    exige(abs(_m7["hex_max"] - max(_HX["valor"])) < 1e-6 and _m7["hex_max_aporta_pct"] > 50
          and sum(1 for c in _HX["clase"] if c == min(_HX["clase"])) == _HX["tam"][0],
          "hexbin: el más oscuro, quién lo aporta o la clase más clara ya no cuadran con el mapa")
    # Presencia.
    exige(_PRES["tam"][0] == len(_SIN) and _PRES["tam"][1] > 0.95 * sum(_PRES["tam"])
          and {x["zona"] for x in _SIN} <= {"sur", "suroriente", "oriente"},
          "presencia: los municipios sin estudiantes ya no son los del sur y el oriente")
    return malos


_I_SD_NC = [v["estilo"] for v in _NCV["vistas"]].index("sd")
_I_SD_DES = [v["estilo"] for v in _DES["vistas"] if v["estilo"] != "quantile_python"].index("sd")
_NC_ETIQ = [v["etiqueta"] for v in _NCV["vistas"]]
_DES_ETIQ = [v["etiqueta"] for v in _DES["vistas"] if v["estilo"] != "quantile_python"]
_M7J = D["visto"]["m7"]
for _k_ in ("dep_ncont", "dep_dorling", "dep_cont", "dep_coropleto", "dep_hexbin"):
    if M[_k_].get("etiquetas") != _M7J["departamento"] and _k_ != "dep_hexbin":
        sys.exit(f"PARADO: las etiquetas de {_k_} ya no son los departamentos de `visto.m7`, en su orden")

# Lo que cada mapa dice al señalar una unidad (C3-05): el nombre y el valor de la capa que se ve, en la
# unidad que R declara. El navegador no calcula nada: lee el valor de la capa o de `visto.m7`.
LECTURA_JS = """
    // --- lo que dice cada mapa al señalar una unidad -----------------------
    function lecturaMapa3(i, d, o, unid) {
      const cp = geomapaCapa(d, o);
      const nom = (d.etiquetas || [])[i] || ('unidad ' + (i + 1));
      const v = cp.valor ? cp.valor[i] : null;
      if (cp.tipo === 'categoria') return nom + ': ' + (Number.isInteger(v) ? cp.niveles[v - 1] : 'sin dato');
      if (v == null || !isFinite(v)) return nom + ': sin dato';
      const u = unid[cp.id] || unid['*'] || [2, ''];
      return nom + ': ' + (u[0] === 0 ? miles3(v) : n5(v, u[0])) + u[1];
    }
    // La zona y su tamaño al señalar un municipio (R2 · V-04): el color solo separa a las vecinas, y no dice ni a qué zona
    // pertenece el municipio ni cuántos tiene. R publica la zona de cada uno (`zona`) y el tamaño de cada zona (`tam_zona`).
    function lecturaZona3(i, d, o) {
      const cp = geomapaCapa(d, o), nom = (d.etiquetas || [])[i] || ('unidad ' + (i + 1));
      const z = cp.zona ? cp.zona[i] : null;
      if (!Number.isInteger(z)) return nom + ': sin zona';
      const k = cp.tam_zona[z - 1];
      const quien = cp.zona_nombres ? cp.zona_nombres[z - 1] : 'zona ' + z + ' de ' + cp.tam_zona.length;
      return nom + ': ' + quien + ', ' + miles3(k) + (k === 1 ? ' municipio' : ' municipios');
    }
    function lecturaCarto3(i, d, col) {
      const V = D3.visto.m7, nom = (d.etiquetas || [])[i];
      if (nom == null) return '';
      return nom + ': ' + n5(V.est_pct[i], 2) + ' % de los estudiantes, ' + n5(V.area_pct_mapa[i], 2) +
        ' % del área del país' + (col ? ' y ' + n5(V[col][i], 2) + ' % del área de este mapa' : '');
    }
    function tablaCarto3(d, col, titulo) {
      const V = D3.visto.m7;
      const filas = V.departamento.map((dep, i) =>
        '<tr><th scope="row">' + dep + '</th><td>' + n5(V.est_pct[i], 2) + ' %</td><td>' + n5(V.area_pct_mapa[i], 2) +
        ' %</td>' + (col ? '<td>' + n5(V[col][i], 2) + ' %</td>' : '') + '</tr>').join('');
      return '<table><caption>' + titulo + '</caption><thead><tr><th scope="col">Departamento</th>' +
        '<th scope="col">Estudiantes</th><th scope="col">Área en el mapa del país</th>' +
        (col ? '<th scope="col">Área en este mapa</th>' : '') + '</tr></thead><tbody>' + filas + '</tbody></table>';
    }
"""

GEOMAPAS_JS = (
    "    // Estado de los mapas conmutables del capítulo.\n"
    "    let ncVista = 1, ncCapa = 'conteo', desVista = 1, ctCapa = 'conteo', cartoSuper = [];\n"
    "    // El estado INICIAL de cada mando es el que se dibuja y el que pone `controlesMapa3`: los botones lo leen de aquí\n"
    "    // (R2 · V-03, V-07), no de un literal propio; tmapVista es 1 (tmap), 5 (Python) o 'cambian'.\n"
    "    let palCapa = 'pal_ylorrd', zonas8 = 1, zonas9 = 0, tmapVista = 1;\n\n"
    + "    // Lo que se ve en cada estado de los mapas conmutables (ver «Describir el\n"
      "    // mapa» en el ensamblador): el registro elige el texto con la misma\n"
      "    // variable que elige lo que se pinta.\n"
    + "    const DESC3_NC = " + json.dumps(DESC_NC, ensure_ascii=False) + ";\n"
    + "    const DESC3_NT = " + json.dumps(DESC_NT, ensure_ascii=False) + ";\n"
    + "    const DESC3_NX = " + json.dumps(DESC_NX, ensure_ascii=False) + ";\n"
    + "    const DESC3_DES = " + json.dumps(DESC_DES, ensure_ascii=False) + ";\n"
    + "    const DESC3_CT = " + json.dumps(DESC_CT, ensure_ascii=False) + ";\n"
    + "    const DESC3_CARTO = " + json.dumps(DESC_CARTO, ensure_ascii=False) + ";\n"
    + "    const DESC3_PAL = " + json.dumps(DESC_PAL, ensure_ascii=False) + ";\n"
    + "    const DESC3_TMAP = " + json.dumps(DESC_TMAP, ensure_ascii=False) + ";\n"
    + "    const DESC3_Z8 = " + json.dumps(DESC_Z8, ensure_ascii=False) + ";\n"
    + "    const DESC3_Z9 = " + json.dumps(DESC_Z9, ensure_ascii=False) + ";\n"
    + "    const NC_ETIQ = " + json.dumps(_NC_ETIQ, ensure_ascii=False) + ";\n"
    + "    const DES_ETIQ = " + json.dumps(_DES_ETIQ, ensure_ascii=False) + ";\n\n"
    + "    // Los 1 122 municipios, UNA sola vez: tres mapas del capítulo\n"
      "    // los comparten y solo cambian de capa.\n"
    + "    const MAPA_MUNICIPIOS = " + json.dumps(M["municipios"], ensure_ascii=False) + ";\n\n"
    + TABLA_RESPALDO + LECTURA_JS
    # Carolina del Norte: tres capas (conteo, tasa, condados que cambian) y, en las dos primeras, los cinco
    # esquemas de R y el de Python. Con «Desviación estándar» la paleta es divergente, centrada en la media.
    + geomapa('cap3-nc', 'nc_esquemas', None,
              ", get capa() { return ncCapa; }"
              ", get vista() { return ncCapa === 'cambian' ? null : ncVista; }"
              f", get paleta() {{ return ncCapa !== 'cambian' && ncVista === {_I_SD_NC} ? 'divergente' : 'verde'; }}"
              ", get titulo() { return ncCapa === 'cambian' ? 'Carolina del Norte · condados que cambian de clase "
              "entre R y Python' : 'Carolina del Norte · ' + (ncCapa === 'conteo' ? 'muertes súbitas (SID74)' : "
              "'tasa por 1 000 nacimientos') + ' · ' + NC_ETIQ[ncVista]; }"
              f", etiqueta: 'Los {ent(_NC['n'])} condados de Carolina del Norte coloreados por SID74, por su tasa "
              "por 1 000 nacimientos o por si cambian de clase entre R y Python, con el esquema de clasificación "
              "que se elija.'"
              ", altoMax: 360"
              ", tabla: d => tablaCapa(d, ncCapa, ncCapa === 'cambian' ? null : ncVista)"
              ", descripcion: () => ncCapa === 'cambian' ? DESC3_NX : (ncCapa === 'conteo' ? DESC3_NC : DESC3_NT)[ncVista]"
              ", lectura: (i, d, o) => lecturaMapa3(i, d, o, { conteo: [0, ' muertes súbitas'], "
              "tasa: [2, ' muertes por 1 000 nacimientos'] })"
              ", get nombreSinDato() { return 'sin dato'; }")
    + "    GEOMAPAS['cap3-desercion'] = { fuente: MAPA_MUNICIPIOS,"
      " get paleta() { return desVista === " + str(_I_SD_DES) + " ? 'divergente' : 'naranja'; },"
      " capa: 'desercion', get vista() { return desVista; }, altoMax: 560,"
      " get titulo() { return 'Colombia · deserción escolar (%) · ' + DES_ETIQ[desVista]; },"
      " etiqueta: 'Los " + ent(len(M["municipios"]["etiquetas"])) + " municipios de Colombia coloreados por su tasa de deserción"
      " escolar, con el esquema de clasificación que se elija.',"
      " tabla: d => tablaCapa(d, 'desercion', desVista),"
      " lectura: (i, d, o) => lecturaMapa3(i, d, o, { '*': [2, ' % de deserción'] }),"
      " descripcion: () => DESC3_DES[desVista] };\n"
    + "    GEOMAPAS['cap3-tmap-mapa'] = { fuente: MAPA_MUNICIPIOS,"
      " get paleta() { return tmapVista === 'cambian' ? 'verde' : 'naranja'; },"
      " get capa() { return tmapVista === 'cambian' ? 'des_cambian' : 'desercion'; },"
      " get vista() { return tmapVista === 'cambian' ? null : tmapVista; }, altoMax: 560,"
      " get nombreSinDato() { return 'sin dato'; },"
      " get pieLeyenda() { return tmapVista === 1 ? 'tmap y classInt: cada clase incluye su extremo izquierdo, [a, b), y la última "
      "incluye los dos.' : tmapVista === 5 ? 'ggplot2 y GeoPandas: cada clase incluye su extremo derecho, (a, b], y la primera "
      "incluye los dos.' : undefined; },"
      " get titulo() { return tmapVista === 'cambian' ? 'Colombia · municipios que cambian de clase entre tmap y GeoPandas' : "
      "'Colombia · deserción por cuantiles · ' + (tmapVista === 1 ? 'tmap y classInt: cierra por la izquierda'"
      " : 'ggplot2 y GeoPandas: cierra por la derecha'); },"
      " etiqueta: 'Los " + ent(len(M["municipios"]["etiquetas"])) + " municipios de Colombia coloreados por su tasa de deserción en cinco clases de "
      "cuantiles, con el intervalo cerrado por la izquierda (tmap), cerrado por la derecha (ggplot2 y GeoPandas), o solo los que cambian de clase entre los dos.',"
      " tabla: d => tablaCapa(d, tmapVista === 'cambian' ? 'des_cambian' : 'desercion', tmapVista === 'cambian' ? null : tmapVista),"
      " lectura: (i, d, o) => lecturaMapa3(i, d, o, { '*': [2, ' % de deserción'] }),"
      " descripcion: () => DESC3_TMAP[tmapVista === 1 ? 0 : tmapVista === 5 ? 1 : 2] };\n"
    + "    GEOMAPAS['cap3-conteo-tasa-mapa'] = { fuente: MAPA_MUNICIPIOS, paleta: 'verde',"
      " get capa() { return ctCapa; }, altoMax: 560,"
      " get titulo() { return ctCapa === 'conteo' ? 'Colombia · estudiantes de Saber 11 por municipio (conteo)'"
      " : 'Colombia · puntaje global medio por municipio'; },"
      " get nombreSinDato() { return ctCapa === 'conteo' ? 'sin estudiantes (0)' : 'sin estudiantes, sin puntaje'; },"
      " etiqueta: 'Los " + ent(len(M["municipios"]["etiquetas"])) + " municipios coloreados por el conteo de estudiantes o por su"
      " puntaje medio, según lo que se elija.',"
      " tabla: d => tablaCapa(d, ctCapa, null),"
      " lectura: (i, d, o) => lecturaMapa3(i, d, o, { conteo: [0, ' estudiantes'], tasa: [1, ' puntos de puntaje medio'] }),"
      " descripcion: () => DESC3_CT[ctCapa] };\n"
    + "    GEOMAPAS['cap3-presencia'] = { fuente: MAPA_MUNICIPIOS,"
      " capa: 'presencia', altoMax: 560,"
      " titulo: 'Colombia · municipios con y sin estudiantes en Saber 11 de " + str(D["fuente"]["anio"]) + "',"
      " etiqueta: 'Los " + ent(len(M["municipios"]["etiquetas"])) + " municipios, distinguiendo los que aportan al menos un"
      " estudiante a la cohorte de los que no aportan ninguno.',"
      " tabla: d => tablaCapa(d, 'presencia', null),"
      " lectura: (i, d, o) => lecturaMapa3(i, d, o, {}),"
      " descripcion: " + json.dumps(DESC_PRESENCIA, ensure_ascii=False) + " };\n"
    # El módulo 5: la deserción con las dos paletas, para que el conmutador de daltonismo tenga algo que mover.
    + "    GEOMAPAS['cap3-paleta-mapa'] = { fuente: MAPA_MUNICIPIOS,"
      " get capa() { return palCapa; }, altoMax: 420,"
      " get titulo() { return 'Colombia · deserción escolar con ' + (palCapa === 'pal_ylorrd' ? 'YlOrRd, una secuencial'"
      " : 'RdYlGn, una divergente'); },"
      " etiqueta: 'La deserción escolar municipal en cinco clases de cuantiles, pintada con una paleta secuencial "
      "(YlOrRd) o con una divergente (RdYlGn), según lo que se elija.',"
      " tabla: d => tablaCapa(d, palCapa, null),"
      " lectura: (i, d, o) => lecturaMapa3(i, d, o, {}),"
      " descripcion: () => DESC3_PAL[palCapa === 'pal_ylorrd' ? 0 : 1] };\n"
    # Los módulos 8 y 9: las particiones dibujadas.
    + "    GEOMAPAS['cap3-zonas8'] = { fuente: MAPA_MUNICIPIOS,"
      " get capa() { return 'zonas8_' + D3.m8.mapa_zonas[zonas8].zonas; }, altoMax: 420,"
      " nombreSinDato: 'sin zona (isla)',"
      " get titulo() { const z = D3.m8.mapa_zonas[zonas8]; return 'Colombia · ' + z.zonas + ' zonas contiguas al azar, r = ' + n5(z.r, 2) + "
      "'; media de su escala, ' + n5(z.media_escala, 2); },"
      " etiqueta: 'Los " + ent(len(M["municipios"]["etiquetas"])) + " municipios de Colombia agrupados en " + enumera((ent(z['zonas']) for z in _Z8), 'o') + " zonas contiguas "
      "al azar; cada mancha de un mismo color es una zona.',"
      " lectura: (i, d, o) => lecturaZona3(i, d, o),"
      " descripcion: () => DESC3_Z8[zonas8] };\n"
    + "    GEOMAPAS['cap3-zonas9'] = { fuente: MAPA_MUNICIPIOS,"
      " get capa() { return 'zonas9_' + D3.m9.mapa_zonas[zonas9].id; }, altoMax: 420,"
      " get nombreSinDato() { return D3.m9.mapa_zonas[zonas9].id === 'arbitraria' ? 'sin zona (sin estudiantes)' : 'sin zona (isla)'; },"
      " get titulo() { const z = D3.m9.mapa_zonas[zonas9]; return 'Colombia · ' + D3.m9.n_zonas + ' zonas: ' + z.etiqueta + ', r = ' + n5(z.r, 2); },"
      " etiqueta: 'Los " + ent(len(M["municipios"]["etiquetas"])) + " municipios de Colombia agrupados en " + ent(m9['n_zonas']) + " zonas, de cuatro formas: los "
      "departamentos reales, la partición contigua de r más baja, la de r más alta y una arbitraria.',"
      " lectura: (i, d, o) => lecturaZona3(i, d, o),"
      " descripcion: () => DESC3_Z9[zonas9] };\n"
    + geomapa('cap3-carto', 'dep_coropleto', 'verde', ", get superpuestas() { return cartoSuper; }"
              ", get fondoNeutro() { return cartoSuper.length > 0; }"
              ", get pieLeyenda() { return cartoSuper[0] === 'densidad' ? 'Fondo neutro: el color de cada "
              "departamento no codifica nada; la densidad la dan los puntos, al menos uno por departamento.' : cartoSuper[0] === 'simbolos' ? "
              "'Fondo neutro: el color de cada departamento no codifica nada; el valor lo da el área del círculo.' "
              ": undefined; }"
              ", get titulo() { return cartoSuper[0] === 'simbolos' ? 'Símbolos proporcionales sobre un fondo "
              "neutro' : cartoSuper[0] === 'densidad' ? 'Dot density sobre un fondo neutro' : "
              "'Coropleto de estudiantes por departamento'; }"
              ", altoMax: 560"
              ", lectura: (i, d) => lecturaCarto3(i, d, null)"
              ", tabla: d => tablaCarto3(d, null, 'Estudiantes y área de cada departamento')"
              ", descripcion: () => DESC3_CARTO[cartoSuper[0] || 'nada']")
    # `silueta: false` EN LOS TRES CARTOGRAMAS, y dicho a mano (R2, T2.1, 2026-11-17).
    # El motor traza una silueta en tinta alrededor de los coropletos para que la
    # clase más clara no se pierda contra el fondo. En un cartograma EL ÁREA ES EL
    # DATO, y un filo de 1 px alrededor de cada unidad la falsea: en el no contiguo
    # doblaba la tinta a 375 px y hacía crecer de 5 a 8 veces a los departamentos
    # pequeños; en el de Dorling fundía dos pares de círculos. El motor ya no la
    # traza donde las unidades no se tocan, pero el contiguo de Dougenik SÍ es un
    # teselado y la llevaría: aquí no se deja a lo que el motor deduzca.
    #
    # El hexbin NO la apaga. Sus celdas son iguales y no codifican nada con el
    # área; la silueta solo rodea el contorno exterior de la rejilla, y sin ella
    # los hexágonos de la clase más clara se pierden contra el fondo, que es el
    # defecto que la silueta vino a arreglar.
    + geomapa('cap3-carto-ncont', 'dep_ncont', 'verde',
              ", silueta: false, altoMax: 560, superpuestas: ['nombres']"
              ", titulo: 'Cartograma de Olson · el área de cada departamento es su parte de los estudiantes'"
              ", lectura: (i, d) => lecturaCarto3(i, d, 'area_pct_ncont')"
              ", tabla: d => tablaCarto3(d, 'area_pct_ncont', 'Estudiantes, y área de cada departamento en el mapa y en el cartograma de Olson')"
              ", descripcion: " + json.dumps(DESC_NCONT, ensure_ascii=False))
    + geomapa('cap3-carto-dorling', 'dep_dorling', 'verde',
              ", silueta: false, altoMax: 560, superpuestas: ['nombres']"
              ", titulo: 'Cartograma de Dorling · un círculo por departamento'"
              ", lectura: (i, d) => lecturaCarto3(i, d, 'area_pct_dorling')"
              ", tabla: d => tablaCarto3(d, 'area_pct_dorling', 'Estudiantes, y área de cada departamento en el mapa y en el cartograma de Dorling')"
              ", descripcion: " + json.dumps(DESC_DORLING, ensure_ascii=False))
    + geomapa('cap3-carto-cont', 'dep_cont', 'verde',
              ", silueta: false, altoMax: 560, superpuestas: ['nombres']"
              ", titulo: 'Cartograma contiguo de Dougenik · el país se deforma sin romperse'"
              ", lectura: (i, d) => lecturaCarto3(i, d, 'area_pct_cont')"
              ", tabla: d => tablaCarto3(d, 'area_pct_cont', 'Estudiantes, y área de cada departamento en el mapa y en el cartograma contiguo')"
              ", descripcion: " + json.dumps(DESC_CONT, ensure_ascii=False))
    + geomapa('cap3-hexbin', 'dep_hexbin', 'naranja',
              ", titulo: 'Hexbin · estudiantes repartidos por el área de cada hexágono'"
              ", descripcion: " + json.dumps(DESC_HEXBIN, ensure_ascii=False))
)

SIMULADORES_JS = f"""
    // --- los simuladores --------------------------------------------
    //
    // `n5` NO lo trae la plantilla: lo define cada capítulo. Suponerlo
    // costó un ReferenceError que se llevó por delante
    // `iniciarSimuladores()` entero — el mismo modo de fallo del defecto
    // nº 4 de A.13, y con la misma causa: escribir de memoria el nombre
    // de una función en vez de comprobarlo.
    const n5 = (x, d) => Number(x).toFixed(d == null ? 5 : d);
    // Como `ent()` en la prosa: agrupa los miles con U+202F, también los de cuatro cifras.
    const mil3 = x => String(x).replace(/\B(?=(\d{{3}})+(?!\d))/g, '\u202f');
    // Agrupa SIEMPRE los miles, también los de cuatro cifras (`toLocaleString('es-ES')` no agrupa «1736», y la prosa dice
    // «1 736»): el mismo separador (U+202F) que `mil3`.
    const miles3 = x => mil3(Math.round(Number(x)));

    // CONTRATO DEL MOTOR: un simulador DEVUELVE sus gráficos. No existe
    // `registrarGrafico` — escribirla de memoria costó un ReferenceError
    // que se llevó por delante iniciarSimuladores() entero (A.13, nº 4).
    const C3 = {{ verde: '#1a7358', naranja: '#FF6600', gris: '#8a8a8a',
                 azul: '#0072B2', rojo: '#D55E00' }};

    function lectura3(raiz, pares) {{
      const c = raiz.querySelector('.simulador-lectura');
      if (!c) return;
      c.innerHTML = pares.map(([k, v]) =>
        `<span class="lectura-item"><span class="lectura-etiqueta">${{k}}</span> ` +
        `<span class="lectura-valor">${{v}}</span></span>`).join('');
    }}

    function botones3(raiz, ops, alPulsar, activo, aparte) {{
      let cont = raiz.querySelector('.simulador-controles');
      if (!cont) return;
      if (aparte) {{
        // Una segunda fila de botones en SU PROPIO contenedor, debajo de la primera.
        const todos = raiz.querySelectorAll('.simulador-controles');
        const nuevo = document.createElement('div');
        nuevo.className = 'simulador-controles';
        todos[todos.length - 1].insertAdjacentElement('afterend', nuevo);
        cont = nuevo;
      }}
      cont.innerHTML = '';
      ops.forEach((op, i) => {{
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'sim-btn' + (i === (activo || 0) ? ' active' : '');
        b.setAttribute('aria-pressed', String(i === (activo || 0)));
        b.textContent = op.etiqueta;
        b.onclick = () => {{
          cont.querySelectorAll('.sim-btn').forEach(x => {{
            x.classList.remove('active');
            x.setAttribute('aria-pressed', 'false');
          }});
          b.classList.add('active');
          b.setAttribute('aria-pressed', 'true');
          alPulsar(op.valor);
        }};
        cont.appendChild(b);
      }});
    }}

    // Un deslizador de pasos discretos, el mismo del capítulo 6: su rótulo, su salida y el valor que
    // oye el lector de pantalla (`aria-valuetext`). Va en SU PROPIO `.simulador-controles`, debajo del de
    // los botones: la plantilla pasa a fila flexible todo contenedor con un `.sim-btn` dentro, y lo hace
    // porque «ninguna botonera comparte contenedor con un deslizador». Ese contrato se respeta.
    function deslizador3(raiz, opciones, etiqueta, iniPos, alCambiar) {{
      const prim = raiz.querySelector('.simulador-controles');
      if (!prim) return;
      raiz.querySelectorAll('.simulador-controles.deslizador3').forEach(x => x.remove());
      const cont = document.createElement('div');
      cont.className = 'simulador-controles deslizador3';
      prim.insertAdjacentElement('afterend', cont);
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
      const pinta = () => {{
        const o = opciones[+input.value];
        salida.textContent = o[1];
        input.setAttribute('aria-valuetext', etiqueta + ': ' + o[1]);
      }};
      input.addEventListener('input', () => {{ pinta(); alCambiar(+input.value); }});
      caja.append(rotulo, input);
      cont.appendChild(caja);
      pinta();
    }}

    // Módulo 1 · las 35 configuraciones
    SIMULADORES['cap3-config'] = function (raiz) {{
      // LAS 35 CONFIGURACIONES, todas (2026-10-27). El título y el pie prometían elegir el esquema Y el
      // número de clases, y solo había esquema, con k = 5: eran las cinco vistas del mapa de abajo. Ahora
      // recorre `m1.rejilla`, y cada configuración trae las clases que SALEN, que con Desviación
      // estándar y Head/tails no son las k pedidas: el número de barras lo dice.
      const ESQ = ['equal', 'quantile', 'fisher', 'sd', 'headtails'];
      const ETQ = ['Intervalos iguales', 'Cuantiles', 'Fisher-Jenks',
                   'Desviación estándar', 'Head/tails'];
      const R = D3.m1.rejilla;
      const KS = [...new Set(R.map(r => r.k))].sort((a, b) => a - b);
      let iEsq = 1, iK = KS.indexOf({_K_INI});
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {{
        type: 'bar',
        data: {{ labels: [], datasets: [{{ label: 'municipios por clase', data: [],
                 backgroundColor: C3.verde }}] }},
        // Sin leyenda (R2 · V-32): su muestra era el verde casi blanco de la clase 1, y no dice nada de las demás; cada barra
        // lleva el color de su clase y el eje dice qué cuenta.
        options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }},
          scales: {{ y: {{ beginAtZero: true, title: {{ display: true, text: 'municipios por clase' }} }} }} }}
      }});
      const pinta = () => {{
        const r = R.find(c => c.esquema === ESQ[iEsq] && c.k === KS[iK]);
        g.data.labels = r.tam.map((_, i) => 'clase ' + (i + 1));
        g.data.datasets[0].data = r.tam;
        // Cada barra con el color que su clase lleva en el mapa del módulo 4 (R2 · C3-22).
        g.data.datasets[0].backgroundColor = r.tam.map((_, i) => geomapaColor('verde', r.tam.length > 1 ? i / (r.tam.length - 1) : 0.5));
        g.update();
        lectura3(raiz, [
          ['esquema', ETQ[iEsq]],
          ['k pedida', r.k],
          ['clases que salen', r.n_clases === r.k ? r.n_clases : r.n_clases + ' (no las ' + r.k + ' pedidas)'],
          ['en la clase más alta', r.tam[r.tam.length - 1] + (r.tam[r.tam.length - 1] === 1 ? ' municipio' : ' municipios')],
          ['configuraciones del capítulo', D3.m1.n_configuraciones],
          ['mapas realmente distintos', D3.m1.n_mapas_distintos]
        ]);
      }};
      botones3(raiz, ESQ.map((e, i) => ({{ etiqueta: ETQ[i], valor: i }})),
               i => {{ iEsq = i; pinta(); }}, 1);
      deslizador3(raiz, KS.map(k => [k, 'k = ' + k]), 'clases pedidas', iK, i => {{ iK = i; pinta(); }});
      pinta();
      return [g];
    }};

    // Módulo 2 · conteo contra puntaje medio
    SIMULADORES['cap3-conteo-tasa'] = function (raiz) {{
      const t = D3.m2;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      let modo = 'conteo', lista = t.top10_conteo;
      const g = new Chart(ctx, {{
        type: 'bar',
        data: {{ labels: [], datasets: [{{ label: '', data: [], backgroundColor: C3.verde }}] }},
        // C3-27 / C3-08: en la vista del puntaje, la ventana emergente dice también cuántos estudiantes tiene el
        // municipio: un puntaje medio alto sobre pocos estudiantes no es lo mismo que sobre miles.
        options: {{ indexAxis: 'y', responsive: true, maintainAspectRatio: false,
          plugins: {{ tooltip: {{ callbacks: {{ label: (it) => modo === 'conteo'
              ? miles3(it.raw) + ' estudiantes'
              : n5(it.raw, 1) + ' puntos, sobre ' + miles3(lista[it.dataIndex].n) + ' estudiantes' }} }} }},
          scales: {{ x: {{ beginAtZero: true }} }} }}
      }});
      const pinta = () => {{
        lista = modo === 'conteo' ? t.top10_conteo : t.top10_tasa;
        g.data.labels = lista.map(x => x.municipio);
        g.data.datasets[0].data = lista.map(x => modo === 'conteo' ? x.n : x.punt);
        g.data.datasets[0].label = modo === 'conteo' ? 'estudiantes' : 'puntaje medio';
        g.data.datasets[0].backgroundColor = modo === 'conteo' ? C3.verde : C3.naranja;
        g.update();
        ctCapa = modo === 'conteo' ? 'conteo' : 'tasa';
        const el = document.querySelector('[data-geomapa="cap3-conteo-tasa-mapa"]');
        if (el && el.__geomapa) el.__geomapa.dibuja();
        const l0 = lista[0], l9 = lista[lista.length - 1];
        lectura3(raiz, [
          modo === 'conteo' ? ['el primero', l0.municipio + ', ' + miles3(l0.n) + ' estudiantes']
                            : ['el primero', l0.municipio + ', ' + n5(l0.punt, 1) + ' puntos'],
          modo === 'conteo' ? ['el décimo', l9.municipio + ', ' + miles3(l9.n)]
                            : ['el décimo', l9.municipio + ', ' + n5(l9.punt, 1)],
          modo === 'conteo' ? ['estudiantes en los 10 mayores', n5(t.pct_estudiantes_top10, 2) + ' %']
                            : ['estudiantes en los 10 de mayor puntaje',
                               n5(100 * lista.reduce((a, x) => a + x.n, 0) / t.n_estudiantes, 2) + ' %'],
          ['r de Pearson', n5(t.r_conteo_tasa)],
          ['rho de Spearman', n5(t.rho_conteo_tasa) + ' (p = ' + n5(t.rho_p, 2) + ')'],
          ['comparten del top-20', t.solape_top20 + ' de 20']
        ]);
      }};
      botones3(raiz, [{{ etiqueta: 'Conteo de estudiantes', valor: 'conteo' }},
                      {{ etiqueta: 'Puntaje medio', valor: 'tasa' }}],
               m => {{ modo = m; pinta(); }});
      pinta();
      return [g];
    }};

    // Módulo 2 · el embudo: puntaje medio contra número de estudiantes, con la banda de error de muestreo
    SIMULADORES['cap3-embudo'] = function (raiz) {{
      const E = D3.m2.embudo;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      let conBanda = true;
      // La banda de cada quinto, como dos líneas con un hueco (null) entre quintos: el salto entre un
      // grupo y el siguiente es el cambio de la desviación de dentro, y se queda a la vista.
      const linea = (lado) => {{
        const pts = [];
        E.banda.forEach((b, i) => {{
          b.n.forEach((nn, j) => pts.push({{ x: nn, y: b[lado][j] }}));
          if (i < E.banda.length - 1) pts.push({{ x: null, y: null }});
        }});
        return pts;
      }};
      const ext = E.extremos.map(x => ({{ x: x.n, y: x.punt, nombre: x.municipio, lado: x.lado }}));
      const rotular = {{
        id: 'rotulosEmbudo',
        afterDatasetsDraw(ch) {{
          const c = ch.ctx, ds = ch.data.datasets[2], meta = ch.getDatasetMeta(2);
          c.save(); c.font = '11px Montserrat, sans-serif'; c.fillStyle = '#012820';
          // Los dos más extremos de cada lado, para no tapar el embudo con veinte nombres; en un lienzo estrecho
          // (el teléfono) el segundo nombre pisaba al primero, y se rotula solo el más extremo.
          const arr = ds.data.map((d, i) => [d, i]);
          // Cada nombre se coloca donde no pise a otro punto marcado ni a otro nombre (R2 · V-21: «Paipa» tapaba el punto
          // de Pamplona): a la derecha, a la izquierda, o un renglón más arriba o más abajo.
          const puntos = meta.data.map(e => ({{ x: e.x, y: e.y }}));
          const hechas = [];
          const choca = r => hechas.some(q => r.x0 < q.x1 && r.x1 > q.x0 && r.y0 < q.y1 && r.y1 > q.y0) ||
            puntos.some(p => p.x + 6 > r.x0 && p.x - 6 < r.x1 && p.y + 6 > r.y0 && p.y - 6 < r.y1);
          [['alto', 1], ['bajo', -1]].forEach(([lado, sg]) => {{
            arr.filter(([d]) => d.lado === lado).sort((a, b) => sg * (b[0].y - a[0].y)).slice(0, ch.width < 480 ? 1 : 2)
              .forEach(([d, i]) => {{
                const e = meta.data[i]; if (!e) return;
                const w = c.measureText(d.nombre).width;
                const prueba = [[7, 3, 'l'], [-7, 3, 'r'], [7, -9, 'l'], [7, 15, 'l'], [-7, -9, 'r'], [-7, 15, 'r'],
                  [7, -20, 'l'], [-7, -20, 'r'], [16, 12, 'l']]
                  .map(([dx, dy, al]) => {{
                    const x0 = al === 'l' ? e.x + dx : e.x + dx - w;
                    return {{ dx, dy, al, x0, x1: x0 + w, y0: e.y + dy - 9, y1: e.y + dy + 3 }};
                  }});
                const buena = prueba.find(r => r.x0 >= ch.chartArea.left + 2 && r.y1 <= ch.chartArea.bottom + 1 && r.x1 <= ch.chartArea.right + 10 && !choca(r)) ||
                  prueba.find(r => r.x1 <= ch.chartArea.right + 10 && r.x0 >= 0) || prueba[1];
                hechas.push(buena);
                c.textAlign = buena.al === 'l' ? 'left' : 'right';
                c.fillText(d.nombre, e.x + buena.dx, e.y + buena.dy);
              }});
          }});
          c.restore();
        }}
      }};
      const g = new Chart(ctx, {{
        type: 'scatter',
        data: {{ datasets: [
          {{ label: 'municipios', data: E.n.map((nn, i) => ({{ x: nn, y: E.punt[i] }})),
            backgroundColor: 'rgba(26,115,88,.45)', pointRadius: 2.5, pointHoverRadius: 5 }},
          {{ label: 'media ± 2 errores de muestreo', data: linea('lo'), showLine: true, spanGaps: false,
            borderColor: C3.naranja, borderWidth: 2, pointRadius: 0, backgroundColor: C3.naranja }},
          {{ label: 'los 10 más altos y los 10 más bajos', data: ext, backgroundColor: C3.azul, pointRadius: 4.5, pointHoverRadius: 6 }},
          {{ label: 'media ± 2 errores (superior)', data: linea('hi'), showLine: true, spanGaps: false,
            borderColor: C3.naranja, borderWidth: 2, pointRadius: 0 }}
        ] }},
        options: {{ responsive: true, maintainAspectRatio: false, animation: false,
          plugins: {{ legend: {{ labels: {{ filter: (it) => it.datasetIndex < 3 }} }},
            tooltip: {{ filter: (it) => it.datasetIndex === 0 || it.datasetIndex === 2,
              callbacks: {{ label: (it) => (it.raw.nombre ? it.raw.nombre + ': ' : '') +
                miles3(it.raw.x) + ' estudiantes, puntaje ' + n5(it.raw.y, 1) }} }} }},
          // En un lienzo estrecho (el teléfono) las marcas de cada década se tocaban y la última se cortaba contra el borde:
          // una marca cada dos décadas y un margen a la derecha.
          layout: {{ padding: {{ right: 16 }} }},
          scales: {{ x: {{ type: 'logarithmic', min: 10, title: {{ display: true, text: 'estudiantes del municipio (escala logarítmica)' }},
                          ticks: {{ maxRotation: 0, autoSkip: false,
                                   callback: function (v) {{ return (this.chart.width < 480 ? [10, 1000, 100000] : [10, 100, 1000, 10000, 100000]).includes(v) ? mil3(v) : ''; }} }} }},
                    // Un paso de aire bajo el municipio más bajo: ahí va su nombre.
                    y: {{ suggestedMin: Math.min(...E.punt) - 20, title: {{ display: true, text: 'puntaje global medio' }} }} }} }},
        plugins: [rotular]
      }});
      const pinta = () => {{
        g.data.datasets[1].hidden = !conBanda;
        g.data.datasets[3].hidden = !conBanda;
        g.update();
        lectura3(raiz, conBanda ? [
          ['municipios', mil3(E.n.length)],
          ['media de los estudiantes', n5(E.centro, 1)],
          ['por encima de la banda', E.fuera_n.arriba],
          ['por debajo', E.fuera_n.abajo],
          ['dentro', E.fuera_n.dentro],
          ['fuera de la banda', n5(E.fuera_pct, 1) + ' %'],
          ['fuera, por quintos de tamaño', E.fuera_pct_por_quintil.map(x => n5(x, 0) + ' %').join(' · ')]
        ] : [
          ['municipios', mil3(E.n.length)],
          ['media de los estudiantes', n5(E.centro, 1)],
          ['municipio más pequeño', mil3(Math.min(...E.n)) + ' estudiantes'],
          ['municipio más grande', mil3(Math.max(...E.n)) + ' estudiantes']
        ]);
      }};
      botones3(raiz, [{{ etiqueta: 'Puntos y banda', valor: true }}, {{ etiqueta: 'Solo los puntos', valor: false }}],
               v => {{ conBanda = v; pinta(); }});
      pinta();
      return [g];
    }};

    // Módulo 3 · los cinco esquemas sobre SID74
    SIMULADORES['cap3-esquemas'] = function (raiz) {{
      const E = D3.m3.esquemas;
      // Tantas series como clases SALGAN, no como k: Desviación estándar da seis sobre SID74 aunque se
      // pidan cinco, y con cinco series fijas sus 2 condados de la sexta clase no se dibujaban (la
      // barra sumaba 98 de 100). Cada trozo lleva el color que su clase tiene en el mapa de abajo
      // (`geomapaColor`, de la plantilla): la clase k de un esquema de n clases, en (k − 1)/(n − 1).
      const NMAX = Math.max(...E.map(e => e.tam.length));
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {{
        type: 'bar',
        data: {{ labels: E.map(e => e.etiqueta),
                datasets: Array.from({{ length: NMAX }}, (_, k) => ({{
                  label: 'clase ' + (k + 1),
                  data: E.map(e => k < e.tam.length ? e.tam[k] : null),
                  // Con «Desviación estándar» el mapa de abajo usa la paleta divergente, centrada en la media (R2 · V-14): la barra
                  // lleva la misma, con el mismo centro, o «con los colores del mapa de abajo» sería falso.
                  backgroundColor: E.map(e => e.esquema === 'sd'
                    ? geomapaColorClase('divergente', e.cortes, k + 1, D3.m3.sid_resumen.media)
                    : geomapaColor('verde', e.tam.length > 1 ? k / (e.tam.length - 1) : 0.5)),
                  borderColor: '#ffffff', borderWidth: 1
                }})) }},
        // Sin leyenda: el color de «clase 3» no es el mismo en un esquema de cinco clases que en uno de
        // seis, y la leyenda de Chart.js solo sabe pintar uno. El pie dice cómo leer el color.
        // R2 · C3-30: una clase de 1 o 2 condados es una franja de 1 a 3 px y no se ve. La ventana emergente dice
        // cuál es, entre qué cortes y cuántos condados tiene; el lado cerrado es el de classInt, el de la lectura.
        options: {{ responsive: true, maintainAspectRatio: false,
          plugins: {{ legend: {{ display: false }},
                     tooltip: {{ callbacks: {{
                       title: it => it.length ? E[it[0].dataIndex].etiqueta : '',
                       label: it => {{
                         // Los extremos se recortan al dato, como la leyenda del mapa (R2 · V-17): «[−1.11, 6.67)» muertes
                         // negativas y «37.79, 45.58]» por encima del máximo de 44.
                         const e = E[it.dataIndex], k = it.datasetIndex, R = D3.m3.sid_resumen, c = e.cortes.slice();
                         c[0] = Math.max(c[0], R.min); c[c.length - 1] = Math.min(c[c.length - 1], R.max);
                         const f = v => n5(v, Number.isInteger(v) ? 0 : 2);
                         return 'clase ' + (k + 1) + ': [' + f(c[k]) + ', ' + f(c[k + 1]) +
                                (k === e.tam.length - 1 ? ']' : ')') + ' · ' + it.raw + (it.raw === 1 ? ' condado' : ' condados');
                       }} }} }} }},
          scales: {{ x: {{ stacked: true }},
                    y: {{ stacked: true, beginAtZero: true,
                         title: {{ display: true, text: 'condados' }} }} }} }}
      }});
      lectura3(raiz, [
        ['condados', D3.m3.n],
        ['empatados en un corte', D3.m3.n_empatados],
        ['classInt (R) cierra', D3.m3.convenio_r],
        ['mapclassify (Python) cierra', D3.m3.convenio_python]
      ]);
      return [g];
    }};

    // Módulo 7 · hasta dónde llega cada cartograma
    // Dos vistas: las tres correlaciones, y la convergencia del contiguo con sus iteraciones (`m7.barrido_contiguo`).
    SIMULADORES['cap3-carto-sim'] = function (raiz) {{
      const C = D3.m7.cartogramas, B = D3.m7.barrido_contiguo;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      let modo = 'barras', g = null;
      const pct = v => n5(v * 100, 0) + ' %';
      const monta = () => {{
        if (g) g.destroy();
        g = new Chart(ctx, modo === 'barras' ? {{
          type: 'bar',
          data: {{ labels: C.map(c => c.nombre),
                  datasets: [{{ label: 'corr(área, valor)', data: C.map(c => c.corr),
                               backgroundColor: C.map(c => c.corr > 0.999 ? C3.verde : C3.naranja) }}] }},
          options: {{ responsive: true, maintainAspectRatio: false,
            plugins: {{ legend: {{ display: false }} }},
            scales: {{ x: {{ ticks: {{ autoSkip: false }} }},
                      y: {{ beginAtZero: true, max: 1, title: {{ display: true, text: 'correlación entre área y valor' }} }} }} }}
        }} : {{
          type: 'line',
          data: {{ labels: B.map(b => b.itermax),
                  datasets: [
                    {{ label: 'correlación entre área y valor', data: B.map(b => b.corr), yAxisID: 'y',
                      borderColor: C3.verde, backgroundColor: C3.verde, pointRadius: 5, tension: 0 }},
                    {{ label: 'error relativo máximo', data: B.map(b => b.max_error_rel), yAxisID: 'y2',
                      borderColor: C3.naranja, backgroundColor: C3.naranja, pointRadius: 5, tension: 0,
                      borderDash: [6, 4] }}] }},
          options: {{ responsive: true, maintainAspectRatio: false,
            plugins: {{ tooltip: {{ callbacks: {{ label: it => it.dataset.label + ': ' +
              (it.datasetIndex === 1 ? pct(it.raw) : n5(it.raw, 3)) }} }} }},
            scales: {{ x: {{ title: {{ display: true, text: 'iteraciones de cartogram_cont()' }} }},
                      y: {{ min: -0.25, max: 1, title: {{ display: true, text: 'correlación' }} }},
                      y2: {{ position: 'right', beginAtZero: true, grid: {{ drawOnChartArea: false }},
                            title: {{ display: true, text: 'error relativo máximo' }},
                            ticks: {{ callback: v => pct(v) }} }} }} }}
        }});
      }};
      const lee = () => lectura3(raiz, modo === 'barras' ? [
        ['Olson (propio)', n5(C[0].corr, 6)],
        ['Dorling (propio)', n5(C[1].corr, 6)],
        ['Dougenik (paquete)', n5(C[2].corr, 6)],
        ['y su error tras ' + B[B.length - 1].itermax + ' iteraciones',
         pct(B[B.length - 1].max_error_rel)]
      ] : [
        ['con ' + B[0].itermax + ' iteración', n5(B[0].corr, 3) + ' · error ' + pct(B[0].max_error_rel)],
        ['con ' + B[B.length - 2].itermax, n5(B[B.length - 2].corr, 3) + ' · error ' + pct(B[B.length - 2].max_error_rel)],
        ['con ' + B[B.length - 1].itermax, n5(B[B.length - 1].corr, 3) + ' · error ' + pct(B[B.length - 1].max_error_rel)]
      ]);
      botones3(raiz, [{{ etiqueta: 'Las tres correlaciones', valor: 'barras' }},
                      {{ etiqueta: 'Convergencia del contiguo', valor: 'conv' }}],
               m => {{ modo = m; monta(); lee(); }});
      monta(); lee();
      return [{{ destroy: () => g && g.destroy() }}];
    }};

    // Módulo 4 · la matriz de discordancia
    // Dos vistas del mismo dato (`m4.pares`): la matriz de verdad, con el esquema en cada fila y cada
    // columna y el porcentaje en la celda, y las seis parejas en barras horizontales con el nombre completo.
    SIMULADORES['cap3-discordancia'] = function (raiz) {{
      const P = D3.m4.pares, ESQ = D3.m4.esquemas;
      const CORTO = {json.dumps(_ESQ_CORTO_M4, ensure_ascii=False)};
      const pct = (a, b) => {{
        const q = P.find(x => (x.etiqueta_a === a && x.etiqueta_b === b) || (x.etiqueta_a === b && x.etiqueta_b === a));
        return q ? q.pct_cambian : null;
      }};
      const pMin = Math.min(...P.map(x => x.pct_cambian));
      const ctx = raiz.querySelector('canvas').getContext('2d');
      let modo = 'matriz', g = null;
      // El texto de cada celda, del color que más contrasta con su fondo (R2 · V-32): el «46.4 %» iba en blanco sobre un verde
      // medio con un contraste de 3, y el oscuro da más.
      const tinta = col => {{
        const m = col.match(/\d+/g).slice(0, 3).map(Number).map(u => {{ u /= 255; return u <= .03928 ? u / 12.92 : Math.pow((u + .055) / 1.055, 2.4); }});
        const L = .2126 * m[0] + .7152 * m[1] + .0722 * m[2];
        return 1.05 / (L + .05) > (L + .05) / .0672 ? '#ffffff' : '#012820';
      }};
      const matriz = {{
        id: 'matrizDiscordancia',
        afterDraw(ch) {{
          if (modo !== 'matriz') return;
          const c = ch.ctx, N = ESQ.length, W = ch.width, H = ch.height;
          // En un lienzo estrecho (el teléfono) las cabeceras de columna se pisaban y las cifras desbordaban su celda:
          // columna de rótulos más angosta, cabeceras abreviadas y la cifra sin «%» (el pie de la figura ya dice que es un porcentaje).
          const est = W < 430, izq = est ? 66 : 84, arr = 34, lado = Math.min((W - izq - 6) / N, (H - arr - 6) / N);
          const ABREV = {{ 'Iguales': 'Igual.', 'Cuantiles': 'Cuant.', 'Fisher': 'Fisher', 'Desv. est.': 'D. est.' }};
          c.save();
          c.font = (est ? 11 : 12) + 'px Montserrat, sans-serif';
          ESQ.forEach((e, j) => {{
            c.fillStyle = '#012820'; c.textAlign = 'center'; c.textBaseline = 'bottom';
            c.fillText(est ? (ABREV[CORTO[e]] || CORTO[e]) : CORTO[e], izq + (j + .5) * lado, arr - 6);
            c.textAlign = 'right'; c.textBaseline = 'middle';
            c.fillText(CORTO[e], izq - 8, arr + (j + .5) * lado);
          }});
          ESQ.forEach((fa, i) => ESQ.forEach((fb, j) => {{
            const x = izq + j * lado, y = arr + i * lado, v = i === j ? null : pct(fa, fb);
            c.fillStyle = v == null ? '#e9eeeb' : geomapaColor('verde', v / 100);
            c.fillRect(x + 1, y + 1, lado - 2, lado - 2);
            if (v != null && v === pMin) {{
              c.lineWidth = 3; c.strokeStyle = '#FF6600'; c.strokeRect(x + 2.5, y + 2.5, lado - 5, lado - 5);
            }}
            c.fillStyle = v == null ? '#012820' : tinta(geomapaColor('verde', v / 100));
            c.textAlign = 'center'; c.textBaseline = 'middle';
            c.font = (v == null ? '' : '600 ') + (est ? 12 : 13) + 'px Montserrat, sans-serif';
            c.fillText(v == null ? '—' : n5(v, 1) + (est ? '' : ' %'), x + lado / 2, y + lado / 2);
          }}));
          c.restore();
        }}
      }};
      const monta = () => {{
        if (g) g.destroy();
        const orden = P.slice().sort((a, b) => b.pct_cambian - a.pct_cambian);
        g = new Chart(ctx, modo === 'matriz' ? {{
          type: 'bar', data: {{ labels: [], datasets: [] }},
          options: {{ responsive: true, maintainAspectRatio: false, animation: false,
            plugins: {{ legend: {{ display: false }}, tooltip: {{ enabled: false }} }},
            scales: {{ x: {{ display: false }}, y: {{ display: false }} }} }},
          plugins: [matriz]
        }} : {{
          type: 'bar',
          // En un lienzo estrecho (el teléfono) el nombre de la pareja salía cortado por la izquierda y no se sabía qué barra
          // era cuál (R2 · V-08): en dos renglones y con los nombres cortos de la matriz.
          data: {{ labels: orden.map(x => ctx.canvas.parentElement.clientWidth < 430
                                      ? [CORTO[x.etiqueta_a], 'y ' + CORTO[x.etiqueta_b]]
                                      : x.etiqueta_a + ' y ' + x.etiqueta_b),
                  datasets: [{{ label: '% que cambia de clase', data: orden.map(x => x.pct_cambian),
                               backgroundColor: orden.map(x => x.pct_cambian > 50 ? C3.rojo : C3.verde) }}] }},
          options: {{ indexAxis: 'y', responsive: true, maintainAspectRatio: false,
            plugins: {{ legend: {{ display: false }} }},
            scales: {{ x: {{ beginAtZero: true, max: 100, title: {{ display: true, text: '% de municipios que cambian de clase' }} }},
                      y: {{ ticks: {{ autoSkip: false }} }} }} }}
        }});
      }};
      const lee = () => lectura3(raiz, [
        ['la pareja más discordante', D3.m4.par_mas_discordante.etiqueta_a + ' y ' + D3.m4.par_mas_discordante.etiqueta_b +
          ' (' + n5(D3.m4.pct_max, 1) + ' %)'],
        ['la más concordante', D3.m4.par_mas_concordante.etiqueta_a + ' y ' + D3.m4.par_mas_concordante.etiqueta_b +
          ' (' + n5(D3.m4.pct_min, 1) + ' %)'],
        ['misma clase en los ' + D3.m4.n_esquemas + ' esquemas', mil3(D3.m4.n_estables) + ' de ' + mil3(D3.m4.n)],
        ['en la clase más alta', D3.m4.n_en_clase_alta.join(' / ')]
      ]);
      botones3(raiz, [{{ etiqueta: 'Matriz', valor: 'matriz' }}, {{ etiqueta: 'Barras ordenadas', valor: 'barras' }}],
               m => {{ modo = m; monta(); }});
      monta(); lee();
      return [{{ destroy: () => g && g.destroy() }}];
    }};

    // Módulo 5 · las paletas bajo daltonismo, y en gris
    // Todo lo que la lectura dice viene de `m5.vistas`, resumido en R: quién
    // cae más y cuál es la secuencial más baja no se decide aquí.
    SIMULADORES['cap3-paletas'] = function (raiz) {{
      const P = D3.m5.paletas, V = D3.m5.vistas;
      // Las paletas, DIBUJADAS (C3-12): una tira con los colores de cada una, con visión normal y en la vista
      // elegida, y la pareja de clases más parecidas marcada con un anillo. Los hex salen de R.
      const FAM = {{ secuencial: 'secuencial', divergente: 'divergente', cualitativo: 'cualitativa' }};
      const tiras = document.createElement('div');
      tiras.className = 'tiras-paletas';
      tiras.setAttribute('role', 'group');
      tiras.setAttribute('aria-label', 'Los colores de cada paleta, con visión normal y en la vista elegida');
      tiras.style.cssText = 'display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:.55rem 1.25rem; margin:.25rem 0 1rem;';
      raiz.querySelector('.grafico-wrapper').insertAdjacentElement('beforebegin', tiras);
      const tira = (cols, par) => '<span style="display:flex; flex:1; min-width:0;">' + cols.map((c, i) =>
        '<span style="flex:1; height:1.5rem; background:' + c + '; ' +
        (par && (par.includes(i + 1)) ? 'box-shadow:inset 0 0 0 2px #012820, inset 0 0 0 3.5px #fff;' : '') +
        '"></span>').join('') + '</span>';
      const pintaTiras = (v) => {{
        tiras.innerHTML = P.map(p => {{
          const m = v.vista === 'gris' ? p.gris : p.simulaciones.find(x => x.tipo === v.vista);
          return '<div><div style="font-size:.8rem; margin-bottom:.15rem;"><strong>' + p.id + '</strong> · ' +
            FAM[p.tipo] + '</div><div style="display:flex; gap:.4rem;">' + tira(p.colores, p.par_normal) +
            tira(m.colores, m.par) + '</div></div>';
        }}).join('') +
          '<p style="grid-column:1/-1; font-size:.8rem; margin:0;">En cada paleta, a la izquierda con visión normal y a la derecha ' +
          (v.vista === 'gris' ? 'en gris' : 'con ' + NOMBRE[v.vista]) + '; el anillo marca las dos clases más parecidas.</p>';
      }};
      const NOMBRE = {{ deuteranopia: 'deuteranopía', protanopia: 'protanopía',
                       tritanopia: 'tritanopía', gris: 'en gris' }};
      const medida = (p, v) => v.vista === 'gris' ? p.gris
        : p.simulaciones.find(s => s.tipo === v.vista);
      let iv = 0;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      // C3-26: la tesis del módulo es por familia («solo las secuenciales sobreviven»), y las siete barras iban mezcladas.
      // Las paletas ya llegan ordenadas por familia; un separador y su rótulo, sobre el grupo, lo dejan a la vista.
      const familias = {{
        id: 'familiasPaletas',
        afterDraw(ch) {{
          const c = ch.ctx, xs = ch.scales.x, area = ch.chartArea;
          if (!xs || !ch.data.datasets.length) return;   // el primer dibujo es con los datos vacíos
          const med = (xs.getPixelForValue(1) - xs.getPixelForValue(0)) / 2;
          const grupos = [];
          P.forEach((p, i) => {{
            const u = grupos[grupos.length - 1];
            if (u && u.tipo === p.tipo) u.hasta = i; else grupos.push({{ tipo: p.tipo, desde: i, hasta: i }});
          }});
          const est = ch.width < 480;   // en el teléfono, cada grupo mide ~50 px: abreviado (las tiras de arriba lo dicen entero)
          const CORTA = {{ cualitativo: 'cualit.', divergente: 'diverg.', secuencial: 'secuen.' }};
          c.save();
          c.font = (est ? 10 : 11) + 'px Montserrat, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'top';
          grupos.forEach((gr, k) => {{
            const a = xs.getPixelForValue(gr.desde) - med, b = xs.getPixelForValue(gr.hasta) + med;
            if (k > 0) {{
              c.strokeStyle = '#9ca3af'; c.setLineDash([3, 3]);
              c.beginPath(); c.moveTo(a, area.top); c.lineTo(a, area.bottom); c.stroke();
            }}
            c.fillStyle = '#4b5563'; c.fillText(est ? CORTA[gr.tipo] : FAM[gr.tipo], (a + b) / 2, area.top + 2);
          }});
          c.restore();
        }}
      }};
      const g = new Chart(ctx, {{
        type: 'bar',
        data: {{ labels: P.map(p => p.id), datasets: [] }},
        options: {{ responsive: true, maintainAspectRatio: false,
          scales: {{ y: {{ beginAtZero: true, grace: '14%',
                          title: {{ display: true, text: 'ΔE entre las dos clases más parecidas' }} }} }} }},
        plugins: [familias]
      }});
      const pinta = () => {{
        const v = V[iv];
        g.data.datasets = [
          {{ label: 'visión normal', data: P.map(p => p.dpar_normal), backgroundColor: C3.verde }},
          {{ label: NOMBRE[v.vista], data: P.map(p => medida(p, v).dpar),
            backgroundColor: C3.naranja }}
        ];
        g.update();
        pintaTiras(v);
        lectura3(raiz, [
          ['vista', NOMBRE[v.vista]],
          ['la que más cae', v.peor + ' (' + n5(v.peor_caida_pct, 2) + ' %)'],
          ['su familia', FAM[v.peor_tipo]],
          ['la secuencial más baja', v.secuencial_min + ' (' + n5(v.secuencial_min_dpar, 2) + ')'],
          ['rojo/verde a igual L*, deuteranopía', n5(D3.m5.rojo_verde.caida_pct, 2) + ' % menos']
        ]);
      }};
      botones3(raiz, V.map((v, i) => ({{ etiqueta: NOMBRE[v.vista], valor: i }})),
               i => {{ iv = i; pinta(); }});
      pinta();
      return [g];
    }};

    // Módulo 8 · la curva de escala
    // Las dos curvas y sus bandas vienen de R: el navegador no suma ni resta, solo elige cuál pinta. El eje
    // horizontal es logarítmico y las marcas son las nueve escalas que existen: es la escala en que se
    // hicieron las cuentas, y la de 33 (los departamentos) se ve donde está. Dos bandas, que miden cosas
    // distintas: la estrecha, el error del sorteo, y la ancha, la dispersión REAL entre particiones.
    SIMULADORES['cap3-escala'] = function (raiz) {{
      const M = D3.m8;
      const mil = mil3;
      const ESC = M.escalas;
      let larga = true;
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const xy = (c, k) => c.map(x => ({{ x: x.zonas, y: x[k] }}));
      const g = new Chart(ctx, {{
        type: 'line',
        data: {{ datasets: [] }},
        options: {{ responsive: true, maintainAspectRatio: false, animation: false,
          plugins: {{ legend: {{ labels: {{ filter: it => it.text !== '' }} }},
                     tooltip: {{ filter: it => it.dataset.label !== '',
                                callbacks: {{ title: its => its.length ? its[0].raw.x + ' zonas' : '' }} }} }},
          scales: {{ y: {{ max: 1, title: {{ display: true, text: 'correlación' }} }},   // una correlación no pasa de 1: la banda de ±2 desviaciones se corta ahí
                    x: {{ type: 'logarithmic', min: ESC[0] * 0.8, max: ESC[ESC.length - 1] * 1.25,
                         // Una marca por escala; en un lienzo estrecho (el teléfono) 20 y 33, y 33 y 50, se pisaban y se
                         // pierde justo el 33, que es el número de departamentos: solo las que caben, con el 33 siempre.
                         afterBuildTicks: ax => {{
                           const pocas = ax.chart.width < 480;
                           ax.ticks = ESC.filter(v => !pocas || [5, 10, 33, 100, 700].includes(v) || v === M.n_departamentos).map(v => ({{ value: v }}));
                         }},
                         ticks: {{ autoSkip: false, maxRotation: 0, callback: v => v }},
                         title: {{ display: true, text: 'número de zonas (escala logarítmica; 33 = los departamentos)' }} }} }} }}
      }});
      const pinta = () => {{
        const c = larga ? M.curva : M.curva_30;
        const nr = larga ? M.n_rep : M.n_rep_30;
        const f = larga ? M.forma : M.forma_30;
        const dep = M.n_departamentos;
        g.data.datasets = [
          {{ label: '', data: xy(c, 'lo_sd'), borderColor: 'transparent', pointRadius: 0, fill: false, tension: 0 }},
          {{ label: 'media ± 2 desviaciones: lo que varía de una partición a otra', data: xy(c, 'hi_sd'),
            borderColor: 'transparent', backgroundColor: 'rgba(255,102,0,.13)', pointRadius: 0, fill: '-1', tension: 0 }},
          {{ label: '', data: xy(c, 'lo'), borderColor: 'transparent', pointRadius: 0, fill: false, tension: 0 }},
          {{ label: 'media ± 2 errores: lo que falla por sortear ' + mil(nr), data: xy(c, 'hi'),
            borderColor: 'transparent', backgroundColor: 'rgba(26,115,88,.35)', pointRadius: 0, fill: '-1', tension: 0 }},
          {{ label: 'r medio, ' + mil(nr) + ' particiones', data: xy(c, 'media'),
            borderColor: C3.verde, backgroundColor: C3.verde, tension: 0,
            pointRadius: ctx2 => ctx2.raw && ctx2.raw.x === dep ? 7 : 4 }},
          {{ label: 'r con los ' + dep + ' departamentos reales',
            data: c.map(x => ({{ x: x.zonas, y: M.cartografica.r_departamento }})),
            borderColor: C3.naranja, borderDash: [6, 4], pointRadius: 0 }},
          {{ label: 'r a nivel de estudiante', data: c.map(x => ({{ x: x.zonas, y: M.r_individuo }})),
            borderColor: C3.gris, borderDash: [2, 3], pointRadius: 0 }}
        ];
        g.update();
        const c33 = c.find(x => x.zonas === dep), c5 = c[0];
        lectura3(raiz, [
          ['particiones por escala', mil(nr)],
          ['la cima', f.cima_zonas + ' zonas (' + n5(f.cima_media) + ')'],
          larga ? ['el paso más justo de la subida', n5(f.z_subida_min, 2) + ' errores']
                : ['el bache en ' + f.bache_zonas + ' zonas', n5(f.z_bache_max, 2) + ' errores, como mucho'],
          ['desviación entre particiones, con ' + c5.zonas + ' zonas', n5(c5.sd, 3)],
          ['con ' + dep + ' zonas', n5(c33.sd, 3)],
          // La banda ancha no encierra la nube: resume casi toda (R2 · V-10). R cuenta qué parte de las particiones cae dentro.
          ['particiones dentro de la banda ancha, con ' + c5.zonas + ' zonas', n5(c5.pct_en_banda, 1) + ' %'],
          ['individuo', n5(M.r_individuo)],
          [dep + ' departamentos reales', n5(M.cartografica.r_departamento)]
        ]);
      }};
      botones3(raiz, [{{ etiqueta: mil(M.n_rep) + ' particiones', valor: true }},
                      {{ etiqueta: mil(M.n_rep_30) + ' particiones', valor: false }}],
               v => {{ larga = v; pinta(); }});
      pinta();
      return [g];
    }};

    // La descomposición de la correlación entre unidades (módulos 8 y 9): qué parte de la varianza de la
    // educación (a), de la del puntaje (b) y de su covarianza (c) queda ENTRE unidades, y el factor
    // c/√(ab) que mueve la correlación. Cada cifra viene de R tal cual; el navegador solo las dibuja.
    function descomp3(raiz) {{
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {{
        type: 'bar',
        data: {{ labels: ['Educación (a)', 'Puntaje (b)', 'Covarianza (c)'],
                datasets: [{{ label: '% que queda entre unidades', data: [], backgroundColor: [C3.verde, C3.verde, C3.naranja] }}] }},
        options: {{ indexAxis: 'y', responsive: true, maintainAspectRatio: false, animation: false,
          plugins: {{ legend: {{ display: false }} }},
          scales: {{ x: {{ title: {{ display: true, text: '% de la cantidad que queda entre unidades' }} }} }} }}
      }});
      const pinta = c => {{
        g.data.datasets[0].data = [c.edu, c.puntaje, c.cov];
        g.update();
        lectura3(raiz, [
          ['unidades', c.etiqueta],
          ['a, b y c', n5(c.edu, 1) + ' %, ' + n5(c.puntaje, 1) + ' %, ' + n5(c.cov, 1) + ' %'],
          ['c/√(ab)', n5(c.factor, 3)],
          [c.baseEtq, n5(c.rBase, 3)],
          ['r entre las medias de las unidades', n5(c.r, 3)]
        ].concat(c.cov < 0 ? [['la covarianza es negativa',
                              'entre estas unidades las dos variables se mueven, de media, en sentido contrario al de los estudiantes']] : []));
      }};
      return {{ g, pinta }};
    }}

    // Módulo 8 · la descomposición, para municipios, departamentos y grupos al azar
    SIMULADORES['cap3-descomposicion'] = function (raiz) {{
      const Me = D3.m8.mecanismo, N = D3.m8.n_municipios, ND = D3.m8.n_departamentos;
      const casos = [
        {{ etiqueta: 'los ' + mil3(N) + ' municipios', ...Me.municipios, r: Me.municipios.r_entre }},
        {{ etiqueta: 'los ' + ND + ' departamentos', ...Me.departamentos, r: Me.departamentos.r_entre }},
        {{ etiqueta: mil3(Me.azar.n_grupos) + ' grupos al azar', ...Me.azar, r: Me.azar.r_entre }}
      ].map(c => ({{ ...c, rBase: D3.m8.r_individuo, baseEtq: 'r entre estudiantes' }}));
      const {{ g, pinta }} = descomp3(raiz);
      botones3(raiz, [{{ etiqueta: 'Municipios', valor: 0 }}, {{ etiqueta: 'Departamentos', valor: 1 }},
                      {{ etiqueta: 'Estudiantes al azar', valor: 2 }}], i => pinta(casos[i]), 0);
      pinta(casos[0]);
      return [g];
    }};

    // Módulo 9 · la misma descomposición para las zonas: reales, contiguas y arbitrarias, contando cada
    // zona por sus estudiantes o por sus municipios (dos cuentas que no se comparan entre sí).
    SIMULADORES['cap3-descomposicion-zonas'] = function (raiz) {{
      const P = D3.m9.partes_entre_zonas;
      const FAM = [['real', 'los ' + D3.m9.n_zonas + ' departamentos reales'], ['contiguas', 'media de las contiguas'],
                   ['arbitrarias', 'media de las arbitrarias']];
      let fam = 0, pes = 'por_estudiantes';
      // La base de comparación es la correlación entre municipios CON LA MISMA CUENTA: ponderados por sus
      // estudiantes (`m8.ponderada`) o uno por municipio (`m8.r_municipio`). El factor la multiplica.
      const dato = () => {{
        const d = P[FAM[fam][0]][pes];
        return {{ ...d, r: d.r_identidad, etiqueta: FAM[fam][1],
                 rBase: pes === 'por_estudiantes' ? D3.m9.piezas.r_ponderada : D3.m9.piezas.r_sin_ponderar,
                 baseEtq: 'r entre los ' + mil3(D3.m9.piezas.n_municipios) + ' municipios con estudiantes y mapa, ' +
                          (pes === 'por_estudiantes' ? 'cada uno por sus estudiantes' : 'cada municipio cuenta igual') }};
      }};
      const {{ g, pinta }} = descomp3(raiz);
      const todo = () => pinta(dato());
      botones3(raiz, FAM.map((f, i) => ({{ etiqueta: (i === 0 ? 'Departamentos reales' : f[1].replace('media de las ', 'Las ')), valor: i }})),
               i => {{ fam = i; todo(); }}, 0);
      botones3(raiz, [{{ etiqueta: 'Cada zona por sus estudiantes', valor: 'por_estudiantes' }},
                      {{ etiqueta: 'Cada zona por sus municipios', valor: 'por_municipios' }}],
               v => {{ pes = v; todo(); }}, 0, true);
      todo();
      return [g];
    }};

    // Módulo 9 · las mil zonificaciones
    // Las dos familias sobre LA MISMA rejilla de clases (`m9.hist_comun`), una encima de la otra, y el
    // trazado real marcado en el mismo eje. Los botones eligen la cuenta: con medias de zona ponderadas por
    // estudiantes, o sin ponderar (cada zona una vez).
    SIMULADORES['cap3-zonificacion'] = function (raiz) {{
      const H = D3.m9.hist_comun, SP = D3.m9.sin_ponderar;
      let pond = true;
      const marcaReal = {{
        id: 'marcaReal',
        afterDatasetsDraw(ch) {{
          const r = pond ? D3.m9.r_real : SP.real;
          const x = ch.scales.x.getPixelForValue(r);
          const a = ch.chartArea, cx = ch.ctx, izq = x > (a.left + a.right) / 2;
          cx.save();
          cx.strokeStyle = C3.naranja; cx.lineWidth = 2; cx.setLineDash([6, 4]);
          cx.beginPath(); cx.moveTo(x, a.top); cx.lineTo(x, a.bottom); cx.stroke();
          cx.fillStyle = '#8a3d00'; cx.font = '600 12px ' + Chart.defaults.font.family;
          cx.textAlign = izq ? 'right' : 'left';
          cx.fillText('trazado real, r = ' + n5(r, 2), x + (izq ? -6 : 6), a.top + 14);
          cx.restore();
        }}
      }};
      const cen = H.cortes.slice(0, -1).map((c, i) => (c + H.cortes[i + 1]) / 2);
      const serie = v => v.map((y, i) => ({{ x: cen[i], y }}));
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {{
        type: 'bar',
        data: {{ datasets: [
          {{ label: 'zonas contiguas', data: [], backgroundColor: 'rgba(26,115,88,.7)', grouped: false, order: 2 }},
          {{ label: 'zonas arbitrarias', data: [], backgroundColor: 'rgba(0,114,178,.5)', grouped: false, order: 1 }}
        ] }},
        options: {{ responsive: true, maintainAspectRatio: false, animation: false,
          // La rejilla vertical sobre las marcas, no entre ellas, y el eje hasta el borde de la última clase (R2 · V-24): con
          // `offset: true` las líneas caían a medio paso de los rótulos y el último, 0.9, quedaba fuera de las barras.
          scales: {{ y: {{ beginAtZero: true, title: {{ display: true, text: 'particiones' }} }},
                    x: {{ type: 'linear', offset: false, grid: {{ offset: false }},
                         min: H.cortes[0], max: H.cortes[H.cortes.length - 1],
                         title: {{ display: true, text: 'correlación de la partición' }} }} }} }},
        plugins: [marcaReal]
      }});
      const pinta = () => {{
        g.data.datasets[0].data = serie(pond ? H.contiguas : H.contiguas_sin_ponderar);
        g.data.datasets[1].data = serie(pond ? H.arbitrarias : H.arbitrarias_sin_ponderar);
        g.update();
        const c = D3.m9.contiguas, a = D3.m9.arbitrarias;
        lectura3(raiz, pond ? [
          ['cuenta', 'medias de zona ponderadas por estudiantes'],
          ['trazado real', n5(D3.m9.r_real)],
          ['media de las contiguas', n5(c.media)],
          ['media de las arbitrarias', n5(a.media)],
          ['percentil del real entre las contiguas', n5(c.percentil_real, 2)],
          ['y entre las arbitrarias', n5(a.percentil_real, 2)]
        ] : [
          ['cuenta', 'sin ponderar: cada zona una vez'],
          ['trazado real', n5(SP.real)],
          ['media de las contiguas', n5(SP.contiguas_media)],
          ['media de las arbitrarias', n5(SP.arbitrarias_media)],
          ['el real, sobre la media de las contiguas', n5(SP.real_desviaciones, 1) + ' desviaciones']
        ]);
      }};
      botones3(raiz, [{{ etiqueta: 'Ponderada por estudiantes', valor: true }},
                      {{ etiqueta: 'Sin ponderar', valor: false }}],
               v => {{ pond = v; pinta(); }});
      pinta();
      return [g];
    }};

    // Módulo 9 · el gerrymandering: un tablero, no un gráfico
    //
    // Era un gráfico de barras apiladas (casillas de A y de B por distrito): decía CUÁNTAS, pero no DÓNDE, y
    // el efecto del trazado es justamente dónde caen las casillas. Ahora es la rejilla misma, con la letra
    // del partido además del color (el capítulo enseña daltonismo en el módulo 5), un borde grueso entre
    // distritos y la cuenta de cada distrito al lado. Todo lo que muestra sale del JSON: el navegador no
    // cuenta votos (una cifra que calcula el navegador no la ve ningún auditor de prosa).
    SIMULADORES['cap3-gerry'] = function (raiz) {{
      const G = D3.m9.gerrymandering, L = G.lado, POR = G.casillas_por_distrito;
      // es-ES no agrupa los números de cuatro cifras (4006) y la prosa escribe «4 006»: mismo separador que la prosa.
      const mil = x => String(x).replace(/\B(?=(\d{{3}})+(?!\d))/g, '\u202f');
      const cuerpo = raiz.querySelector('.gerry-tablero tbody');
      const resumen = raiz.querySelector('.gerry-distritos tbody');
      const celdas = [];
      for (let f = 0; f < L; f++) {{
        const tr = document.createElement('tr');
        for (let c = 0; c < L; c++) {{
          const voto = G.rejilla[f * L + c] ? 'A' : 'B';
          const td = document.createElement('td');
          td.className = 'gerry-' + voto.toLowerCase();
          td.innerHTML = '<span class="gerry-letra">' + voto + '</span>' +
            '<span class="gerry-num" aria-hidden="true"></span><span class="sr-only"></span>';
          tr.appendChild(td);
          celdas.push(td);
        }}
        cuerpo.appendChild(tr);
      }}
      const pinta = i => {{
        const ej = G.ejemplos[i], z = ej.particion;
        celdas.forEach((td, k) => {{
          const f = Math.floor(k / L), c = k % L, d = z[k];
          const otro = (ff, cc) => ff < 0 || cc < 0 || ff >= L || cc >= L || z[ff * L + cc] !== d;
          td.style.setProperty('--t', otro(f - 1, c) ? '2px' : '0px');
          td.style.setProperty('--r', otro(f, c + 1) ? '2px' : '0px');
          td.style.setProperty('--b', otro(f + 1, c) ? '2px' : '0px');
          td.style.setProperty('--l', otro(f, c - 1) ? '2px' : '0px');
          td.querySelector('.gerry-num').textContent = d;
          td.querySelector('.sr-only').textContent = ', distrito ' + d;
        }});
        resumen.innerHTML = ej.votos_A.map((a, j) => {{
          const gana = a > POR - a ? 'A' : 'B';
          return '<tr><th scope="row">' + (j + 1) + '</th><td>' + a + '</td><td>' + (POR - a) + '</td>' +
            '<td class="gerry-gana-' + gana.toLowerCase() + '">' + gana + '</td></tr>';
        }}).join('');
        const dist = G.distribucion.find(d => d.escanos === ej.escanos_A);
        lectura3(raiz, [
          ['votos de A', n5(G.pct_A, 2) + ' %'],
          ['escaños proporcionales', n5(G.escanos_proporcionales, 2)],
          ['escaños de A con este trazado', ej.escanos_A + ' de ' + G.n_distritos],
          ['trazados con este resultado', mil(dist.n) + ' de ' + mil(G.n_trazados) + ' (' + n5(dist.pct, 2) + ' %)']
        ]);
      }};
      botones3(raiz, G.ejemplos.map((e, i) => ({{
        etiqueta: e.escanos_A + ' escaños para A', valor: i }})),
               i => {{ pinta(i); }});
      pinta(0);
      return [];
    }};

    // Módulo 10 · la falacia ecológica
    SIMULADORES['cap3-falacia'] = function (raiz) {{
      // LAS TRES ESCALAS, SOBRE LOS MISMOS EJES (2026-10-27). Hasta entonces solo se dibujaba la curva
      // individual, y el título y el pie prometían la nube agregada. Los botones eligen la escala y la
      // regla no cambia —nivel educativo de la madre y puntaje global, con el eje vertical fijo—, así
      // que lo que se ve cambiar es la nube. En las vistas agregadas la curva individual queda de fondo,
      // en gris: es la referencia contra la que se lee la otra.
      const M10 = D3.m10, nu = M10.nube_individual, NIV = M10.niveles_edu;
      // Los puntos se dibujan de MENOR a MAYOR número de estudiantes, para que los pequeños no queden bajo los
      // grandes; y el radio es proporcional al ancho del lienzo (a 375 px la nube municipal se empastaba).
      const pts = c => c.x.map((x, i) => ({{ x, y: c.p[i], n: c.n[i] }})).sort((a, b) => a.n - b.n);
      const radio = (c, rmin, rmax) => {{
        const mx = Math.max(...c.n);
        return ctx => {{
          const k = Math.max(.45, Math.min(1, ctx.chart.width / 640));
          return k * ((ctx.raw && ctx.raw.n) ? rmin + (rmax - rmin) * Math.sqrt(ctx.raw.n / mx) : rmin);
        }};
      }};
      const techo = nu.map(f => ({{ x: f.nivel, y: f.media + f.sd }}));
      const suelo = nu.map(f => ({{ x: f.nivel, y: f.media - f.sd }}));
      const todos = techo.concat(suelo).map(q => q.y).concat(M10.nube_municipal.p, M10.nube_departamental.p);
      const ctx = raiz.querySelector('canvas').getContext('2d');
      const g = new Chart(ctx, {{
        type: 'scatter',
        data: {{ datasets: [
          {{ label: '', data: techo, showLine: true, pointRadius: 0, borderWidth: 0,
             backgroundColor: 'rgba(26,115,88,.14)', fill: '+1' }},
          {{ label: '', data: suelo, showLine: true, pointRadius: 0, borderWidth: 0 }},
          {{ label: 'estudiantes: media de cada nivel', data: nu.map(f => ({{ x: f.nivel, y: f.media }})),
             showLine: true, borderColor: C3.verde, backgroundColor: C3.verde, pointRadius: 3, tension: .2 }},
          {{ label: 'municipios (tamaño: estudiantes)', data: pts(M10.nube_municipal),
             backgroundColor: 'rgba(0,114,178,.35)', borderColor: 'rgba(0,114,178,.7)', borderWidth: 1,
             pointRadius: radio(M10.nube_municipal, 1.5, 9) }},
          {{ label: 'departamentos (tamaño: estudiantes)', data: pts(M10.nube_departamental),
             backgroundColor: 'rgba(255,102,0,.55)', borderColor: '#8a3d00', borderWidth: 1,
             pointRadius: radio(M10.nube_departamental, 3, 14) }}
        ] }},
        options: {{ responsive: true, maintainAspectRatio: false, animation: false,
          plugins: {{ legend: {{ onClick: () => {{}},
                                labels: {{ filter: it => it.text !== '' && !it.hidden }} }} }},
          scales: {{
            x: {{ type: 'linear', min: nu[0].nivel, max: nu[nu.length - 1].nivel, ticks: {{ stepSize: 1 }},
                 title: {{ display: true, text: 'nivel educativo de la madre (' + nu[0].nivel + ' = ' +
                   NIV[nu[0].nivel] + ', ' + nu[nu.length - 1].nivel + ' = ' + NIV[nu[nu.length - 1].nivel] + ')' }} }},
            // Los extremos del eje en múltiplos de 50, con una marca cada 50: con 160 y 370 las dos últimas marcas se pisaban.
            y: {{ min: Math.floor(Math.min(...todos) / 50) * 50, max: Math.ceil(Math.max(...todos) / 50) * 50, ticks: {{ stepSize: 50 }},
                 title: {{ display: true, text: 'puntaje global medio' }} }} }} }}
      }});
      const VISTAS = [
        {{ etiqueta: 'Estudiantes', ver: [0, 1, 2], puntos: miles3(D3.m8.n_estudiantes) + ' estudiantes, en ' + nu.length + ' medias' }},
        {{ etiqueta: 'Municipios', ver: [2, 3], puntos: mil3(M10.nube_municipal.x.length) + ' municipios' }},
        {{ etiqueta: 'Departamentos', ver: [2, 4], puntos: M10.nube_departamental.x.length + ' departamentos' }}
      ];
      const pinta = i => {{
        const v = VISTAS[i], ind = g.data.datasets[2];
        g.data.datasets.forEach((d, k) => {{ d.hidden = !v.ver.includes(k); }});
        ind.borderColor = ind.backgroundColor = i === 0 ? C3.verde : C3.gris;
        ind.borderDash = i === 0 ? [] : [5, 4];
        ind.pointRadius = i === 0 ? 3 : 0;
        g.update();
        lectura3(raiz, [
          ['escala', v.etiqueta.toLowerCase()],
          ['puntos', v.puntos],
          ['r entre estudiantes', n5(M10.r_individuo)],
          ['r entre municipios', n5(M10.r_municipio)],
          ['r entre municipios, ponderada', n5(M10.r_municipio_ponderado)],
          ['r entre departamentos', n5(M10.r_departamento)]
        ]);
      }};
      botones3(raiz, VISTAS.map((v, i) => ({{ etiqueta: v.etiqueta, valor: i }})), pinta, 0);
      pinta(0);
      return [g];
    }};
"""


QUIZ_JS = r"""
    // ----------------------------------------------------------------
    // Las tres autoevaluaciones. Ninguna cifra está escrita: todas salen de
    // DATOS_CAP3 (R5 · T5.1 del capítulo 3). Los tipos que el motor conoce
    // son opcion, multiple, numerica y grafico. Las guardas de
    // `guardas_del_quiz()` leen esto ya barajado y pintado.
    // ----------------------------------------------------------------

    // El gráfico de la pregunta del módulo 4: los municipios de cada clase en
    // tres mapas de la misma deserción, con k = 5, sin decir qué esquema es cada uno.
    const MAPAS_GRAFICO3 = ['fisher', 'quantile', 'equal'];
    function tamMapa3(e) {
      return DATOS_CAP3.m1.rejilla.find(r => r.esquema === e && r.k === DATOS_CAP3.m4.k).tam;
    }
    function graficoTresMapas3(canvas) {
      const colores = ['#012820', '#FF6600', '#7a9e93'];
      return new Chart(canvas, {
        type: 'bar',
        data: { labels: tamMapa3('equal').map((_, i) => 'clase ' + (i + 1)),
          datasets: MAPAS_GRAFICO3.map((e, i) => ({ label: 'Mapa ' + 'ABC'[i], data: tamMapa3(e),
            backgroundColor: colores[i] })) },
        options: { responsive: true, maintainAspectRatio: false, animation: false,
          scales: { y: { beginAtZero: true, title: { display: true, text: 'municipios' } },
                    x: { title: { display: true, text: 'clase, de la más baja a la más alta' } } } }
      });
    }
    function descripcionTresMapas3() {
      return 'Gráfico de barras agrupadas: los municipios que caen en cada clase, de la más baja a la más alta, '
        + 'en tres mapas de la deserción. '
        + MAPAS_GRAFICO3.map((e, i) => 'Mapa ' + 'ABC'[i] + ': ' + tamMapa3(e).map(miles3).join(', ')).join('. ') + '.';
    }

    // ----------------------------------------------------------------
    // Trampas de los módulos 1 a 5, al final del módulo 5.
    // ----------------------------------------------------------------
    AUTOEVALUACIONES['cap3-trampas'] = [
      {
        tipo: 'opcion', modulo: 1,
        pregunta: 'Un compañero pinta la deserción con Head/tails de classInt pidiendo tres valores distintos de k, '
          + 'obtiene siempre el mismo mapa y concluye que ha comprobado que el mapa aguanta otro número de clases. '
          + '¿Qué le contestas?',
        pista: 'Pregúntate qué hace ese esquema con el número que se le pide.',
        opciones: [
          { texto: 'Que no lo ha comprobado: con este esquema, pedir otra k no cambia las clases.', correcta: true,
            retro: 'Eso es. Con classInt, Head/tails da con este dato ' + DATOS_CAP3.m1.rejilla[30].n_clases
              + ' clases se pida la k que se pida, y la función no avisa: nunca llegó a probarse otro número de clases.' },
          { texto: 'Que sí lo ha comprobado: pidió tres valores de k y el mapa no se movió.',
            retro: 'Pidió otros valores, pero el número de clases del mapa fue siempre el mismo. Módulo 1.' },
          { texto: 'Que casi: le falta pedir bastantes más valores de k para darlo por probado.',
            retro: 'Por muchos que pida, con este esquema el número pedido no entra en la cuenta. Módulo 1.' },
          { texto: 'Que no: con una variable más simétrica ese mapa sí cambiaría al pedir otra k.',
            retro: 'La forma de la variable cambia cuántas clases salen, no que k se ignore. Módulo 1.' }
        ],
        retroAcierto: 'Para saber qué pasa con otro número de clases hace falta un esquema que lo entregue.',
        retroFallo: 'En Head/tails el número de clases y los cortes los determina el dato, no la k que se pide. Módulo 1.'
      },
      {
        tipo: 'opcion', modulo: 3,
        pregunta: 'Clasificas por cuantiles, con classInt (R) y con mapclassify (Python), la tasa de muertes '
          + 'súbitas por mil nacimientos de los condados de Carolina del Norte. Ningún condado vale exactamente '
          + 'un corte. ¿Qué esperas?',
        pista: 'Piensa en qué situación hace falta decidir a qué lado del corte cae un valor.',
        opciones: [
          { texto: 'La misma partición: el lado cerrado solo decide cuando algo cae en un corte.', correcta: true,
            retro: 'Sí. Con la tasa el capítulo mide ' + DATOS_CAP3.m3.tasa.n_empatados + ' condados empatados en los '
              + 'cortes y los dos programas dan la misma partición; la discrepancia del conteo venía de los empates.' },
          { texto: 'Particiones distintas: los dos paquetes cierran el intervalo por lados opuestos.',
            retro: 'El convenio es distinto, pero sin ningún valor sobre un corte no tiene a quién mover. Módulo 3.' },
          { texto: 'Particiones distintas: cada paquete calcula los cuantiles con su propio algoritmo.',
            retro: 'En este dato los dos parten los valores igual; lo que separaba al conteo eran los empates. Módulo 3.' },
          { texto: 'La misma partición, pero solo si en classInt se pide cerrar por la derecha.',
            retro: 'Con empates haría falta; sin ellos, cerrar por la izquierda o por la derecha reparte igual. Módulo 3.' }
        ],
        retroAcierto: 'Normalizar no solo quita el mapa de la población: aquí además quita los empates.',
        retroFallo: 'La discrepancia de los cuantiles es solo el lado del intervalo, y ese lado solo importa con empates. Módulo 3.'
      },
      {
        tipo: 'opcion', modulo: 4,
        pregunta: 'Un municipio queda en la clase más alta de un mapa de la deserción por cuantiles, '
          + 'con cinco clases. Un periódico lo llama «uno de los peores del país, se corte como se corte». ¿Qué le objetas?',
        pista: 'Mira cuántos municipios entran en la clase más alta según el esquema.',
        opciones: [
          { texto: 'Que con otro esquema puede bajar: el tamaño de la clase alta cambia mucho.', correcta: true,
            retro: 'Sí: la clase alta tiene ' + DATOS_CAP3.m4.n_en_clase_alta[0] + ' municipios con intervalos iguales, '
              + DATOS_CAP3.m4.n_en_clase_alta[1] + ' con cuantiles, ' + DATOS_CAP3.m4.n_en_clase_alta[2]
              + ' con Fisher-Jenks y ' + DATOS_CAP3.m4.n_en_clase_alta[3] + ' con desviación estándar; en la clase más '
              + 'alta los cuatro coinciden solo en ' + DATOS_CAP3.m4.estables_por_clase[4] + '.' },
          { texto: 'Nada: la clase alta de cuantiles es alta también en los otros esquemas.',
            retro: 'Los cortes cambian con la regla: quien entra en el quinto superior puede quedar más abajo. Módulo 4.' },
          { texto: 'Que debería estar en la clase más baja: los cuantiles invierten el orden.',
            retro: 'Los cinco esquemas respetan el orden de los valores; lo que cambia es dónde se corta. Módulo 4.' },
          { texto: 'Que con cinco clases el dato es poco fino: con más clases dejaría de pasar.',
            retro: 'El número de clases también es una decisión, pero con más clases sigue mandando la regla de corte. Módulo 4.' }
        ],
        retroAcierto: 'La clase es una respuesta a la pregunta que hace el esquema, no una propiedad del municipio.',
        retroFallo: '«Peor» depende de la regla de corte, y el mapa de alarma cambia de tamaño con ella. Módulo 4.'
      },
      {
        tipo: 'opcion', modulo: 5,
        pregunta: 'Con visión normal, las dos clases más parecidas de YlOrRd distan '
          + n5(DATOS_CAP3.m5.paletas[0].dpar_normal, 2) + ' ΔE y las de Blues, ' + n5(DATOS_CAP3.m5.paletas[1].dpar_normal, 2)
          + '. Bajo deuteranopía YlOrRd pierde el ' + n5(DATOS_CAP3.m5.paletas[0].simulaciones[0].caida_pct, 1)
          + ' % y Blues el ' + n5(DATOS_CAP3.m5.paletas[1].simulaciones[0].caida_pct, 1)
          + ' %. ¿Cuál deja más separadas sus clases bajo esa visión?',
        pista: 'Calcula lo que queda de cada una, no lo que se pierde.',
        opciones: [
          { texto: 'YlOrRd: pierde más, pero parte de mucho más arriba y le queda algo más.', correcta: true,
            retro: 'Sí: quedan ' + n5(DATOS_CAP3.m5.paletas[0].simulaciones[0].dpar, 2) + ' ΔE frente a '
              + n5(DATOS_CAP3.m5.paletas[1].simulaciones[0].dpar, 2) + '. Para saber si dos clases se distinguen '
              + 'cuenta la distancia que queda, no la que se perdió.' },
          { texto: 'Blues: al perder mucho menos porcentaje, es la que más distancia conserva.',
            retro: 'El porcentaje dice cuánto se pierde desde donde se partía, y Blues partía de mucho menos. Módulo 5.' },
          { texto: 'Blues: es de un solo matiz, así que la deuteranopía apenas la toca y gana.',
            retro: 'Que la toque poco no la hace ganar: hay que comparar las distancias que quedan. Módulo 5.' },
          { texto: 'No se puede saber sin la cifra en gris, que es la que decide bajo daltonismo.',
            retro: 'El gris es otra vista: la deuteranopía conserva color, y se mide con su propia distancia. Módulo 5.' }
        ],
        retroAcierto: 'Una caída grande desde muy alto puede dejar más que una caída pequeña desde bajo.',
        retroFallo: 'Lo que decide es la distancia que queda bajo la vista del lector, no el porcentaje perdido. Módulo 5.'
      }
    ];

    // ----------------------------------------------------------------
    // Las unidades: módulos 8 a 10, al final del módulo 10.
    // ----------------------------------------------------------------
    AUTOEVALUACIONES['cap3-unidades'] = [
      {
        tipo: 'opcion', modulo: 8,
        pregunta: 'La correlación entre la educación de la madre y el puntaje vale '
          + n5(DATOS_CAP3.m8.r_individuo, 3) + ' entre estudiantes, ' + n5(DATOS_CAP3.m8.r_municipio, 3)
          + ' entre municipios y ' + n5(DATOS_CAP3.m8.r_departamento, 3) + ' entre departamentos, contando cada '
          + 'unidad una vez. ¿Qué lectura se sostiene?',
        pista: 'Fíjate en lo que pasa en el primer salto de la escalera.',
        opciones: [
          { texto: 'Cada nivel relaciona unidades distintas, y agregar puede subir o bajar la cifra.', correcta: true,
            retro: 'Eso es: con esta cuenta, la cifra baja al pasar a municipios y sube al pasar a departamentos. '
              + 'Contando cada unidad por sus estudiantes, la municipal sería ' + n5(DATOS_CAP3.m10.r_municipio_ponderado, 3)
              + ', la más alta: cómo se cuenta también forma parte del resultado.' },
          { texto: 'Agregar sube la correlación, así que la cifra de municipios tiene un error de cálculo.',
            retro: 'No hay error: agregar no tiene un sentido fijo, y la bajada municipal es real. Módulo 8.' },
          { texto: 'La departamental es la mejor, porque al promediar desaparece el ruido de cada persona.',
            retro: 'Promediar no la hace mejor: la refiere a otra cosa, los departamentos. Módulo 8.' },
          { texto: 'Miden lo mismo las tres, y difieren por el ruido de muestreo de cada escala.',
            retro: 'No es ruido de muestreo: son los mismos estudiantes en las tres, y cambia lo que se compara. '
              + 'Módulo 8.' }
        ],
        retroAcierto: 'La cifra agregada es una afirmación sobre unidades, y su valor depende de cuáles sean.',
        retroFallo: 'Agregar no sube ni baja la correlación por sí mismo: cambia lo que se mide. Módulo 8.'
      },
      {
        tipo: 'opcion', modulo: 9,
        pregunta: 'Manteniendo ' + DATOS_CAP3.m9.n_zonas + ' zonas contiguas y los mismos estudiantes, se redibujan '
          + 'las fronteras muchas veces y se correlaciona la educación de la madre con el puntaje, con las medias de '
          + 'zona ponderadas por estudiantes y cada zona contando una vez. ¿Qué le pasa a esa correlación?',
        pista: 'Es la segunda cara del MAUP.',
        opciones: [
          { texto: 'Varía bastante de un trazado a otro, y el departamental real queda como uno más.', correcta: true,
            retro: 'Sí: con ' + mil3(DATOS_CAP3.m9.n_particiones) + ' particiones contiguas, nueve de cada diez quedan '
              + 'entre ' + n5(DATOS_CAP3.m9.contiguas.q05, 3) + ' y ' + n5(DATOS_CAP3.m9.contiguas.q95, 3)
              + ', y la departamental real cae en el percentil ' + n5(DATOS_CAP3.m9.contiguas.percentil_real, 1)
              + ' de ese sorteo. Sin ponderar las medias de zona, la real deja de ser una más.' },
          { texto: 'No cambia: con igual número de zonas el resultado tiene que ser el mismo.',
            retro: 'Eso sería cierto si solo importara la escala; el efecto zonificación es lo contrario. Módulo 9.' },
          { texto: 'Cambia por muestreo: con más estudiantes dejaría de cambiar de una a otra.',
            retro: 'Los estudiantes son los mismos en todos los trazados: no hay muestra que cambie, solo '
              + 'fronteras. Módulo 9.' },
          { texto: 'Baja al moverlas, porque los departamentos reales son la mejor partición.',
            retro: 'Hay ' + DATOS_CAP3.m9.contiguas.n_por_encima + ' particiones contiguas con una correlación más alta '
              + 'que la real. Módulo 9.' }
        ],
        retroAcierto: 'La unidad geográfica es un parámetro del análisis, y hay que declararlo.',
        retroFallo: 'A igual número de zonas, mover las fronteras mueve el resultado. Módulo 9.'
      },
      {
        tipo: 'opcion', modulo: 10,
        pregunta: 'Un informe dice: «en los departamentos con madres más educadas se puntúa más; luego un '
          + 'estudiante con madre más educada puntúa más». ¿Qué falla?',
        pista: 'Mira de quién habla cada mitad de la frase.',
        opciones: [
          { texto: 'Pasa de departamentos a personas sin haber medido la relación entre las personas.', correcta: true,
            retro: 'Exacto: es la falacia ecológica. Aquí la conclusión resulta ser cierta (r = '
              + n5(DATOS_CAP3.m10.r_individuo, 3) + ' entre estudiantes, frente a '
              + n5(DATOS_CAP3.m10.r_departamento, 3) + ' entre departamentos, cada uno contando una vez), pero no se '
              + 'sigue de la primera mitad: había que medirla.' },
          { texto: 'Nada: si la relación vale para los departamentos, también vale para sus habitantes.',
            retro: 'Una correlación entre agregados habla de las unidades, no de quienes las componen. Módulo 10.' },
          { texto: 'La correlación departamental está mal calculada, porque promedia a los estudiantes.',
            retro: 'Está bien calculada y describe departamentos; el problema es lo que se concluye de ella. Módulo 10.' },
          { texto: 'Son muy pocos departamentos, y con pocas unidades no se puede correlacionar.',
            retro: 'El problema no es cuántos son: por muchos que fueran, seguirían siendo departamentos y no '
              + 'personas. Módulo 10.' }
        ],
        retroAcierto: 'Lo que se mide entre unidades se dice de las unidades.',
        retroFallo: 'La relación entre agregados no se deduce, sin más, a las personas. Módulo 10.'
      }
    ];

    // ----------------------------------------------------------------
    // El cuestionario del módulo 12: los once módulos de contenido.
    // ----------------------------------------------------------------
    AUTOEVALUACIONES['cap3-quiz'] = [
      {
        tipo: 'multiple', modulo: 1,
        pregunta: '¿Cuáles de estas decisiones pueden llevar una unidad a otra clase sin que su dato cambie? '
          + '(Marca todas las que apliquen.)',
        pista: 'Separa las que tocan la partición de las que tocan el dato o solo lo que se ve.',
        opciones: [
          { texto: 'El esquema de clasificación que se elija', correcta: true,
            retro: 'Sí: entre ' + DATOS_CAP3.m4.par_mas_discordante.etiqueta_a.toLowerCase() + ' y '
              + DATOS_CAP3.m4.par_mas_discordante.etiqueta_b.toLowerCase() + ', con cinco clases, cambia el '
              + n5(DATOS_CAP3.m4.pct_max, 2) + ' % de los municipios. Módulo 4.' },
          { texto: 'El número de clases que se le pide al esquema', correcta: true,
            retro: 'Sí: con los esquemas que respetan k, cada combinación da una partición distinta ('
              + DATOS_CAP3.m1.n_distintos_respetan_k + ' de ' + DATOS_CAP3.m1.n_config_respetan_k + '). Módulo 1.' },
          { texto: 'El paquete que clasifica, con datos justo en un corte', correcta: true,
            retro: 'Sí: en SID74, por cuantiles, cambian ' + DATOS_CAP3.m3.n_empatados
              + ' condados entre classInt y mapclassify. Módulo 3.' },
          { texto: 'La paleta de colores con la que se pintan las clases', correcta: false,
            retro: 'La paleta cambia cómo se ve el mapa, no a qué clase va cada unidad: en la gramática del mapa va '
              + 'aparte del esquema. Módulo 6.' },
          { texto: 'La forma de escribir los cortes en la leyenda', correcta: false,
            retro: 'Imprimir de otra forma la frontera cambia el rótulo, no a qué clase va cada unidad: es lo único que '
              + 'distingue a Fisher-Jenks entre R y Python. Módulo 3.' }
        ],
        retroAcierto: 'Cada una de las ciertas se declara junto al mapa, o no se puede repetir.',
        retroFallo: 'Cuentan las decisiones que cambian qué unidades comparten clase, no las que solo cambian cómo se '
          + 've o se rotula el mapa. Módulo 1.'
      },
      {
        tipo: 'opcion', modulo: 2,
        pregunta: 'En un mapa del puntaje medio, un municipio con muy pocos estudiantes aparece entre los más altos. '
          + 'Antes de publicarlo como hallazgo, ¿qué corresponde?',
        pista: 'El tamaño del municipio no está en el color, pero sí en la confianza que merece.',
        opciones: [
          { texto: 'Medir el error de muestreo de su media y declarar el umbral o el intervalo.', correcta: true,
            retro: 'Sí. El error típico del quinto de municipios más pequeños es '
              + n5(DATOS_CAP3.m2.tamano.quintiles[0].ee, 1) + ' puntos, frente a '
              + n5(DATOS_CAP3.m2.tamano.quintiles[4].ee, 1) + ' del quinto más grande.' },
          { texto: 'Descartarlo: un extremo de un municipio pequeño es siempre puro ruido.',
            retro: 'No todo extremo pequeño es ruido: algunos están mucho más lejos de la media que su error. Módulo 2.' },
          { texto: 'Publicarlo tal cual: un promedio divide por n y el tamaño ya no pesa.',
            retro: 'El promedio no crece con n, pero cuánto cabe fiarse de él sí depende de n. Módulo 2.' },
          { texto: 'Mapear el conteo de estudiantes, que no tiene error de muestreo alguno.',
            retro: 'El conteo contesta otra pregunta, dónde hay gente, y no sustituye al puntaje. Módulo 2.' }
        ],
        retroAcierto: 'Dividir por el tamaño resuelve un problema y abre el de los números pequeños.',
        retroFallo: 'Con pocos casos, una media depende de quiénes cayeron en ella: hay que medir cuánto. Módulo 2.'
      },
      {
        tipo: 'opcion', modulo: 3,
        pregunta: 'Quieres que los municipios de una misma clase se parezcan lo más posible entre sí en la '
          + 'deserción. ¿Qué esquema de classInt pides?',
        pista: 'Busca el que optimiza la dispersión dentro de cada clase.',
        opciones: [
          { texto: 'Fisher-Jenks, que busca los cortes con menor varianza dentro de cada clase.', correcta: true,
            retro: 'Sí: el capítulo comprueba que su suma de cuadrados dentro de las clases es la menor posible con '
              + 'ese número de clases.' },
          { texto: 'Cuantiles, porque al igualar el número de unidades las iguala también por dentro.',
            retro: 'Cuantiles iguala cuántas hay en cada clase, no cuánto se parecen. Módulo 3.' },
          { texto: 'Intervalos iguales, porque al dar el mismo ancho reparte por igual la dispersión.',
            retro: 'El mismo ancho no garantiza la misma dispersión, y con una variable asimétrica amontona casi todo. '
              + 'Módulo 3.' },
          { texto: 'Head/tails, porque partir una y otra vez por la media minimiza la dispersión.',
            retro: 'Head/tails está pensado para colas pesadas; no minimiza la varianza dentro de las clases. Módulo 3.' }
        ],
        retroAcierto: 'Cada esquema optimiza algo distinto, y la pregunta del mapa decide cuál conviene.',
        retroFallo: 'El que busca clases compactas es Fisher-Jenks. Módulo 3.'
      },
      {
        tipo: 'grafico', modulo: 4,
        pregunta: 'El gráfico muestra cuántos municipios caen en cada clase en tres mapas de la misma deserción, '
          + 'con cinco clases. ¿Qué lectura es correcta?',
        alto: 240,
        dibujar: graficoTresMapas3,
        descripcionGrafico: descripcionTresMapas3(),
        pista: 'Un esquema reparte casi por igual; otro, con una variable asimétrica, amontona abajo.',
        opciones: [
          { texto: 'El mapa B es el de cuantiles y el C, el de intervalos iguales.', correcta: true,
            retro: 'Sí: B reparte casi los mismos municipios a cada clase y C deja casi todo en las clases bajas. '
              + 'A es Fisher-Jenks.' },
          { texto: 'El mapa A es el de cuantiles y el C, el de intervalos iguales.',
            retro: 'El de cuantiles deja un número parecido de municipios en cada clase, y A no lo hace. Módulo 4.' },
          { texto: 'El mapa B es el de cuantiles y el A, el de intervalos iguales.',
            retro: 'Con esta variable, el mismo ancho amontona casi todo abajo, y eso lo hace C, no A. Módulo 4.' },
          { texto: 'El mapa C es el de cuantiles y el B, el de intervalos iguales.',
            retro: 'Los cuantiles reparten por igual, y eso es B; C es el que amontona. Módulo 4.' }
        ],
        retroAcierto: 'Los mismos municipios, la misma variable y tres siluetas: la regla de corte decide.',
        retroFallo: 'Los cuantiles igualan el número de unidades; los intervalos iguales, el ancho. Módulo 4.'
      },
      {
        tipo: 'opcion', modulo: 5,
        pregunta: 'Un compañero pinta la deserción con RdBu y lo defiende así: es la paleta de la tabla que más '
          + 'distancia conserva bajo deuteranopía. El informe circulará fotocopiado. ¿Qué le adviertes?',
        pista: 'Una fotocopia en blanco y negro no es la misma vista que la deuteranopía.',
        opciones: [
          { texto: 'Que en gris sus dos lados se confunden, y que el dato pide una secuencial.', correcta: true,
            retro: 'Sí: en gris sus dos clases más parecidas quedan a ' + n5(DATOS_CAP3.m5.paletas[4].gris.dpar, 2)
              + ' ΔE, frente a ' + n5(DATOS_CAP3.m5.paletas[1].gris.dpar, 2) + ' en Blues, y la deserción no tiene un '
              + 'centro con significado que una divergente pueda marcar.' },
          { texto: 'Que nada: lo que resiste la deuteranopía resiste también la fotocopia.',
            retro: 'Son dos pruebas distintas: en gris solo queda el claro-oscuro, y RdBu cae a '
              + n5(DATOS_CAP3.m5.paletas[4].gris.dpar, 2) + ' ΔE. Módulo 5.' },
          { texto: 'Que en gris se leerá bien, y que el riesgo está en quien no ve el rojo.',
            retro: 'Es al revés: bajo deuteranopía conserva ' + n5(DATOS_CAP3.m5.paletas[4].simulaciones[0].dpar, 2)
              + ' ΔE, y lo que la hunde es el gris. Módulo 5.' },
          { texto: 'Que use una cualitativa, que con visión normal separa más sus clases.',
            retro: 'Con visión normal sí, pero en gris las cualitativas también se hunden, y la deserción tiene '
              + 'orden. Módulo 5.' }
        ],
        retroAcierto: 'La paleta se elige por el dato y por cómo lo va a ver el lector, no por una sola prueba.',
        retroFallo: 'En gris solo queda el claro-oscuro, y solo las secuenciales lo recorren en un sentido. Módulo 5.'
      },
      {
        tipo: 'opcion', modulo: 6,
        pregunta: 'Copias de un tutorial antiguo tm_polygons(col = "desercion", style = "quantile") y lo ejecutas '
          + 'con tmap ' + DATOS_CAP3.m6.version_tmap + '. ¿Qué pasa?',
        pista: 'La versión instalada reconoce el código viejo.',
        opciones: [
          { texto: 'Dibuja las clases por cuantiles y avisa de cómo pasarlo a la sintaxis nueva.', correcta: true,
            retro: 'Sí: los avisos empiezan por «' + DATOS_CAP3.m6.codigo_tmap3.primer_aviso + '» y son la guía de '
              + 'migración: fill= y tm_scale_intervals().' },
          { texto: 'Se detiene con un error, porque col y style ya no existen en la versión nueva.',
            retro: 'No se detiene: tmap reconoce la sintaxis antigua, la dibuja y avisa. Módulo 6.' },
          { texto: 'Dibuja sin avisar, ignora style y clasifica con las clases por omisión.',
            retro: 'Ni calla ni ignora style: clasifica por cuantiles y deja sus mensajes. Módulo 6.' },
          { texto: 'Dibuja una rampa continua, como ggplot2 cuando no se le declara una escala.',
            retro: 'Eso es lo que hacen ggplot2 y GeoPandas sin esquema; tmap tiene su propio valor por omisión. Módulo 6.' }
        ],
        retroAcierto: 'Los avisos son la guía de migración: conviene leerlos en vez de silenciarlos.',
        retroFallo: 'tmap 4 ejecuta el código antiguo y explica cómo migrarlo. Módulo 6.'
      },
      {
        tipo: 'opcion', modulo: 7,
        pregunta: 'Te entregan un cartograma contiguo y el autor dice que la correlación entre área y valor es casi '
          + 'uno. Antes de leer el área de cada unidad como su valor, ¿qué pides?',
        pista: 'La correlación mira el conjunto; una unidad pequeña casi no pesa en ella.',
        opciones: [
          { texto: 'Cuánto se desvía cada unidad de su área, y no solo el conjunto.', correcta: true,
            retro: 'Sí: sin recorte y con ' + DATOS_CAP3.m7.prepare_contiguo.none[4].itermax + ' iteraciones la '
              + 'correlación llega a ' + n5(DATOS_CAP3.m7.prepare_contiguo.none[4].corr, 5) + ' y el archipiélago de San Andrés '
              + 'sigue en el ' + n5(DATOS_CAP3.m7.prepare_contiguo.none[4].peor_razon_pct, 1) + ' % del área que le tocaría. '
              + 'El error relativo máximo delata sobre todo a la unidad a la que le sobra área: a la que le falta, ese '
              + 'error no puede pasar de uno.' },
          { texto: 'Nada más: una correlación casi igual a uno ya es proporcionalidad.',
            retro: 'No: una unidad pequeña puede estar muy lejos de su área sin que la correlación lo note. Módulo 7.' },
          { texto: 'Que conserve la vecindad, la propiedad que hace exacto un cartograma.',
            retro: 'Conservar la vecindad no hace proporcionales las áreas: son propiedades distintas. Módulo 7.' },
          { texto: 'Que el área total del dibujo coincida con la del país real en el mapa.',
            retro: 'El área total no dice nada de cómo se reparte entre unidades. Módulo 7.' }
        ],
        retroAcierto: 'Cada alternativa al coropleto tiene una propiedad que la juzga, y hay que pedirla.',
        retroFallo: 'La correlación puede ser casi uno con una unidad muy lejos de su área. Módulo 7.'
      },
      {
        tipo: 'multiple', modulo: 7,
        pregunta: '¿Cuáles de estas afirmaciones sobre las alternativas al coropleto son ciertas? '
          + '(Marca todas las que apliquen.)',
        pista: 'Cada alternativa compra algo y supone algo.',
        opciones: [
          { texto: 'En un mapa de dot density, otra semilla mueve los puntos: no sitúan a nadie.', correcta: true,
            retro: 'Sí: los puntos se colocan al azar dentro de cada unidad, y el más próximo de otro sorteo queda a '
              + 'unos ' + n5(DATOS_CAP3.m7.dot_density.proximo_media_km, 1) + ' km de media. Módulo 7.' },
          { texto: 'El hexbin reparte el valor por área, como si dentro de cada unidad fuera uniforme.', correcta: true,
            retro: 'Sí: es la interpolación ponderada por área, y ese supuesto decide lo que se ve. Módulo 7.' },
          { texto: 'Un símbolo con el radio proporcional al valor respeta las proporciones.', correcta: false,
            retro: 'El área crece con el cuadrado del radio: lo proporcional al valor tiene que ser el área. Módulo 7.' },
          { texto: 'El contiguo, con sus opciones por defecto, da áreas exactamente proporcionales.', correcta: false,
            retro: 'Con las opciones por defecto la correlación entre área y valor se queda en '
              + n5(DATOS_CAP3.m7.cartogramas[2].corr, 2) + ': recorta cuánto puede crecer cada unidad. Módulo 7.' }
        ],
        retroAcierto: 'Cambiar de representación cambia qué se supone del dato, y hay que decirlo.',
        retroFallo: 'El área, y no el radio, lleva la cantidad; y cada cartograma se juzga midiéndolo. Módulo 7.'
      },
      {
        tipo: 'opcion', modulo: 8,
        pregunta: 'Repites el experimento de escala con muchas más particiones por escala. ¿Qué debe bajar?',
        pista: 'Distingue lo que cambia de una partición a otra de lo que falla por sortear pocas.',
        opciones: [
          { texto: 'El error de la media, y no la desviación típica entre particiones.', correcta: true,
            retro: 'Sí: el error de la media es la desviación típica dividida por la raíz del número de particiones; '
              + 'la desviación entre particiones es real y no baja por repetir.' },
          { texto: 'La desviación típica entre particiones, y no el error de la media.',
            retro: 'Al revés: la desviación entre particiones describe el dato, no el sorteo. Módulo 8.' },
          { texto: 'Las dos, porque con más sorteos el resultado se va estabilizando.',
            retro: 'Se estabiliza la media, no la variación de una partición a otra. Módulo 8.' },
          { texto: 'La correlación media, que con más sorteos se acerca a la de estudiantes.',
            retro: 'Más sorteos estiman mejor la media de esa escala; no la llevan a la de los estudiantes. Módulo 8.' }
        ],
        retroAcierto: 'Una diferencia entre escalas que no llega a unos pocos errores es ruido del sorteo.',
        retroFallo: 'Repetir más reduce el error de la media, no la dispersión entre particiones. Módulo 8.'
      },
      {
        tipo: 'opcion', modulo: 9,
        pregunta: 'Por su correlación entre zonas, con las medias ponderadas por estudiantes y cada zona contando una '
          + 'vez, la partición departamental real cae en el percentil ' + n5(DATOS_CAP3.m9.contiguas.percentil_real, 1)
          + ' de ' + mil3(DATOS_CAP3.m9.n_particiones) + ' particiones contiguas. Alguien escribe que es un '
          + 'trazado típico entre todos los posibles. ¿Qué objetas?',
        pista: 'Pregunta de dónde salieron las particiones.',
        opciones: [
          { texto: 'Que el percentil es del muestreador usado, no de todos los trazados posibles.', correcta: true,
            retro: 'Sí: las particiones salen de hacer crecer regiones desde semillas al azar; no son todas ni salen '
              + 'con la misma frecuencia, y otro muestreador podría situarla en otro sitio.' },
          { texto: 'Que un percentil bajo la mitad prueba que los departamentos se trazaron a conveniencia.',
            retro: 'Estar por debajo de la mitad no prueba intención alguna. Módulo 9.' },
          { texto: 'Que con más sorteos la partición real acabaría en el centro de la distribución.',
            retro: 'La partición real no se sortea: más sorteos describen mejor la distribución, no la mueven. Módulo 9.' },
          { texto: 'Que el percentil mide el error de muestreo de la correlación departamental.',
            retro: 'No hay muestreo: los estudiantes son los mismos y lo que cambia son las fronteras. Módulo 9.' }
        ],
        retroAcierto: 'El percentil vale respecto de lo que se sorteó, y eso se declara.',
        retroFallo: 'Un percentil es relativo a la distribución con que se compara. Módulo 9.'
      },
      {
        tipo: 'opcion', modulo: 10,
        pregunta: 'Entre los municipios, contando cada uno una vez, la correlación entre estrato medio y puntaje '
          + 'medio vale ' + n5(DATOS_CAP3.m11.estrato.r_sin_umbral, 3) + '. Alguien escribe: «quien vive en un estrato '
          + 'más alto saca menos puntaje». ¿Qué respondes?',
        pista: 'Mira de quién habla la cifra y de quién habla la frase.',
        opciones: [
          { texto: 'Que la cifra habla de municipios, y entre estudiantes es positiva.', correcta: true,
            retro: 'Sí: entre estudiantes vale ' + n5(DATOS_CAP3.m11.estrato.r_individuo, 3) + '. Además, el intervalo '
              + 'de la cifra municipal va de ' + n5(DATOS_CAP3.m11.estrato.barrido[0].lo, 3) + ' a '
              + n5(DATOS_CAP3.m11.estrato.barrido[0].hi, 3) + ' y contiene el cero.' },
          { texto: 'Que es cierto: con tantos municipios, el signo vale para su gente.',
            retro: 'Tener muchos municipios no cambia de quién habla la cifra. Módulo 10.' },
          { texto: 'Que la cifra está mal calculada: el estrato no puede restar puntaje.',
            retro: 'Está bien calculada; describe promedios municipales, no personas. Módulo 10.' },
          { texto: 'Que basta cambiarle el signo para tener la de los estudiantes.',
            retro: 'Las dos relaciones se miden por separado: ninguna se obtiene de la otra. Módulo 10.' }
        ],
        retroAcierto: 'Una cifra entre unidades no dice qué pasa dentro de ellas, ni siquiera en el signo.',
        retroFallo: 'La relación entre promedios municipales no se traslada a las personas. Módulo 10.'
      },
      {
        tipo: 'opcion', modulo: 11,
        pregunta: 'Un colega dice que los estudiantes sin polígono son una fracción mínima, mueven muy poco la '
          + 'correlación departamental y se pueden omitir del informe. ¿Qué respondes?',
        pista: 'Separa el efecto sobre la cifra del efecto sobre las personas.',
        opciones: [
          { texto: 'Pesan poco en la cifra, pero el mapa los salta y hay que decirlo.', correcta: true,
            retro: 'Sí: son ' + DATOS_CAP3.m11.sin_poligono.n_estudiantes + ' estudiantes, el '
              + n5(DATOS_CAP3.m11.sin_poligono.pct_cohorte, 3) + ' % de la cohorte, y no salen en el mapa, así que una '
              + 'política asignada por el mapa los salta. En la cifra, quitar a los '
              + DATOS_CAP3.m11.sin_poligono.n_estudiantes_perdidos_escalera + ' de ellos que contestaron la educación de '
              + 'la madre mueve ' + n5(DATOS_CAP3.m11.sin_poligono.desvio_departamental, 3) + ' la correlación '
              + 'departamental, contando cada departamento una vez.' },
          { texto: 'Tiene razón: si la cifra casi no se mueve, no hay ningún sesgo.',
            retro: 'El sesgo no solo está en la cifra: hay personas que existen en la tabla y no en el mapa. Módulo 11.' },
          { texto: 'Cambian mucho la correlación, y por eso no se pueden omitir.',
            retro: 'El efecto sobre la correlación es pequeño; la razón para declararlos es otra. Módulo 11.' },
          { texto: 'Basta con sumarlos en silencio al departamento vecino.',
            retro: 'Asignarlos a otra unidad sin decirlo cambia el dato sin que nadie pueda saberlo. Módulo 11.' }
        ],
        retroAcierto: 'Decir quién falta del mapa es una de las obligaciones de quien lo dibuja.',
        retroFallo: 'Un efecto pequeño sobre la cifra no es un efecto pequeño sobre las personas. Módulo 11.'
      }
    ];
"""


CABLEADO_JS = f"""
    // --- cableado del conmutador de daltonismo ------------------------
    // No es de este módulo: es del motor, así que alcanza a todos los mapas de la página
    // (no pasa a otro documento: `geomapaCVD` vive en la página; R2 · V-27).
    function cablearCap3() {{
      const c = mainContent.querySelector('#cap3-ctrl-cvd');
      // El botón activo ES la visión que tiene el motor (`geomapaCVD`), no la que el marcado declaró al
      // nacer: si el capítulo se abre ya con otra visión, o si otro control la cambia, el botón no miente.
      const sincroniza = () => {{
        if (!c) return;
        c.querySelectorAll('.geomapa-boton').forEach(x => {{
          const on = (x.dataset.cvd || null) === (geomapaCVD || null);
          x.classList.toggle('activo', on);
          x.setAttribute('aria-pressed', String(on));
        }});
      }};
      if (c) {{
        sincroniza();
        c.addEventListener('click', ev => {{
          const b = ev.target.closest('.geomapa-boton');
          if (!b) return;
          geomapaConmutaCVD(b.dataset.cvd || null);
          sincroniza();
        }});
      }}
      // El botón puesto de CADA mando sale del estado que dibuja el mapa (`ncCapa`, `zonas8`…), no de un literal propio:
      // al salir de un módulo y volver, el mapa conserva su vista y los botones tienen que decir la misma (R2 · V-03, V-07).
      const nc = mainContent.querySelector('[data-geomapa="cap3-nc"]');
      if (nc) {{
        // Dos filas de botones: qué variable (conteo, tasa, quiénes cambian) y qué esquema. Los esquemas
        // no se aplican a «quiénes cambian», que ya es la comparación entre R y Python.
        const CAPAS_NC = ['conteo', 'tasa', 'cambian'];
        controlesMapa3(nc, CAPAS_NC,
          ['Muertes súbitas (SID74)', 'Tasa por 1 000 nacimientos', 'Quiénes cambian entre R y Python'],
          i => {{ ncCapa = CAPAS_NC[i];
          const e2 = document.getElementById('ctrl-cap3-nc-esq'); if (e2) e2.hidden = ncCapa === 'cambian'; }},
          () => CAPAS_NC.indexOf(ncCapa));
        const cont2 = document.createElement('div');
        cont2.className = 'geomapa-controles';
        cont2.id = 'ctrl-cap3-nc-esq';
        cont2.hidden = ncCapa === 'cambian';
        document.getElementById('ctrl-cap3-nc').insertAdjacentElement('afterend', cont2);
        controlesMapa3(nc, ['equal', 'quantile', 'fisher', 'sd', 'headtails', 'python'],
          ['Intervalos iguales', 'Cuantiles (R)', 'Fisher-Jenks', 'Desv. estándar', 'Head/tails', 'Cuantiles (Python)'],
          i => {{ ncVista = i; }}, () => ncVista, cont2);
      }}
      const pa = mainContent.querySelector('[data-geomapa="cap3-paleta-mapa"]');
      if (pa) controlesMapa3(pa, ['pal_ylorrd', 'pal_rdylgn'],
        ['YlOrRd (secuencial)', 'RdYlGn (divergente)'], i => {{ palCapa = ['pal_ylorrd', 'pal_rdylgn'][i]; }},
        () => ['pal_ylorrd', 'pal_rdylgn'].indexOf(palCapa));
      const tm = mainContent.querySelector('[data-geomapa="cap3-tmap-mapa"]');
      if (tm) controlesMapa3(tm, [1, 5, 'cambian'],
        ['tmap · cierra por la izquierda', 'ggplot2 y GeoPandas · cierra por la derecha', 'Quiénes cambian'],
        i => {{ tmapVista = [1, 5, 'cambian'][i]; }}, () => [1, 5, 'cambian'].indexOf(tmapVista));
      const z8 = mainContent.querySelector('[data-geomapa="cap3-zonas8"]');
      if (z8) controlesMapa3(z8, [0, 1, 2], D3.m8.mapa_zonas.map(z => z.zonas + ' zonas'),
        i => {{ zonas8 = i; }}, () => zonas8);
      const z9 = mainContent.querySelector('[data-geomapa="cap3-zonas9"]');
      if (z9) controlesMapa3(z9, [0, 1, 2, 3], D3.m9.mapa_zonas.map(z => z.etiqueta.charAt(0).toUpperCase() + z.etiqueta.slice(1)),
        i => {{ zonas9 = i; }}, () => zonas9);
      const de = mainContent.querySelector('[data-geomapa="cap3-desercion"]');
      if (de) controlesMapa3(de, ['equal', 'quantile', 'fisher', 'sd', 'headtails'],
        ['Intervalos iguales', 'Cuantiles', 'Fisher-Jenks', 'Desv. estándar', 'Head/tails'],
        i => {{ desVista = i; }}, () => desVista);
      const ca = mainContent.querySelector('[data-geomapa="cap3-carto"]');
      if (ca) controlesMapa3(ca, ['nada', 'simbolos', 'densidad'],
        ['Solo coropleto', 'Símbolos proporcionales', 'Dot density'],
        i => {{ cartoSuper = i === 0 ? [] : [i === 1 ? 'simbolos' : 'densidad']; }},
        () => cartoSuper.length === 0 ? 0 : (cartoSuper[0] === 'simbolos' ? 1 : 2));
    }}

    function controlesMapa3(raiz, valores, etiquetas, alPulsar, activo, contenedor) {{
      // El contenedor es HERMANO del mapa, no hijo: `iniciarGeomapas()`
      // reescribe el innerHTML del div del mapa y se lo llevaría por
      // delante. Se busca por el id que le puso `mapa_html`.
      const cont = contenedor || document.getElementById('ctrl-' + raiz.dataset.geomapa);
      if (!cont) return;
      cont.innerHTML = '';
      // `activo` es una FUNCIÓN que lee el estado del mapa: el botón puesto es el que el lienzo dibuja (R2 · V-03, V-07).
      // Un número suelto, como antes, deja al botón diciendo una cosa y al mapa otra apenas el estado deje de ser el inicial.
      const puesto = activo();
      etiquetas.forEach((etq, i) => {{
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'geomapa-boton' + (i === puesto ? ' activo' : '');
        b.setAttribute('aria-pressed', String(i === puesto));
        b.textContent = etq;
        b.onclick = () => {{
          cont.querySelectorAll('.geomapa-boton').forEach(x => {{
            x.classList.remove('activo');
            x.setAttribute('aria-pressed', 'false');
          }});
          b.classList.add('activo');
          b.setAttribute('aria-pressed', 'true');
          alPulsar(i);
          raiz.__geomapa.dibuja();
        }};
        cont.appendChild(b);
      }});
    }}
"""


# =====================================================================
# Guardas de sustitución
#
# Cada ancla tiene que aparecer EXACTAMENTE UNA VEZ, y una región
# sustituida declara tope MÁXIMO Y MÍNIMO. El mínimo está porque en T1.2
# un ancla de cierre casó demasiado pronto, dejó media sección viva, y el
# archivo salió bien formado y el informe en verde (A.12, nº 1).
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


# =====================================================================
# R3 · T3.3 y T3.4 · El entorno, y las guardas del código que viaja y de la crónica
#
# LAS LISTAS DE PAQUETES NO SE ESCRIBEN: salen de los `library()`, los `::` y los `import` de los bloques ya
# ensamblados (los que ejecuta verifica_bloques.py), menos lo que el recuadro «Prepara tu entorno» del capítulo 1 ya
# instala, que se lee del capítulo 1 PUBLICADO. Un módulo de Python que no tenga su nombre de pip declarado aquí
# PARA el ensamblado: la orden publicada no se adivina.
# =====================================================================
_BLOQUE_EJEC = re.compile(r'<pre><code class="language-(r|python)">(.*?)</code></pre>', re.S)
_R_BASE = {"base", "stats", "utils", "graphics", "grDevices", "methods", "datasets", "tools", "grid",
           "parallel", "splines", "stats4", "tcltk", "compiler"}
_PIP3 = {"geopandas": "geopandas", "shapely": "shapely", "pandas": "pandas", "numpy": "numpy",
         "scipy": "scipy", "libpysal": "libpysal", "mapclassify": "mapclassify", "matplotlib": "matplotlib"}
_CARGA_R = re.compile(r"\b(library|require|requireNamespace)\(([^()]*)\)")
_DIBUJA_PY = re.compile(r"\.plot\(|\bplt\.|\bmatplotlib\b")
ANCHO_TELEFONO = 24
CAP1_HTML = RAIZ / "Htmls_Espacial" / "capitulo-1-datos-espaciales.html"


def _sin_comentarios(codigo: str) -> str:
    return "\n".join(l for l in codigo.splitlines() if not l.lstrip().startswith("#"))


def paquetes_de_los_bloques(doc: str) -> tuple[list[str], list[str]]:
    """Los paquetes de R y los módulos de Python que cargan los bloques, en el orden de su primera aparición."""
    r, py = [], []
    for lang, cuerpo in _BLOQUE_EJEC.findall(doc):
        c = _sin_comentarios(_html.unescape(cuerpo))
        if lang == "r":
            hallados = []
            for m in _CARGA_R.finditer(c):
                for x in (a.strip() for a in m.group(2).split(",")):
                    if "=" in x:
                        continue
                    nombre = re.fullmatch(r'["\']?([A-Za-z][\w.]*)["\']?', x)
                    if not nombre:
                        sys.exit(f"PARADO: un bloque carga un paquete por un nombre calculado ({m.group(0)[:60]})")
                    hallados.append((m.start(), nombre.group(1)))
                    break
            for m in re.finditer(r"\b([A-Za-z][\w.]*)::", c):
                hallados.append((m.start(), m.group(1)))
            for _, pq in sorted(hallados):
                if pq not in _R_BASE and pq not in r:
                    r.append(pq)
            continue
        # R3 · V-01: un bloque que DIBUJA con GeoPandas (`.plot(`) o con pyplot necesita matplotlib, que no se importa
        # por su nombre: `GeoDataFrame.plot` lo importa por dentro y, si falta, falla con ImportError. Sin esto la
        # orden de pip del recuadro del entorno se quedaba sin él (el capítulo 1 tampoco lo instala).
        if _DIBUJA_PY.search(c) and "matplotlib" not in py:
            py.append("matplotlib")
        for l in c.splitlines():
            de = re.match(r"\s*from\s+([\w.]+)\s+import\b", l)
            im = re.match(r"\s*import\s+(.+)", l)
            nombres = [de.group(1)] if de else (
                [x.strip().split(" as ")[0] for x in im.group(1).split(",")] if im else [])
            for x in nombres:
                top = x.split(".")[0].strip()
                if top and top not in sys.stdlib_module_names and top not in py:
                    py.append(top)
    return r, py


def lo_que_instala_el_cap1() -> tuple[list[str], list[str]]:
    """Los paquetes de R y los módulos de pip del recuadro «Prepara tu entorno» del capítulo 1 publicado."""
    if not CAP1_HTML.is_file():
        sys.exit("PARADO: no está el capítulo 1 publicado, y el recuadro del entorno se mide contra él")
    t = CAP1_HTML.read_text(encoding="utf-8")
    i = t.find('id="prepara-tu-entorno"')
    caja = t[i:t.find("</div>", i)] if i >= 0 else ""
    v = re.search(r"paq &lt;- c\((.*?)\)", caja, re.S)
    pq = re.findall(r'"([^"]+)"', v.group(1)) if v else []
    pip = []
    for l in re.findall(r"^pip install (.*)$", _html.unescape(caja), re.M):
        pip += l.split()
    if not pq or not pip:
        sys.exit("PARADO: no se pudo leer del capítulo 1 lo que instala su recuadro «Prepara tu entorno»")
    return pq, pip


def _y_lista(xs: list[str]) -> str:
    cs = [f"<code>{x}</code>" for x in xs]
    return cs[0] if len(cs) == 1 else ", ".join(cs[:-1]) + " y " + cs[-1]


def _corta(cabeza: str, piezas: list[str], cierre: str, sangria: str = "  ") -> list[str]:
    """Las piezas en líneas de a lo sumo ANCHO_TELEFONO columnas (a 375 px caben 24 en un bloque del recuadro)."""
    lineas, actual = [], cabeza
    for k, pz in enumerate(piezas):
        pieza = pz + ("," if k < len(piezas) - 1 else cierre)
        cand = actual + ("" if actual.endswith("(") else " ") + pieza
        if len(cand) > ANCHO_TELEFONO and not actual.endswith("("):
            lineas.append(actual)
            actual = sangria + pieza
        else:
            actual = cand
    lineas.append(actual)
    return lineas


def entorno_nuevo(doc: str) -> tuple[list[str], list[str]]:
    """Lo que los bloques de este capítulo cargan y el capítulo 1 no instala."""
    r, py = paquetes_de_los_bloques(doc)
    r1, pip1 = lo_que_instala_el_cap1()
    raros = [m for m in py if m not in _PIP3]
    if raros:
        sys.exit(f"PARADO: los bloques importan {raros}, que no tienen nombre de pip declarado en _PIP3")
    return [x for x in r if x not in r1], [_PIP3[m] for m in py if _PIP3[m] not in pip1]


def completa_entorno(doc: str) -> str:
    """Rellena las marcas del recuadro del módulo 1 desde los bloques ya ensamblados."""
    r, py = entorno_nuevo(doc)
    if not r or not py:
        sys.exit("PARADO: el recuadro del entorno se queda sin paquetes de R o sin módulos de Python")
    vector = "\n".join(_corta("paq3 <- c(", [f'"{x}"' for x in r], ")")).replace("<", "&lt;")
    pip, actual = [], "pip install"
    for m in py:
        if actual != "pip install" and len(actual) + 1 + len(m) > ANCHO_TELEFONO:
            pip.append(actual)
            actual = "pip install"
        actual += " " + m
    pip.append(actual)
    for marca, valor in (("@@LISTA_R@@", _y_lista(r)), ("@@LISTA_PY@@", _y_lista(py)),
                         ("@@VECTOR_R@@", vector), ("@@ORDEN_PIP3@@", "\n".join(pip))):
        if doc.count(marca) != 1:
            sys.exit(f"PARADO: la marca {marca} aparece {doc.count(marca)} veces en el documento")
        doc = doc.replace(marca, valor)
    return doc


_NO_VIAJA = re.compile(r"datos/procesado|datos/crudo|precalculo/|carga_municipios|\bsource\(")
_LEE = re.compile(r'"(entrega/datos/[^"]+)"')


def _modulos_de(doc: str) -> list[str]:
    return re.findall(r'<template id="module-\d+">(.*?)</template>', doc, re.S)


def _bloques_de(mod: str) -> list[tuple[int, str, str]]:
    """(posición, lenguaje, código) de cada bloque ejecutable del módulo, sin los de arranque."""
    return [(m.start(), m.group(1), _html.unescape(m.group(3)))
            for m in re.finditer(r'<code class="language-(r|python)( arranque)?">(.*?)</code>', mod, re.S)
            if not m.group(2)]


# R5 · T5.2: lo que cada ejercicio tiene que traer, y las cifras con las que un módulo ya lo contesta, que no
# puede publicar ni en la tabla, ni en el enunciado, ni en la pista, ni en la lectura.
def _ya_contestado():
    m2, m7, m8, m9, m10 = D["m2"], D["m7"], D["m8"], D["m9"], D["m10"]
    return {
        1: [n(m2["r_conteo_tasa"]), n(m2["rho_conteo_tasa"]), n(m2["pct_estudiantes_top10"])],
        6: [ent(m7["dot_density"]["n_puntos"])] if "n_puntos" in m7["dot_density"] else [],
        7: [n(m8["r_municipio"]), n(m8["r_departamento"]), n(m9["r_real"])],
        # 🟡2: las del módulo 10 que este ejercicio repite son las del ESTRATO (`m11.estrato`), no las de la madre.
        9: [n(D["m11"]["estrato"][c]) for c in ("r_individuo", "r_sin_umbral", "r_ponderada")],
    }


# 🟡1: cuántas líneas `#>` anuncia cada bloque de ejercicio, (R, Python). Son las que imprime al correr: si alguien borra
# un anuncio, `verifica_bloques` no lo nota (solo mira que lo anunciado salga) y esta cuenta sí.
_ANUNCIOS = {1: (4, 4), 2: (4, 4), 3: (4, 2), 4: (4, 4), 5: (4, 5), 6: (7, 7), 7: (3, 3), 8: (6, 6), 9: (3, 3),
             10: (6, 6)}
_RUTA_POR_TROZOS = re.compile(r"""file\.path\(|os\.path\.join|Path\(|["'](?:\.\./)?(?:entrega/)?datos/?["']|datos/\{""")
# B1: lo que el código visible del ejercicio 5 tiene que hacer en los dos lenguajes: título de leyenda, rótulo de los
# sin dato y el mapa a la vista.
_E5_PIDE = {"r": (r"tm_legend\(title = ", r'label\.na = "Sin estudiantes', r"(?m)^publicado$"),
            "python": (r'"title": titulo', r'"label": "Sin estudiantes', r"(?m)^plt\.show\(\)$")}


def guardas_de_t52(doc: str) -> list[str]:
    """Cada ejercicio trae pista no vacía, módulo, código en R y Python con su salida anunciada y una fila por
    apartado; no publica la cifra con la que un módulo ya lo contesta; y el código lee exactamente los archivos que
    la nota del ejercicio declara, todos de `entrega/datos/` y escritos con la ruta entera."""
    problemas = []
    mod = _modulos_de(doc)[-1]
    trozos = mod.split('<div class="ejercicio-guiado">')[1:]
    if len(trozos) != N_EJERCICIOS:
        return [f"T5.2: {len(trozos)} ejercicios en el módulo 12 y {N_EJERCICIOS} en las soluciones"]
    vedadas = _ya_contestado()
    # La leyenda que dibuja la plantilla solo dice «1 punto = N estudiantes»: el mínimo de uno va en el pie del mapa, y
    # el ejercicio 6 remite a él. (La etiqueta de `superpuestos` no se dibuja: ponerlo allí no lo enseñaba.)
    if ("el pie de ese mapa lo dice" not in trozos[5]
            or "la densidad la dan los puntos, al menos uno por departamento.'" not in doc):
        problemas.append("T5.2: el pie del mapa de puntos del módulo 7 no dice el mínimo de uno por departamento, y el "
                         "ejercicio 6 dice que sí")
    for k, t in enumerate(trozos, 1):
        t = t.split('<div class="definition">')[0]
        pista = re.search(rf'id="cap3-e{k}-pista" hidden>\s*<p[^>]*>(.*?)</p>', t, re.S)
        if not pista or len(re.sub(r"<[^>]+>|\s+", "", pista.group(1))) < 40:
            problemas.append(f"T5.2: el ejercicio {k} no tiene pista")
        if not re.search(r'class="ejercicio-modulo[^"]*">\(Módulos? [\d ,y]+\.\)<', t):
            problemas.append(f"T5.2: el ejercicio {k} no dice de qué módulo es")
        codigo = {}
        for leng in ("r", "python"):
            c = re.search(rf'<code class="language-{leng}">(.*?)</code></pre>', t, re.S)
            codigo[leng] = _html.unescape(c.group(1)) if c else ""
            if "#>" not in codigo[leng]:
                problemas.append(f"T5.2: el ejercicio {k} no trae código de {leng} con su salida anunciada")
        enun = re.search(r'<p class="ejercicio-enunciado">(.*?)</p>', t, re.S)
        letras = set(re.findall(r"(?<![\w])\(([a-e])\)", enun.group(1) if enun else ""))
        filas = set(re.findall(r'<th scope="row"[^>]*><span[^>]*>\(([a-e])\)', t))
        if not letras or letras - filas:
            problemas.append(f"T5.2: el ejercicio {k} pregunta apartados sin fila en la solución: "
                             f"{sorted(letras - filas) or 'ninguno declarado'}")
        sin_codigo = re.sub(r'<div class="code-tabs">.*', "", t, flags=re.S)
        for cifra in vedadas.get(k, []):
            if re.search(rf"(?<![\d.]){re.escape(cifra)}(?!\d)", sin_codigo):
                problemas.append(f"T5.2: el ejercicio {k} publica {cifra}, con la que su módulo ya lo contesta")
        for leng, c in codigo.items():
            n_anuncios = sum(l.lstrip().startswith("#>") for l in c.splitlines())
            if n_anuncios != _ANUNCIOS[k][leng == "python"]:
                problemas.append(f"T5.2: el código de {leng} del ejercicio {k} anuncia {n_anuncios} líneas de salida "
                                 f"y son {_ANUNCIOS[k][leng == 'python']}")
            if k == 5 and not all(re.search(patron, c) for patron in _E5_PIDE[leng]):
                problemas.append(f"T5.2: el código de {leng} del ejercicio 5 no publica el mapa con la leyenda que pide")
            if _RUTA_POR_TROZOS.search(c):
                problemas.append(f"T5.2: el código de {leng} del ejercicio {k} arma rutas por trozos")
        lee = {pathlib.PurePosixPath(f).name for c in codigo.values() for f in _LEE.findall(c)}
        declara = set(re.findall(r'class="text-sm ejercicio-datos".*?</p>', t, re.S))
        nombra = {a for d in declara for a in re.findall(r'href="\.\./entrega/datos/([^"]+)"', d)}
        if lee != nombra:
            problemas.append(f"T5.2: el ejercicio {k} lee {sorted(lee)} y declara {sorted(nombra)}")
    return problemas


def guardas_de_t33(doc: str) -> list[str]:
    """Ningún bloque lee lo que no viaja; cada archivo que lee un bloque o un ejercicio está en `entrega/datos/`,
    existe, no lo ignora git y lo enlaza la nota del módulo; una nota por módulo, antes de su primer bloque, con la
    frase de atribución; el recuadro del entorno nombra lo que los bloques cargan y el capítulo 1 no instala."""
    problemas = []
    for k, mod in enumerate(_modulos_de(doc), start=1):
        bloques = _bloques_de(mod)
        notas = [m.start() for m in re.finditer(r'class="text-sm nota-datos"', mod)]
        lee = set()
        for pos, leng, cod in bloques:
            if _NO_VIAJA.search(_sin_comentarios(cod)):
                problemas.append(f"T3.3: un bloque de {leng} del módulo {k} lee algo que no viaja: "
                                 f"«{_NO_VIAJA.search(_sin_comentarios(cod)).group(0)}»")
            lee |= set(_LEE.findall(cod))
            if (leng == "r" and re.search(r"\bst_(?:area|distance)\(", cod)
                    and re.search(r"\b(?:4326|4218)\b", cod) and "sf_use_s2(" not in cod):
                problemas.append(f"T3.3: un bloque de R del módulo {k} mide sobre lon/lat sin decir el motor (sf_use_s2)")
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
            if enl == {EX["nc"]["ruta"]}:
                # Carolina del Norte viene en un paquete: lleva la licencia del paquete, no la atribución a terceros.
                if _html.escape(_LIC_NC["licencia"], quote=False) not in nota or _LIC_NC["paquete"] not in nota:
                    problemas.append(f"T3.3: la nota del módulo {k} no dice de qué paquete sale nc ni con qué licencia")
            elif FRASE_TERCEROS not in nota:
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
    # Los ejercicios dicen de qué archivos salen: cada archivo de su enunciado está en `entrega/datos/` y lo enlaza
    # la línea de datos que el ejercicio lleva.
    mods = _modulos_de(doc)
    m12 = mods[-1] if mods else ""
    for k in range(1, N_EJERCICIOS + 1):
        i = m12.find(f'<span class="ejercicio-numero">{k}.</span>')
        j = m12.find('<div class="ejercicio-acciones">', i)
        cuerpo = m12[i:j] if 0 <= i < j else ""
        nombrados = set(re.findall(r"<code>([a-z0-9_]+\.(?:gpkg|csv|gal))</code>", cuerpo))
        enlazados = set(re.findall(r'href="\.\./entrega/datos/([^"]+)"', cuerpo))
        if not enlazados:
            problemas.append(f"T3.3: el ejercicio {k} no dice de qué archivo sale, con su enlace de descarga")
        for f in nombrados - enlazados:
            problemas.append(f"T3.3: el enunciado del ejercicio {k} nombra {f} y no lo enlaza")
        for f in enlazados:
            if not (RAIZ / "entrega" / "datos" / f).is_file():
                problemas.append(f"T3.3: el ejercicio {k} enlaza {f}, que no existe")
    # El recuadro del entorno: una vez, en el módulo 1, con todo lo nuevo y nada de lo que ya instala el capítulo 1.
    if doc.count('id="entorno-cap3"') != 1:
        problemas.append("T3.3: el recuadro «Lo que este capítulo añade al entorno» no está una sola vez")
    elif mods:
        i = mods[0].find('id="entorno-cap3"')
        caja = mods[0][i:mods[0].find("</div>", i)] if i >= 0 else ""
        r, py = entorno_nuevo(doc)
        # Se mira en las ÓRDENES del recuadro (el vector de R y la línea de pip), no en toda la caja: la frase de arriba
        # también nombra los paquetes, y una orden que se quedara corta pasaría por buena.
        orden_r = re.search(r'<code class="language-r arranque">(.*?)</code>', caja, re.S)
        orden_pip = re.search(r'<code class="language-bash">(.*?)</code>', caja, re.S)
        orden_r, orden_pip = (orden_r.group(1) if orden_r else ""), (orden_pip.group(1) if orden_pip else "")
        for x in r:
            if f'"{x}"' not in orden_r:
                problemas.append(f"T3.3: el recuadro del entorno no instala {x}, que cargan los bloques")
        for x in py:
            if not re.search(r"\b" + re.escape(x) + r"\b", orden_pip):
                problemas.append(f"T3.3: el recuadro del entorno no instala {x}, que importan los bloques")
        # R3 · V-01, aparte de la derivación de arriba: si un bloque de Python dibuja, la orden de pip del recuadro (o la
        # del capítulo 1) nombra matplotlib. Mira los bloques con su propia expresión y no con la lista `py`.
        dibuja = any(leng == "python" and _DIBUJA_PY.search(_sin_comentarios(cod))
                     for m_ in mods for _, leng, cod in _bloques_de(m_))
        if dibuja and not re.search(r"\bmatplotlib\b", orden_pip) and "matplotlib" not in lo_que_instala_el_cap1()[1]:
            problemas.append("V-01: un bloque de Python dibuja (`.plot(`, pyplot) y ni el recuadro del entorno ni el del "
                             "capítulo 1 instalan matplotlib: `ImportError` al ejecutarlo en un entorno limpio")
        if "@@" in caja:
            problemas.append("T3.3: el recuadro del entorno conserva una marca sin completar")
    return problemas


# La crónica de producción, fuera de lo que el estudiante lee: la prosa sin comentarios ni código, los atributos que
# se leen y las cadenas del JavaScript. Las palabras son las del capítulo 2 y las que este capítulo retiró en R3.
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
# R5 · T5.1: LAS GUARDAS DEL QUIZ
#
# Lee las autoevaluaciones ya barajadas y pintadas (las cifras resueltas contra el
# JSON) y comprueba lo que no se ve pregunta a pregunta:
#   · cada pregunta declara `modulo`, coincide con TEMAS_QUIZ, su tema está en la
#     pregunta y en la prosa de ese módulo, y lo que se lee al fallarla manda sobre
#     todo a ese módulo («módulos por repasar»);
#   · el quiz final cubre todos los módulos de contenido;
#   · la correcta no se delata por la longitud (±25 % de la mediana de las
#     incorrectas, y la más larga o la más corta en un tercio como mucho), ni por
#     la letra (núcleo), ni porque los absolutos estén solo en las falsas;
#   · las de varias respuestas llevan al menos dos ciertas y dos falsas;
#   · un `grafico` dibuja de verdad;
#   · las entradillas cuentan las preguntas y los módulos que hay;
#   · ninguna cifra escrita en QUIZ_JS, en número o en letra, salvo frases enteras
#     cuya verdad se comprueba abajo;
#   · y las cifras que las claves juntan siguen diciendo lo que la clave dice.
# =====================================================================
HOLGURA_LONGITUD = 0.25
_LITERAL_JS = re.compile(r"'(?:[^'\\\n]|\\.)*'")
_ABSOLUTO = re.compile(r"\b(?:siempre|nunca|jamás|necesariamente|ning[úu]n[oa]?s?|tod[oa]s?|cualquier"
                       r"|cualquiera|únicamente|solo|sin\s+excepción|nada)\b", re.I)
# Los dígitos que un texto del quiz puede llevar escritos: nombres y números de módulo, no medidas.
_DIGITOS_PERMITIDOS = re.compile(
    r"[Mm]ódulos? \d+(?: y \d+)?|#[0-9A-Fa-f]{6}|tmap 4 ejecuta el código antiguo")
_CIFRA_SUELTA = re.compile(r"(?<![\w-])\d[\d.,]*")
# Una cifra en letra también es una cifra. El literal que la lleva se admite solo ENTERO, tal como está escrito: un
# fragmento admitido («las tres») dejaba pasar cualquier frase que lo contuviera. Las que afirman una medida las
# comprueba `_cifras_que_sostienen_las_claves()`.
_CIFRA_EN_LETRA = re.compile(
    r"\b(?:dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|dieci\w+|veint\w+|treinta"
    r"|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|cien|ciento|\w+cientos|quinientos|mil|miles|millar(?:es)?"
    r"|mill[oó]n(?:es)?|mitad|doble|triple|tercio|cuarto|quinto)\b", re.I)
_LITERALES_CON_LETRA = frozenset((
    'Un compañero pinta la deserción con Head/tails de classInt pidiendo tres valores distintos de k, ',
    'Que sí lo ha comprobado: pidió tres valores de k y el mapa no se movió.',
    'súbitas por mil nacimientos de los condados de Carolina del Norte. Ningún condado vale exactamente ',
    'cortes y los dos programas dan la misma partición; la discrepancia del conteo venía de los empates.',
    'Particiones distintas: los dos paquetes cierran el intervalo por lados opuestos.',
    'En este dato los dos parten los valores igual; lo que separaba al conteo eran los empates. Módulo 3.',
    'con cinco clases. Un periódico lo llama «uno de los peores del país, se corte como se corte». ¿Qué le objetas?',
    'alta los cuatro coinciden solo en ',
    'Los cortes cambian con la regla: quien entra en el quinto superior puede quedar más abajo. Módulo 4.',
    'Los cinco esquemas respetan el orden de los valores; lo que cambia es dónde se corta. Módulo 4.',
    'Que con cinco clases el dato es poco fino: con más clases dejaría de pasar.',
    'Con visión normal, las dos clases más parecidas de YlOrRd distan ',
    '. Para saber si dos clases se distinguen ',
    'Miden lo mismo las tres, y difieren por el ruido de muestreo de cada escala.',
    'No es ruido de muestreo: son los mismos estudiantes en las tres, y cambia lo que se compara. ',
    ' particiones contiguas, nueve de cada diez quedan ',
    'Mira de quién habla cada mitad de la frase.',
    'sigue de la primera mitad: había que medirla.',
    ', con cinco clases, cambia el ',
    'Sí. El error típico del quinto de municipios más pequeños es ',
    ' del quinto más grande.',
    'El gráfico muestra cuántos municipios caen en cada clase en tres mapas de la misma deserción, ',
    'con cinco clases. ¿Qué lectura es correcta?',
    'Los mismos municipios, la misma variable y tres siluetas: la regla de corte decide.',
    'Que en gris sus dos lados se confunden, y que el dato pide una secuencial.',
    'Sí: en gris sus dos clases más parecidas quedan a ',
    'Son dos pruebas distintas: en gris solo queda el claro-oscuro, y RdBu cae a ',
    'Las dos, porque con más sorteos el resultado se va estabilizando.',
    'Que un percentil bajo la mitad prueba que los departamentos se trazaron a conveniencia.',
    'Estar por debajo de la mitad no prueba intención alguna. Módulo 9.',
    'Las dos relaciones se miden por separado: ninguna se obtiene de la otra. Módulo 10.',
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
    """`DATOS_CAP3.a.b[0].c`, leído de D."""
    m = re.fullmatch(r"DATOS_CAP3((?:\.\w+|\[\d+\])+)", ruta.strip())
    if not m:
        raise ValueError(ruta)
    o = D
    for clave, indice in re.findall(r"\.(\w+)|\[(\d+)\]", m.group(1)):
        o = o[clave] if clave else o[int(indice)]
    return o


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
        m = re.fullmatch(r"mil3\(([\w.\[\]]+)\)", t)
        if m:
            fuera.append(ent(_dato_js(m.group(1))))
            continue
        m = re.fullmatch(r"([\w.\[\]]+)\.toLowerCase\(\)", t)
        if m:
            fuera.append(str(_dato_js(m.group(1))).lower())
            continue
        v = _dato_js(t)
        if isinstance(v, (dict, list, bool)):
            raise ValueError(t)
        fuera.append(v if isinstance(v, str) else str(int(v)) if float(v).is_integer() else repr(float(v)))
    return _plano("".join(fuera))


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
                                     "literales, DATOS_CAP3, n5(), mil3() y toLowerCase()")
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

    m1, m2, m3, m4, m5, m7 = D["m1"], D["m2"], D["m3"], D["m4"], D["m5"], D["m7"]
    m8, m9, m10, m11 = D["m8"], D["m9"], D["m10"], D["m11"]
    rej = m1["rejilla"]
    def tam(e):
        return next(r["tam"] for r in rej if r["esquema"] == e and r["k"] == m4["k"])
    exige_q(lambda: rej[30]["esquema"] == "headtails" and rej[30]["k"] == m4["k"] and rej[30]["n_clases"] != m4["k"]
            and next(x["n_distintos"] for x in m1["distintos_por_esquema"] if x["esquema"] == "headtails") == 1,
            "de la trampa del módulo 1 dice que Head/tails da un solo mapa con toda k")
    exige_q(lambda: m3["tasa"]["n_empatados"] == 0 and m3["tasa"]["n_cambian"] == 0 and m3["python"]["n_cambian"] > 0,
            "de la trampa del módulo 3 dice que sin empates R y Python dan la misma partición")
    alta = m4["n_en_clase_alta"]
    exige_q(lambda: m4["estables_por_clase"][4] == 1 and max(alta) > 100 * m4["estables_por_clase"][4]
            and min(alta) < max(alta) and len(alta) == 4 and alta[1] == max(alta),
            "de la trampa del módulo 4 dice que la clase alta cambia mucho de tamaño y casi nadie coincide en ella")
    yl, bl = m5["paletas"][0], m5["paletas"][1]
    exige_q(lambda: (yl["id"], bl["id"], yl["simulaciones"][0]["tipo"]) == ("YlOrRd", "Blues", "deuteranopia")
            and yl["simulaciones"][0]["caida_pct"] > 2 * bl["simulaciones"][0]["caida_pct"]
            and yl["simulaciones"][0]["dpar"] > bl["simulaciones"][0]["dpar"],
            "de la trampa del módulo 5 dice que YlOrRd pierde más que Blues y aun así le queda más")
    pals = m5["paletas"]
    exige_q(lambda: [p["id"] for p in pals] == ["YlOrRd", "Blues", "RdYlGn", "Spectral", "RdBu", "Set1", "Dark2"]
            and pals[1]["gris"]["dpar"] > 3 * max(pals[4]["gris"]["dpar"], pals[5]["gris"]["dpar"], pals[6]["gris"]["dpar"])
            and pals[5]["dpar_normal"] > pals[1]["dpar_normal"] and pals[1]["tipo"] == "secuencial"
            and pals[5]["tipo"] == "cualitativo"
            and all(pals[4]["simulaciones"][j]["dpar"] == max(p["simulaciones"][j]["dpar"] for p in pals)
                    for j in (0, 1)),
            "de la paleta en gris del módulo 5 dice que Blues aguanta y RdBu y las cualitativas no")
    ma = m1["n_config_respetan_k"]
    exige_q(lambda: m1["n_distintos_respetan_k"] == ma and m3["n_empatados"] > 0,
            "de las decisiones que mueven unidades dice que k y el paquete con empates mueven clases")
    q = m2["tamano"]["quintiles"]
    exige_q(lambda: q[0]["ee"] > 2 * q[-1]["ee"] and len(q) == 5 and m2["tamano"]["bajos"]["n_pocos"] > 0
            and m2["tamano"]["bajos_ruido"]["distancia_min"] > 4 * m2["tamano"]["bajos_ruido"]["ee_max"],
            "del módulo 2 dice que el error cae con el tamaño y que no todo extremo pequeño es ruido")
    ta = {e: tam(e) for e in ("fisher", "quantile", "equal")}
    exige_q(lambda: max(ta["quantile"]) - min(ta["quantile"]) < 0.1 * min(ta["quantile"])
            and sum(ta["equal"][:2]) > 0.9 * sum(ta["equal"]) and sum(ta["fisher"][:2]) < 0.9 * sum(ta["fisher"])
            and max(ta["fisher"]) - min(ta["fisher"]) > min(ta["fisher"]),
            "del gráfico del módulo 4 dice que B son cuantiles, C intervalos iguales y A otra cosa")
    t6 = D["m6"]["codigo_tmap3"]
    exige_q(lambda: t6["corre"] and t6["n_mensajes"] > 0 and "v3" in t6["primer_aviso"],
            "de tmap dice que el código antiguo corre y avisa")
    pn = m7["prepare_contiguo"]["none"]
    exige_q(lambda: pn[4]["itermax"] == 200 and pn[4]["corr"] > 0.999 and pn[4]["peor_razon_pct"] < 10
            and pn[4]["peor"].startswith("Archipiélago de San Andrés"),
            "del cartograma contiguo dice que con correlación casi uno San Andrés sigue lejos de su área")
    exige_q(lambda: m7["cartogramas"][2]["corr"] < 0.9 and m7["cartogramas"][2]["id"] == "cont",
            "de las alternativas al coropleto dice que el contiguo por defecto no es exacto")
    exige_q(lambda: m8["n_rep"] > 10 * m8["n_rep_30"] and m8["forma"]["ee_max"] < m8["forma_30"]["ee_min"],
            "de la escala del módulo 8 dice que el error de la media baja al sortear más")
    exige_q(lambda: m8["r_municipio"] < m8["r_individuo"] < m8["r_departamento"],
            "de la escalera dice que agregar no sube la correlación por sí mismo")
    exige_q(lambda: m10["r_municipio_ponderado"] > max(m8["r_individuo"], m8["r_departamento"],
                                                       m8["mecanismo"]["departamentos"]["r_entre"]),
            "de la escalera dice que contando por estudiantes la cifra municipal es la más alta")
    exige_q(lambda: m9["sin_ponderar"]["real_desviaciones"] > 2,
            "de la zonificación dice que sin ponderar el trazado real deja de ser uno más")
    exige_q(lambda: m9["contiguas"]["min"] < m9["r_real"] < m9["contiguas"]["max"]
            and m9["contiguas"]["q95"] - m9["contiguas"]["q05"] > 0.2 and m9["contiguas"]["n_por_encima"] > 0
            and m9["contiguas"]["percentil_real"] < 50,
            "del módulo 9 dice que el trazado mueve mucho la correlación y el real es uno más")
    exige_q(lambda: m10["r_individuo"] > 0 and m10["r_departamento"] > m10["r_individuo"],
            "de la falacia dice que la conclusión es cierta aquí aunque no se deduzca")
    est = m11["estrato"]
    exige_q(lambda: est["barrido"][0]["lo"] < 0 < est["barrido"][0]["hi"] and est["barrido"][5]["umbral"] == 1000
            and abs(est["barrido"][5]["r"] - est["r_umbral_1000"]) < 1e-9 and est["r_sin_umbral"] < 0 < est["r_ponderada"]
            and abs(est["r_individuo"] - est["r_ponderada"]) > 0.2 and est["r_individuo"] > 0,
            "del estrato dice que las tres cuentas municipales no coinciden entre sí ni con los estudiantes")
    sp = m11["sin_poligono"]
    exige_q(lambda: sp["pct_cohorte"] < 0.1 and sp["desvio_departamental"] < 0.01
            and 0 < sp["n_estudiantes_perdidos_escalera"] <= sp["n_estudiantes"],
            "del módulo 11 dice que los sin polígono pesan poco en la cifra")
    return fallos


def _en_escalera(quices: dict) -> list[str]:
    """Las autoevaluaciones cuyas claves de una sola respuesta salen en orden seguido, hacia arriba o hacia abajo."""
    malas = []
    for clave, pregs in quices.items():
        pos = [next((i for i, (_, ok) in enumerate(p["opciones"]) if ok), -1) for p in pregs if p["tipo"] != "multiple"]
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
            manda: dict[int, int] = {}
            for texto in _al_fallar(p):
                for g in re.findall(r"módulos?\s+(\d+(?:\s+y\s+\d+)?)", texto, re.I):
                    for k in re.findall(r"\d+", g):
                        manda[int(k)] = manda.get(int(k), 0) + 1
            # En una de varias respuestas cada opción remite al módulo donde está lo que dice, así que basta con que
            # la frase de fallo nombre el módulo que declara; en las demás, ese módulo ha de ser el que más se nombra.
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
            if p["tipo"] == "grafico" and not re.search(r"\bdibujar\s*:", p["bloque"]):
                problemas.append(f"T5.1: {ref} es de tipo «grafico» y no trae `dibujar`: el motor no pinta ningún gráfico")
            ops = p["opciones"]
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

    # --- cobertura: el cuestionario final toca los once módulos de contenido -----
    final = {p["modulo"] for p in quices.get("cap3-quiz", [])}
    if final != set(range(1, _N_CONTENIDO + 1)):
        problemas.append(f"T5.1: el cuestionario final cubre los módulos {sorted(final)} y los de contenido son del 1 "
                         f"al {_N_CONTENIDO}")

    # --- las entradillas: cuántas preguntas y de qué módulos ---------------
    for clave, k in MODULO_QUIZ.items():
        pregs = quices.get(clave, [])
        cubre = _tramos(p["modulo"] for p in pregs) if pregs else ""
        cuerpo = mods[k - 1] if len(mods) >= k else ""
        m = re.search(rf'<div class="quiz" data-quiz="{clave}">\s*<h4>(.*?)</h4>.*?<p[^>]*>(.*?)</p>', cuerpo, re.S)
        if not m:
            problemas.append(f"T5.1: no encuentro la entradilla de «{clave}» en el módulo {k}")
            continue
        anuncio = _plano(m.group(2))
        dichas = [int(w) if w.isdigit() else {v: q for q, v in _EN_LETRA.items()}.get(w.lower(), -1)
                  for w in re.findall(r"\b(\d+|[a-záéíóú]+)\s+(?:preguntas|trampas)\b", anuncio, re.I)
                  if w.isdigit() or w.lower() in _EN_LETRA.values()]
        if not dichas or any(x != len(pregs) for x in dichas):
            problemas.append(f"T5.1: el módulo {k} anuncia {dichas or 'sin número'} preguntas y «{clave}» tiene {len(pregs)}")
        if f"módulos {cubre}" not in anuncio:
            problemas.append(f"T5.1: la entradilla de «{clave}» no dice qué módulos cubre, que son {cubre}: «{anuncio}»")

    # --- ninguna cifra escrita en QUIZ_JS -----------------------------------
    js = "\n".join(l for l in QUIZ_JS.splitlines() if not l.lstrip().startswith("//"))
    cuerpos = [js[js.index("[", m.end() - 1):_fin(js, js.index("[", m.end() - 1))]
               for m in re.finditer(r"\n    AUTOEVALUACIONES\['[^']+'\] = \[", js)]
    for cuerpo in cuerpos:
        for lit in _LITERAL_JS.findall(cuerpo):
            texto = lit[1:-1]
            if _CIFRA_SUELTA.search(_DIGITOS_PERMITIDOS.sub(" ", texto)):
                problemas.append(f"T5.1: un texto del quiz lleva una cifra escrita a mano: «{texto[:80]}»")
            hallada = None if texto in _LITERALES_CON_LETRA else _CIFRA_EN_LETRA.search(texto)
            if hallada:
                problemas.append(f"T5.1: un texto del quiz lleva la cifra en letra «{hallada.group(0)}» fuera de las "
                                 f"frases comprobadas: «{texto[:80]}»")
        sin_lit = _LITERAL_JS.sub("''", cuerpo)
        sin_lit = re.sub(r"\b(?:modulo|alto|tolerancia):\s*[\d.e-]+|\[\d+\]|,\s*\d+\)", " ", sin_lit)
        for num in re.findall(r"(?<![\w.])\d[\d.]*", sin_lit):
            problemas.append(f"T5.1: el quiz calcula o escribe el número {num} fuera de un texto")
    problemas += _cifras_que_sostienen_las_claves()
    return problemas


SEMILLA_CONOCIDA = "cap3-r5-151"


def main() -> int:
    doc = PLANTILLA.read_text(encoding="utf-8")
    print(f"\n=== ensambla_cap3.py ===\nplantilla: {len(doc)/1024:.0f} KB\n")

    # El CSS del tablero del módulo 9: la plantilla tiene un único </style>, y es el ancla.
    doc = sustituye(doc, "  </style>\n", CSS_GERRY + "  </style>\n", "estilos del tablero del gerrymandering")
    doc = sustituye(doc, "<title>Plantilla de capítulo — Estadística Espacial</title>",
                    "<title>Capítulo 3 · Cartografía estadística y el MAUP — "
                    "Estadística Espacial</title>", "título")
    doc = sustituye(doc, "PLANTILLA BASE •\n              5 MÓDULOS DE DEMOSTRACIÓN • UNBOSQUE 2026-II",
                    "CAPÍTULO 3 • CARTOGRAFÍA ESTADÍSTICA Y EL MAUP •\n"
                    f"              SEMANA {D['meta']['semana']} • UNBOSQUE 2026-II",
                    "subtítulo de la cabecera")
    doc = sustituye(doc, "Estadística Espacial (20929) • Plantilla de\n          capítulo • UnBosque 2026-II",
                    "Estadística Espacial (20929) • Capítulo 3 de 10 •\n"
                    f"          Semana {D['meta']['semana']} • UnBosque 2026-II", "pie")

    doc = reemplaza_region(doc, "    const courseData = {", "\n    };\n", COURSE_DATA,
                           "courseData + DATOS_CAP3", max_lineas=20)

    doc = reemplaza_region(
        doc,
        "  <!-- ============================================================ -->\n"
        "  <!-- MÓDULO 1 · Cajas y tipografía",
        "\n  <script>", MODULOS.lstrip("\n") + "\n  <script>",
        "los doce módulos", max_lineas=600)

    vieja = [l for l in doc.splitlines() if l.startswith("    GEOMAPAS['demo-mapa'] =")]
    if len(vieja) != 1:
        sys.exit(f"PARADO: {len(vieja)} registros de GEOMAPAS['demo-mapa'], se esperaba 1")
    doc = sustituye(doc, vieja[0], GEOMAPAS_JS.rstrip("\n"), "los nueve .geomapa")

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
        SIMULADORES_JS + "\n" + CABLEADO_JS
        + "\n    // ================================================================\n"
          "    // Autoevaluación de demostración: una pregunta de cada tipo\n",
        "los simuladores de demostración", max_lineas=140, min_lineas=100)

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

    # El cableado del capítulo, enganchado al ciclo de carga de módulo,
    # justo donde el banco de pruebas engancha el suyo.
    doc = sustituye(doc, "        iniciarGeomapas();\n",
                    "        iniciarGeomapas();\n        cablearCap3();\n",
                    "la llamada a cablearCap3()")

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    # El orden de las opciones se decide en `baraja_opciones.py`, y es la
    # corrección del 2026-09-02: escritas de una en una, las 51 preguntas de
    # los cinco capítulos tenían la correcta la PRIMERA, y el motor no baraja.
    doc = baraja_repartida(doc, "cap3", semilla_conocida=SEMILLA_CONOCIDA, donde="ensambla_cap3.py",
                           reparte=_buen_reparto)
    doc = completa_entorno(doc)

    doc = aplica_boton(doc, PUBLICADO, RAIZ, "franja")
    # Capa de fuentes (R4 · T4.2): el texto de las <cite class="cita"> y las listas de fuentes de cada módulo los
    # escribe genera_referencias.py desde la instantánea de Zotero. Nadie los teclea; audita_citas.py (F02)
    # comprueba que no se desfasen.
    doc = genera_referencias.genera(doc, *genera_referencias.carga_biblioteca())
    DESTINO.write_text(doc, encoding="utf-8")

    # --- El recuento, contado y no recordado --------------------------
    marcado = doc[:doc.rindex("\n  <script>")]
    mods = doc.count('<template id="module-')
    sims = marcado.count('data-simulador="')
    mapas = marcado.count('data-geomapa="cap3-')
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

    problemas = []
    problemas += guardas_de_t33(doc)
    problemas += guardas_de_t34(doc)
    problemas += guardas_del_quiz(doc)
    if mods != 12:
        problemas.append(f"módulos: {mods} (se esperan 12)")
    problemas += guardas_de_t52(doc)
    if ejercicios != 10 or N_EJERCICIOS != 10:
        problemas.append(f"ejercicios: {ejercicios} (se esperan 10)")
    if quices != len(TEMAS_QUIZ):
        problemas.append(f"autoevaluaciones: {quices} (se esperan {len(TEMAS_QUIZ)})")
    if bl_r != bl_py:
        problemas.append(f"R y Python descuadrados: {bl_r} y {bl_py}")
    if lienzos != con_alt:
        problemas.append(f"lienzos sin aria-label: {lienzos - con_alt}")
    # NI EL TÍTULO COMO ETIQUETA, NI UNA LECTURA QUE NO LO DESCRIBA (M9). Tener
    # `aria-label` no basta: hasta el 2026-10-27 los nueve lo tenían, y era el
    # título. Se mira el marcado tal como lo escribe `sim()`, y se exige que
    # lo cubra entero: un simulador con lectura que la expresión no reconozca
    # también para, porque sería uno que esta guarda no está mirando. El
    # tablero del gerrymandering no tiene lienzo y su lectura ya se anunciaba:
    # es la única que se cuenta aparte.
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
    _con_lectura = marcado.count('class="simulador-lectura"') - marcado.count('<div class="gerry">')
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
    # LOS MAPAS DONDE EL ÁREA ES EL DATO VAN SIN SILUETA (R2, T2.1, 2026-11-17).
    # El motor traza una silueta en tinta alrededor de los coropletos; en un
    # cartograma ese filo cambia el área que el lector compara, que es justo lo
    # que el mapa mide. Se comprueba en el registro que sale publicado, no en la
    # intención: una vez ya se publicaron con halo.
    for _ident in ("cap3-carto-ncont", "cap3-carto-dorling", "cap3-carto-cont"):
        _reg = re.search(r"GEOMAPAS\['" + re.escape(_ident) + r"'\] = \{.*", doc)
        if not _reg or "silueta: false" not in _reg.group(0):
            problemas.append(f"{_ident}: el área es el dato y el registro no apaga la silueta (`silueta: false`)")
    # «DESCRIBIR EL MAPA» (2026-11-02). Cada mapa que el documento usa trae
    # su descripción —los conmutables, una por estado—, y lo que esas frases
    # afirman de la forma se comprueba contra el dato.
    problemas += revisa_textos(marcado, GEOMAPAS_JS, DESCRIPCIONES)
    problemas += guardas_de_las_descripciones()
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
    if problemas:
        print("\n  PROBLEMAS:")
        for p in problemas:
            print(f"   - {p}")
        return 1
    print("\n  Capítulo 3 ensamblado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
