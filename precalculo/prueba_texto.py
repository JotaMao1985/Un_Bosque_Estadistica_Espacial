#!/usr/bin/env python3
"""
prueba_texto.py — le inyecta defectos al auditor de prosa y exige que los cace

Material de Estadística Espacial 2026-II (20929). T0.5.

POR QUÉ EXISTE. **Un auditor que sale limpio no demuestra nada por sí
solo.** Es la lección que costó cara en Muestreo y que en Diseño de
Experimentos se pagó otra vez: hasta que se construyó este arnés, cinco
auditores de prosa retiraban las fórmulas de KaTeX ANTES de extraer los
números, de modo que **ninguna cifra escrita dentro de una fórmula se
auditaba jamás**. Los cinco informaban «limpio». Entre el 18 % y el 29 %
de los decimales publicados vivían en ese punto ciego.

Un auditor sin arnés no es un auditor verificado: es un auditor cuyo
silencio no se ha interrogado.

Y la lección hermana: **la prueba de una prueba también hay que
probarla.** Cada tanda empieza con un CONTROL sin inyectar nada y exige
que el auditor informe limpio; si el control fallara, cualquier «acierto»
posterior sería falso. Y termina con otro control, para descartar que el
propio arnés haya dejado el capítulo tocado.

CÓMO FUNCIONA. Copia el capítulo, le aplica una sustitución de texto que
introduce un defecto concreto, ejecuta el auditor contra la copia y
comprueba que devuelve código distinto de cero. **El capítulo publicado
no se toca nunca**: el auditor se ejecuta con su variable de entorno
apuntando a la copia, y al final se comprueba byte a byte que el original
sigue igual.

LAS FAMILIAS DE DEFECTO. Cada una imita un fallo que ya ocurrió de verdad
en este proyecto o en los anteriores, que es lo que las hace algo más que
una colección de casos bonitos:

   1. cifra inventada DENTRO de una fórmula de KaTeX   ← el punto ciego
   2. cifra inventada en el texto corrido
   3. cifra inventada en la solución de un ejercicio
   4. un tema del temario que desaparece
   5. una fuente citada que desaparece
   6. un <canvas> que se queda sin aria-label
   7. un enlace local que no resuelve
   8. el marcador del quiz aplanado DENTRO del resumen  ← la regresión que
      en DOE vivió del capítulo 6 al 8 sin que la viera nadie
   9. un CORTE DE CLASE del .geomapa cambiado           ← propia de este curso
  10. el `n` declarado del .geomapa deja de cuadrar con su geometría
  11. una tilde convertida en bytes crudos <c3><b3>     ← propia, T0.5
      o en el escape <U+00F3> de R                     ← propia, T3.3
  12. una afirmación que el capítulo no puede dejar de decir
  13. una cifra de la tabla de discrepancias declaradas

Las 9 y 10 no existían en Diseño de Experimentos porque allí no hay
mapas. Son el punto ciego nuevo de este curso: los cortes de clase, la
leyenda y la geometría viven en JSON dentro del `<script>`, y el auditor
de prosa corta el documento antes de ahí. En T0.3 ya se cobró una pieza
—la leyenda que no se repintaba— con el componente pareciendo perfecto.

La 11 tampoco: se encontró en T0.5 sobre un JSON YA PUBLICADO de T0.4.

**LO QUE ESTE ARNÉS NO PUEDE PROBAR TODAVÍA, dicho en voz alta.** La
comprobación «el capítulo enlaza con el resto del sitio» se ARMA SOLA en
cuanto aparece un `index.html` u otro capítulo al lado, y hoy no hay
ninguno: el sitio es de la Fase 7. Se verificó a mano —creando un hermano
de mentira, el auditor falla— pero no tiene inyección permanente, porque
fabricar un archivo hermano no cabe en un arnés que sustituye texto sin
tocar el proyecto. **Su inyección entra en T7.1**, donde quitar el enlace
del capítulo será una sustitución de texto como las demás. Lo que sí se
inyecta desde ya es un enlace local ROTO, que ejercita la otra rama.

**CADA CIFRA INYECTADA TIENE QUE SER NUEVA.** Si el valor falso ya existe
en el archivo, el auditor lo encuentra en el precálculo y no falla — y el
arnés registraría un «no detectado» que no es del auditor sino del
diseño de la prueba. Se comprueba antes de inyectar.

Uso:  python3 precalculo/prueba_texto.py
Devuelve 1 si algún defecto pasa inadvertido.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent
PROYECTO = RAIZ.parent
SALIDAS = RAIZ / "salidas"

# (auditor, variable de entorno, carpeta, archivo)
SUJETOS = {
    "demo": ("audita_texto_demo.py", "DEMO_HTML",
             PROYECTO / "Htmls_Espacial", "prueba-auditoria.html"),
    "cap1": ("audita_texto_cap1.py", "CAP1_HTML",
             PROYECTO / "Htmls_Espacial", "capitulo-1-datos-espaciales.html"),
    "cap2": ("audita_texto_cap2.py", "CAP2_HTML",
             PROYECTO / "Htmls_Espacial", "capitulo-2-crs-georreferenciacion.html"),
    "cap3": ("audita_texto_cap3.py", "CAP3_HTML",
             PROYECTO / "Htmls_Espacial", "capitulo-3-cartografia-maup.html"),
    "cap4": ("audita_texto_cap4.py", "CAP4_HTML",
             PROYECTO / "Htmls_Espacial", "capitulo-4-patrones-puntuales.html"),
    "cap5": ("audita_texto_cap5.py", "CAP5_HTML",
             PROYECTO / "Htmls_Espacial", "capitulo-5-intensidad-nucleos.html"),
    "cap6": ("audita_texto_cap6.py", "CAP6_HTML",
             PROYECTO / "Htmls_Espacial", "capitulo-6-pesos-espaciales.html"),
    "cap7": ("audita_texto_cap7.py", "CAP7_HTML",
             PROYECTO / "Htmls_Espacial", "capitulo-7-autocorrelacion.html"),
    # El PRIMER taller que entra aquí, y conviene decir que el Taller 1 NO
    # está: `audita_texto_taller1.py` existe y corre en `audita_todo.sh`,
    # pero ninguna de sus comprobaciones se ha visto fallar nunca. Está
    # anotado en el §0 del PLAN_Taller_2_Cap_4.md.
    "taller2": ("audita_texto_taller2.py", "TALLER2_HTML",
                PROYECTO / "Htmls_Espacial", "taller-2-cap-4.html"),
    "apendicea": ("audita_texto_apendicea.py", "APENDICEA_HTML",
                  PROYECTO / "Htmls_Espacial", "apendice-a-densidad.html"),
}


def defectos_demo() -> list[tuple[str, str, str]]:
    """Los defectos del fixture, construidos DESDE el precálculo.

    No se escriben a mano por la misma razón que las cifras del capítulo:
    si el precálculo cambia, una lista escrita a mano deja de encontrar su
    texto y el arnés informa «no detectado» cuando en realidad no llegó a
    inyectar nada. Aquí el texto que se busca se construye con las mismas
    cifras que usó el ensamblador.
    """
    D = json.loads((SALIDAS / "demo_auditoria.json").read_text(encoding="utf-8"))
    M = json.loads((SALIDAS / "demo_auditoria_mapa.json").read_text(encoding="utf-8"))
    esc, des, ven, cli, col, nc = (D["escala"], D["desercion"], D["ventanas"],
                                   D["clima"], D["columbus"], D["nc"])

    def f(x, d=5):
        return f"{float(x):.{d}f}"

    def perturba(x, d=5):
        """Cambia el ÚLTIMO decimal. Cinco decimales es la regla de
        publicación de T0.5; con menos, el índice de comparaciones absorbe
        la perturbación, y eso está medido en mide_punto_ciego.py."""
        s = f(x, d)
        ult = s[-1]
        return s[:-1] + ("1" if ult != "1" else "2")

    return [
        # --- 1. Dentro de una fórmula de KaTeX. El punto ciego. --------
        ("cifra inventada DENTRO de una fórmula de KaTeX",
         f"E[I] = {f(des['moran_esperado'], 6)}",
         f"E[I] = {perturba(des['moran_esperado'], 6)}"),
        ("otra cifra inventada dentro de KaTeX (la intensidad urbana)",
         f"= {f(ven['lambda_urbana'])}\n        \\ \\text{{sedes/km}}",
         f"= {perturba(ven['lambda_urbana'])}\n        \\ \\text{{sedes/km}}"),

        # --- 2. Texto corrido -----------------------------------------
        ("cifra inventada en el texto corrido (la caída del I de Moran)",
         f"<strong>{f(esc['caida_pct'])}&nbsp;%</strong>",
         f"<strong>{perturba(esc['caida_pct'])}&nbsp;%</strong>"),
        ("cifra inventada en el texto corrido (el gradiente térmico)",
         f"<strong>{f(cli['gradiente'])}&nbsp;°C",
         f"<strong>{perturba(cli['gradiente'])}&nbsp;°C"),

        # --- 3. Solución de un ejercicio ------------------------------
        ("cifra inventada en la solución de un ejercicio",
         f"<strong>{f(des['recorrido_en_sd'])} desviaciones típicas.</strong>",
         f"<strong>{perturba(des['recorrido_en_sd'])} desviaciones típicas.</strong>"),

        # --- 13. La tabla de discrepancias declaradas -----------------
        ("una cifra de la tabla de discrepancias declaradas",
         f"Municipal: {f(esc['moran_municipal'])} · departamental",
         f"Municipal: {perturba(esc['moran_municipal'])} · departamental"),

        # --- 4. El temario --------------------------------------------
        ("se cae un tema del temario (zero.policy)",
         "zero.policy", "cualquier.cosa"),
        ("se cae un tema del temario (Fisher-Jenks)",
         "Fisher-Jenks", "Otro método"),

        # --- 5. Una fuente --------------------------------------------
        ("se cae la fuente de los límites administrativos (geoBoundaries)",
         "geoBoundaries", "Alguien"),
        ("se cae el texto guía (Pebesma)",
         "Pebesma", "Alguien"),

        # --- 12. Una afirmación que no se puede perder ----------------
        ("se cae la afirmación de que la unidad de análisis es una decisión",
         "decisión de modelado", "cuestión de estilo"),

        # --- 6. Accesibilidad -----------------------------------------
        ("un canvas se queda sin aria-label",
         'aria-label="Serie simulada con tendencia y ruido ajustables"',
         'data-etiqueta="Serie simulada con tendencia y ruido ajustables"'),

        # --- 8. El marcador del quiz, aplanado dentro del resumen -----
        # Marcado válido, equilibrado, con las siete clases presentes y la
        # consola limpia: el motor arranca cada pasada con
        # `resumen.innerHTML = ''`, así que el contador acaba escribiendo
        # en un nodo desconectado. El estudiante no ve NUNCA el contador en
        # vivo ni puede repetir el quiz sin recargar.
        ("el marcador del quiz vuelve a caer DENTRO del resumen",
         '        <div class="quiz-resumen" role="status" hidden></div>\n'
         '        <div class="quiz-marcador">\n'
         '          <span class="quiz-conteo"></span>\n',
         '        <div class="quiz-resumen" hidden>\n'
         '          <p class="quiz-marcador"></p>\n'
         '          <span class="quiz-conteo"></span>\n'),

        # --- 7. Un enlace local que no resuelve -----------------------
        ("un enlace local apunta a un archivo que no existe",
         'href="prueba-geomapa.html"', 'href="prueba-geomapas.html"'),

        # --- 9. Un corte de clase del .geomapa ------------------------
        # El punto ciego propio de este curso. Un corte cambiado no rompe
        # NADA: el mapa se pinta igual de bonito y la leyenda rotula unas
        # clases que ya no son las que R calculó.
        #
        # El texto que se busca se SERIALIZA igual que lo serializó el
        # ensamblador (`json.dumps` con sus separadores por defecto) en vez
        # de escribirse a ojo. La primera versión ponía `"cortes":[…]` sin
        # el espacio y no encontraba nada: el arnés informaba «no
        # detectado» cuando en realidad no había llegado a inyectar. Un
        # fallo de la prueba disfrazado de fallo del auditor es lo peor
        # que le puede pasar a un arnés.
        ("un CORTE DE CLASE del .geomapa deja de ser el que calculó R",
         '"cortes": ' + json.dumps(M["cortes"])[:40],
         '"cortes": ' + json.dumps([M["cortes"][0],
                                    round(float(M["cortes"][1]) + 0.137, 10)]
                                   + M["cortes"][2:])[:40]),

        # --- 10. El n declarado del mapa ------------------------------
        ("el n declarado del .geomapa deja de cuadrar con su geometría",
         f'"n": {M["n"]}, "geom"', f'"n": {int(M["n"]) + 1}, "geom"'),

        # --- 11. Una tilde convertida en bytes crudos -----------------
        # Exactamente lo que jsonlite escribe —sin fallar— cuando R arranca
        # fuera de UTF-8. Encontrado en T0.5 sobre saber11_20224_cifras.json,
        # que ya estaba publicado desde T0.4.
        ("una tilde del mapa sale como bytes crudos <c3><b3>",
         '"titulo": "Deserción escolar',
         '"titulo": "Deserci<c3><b3>n escolar'),
        # LA OTRA FORMA, y la que no cazaba nadie hasta T3.3: la notación
        # `<U+00F3>` con que R imprime lo que su regional no representa.
        # Es peor que la anterior porque NO SE VE: tiene forma de etiqueta,
        # así que el navegador se la traga y la letra desaparece sin más.
        # Los capítulos 2 y 3 se publicaron así.
        ("una tilde del mapa sale como escape de R <U+00F3>",
         '"leyenda": "deserci',
         '"leyenda": "deserci<U+00F3>'),

        # --- Segunda tanda: mecanismos que la primera dejó sin probar ---
        #
        # No están aquí para redondear el marcador. Están porque la
        # primera tanda dejó 62 de 76 comprobaciones **sin haberse visto
        # fallar nunca**, y una comprobación que no ha fallado nunca puede
        # estar bien escrita o ser incapaz de fallar: desde fuera se ven
        # igual. Cada una de éstas ataca un CAMINO DE CÓDIGO distinto, no
        # otra instancia del mismo.
        ("un canvas pierde su role=\"img\"",
         '<canvas aria-label="Función de autocorrelación de la serie elegida" role="img">',
         '<canvas aria-label="Función de autocorrelación de la serie elegida">'),
        ("un desplegable pierde su aria-expanded",
         'class="ejercicio-boton" aria-expanded="false" aria-controls="demo-e1-pista"',
         'class="ejercicio-boton" aria-controls="demo-e1-pista"'),
        ("se cae el <caption> de las tablas",
         "<caption>", "<p class=\"sin-caption\">"),
        ("se cae el scope de las cabeceras de columna",
         'scope="col"', 'class="col"'),
        ("se cae el role=tablist de las pestañas de código",
         'role="tablist"', 'data-rol="tablist"'),
        ("el .geomapa se queda sin su modo declarado",
         '"modo": "poligonos"', '"tipo": "poligonos"'),
        ("el .geomapa se queda sin tabla de respaldo",
         "      tabla: function (d) {", "      _tabla: function (d) {"),
        ("el .geomapa se queda sin etiqueta accesible",
         "      etiqueta: 'Coropleto", "      _etiqueta: 'Coropleto"),
        ("se cae la declaración de que los cortes los calcula classInt",
         "classInt", "algún paquete"),
        ("el documento deja de declarar su codificación",
         'charset="UTF-8"', 'charset="ISO-8859-1"'),
        ("aparece un carácter de reemplazo U+FFFD",
         "La deserción escolar del MEN", "La deserci�n escolar del MEN"),
        ("una plantilla de módulo se queda sin cerrar",
         '<template id="module-6">', '<template id="module-6"><template id="module-6b">'),
        ("se cae una orden de LaTeX que el capítulo debe usar",
         "\\hat", "\\widehat" + "X"),
        ("se cae un símbolo que el capítulo debe conservar (λ)",
         "λ", "@LAMBDA@"),

        # --- Tercera tanda: los cinco mecanismos que seguían sin una
        # sola instancia probada. Salieron de clasificar por familias las
        # comprobaciones que el arnés nunca había visto fallar; sin esa
        # cuenta, «31 de 31» habría tapado que cinco caminos de código no
        # se habían ejercitado jamás.
        ("un contenedor .geomapa se queda sin su registro",
         'data-geomapa="demo-mapa"', 'data-geomapa="demo-mapa-2"'),
        ("el .geomapa se queda sin cortes de clase",
         '"cortes": ' + json.dumps(M["cortes"]), '"_cortes": ' + json.dumps(M["cortes"])),
        ("la geometría del .geomapa se sale del presupuesto",
         '"geom": [', '"relleno": "' + "x" * 130_000 + '", "geom": ['),
        ("el capítulo se sale del presupuesto de peso",
         "</body>", "<!--" + "y" * 320_000 + "-->\n</body>"),
        ("el capítulo se queda sin bloque de autoevaluación",
         '<div class="quiz" data-quiz="demo">', '<div class="cuestionario" data-quiz="demo">'),
    ]


def defectos_cap1() -> list[tuple[str, str, str]]:
    """Los defectos del capítulo 1, construidos DESDE su precálculo.

    Cubre las trece familias del fixture y estrena CUATRO propias del
    capítulo, todas alrededor de la marca de un mapa de puntos:

     14. `marcas_tipo` desaparece  → el navegador tendría que ADIVINAR si
         trece enteros son categorías o una escala, y adivinar bien casi
         siempre es el modo de fallo de este proyecto;
     15. `niveles` desaparece      → un mapa que colorea por categoría sin
         decir cuáles son sus categorías;
     16. un código de marca se sale del rango de niveles;
     17. deja de haber una marca por punto.

    Y una familia que aquí NO se puede probar y se dice en voz alta: el
    capítulo 1 no tiene enlaces LOCALES —todas sus referencias son
    externas—, así que la comprobación de enlaces rotos no tiene sujeto.
    Callarlo la convertiría en una comprobación imaginaria, que sobre el
    informe se lee igual que una que sí corrió.
    """
    D = json.loads((SALIDAS / "cap1_datos.json").read_text(encoding="utf-8"))
    M = json.loads((SALIDAS / "cap1_mapas.json").read_text(encoding="utf-8"))
    S = json.loads((SALIDAS / "cap1_soluciones.json").read_text(encoding="utf-8"))
    sn, tb, es = D["snow"], D["tobler"], D["escala"]
    ir, cv, ag = D["inferencia_real"], D["cv_espacial"], D["agregacion"]

    def f(x, d=5):
        return f"{float(x):.{d}f}"

    def perturba(x, d=5):
        s = f(x, d)
        return s[:-1] + ("1" if s[-1] != "1" else "2")

    return [
        # --- 1. Dentro de una fórmula de KaTeX. El punto ciego. --------
        ("cifra inventada DENTRO de una fórmula de KaTeX",
         f"E[I] = {f(tb['ideam']['esperado'], 6)}",
         f"E[I] = {perturba(tb['ideam']['esperado'], 6)}"),
        # --- 2. En el texto corrido -----------------------------------
        ("la cifra estrella del capítulo, cambiada en la prosa",
         f"{f(sn['pct_mas_cerca_broad'])}&nbsp;%",
         f"{perturba(sn['pct_mas_cerca_broad'])}&nbsp;%"),
        ("el factor del error estándar por bloques, cambiado",
         f"<strong>{f(ir['factor'])}</strong>",
         f"<strong>{perturba(ir['factor'])}</strong>"),
        ("la caída del I de Moran al agregar, cambiada",
         f"{f(es['caida_pct'])}&nbsp;%",
         f"{perturba(es['caida_pct'])}&nbsp;%"),
        ("la inflación del RMSE de la CV aleatoria, cambiada",
         f"{f(cv['inflacion_pct'])}&nbsp;%",
         f"{perturba(cv['inflacion_pct'])}&nbsp;%"),
        ("la subida de la correlación al agregar, cambiada",
         f"{f(ag['subida_pct'])}&nbsp;%",
         f"{perturba(ag['subida_pct'])}&nbsp;%"),
        # --- 3. En la solución de un ejercicio ------------------------
        ("una cifra de la solución del ejercicio 1",
         f"<td>{f(S['e1']['solucion']['factor_suyas'])}</td>",
         f"<td>{perturba(S['e1']['solucion']['factor_suyas'])}</td>"),
        ("una cifra de la solución del ejercicio 3",
         f"<td>{f(S['e3']['solucion']['n_eff'])}</td>",
         f"<td>{perturba(S['e3']['solucion']['n_eff'])}</td>"),
        # Las cifras que la segunda vuelta de T1.2 añadió a la LECTURA del
        # ejercicio 3: el jackknife por departamento y los residuos de la altitud.
        ("el techo sin el departamento que voltea la respuesta, cambiado en la lectura",
         f"a {f(S['e3']['solucion']['jackknife']['maximo']['techo'])} sin ",
         f"a {perturba(S['e3']['solucion']['jackknife']['maximo']['techo'])} sin "),
        ("la caída de la correlación con los residuos, cambiada en la lectura",
         f"un {f(S['e3']['solucion']['residuos']['caida_rho_pct'])}",
         f"un {perturba(S['e3']['solucion']['residuos']['caida_rho_pct'])}"),
        ("el techo de los residuos, cambiado en la tabla",
         f"<td>{f(S['e3']['solucion']['residuos']['techo'])}</td>",
         f"<td>{perturba(S['e3']['solucion']['residuos']['techo'])}</td>"),
        # --- 4. Un tema del temario que desaparece --------------------
        ("el capítulo deja de hablar de estacionariedad",
         "estacionariedad", "invariancia-en-el-espacio", True),
        ("el capítulo deja de hablar del MAUP",
         "MAUP", "problema-de-la-unidad", True),
        ("el capítulo deja de nombrar classInt",
         "classInt", "cortesDeClase", True),
        # --- 5. Una fuente que desaparece -----------------------------
        ("desaparece la cita a Cressie", "Cressie", "Un autor", True),
        ("desaparece la cita al IDEAM", "IDEAM", "la agencia", True),
        # --- 6. Accesibilidad -----------------------------------------
        ("un <canvas> se queda sin aria-label",
         'aria-label="Ataques y muertes diarias', 'data-label="Ataques y muertes diarias'),
        ("el marcador del quiz se aplana dentro del resumen",
         '<div class="quiz-resumen" role="status" hidden></div>\n        <div class="quiz-marcador">',
         '<div class="quiz-resumen" role="status" hidden>\n        <div class="quiz-marcador">'),
        # --- 9 y 10. El .geomapa --------------------------------------
        ("un corte de clase del mapa de nc cambia",
         f'"cortes": [0, {M["nc"]["cortes"][1]}',
         f'"cortes": [0, {M["nc"]["cortes"][1] + 0.011}'),
        # El valor es de R, pero de OTRO mapa: lo que se compara es la lista.
        ("el mapa de nc lleva un corte del mapa de la deserción",
         f'"cortes": [0, {M["nc"]["cortes"][1]}',
         f'"cortes": [0, {M["desercion"]["cortes"][0]}'),
        ("un corte de clase del mapa de la deserción cambia",
         f'"cortes": [{M["desercion"]["cortes"][0]}, {M["desercion"]["cortes"][1]}',
         f'"cortes": [{M["desercion"]["cortes"][0]}, {M["desercion"]["cortes"][1] + 0.017}'),
        ("el n declarado del mapa de Snow deja de cuadrar con su geometría",
         f'"q": 4096, "n": {sn["n_muertes"]}, "pts"',
         f'"q": 4096, "n": {sn["n_muertes"] - 3}, "pts"'),
        # --- 11. La codificación --------------------------------------
        ("una tilde se convierte en bytes crudos",
         "Deserción escolar", "Deserci<c3><b3>n escolar"),
        # --- 12. Una afirmación que no puede desaparecer --------------
        # La inyección va contra la FRASE del módulo 7, no contra el «no
        # siempre» suelto. Con el adverbio a secas la prueba era frágil por
        # los dos lados: sustituía la primera aparición fuera cual fuera, y
        # su veneno («casi siempre») es una expresión corriente que cualquier
        # párrafo nuevo podía estrenar — y la estrenó el módulo 2 al explicar
        # el soporte. Aquí el veneno INVIERTE la afirmación en vez de
        # reescribir una palabra, que además es lo que dice el nombre de la
        # prueba.
        ("el capítulo deja de decir que agregar no siempre infla",
         "agregar no siempre infla", "agregar siempre infla"),
        ("el capítulo vuelve a dar por bueno el signo del estrato",
         "no que le dé la vuelta", "y además le da la vuelta"),
        ("el capítulo deja de declarar la frontera con el capítulo 10",
         "es del capítulo 10", "se ve más adelante"),
        ("el capítulo deja de advertir que la CV por bloques no es la buena siempre",
         "no es «la buena» siempre", "es la recomendada"),
        # --- 14 a 17. LAS NUEVAS: la marca de un mapa de puntos -------
        ("el mapa de Snow deja de declarar de qué tipo es su marca",
         '"marcas_tipo": "categoria"', '"marcas_tipo_": "categoria"'),
        ("el mapa de Snow se queda sin los niveles de su marca categórica",
         '"niveles": ["Oxford Market"', '"niveles_": ["Oxford Market"'),
        ("un código de marca se sale del rango de niveles",
         '"marcas": [7, 6, 10, 10', '"marcas": [77, 6, 10, 10'),
        ("deja de haber una marca por punto (se pierde una del IDEAM)",
         '"marcas": [26.1, 19.6,', '"marcas": [19.6,'),
        # --- 7. Un enlace local que no resuelve ------------------------
        # El capítulo no tiene enlaces LOCALES hoy —el sitio es de la Fase
        # 7—, así que la comprobación no tiene sujeto y el auditor lo dice
        # en voz alta. Aquí se le fabrica uno: se convierte una referencia
        # externa en un enlace local a un archivo que no existe. Sin esto,
        # la rama `rotos` del auditor no se habría ejercitado NUNCA, y es
        # la que va a importar en cuanto haya diez capítulos enlazándose.
        ("un enlace local apunta a un archivo que no existe",
         'href="https://r-spatial.org/book/"', 'href="capitulo-99-inexistente.html"'),
        # --- Peso ------------------------------------------------------
        ("el capítulo se pasa del presupuesto de peso",
         "</body>", "<!--" + "y" * 320_000 + "-->\n</body>"),
        # El SEGUNDO quiz, a propósito: la versión anterior del auditor
        # miraba solo el primero y este defecto pasaba inadvertido.
        ("el bloque de la autoevaluación final se queda sin marcador",
         '<div class="quiz" data-quiz="cap1">', '<div class="cuestionario" data-quiz="cap1">'),
        ("el bloque de la diagnóstica de entrada se queda sin marcador",
         '<div class="quiz" data-quiz="cap1-diagnostica">',
         '<div class="cuestionario" data-quiz="cap1-diagnostica">'),
        # --- LO QUE EL MÓDULO 5 NO PUEDE VOLVER A DECIR (R1, 2026-11-14).
        # Cuatro frases falsas que el módulo enseñó hasta esa ronda, y que
        # vuelven con todas las cifras en regla porque ninguna es una cifra.
        # La tercera entra por el JavaScript —la lectura del simulador—, que
        # es por donde la extracción de prosa no mira.
        ("el módulo 5 vuelve a decir que la fórmula supone equicorrelación",
         "<strong>es una identidad</strong>", "<strong>supone equicorrelación</strong>"),
        ("la fórmula de n_eff se rebaja a orden de magnitud",
         "<strong>La fórmula es para la media, y solo para ella.</strong>",
         "<strong>La fórmula sirve como orden de magnitud.</strong>"),
        ("vuelve un rho medido sobre el mapa, por la lectura del simulador",
         "['el rho medio que corresponde a ese '", "['el rho medido en el mapa, y no ese '"),
        ("vuelve el título con la cifra escrita a mano",
         "<h3>Qué cuenta el tamaño efectivo</h3>", "<h3>De dónde sale ese resultado</h3>"),
        # El ejercicio 3 dejó de estar exento de estas guardas en T1.2: su
        # enunciado y su lectura son ahora las dos puertas por las que el
        # planteamiento viejo —un rho sacado de un correlograma y «la
        # fórmula de equicorrelación»— puede volver.
        ("la lectura del ejercicio 3 vuelve a hablar de la fórmula de equicorrelación",
         "No sale de medir correlaciones: se despeja de",
         "Sale de la fórmula de equicorrelación: se despeja de"),
        ("el enunciado del ejercicio 3 vuelve a pedir un rho estimado con el correlograma",
         "¿Qué correlación media entre pares corresponde a esa varianza?",
         "¿Cuál es el rho estimado con el correlograma por bandas?"),
        # --- LO QUE LOS MÓDULOS 2, 6 Y 10 Y LA Q4 NO PUEDEN VOLVER A DECIR
        # (R1 · T1.4, 2026-11-16). Una inyección por frase retirada; la de
        # la Q4 entra por el JavaScript del cuestionario.
        # R2 · T2.3 (ronda 2): la respuesta de los pinos y el rótulo de su rectángulo.
        ("la respuesta de los pinos vuelve a atribuir el cambio de λ̂ a que la ventana se fije antes de mirar",
         "y se fija antes de mirarlos. Como",
         "y se fija antes de mirar, y por eso cambiarla cambia la intensidad. Como"),
        ("el rectángulo de los pinos vuelve a rotularse como ventana",
         "etiqueta: PUESTO1(pinosVentana === 'caja') + PINOS1_NOMBRE[pinosVentana]",
         "etiqueta: 'ventana: ' + PINOS1_NOMBRE[pinosVentana]"),
        ("el módulo 2 vuelve a decir que el perímetro urbano es un recorte",
         "Con ese criterio valen las dos que se acaban de",
         "Con ese criterio el perímetro urbano no es una ventana sino un recorte, y las dos de"),
        ("la nota del módulo 2 vuelve a oponer ventana y recorte",
         "las dos ventanas son válidas, y",
         "una es la de una ventana y la otra la de un recorte, y"),
        ("el módulo 6 vuelve a poner al browniano como proceso sin varianza finita",
         "pero no al revés. Un ejemplo",
         "y un proceso puede ser intrínseco sin tener varianza finita. Un ejemplo"),
        ("el módulo 6 vuelve a decir «el movimiento browniano lo es»",
         "pero no al revés. Un ejemplo",
         "pero no al revés —el movimiento browniano lo es—. Un ejemplo"),
        # --- R4 · T4.2, tramo A (2026-11-23): lo que el corpus contradice.
        # Una inyección por frase retirada, y una por la que la sustituye.
        ("el módulo 1 vuelve a dar a Snow por «la primera vez»",
         "una de ellas —si un puñado",
         "la primera vez que alguien contestó una de ellas —si un puñado"),
        ("el módulo 1 vuelve a decir que dibujar los muertos «no era un método»",
         "El dibujo llega después, y no como",
         "Snow hace algo que entonces no era un método, y no como"),
        ("el módulo 1 vuelve a decir que Snow no tenía con qué demostrarlo",
         "Snow sospecha del agua de la bomba de Broad",
         "Snow sospecha del agua, no tiene con qué demostrarlo, y mira la bomba de Broad"),
        ("el módulo 3 vuelve a negar que la corrección de borde sea un ajuste empírico",
         "viene la necesidad de corregir",
         "y no de ningún ajuste empírico, viene la corrección"),
        ("el módulo 3 deja de decir que la corrección de borde es un ajuste empírico",
         "es un ajuste empírico, y no se generaliza",
         "se deduce del borde, y se generaliza"),
        ("el módulo 3 vuelve a atribuir la aproximación normal a la prueba de Clark-Evans",
         "pero es la aproximación que usa <code>clarkevans.test</code>",
         "pero es la aproximación que usa la prueba de Clark-Evans"),
        ("el módulo 6 vuelve a decir que la intrínseca es «más usada»",
         "más débil, y por eso más general",
         "más débil, y por eso más usada"),
        # --- R4 · T4.2, tramo A, ronda 2 (2026-11-24): lo que la prosa
        # atribuía de más a la obra citada, una inyección por frase.
        ("el módulo 1 vuelve a poner en Snow «poco más de un mes»",
         "muertes de cólera en seis semanas", "muertes de cólera en poco más de un mes"),
        ("el módulo 3 vuelve a atribuir a Baddeley que el ojo juzga mal «¿está agrupado?»",
         "no se contesta mirando. <span",
         "no se contesta mirando: el ojo la juzga mal, y hace falta un análisis objetivo. <span"),
        ("el módulo 3 vuelve a meter el nombre de Slivnyak dentro de lo citado",
         "con el nombre de <strong>teorema de Slivnyak</strong>.",
         "y es el <strong>teorema de Slivnyak</strong>, que el capítulo 4 enuncia en su módulo 7."),
        ("el módulo 4 vuelve a decir «casi siempre falso»",
         "a menudo no es realista", "es casi siempre falso"),
        ("el módulo 6 vuelve a decir que la intrínseca no pide nada del proceso",
         "Pide dos cosas: que la media sea la misma",
         "No pide nada del proceso en sí. Pide dos cosas: que la media sea la misma"),
        ("el módulo 6 vuelve a llamar a la realización única el problema fundamental de la disciplina",
         "es un problema de fondo, no una limitación",
         "es el problema fundamental de la disciplina, no una limitación"),
        # R4 · T4.2, tramo B: el texto de partida de estos dos cambió (la frase
        # del diseño lleva ahora sus citas); el defecto inyectado es el mismo.
        ("el módulo 10 vuelve a decir que la media muestral estima la poblacional, y punto",
         "iguales, cada observación entra con un peso.",
         "iguales, da igual: la media muestral estima la media poblacional, y punto."),
        ("el módulo 10 vuelve a describir Horvitz–Thompson como una media ponderada",
         "iguales, cada observación entra con un peso.",
         "iguales, basta ponderar cada observación por la inversa de su probabilidad."),
        # --- R4 · T4.2, tramo B (2026-11-23): módulos 3 y 7 a 12. Una
        # inyección por frase retirada y una por la que la sustituye.
        ("el módulo 3 da la regularidad de las células por repulsión, sin el aviso del tamaño",
         "puede ser solo un artefacto de ese tamaño",
         "es la prueba de que las células se repelen"),
        ("el módulo 7 vuelve a llamar «efecto Gehlke–Biehl» a lo que hace agregar",
         "<h3>Por qué sube al agregar: lo que el promedio le hace al ruido</h3>",
         "<h3>Por qué sube al agregar: el efecto Gehlke–Biehl</h3>"),
        ("el módulo 7 pierde el porqué de que agregar suba la correlación",
         "<h3>Por qué sube al agregar: lo que el promedio le hace al ruido</h3>",
         "<h3>Lo que el promedio le hace al ruido</h3>"),
        ("el módulo 7 vuelve a dar por falsa la versión corta del MAUP",
         "se hace más fuerte»— no es una ley: describe",
         "se hace más fuerte»— es falsa: describe"),
        ("el módulo 7 deja de decir que la versión corta no es una ley",
         "no es una ley: describe lo que pasa de ordinario",
         "es lo que pasa de ordinario"),
        ("el módulo 8 vuelve a decir que R y Python llaman a la misma biblioteca, sin más",
         "<strong>¿Llaman R y Python a la misma biblioteca? Depende de las coordenadas.</strong>",
         "<strong>R y Python dan lo mismo porque están llamando <em>a la misma biblioteca</em>.</strong>"),
        ("el cuestionario vuelve a decir que son las MISMAS bibliotecas, sin más",
         "GDAL y GEOS son las mismas bibliotecas en los dos lenguajes, no una por lenguaje.",
         "Son las MISMAS bibliotecas: R y Python las llaman a las dos."),
        ("el módulo 8 vuelve a contar tres bibliotecas de sistema",
         "<h3>Las bibliotecas de sistema, que son",
         "<h3>Las tres bibliotecas de sistema, que son"),
        ("el módulo 8 deja de decir que con longitud y latitud sf opera con s2",
         "con s2geometry, que trabaja sobre la esfera",
         "con GEOS, igual que en el plano"),
        ("el módulo 9 vuelve a decir que sf se comió a sp por una decisión de diseño",
         "se hizo para suceder y reemplazar a",
         "es la decisión de diseño que hizo que se comiera a"),
        ("el módulo 10 vuelve a decir que la validación cruzada aleatoria miente, sin el «puede»",
         "la validación cruzada aleatoria puede mentir</strong>",
         "la validación cruzada aleatoria miente</strong>"),
        ("el módulo 10 vuelve a decir por qué se puso cada estación donde está",
         "El dato no dice que las estaciones se sortearan",
         "La red se ubicó donde había cómo llegar y a quién servir"),
        ("el glosario vuelve a dar sección a una obra sin ejemplar",
         '"guia": "Cressie §1.1"', '"guia": "Bivand §1.2"'),
        # --- R4 · T4.2, tramo B, ronda 2 (2026-11-24): una inyección por
        # atribución retirada tras la verificación y la ayuda de los paquetes.
        ("el módulo 12 vuelve a decir que Tobler digitalizó el plano de Snow",
         "digitalizado por <strong>Dodson</strong> (NCGIA, 1992) y tomado de",
         "digitalizado por <strong>Dodson</strong> y <strong>Tobler</strong> (NCGIA, 1992), de"),
        ("el módulo 7 vuelve a decir que la zonificación no cambia el tamaño",
         "al formar las unidades de otra manera, con otra forma, a la",
         "al cambiar la forma de las unidades sin cambiar su tamaño, a la"),
        ("el módulo 8 vuelve a atribuir el orden de los capítulos a Pebesma §10.2",
         "Son los mismos tres grupos en que", "Es también el orden de los capítulos en que"),
        ("el módulo 10 vuelve a definir la validación espacial como reparto por bloques",
         "Aquí se toma como una forma de validación cruzada espacial.",
         "Repartir así es una forma de validación cruzada espacial."),
        ("el módulo 10 vuelve a dar garantía a la validación aleatoria",
         "Esa respuesta tiene respaldo, pero en un caso que no es el de esta red.",
         "Garantía, solo la tiene en un caso que no es el de esta red."),
        ("el módulo 10 vuelve a llamar vieja a la controversia",
         "hay una controversia en la teoría clásica del muestreo",
         "hay una controversia vieja en la teoría clásica del muestreo"),
        ("el glosario vuelve a remitir la matriz de pesos a Pebesma §14.5",
         '"guia": "Moraga §5.1"', '"guia": "Pebesma §14.5"'),
        # --- R4, ronda 3 (V5, 2026-11-24). Las PROHIBIDAS de R4 cazaban solo la
        # frase vieja literal: volver a decir lo retirado con otras palabras
        # pasaba limpio. Se anclaron a la atribución o a la afirmación falsa, y
        # aquí va una paráfrasis por guarda tocada. Todas entran por el mismo
        # sitio, el párrafo que abre el módulo 1 tras la diagnóstica.
        ("paráfrasis: la validación aleatoria «siempre miente»",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>La validación cruzada aleatoria siempre miente. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: la validación «al azar» miente",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>La validación cruzada al azar miente. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: tres bibliotecas, sin más",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>Debajo hay tres bibliotecas que hacen el trabajo pesado. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: R y Python llaman siempre a la misma biblioteca",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>R y Python llaman siempre a la misma biblioteca. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: el efecto de Gehlke y Biehl",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>Es el efecto de Gehlke y Biehl. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: la corrección de Donnelly no es un ajuste empírico",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>La corrección de Donnelly no es un ajuste empírico. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: la aproximación normal la propusieron Clark y Evans",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>La aproximación normal la propusieron Clark y Evans. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: la red del IDEAM se puso donde había carreteras",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>La red del IDEAM se puso donde había carreteras y gente a quien servir. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: la primera vez que se contestó una pregunta espacial",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>Fue la primera vez que se contestó una pregunta espacial. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: al agregar, la correlación siempre se hace más fuerte",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>Al agregar, la correlación siempre se hace más fuerte. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: Tobler digitalizó el plano",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>El plano lo digitalizó Dodson, y antes Tobler digitalizó las bombas. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: sf se comió a sp",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>Así fue como sf se comió a sp. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: la zonificación no cambia el tamaño",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>El efecto de zonificación cambia la forma de las unidades sin cambiar su tamaño. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: el reparto por bloques es la validación cruzada espacial",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>El reparto por bloques es la validación cruzada espacial. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: la aleatoria tiene garantía",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>Con una muestra sorteada, la validación aleatoria tiene garantía. Sea cual sea el resultado, el capítulo empieza igual."),
        ("paráfrasis: la independencia es casi siempre falsa",
         "<p>Sea cual sea el resultado, el capítulo empieza igual.",
         "<p>El supuesto de independencia es, en el espacio, casi siempre falso. Sea cual sea el resultado, el capítulo empieza igual."),
        ("el módulo 10 vuelve a leer el IC de la mediana como lo que movería otra semilla",
         "veces la menor, y en",
         "veces la menor —otra semilla la movería poco—, y en"),
        ("el capítulo atribuye la dispersión del variograma a que haya menos pares",
         "porque la banda mide lo que puede pasar, no lo",
         "porque hay menos pares que promediar y la banda mide lo que puede pasar, no lo"),
        ("el módulo 10 vuelve a decir que dos observaciones vecinas no están correlacionadas",
         "Y algo que sorprende: en un muestreo aleatorio simple,",
         "Y algo que sorprende: bajo este marco dos observaciones vecinas <em>no</em> están "
         "correlacionadas,"),
        ("el módulo 10 vuelve a decir que con igual probabilidad las áreas serían parecidas",
         "Esas áreas no saldrían iguales ni con un muestreo de igual probabilidad",
         "Bajo un muestreo de igual probabilidad esas áreas serían parecidas"),
        ("la Q4 recupera el distractor que era cierto",
         "'La estimación de la media se sesga cada vez más al crecer phi.'",
         "'La media está cada vez peor estimada al crecer phi.'"),
        ("la retroalimentación de la Q4 vuelve a confundir insesgada con bien estimada",
         "retro: 'No hay sesgo, con ningún phi: la",
         "retro: 'La media sigue bien estimada, con todo phi: la"),
        # --- LAS IMPRECISIONES DE R1 · T1.6 (2026-11-16). Una inyección por
        # frase retirada, por la puerta por la que estaba: la prosa, la
        # lectura de un simulador, el cuestionario, la pista o un bloque de
        # código.
        ("el módulo 1 vuelve a decir que el dato dice otra cosa",
         "El dato no permite atribuírselo:", "El dato dice otra cosa:"),
        ("la Q2 vuelve a decir que el dato contradice la retirada del mango",
         "y el dato no la sostiene: la curva", "y el dato la contradice: la curva"),
        ("el módulo 2 vuelve a escribir λ = n/|W|",
         r"$$\hat{\lambda} = \frac{n}{|W|}$$", r"$$\lambda = \frac{n}{|W|}$$"),
        ("el patrón puntual vuelve a ser «el propio conjunto de índices»",
         "que observar. Lo aleatorio es el",
         "que observar: aleatorio es el propio conjunto de índices. Lo aleatorio es el"),
        ("la formalización vuelve a poner un Z(s) en los tres tipos",
         '<p data-afirma="c1-m2-12">En los tres casos hay un dominio',
         r'<p data-afirma="c1-m2-12">En los tres casos hay un proceso \(Z(s)\) sobre un dominio'),
        ("el tipo geoestadístico vuelve a ser «dónde lo miramos»",
         "serían <strong>los valores</strong>", "sería <strong>dónde lo miramos</strong>"),
        ("el módulo 3 vuelve a decir que la agregación apenas pesa",
         "Las dos cosas tiran de",
         "La agregación de lejos apenas pesa en la cuenta. Las dos cosas tiran de"),
        ("el módulo 3 vuelve a decir que R es ciego a lo que pase más allá",
         "En un único número dos estructuras opuestas",
         "Es ciego a todo lo que pase más allá. En un único número dos estructuras opuestas"),
        ("el módulo 3 vuelve a decir que I no vale cero bajo la nula",
         "Lo que queda un poco por debajo de cero bajo esa nula es",
         "Fíjate en que I no vale cero bajo la hipótesis nula. Lo que queda por debajo es"),
        ("el módulo 3 vuelve a explicar E[I] por la diagonal excluida",
         "Y queda por debajo por el",
         "Es el artefacto de comparar cada unidad consigo misma excluida. Y queda por debajo por el"),
        ("vuelve el código muerto al bloque del correlograma",
         "\nbanda &lt;- function(lo, hi) {",
         "\nd   &lt;- as.numeric(st_distance(est)) / 1000\n\nbanda &lt;- function(lo, hi) {"),
        ("el módulo 4 vuelve a exigir que todas las correlaciones se anulen",
         "Vale 1 cuando la suma de las",
         "Vale 1 solo si todas las correlaciones se anulan, o sea, cuando la suma de las"),
        # --- R3 · T3.3: las dos frases que los paneles nuevos sustituyen, y lo
        # que las sustituye. Por la prosa del módulo 6 y la del 7.
        ("el módulo 6 vuelve a decir que con una realización solo hay una salida",
         "El primer paso es suponer que",
         "Solo hay una salida: suponer que"),
        ("el módulo 6 deja de decir que la estacionariedad no basta",
         "y hace falta, pero no basta:", "y con eso basta:", True),
        ("el módulo 7 vuelve a describir la correlación como lo que sobrevive",
         "La correlación es la covarianza dividida entre",
         "La correlación es el cociente entre lo que sobrevive y lo que había, que es la covarianza dividida "
         "entre"),
        ("el módulo 7 deja de decir que sube el valor absoluto",
         "así que sube su valor", "así que cambia de tamaño su valor", True),
        # --- R3 · T3.3, ronda 2: la ergodicidad es del proceso (🔴 de la
        # verificación), y la retroalimentación del quiz lo separa del mapa (🟡 8, C).
        ("el módulo 6 mete la región grande en la definición de ergodicidad",
         '<li><strong>Ergodicidad:</strong> <span data-afirma="c1-m6-04">que los promedios',
         '<li><strong>Ergodicidad:</strong> <span data-afirma="c1-m6-04">la ergodicidad pide que la región sea '
         'grande frente al alcance; que los promedios'),
        ("el módulo 6 presenta su proceso como no ergódico",
         '<li><strong>Ergodicidad:</strong> <span data-afirma="c1-m6-04">que los promedios',
         '<li><strong>Ergodicidad:</strong> <span data-afirma="c1-m6-04">el proceso de arriba no es ergódico; '
         'que los promedios'),
        ("el módulo 6 deja de decir que su proceso es ergódico",
         "<strong>es ergódico</strong>", "<strong>es casi ergódico</strong>"),
        ("el módulo 6 pierde el contraejemplo estacionario y no ergódico",
         "que no se acerca a la del proceso", "que se acerca a la del proceso"),
        ("el módulo 6 vuelve a meter la región en la definición",
         "no parte de la definición", "y parte de la definición"),
        ("el cierre del panel deja de decir que el proceso es ergódico",
         "es estacionario y ergódico —", "es estacionario —"),
        ("la retroalimentación del quiz vuelve a «con eso basta»",
         "Hace falta, pero no basta, y por dos razones distintas. ", "Con eso basta. "),
        ("la retroalimentación del quiz deja de separar el mapa del proceso",
         "La otra es del mapa", "Y luego"),
        # --- R3 · T3.4 (D7): la crónica de producción, una inyección por forma
        # retirada; cada una vuelve a poner la frase vieja en su sitio.
        ("el módulo 2 vuelve a contar que los cortes viajan en el JSON",
         "los calcula <code>classInt</code> en R, y son una decisión",
         "los calculó <code>classInt</code> en R y viajan en el JSON: el navegador solo pinta, y son una decisión"),
        ("el módulo 6 vuelve a «las que simula el generador»",
         "que se simularon, y de ese mismo lote", "que simula el generador, y de ese mismo lote"),
        ("el módulo 6 vuelve a decir que el generador del capítulo se detiene",
         "<strong>Cuadrarlas es parte del método:</strong>",
         "El generador del capítulo comprueba esa coherencia y se detiene:"),
        ("la nota del módulo 6 vuelve a contar la versión anterior",
         "Por qué el mapa y la curva son el mismo experimento.</strong>",
         "Por qué el mapa y la curva son ahora el mismo experimento.</strong> Hasta esta versión venían aparte."),
        ("la nota del módulo 6 vuelve a «ningún auditor de números»",
         "que comprobar los números no ve.", "que no ve ningún auditor de números."),
        ("la nota del módulo 9 vuelve a «el auditor de este capítulo»",
         "Comparar dos", "El auditor de este capítulo lleva su lista. Comparar dos"),
        ("la retroalimentación del quiz del módulo 6 vuelve al generador",
         "cambia es el reparto, y con él la pregunta. Módulo 10.'",
         "cambia es el reparto, y el generador comprueba esa coherencia y se detiene. Módulo 10.'"),
        ("una retroalimentación del módulo 6 vuelve a arreglar los rechazos con una región grande",
         "al rellenar, sigue siendo pequeña frente al alcance. Módulo 6.'",
         "al rellenar no. Lo que hace falta es una región grande frente al alcance. Módulo 6.'"),
        ("la retroalimentación del quiz del módulo 9 vuelve al auditor",
         "' se parecen mucho y no es redondeo:",
         "' se parecen mucho y no es redondeo, y el auditor del capítulo lleva la lista:"),
        ("la diagnóstica vuelve a prometer cinco minutos",
         "Ocho preguntas, sin nota.", "Ocho preguntas, cinco minutos, sin nota."),
        # Ronda 2 (V-07): las mismas frases partidas por un salto de línea, que
        # es como las escribe el ensamblador; y V-01, sf «debajo de todos».
        ("el módulo 6 vuelve a «que simula\\n el generador», partido",
         "que se simularon, y de ese mismo lote", "que simula\n        el generador, y de ese mismo lote"),
        ("la nota del módulo 6 vuelve a «son ahora\\n el mismo experimento», partido",
         "Por qué el mapa y la curva son el mismo experimento.</strong>",
         "Por qué el mapa y la curva son ahora\n          el mismo experimento.</strong>"),
        ("la diagnóstica vuelve a prometer «cinco\\n minutos», partido",
         "Ocho preguntas, sin nota.", "Ocho preguntas, cinco\n          minutos, sin nota."),
        ("el módulo 8 vuelve a poner sf debajo de todos los paquetes",
         "Por debajo de <code>sf</code> —y, a través de él",
         "Por debajo de todos los paquetes de R, y en particular de <code>sf</code> —y, a través de él"),
        ("el módulo 9 vuelve a poner sf debajo de los demás",
         "lleva el suyo, el <code>ppp</code>.",
         "lleva el suyo, el <code>ppp</code>, aunque sf está debajo de los demás."),
        ("el módulo 4 vuelve a decir que los dos están centrados en el mismo sitio",
         "Los dos comparten centro porque los dos se han construido",
         "Los dos están centrados en el mismo sitio porque los dos se han construido"),
        ("la pista del ejercicio 2 vuelve a exigir la misma media a los dos remuestreos",
         "Los dos intervalos se centran en la MISMA cifra",
         "Los dos remuestreos tienen que dar la MISMA media"),
        ("el módulo 4 vuelve a llamar honesto al intervalo por bloques",
         "El intervalo por bloques es cuatro veces más ancho",
         "El intervalo honesto es cuatro veces más ancho"),
        ("el módulo 6 vuelve a decir «declararía significativa» sin nombrar la prueba",
         ", rechaza en el", ", declararía significativa la media en el"),
        ("el módulo 7 vuelve a presentar la caída de la I como una magnitud",
         "<p>La I departamental es un <strong>", "<p>Una caída del <strong>"),
        ("vuelve la crónica de producción al módulo 7",
         "<strong>Ese barrido no es celo.</strong>",
         "<strong>Ese barrido no es celo, es una cicatriz.</strong>"),
        ("el módulo 10 vuelve a llamar real al error por bloques",
         "<p>El error al predecir en una zona no medida es un", "<p>El error real es un"),
        ("la lectura del simulador de validación vuelve a decir «el error real»",
         "'en una zona no medida el error es mayor en'", "'el error real es mayor en'"),
        ("la diagnóstica vuelve a decir «el RMSE real»",
         "el RMSE al predecir en una zona no medida es un '", "el RMSE real es un '"),
        ("la diagnóstica vuelve a callar el signo de la correlación",
         "Con datos espaciales positivamente correlacionados", "Con datos espaciales correlacionados"),
        # Y lo que las sustituye, que no puede desaparecer en silencio.
        ("el módulo 1 deja de llamar ingenuo al reparto por igual",
         "El reparto es ingenuo porque ignora dos", "El reparto es razonable aunque ignora dos"),
        ("el módulo 2 deja de decir que la intensidad es del proceso",
         "Es una propiedad del proceso y no se observa", "Es una propiedad del dato y se observa"),
        ("el módulo 2 deja de decir que lo aleatorio es el campo",
         "lo aleatorio es el propio campo", "lo aleatorio es dónde se mide el campo"),
        ("el módulo 3 deja de decir que los dos efectos pueden cancelarse",
         "pueden cancelarse en la media", "nunca se cancelan en la media"),
        ("el módulo 3 deja de decir bajo qué nula vale E[I]",
         "<strong>permutación</strong>: los mismos", "<strong>siempre</strong>: los mismos"),
        ("el módulo 4 deja de nombrar el supuesto del remuestreo por departamentos",
         "<strong>independientes entre sí</strong>", "<strong>una sola muestra</strong>"),
        ("el módulo 4 deja de decir que la media de una réplica es un estimador de razón",
         "<em>estimador de razón</em>", "<em>estimador corriente</em>"),
        ("el módulo 4 vuelve a presentar el recorrido como la incertidumbre",
         "<strong>sensibilidad a un solo departamento</strong>, no la incertidumbre",
         "<strong>incertidumbre del factor</strong>, toda la incertidumbre"),
        ("el módulo 4 deja de decir que el tamaño efectivo se conoce en orden de magnitud",
         "se conoce solo en orden de magnitud", "se conoce con cinco decimales"),
        ("el módulo 2 deja de condicionar la frase del borde a la homogeneidad",
         "Si el proceso es homogéneo, su intensidad", "En cualquier caso, su intensidad"),
        ("el módulo 3 deja de decir que −1/(n′ − 1) es la convención del programa",
         "es la convención del programa, no la media", "es la esperanza de la banda, no una media"),
        ("el módulo 7 deja de decir que la prueba departamental tiene menos potencia",
         "tiene mucha menos potencia", "tiene la misma potencia"),
        # Y lo que la segunda ronda retiró, que tampoco puede volver.
        ("el módulo 5 vuelve a decir que quitar un departamento mide la incertidumbre",
         "el módulo 4 le pone un error estándar, y es de",
         "el módulo 4 la mide quitando un departamento cada vez, y es de"),
        ("el módulo 7 vuelve a decir que las z sí se pueden comparar",
         "y es ella, con su p, la que dice", "eso sí se puede comparar, y es ella, con su p, la que dice"),
        ("el módulo 7 vuelve a decir que la I varía N veces más",
         "la desviación estándar de la I bajo la nula con", "la I varía 6.3 veces más bajo la nula con"),
        ("el módulo 3 vuelve a dar −1/(n′ − 1) como la referencia de la banda",
         "así que la esperanza por permutación de la", "y la referencia de esa banda es la de la"),
        ("el módulo 2 vuelve a decir sin condición que la intensidad no se entera del borde",
         "Si el proceso es homogéneo, su intensidad",
         "La intensidad del proceso no se entera del borde. Si el proceso es homogéneo, su intensidad"),
        ("el módulo 4 vuelve a hacer del desvío la razón de centrar el intervalo",
         "El intervalo se centra en la media muestral porque ésa es la estimación",
         "El desvío es la razón de que el intervalo se centre en la media muestral, que es la estimación"),
        ("el enunciado del ejercicio 2 vuelve a llamar honesto al intervalo por bloques",
         "descartaría y el de bloques no", "descartaría y el honesto no"),
        ("el módulo 6 deja de nombrar la prueba",
         r"bilateral y con \(\alpha", r"de una cola y con \(\alpha"),
        ("el módulo 7 deja de decir que la z sitúa cada I en su propia nula",
         "sitúa cada I en su propia nula", "sitúa las dos I en una escala común"),
        ("el módulo 7 deja de decir que lo que crece es el valor absoluto",
         "lo único que crece es el valor", "lo que crece es el valor"),
        # Y las afirmaciones nuevas, que no pueden desaparecer en silencio.
        ("el módulo 2 deja de decir que el factor mide la inhomogeneidad",
         "<em>inhomogeneidad</em> del patrón", "<em>diferencia</em> del patrón"),
        ("la intrínseca pierde su condición de media",
         "que la media sea la misma", "que el proceso sea el mismo"),
        ("el módulo 6 deja de decir contra qué referencia se compara el variograma",
         "promediada sobre esos mismos pares", "evaluada en esa misma clase"),
        ("el módulo 10 deja de decir cuándo es insesgada la media sin ponderar",
         "solo es insesgada cuando todas las probabilidades son iguales",
         "es insesgada con cualquier diseño probabilístico"),
        ("el módulo 10 se queda sin la referencia de puntos uniformes",
         "de manera uniforme sobre el país", "con la densidad de la red sobre el país"),
        # --- R2 · T2.4: las tres gráficas nuevas. Lo que su prosa no puede
        # dejar de decir, y las dos frases falsas que invitan a escribir.
        ("el módulo 1 deja de decir lo que la nula no controla",
         "La nula no sabe cuánta gente vivía en cada tramo", "La nula ya cuenta con la gente de cada tramo"),
        ("el módulo 1 deja de dar el valor p como cota",
         "Se da como cota y no como cero:", "Se da tal cual:"),
        ("el módulo 1 pasa a dar un valor p de cero",
         "Se da como cota y no como cero:", "Se da como cota y no como cero, aunque el valor p es cero:"),
        ("el módulo 3 deja de decir que la envolvente es puntual",
         "cada banda tiene su propio", "las siete bandas comparten un"),
        ("el módulo 3 pasa a llamar global a la envolvente",
         "<strong>envolvente de permutación</strong>", "<strong>envolvente global de permutación</strong>"),
        ("el módulo 3 deja de decir que la última banda no se distingue del azar",
         "ya no se distingue de un reparto al azar", "todavía se distingue de un reparto al azar"),
        ("el módulo 3 deja de comentar la banda negativa",
         "se parecen menos que dos tomadas al azar", "se parecen igual que dos tomadas así"),
        ("el módulo 4 confunde el recuento de los cien con la cobertura",
         "recuento no es la cobertura del módulo", "recuento es la cobertura del módulo"),
        ("el módulo 4 deja de decir que lo que falla es el error estándar",
         "Lo que estaba mal era el largo del segmento", "Lo que estaba mal era la media"),
        # --- R2 · T2.4, segunda ronda.
        ("el módulo 1 deja de decir que la parte de calle depende del marco",
         "depende de hasta dónde llega el plano", "es una propiedad del brote"),
        ("el módulo 1 deja de decir que el rechazo no cambia con el marco",
         "Lo que no cambia con el marco es el rechazo", "Con el marco cambia también el rechazo"),
        ("el módulo 3 deja de decir que hay parejas más allá del eje",
         "km y la red no.", "km, como la red."),
        ("el módulo 3 deja de decir que tiene que haber bandas negativas",
         "tiene que haber bandas negativas", "puede haber bandas negativas"),
        ("el módulo 4 deja de distinguir los dos cocientes",
         "Ese cociente no es el", "Ese cociente es el"),
        ("el módulo 1 vuelve a decir que la calle explica una parte pequeña",
         "Es algo más que", "Explica una parte de la concentración, y es una parte pequeña: es algo más que"),
        ("el módulo 1 vuelve a llamar exacta a la conclusión",
         "Permite concluir una cosa:", "Permite concluir una cosa, y es exacta:"),
        ("el módulo 3 vuelve a decir que la banda negativa es obligada en parte",
         "y que la haya es obligado.", "y en parte es obligado."),
        ("el módulo 1 vuelve a escribir p < 1/(B + 1)",
         r"\(p \le 1/(B + 1)", r"\(p &lt; 1/(B + 1)"),
        ("la lectura del histograma vuelve a escribir el valor p con «<»",
         "['valor p', '≤ '", "['valor p', '< '"),
        ("el módulo 1 vuelve a decir que la binomial descansa en la independencia",
         "No se publica porque un valor p tan extremo solo valdría si el modelo",
         "No se publica porque descansa entera en que las muertes sean independientes, y solo valdría si el modelo"),
        ("el módulo 1 deja de decir que la binomial es la fórmula de la misma nula",
         "que es la fórmula de esta misma", "que es otra"),
        ("el módulo 3 vuelve a llamar centro de la franja a E[I]",
         "es la media de esas I, E[I] bajo", "es su centro, E[I] bajo"),
        # --- R3 · T3.2: la notación (D6). Una inyección por forma retirada,
        # por la puerta por la que estaba: la prosa, la deducción, el
        # cuestionario o el glosario.
        ("D6: la matriz de pesos vuelve a escribirse sin negrita",
         r"y la matriz de pesos \(\mathbf{W}\)", r"y la matriz de pesos \(W\)"),
        ("D6: la fila de ρ del glosario vuelve a ser solo el SAR",
         '"nombre": "Sin marca, este capítulo no la usa',
         '"nombre": "Coeficiente de retardo espacial (SAR)", "antes": "Sin marca, este capítulo no la usa'),
        ("D6: vuelve «el I de Moran»",
         "La I de Moran pasa de", "El I de Moran pasa de"),
        ("D6: el variograma vuelve a contar en rezagos",
         r"en la clase \(k\) promedia", r"en el rezago \(k\) promedia"),
        ("D6: la distancia al vecino vuelve a llamarse D",
         "$$P(d_i > r)", "$$P(D > r)"),
        ("D6: el conteo de Clark-Evans vuelve a ser N(A)",
         r"$$N(B) \sim", r"$$N(A) \sim"),
        ("D6: el dominio vuelve a convertirse en la ventana",
         "que caen en la región observada, la", r"dentro de \(D\) —que aquí es fijo: la"),
        ("D6: el correlograma vuelve a leerse como la caída de una correlación",
         "distancia, como decae el parecido que el correlograma",
         "distancia, como en el correlograma del módulo 3; el parecido que el correlograma"),
        ("D6: la matriz de correlaciones vuelve a ser la R de Clark-Evans",
         r"^\top \mathbf{R}\,", r"^\top R\,"),
        # Ronda 2: «el I» sin «de Moran» detrás, y la fila de ρ que niega.
        ("D6: vuelve «este I de Moran»",
         "La I de Moran pasa de", "Este I de Moran pasa de"),
        ("D6: vuelve «el I departamental»",
         "Si la I departamental", "Si el I departamental"),
        ("D6: la fila de ρ vuelve a ser el SAR, «que no es una correlación»",
         '"nombre": "Sin marca, este capítulo no la usa',
         '"nombre": "Coeficiente de retardo espacial (SAR), que no es una correlación", "antes": "Sin marca, este capítulo no la usa'),
        # --- LA COMA DECIMAL (2026-09-25), por sus cuatro puertas: el
        # capítulo tenía una en cada una. Ninguna de estas la caza
        # `cifras()`, que lee «0,02» como 0.02 y la da por buena; solo
        # `decimales_con_punto()`.
        ("vuelve una coma decimal a la prosa",
         f"inequívoca, a {f(es['z_municipal'])}",
         f"inequívoca, a {f(es['z_municipal']).replace('.', ',')}"),
        ("una fórmula vuelve a escribir la coma de LaTeX",
         r"\(\bar{\rho} = 0.01\)", r"\(\bar{\rho} = 0{,}01\)"),
        ("la leyenda de un gráfico vuelve a escribir coma",
         "const PROMETIDO = n5(1 - D1.inferencia.alfa, 2) + ' prometido';",
         "const PROMETIDO = '0,95 prometido';"),
        ("la pregunta del módulo 7 vuelve a decir que agregar «sube» la correlación",
         "Agregar no siempre refuerza la correlación: a veces la acerca",
         "Agregar no siempre sube la correlación: a veces la baja"),
        ("la lectura del módulo 7 vuelve a agrupar los millares con punto",
         r"const miles1 = x => String(Math.round(Number(x))).replace(/\B(?=(\d{3})+$)/g, '\u202f');",
         "const miles1 = x => Number(x).toLocaleString('es-CO');"),
    ]


def legitimos_cap1() -> list[tuple[str, str, str]]:
    """Frases que NO son el error y que las PROHIBIDAS no pueden bloquear.

    R4, ronda 3 (V5): tres guardas saltaban con frases inocuas. Cada entrada
    se inyecta igual que un defecto y el auditor tiene que seguir limpio.
    """
    ancla = "<p>Sea cual sea el resultado, el capítulo empieza igual."
    def uso(nombre, frase):
        return (nombre, ancla, f"<p>{frase} Sea cual sea el resultado, el capítulo empieza igual.")
    return [
        uso("«sin cambiar su tamaño», dicho de una ventana",
            "Se puede mover la ventana sin cambiar su tamaño."),
        uso("«el orden de los capítulos», dicho del curso",
            "El orden de los capítulos del curso sigue el de los tipos de dato."),
        uso("«casi siempre falso», dicho de otra cosa",
            "Que un mapa bonito sea un mapa correcto es casi siempre falso."),
        uso("«la misma biblioteca», con su condición",
            "Con el dato proyectado, R y Python llaman a la misma biblioteca."),
        uso("«puede mentir», con el «puede»",
            "La validación cruzada al azar puede mentir."),
        uso("«es un ajuste empírico», afirmado",
            "La corrección de Donnelly es un ajuste empírico."),
        uso("Gehlke y Biehl, nombrados como lectura",
            "El artículo de Gehlke y Biehl queda como lectura."),
        uso("Clark y Evans y la aproximación normal, negada",
            "Clark y Evans no pensaron su índice para una aproximación normal."),
    ]


def legitimos_cap2() -> list[tuple[str, str, str]]:
    """R4, fase 3: tres PROHIBIDAS del capítulo 2 eran tan anchas que cazaban frases correctas
    («la otra media» estadística, «sin traducción», «cualquier geocodificador»). Se anclaron a la
    frase retirada, y estas inyecciones prueban que ya no saltan."""
    ancla = "<p>Falta la tercera pieza, y es la que más silencio hace."
    def uso(nombre, frase):
        return (nombre, ancla, f"<p>{frase} Falta la tercera pieza, y es la que más silencio hace.")
    return [
        uso("«la otra media», dicho de una media estadística",
            "Ese valor, comparado con la otra media de los radios, cambia poco."),
        uso("«sin traducción», dicho de un aviso",
            "Lo dice, sin traducción, con un aviso."),
        uso("«cualquier geocodificador», sin «anunciaría»",
            "Es un error que cualquier geocodificador puede cometer."),
    ]


LEGITIMOS = {"cap1": legitimos_cap1, "cap2": legitimos_cap2}


def defectos_cap2() -> list[tuple[str, str, str]]:
    """Los defectos del capítulo 2, construidos DESDE su precálculo.

    Cubre las mismas familias que el capítulo 1 y estrena DOS que solo
    este capítulo puede probar:

     18. **el enlace local roto**, que en el capítulo 1 no tenía sujeto
         porque no había ningún hermano publicado al que enlazar. Ahora
         el capítulo 2 enlaza al 1, así que la rama que `enlaces()` tenía
         declarada como hueco por fin se ejercita — la comprobación se
         armó sola en cuanto apareció el hermano, que es exactamente para
         lo que se escribió así;
     19. **la afirmación del teorema de Tissot**, que si desaparece deja
         el capítulo diciendo que hay proyecciones perfectas.
    """
    D = json.loads((SALIDAS / "cap2_datos.json").read_text(encoding="utf-8"))
    S = json.loads((SALIDAS / "cap2_soluciones.json").read_text(encoding="utf-8"))
    el, gr, ep = D["elipsoide"], D["grados"], D["epsg"]
    md, po, ig = D["medir"], D["posicional"], D["ingenieria"]
    PT = D["proyecciones"]["tabla"]

    def f(x, d=5):
        return f"{float(x):.{d}f}"

    def perturba(x, d=5):
        s = f(x, d)
        return s[:-1] + ("1" if s[-1] != "1" else "2")

    return [
        # --- 1. Dentro de una fórmula de KaTeX. El punto ciego. --------
        # R3 de la mejora del capítulo (2026-12-08): la fórmula escribe ahora k₀, con subíndice.
        ("una cifra inventada DENTRO de una fórmula de KaTeX",
         r"k_0^2 = 0.998401", r"k_0^2 = 0.998411"),
        # --- 2. En el texto corrido -----------------------------------
        ("el desplazamiento medio del datum, cambiado en la prosa",
         f"<strong>{f(el['datum']['desp_medio_m'], 2)}</strong>",
         f"<strong>{perturba(el['datum']['desp_medio_m'], 2)}</strong>"),
        ("el exceso de área de la esfera, cambiado",
         f"<strong>{f(md['colombia']['dif_esfera_pct'])} %</strong>",
         f"<strong>{perturba(md['colombia']['dif_esfera_pct'])} %</strong>"),
        ("la razón mínima de 9377, que es k al cuadrado, cambiada",
         f"<strong>{f(ep['filas'][1]['razon_min'], 6)}</strong>",
         f"<strong>{perturba(ep['filas'][1]['razon_min'], 6)}</strong>"),
        # R3, segunda pasada (V-03): estas cifras van ahora con los decimales que sostiene su error
        # de Monte Carlo (`sesgo.mc`), y con tan pocos el índice de cifras no las distingue: las
        # caza `primer_paso()` de audita_texto_cap2.py, que las rehace desde el JSON.
        ("la tasa máxima del sesgo posicional, cambiada",
         f"<strong>{f(po['sesgo']['tasa_max_pct'], po['sesgo']['mc']['dec_tasa_max'])} %</strong>",
         f"<strong>{perturba(po['sesgo']['tasa_max_pct'], po['sesgo']['mc']['dec_tasa_max'])} %</strong>"),
        ("la correlación del sesgo con perímetro/área, cambiada",
         f"<strong>{f(po['sesgo']['corr_pearson'], po['sesgo']['mc']['dec_corr'])}</strong> (Pearson)",
         f"<strong>{perturba(po['sesgo']['corr_pearson'], po['sesgo']['mc']['dec_corr'])}</strong> (Pearson)"),
        ("el rango del factor máx/mín del sesgo, cambiado",
         f"<strong>{f(po['sesgo']['mc']['factor_rango'][1], 0)}</strong> en el 95 %",
         f"<strong>{perturba(po['sesgo']['mc']['factor_rango'][1], 0)}</strong> en el 95 %"),
        ("la tasa del estrato 5, cambiada",
         f"{f(po['por_estrato']['pct'][4], po['sesgo']['mc']['dec_estrato'])} % y "
         f"{f(po['por_estrato']['pct'][5], po['sesgo']['mc']['dec_estrato'])} %, y en ninguna",
         f"{perturba(po['por_estrato']['pct'][4], po['sesgo']['mc']['dec_estrato'])} % y "
         f"{f(po['por_estrato']['pct'][5], po['sesgo']['mc']['dec_estrato'])} %, y en ninguna"),
        ("la tasa máxima de la tabla de costes, cambiada",
         f"hasta {f(po['sesgo']['tasa_max_pct'], po['sesgo']['mc']['dec_tasa_max'])} % en",
         f"hasta {perturba(po['sesgo']['tasa_max_pct'], po['sesgo']['mc']['dec_tasa_max'])} % en"),
        ("un grado de longitud en el ecuador, cambiado",
         f"<strong>{f(gr['lon_m_elipsoide'][0], 2)}", 
         f"<strong>{perturba(gr['lon_m_elipsoide'][0], 2)}"),
        # Aquí NO se perturba el último dígito, y hay que decir por qué: el
        # valor publicado es 57.62068 y el índice guarda 57.6206792983, así
        # que un cambio en la quinta decimal cae DENTRO del punto ciego que
        # `mide_punto_ciego.py` midió en el 4,63 % con cinco decimales.
        # Ajustar el auditor hasta que este caso pase sería maquillar la
        # cobertura; lo honesto es inyectar el error que de verdad se comete
        # —una cifra mal transcrita— y dejar el límite declarado.
        ("la deformación angular máxima de Equal Earth, mal transcrita",
         f"<strong>{f(PT['omega_max_grados'][3])}°</strong>",
         f"<strong>{f(PT['omega_max_grados'][3] + 30)}°</strong>"),
        ("la mediana de la distancia al vecino más próximo, cambiada",
         f"<strong>{f(ig['geohash']['d_vecino_mediana_m'], 1)}",
         f"<strong>{perturba(ig['geohash']['d_vecino_mediana_m'], 1)}"),
        # --- 3. En la solución de un ejercicio ------------------------
        ("una cifra de la solución del ejercicio 1",
         # R5 · T5.2: el ejercicio 1 es ahora por departamento; su peor error continental en 3116.
         f"<td>{f(S['e1']['solucion']['continente']['peor_3116_pct'])}, ",
         f"<td>{perturba(S['e1']['solucion']['continente']['peor_3116_pct'])}, "),
        ("una cifra de la solución del ejercicio 5",
         f"<td>{f(S['e5']['solucion']['sigma_max_m'])}</td>",
         f"<td>{perturba(S['e5']['solucion']['sigma_max_m'])}</td>"),
        # --- 4. Un tema del temario que desaparece --------------------
        ("el capítulo deja de hablar de la indicatriz",
         "indicatriz", "figurita", True),
        ("el capítulo deja de hablar del geohash",
         "geohash", "codigo-de-celda", True),
        ("el capítulo deja de nombrar st_set_crs",
         "st_set_crs", "ponerLaEtiqueta", True),
        ("el capítulo deja de hablar de DE-9IM",
         "DE-9IM", "matriz-de-nueve", True),
        # --- 5. Una fuente que desaparece -----------------------------
        ("desaparece la cita a Snyder", "Snyder", "Un autor", True),
        ("desaparece la cita al IGAC", "IGAC", "la agencia", True),
        ("desaparece la cita al IDEAM", "IDEAM", "el instituto", True),
        # --- 6. Una afirmación que el capítulo TIENE que hacer --------
        ("desaparece el teorema de Tissot",
         "ninguna de las seis es conforme y", "todas las seis son conformes y", True),
        ("desaparece la advertencia de que el CRS mal puesto no da error",
         "no da error", "se comporta raro", True),
        # La frase cambió en la ronda 1 del capítulo (2026-12-03): quien no trunca y
        # desfigura es `sf`, no «el shapefile». Con el ancla vieja («No los trunca»)
        # la inyección no encontraba nada que cambiar.
        ("desaparece que sf desfigura los nombres y no los trunca",
         "no los trunca: los desfigura", "los acorta, y nada más", True),
        # --- 7. Accesibilidad y marcado ------------------------------
        # El ancla es la descripción del lienzo (M9, 2026-10-27): con la etiqueta
        # vieja, que era el título, la inyección no encontraba nada que cambiar.
        ("un lienzo se queda sin aria-label",
         'canvas role="img" aria-label="Gráfico de línea: los dos radios',
         'canvas role="img" data-label="Gráfico de línea: los dos radios'),
        # --- 8. La codificación --------------------------------------
        ("una tilde se rompe en bytes crudos", "Bogotá", "Bogot<c3><a1>"),
        # --- 9. EL ENLACE LOCAL ROTO, que en el cap. 1 no tenía sujeto -
        ("el enlace al capítulo 1 apunta a un archivo que no existe",
         'href="capitulo-1-datos-espaciales.html"',
         'href="capitulo-1-datos-espacialess.html"'),
        # --- LA COMA DECIMAL (2026-09-25). La primera es la que la guarda
        # del capítulo 5 no ve: un decimal seguido de una coma de
        # puntuación. La última prueba que la coma DELIBERADA del módulo 8
        # se exime por su literal y no por su sitio.
        # R3 (2026-12-08): el «0.38 y 0.72» salió del módulo 9 y el quiz lee k₀ del precálculo;
        # los dos defectos se inyectan en lo que los sustituye, con la misma forma.
        # R3, segunda pasada (V-01): la frase de Mollweide ya no lleva coma tras 1.00674.
        ("vuelve una coma decimal seguida de una coma de puntuación",
         "0.9984009, apenas", "0,9984009, apenas"),
        ("el quiz vuelve a escribir el factor de escala con coma, a mano",
         "factor de escala k₀ = '\n          + DATOS_CAP2.epsg.panel_tm.k0.e9377 + '. '",
         "factor de escala k₀ = 0,9992. '"),
        ("el JSON del precálculo vuelve a traer una coma decimal",
         '"tipo": "transversa de Mercator, k = 0.9992"',
         '"tipo": "transversa de Mercator, k = 0,9992"'),
        ("la coma deliberada del módulo 8 no exime a otra cifra",
         '"ejemplo_lon": "-69,94000"', '"ejemplo_lon": "-69,94001"'),
        # --- RONDA 2 DE LA MEJORA (las gráficas, 2026-12-07) ----------
        # Una afirmación nueva que desaparece, y una frase retirada que vuelve.
        ("desaparece que «dentro» es «contiene» al revés porque la DE-9IM no es simétrica",
         "porque la DE-9IM no es simétrica", "porque así sale", True),
        ("vuelve «los puntos son las posiciones que quedan» al mapa del redondeo",
         "Los rombos son las posiciones que quedan", "Los puntos son las posiciones que quedan"),
        # --- RONDA 3 DE LA MEJORA (arco, notación, código, crónica, 2026-12-08) ----
        ("desaparece que el geohash «es pariente del MAUP»",
         "Es pariente del MAUP", "Se parece a otra cosa", True),
        ("vuelve la crónica de producción a la prosa del módulo 9",
         "El segundo paso baja de la localidad a la sede.",
         "En la fase 0 se descubrió que el segundo paso baja de la localidad a la sede."),
        ("vuelve el tuteo a la lectura del ejercicio 1",
         # R5 · T5.2: la lectura del ejercicio 1 se rehízo por departamento; la frase tuteada se
         # inyecta en la nueva.
         "La recomendación vuelve a moverse, y por el motivo del módulo 4",
         "Y fíjate en 3857: la recomendación vuelve a moverse, y por el motivo del módulo 4", True),
        # --- RONDA 4 DE LA MEJORA (las fuentes, 2026-12-09) -----------
        # Cada frase que la lectura del corpus tumbó vuelve a su sitio, y su PROHIBIDA
        # tiene que saltar. Las anclas son texto del HTML ensamblado, fuera de las <cite>.
        ("R4 · vuelve «la definición de manual»",
         "Si se define por lo que hace", "La definición de manual, por lo que hace"),
        ("R4 · vuelve que la capa se abre «sin traducción»",
         "se abre en GeoPandas o en QGIS porque", "se abre sin traducción en GeoPandas o en QGIS porque"),
        ("R4 · vuelven «los mismos motores que usa QGIS»",
         "con GeoPandas al lado, y", "con GeoPandas al lado, y los mismos motores que usa QGIS, y"),
        ("R4 · vuelve que la geodesia esférica «lo pide todo el rato»",
         "toda fórmula sobre la esfera lo pide", "la geodesia esférica lo pide todo el rato"),
        ("R4 · la cita de Snyder pierde su clave y queda sin texto generado",
         'data-ref="snyder1987map"', 'data-ref="snyder1987mapa"', True),
        ("R4 · la narrativa de Snyder pierde sus páginas en las fuentes del módulo 12",
         'data-loc="pp. 20–24" data-modo="narrativa"', 'data-loc="p. 20" data-modo="narrativa"'),
        ("R4 · vuelve Bogotá 1975 «durante décadas»",
         "Colombia usó el", "Colombia usó durante décadas el"),
        ("R4 · vuelve «el teorema de Tissot» a la autoevaluación",
         "Es la imposibilidad que el módulo 3 deduce, y el capítulo",
         "Es el teorema de Tissot, y el capítulo"),
        ("R4 · vuelve el meridiano de 3116 «en el observatorio»",
         "3116 lo pone en el meridiano de la zona Bogotá", "3116 lo pone en el observatorio de Bogotá"),
        ("R4 · vuelve el shapefile «desde 1998»",
         "desarrollado por ESRI y ampliamente utilizado",
         "desarrollado por ESRI desde 1998 y ampliamente utilizado"),
        ("R4 · vuelven las listas de limitaciones «de memoria»",
         "Este módulo comprueba sus limitaciones en vez de darlas por sabidas",
         "Sus limitaciones se repiten de memoria sin comprobarlas. Este módulo comprueba sus limitaciones en vez de darlas por sabidas"),
        ("R4 · vuelve «media informática geoespacial»",
         "La mayor parte del software", "Media informática geoespacial, la mayor parte del software"),
        ("R4 · vuelve «casi ningún dato espacial nace con coordenadas»",
         "Cuando un dato nace con una dirección", "Casi ningún dato espacial nace con coordenadas. Cuando un dato nace con una dirección"),
        ("R4 · vuelve el ruido «como se comporta de verdad» un geocodificador",
         "que es el modelo de error de geocodificación",
         "que es como se comporta de verdad un geocodificador, el modelo de error de geocodificación"),
        ("R4 · vuelven «muchas fuentes al publicarlas»",
         "como hace la fuente del MEN que se describe más abajo",
         "que es lo que hacen muchas fuentes al publicarlas"),
        ("R4 · vuelve lo que «cualquier geocodificador anunciaría»",
         "una desviación que, dicha en", "una precisión que cualquier geocodificador anunciaría, dicha en"),
        ("R4 · vuelven «casi todas las ciudades» a la prosa del módulo 9",
         "pequeñas y de borde largo; en Bogotá",
         "pequeñas y de borde largo — que en casi todas las ciudades son las centrales; en Bogotá"),
        ("R4 · vuelve «en casi toda ciudad, las centrales» a la autoevaluación",
         "pagan más: en Bogotá, la que más paga es", "pagan más: en casi toda ciudad, las centrales; la que más paga es"),
        ("R4 · vuelve «el estándar de la OGC responde» con la DE-9IM",
         "La respuesta habitual es una matriz", "El estándar de la OGC responde con una matriz"),
        ("R4 · vuelve la matriz «del estándar OGC» a las fuentes del módulo 12",
         "la matriz de relaciones del módulo 10",
         "la matriz de relaciones es la del estándar OGC, la del módulo 10"),
        ("R4 · vuelve el precio del geohash como «la razón de que existan» otros esquemas",
         "Y aquí está el precio, que no es solo del geohash",
         "Y aquí está el precio, que es la razón de que existan otros esquemas y no es solo del geohash"),
        ("R4 · vuelve «muy raramente es eso»",
         "No es lo primero que se mira.", "Muy raramente es eso."),
        # --- R4, fase 3 (2026-12-09): lo que pidió la verificación. Un número de norma que ninguna
        # fuente leída da, y los disfraces que las PROHIBIDAS dejaban pasar: sin «de la», con un
        # espacio duro entre dos palabras y partida en dos literales del JavaScript del quiz.
        ("R4 · vuelve el número de norma «ISO 19125» a Simple Features",
         "recogido también como norma ISO, es", "recogido en la norma ISO 19125, es"),
        ("R4 · vuelve «el estándar OGC responde», sin «de la»",
         "La respuesta habitual es una matriz", "El estándar OGC responde con una matriz"),
        ("R4 · vuelve «el teorema de&nbsp;Tissot», con un espacio duro",
         "Es la imposibilidad que el módulo 3 deduce, y el capítulo",
         "Es el teorema de&nbsp;Tissot, y el capítulo"),
        ("R4 · vuelve el shapefile «desde&nbsp;1998», con un espacio duro",
         "desarrollado por ESRI y ampliamente utilizado",
         "desarrollado por ESRI desde&nbsp;1998 y ampliamente utilizado"),
        ("R4 · vuelve «muy raramente», partido en dos literales del quiz",
         "retro: 'No es lo primero que se mira.", "retro: 'Muy ' + 'raramente es eso."),
        # --- EL PESO, con su tope propio desde la ronda 2 (2026-12-07) --
        # Hasta entonces el capítulo usaba el tope de la casa (700 KB) y no
        # inyectaba el ensamblado desbocado. Con el tope en 1150 KB hay que
        # demostrar que sigue mordiendo: 858 + 312 = 1170 queda por encima.
        # La cuenta, en el encabezado de `audita_texto_cap2.py`.
        ("el capítulo se pasa de su propio tope de peso",
         "</body>", "<!--" + "y" * 320_000 + "-->\n</body>"),
    ]


# Las frases falsas que la ronda 1 de la mejora del capítulo 3 retiró, una por PROHIBIDA y en su orden.
FALSAS_CAP3_R1 = [
    "Son 35 mapas, y todos son defendibles.",
    "Head/tails da siempre 2 clases.",
    "Está en el anexo del módulo 3.",
    "R cierra [a, b) y Python no.",
    "A 2, a doscientos veinticinco, a 48, a 1, o a ninguno.",
    "Tienen la misma clase en los cinco esquemas.",
    "Las clases altas son 2 / 225 / 48 / 1 / 0.",
    "Son cinco afirmaciones, todas ciertas y ninguna completa.",
    "Los cortes no caen en decimales tan finos.",
    "Las dos etiquetas son las dos defendibles.",
    "Cuantiles pone el mismo número de unidades en cada clase.",
    "Al agregar solo sobrevive la que hay entre unidades.",
    "No es magia estadística, es aritmética.",
    "Queda una relación más limpia, más fuerte.",
    "Los departamentos son más heterogéneos entre sí.",
    "Es como comparar 33 ciudades grandes.",
    "El motivo es el ponderador.",
    "La prueba: al quitar el ponderador, la brecha cambia.",
    "Es mucho más que cualquier error de muestreo.",
    "La partición real no tiene nada de especial.",
    "Los extremos del mapa de tasas los ocupan unidades con muy pocos datos.",
    "La rho es -0.03834: negativa.",
    "Son los diez municipios más oscuros del mapa.",
    "El riesgo y el tamaño son casi independientes — aquí su rho es baja.",
    "El capítulo 7 separa un punto caliente real de uno con pocos datos.",
    "Las secuenciales son las que sobreviven a todo.",
    "Las tres gramáticas te obligan a declarar el esquema.",
    "Los ejemplos de la versión 3 no corren en la 4.",
    "Está en los tres bloques de abajo.",
    "La restricción compite con el área.",
    "Con el contiguo, Bogotá es el país entero.",
    "Son hexágonos de 120 km de lado.",
    "Con otra semilla cada punto se desplaza unos kilómetros.",
    'El área sale de dep["n_est"].to_numpy().',
    "Lo decide un puñado de municipios diminutos.",
    "Es la misma variable, dos signos.",
    "El mapa acabó siendo criterio de crédito.",
    "Los 430 estudiantes viven en municipios sin polígono.",
    "Los filtros pueden cambiar el signo.",
    # Verificación de la R1 (2026-12-15)
    "Las regiones que puntúan más alto no son las de madres más educadas.",
    "Las dos cosas van por regiones, pero no son las mismas regiones.",
    "Las arbitrarias no tocan la relación que ya había.",
    "Vale 0.674, casi la media de las arbitrarias.",
    "Se conserva, y por eso su media se queda cerca de la de los municipios.",
    "Donde sí asoman los pequeños es abajo.",
    "StdMean corta siempre a una y dos desviaciones.",
    "Son el 0.9 % de los municipios del país y concentran el 41 %.",
    "Una secuencial en ninguna vista se desploma.",
    "El error máximo es el que delata a la peor unidad.",
    "La misma variable: de ninguna relación a una fuerte.",
]


# Las frases que la ronda 2 de las gráficas del capítulo 3 retiró (2026-12-17), una por PROHIBIDA y en su orden.
FALSAS_CAP3_R2 = [
    "El código de abajo dibuja el mismo coropleto de tres formas.",
    "Los cinco mapas comparten la caja de referencia.",
    "Con la tasa por mil nacimientos, R y Python dan dos mapas visiblemente distintos del mismo dato.",
    "Bogotá, la que más estudiantes tiene por kilómetro cuadrado, conserva su tamaño.",
    "Los nueve municipios sin estudiantes quedan fuera de las clases.",
    "Sobre el coropleto, un círculo por departamento.",
    "La presencia es 1 = con estudiantes, 0 = ninguno.",
    "Quedan sin zona, y se dibujan en gris.",
    # La verificación independiente de la R2 (2026-12-17), una por PROHIBIDA nueva y en su orden.
    "Los puntos forman un embudo que se cierra hacia la derecha.",
    "Es el mayor factor con el que ningún par de departamentos se solapa.",
    "Cada color es una zona; dos zonas vecinas nunca comparten color.",
    "Con esa caja el dibujo cabe en una esquina.",
    "Los nueve que no aportan ninguno salen en café.",
    "Una partición no es la curva: es un punto de la nube que la banda ancha encierra.",
    "Así se ven cuatro de esos trazados de 33 zonas, cada zona de un color distinto del de sus vecinas.",
    "Lo que falla por sortear tan pocas particiones.",
    "Cuenta uno cada uno.",
    "Conmútalo y vuelve a cualquier mapa de este capítulo, o de los capítulos 1 y 2, y lo verás igual.",
    "El segundo botón de arriba pinta la tasa por mil nacimientos.",
    "['su familia', v.peor_tipo],",
    "Ahí los colores no forman manchas, y el dibujo es sal y pimienta.",
    "controlesMapa3(z8, [0, 1, 2], ['5 zonas', '33 zonas', '200 zonas'], i => { zonas8 = i; }, 0);",
    "De verde claro a verde oscuro, de la clase más baja a la más alta, con los colores del mapa de abajo.",
]


# Las frases que la ronda 3 del capítulo 3 retiró (2026-12-17), una por PROHIBIDA y en su orden.
FALSAS_CAP3_R3 = [
    "El capítulo no publica impresiones en ningún bloque.",
    "Los resultados están verificados contra el paquete instalado.",
    "Las cifras están calculadas en R por el generador.",
    "Es un caso de aviso para quien lee mapas.",
    "Lo dice con esas palabras el manual.",
    "Es la pregunta de conteos contra tasas.",
    "Se pinta como un mapa coroplético de la deserción.",
    "Aquí lo medimos sobre Saber 11.",
    "El bloque lee datos/procesado/municipios_llave.csv.",
    'El bloque hace source("precalculo/geo.R").',
    "El bloque llama a carga_municipios() y sigue.",
    "El archivo cap3_municipios_conteo_tasa.csv trae el puntaje.",
    "Los aplicamos al dato canónico de la literatura.",
    "Es un código que el estudiante no ve en el cuestionario.",
    "Es una implementacion propia del esquema.",
    "Los límites van con la licencia del DANE.",
    # La verificación de la ronda 3 (V-01 a V-18, 2026-12-17): cada frase que ya no se puede volver a decir
    "Cada fila es la anterior menos lo que le falta.",
    "El quiz del corte reúne este capítulo.",
    "Parte de esa oscilación es aritmética de un n pequeño.",
    "El módulo 10 la correlacionó con el puntaje de Saber 11 a tres escalas.",
    "Bogotá ocupa el 14.32 % en el cartograma de Olson.",
    "El dato es un valor por unidad de área.",
    "Los 262 del módulo 8 son los mismos estudiantes.",
    "La escalera de arriba usa todos los estudiantes con código de municipio.",
    "Es la fila E de la tabla del módulo 2.",
    "Se concilia con la cohorte (de E a G).",
    "El coropleto de abajo, escrito a la manera antigua, deja siete mensajes.",
    "El problema empieza muchas veces en un valor por defecto.",
    "Allí el patrón documentaba una hipótesis que Snow ya traía.",
    "Es el mismo límite que el capítulo 1 señaló en el mapa.",
    "Calcula la correlación con el puntaje medio de la zona, ponderando por estudiantes.",
    "Se agrupan los municipios hasta tener k zonas.",
    "Se mapea la tasa de puntaje por municipio.",
]

# R4 · T4.2 (2026-12-21): las frases que la lectura de las fuentes retiró del capítulo 3. Cada una entra por un sitio que
# sigue en pie, y su PROHIBIDA tiene que saltar.
FALSAS_CAP3_R4 = [
    "Es un conteo del número de delitos por municipio.",
    "Es un mapa de dónde vive la gente, con muy poca variación.",
    "Se mide en la aplicación de calendario A del ICFES.",
    "Mapa de Saber 11 de 2022 (calendario A).",
    "Es el periodo 20224 (calendario A de 2022).",
    "El esquema sigue mientras la cabeza sea una minoría.",
    "ColorBrewer es el catálogo estándar de la cartografía temática.",
    "Cerca del 8 % de los hombres tiene alguna forma de daltonismo.",
    "Lo que ningún daltonismo quita es el claro-oscuro.",
    "tmap es a los mapas lo que ggplot2 a los gráficos.",
    "Confundirlos es el error clásico del mapa de burbujas.",
    "Así que el mapa siempre exagera lo rural.",
    "La explicación habitual es que al agregar se destruye la variación.",
    "Es la lección que Robinson publicó en 1950.",
    "En el caso de Robinson llegaba a invertir el signo.",
    "Una correlación entre agregados no dice nada directamente sobre los individuos.",
    "A cada manzana le corresponde un estrato, y de él dependen tarifas y subsidios.",
    "Tres entidades del Estado dan tres respuestas distintas.",
    "Un área no municipalizada es un territorio que no está erigido en municipio.",
    "El territorio quedó dentro de Barrancominas.",
    "Es un código que el DIVIPOLA vigente retiró.",
]

# R4 · fase 3 (B13): las paráfrasis razonables de lo retirado, que una guarda de frase literal dejaba pasar.
FALSAS_CAP3_R4_F3 = [
    "El esquema sigue mientras la cabeza sea minoritaria.",
    "Lo que ningún tipo de daltonismo quita es el claro-oscuro.",
    "Tres instituciones del Estado dan tres respuestas distintas.",
    "Confundirlos es un error clásico del mapa de burbujas.",
    "El archivo es de calendario A, y por eso es homogéneo.",
    "Es la lección de Robinson de 1950.",
    "Como Robinson mostró, el signo puede invertirse.",
    "La explicación más común es que al agregar se destruye la variación.",
    "Así que el mapa siempre sobrerrepresenta lo rural.",
    "ColorBrewer es el catálogo de referencia de la cartografía temática.",
    "Un 8 por ciento de los varones tiene alguna forma de daltonismo.",
    "El capítulo sabe a qué unidad pasó el territorio.",
    "El territorio pasó a otro municipio y su código se perdió.",
    "Robinson, para el origen de la falacia ecológica.",
    "El código es el de Mapiripana, y el territorio está dentro de Barranco Minas.",
]

# Donde se insertan las frases de voz, remisión y cita: dentro de la prosa que lee el estudiante (módulo 10), no
# después del último `<script>`, que es de donde miran las guardas de voz y de remisiones.
_ANCLA_VISIBLE_CAP3 = "<h3>Un caso donde el signo cambia: el estrato</h3>"


def _visible_cap3(frase):
    return (_ANCLA_VISIBLE_CAP3, f"{_ANCLA_VISIBLE_CAP3}\n      <p>{frase}</p>")


def legitimos_cap3() -> list[tuple[str, str, str]]:
    """R4, fase 3 (B14): cuatro PROHIBIDAS del capítulo 3 eran tan anchas que cazaban usos correctos (otro sujeto para
    «no dice nada directamente», «Barrancominas» como polígono, «número de delitos» de la vigilancia policial, un 8 %
    que no es de hombres). Se anclaron al defecto, y estas inyecciones prueban que ya no saltan."""
    ancla = "<p>Hay un sesgo anterior a cualquier clasificación: existir en la capa."
    def uso(nombre, frase):
        return (nombre, ancla, f"<p>{frase} Hay un sesgo anterior a cualquier clasificación: existir en la capa.")
    return [
        uso("«no dice nada directamente», dicho de un mapa de puntos",
            "Un mapa de puntos no dice nada directamente sobre quién vive allí."),
        uso("«Barrancominas» como una unidad que existe en la capa",
            "Barrancominas figura en la capa como un polígono aparte."),
        uso("«número de delitos», dicho de la vigilancia policial",
            "El artículo de Lum e Isaac trata del número de delitos registrados en cada zona."),
        uso("«alrededor del 8 %», dicho de otra cosa que de hombres",
            "Alrededor del 8 % de los registros quedó sin dato."),
        uso("«calendario A», contado sobre los colegios",
            "El calendario A es el de casi todos los colegios del archivo."),
        uso("«la cabeza no pasa del 40 %», medida contra lo que se parte",
            "Si la cabeza no pasa del 40 % de lo que se acaba de partir, se repite el paso."),
    ]


LEGITIMOS["cap3"] = legitimos_cap3


def defectos_cap3() -> list[tuple[str, str, str]]:
    """Los defectos del capítulo 3, construidos DESDE su precálculo.

    Cubre las mismas familias que los dos anteriores y estrena TRES que
    solo este capítulo puede probar:

     20. **la discrepancia declarada de A.2**, que si se «arregla» deja el
         capítulo afirmando que R y Python clasifican igual — una
         discrepancia sin explicar es un fallo, pero una explicada que
         desaparece también lo es;
     21. **la explicación del mecanismo del módulo 9**, sin la cual el
         resultado contraintuitivo (las zonas arbitrarias dan
         correlaciones MÁS altas) se queda en anécdota;
     22. **la tabla de respaldo de un mapa de capas**, que es la única vía
         al dato para quien no ve el mapa.
    """
    D = json.loads((SALIDAS / "cap3_datos.json").read_text(encoding="utf-8"))

    def f(x, d=5):
        return f"{float(x):.{d}f}"

    def perturba(x, d=5):
        t = f(x, d)
        return t[:-1] + ("1" if t[-1] != "1" else "2")

    return [
        # --- 1. Cifras del texto corrido ------------------------------
        ("la deserción media deja de cuadrar con el precálculo",
         f(D["m1"]["desercion"]["media"]), perturba(D["m1"]["desercion"]["media"])),
        ("el % de municipios que cambian de clase cambia",
         f(D["m4"]["pct_max"]), perturba(D["m4"]["pct_max"])),
        ("la correlación individual de la escalera cambia",
         f(D["m8"]["r_individuo"]), perturba(D["m8"]["r_individuo"])),
        ("la caída del rojo/verde bajo daltonismo cambia",
         f(D["m5"]["rojo_verde"]["caida_pct"]), perturba(D["m5"]["rojo_verde"]["caida_pct"])),
        ("el percentil del trazado real cambia",
         f(D["m9"]["contiguas"]["percentil_real"]),
         perturba(D["m9"]["contiguas"]["percentil_real"])),
        # --- 2. Cifras de una tabla -----------------------------------
        ("una cifra de la tabla de cartogramas cambia",
         f(D["m7"]["cartogramas"][2]["corr"], 6),
         perturba(D["m7"]["cartogramas"][2]["corr"], 6)),
        # --- 3. Cobertura del temario ---------------------------------
        ("el capítulo deja de hablar del gerrymandering",
         "gerrymandering", "reparto de distritos", True),
        ("el capítulo deja de nombrar los símbolos proporcionales",
         "ímbolos proporcionales", "urbujas de tamaño variable", True),
        # --- 4. Fuentes -----------------------------------------------
        ("desaparece la cita a Robinson", "Robinson", "un autor", True),
        ("desaparece la cita a Machado", "Machado", "los autores", True),
        # --- 5. Afirmaciones que el capítulo TIENE que hacer -----------
        ("desaparece que elegir el mapa es una decisión de modelado",
         "decisión de modelado", "cuestión de gusto", True),
        # R1 (2026-12-14): se exigía que «el contiguo no puede ser exacto», y con `prepare = "none"` lo es
        # casi: lo que lo estanca es una opción del paquete.
        ("desaparece que lo que estanca al contiguo es una opción del paquete",
         "es una opción del paquete", "es la topología", True),
        ("desaparece que el ponderador es parte del trazado",
         "parte del trazado", "un detalle más", True),
        ("desaparece que los trazados del gerrymandering se enumeran todos",
         "se enumeran, no se sortean", "se prueban unos cuantos", True),
        ("desaparece que los porcentajes del gerrymandering no son probabilidades",
         "no probabilidades", "se leen como azar", True),
        ("desaparece la definición de «contiguo» del gerrymandering (casillas que comparten un lado)",
         "comparten un lado", "están cerca", True),
        # (2026-10-02) el percentil de Colombia es de un muestreador; sus zonas son de reina y la rejilla de torre
        ("desaparece que el percentil de Colombia es respecto de un muestreador",
         "Ese percentil es respecto de un muestreador", "Ese percentil es el de todos los trazados", True),
        ("desaparece que las zonas de Colombia son contiguas de reina",
         "si comparten aunque", "si comparten casi", True),
        ("desaparece que la rejilla usa la contigüidad de torre, no la de reina",
         "la contigüidad de torre del capítulo 6", "la contigüidad de siempre", True),
        ("desaparece que renumerar los distritos no da otro trazado",
         "numerados de otra forma es el mismo trazado", "numerados de otra forma es otro trazado", True),
        # --- 6. LA DISCREPANCIA DECLARADA DE A.2 ----------------------
        ("desaparece la causa de que R y Python clasifiquen distinto",
         "lado cerrado del intervalo", "una diferencia de implementación", True),
        ("desaparece que Fisher-Jenks sí coincide",
         "coincide exactamente", "también difiere", True),
        # --- 6b. La regla del color y la forma de la curva (2026-09-24)
        ("el capítulo vuelve a decir que basta el recorrido de L*",
         "en un único sentido", "con recorrido de luminosidad", True),
        ("la cima de la curva del módulo 8 cambia",
         f(D["m8"]["forma"]["cima_media"]), perturba(D["m8"]["forma"]["cima_media"])),
        ("desaparece que el bache de la curva corta es ruido",
         "se traga el bache entero", "enseña el bache", True),
        # --- 7. EL MECANISMO DEL MÓDULO 9 -----------------------------
        ("desaparece la comparación de la covarianza con las varianzas",
         "menos covarianza, en proporción a las dos varianzas", "una covarianza distinta", True),
        ("desaparece que la tabla de partes no demuestra la causa",
         "no demuestra su causa", "prueba por qué ocurre", True),
        ("desaparecen las tres cuentas del módulo 9",
         "Tres cuentas que no son la misma", "Una cuenta", True),
        ("desaparece que con pesos la media al azar depende del número de zonas",
         "depende de cuántas zonas se hagan", "es siempre la misma", True),
        ("desaparece que el ponderador no separa a las dos familias",
         "l ponderador no es lo que separa a las dos familias", "l ponderador ayuda", True),
        # --- 7b. LO QUE LA R1 RETIRÓ NO VUELVE (2026-12-14) ------------
        # Cada frase falsa entra por un sitio del capítulo que sigue en pie, y su PROHIBIDA salta. Se
        # meten en un comentario al final: una PROHIBIDA lee el documento entero, y así el defecto es
        # solo la frase y no arrastra otra comprobación.
        *[(f"R1 · vuelve «{frase}»", "</body>", f"<p>{frase}</p>\n</body>") for frase in FALSAS_CAP3_R1],
        # --- 7c. LO QUE LA R2 RETIRÓ NO VUELVE, y lo que las figuras nuevas obligan a decir (2026-12-17) ----
        *[(f"R2 · vuelve «{frase}»", "</body>", f"<p>{frase}</p>\n</body>") for frase in FALSAS_CAP3_R2],
        ("cierre R2 · la primera columna del tablero electoral pierde el color del partido en el teléfono",
         "background: #ffe3d1 !important;", "background: #ffe3d1;"),
        ("R2 · desaparece cuántos municipios caen fuera de la banda del embudo",
         "caen fuera de la\n        banda, 644", "caen dentro de la\n        banda, 644"),
        ("R2 · desaparece qué forma tendría el embudo si el tamaño solo sumara ruido",
         "formarían un\n        embudo alrededor", "formarían una\n        nube alrededor"),
        ("R2 · desaparece que con la tasa ningún condado empata en un corte",
         "Con ella ningún condado empata en un corte,", "Con ella algunos condados empatan en un corte,"),
        ("R2 · desaparece que los dos mapas de Carolina del Norte se rotulan igual",
         "los dos mapas se rotulan igual", "los dos mapas se rotulan distinto"),
        ("R2 · desaparece que el conteo es otra vez un mapa de dónde nacen niños",
         "es otra vez un\n        mapa de dónde nacen niños", "es otra vez un\n        mapa de la mortalidad"),
        ("R2 · el código de los tres paquetes vuelve a dibujar «el mismo» coropleto, sin el «casi»",
         "casi</strong> el mismo coropleto", "</strong> exactamente el mismo coropleto"),
        ("R2 · desaparece que la divergente inventa un centro",
         "la divergente\n        inventa uno,", "la divergente\n        elige uno,"),
        ("R2 · desaparece que el Olson se pinta en un encuadre propio",
         "se pinta en un encuadre propio", "se pinta en el encuadre común"),
        ("R2 · desaparece el factor común del Olson",
         "con todos los lados multiplicados\n        por un mismo factor", "con todos los lados\n        multiplicados por factores distintos"),
        ("R2 · desaparece que cuatro de los mapas comparten la caja",
         "Cuatro de los mapas comparten la caja de referencia", "Algunos de los mapas comparten la caja de referencia"),
        ("R2 · desaparece que una partición no es la curva",
         "Una partición no es la curva", "Una partición es la curva"),
        ("R2 · desaparece qué es el factor c/√(ab)",
         "es el que multiplica a la correlación entre estudiantes", "es otro factor cualquiera"),
        ("R2 · desaparece que con las tres fracciones iguales r no cambia",
         "Si las tres fracciones son iguales", "Si las tres fracciones son parecidas"),
        ("R2 · desaparece que la presencia es una variable de dos valores",
         "se pinta con dos colores sin orden", "se pinta con una rampa de colores"),
        ("R2 · desaparece que el condado con más muertes súbitas es el de más nacimientos",
         "es también el de más nacimientos", "tiene pocos nacimientos"),
        # La verificación independiente de la R2 (2026-12-17): lo que la prosa corregida tiene que seguir diciendo.
        ("V-02 · desaparece la excepción de Bogotá y Cundinamarca en el factor del Olson",
         "salvo Bogotá y Cundinamarca", "sin excepciones", True),
        ("V-04 · desaparece qué es una mancha de color en las zonificaciones",
         "En las tres contiguas, cada mancha de un", "En las tres contiguas, cada tinta de un"),
        ("V-10 · desaparece cuánto deja dentro la banda ancha",
         "Esa banda deja dentro entre el", "Esa banda deja dentro todos"),
        ("V-11 · desaparece qué compara cada una de las dos correlaciones de los departamentos",
         "entre los estudiantes de los municipios que tienen mapa", "entre los estudiantes de unos municipios"),
        ("V-13 · desaparece que otros datos quedan pegados a un corte y no cambian",
         "valen casi un corte y no cambian", "valen un corte y cambian", True),
        ("V-33 · desaparece cómo se ve la partición arbitraria",
         "una mezcla sin manchas", "un mapa cualquiera"),
        # --- 7d. LA RONDA 3 (2026-12-17): lo que el hilo, el vocabulario y la procedencia tienen que seguir diciendo ---
        *[(f"R3 · vuelve «{frase}»", "</body>", f"<p>{frase}</p>\n</body>") for frase in FALSAS_CAP3_R3],
        ("R3 · el capítulo vuelve a decir «cierra el Corte I» por segunda vez",
         "</body>", "<p>Este capítulo cierra el Corte I.</p>\n</body>"),
        ("R3 · desaparece que un conteo es una variable extensiva", "<em>extensiva</em>", "<em>rara</em>"),
        ("R3 · desaparece que una tasa o una media es intensiva", "una variable <em>intensiva</em>", "una variable <em>rara</em>"),
        ("R3 · el puntaje medio vuelve a ser una tasa", "puntaje medio no es una tasa", "puntaje medio es una tasa"),
        ("R3 · desaparece que «tasa» se reserva para un cociente de verdad",
         "se reserva para un cociente de verdad", "se reserva para cualquier cifra"),
        ("R3 · desaparece el sistema de referencia del módulo 1", "el curso trabaja desde ahí en", "el curso trabaja desde ahí con"),
        ("R3 · desaparece el sistema de referencia del módulo 7", "se miden en\n        <strong>EPSG:9377",
         "se miden en\n        <strong>otro sistema"),
        ("R3 · desaparece el recuadro de lo que el capítulo añade al entorno",
         "Lo que este capítulo añade al entorno", "Lo que el capítulo no añade"),
        ("R3 · desaparece que el entorno es el del capítulo 1", "El entorno es el del capítulo 1", "El entorno es otro"),
        # --- 7e. LA VERIFICACIÓN DE LA RONDA 3 (V-01 a V-18, 2026-12-17) ---
        ("V-03 · desaparece que en el segundo tramo de la tabla las diferencias no son pocas",
         "<strong>no son pocas</strong>", "<strong>son pocas</strong>"),
        ("V-03 · desaparece que las categorías suman exactamente lo que falta",
         "suman exactamente lo que falta", "suman casi lo que falta"),
        ("V-03 · desaparece que el capítulo no mide si los que quedaron fuera puntúan como los que se quedaron",
         "este capítulo no mide si los que quedaron fuera puntúan como los que se quedaron, y no\n        lo afirma.",
         "este capítulo mide que los que quedaron fuera puntúan como los que se quedaron, y lo\n        afirma."),
        ("V-02 · desaparece que el cruce con el código como número pierde municipios sin error ni aviso",
         "<strong>sin error ni aviso</strong>", "<strong>con un aviso</strong>"),
        ("V-02 · desaparece que el código del municipio es un texto de cinco dígitos",
         "<strong>texto de cinco dígitos</strong>", "<strong>número entero</strong>"),
        ("V-04 · el módulo 12 dice que el parcial del Corte I evalúa un módulo de más",
         "los módulos 1 a 8, hasta el efecto escala", "los módulos 1 a 9, hasta el efecto escala"),
        ("V-04 · el módulo 12 dice que los del Corte II empiezan un módulo antes",
         "Los módulos\n        9 a 11", "Los módulos\n        8 a 11"),
        ("V-06 · desaparece que con cinco zonas mover una frontera cambia mucho la correlación",
         "así que mover una frontera la cambia mucho", "así que se mueve poco"),
        # (i) remisiones: «módulo N» de otro capítulo, «módulo N» propio, «capítulo N» y «fila N»
        ("V-05 (i) · «módulo 7 del capítulo 1» pasa a «módulo 6 del capítulo 1»",
         "Es la misma cuenta que el módulo 7 del capítulo 1 hizo", "Es la misma cuenta que el módulo 6 del capítulo 1 hizo"),
        ("V-05 (i) · un «módulo 13» que este capítulo no tiene", *_visible_cap3("Véase el módulo 13.")),
        ("V-05 (i) · un «capítulo 9» que no existe", *_visible_cap3("El capítulo 9 lo retoma.")),
        ("V-05 (i) · la fila de la escalera pasa a ser la 3 (M8)",
         'fila <span data-fila="con_educacion_madre">5</span> de la tabla del módulo 2—',
         'fila <span data-fila="con_educacion_madre">3</span> de la tabla del módulo 2—'),
        ("V-05 (i) · la fila del pie de la tabla por tipo pasa a la 8 (M11)",
         '(fila <span data-fila="con_educacion_madre_en_mapa">7</span> de la tabla del módulo 2)',
         '(fila <span data-fila="con_educacion_madre_en_mapa">8</span> de la tabla del módulo 2)'),
        ("V-05 (i) · una «fila 5» tecleada a mano, sin su marca",
         'fila <span data-fila="con_educacion_madre">5</span> de la tabla del módulo 2—',
         'fila 5 de la tabla del módulo 2—'),
        # (ii) voz
        ("V-05 (ii) · «Veamos» en la prosa", *_visible_cap3("Veamos qué pasa con el estrato.")),
        ("V-05 (ii) · «Recordemos que» en la prosa", *_visible_cap3("Recordemos que el estrato es ordinal.")),
        ("V-05 (ii) · «nuestro dato» en la prosa", *_visible_cap3("Con nuestro dato el estrato cambia.")),
        ("V-05 (ii) · «puedes ver» en la prosa", *_visible_cap3("Aquí puedes ver que el estrato cambia.")),
        ("V-05 (ii) · «ten en cuenta» en la prosa", *_visible_cap3("Ten en cuenta que el estrato es ordinal.")),
        # (iv) licencias y «contiene el cero»
        ("V-05 (iv) · la licencia de nc pasa de «la del paquete» a «MIT»", ", la del paquete", ", MIT"),
        ("V-05 (iv) · «contiene el cero» pasa a «no contiene el cero»",
         "que contiene el cero por muy poco", "que no contiene el cero por muy poco"),
        ("V-05 (iv) · el MEN y el ICFES pasan a «CC BY 4.0» en el párrafo de la procedencia",
         "ambos CC BY-SA 4.0", "ambos CC BY 4.0"),
        ("V-05 (iv) · los límites pasan a «CC BY-NC 4.0» en la tabla de procedencia",
         "<td>CC BY 4.0</td>", "<td>CC BY-NC 4.0</td>"),
        ("V-05 (iv) · el documento nombra una licencia que ningún dato declara",
         *_visible_cap3("El material se publica con la licencia Apache.")),
        ("V-14 · la fila del DIVIPOLA nombra otro recurso del portal",
         "(recurso <code>gdxc-w37w</code>)", "(recurso <code>gdxc-0000</code>)"),
        ("V-14 · la licencia de la fila del DIVIPOLA cambia",
         "(recurso <code>gdxc-w37w</code>)</span></td>\n              <td>CC BY-SA 4.0</td>",
         "(recurso <code>gdxc-w37w</code>)</span></td>\n              <td>CC0 1.0</td>"),
        ("V-14 · desaparece la fila del DIVIPOLA oficial de la tabla de procedencia",
         '<th scope="row">Tipo de unidad</th>', '<th scope="row">Otra unidad</th>'),
        ("V-15 · el p del estrato en el módulo 10 deja de ser el del dato", "(p = 0.054)", "(p = 0.034)"),
        # (v) citas
        ("V-05 (v) · «Tufte (1983)»: una cita de memoria, sin entrada en la biblioteca",
         *_visible_cap3("Como mostró Tufte (1983), el color no ordena.")),
        ("V-05 (v) · «Olson (1999)»: el autor está en la biblioteca, el año no",
         *_visible_cap3("Como hizo Olson (1999), se dibuja el área.")),
        ("R3 · desaparece que el ordinal tratado como de intervalo es una decisión",
         "Tratar un ordinal como si fuera de intervalo es\n        otra decisión de modelado",
         "Tratar un ordinal como si fuera de intervalo es\n        lo natural"),
        ("R3 · desaparece el caso del estrato donde el signo cambia", "Un caso donde el signo cambia", "Un caso cualquiera"),
        ("R3 · desaparece Mapiripana como el «sin clasificar»",
         "Mapiripana, que el ICFES registra con el código\n        94663", "Un municipio, que el ICFES registra con el código\n        94663"),
        ("R3 · desaparece cómo leer el mapa de otra persona",
         "La misma tabla sirve para leer el mapa de otra persona", "La misma tabla sirve para otra cosa"),
        ("R3 · desaparece el cierre del Corte I", "Con esto se cierra el Corte I", "Con esto sigue el Corte I"),
        ("R3 · desaparece dónde se evalúa el capítulo", "Dónde se evalúa este capítulo", "Dónde se estudia este capítulo"),
        ("R3 · desaparece que el simulacro no son las preguntas del quiz", "no son las del quiz", "se parecen a las del quiz"),
        ("R3 · desaparece el bloque de procedencia de los datos", "De dónde sale cada dato de este capítulo",
         "Datos del capítulo"),
        ("R3 · desaparece la remisión a la hoja larga de la procedencia", "huella SHA-256 y fecha de descarga",
         "una nota al pie sin enlace"),
        ("R3 · los límites vuelven a atribuirse a una licencia que no es la de geoBoundaries",
         "con la licencia con que los\n          redistribuye geoBoundaries", "con la licencia del Estado colombiano"),
        ("R3 · desaparece que el capítulo no afirma qué permite la licencia del paquete",
         "el capítulo no\n          afirma qué permite sobre los datos", "el capítulo afirma que permite todo"),
        ("R3 · desaparece decir quién falta del mapa en la cadena de decisiones",
         "<strong>decir quién falta</strong>", "<strong>omitir una parte</strong>"),
        ("R3 · desaparece por qué el módulo 7 pinta un conteo",
         "una cantidad es una\n        variable extensiva", "una cantidad es una\n        variable cualquiera"),
        ("R3 · el título del mapa del módulo 2 vuelve a callar cuántos municipios tienen puntaje",
         " con estudiantes con puntaje: conteo de estudiantes contra puntaje medio",
         " del mapa: conteo de estudiantes contra puntaje medio", True),
        ("R3 · desaparece que el coropleto de conteos es la referencia de lo que no se hace",
         "referencia de lo que el módulo 2 desaconsejó", "ejemplo de lo que el módulo 2 aconsejó"),
        ("R3 · desaparece que el reparto del hexbin supone densidad uniforme dentro de cada departamento",
         "los estudiantes se distribuyen de manera uniforme sobre el", "los estudiantes se distribuyen como en la realidad sobre el"),
        ("R3 · el módulo 2 vuelve a pedir solo la tasa con algo que controle el tamaño",
         "la tasa o la media con algo que controle el tamaño", "la tasa con algo que no corrige el tamaño"),
        # --- 7f. LA RONDA 4 (2026-12-21, T4.2): lo que la lectura de las fuentes retiró no vuelve, y lo que obligó a decir se queda ---
        *[(f"R4 · vuelve «{frase}»", "</body>", f"<p>{frase}</p>\n</body>") for frase in FALSAS_CAP3_R4],
        ("R4 · desaparece que la ficha de la deserción no dice con qué criterio se quitaron los atípicos",
         "no dice con qué criterio se descartaron", "dijo con qué criterio los descartaron"),
        ("R4 · desaparece que la propiedad de Fisher-Jenks la comprueba el capítulo y no la cita la ayuda",
         "el capítulo la comprueba, no la cita", "la cita la ayuda de classInt"),
        ("R4 · vuelve la tritanopía al modelo de Machado",
         "no está pensado para la tritanopía", "cubre también la tritanopía"),
        ("R4 · vuelve «el 8 %» de los hombres, sin la fuente que da 1 de cada 12",
         "1 de cada 12 hombres tiene alguna deficiencia de la visión del color",
         "el 8 % de los hombres tiene alguna deficiencia de la visión del color", True),
        ("R4 · desaparece el recuento por calendario de la cohorte de Saber 11",
         "en calendario B,", "en otro calendario,"),
        ("R4 · desaparece que las notas de tmap prometen que el código de la 3 siga funcionando",
         "debería seguir funcionando", "sigue funcionando sin más"),
        ("R4 · desaparece que el Dorling del capítulo repele pero no atrae",
         "conserva la repulsión y no usa la atracción", "conserva toda la atracción"),
        ("R4 · desaparece el antecedente de Gehlke y Biehl: la correlación puede volver a bajar",
         "puede volver a bajar", "solo sube"),
        ("R4 · vuelve que la estratificación fije las tarifas",
         "no determina el valor de las tarifas", "fija las tarifas de cada estrato"),
        ("R4 · desaparece que el capítulo no averigua en qué unidad del DIVIPOLA vigente está Mapiripana",
         "no averigua en qué unidad del DIVIPOLA vigente está ese territorio",
         "establece a qué unidad pasó el territorio"),
        ("R4 · la cita de Robinson pierde su clave y queda sin texto generado",
         'data-ref="robinson1950ecological"', 'data-ref="robinson1950ecologicalx"', True),
        ("R4 · la cita de Machado pierde su clave y queda sin texto generado",
         'data-ref="machado2009physiologically"', 'data-ref="machado2009physiologicallyx"', True),
        ("R4 · la cita de Machado pierde su localizador §4.2; §4.3",
         'data-loc="§4.2; §4.3" data-modo="narrativa"', 'data-loc="§4.1" data-modo="narrativa"'),
        # --- 7g. LA FASE 3 de la ronda 4 (2026-12-21): lo que pidieron los verificadores ---
        *[(f"R4 · fase 3 · vuelve la paráfrasis «{frase}»", "</body>", f"<p>{frase}</p>\n</body>") for frase in FALSAS_CAP3_R4_F3],
        ("R4 · fase 3 · A1 · la cabeza de Head/tails vuelve a medirse contra los datos enteros",
         "pasa del 40 % <em>de lo que se acaba de partir</em> y tiene",
         "pasa del 40 % de los datos y tiene"),
        ("R4 · fase 3 · B2 · el umbral de Head/tails cambia de cifra en la prosa",
         "pasa del 40 % <em>de lo que se acaba de partir</em>", "pasa del 50 % <em>de lo que se acaba de partir</em>"),
        ("R4 · fase 3 · A3 · Robinson vuelve a ser «el origen» de la falacia ecológica",
         "sobre los estudios ecológicos, que se basan en datos agregados,", "para el origen de la falacia ecológica,"),
        ("R4 · fase 3 · desaparecen las dos razones por las que sd no respeta k",
         "en Desviación estándar, el número de clases puede ser distinto del pedido",
         "en Desviación estándar, el número de clases es siempre el pedido"),
        ("R4 · fase 3 · desaparece el matiz de la tasa (su soporte sigue ligado al total)",
         "su soporte sigue ligado al total de población", "su soporte es el área del polígono"),
        ("R4 · fase 3 · desaparece que Fisher-Jenks es la partición óptima",
         "es la de la partición óptima", "es parecida a la de otras particiones"),
        ("R4 · fase 3 · desaparece que el error de inferencia es del capítulo y no de Moraga",
         "la explicación es del capítulo, no de esa fuente", "la explicación es de Moraga"),
        ("R4 · fase 3 · la r municipal del estrato vuelve a «invertir el signo» sin decir que su intervalo contiene el cero",
         "aunque su intervalo contiene el cero", "y su intervalo no incluye el cero"),
        ("R4 · fase 3 · desaparece que el capítulo no reconstruye lo ocurrido tras la sentencia de 2007",
         "este capítulo no reconstruye lo que ocurrió entre una cosa y otra",
         "este capítulo cuenta lo que ocurrió entre una cosa y otra"),
        ("R4 · fase 3 · la georreferenciación por manzana vuelve a valer para todo el país",
         "en las rurales, por predio con vivienda", "en las rurales, también por manzana"),
        ("la fórmula del módulo 8 pierde su \\text por un tabulador",
         "r_{\\text{entre}}", "r_{\text{entre}}"),
        ("R1 · vuelve el contiguo que no puede, con la negación en negrita",
         "</body>", "<p>El contiguo <strong>no&nbsp;puede</strong> serlo.</p>\n</body>"),
        ("R1 · vuelve «sobreviven a todo», partida en dos literales del quiz",
         "</body>", "<!-- 'las que sobreviven ' + 'a todo' -->\n</body>"),
        # --- 8. Accesibilidad y marcado -------------------------------
        # El ancla es la descripción del lienzo (M9, 2026-10-27): con la etiqueta
        # vieja, que era el título, la inyección no encontraba nada que cambiar.
        ("un lienzo se queda sin aria-label",
         'canvas role="img" aria-label="Gráfico de barras: cuántos municipios caen',
         'canvas role="img" data-label="Gráfico de barras: cuántos municipios caen'),
        # Los cartogramas y el coropleto departamental llevan su propia tabla (`tablaCarto3`): hay que quitarla de TODOS
        # los registros, no solo de los de capas, o `con_tabla >= 1` sigue cumpliéndose con uno solo.
        ("TODOS los mapas se quedan sin tabla de respaldo",
         "tabla: d =>", "sinTabla: d =>", True),
        # --- 9. La codificación ---------------------------------------
        ("una tilde se rompe en bytes crudos", "Bogotá", "Bogot<c3><a1>"),
        # --- 10. El enlace local roto ---------------------------------
        ("el enlace al capítulo 2 apunta a un archivo que no existe",
         'href="capitulo-2-crs-georreferenciacion.html"',
         'href="capitulo-2-crs-georreferenciacionn.html"'),
        # --- 11. EL PESO, con su tope propio desde el 2026-10-07 ------
        # Hasta entonces este capítulo no inyectaba el ensamblado
        # desbocado, así que su comprobación de peso nunca se había visto
        # fallar. Con el tope subido a 720 KB hay que demostrar que sigue
        # mordiendo: 703 + 312 queda por encima. (Subió a 800, a 900 y, el
        # 2026-12-17, a 1 300 KB con las figuras de la R2: 1 026 + 312 = 1 338
        # queda por encima. La cuenta, en el encabezado de `audita_texto_cap3.py`.)
        ("el documento desbocado",
         "  <script>", "  <script>\n    // " + "x" * 320000 + "\n"),
        # --- LA COMA DECIMAL (2026-09-25). Este capítulo no tenía ninguna:
        # la inyección prueba que la guarda está conectada, no que haya
        # arreglado nada.
        ("vuelve una coma decimal a la prosa",
         f(D["m8"]["forma"]["cima_media"]),
         f(D["m8"]["forma"]["cima_media"]).replace(".", ",")),
    ]


def defectos_cap4() -> list[tuple[str, str, str]]:
    """Los defectos del capítulo 4, construidos DESDE su precálculo.

    Cubre las familias de los anteriores y estrena TRES que solo este
    capítulo puede probar:

     23. **la tabla de respaldo de los dos mapas del módulo 5**, que es la
         única vía al dato de quien no ve los dos lienzos: el módulo
         afirma que la rebaraja conserva el conteo de cada celda y remata
         con «Míralos». Sin la tabla, esa afirmación no es comprobable
         para ese lector, y el capítulo entero se apoya en ella;
     24. **la corrección de borde declarada**, que es la decisión cara de
         la Fase 3: si desaparece la frase, el capítulo usa traslación y
         no lo dice, que es exactamente el atajo silencioso que la
         decisión existe para no dar;
     25. **la aritmética del p-valor mínimo**, sin la cual el módulo 11
         deja de explicar por qué 1/(nsim+1) no es una convención.

    UNA FAMILIA QUE AQUÍ NO SE PUEDE PROBAR, y se dice en voz alta: los
    siete mapas de este capítulo son de modo `puntos` y **ninguno
    clasifica**, así que no hay un solo corte de clase que alterar. La
    inyección 9 —el corte del `.geomapa` cambiado— no tiene sujeto en el
    capítulo 4. La rama hermana sí se ejercita: el `n` declarado que deja
    de cuadrar con su geometría.
    """
    D = json.loads((SALIDAS / "cap4_datos.json").read_text(encoding="utf-8"))
    S = json.loads((SALIDAS / "cap4_soluciones.json").read_text(encoding="utf-8"))
    KS = json.loads((SALIDAS / "cap4_kanillo2d_resumen.json").read_text(encoding="utf-8"))
    m1, m2, m3, m5 = D["m1"], D["m2"], D["m3"], D["m5"]
    m7, m8, m9, m10, m11 = D["m7"], D["m8"], D["m9"], D["m10"], D["m11"]

    def f(x, d=5):
        return f"{float(x):.{d}f}"

    def perturba(x, d=5):
        t = f(x, d)
        return t[:-1] + ("1" if t[-1] != "1" else "2")

    nv = m11["nivel"]
    return [
        # --- R4 · T4.1 (las fuentes) -----------------------------------
        ("R4 · vuelve el teorema de Slivnyak, sin fuente leída",
         "La consecuencia es que", "Por el teorema de Slivnyak, la consecuencia es que"),
        ("R4 · la regla del χ² vuelve a «al menos 5»",
         "más de 5 puntos esperados en cada una", "al menos 5 puntos esperados en cada una"),
        ("R4 · los pinos vuelven a ser aleatorios",
         "compatibles con CSR y su L − r", "aleatorios y su L − r, que son aleatorios,"),
        ("R4 · la banda vuelve a ser un intervalo al 95 %",
         "banda de <strong>aceptación</strong>", "banda que es un intervalo al 95 %"),
        ("R4 · desaparece que la banda no es un intervalo de confianza",
         "No es un intervalo de confianza", "Es como un intervalo de confianza"),
        ("R4 · desaparece que la nula es compuesta", "<strong>compuesta</strong>", "<strong>de una sola pieza</strong>"),
        ("R4 · la tasa de rechazo con n libre, inventada",
         f"<strong>{float(nv['libre_pct']):.2f}</strong> %", "<strong>3.9173</strong> %"),
        ("R4 · la diferencia de nivel vuelve a leerse como ruido", "no es ruido", "es solo ruido"),
        ("R4 · con n libre se rechaza MÁS veces", "rechaza CSR menos veces de lo que dice", "rechaza CSR más veces de lo que dice"),
        ("R4 · el contraste condicionado deja de ser exacto", "condicionado a n sí es exacto", "condicionado a n no es exacto"),
        ("R4 · la tasa de n libre se le atribuye a n fijo", "Con n libre rechaza CSR el", "Con n fijo rechaza CSR el"),
        ("R4 · el p con n libre peca por bajo", "algo mayor que el verdadero", "algo menor que el verdadero"),
        ("R4 · los contrastes pasan a simular con n fijo", "simulan con n libre", "simulan con n fijo"),
        ("R4 · h vuelve a ser lo que se suaviza a cada lado", "Ese h no es lo", "Ese h es justo lo"),
        ("R4 · los duplicados solo se notan en r = 0", "pesan también más lejos", "no pesan más lejos"),
        ("R4 · los duplicados cambian F", "La F no cambia", "La F también cambia"),
        ("R4 · el segundo tope se achaca al borde", "que no viene del borde", "que también viene del borde"),
        ("R4 · desaparece la cita de la p. 390",
         'data-loc="p. 390"', 'data-loc="p. 9390"'),
        # --- 1. Dentro de una fórmula de KaTeX. El punto ciego. --------
        # La lambda urbana aparece DOS veces con dos redondeos distintos:
        # a cinco decimales en la prosa y a cuatro dentro de la fórmula.
        # Ésta es la de la fórmula, que es la que el auditor de DOE no
        # miraba.
        ("cifra inventada DENTRO de una fórmula de KaTeX",
         f"= {f(m1['urbana']['lambda_km2'], 4)}\\ \\text{{sedes/km}}^2",
         f"= {perturba(m1['urbana']['lambda_km2'], 4)}\\ \\text{{sedes/km}}^2"),
        # --- 2. En el texto corrido -----------------------------------
        ("el área de la ventana urbana, cambiada en la prosa",
         f"<strong>{f(m1['urbana']['area_km2'])}</strong> km²",
         f"<strong>{perturba(m1['urbana']['area_km2'])}</strong> km²"),
        ("el factor entre las dos intensidades, cambiado",
         f"<strong>{f(m1['factor_lambda'])}</strong>",
         f"<strong>{perturba(m1['factor_lambda'])}</strong>"),
        ("el índice de dispersión de los cuadrantes, cambiado",
         f"<strong>{f(m2['urbana']['dispersion'])}</strong>",
         f"<strong>{perturba(m2['urbana']['dispersion'])}</strong>"),
        ("la R de Clark-Evans de las sedes, cambiada en su tabla",
         f"<strong>{f(m3['bogota']['clark_evans'])}</strong>",
         f"<strong>{perturba(m3['bogota']['clark_evans'])}</strong>"),
        ("el átomo de G en r = 0, cambiado",
         f"<strong>{f(m7['bogota']['g_emp_en_cero'], 6)}</strong>",
         f"<strong>{perturba(m7['bogota']['g_emp_en_cero'], 6)}</strong>"),
        ("el máximo de g sobre las secuoyas, cambiado",
         f"<strong>{f(m9['redwood']['g_max'])}</strong>",
         f"<strong>{perturba(m9['redwood']['g_max'])}</strong>"),
        ("el sesgo máximo de la K sin corregir, cambiado",
         f"<strong>{f(m10['sesgo_max_pct'])}</strong> %",
         f"<strong>{perturba(m10['sesgo_max_pct'])}</strong> %"),
        ("el porcentaje de simulaciones nulas que se salen, cambiado",
         f"<strong>{f(m11['tasa_salida_bogota']['pct'])}</strong> %",
         f"<strong>{perturba(m11['tasa_salida_bogota']['pct'])}</strong> %"),
        ("cuánto se ensancha la banda por defecto, cambiado",
         f"—{f(m11['escala_resumen']['veces_defecto'])} veces",
         f"—{perturba(m11['escala_resumen']['veces_defecto'])} veces"),
        # --- 3. En la solución de un ejercicio ------------------------
        # LAS DOS ESTABAN MUERTAS y la prueba lo decía en voz baja: apuntaban
        # al valor CRUDO del JSON —370.0898165101— y la tabla de la solución
        # publica la cifra REDONDEADA a cinco decimales, que es la regla de
        # la casa. «El texto a sustituir no aparece», 28 de 30 en cap4, y por
        # tanto dos comprobaciones del auditor de texto que nadie había visto
        # fallar nunca. Lo encontró la auditoría A8 del Taller 2 al correr el
        # arnés entero en vez de mirar solo su propia lista. Y la perturbación
        # iba al décimo decimal, que a cinco se redondea al mismo número: por
        # eso las dos partes —el objetivo y el sustituto— van con f() y con la
        # perturbación por defecto.
        ("una cifra de la solución del ejercicio 1",
         f"<span style=\"display:block; max-width:44cqw;\">{f(S['e1']['pasos'][3]['valor'])}</span>",
         f"<span style=\"display:block; max-width:44cqw;\">{perturba(S['e1']['pasos'][3]['valor'])}</span>"),
        ("una cifra de la solución del ejercicio 4",
         f"<span style=\"display:block; max-width:44cqw;\">{f(S['e4']['pasos'][4]['valor'])}</span>",
         f"<span style=\"display:block; max-width:44cqw;\">{perturba(S['e4']['pasos'][4]['valor'])}</span>"),
        # --- 4. Un tema del temario que desaparece --------------------
        ("el capítulo deja de hablar del MAUP",
         "MAUP", "problema-de-la-unidad", True),
        ("el capítulo deja de nombrar la correlación de pares",
         "correlación de pares", "la otra función", True),
        ("el capítulo deja de nombrar el test de desviación global",
         "desviación global", "el otro contraste", True),
        # --- 5. Una fuente que desaparece -----------------------------
        ("desaparece la cita a Ripley", "Ripley", "un autor", True),
        ("desaparece la cita a Besag", "Besag", "otro autor", True),
        ("desaparece la cita a Donnelly", "Donnelly", "la del libro", True),
        # --- 6. Accesibilidad -----------------------------------------
        # El ancla es la descripción del lienzo (M9, 2026-10-27): con la etiqueta
        # vieja, que era el título, la inyección no encontraba nada que cambiar.
        ("un <canvas> se queda sin aria-label",
         'aria-label="Gráfico de línea contra la distancia r, con dos grupos de botones',
         'data-label="Gráfico de línea contra la distancia r, con dos grupos de botones'),
        ("el marcador del quiz se aplana dentro del resumen",
         '<div class="quiz-resumen" role="status" hidden></div>\n        <div class="quiz-marcador">',
         '<div class="quiz-resumen" role="status" hidden>\n        <div class="quiz-marcador">'),
        # --- 23. LA TABLA DE RESPALDO DEL MÓDULO 5 --------------------
        ("los dos mapas del módulo 5 se quedan sin tabla de respaldo",
         ", tabla: function () {", ", sinTabla: function () {", True),
        # --- 10. El .geomapa: el n que deja de cuadrar ----------------
        ("el n declarado del patrón urbano deja de cuadrar con su geometría",
         f'"n": {m1["urbana"]["n"]}, "pts"',
         f'"n": {m1["urbana"]["n"] - 4}, "pts"'),
        # --- EL PESO, con su tope propio desde el 2026-10-02 ----------
        # Hasta entonces este capítulo no inyectaba el ensamblado
        # desbocado, así que su comprobación de peso nunca se había visto
        # fallar. Con el tope subido a 760 KB, a 820 con la animación
        # de K y g (2026-10-07), a 850 con los mapas descritos y a 960 con
        # las reglas de las gráficas (2026-11-17), hay que demostrar que
        # sigue mordiendo: 905.6 + 312 queda por encima (2026-12-07, con el
        # formato de los números de los gráficos). La rama de la animación traía su
        # propia inyección de peso; las dos se fundieron en esta.
        ("el documento desbocado",
         "  <script>", "  <script>\n    // " + "x" * 320000 + "\n"),
        # --- 11. La codificación --------------------------------------
        ("una tilde se convierte en bytes crudos",
         "Perímetro urbano", "Per<c3><ad>metro urbano"),
        ("una tilde se convierte en el escape <U+00ED> de R",
         "Perímetro urbano", "Per<U+00ED>metro urbano", True),
        # --- 12. Afirmaciones que el capítulo no puede dejar de decir --
        ("desaparece que ignorar el borde no añade ruido sino dirección",
         "no añade ruido", "no cambia gran cosa", True),
        ("desaparece la razón del signo del sesgo",
         "solo puede contar de menos", "cuenta de más o de menos", True),
        # --- 24. LA CORRECCIÓN DECLARADA, la decisión cara de la Fase 3
        # OJO CON LA MAYÚSCULA Y CON EL SALTO DE LÍNEA. El auditor busca
        # sobre `texto_plano`, que va en minúsculas y con los espacios
        # colapsados; el arnés sustituye sobre el HTML CRUDO, donde la
        # frase abre oración y la siguiente lleva un salto y ocho espacios
        # en medio. Escribir aquí la forma del auditor da «el texto a
        # sustituir no aparece», que es un fallo de la prueba disfrazado
        # de fallo del capítulo.
        # --- R3: cuatro de los errores que sembró su verificación ------
        ("la integral del sesgo de borde gana un 1/|W|",
         r"\frac{|W \cap (W+h)|}{|W|}\,dh", r"\frac{|W \cap (W+h)|}{|W|^2}\,dh", True),
        ("el término del borde cambia de coeficiente", r"\frac{8r^3}{3}", r"\frac{4r^3}{3}", True),
        ("la dependencia entre las sedes impide la estacionariedad (D4)",
         "podría serlo", "tampoco lo es", True),
        ("la isotrópica deja de pedir isotropía", "pide algo más, que", "pide lo mismo, que", True),
        ("desaparece que la corrección elegida es una decisión declarada",
         "Es una decisión del analista, que se declara", "Es lo que se suele hacer", True),
        # --- 25. LA ARITMÉTICA DEL P-VALOR MÍNIMO --------------------
        ("desaparece que el p-valor mínimo es aritmética y no convención",
         "aritmética.", "lo habitual.", True),
        ("desaparece que subir nsim cambia de contraste",
         "cambia de contraste", "afina la misma banda", True),
        # --- 7. El enlace local roto ---------------------------------
        ("el enlace al capítulo 3 apunta a un archivo que no existe",
         'href="capitulo-3-cartografia-maup.html"',
         'href="capitulo-3-cartografia-maupp.html"'),
        # --- La animación de K y g (2026-10-02) ------------------------
        # Las cifras salen del RESUMEN de la animación, que es lo único de ella que lee el
        # auditor de cifras; las frases, de las cuatro afirmaciones que entraron con ella.
        # El último dígito va a 9 y no a 2: «1.83822» ya está en el índice del auditor como una
        # comparación derivada de cap4_datos (el punto ciego de `mide_punto_ciego.py`), y la
        # perturbación de siempre se colaba sin que el defecto fuera de la cifra.
        ("K/πr² de las secuoyas donde g vuelve a 1, cambiado",
         f"<strong>{f(KS['secuoyas_k_razon_g_vuelve'])}</strong>",
         f"<strong>{f(KS['secuoyas_k_razon_g_vuelve'])[:-1]}9</strong>"),
        ("K/πr² de las secuoyas al final del barrido, cambiado",
         f"{f(KS['secuoyas_k_razon_final'])} al final", f"{perturba(KS['secuoyas_k_razon_final'])} al final"),
        ("la K sin corregir entre la corregida, cambiada",
         f"<strong>{f(KS['secuoyas_sin_sobre_con_final'])}</strong>",
         f"<strong>{perturba(KS['secuoyas_sin_sobre_con_final'])}</strong>"),
        ("desaparece por qué K arrastra (un disco grande contiene a los pequeños)",
         "contiene a todos los pequeños", "es otro disco distinto"),
        ("desaparece que donde g vuelve a 1 K sigue por encima",
         "vale allí todavía", "vale allí ya solo"),
        ("desaparece que la cuenta del anillo y g no tienen por qué coincidir",
         "no tienen por qué coincidir", "coinciden siempre"),
        ("desaparece que sin el peso el borde solo esconde vecinos",
         "esconder vecinos", "inventar vecinos"),
        # La auditoría de las cinco animaciones (2026-10-02)
        ("pcf vuelve a ser «solo un núcleo» (sin la corrección de borde)",
         "corrige el borde con el\n        mismo peso de traslación", "suaviza el borde con el\n        mismo núcleo de siempre", True),
        ("desaparece que la animación no juzga si una desviación es ruido",
         "no la animación", "ni hace falta", True),
        ("se cae del temario la sección del disco, punto a punto",
         "El disco, punto a punto", "Un disco cualquiera", True),
        # --- LA COMA DECIMAL (2026-09-25). El titular inventado del
        # ejercicio 1 y del quiz iba con coma; se decidió punto, porque el
        # estudiante lo compara con lambdas que la página escribe con punto.
        ("el titular del ejercicio 1 vuelve a la coma",
         "hay 1.9 colegios oficiales por kilómetro", "hay 1,9 colegios oficiales por kilómetro"),
        ("el titular del quiz vuelve a la coma",
         "«en Bogotá hay 5.7 sedes educativas por km²»", "«en Bogotá hay 5,7 sedes educativas por km²»"),
    ]


def defectos_cap5() -> list[tuple[str, str, str]]:
    """Los defectos del capítulo 5, construidos DESDE su precálculo.

    Cubre las familias de los anteriores y estrena SEIS que solo este
    capítulo puede probar, todas alrededor de lo que estrena el capítulo:
    superficies en vez de geometría.

     26. **un CORTE DE CLASE del `.geomapa` cambiado.** La familia 9 del
         fixture llevaba sin sujeto desde el capítulo 1: los mapas de los
         capítulos 1 a 4 son de puntos y **ninguno clasifica**, así que no
         había un solo corte que alterar —el auditor del 4 lo dejó dicho
         en voz alta—. Los tres rásteres de éste sí clasifican, y aquí la
         rama se ejercita por fin sobre un sujeto de verdad.
     27. **un σ del deslizador que deja de casar con el del dato.** Es la
         trampa de T1.2 y T1.3 en su tercera forma: no emparejar por
         índice, sino emparejar por una clave escrita dos veces. El
         `find()` del navegador devolvería `undefined` y el mapa saldría
         **en blanco con la consola limpia**.
     28. **una superficie con escala de color propia.** Las siete
         comparten escala a propósito: normalizada cada una contra su
         máximo, las siete saldrían igual de intensas y el mapa afirmaría
         justo lo contrario que la tabla del módulo 2.
     29. **una superficie que llega sin empaquetar.** El decodificador de
         la plantilla espera `zqm`/`zqd`; con el array `zq` entero
         dibujaría en blanco, otra vez sin un error en consola.
     30. **la tabla de respaldo del deslizador**, que es la única vía al
         dato de quien no ve el lienzo: el módulo 2 dice «mueve el
         deslizador y mira la ciudad», y de sus siete máximos la prosa
         solo publica el primero y el último. Es el A.20.2 del capítulo 4
         en este capítulo.
     31. **el `niveles` del mapa por sector**, sin el cual un código de
         marca no se puede contrastar contra nada.

    UNA FAMILIA QUE AQUÍ NO SE PUEDE PROBAR, y se dice en voz alta: la 1,
    la cifra inventada DENTRO de una fórmula de KaTeX. Este capítulo
    publica cinco fórmulas y **ninguna lleva una medición dentro**: sus
    únicos dígitos son estructurales —el 1 de `\\frac{1}{e(u)}`, el `i=1`
    de un sumatorio, los subíndices de `\\lambda_1` y `\\beta_0`—. Cambiar
    uno rompería la matemática, no fabricaría una cifra falsa, y además
    caería bajo la regla del entero pequeño del propio auditor: la
    inyección sería INERTE. La rama sí está ejercitada, por los capítulos
    1 a 4, que publican cifras medidas dentro de sus fórmulas.
    """
    D = json.loads((SALIDAS / "cap5_datos.json").read_text(encoding="utf-8"))
    S = json.loads((SALIDAS / "cap5_soluciones.json").read_text(encoding="utf-8"))
    M = json.loads((SALIDAS / "cap5_mapas.json").read_text(encoding="utf-8"))
    SIM = json.loads((SALIDAS / "cap5_simulacro.json").read_text(encoding="utf-8"))
    # la versión estrecha de la figura de la 11, tal como viaja en el documento: dentro de un JSON, con las comillas escapadas
    estrecha_11 = json.dumps(re.search(r'<img [^>]*class="figura-estrecha"[^>]*>', SIM["preguntas"][10]["enunciado"]).group(0),
                             ensure_ascii=False)[1:-1]
    m1, m3, m4, m6 = D["m1"], D["m3"], D["m4"], D["m6"]
    m7, m8, m9, m10, m11 = D["m7"], D["m8"], D["m9"], D["m10"], D["m11"]
    dv = {d["modelo"]: d for d in m11["divergencia"]}

    def f(x, d=5):
        return f"{float(x):.{d}f}"

    def perturba(x, d=5):
        t = f(x, d)
        return t[:-1] + ("1" if t[-1] != "1" else "2")

    # Una cifra en notación científica se perturba en su MANTISA, no en su
    # exponente: cambiar 1.794e-10 por 1.794e-11 daría un número de otro
    # orden, que es un defecto mucho más grosero que el que se quiere
    # imitar —el dígito mal copiado—.
    def perturba_g(x):
        t = f"{abs(float(x)):g}"
        mant, _, exp = t.partition("e")
        mant = mant[:-1] + ("1" if mant[-1] != "1" else "2")
        return mant + ("e" + exp if exp else "")

    return [
        # --- 2. En el texto corrido -----------------------------------
        ("el área de la ventana de Kennedy, cambiada en la prosa",
         f"<strong>{f(m1['ventana']['area_km2'], 2)}</strong> km²",
         f"<strong>{perturba(m1['ventana']['area_km2'], 2)}</strong> km²"),
        ("cuánto discrepan los cuatro selectores sobre la ciudad, cambiado",
         f"<strong>{f(m3['urbana']['razon'])}</strong> veces",
         f"<strong>{perturba(m3['urbana']['razon'])}</strong> veces"),
        ("la horquilla entre corregir y no corregir el borde, cambiada",
         f"<strong>{f(m4['horquilla_pct'])}</strong> puntos porcentuales",
         f"<strong>{perturba(m4['horquilla_pct'])}</strong> puntos porcentuales"),
        # Dos diezmilésimas y no el último dígito a «1»: con la rejilla de la
        # ciudad (M6-7, 2026-10-27) la mediana es 0.3090, y 0.3091 coincide con
        # el reparto de un punto de la curva rhohat de `bei` (0.30908 %), que
        # el índice de derivadas admite. La inyección no habría medido nada.
        # Y tres, no dos (2026-11-02): con la tabla de P(oficial) por localidad
        # que lee «Describir el mapa», 0.3092 es también la razón entre el
        # porcentaje de área con mayoría oficial de Suba y su proporción media
        # (0.0580 / 0.1877), una comparación sin sentido que el índice admite
        # porque las dos cifras viven en el mismo objeto.
        ("la mediana de la superficie de P(oficial), cambiada",
         f"<strong>{f(m6['bogota']['p_mediana'], 4)}</strong>",
         f"<strong>{f(m6['bogota']['p_mediana'] + 0.0003, 4)}</strong>"),
        ("la razón del bulto de la curva rhohat colombiana, cambiada",
         f"<strong>{f(m7['bogota']['curva']['razon_bulto'])}</strong> veces",
         f"<strong>{perturba(m7['bogota']['curva']['razon_bulto'])}</strong> veces"),
        ("cuánto mueve la cuadratura al coeficiente, cambiado",
         f"<strong>{f(m8['cuadratura']['rango_pendiente_en_ee'])}</strong> errores estándar",
         f"<strong>{perturba(m8['cuadratura']['rango_pendiente_en_ee'])}</strong> errores estándar"),
        # LA RAMA NUEVA DEL NÚCLEO (T3.6): una cifra en notación
        # científica. Hasta este capítulo el índice guardaba la mantisa
        # suelta y el extractor se llevaba el literal entero, así que
        # ninguna de estas se podía respaldar. Sin esta inyección, el
        # arreglo no tendría quien lo vigile.
        ("el número de condición del ajuste crudo, cambiado en su mantisa",
         f"<strong>{m9['crudo']['cond_reciproco']:g}</strong>",
         f"<strong>{perturba_g(m9['crudo']['cond_reciproco'])}</strong>"),
        ("cuánto mejora el condicionamiento al centrar, cambiado",
         f"<strong>{m9['mejora_condicion']:g}</strong> veces mejor",
         f"<strong>{perturba_g(m9['mejora_condicion'])}</strong> veces mejor"),
        ("el primer radio en que la K se sale de la banda, cambiado",
         f"<strong>{f(m10['primer_r_fuera_m'])}</strong> m",
         f"<strong>{perturba(m10['primer_r_fuera_m'])}</strong> m"),
        ("cuántas veces más rápido es el ajuste con traslación, cambiado",
         f"<strong>{f(dv['Thomas']['veces_mas_rapido'])}</strong> veces más rápido",
         f"<strong>{perturba(dv['Thomas']['veces_mas_rapido'])}</strong> veces más rápido"),
        ("el índice de dispersión del Hawkes, cambiado",
         f"<strong>{f(m11['hawkes']['dispersion_hawkes'])}</strong>",
         f"<strong>{perturba(m11['hawkes']['dispersion_hawkes'])}</strong>"),
        # --- 3. En la solución de un ejercicio ------------------------
        ("una cifra de la solución del ejercicio 2",
         f"<td>{S['e2']['pasos'][2]['valor']:g}</td>",
         f"<td>{perturba(S['e2']['pasos'][2]['valor'], 10)}</td>"),
        ("una cifra de la solución del ejercicio 5",
         f"<td>{S['e5']['pasos'][4]['valor']:g}</td>",
         f"<td>{perturba(S['e5']['pasos'][4]['valor'], 10)}</td>"),
        # --- 4. Un tema del temario que desaparece --------------------
        ("el capítulo deja de hablar de rhohat",
         "rhohat", "la-otra-curva", True),
        ("el capítulo deja de nombrar el contraste mínimo",
         "contraste mínimo", "el otro ajuste", True),
        ("el capítulo deja de formular el proyecto integrador",
         "proyecto integrador", "trabajo de fin de bloque", True),
        # --- 5. Una fuente que desaparece -----------------------------
        ("desaparece la cita a Cronie", "Cronie", "un autor", True),
        ("desaparece la cita a Berman", "Berman", "otro autor", True),
        ("desaparece la cita a Ogata", "Ogata", "cierto autor", True),
        # --- 6. Accesibilidad -----------------------------------------
        ("un <canvas> se queda sin aria-label",
         'aria-label="Kennedy: las 262 sedes',
         'data-label="Kennedy: las 262 sedes'),
        ("el marcador del quiz se aplana dentro del resumen",
         '<div class="quiz-resumen" role="status" hidden></div>\n        <div class="quiz-marcador">',
         '<div class="quiz-resumen" role="status" hidden>\n        <div class="quiz-marcador">'),
        # --- 26. EL CORTE DE CLASE, por fin con sujeto ----------------
        ("un corte de clase del ráster de proporción deja de ser el de R",
         '"cortes": [0, ' + f"{M['proporcion_oficial']['cortes'][1]:g}",
         '"cortes": [0, ' + perturba_g(M['proporcion_oficial']['cortes'][1])),
        # --- 10. El .geomapa: el n que deja de cuadrar ----------------
        ("el n declarado del patrón por sector deja de cuadrar con su geometría",
         f'"n": {M["sector_puntos"]["n"]}, "pts"',
         f'"n": {M["sector_puntos"]["n"] - 3}, "pts"'),
        # --- 31. Los niveles de la marca ------------------------------
        ("el mapa por sector se queda sin los niveles de su marca",
         '"niveles": ["privado"', '"_niveles": ["privado"'),
        # --- 27, 28, 29, 30. Las siete superficies del deslizador -----
        ("un σ del deslizador deja de casar con el del dato",
         # Con «, "escala_comun"» detrás: el foco del módulo 2 publica el
         # mismo σ antes, y sin el ancla la sustitución caía en él.
         f'"sigma_m": {json.dumps(D["m2"]["familia"]["sigmas_m"][0])}, "escala_comun"',
         f'"sigma_m": {perturba(D["m2"]["familia"]["sigmas_m"][0], 4)}, "escala_comun"'),
        ("una superficie del deslizador se queda con escala propia",
         '"escala_comun"', '"escala_propia"'),
        ("una superficie del deslizador llega sin empaquetar",
         '"zqd"', '"zq"'),
        ("el deslizador se queda sin su tabla de respaldo",
         ", tabla: function () {", ", sinTabla: function () {", True),
        # --- 11. La codificación --------------------------------------
        ("una tilde se convierte en bytes crudos",
         "núcleos", "n<c3><ba>cleos"),
        ("una tilde se convierte en el escape <U+00FA> de R",
         "núcleos", "n<U+00FA>cleos", True),
        # --- 12. Afirmaciones que el capítulo no puede dejar de decir --
        ("desaparece que «el ancho óptimo» no es una propiedad del patrón",
         "no es una propiedad del patrón", "es difícil de elegir", True),
        ("desaparece que las tres correcciones dan mapas igual de plausibles",
         "las tres salen plausibles", "cuesta distinguirlos", True),
        ("desaparece que la masa que se pasa es de las sedes y no del método",
         "Que la masa se pase no es una propiedad del método", "Que la masa se pase es una propiedad del método", True),
        ("desaparece que llamar «demanda» a un mapa es una decisión",
         "es una decisión, no una descripción", "conviene pensarlo", True),
        ("desaparece qué es un residuo en un proceso puntual",
         "No hay un residuo por observación", "Los residuos salen aparte", True),
        ("desaparece que cambiar la corrección de kppm es otra respuesta",
         "es otra respuesta", "tarda menos", True),
        ("desaparece que la fuente del caso trabajado no llegó",
         "La fuente no llegó", "La fuente se consultó", True),
        # La segunda revisión (M2 y M4): la z del 9 con conglomerado y la
        # banda leída entera. Una afirmación que desaparece y dos cifras.
        ("desaparece que con conglomerado no hay evidencia del gradiente",
         "del gradiente este-oeste no hay evidencia",
         "del gradiente este-oeste la evidencia se matiza", True),
        ("la tasa de salida de la banda leída entera, cambiada",
         f"<strong>{f(m10['tasa_salida']['pct'], 5)} %</strong>",
         f"<strong>{perturba(m10['tasa_salida']['pct'], 5)} %</strong>"),
        ("el n efectivo del gradiente, cambiado",
         f"<strong>{f(m11['tendencia']['n_efectivo'])}</strong> independientes",
         f"<strong>{perturba(m11['tendencia']['n_efectivo'])}</strong> independientes"),
        # M3: la verosimilitud por dentro del módulo 8. Dos afirmaciones que
        # desaparecen y tres cifras: la EMV forzada, la ciudad sin contar y
        # lo que la distancia «gana» por AIC de ppm.
        ("desaparece que el área de las teselas vacías no la cuenta nadie",
         "<strong>Su área no la cuenta nadie.</strong>",
         "<strong>Su área se reparte entre las vecinas.</strong>", True),
        ("desaparece que el constante también necesita su cuadratura",
         "ajusta sin ninguna si no se le obliga",
         "ajusta con la suya propia", True),
        ("la EMV del homogéneo forzado por la cuadratura, cambiada",
         f"<strong>{f(m8['forzado']['lambda_km2'])}</strong> sedes por km²",
         f"<strong>{perturba(m8['forzado']['lambda_km2'])}</strong> sedes por km²"),
        ("la ciudad que la cuadratura deja sin contar, cambiada",
         f"<strong>{f(m8['cuadratura']['tabla'][1]['sin_contar_km2'])}</strong> km² de ciudad",
         f"<strong>{perturba(m8['cuadratura']['tabla'][1]['sin_contar_km2'])}</strong> km² de ciudad"),
        ("lo que la distancia gana por AIC de ppm, cambiado",
         f"<strong>{f(m8['comparacion']['gana_distancia_ppm'])}</strong> puntos",
         f"<strong>{perturba(m8['comparacion']['gana_distancia_ppm'])}</strong> puntos"),
        # M5: cada pregunta de los enunciados tiene su respuesta en el panel.
        # Una respuesta que deja de pintarse como tal, otra que dice algo
        # distinto de su JSON, dos afirmaciones que se caen y una cifra
        # nueva de la tabla del ejercicio 3.
        ("una respuesta de ejercicio deja de publicarse como tal",
         '<p class="ejercicio-respuesta"><strong>¿Cuál de los dos ajustes',
         '<p class="ejercicio-nota"><strong>¿Cuál de los dos ajustes'),
        ("una respuesta publicada deja de decir lo que su JSON",
         "El desplazado: el original da", "El original: el desplazado da"),
        ("desaparece que no hay ancho óptimo que publicar",
         "No hay ancho que publicar.", "Ese es el ancho.", True),
        # La auditoría de las cinco animaciones (2026-10-02): vuelve la frase de antes, «y por eso el máximo baja».
        ("al abrir σ vuelve a «bajar el máximo» sin más",
         "la reparte: los picos bajan y los valles se llenan", "la reparte, y por eso el máximo baja", True),
        ("desaparece que con el disco el pico puede subir",
         "el pico puede subir a", "el pico baja igual a", True),
        ("desaparece qué le hace el conglomerado a la z",
         "se multiplica por unas diez", "se queda como estaba", True),
        ("la z de kppm con traslación del ejercicio 3, cambiada",
         f"<td>{S['e3']['solucion']['kppm']['traslacion']['z']:g}</td>",
         f"<td>{perturba(S['e3']['solucion']['kppm']['traslacion']['z'], 10)}</td>"),
        # M6 (2026-09-25): la coma decimal, por sus dos puertas. La cifra
        # sigue siendo la misma —`cifras()` lee «66,3» como 66.3 y la da
        # por buena—, así que solo la caza la comprobación del separador.
        ("vuelve una coma decimal a la prosa",
         "un <strong>66.3 %</strong>", "un <strong>66,3 %</strong>"),
        ("un formateador de las lecturas vuelve a escribir coma",
         "toExponential(d == null ? 2 : d);",
         "toExponential(d == null ? 2 : d).replace('.', ',');"),
        # (2026-09-26) el decimal con coma seguido de una coma de
        # puntuación: el patrón de M6 lo dejaba pasar, y así sobrevivió
        # «sigma = 0,5, 1 y 2» en el enunciado del E2.
        ("vuelve una coma decimal seguida de una coma de puntuación",
         "sigma = 0.5, 1 y 2", "sigma = 0,5, 1 y 2"),
        # 2026-09-26: el módulo 9 publicaba «Ajustar con `ppm`», acentos
        # graves incluidos, en su h2 y en el índice lateral. Una inyección
        # por comprobación, y una tercera en el SUBTÍTULO, que es la otra
        # línea del índice y la que el capítulo 6 tiene rota.
        ("un h2 de módulo vuelve a publicar acentos graves",
         ">Ajustar con <code>ppm</code>\n", ">Ajustar con `ppm`\n"),
        ("un título del índice lateral vuelve a publicar acentos graves",
         'title: "Ajustar con <code>ppm</code>"', 'title: "Ajustar con `ppm`"'),
        ("un subtítulo del índice lateral publica acentos graves",
         'subtitle: "Residuos, K inhomogénea y', 'subtitle: "Residuos, `Kinhom` y'),
        # --- LOS MECANISMOS QUE NINGÚN CAPÍTULO HABÍA VISTO FALLAR ---
        # El arnés imprime cuántas comprobaciones se ha visto caer, y al
        # mirar la lista de este capítulo quedaban dentro de `geomapas()`
        # y de `accesibilidad()` mecanismos enteros que nadie había
        # tumbado nunca: no instancias repetidas de algo ya demostrado,
        # sino caminos de código distintos. Se atacan aquí uno a uno.
        ("un contenedor .geomapa se queda sin su registro",
         'data-geomapa="cap5-oferta"', 'data-geomapa="cap5-oferta-2"'),
        ("un .geomapa deja de declarar su modo",
         '{"modo": "rejilla", "titulo": "Proporción',
         '{"_modo": "rejilla", "titulo": "Proporción'),
        ("un ráster se queda sin sus cortes de clase",
         '"rango": [0, 1], "cortes"', '"rango": [0, 1], "_cortes"'),
        ("el mapa por sector deja de declarar el tipo de su marca",
         '"marcas_tipo": "categoria"', '"marcas_tipo": "vaya usted a saber"'),
        ("ningún mapa declara ya su etiqueta accesible",
         "etiqueta: ", "rotulo: ", True),
        ("el capítulo deja de declarar que los cortes los calcula classInt",
         "classInt", "otra-cosa", True),
        ("la geometría de un mapa se sale de su presupuesto",
         '"pts": [', '"relleno": "' + "x" * 130_000 + '", "pts": ['),
        # El ancla es la etiqueta descriptiva del simulador del pico (M9): con
        # la vieja, que era su título, la inyección no encontraba nada que cambiar.
        ("un <canvas> se queda sin role=\"img\"",
         '<canvas role="img" aria-label="Gráfico de línea con el área rellena',
         '<canvas aria-label="Gráfico de línea con el área rellena'),
        ("un desplegable de ejercicio pierde su aria-controls",
         'aria-expanded="false" aria-controls="cap5-e1-sol"',
         'aria-expanded="false" data-controls="cap5-e1-sol"'),
        # LA FAMILIA 1 POR SU OTRA PUERTA (T3.6). No es «una cifra falsa
        # dentro de una fórmula» —este capítulo no publica ninguna cifra
        # medida dentro de KaTeX— sino lo que la haría INVISIBLE: un `<`
        # sin escapar dentro de una fórmula, tras el cual el despojador de
        # etiquetas se traga todo hasta el siguiente `>`. La fórmula de
        # Hawkes lo llevaba, y por eso existe ahora la guarda del núcleo.
        ("una fórmula recupera su «<» sin escapar",
         r"\sum_{t_i &lt; t}", r"\sum_{t_i < t}"),
        ("un bloque de pestañas R/Python se queda sin role=tablist",
         'class="code-tabs-nav" role="tablist" aria-label="La ventana de Kennedy',
         'class="code-tabs-nav" aria-label="La ventana de Kennedy'),
        ("un bloque de autoevaluación se queda sin su marcado",
         '<div class="quiz" data-quiz="cap5-quiz">',
         '<div class="cuestionario" data-quiz="cap5-quiz">'),
        # --- 7. El enlace local roto ---------------------------------
        ("el enlace al capítulo 4 apunta a un archivo que no existe",
         'href="capitulo-4-patrones-puntuales.html"',
         'href="capitulo-4-patrones-puntualess.html"'),
        # --- Las figuras del simulacro, en sus dos versiones ---------
        ("la figura de la 11 del simulacro viaja sin su versión estrecha",
         estrecha_11, ""),
        ("la plantilla deja de elegir la figura estrecha en una caja de 220 px",
         "@container (max-width: 399px) {", "@container (max-width: 99px) {"),
        # --- Peso -----------------------------------------------------
        ("el capítulo se pasa de su propio tope de peso",
         "</body>", "<!--" + "y" * 320_000 + "-->\n</body>"),
    ]


def defectos_cap6() -> list[tuple[str, str, str]]:
    """Los defectos del capítulo 6, construidos DESDE su precálculo.

    Cubre las familias de los anteriores y estrena TRES que solo este
    capítulo puede probar, las tres alrededor de lo que estrena: un grafo
    en vez de una superficie.

     32. **una arista del mapa que deja de casar con su módulo.** El mapa
         del constructor publica diez variantes y cada una lleva su
         recuento; si el del mapa deja de ser el de la prosa, el
         estudiante ve un grafo que no es el que la tabla describe. Es la
         forma que toma aquí la trampa de T1.2: dos copias de la misma
         cifra que se pueden desincronizar.
     33. **la tabla de respaldo del constructor, quitada.** Es la única
         vía al dato de quien no ve el lienzo, y el módulo 2 pide
         justamente comparar diez criterios entre sí.
     34. **el `simetrica` de un criterio, invertido en la tabla.** La
         prosa del módulo 4 se apoya en que k = 3 NO es simétrica; una
         tabla que diga lo contrario deja al capítulo contradiciéndose
         consigo mismo sin que nada falle.

    Y DOS INYECCIONES QUE VIVEN EN EL OTRO ARNÉS, no aquí: la variante
    del mapa que pierde sus aristas y el `simetrica` invertido atacan el
    JSON del precálculo, que este auditor no lee —lee el TEXTO—. Las dos
    están en `prueba_auditor_cap6.py`, donde sí tienen sujeto.

    UNA FAMILIA QUE AQUÍ NO SE PUEDE PROBAR, y se dice en voz alta: la
    cifra inventada DENTRO de una fórmula de KaTeX. **Este capítulo no
    publica ninguna fórmula**: sus doce módulos explican vecindad, pesos y
    rezago con tablas y grafos, y la única notación matemática —D⁻¹A— va
    en texto con superíndices. La rama está ejercitada por los capítulos
    1 a 5, que sí publican cifras medidas dentro de sus fórmulas.
    """
    D = json.loads((SALIDAS / "cap6_datos.json").read_text(encoding="utf-8"))
    S = json.loads((SALIDAS / "cap6_soluciones.json").read_text(encoding="utf-8"))
    RS = json.loads((SALIDAS / "cap6_rezago2d_resumen.json").read_text(encoding="utf-8"))
    m1, m2, m3 = D["m1"], D["m2"], D["m3"]
    m4, m5, m7 = D["m4"], D["m5"], D["m7"]
    m9, m10, m11 = D["m9"], D["m10"], D["m11"]
    CR = {c["id"]: c for c in m2["criterios"]}

    def f(x, d=5):
        return f"{float(x):.{d}f}"

    def perturba(x, d=5):
        t = f(x, d)
        return t[:-1] + ("1" if t[-1] != "1" else "2")

    def ent(x):
        return f"{int(round(float(x))):,}".replace(",", "\u202f")

    return [
        # --- 2. En el texto corrido -----------------------------------
        ("la media de CRIME, cambiada en la prosa",
         f"<strong>{f(m1['columbus']['variables']['crime']['media'], 4)}</strong>",
         f"<strong>{perturba(m1['columbus']['variables']['crime']['media'], 4)}</strong>"),
        ("el grado medio de la reina de Columbus, cambiado",
         f"<strong>{f(m3['reina']['grado'], 4)}</strong>",
         f"<strong>{perturba(m3['reina']['grado'], 4)}</strong>"),
        # LOS ENTEROS DE TRES CIFRAS DE ESTE CAPÍTULO NO SON AUDITABLES
        # POR `cifras()`, y se dice en vez de disimularlo con una
        # inyección grotesca. Medido: cambiar «18 parejas» por 331 pasa,
        # y por 8887 se caza. El índice del auditor tiene decenas de
        # miles de entradas —dos JSON con cinco decimales— y un entero
        # corto cae dentro por azar. Es la debilidad que `sin_aritmetica`
        # documenta, aquí con sujeto. Lo que SÍ los protege es
        # `audita_cap6.py`, que los recalcula uno a uno con libpysal.
        ("las parejas que solo tiene la reina, cambiadas a una cifra imposible",
         f"<strong>{ent(m3['solo_reina'])}</strong> parejas",
         "<strong>8 887</strong> parejas"),
        ("los pares no recíprocos de k = 3, cambiados a una cifra imposible",
         f"<strong>{ent(m4['columbus'][2]['asimetricos'])}</strong> pares",
         "<strong>8 913</strong> pares"),
        ("el grado tras simetrizar, cambiado",
         f"<strong>{f(m4['simetrizada_k3']['grado'], 4)}</strong>",
         f"<strong>{perturba(m4['simetrizada_k3']['grado'], 4)}</strong>"),
        ("el umbral sin islas de Columbus, cambiado",
         f"<strong>{f(m2['umbral_sin_islas'], 4)}</strong>",
         f"<strong>{perturba(m2['umbral_sin_islas'], 4)}</strong>"),
        ("el umbral municipal en km, cambiado",
         f"<strong>{f(m5['municipios']['umbral_sin_islas_km'], 1)}</strong> km",
         f"<strong>{f(float(m5['municipios']['umbral_sin_islas_km']) + 313, 1)}</strong> km"),
        ("el grado medio en el umbral municipal, cambiado",
         f"<strong>{f(m5['municipios']['en_el_umbral']['grado'], 1)}</strong>",
         f"<strong>{perturba(m5['municipios']['en_el_umbral']['grado'], 1)}</strong>"),
        ("el peso del vecino de la unidad pequeña, cambiado",
         f"<strong>{f(m7['estilos'][1]['peso_min'], 4)}</strong>",
         f"<strong>{perturba(m7['estilos'][1]['peso_min'], 4)}</strong>"),
        ("la correlación entre la deserción y su rezago, cambiada",
         f"<strong>{f(m10['correlacion'], 4)}</strong>",
         f"<strong>{perturba(m10['correlacion'], 4)}</strong>"),
        ("la desviación del rezago, cambiada",
         f"<strong>{f(m10['wy']['sd'], 4)}</strong>",
         f"<strong>{perturba(m10['wy']['sd'], 4)}</strong>"),
        ("las casillas ocupadas de Columbus, cambiadas",
         f"<strong>{ent(m11['columbus']['no_ceros'])}</strong>",
         "<strong>8 931</strong>"),
        # La animación del rezago (módulo 10): lo que dice la prosa de ella sale de `cap6_rezago2d.json`.
        ("el límite del rezago con la reina, cambiado",
         f"<strong>{f(RS['limite_reina'], 4)}</strong>",
         f"<strong>{perturba(RS['limite_reina'], 4)}</strong>"),
        ("el límite del rezago con la torre, cambiado",
         f"<strong>{f(RS['limite_torre'], 4)}</strong>",
         f"<strong>{perturba(RS['limite_torre'], 4)}</strong>"),
        ("el I de Moran de Columbus, cambiado",
         f"<strong>{f(RS['moran_I'], 4)}</strong>",
         f"<strong>{perturba(RS['moran_I'], 4)}</strong>"),
        ("la correlación entre CRIME y su rezago, cambiada",
         f"{f(RS['moran_cor'], 4)}. No son lo",
         f"{perturba(RS['moran_cor'], 4)}. No son lo"),
        ("el segundo valor propio de W, cambiado",
         f"{f(RS['lambda2_reina'], 4)} (el primero vale 1",
         f"{perturba(RS['lambda2_reina'], 4)} (el primero vale 1"),
        # La auditoría del 2026-10-02: el I de Moran del capítulo 7 (GAL) y lo que da CRIME barajado.
        ("el I de Moran del capítulo 7 (GAL), cambiado",
         f"allí da {f(RS['moran_I_gal'], 4)}",
         f"allí da {perturba(RS['moran_I_gal'], 4)}"),
        ("la contracción mediana con CRIME barajado, cambiada",
         f"sería {f(RS['barajado_razon_sd_mediana'], 4)} de",
         f"sería {perturba(RS['barajado_razon_sd_mediana'], 4)} de"),
        ("la contracción máxima con CRIME barajado, cambiada",
         f"{f(RS['barajado_razon_sd_max'], 4)}: el de CRIME",
         f"{perturba(RS['barajado_razon_sd_max'], 4)}: el de CRIME"),
        ("el cociente de desviaciones de Wy y y, cambiado",
         f"{f(RS['moran_razon_sd'], 4)} veces la de",
         f"{perturba(RS['moran_razon_sd'], 4)} veces la de"),

        # --- 3. En una tabla ------------------------------------------
        ("el grado de la esfera de influencia, cambiado en la tabla",
         f'<td>{ent(CR["esfera"]["pares"])}</td><td>{f(CR["esfera"]["grado"], 4)}</td>',
         f'<td>{ent(CR["esfera"]["pares"])}</td><td>{perturba(CR["esfera"]["grado"], 4)}</td>'),
        ("la suma del estilo S, cambiada en la tabla",
         f'<td>{f(m7["estilos"][2]["suma_total"], 4)}</td>',
         f'<td>{perturba(m7["estilos"][2]["suma_total"], 4)}</td>'),

        # --- 4. En una solución de ejercicio --------------------------
        ("un paso de la solución del ejercicio 1, alterado",
         f'<td>{S["e1"]["pasos"][0]["valor"]:g}</td>',
         f'<td>{int(S["e1"]["pasos"][0]["valor"]) + 3}</td>'),
        ("un paso de la solución del ejercicio 4, alterado",
         f'<td>{S["e4"]["pasos"][1]["valor"]:g}</td>',
         f'<td>{perturba(S["e4"]["pasos"][1]["valor"], 10)}</td>'),

        # --- 5. Afirmaciones y temario --------------------------------
        ("se cae la afirmación de que W la elige quien analiza",
         "la elige quien analiza", "la trae el dato", True),
        ("se cae la afirmación de que promediar contrae",
         "promediar contrae", "promediar no cambia nada", True),
        # La animación del rezago (2026-10-02): lo que la prosa afirma de ella.
        ("desaparece que Wᵏy no va a la media de y",
         "ese valor no es la media de", "ese valor es la media simple de", True),
        ("desaparece que ese valor es la media ponderada por el grado",
         "Es la <strong>media ponderada por el grado</strong>", "Es la <strong>media de los barrios</strong>", True),
        ("desaparece que con la torre el valor es otro",
         "eligió manda también aquí", "eligió no importa aquí", True),
        ("desaparece que la rapidez la manda el segundo valor propio",
         "segundo valor propio de W,", "tamaño del mapa,", True),
        ("la pendiente vuelve a ser «el I de Moran del capítulo 7» (el capítulo 7 da 0.5110)",
         "índice de Moran con esta W; la correlación", "índice de Moran del capítulo 7; la correlación", True),
        ("desaparece que el capítulo 7 usa otra W",
         "El capítulo 7 calcula este índice con otra W", "El capítulo 7 calcula este índice igual", True),
        ("la rapidez vuelve a mandarla W sola",
         "Cuánto tarda en llegar no lo decide W sola.", "La rapidez la manda W.", True),
        ("desaparece que cuánto se estrecha sí dice algo",
         "<strong>cuánto se estrecha, sí</strong>", "<strong>cuánto, tampoco</strong>", True),
        ("desaparece que esa pendiente no es la correlación",
         "No son lo", "Son lo", True),
        # Moran no es la correlación entre y y Wy (2026-10-02). La primera
        # restituye la frase que estuvo publicada; las demás quitan cada
        # una de las otras tres frases que la corrección escribió.
        ("Moran vuelve a ser «la correlación entre y y Wy»",
         "<strong>pendiente</strong> de <em>Wy</em> sobre <em>y</em>",
         "<strong>correlación</strong> entre <em>y</em> y <em>Wy</em>", True),
        ("desaparece que la pendiente lleva el cociente de desviaciones",
         "multiplicada por el cociente", "dividida entre la varianza de la media", True),
        ("desaparece que apilar capas no es la contigüidad de orden 2",
         "no es la contigüidad de orden 2", "sube de orden la contigüidad", True),
        ("desaparece que W² tiene diagonal positiva",
         "tiene diagonal positiva", "tiene diagonal nula", True),
        ("W² vuelve a llegar a todos los vecinos, sin condición",
         "que sea a la vez vecino de otro de sus vecinos", "sin excepción alguna", True),
        # La media del rezago (2026-10-02). Las dos primeras restituyen lo que estuvo publicado; la tercera quita qué
        # media conserva W; la cuarta devuelve al bloque de R el comentario que llamaba al I de Moran cor(y, Wy).
        ("la media de Wy vuelve a «tener que» ser la de y",
         "no tienen por qué coincidir", "tienen que coincidir", True),
        ("el ejercicio 5 vuelve a decir que promediar no mueve el centro",
         "Lo que no se mueve nunca, con una", "Las medias coinciden porque promediar no mueve el centro, con una", True),
        ("desaparece qué media conserva W",
         "tantas veces como vecinos tiene. Lo que cambia", "una sola vez. Lo que cambia", True),
        ("el comentario del bloque de R vuelve a llamar al I de Moran «toda la autocorrelación»",
         "# Se parecen. Ojo: el I de Moran es otra cifra, la pendiente de wy sobre y",
         "# Se parecen, y esa es toda la autocorrelación espacial del capítulo 7", True),
        ("se cae un tema del temario (zero.policy)",
         "zero.policy", "cero-politica", True),

        # --- 6. Accesibilidad y marcado -------------------------------
        # El ancla es la descripción del lienzo (M9, 2026-10-27): con la etiqueta
        # vieja, que era el título, la inyección no encontraba nada que cambiar.
        ("un lienzo sin aria-label",
         '<canvas role="img" aria-label="Gráfico de barras: de las',
         '<canvas role="img" data-label="Gráfico de barras: de las'),
        ("un .geomapa renombrado, que lo deja sin fuente",
         'data-geomapa="cap6-w"', 'data-geomapa="cap6-w-2"'),
        ("la tabla de respaldo del constructor, quitada",
         "tabla: function ()", "tablaFuera: function ()"),
        ("el desplegable de un ejercicio, descableado",
         'aria-expanded="false" aria-controls="cap6-e1-sol"',
         'aria-expanded="false" data-controls="cap6-e1-sol"'),
        ("el contenedor de la autoevaluación, renombrado",
         '<div class="quiz" data-quiz="cap6-quiz">',
         '<div class="cuestionario" data-quiz="cap6-quiz">'),

        # --- 8. Codificación, enlaces y peso --------------------------
        ("una tilde convertida en bytes crudos",
         "Contigüidad reina", "Contig<c3><bc>idad reina"),
        ("un enlace a un hermano, roto",
         'href="capitulo-4-patrones-puntuales.html"',
         'href="capitulo-4-patrones-puntualez.html"'),
        ("el documento desbocado",
         "  <script>", "  <script>\n    // " + "x" * 320000 + "\n"),

        # --- 9. LA COMA DECIMAL (2026-09-25): `pct()`, el rótulo del mapa
        # municipal y un formateador de las lecturas.
        ("vuelve el pct() con coma decimal",
         # Sin «el rezago es un» delante: en el HTML la línea se parte justo
         # ahí y el mutante no encontraba su texto (2026-12-15).
         f"<strong>{f(m10['contraccion_pct'], 2)} %</strong> más estrecho",
         f"<strong>{f(m10['contraccion_pct'], 2).replace('.', ',')} %</strong> más estrecho"),
        ("el rótulo del mapa municipal vuelve a escribir coma",
         "grado medio 5.86 y dos municipios", "grado medio 5,86 y dos municipios"),
        ("un formateador de las lecturas vuelve a escribir coma",
         "Number(x).toFixed(d == null ? 4 : d);",
         "Number(x).toFixed(d == null ? 4 : d).replace('.', ',');"),
    ]


def defectos_taller2() -> list[tuple[str, str, str]]:
    """Los defectos del Taller 2 · C7.

    Un taller se rompe por sitios distintos que un capítulo, y por eso su
    lista no se copia de la de un capítulo: además de las cifras, los
    enlaces y el peso, hay que poder ver fallar **las guardas propias de un
    taller** —que la prosa no publique una respuesta, que el banco tenga
    sus 36 filas y el catálogo sus 12, y que la aritmética del sorteo esté
    impresa donde el estudiante la lee—.

    Las cadenas son literales del HTML publicado y no se construyen desde
    el JSON, al revés que en los capítulos: aquí lo que se inyecta no son
    cifras del precálculo sino ESTRUCTURA del enunciado, y una estructura
    no tiene de dónde derivarse. El arnés avisa solo si alguna deja de
    aparecer —«el texto a sustituir no aparece»—, que es la protección
    que hacía falta.
    """
    return [
        # --- 1. Una cifra de la prosa sin respaldo en el precálculo ----
        ("una cifra inventada se cuela en la prosa",
         "<p>Este taller cubre el <strong>capítulo 4 entero</strong>",
         "<p>El taller mide 93.24681 unidades. Este taller cubre el "
         "<strong>capítulo 4 entero</strong>"),

        # --- 2. El temario, por sus dos extremos ----------------------
        ("se cae el sorteo sin reemplazo del temario",
         "sin reemplazo", "sin repuesto"),
        ("se cae el supuesto de las esperanzas de T1",
         "esperanza menor que 5", "esperanza pequeña"),

        # --- 3. Las afirmaciones que el taller no puede dejar de decir -
        ("el taller deja de decir que la IA se usa sin pedir permiso",
         "No hace falta pedir permiso", "Hay que pedir permiso"),
        ("el taller deja de declarar que el sesgo de borde ya se trabajó en e5",
         "no se vuelve a preguntar aquí", "conviene repasarlo"),
        ("el taller deja de declarar que el orden de los mapas no es el de las curvas",
         "El orden no coincide", "Los mapas van en el mismo orden"),

        # --- 4. La guarda propia de un taller: una respuesta publicada -
        ("la prosa publica el régimen del patrón del estudiante",
         "<p>Aquí trabajas sobre <strong>tu patrón</strong>",
         "<p>Como tu patrón es regular, aquí trabajas sobre <strong>tu patrón</strong>"),
        ("la prosa nombra el generador de los patrones",
         "<p>Las dos tareas anteriores miraban",
         "<p>Los patrones salen de rThomas. Las dos tareas anteriores miraban"),

        # --- 4b. Y la misma guarda, dentro de un comentario de código -
        # Las dos cadenas que se inyectan son las que ESTUVIERON
        # publicadas hasta el 2026-09-12 —la primera literal— y que el
        # auditor no veía porque `texto_plano` tira los `<pre>`. La
        # auditoría de contenido las encontró a mano; el arnés existe para
        # que la próxima no haga falta encontrarla a mano.
        ("un comentario del código adjudica el contraste bueno",
         "celda a celda, sobre las celdas RECORTADAS",
         "celda a celda: las esperadas del contraste bueno,"),
        ("un comentario del código nombra el generador de los patrones",
         "# La MISMA rejilla y la MISMA correccion",
         "# Los patrones salen de rpoispp. La MISMA rejilla y la MISMA correccion"),

        # --- 4c. Y que el bloque no vuelva a llamar a lo que está roto -
        # `Fest()` estuvo en este bloque hasta el 2026-09-12, tres días
        # después de que M-14 lo sacara del generador. La F que producía
        # se apartaba de la publicada hasta 0,9710 sobre los 36 patrones,
        # y el propio comentario prometía que las cifras coincidían.
        ("el bloque de R vuelve a calcular la F con Fest()",
         "F = sapply(rg, function(r) mean(dd[bb &gt; r] &lt;= r))",
         "F = approx(Fest(p)$r, Fest(p)$km, xout = rg, rule = 2)$y"),

        # --- 5. El banco y el catálogo, que son C6 --------------------
        ("el banco pierde una de sus 36 preguntas",
         '<tr><th scope="row">7</th><td>3</td><td>Qué mecanismo produce cada régimen</td>',
         '<tr hidden><th scope="row">7</th><td>3</td><td>Qué mecanismo</td>'),
        # La fila se RETIRA, no se reescribe: sustituir su contenido dejaba
        # la fila en pie y el recuento seguía dando 12. El comentario HTML
        # desaparece en `_extrae_prosa()`, que es lo que hace una fila que
        # de verdad se ha caído.
        ("el catálogo pierde una de sus 12 afirmaciones",
         '<tr><th scope="row">11</th><td>9</td><td>El máximo de g(r) señala el tamaño '
         'de los grumos del patrón.</td></tr>',
         '<!-- fila retirada -->'),
        ("la aritmética del sorteo deja de cuadrar",
         "12 × 3", "12 × 4"),

        # --- 6. Accesibilidad de lo que este documento sí tiene -------
        ("un lienzo de curvas se queda sin aria-label",
         '<canvas role="img" aria-label="Funciones G y F del primer par de curvas de tu trío">',
         '<canvas role="img" data-alt="Funciones G y F del primer par">'),
        ("un plegable se queda sin aria-expanded",
         '<button type="button" class="ejercicio-boton" aria-expanded="false" '
         'aria-controls="t1-pista">',
         '<button type="button" class="ejercicio-boton" aria-controls="t1-pista">'),
        ("un plegable apunta a un panel que no existe",
         'aria-controls="t2-pista"', 'aria-controls="t2-pista-que-no-esta"'),

        # --- 7. Enlaces, fórmulas, codificación y estructura ----------
        ("el enlace al capítulo 4 apunta a un archivo que no existe",
         'href="capitulo-4-patrones-puntuales.html"',
         'href="capitulo-4-patrones-puntualess.html"'),
        ("una fórmula en línea lleva un «<» sin escapar",
         "\\(k \\times k\\)", "\\(k < k\\)"),
        ("una tilde se rompe en bytes crudos",
         "patrones puntuales", "patrones puntu<c3><a1>les"),
        ("una plantilla de módulo se queda sin cerrar",
         "  </template>\n", "  <!-- cerrada -->\n"),
        # DOS cosas mal en la primera versión de esta inyección, y las dos
        # instructivas. «chi2» no sirve como sustituto: ya está en el
        # bloque de Python de T1 (`from scipy.stats import chi2`), y el
        # arnés lo rechaza —con razón— porque un valor inyectado que ya
        # existe no prueba nada. Y el cuarto campo hace falta: χ² aparece
        # tres veces, así que sustituir solo la primera dejaba las otras
        # dos y `coherencia()` seguía encontrándolo. El defecto se
        # inyectaba y el documento seguía siendo correcto.
        ("el texto pierde el χ² de T1",
         "χ²", "ji cuadrado", True),

        # --- 7b. El calendario (2026-09-11) ----------------------------
        # Se movió dos veces, y la segunda una copia a mano que se quedara
        # atrás habría publicado dos fechas de entrega. Las tres maneras de
        # desmentirse: que vuelva una fecha vieja —basta con la primera de
        # las dos apariciones—, que se pierda la hora, y que el control
        # vuelva a pedir las tres cifras que el §5.3 midió que no bastan.
        ("vuelve una fecha de entrega vieja",
         "lunes 12 de octubre de 2026", "domingo 11 de octubre de 2026"),
        ("el enunciado pierde la hora límite",
         "a más tardar a las 12:30", "a más tardar ese día", True),
        # «tres datos» y no «tres cifras»: «tres cifras» ya está en el HTML
        # —es lo que T3(b) pide dar: g en su máximo, el r donde vuelve a 1
        # y K en ese r— y el arnés rechaza, con razón, un valor inyectado
        # que ya existe, porque no probaría nada.
        # Y alcanza UNA de las dos menciones —la del módulo 1 está partida
        # en dos líneas en el HTML—. Es el caso que importa, una copia al
        # día y la otra atrás, y la primera versión del auditor lo dejaba
        # pasar: exigía que «cinco cosas» apareciera, no que no hubiera otra.
        ("el control vuelve a pedir menos",
         "cinco cosas", "tres datos", True),

        # --- 7c. El sorteo de la refutación (A8, 2026-09-13) -----------
        # Las tres maneras de desandar A8: que la regla del sorteo se caiga
        # del enunciado, que se caiga la distinción entre compartir
        # respuesta y repetir la pregunta, y que vuelva a colarse una
        # pregunta que pide justificar una unicidad falsa.
        ("se cae la regla que evita defender dos veces lo mismo",
         "refutarla no sea contestar otra vez",
         "refutarla sea una sorpresa"),
        ("se cae la distinción entre compartir respuesta y repetir pregunta",
         "comparta respuesta", "diga lo mismo"),
        ("una pregunta vuelve a pedir que se justifique una unicidad falsa",
         "¿Qué le pasa a esa igualdad si los puntos se agrupan",
         "¿Por qué ninguna otra distribución de conteos hace eso"),

        # --- 8. Peso ---------------------------------------------------
        # +312 KB sobre un documento de 1 138 y un tope de 1 250: la cuenta
        # está escrita en la cabecera de `audita_texto_taller2.py`, y si
        # alguien sube el tope por encima de 1 450 esta inyección deja de
        # rebasarlo y la comprobación se queda ciega.
        ("el taller se pasa de su propio tope de peso",
         "</body>", "<!--" + "y" * 320_000 + "-->\n</body>"),
    ]


def defectos_apendicea() -> list[tuple]:
    """Los defectos del apéndice A, construidos DESDE su precálculo donde hay cifra.

    Cubre las familias de los capítulos —cifra inventada en la prosa y dentro
    de KaTeX, cifra alterada, celda de solución, respuesta perdida, temario,
    fuente, afirmación, coma decimal, acento grave en un título, enlace,
    accesibilidad, codificación, fórmula sin escapar, orden de KaTeX y peso—
    y estrena TRES que solo el apéndice puede probar:

     · **el motor de los simuladores, desactualizado**: el documento lleva
       `densidad1d.js` en línea, y una copia que no es la de hoy dibujaría
       con una matemática que la prueba contra R no cubre;
     · **un simulador que pierde su registro**: el marcado pide uno que el
       JavaScript no define, y la página lo deja en blanco sin un error;
     · **un rótulo de la figura del plano que no es el de su sitio**: la
       figura se dibuja en SVG y sus rótulos son cifras del módulo 4.

    Las tres animaciones (2026-10-03) añaden lo suyo: el motor de sus
    fotogramas (`anim1d.js`) desactualizado, una animación que pierde su
    registro y una cifra de la leyenda de un paso que deja de ser la del
    precálculo. Las leyendas son prosa: el auditor las lee como tal.
    """
    D = json.loads((SALIDAS / "apendicea_datos.json").read_text(encoding="utf-8"))
    S = json.loads((SALIDAS / "apendicea_soluciones.json").read_text(encoding="utf-8"))
    par0 = D["m12"]["selectores"]["una_por_pareja_sin_ceros"]
    paso_e2 = next(p for p in S["e2"]["pasos"] if p["paso"].startswith("f̂(4)"))
    sitio = D["m4"]["plano"]["sitios"][1]
    return [
        ("una cifra inventada se cuela en la prosa",
         "<p>Un histograma exige dos decisiones",
         "<p>El géiser tarda 93.24681 minutos. Un histograma exige dos decisiones"),
        ("una cifra inventada se cuela dentro de una fórmula",
         r"\frac{6}{n\,R(f')}", r"\frac{7.31597}{n\,R(f')}"),
        ("una cifra de la prosa deja de ser la del precálculo",
         f"<strong>{par0['ucv']:.2f}</strong> m", "<strong>21.97531</strong> m"),
        ("una celda de solución deja de decir lo que su JSON dice",
         f"<td>{paso_e2['valor']:.4f}</td>", "<td>0.0947</td>"),
        ("una respuesta de un ejercicio desaparece de su panel",
         '<p class="ejercicio-respuesta">', '<p class="ejercicio-resp-x">'),
        ("se cae un tema del temario: nndensity", "nndensity", "nnd_ensidad", True),
        ("se cae una fuente: Sheather", "Sheather", "Shether", True),
        ("una afirmación que justifica el apéndice desaparece",
         "son geometría, no agrupamiento", "son geometría y agrupamiento"),
        ("un decimal se publica con coma",
         f"= {D['m12']['borde']['aporte']['ln2']:.4f};", f"= {D['m12']['borde']['aporte']['ln2']:.4f}".replace(".", ",") + ";"),
        ("un título de módulo publica acentos graves",
         "El histograma\n          <span", "El `histograma`\n          <span"),
        ("el motor de los simuladores no es el de hoy",
         "var RAIZ_2PI = Math.sqrt(2 * Math.PI);", "var RAIZ_2PI = Math.sqrt(2.0 * Math.PI);"),
        ("un simulador del marcado pierde su registro",
         'data-simulador="apa-knn"', 'data-simulador="apa-knnx"'),
        ("el motor de las animaciones no es el de hoy",
         "var LLEGA = 0.8;", "var LLEGA = 0.81;"),
        ("una animación del marcado pierde su registro",
         'data-simulador="apa-vecinos"', 'data-simulador="apa-vecinosx"'),
        ("una cifra de la leyenda de un paso deja de ser la del precálculo",
         f"la columna baja a {D['m5']['gaussiano']['f']:.4f}.", "la columna baja a 0.18647."),
        ("un rótulo de la figura del plano no es el de su sitio",
         f": {sitio['parzen_conteo']} sedes dentro<", f": {sitio['parzen_conteo'] + 1} sedes dentro<"),
        ("un enlace a un capítulo apunta al vacío",
         'href="capitulo-5-intensidad-nucleos.html"', 'href="capitulo-5-intensidad.html"'),
        ("un lienzo pierde su texto alternativo",
         '<canvas role="img" aria-label="Histograma de densidad de los tiempos',
         '<canvas role="img" data-x="Histograma de densidad de los tiempos'),
        ("una tilde llega como bytes crudos",
         "En el plano</h4>", "En el plano<c3><b3></h4>"),
        ("una fórmula lleva un «<» sin escapar", r"\(|u| \lt 1\)", r"\(|u| < 1\)"),
        # Se cambia por \varphi y no por «Var» a secas: «Var» ya está en el
        # documento, y el arnés no admite inyectar un valor que ya existe.
        ("se cae una orden de KaTeX: la densidad normal", r"\phi", r"\varphi", True),
        # +312 KB sobre un documento de unos 820 y un tope de 880: la cuenta
        # está en la cabecera de `audita_texto_apendicea.py`.
        ("el apéndice se pasa de su propio tope de peso",
         "</body>", "<!--" + "y" * 320_000 + "-->\n</body>"),
    ]

def defectos_cap7() -> list[tuple]:
    """Los defectos del capítulo 7, construidos DESDE su precálculo.

    Cubre las familias de los anteriores —cifras en el texto, dentro de KaTeX
    y en las tablas; soluciones; afirmaciones y temario; accesibilidad;
    codificación, enlaces y peso— y estrena la que solo este capítulo puede
    probar: LA CAPA CATEGÓRICA del motor de mapas.

     · **un recuento de categoría alterado en el mapa incrustado.** La leyenda
       de un mapa LISA dice cuántas unidades hay en cada color, y el número
       viaja dentro de `MAPAS_CAP7`, donde ningún auditor de cifras entra.
     · **una capa pedida con un nombre que no existe.** El motor no falla:
       cae en la primera capa y pinta CRIME donde el texto dice Gi*.
     · **el motor sin la rama categórica.** Un capítulo reensamblado con una
       plantilla vieja pintaría los LISA con la paleta de una capa numérica,
       sin un error en la consola.

    Los ENTEROS cortos se inyectan como cifras imposibles de cuatro o cinco
    dígitos, por lo que el capítulo 6 dejó medido: el índice del auditor
    absorbe por azar un entero de tres cifras (los protege `audita_cap7.py`).

    Y LAS CIFRAS QUE EL PRECÁLCULO GUARDA CON CUATRO DECIMALES (`r4`) TAMPOCO
    LAS PROTEGE `cifras()`, y se dice en vez de disimularlo. Medido el
    2026-10-13: del I del barrio disparado (0.0524) el índice absorbe 15 de 18
    perturbaciones en el tercer o el cuarto decimal, y del I de HOVAL (0.1809),
    14 de 18. Son las curvas del módulo 5 y la tabla de las tres variables, y
    las recalcula una a una `audita_cap7.py`; por eso no hay aquí una inyección
    sobre ellas que solo pasaría por elegir la perturbación con suerte.
    """
    D = json.loads((SALIDAS / "cap7_datos.json").read_text(encoding="utf-8"))
    S = json.loads((SALIDAS / "cap7_soluciones.json").read_text(encoding="utf-8"))
    M = json.loads((SALIDAS / "cap7_mapas.json").read_text(encoding="utf-8"))
    m1, m2, m3, m4, m5 = D["m1"], D["m2"], D["m3"], D["m4"], D["m5"]
    m7, m8, m10, m11 = D["m7"], D["m8"], D["m10"], D["m11"]
    WM = {w["id"]: w for w in m7["municipios"]}
    tam_bonf = M["cap7-columbus"]["capas"][2]["tam"]

    def f(x, d=5):
        return f"{float(x):.{d}f}"

    def perturba(x, d=5):
        t = f(x, d)
        return t[:-1] + ("1" if t[-1] != "1" else "2")

    def ent(x):
        return f"{int(round(float(x))):,}".replace(",", " ")

    return [
        # --- 2. En el texto corrido -----------------------------------
        ("la media de CRIME, cambiada en la prosa",
         f"<strong>{f(m1['columbus']['media'], 4)}</strong>",
         f"<strong>{perturba(m1['columbus']['media'], 4)}</strong>"),
        ("el numerador de I, cambiado",
         f"<strong>{f(m2['columbus']['z_Wz'], 6)}</strong>",
         f"<strong>{perturba(m2['columbus']['z_Wz'], 6)}</strong>"),
        ("E[I] de Columbus, cambiada",
         f"<strong>{f(m1['columbus']['EI'], 6)}</strong>",
         f"<strong>{perturba(m1['columbus']['EI'], 6)}</strong>"),
        ("la curtosis de CRIME, cambiada",
         f"<strong>{f(m3['columbus']['aleatorizacion']['curtosis'], 4)}</strong>",
         f"<strong>{perturba(m3['columbus']['aleatorizacion']['curtosis'], 4)}</strong>"),
        ("la mayor réplica por permutación, cambiada",
         f"<strong>{f(m3['columbus']['permutacion']['max_sim'], 6)}</strong>",
         f"<strong>{perturba(m3['columbus']['permutacion']['max_sim'], 6)}</strong>"),
        ("la c de Geary, cambiada",
         f"<strong>c = {f(m5['columbus']['c'], 5)}</strong>",
         f"<strong>c = {perturba(m5['columbus']['c'], 5)}</strong>"),
        ("el I mínimo de las once W, cambiado",
         f"<strong>{f(m7['resumen']['columbus_I'][0], 4)}</strong>",
         f"<strong>{perturba(m7['resumen']['columbus_I'][0], 4)}</strong>"),
        ("la pendiente municipal sobre todas las unidades, cambiada",
         f"<strong>{f(m4['municipios']['pendiente_todas'], 6)}</strong>",
         f"<strong>{perturba(m4['municipios']['pendiente_todas'], 6)}</strong>"),
        ("la suma de los I locales entre S0, cambiada",
         f"<strong>{f(m8['municipios']['suma_Ii_sobre_S0'], 6)}</strong>",
         f"<strong>{perturba(m8['municipios']['suma_Ii_sobre_S0'], 6)}</strong>"),
        ("las réplicas mínimas municipales, cambiadas a una cifra imposible",
         f"<strong>{ent(m10['suelo']['municipios']['nsim_minimo'])}</strong>",
         "<strong>88 713</strong>"),
        ("la Gi* de la celda 120, cambiada",
         f"<strong>{f(m11['getisord']['G_estrella'], 4)}</strong>",
         "<strong>7.3917</strong>"),          # un dígito lo absorbe el índice desde el JSON del 2026-10-20
        ("la z máxima de Gi* en los municipios, cambiada",
         f"{f(m11['municipios']['z_max'], 4)}, en",
         f"{perturba(m11['municipios']['z_max'], 4)}, en"),
        # --- 2b. Dentro de una fórmula de KaTeX ------------------------
        ("una cifra inventada dentro de una fórmula",
         r"E[I] &amp;= -\frac{1}{n-1}", r"E[I] &amp;= -\frac{1.0213}{n-1}"),

        # --- 3. En una tabla ------------------------------------------
        ("el máximo del rango municipal, cambiado en la tabla",
         f"<td>{f(m2['rango']['municipios'][1], 4)}</td>",
         "<td>6.8329</td>"),                  # ídem
        ("la z de la reina municipal, cambiada en la tabla",
         f"<td>{f(WM['reina']['z'], 4)}</td>",
         f"<td>{perturba(WM['reina']['z'], 4)}</td>"),
        ("el I local de Leguízamo, cambiado en la tabla",
         f"<td>{f(m8['municipios']['top5'][0]['Ii'], 5)}</td>",
         f"<td>{perturba(m8['municipios']['top5'][0]['Ii'], 5)}</td>"),
        ("la Gi* con umbral 90, cambiada en la tabla",
         f"<td>{f(m11['getisord']['barrido'][2]['G_estrella'], 4)}</td>",
         f"<td>{perturba(m11['getisord']['barrido'][2]['G_estrella'], 4)}</td>"),
        ("los significativos sin corregir con el p analítico, a una cifra imposible",
         f"<td>{ent(m10['municipios']['tabla']['analitico']['sin_corregir'])}</td><td>",
         "<td>97 613</td><td>"),

        # --- 4. En una solución de ejercicio --------------------------
        ("un paso de la solución del ejercicio 1, alterado",
         f'<td>{S["e1"]["pasos"][0]["valor"]:g}</td>',
         f'<td>{perturba(S["e1"]["pasos"][0]["valor"], 6)}</td>'),
        ("un paso de la solución del ejercicio 3, alterado",
         f'<td>{S["e3"]["pasos"][0]["valor"]:g}</td>',
         f'<td>{perturba(S["e3"]["pasos"][0]["valor"], 6)}</td>'),

        # --- 5. Afirmaciones y temario --------------------------------
        ("desaparece por qué E[I] no es cero",
         "W no tiene diagonal", "W tiene diagonal", True),
        ("vuelve la cita del capítulo 1 que el capítulo 1 ya no dice",
         "Hacen falta las dos piezas",
         "Ese es «el artefacto de comparar cada unidad consigo misma excluida» del capítulo 1. Hacen falta las dos piezas",
         True),
        ("vuelve «el I no vale cero» atribuido al capítulo 1",
         "e hizo ya la cuenta de su esperanza",
         "dejó una promesa: que el I de Moran no vale cero cuando no hay autocorrelación, e hizo ya la cuenta "
         "de su esperanza",
         True),
        # R3 · T3.3: el cap. 1 ya hace la cuenta de E[I]; decir que la dejó pendiente es falso.
        ("vuelve «dejó una cuenta pendiente» atribuido al capítulo 1",
         "e hizo ya la cuenta de su esperanza", "y dejó una cuenta pendiente", True),
        # R1 del capítulo 3 (2026-12-14): la promesa que el 3 ya no hace.
        ("vuelve la promesa que el capítulo 3 retiró",
         "El módulo 2 del capítulo 3 dejó abierta una pregunta", "El capítulo 3 prometió responder a una pregunta"),
        ("desaparece la pregunta del capítulo 3 sobre la tasa sin denominador",
         "poder afirmarse cuando el archivo", "entenderse cuando el archivo"),
        ("desaparece que el capítulo 1 ya hizo la cuenta de E[I]",
         "e hizo ya la cuenta de su esperanza", "y habló de su esperanza", True),
        ("desaparece que E[I] necesita el centrado y la diagonal",
         "Hacen falta las dos piezas", "Basta una pieza", True),
        ("I vuelve a tener techo en 1",
         "El máximo <em>puede</em> pasar de 1", "El máximo no pasa de 1", True),
        ("desaparece el suelo del p de permutación",
         "no puede bajar de", "puede bajar hasta", True),
        ("desaparece que significación no es magnitud",
         "Significación no es magnitud", "Significación es magnitud", True),
        ("el rojo vuelve a dibujar zonas",
         "señala centros; no dibuja fronteras", "dibuja las zonas de los conglomerados", True),
        ("desaparece que hay que saber qué p se corrige",
         "qué p se está corrigiendo", "cómo se corrige", True),
        ("los atípicos vuelven a desaparecer en Gi*",
         "el resto no llega. Salen pintados del", "el resto no llega. Desaparecen, sin pintarse del", True),
        ("desaparece la declaración de los números pequeños",
         "no puede separar aquí", "separa sin problema", True),
        ("el capítulo deja de fijar no_repeat_in_row",
         "no_repeat_in_row = TRUE", "no_repeat = TRUE", True),
        ("se cae un tema del temario (join count)",
         "join count", "conteo binario", True),

        # --- 6. Accesibilidad y marcado -------------------------------
        ("un lienzo sin aria-label",
         '<canvas class="cap7-lienzo-a" role="img" aria-label=',
         '<canvas class="cap7-lienzo-a" role="img" data-label='),
        ("un .geomapa renombrado, que lo deja sin registro",
         'data-geomapa="cap7-columbus-lisa"', 'data-geomapa="cap7-columbus-lisa-2"'),
        ("las tablas de respaldo, quitadas",
         "tabla: ", "tablaFuera: ", True),
        ("el desplegable de un ejercicio, descableado",
         'aria-expanded="false" aria-controls="cap7-e1-sol"',
         'aria-expanded="false" data-controls="cap7-e1-sol"'),
        ("el contenedor de la autoevaluación, renombrado",
         '<div class="quiz" data-quiz="cap7-quiz">',
         '<div class="cuestionario" data-quiz="cap7-quiz">'),

        # --- 7. La capa categórica (familia de este capítulo) ----------
        ("un recuento de categoría alterado en el mapa incrustado",
         f'"tam": {json.dumps(tam_bonf)}, "n_sin_dato": 0}}, {{"id": "lisa_fdr"',
         f'"tam": {json.dumps([tam_bonf[0] - 1, tam_bonf[1] + 1] + tam_bonf[2:])}, "n_sin_dato": 0}}, {{"id": "lisa_fdr"'),
        ("una capa pedida con un nombre que no existe",
         "capa: 'gistar',", "capa: 'gi_star',"),
        ("el motor sin la rama categórica",
         "cp.tipo === 'categoria'", "cp.tipo === 'categorica'", True),

        # --- 8. Codificación, enlaces y peso --------------------------
        ("una tilde convertida en bytes crudos",
         "Assunção", "Assun<c3><a7><c3><a3>o"),
        ("un enlace a un hermano, roto",
         'href="capitulo-6-pesos-espaciales.html"',
         'href="capitulo-6-pesos-espaciale.html"'),
        ("el documento desbocado",
         "  <script>", "  <script>\n    // " + "x" * 320000 + "\n"),
    ]


DEFECTOS = {"demo": defectos_demo, "cap1": defectos_cap1,
            "cap2": defectos_cap2, "cap3": defectos_cap3,
            "cap4": defectos_cap4, "cap5": defectos_cap5,
            "cap6": defectos_cap6, "cap7": defectos_cap7,
            "taller2": defectos_taller2,
            "apendicea": defectos_apendicea}


def corre(clave: str, ruta_html: pathlib.Path) -> tuple[int, str]:
    auditor, var, _, _ = SUJETOS[clave]
    entorno = dict(os.environ, **{var: str(ruta_html)})
    res = subprocess.run([sys.executable, str(RAIZ / auditor)],
                         capture_output=True, text=True, cwd=str(RAIZ), env=entorno)
    return res.returncode, res.stdout + res.stderr


def resumen(salida: str) -> str:
    m = re.search(r"(\d+) comprobaciones · (\d+) fallos", salida)
    return m.group(0) if m else "(sin resumen)"


def nombres(salida: str, estado: str) -> set[str]:
    """Los nombres de las comprobaciones en un estado dado (OK o MAL).

    Sirve para la pregunta incómoda del final: de todas las
    comprobaciones que el auditor ejecuta, ¿cuántas se ha VISTO fallar?
    Una comprobación que nunca ha fallado puede estar bien escrita o
    puede ser incapaz de fallar, y desde fuera las dos se ven igual.
    """
    fuera = set()
    for linea in salida.splitlines():
        m = re.match(r"\s{2}" + estado + r"\s{2,}(\S.*?)\s{2,}", linea + "  ")
        if m:
            fuera.add(m.group(1).strip())
    return fuera


def prueba(clave: str) -> tuple[int, int]:
    """Devuelve (defectos cazados, defectos inyectados).

    Un control que falla devuelve (0, n): sin control no hay prueba, y
    contarlo como acierto sería exactamente el autoengaño que este arnés
    existe para evitar.
    """
    _, _, carpeta, nombre = SUJETOS[clave]
    capitulo = carpeta / nombre
    defectos = DEFECTOS[clave]()
    print(f"\n--- {nombre} " + "-" * 40)
    if not capitulo.exists():
        print(f"  MAL  falta {capitulo}")
        return 0, len(defectos)

    original = capitulo.read_text(encoding="utf-8")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=f"prueba_texto_{clave}_"))
    copia = tmp / capitulo.name
    try:
        # --- CONTROL: sin inyectar nada, el auditor tiene que salir limpio.
        shutil.copy(capitulo, copia)
        codigo, salida = corre(clave, copia)
        print(f"  {'OK ' if codigo == 0 else 'MAL'}  control · sin inyectar nada")
        print(f"        {resumen(salida)}")
        if codigo != 0:
            print("  PARADO: el control falla, así que el arnés no prueba nada.")
            for linea in salida.strip().splitlines():
                if linea.strip().startswith("- "):
                    print(f"        {linea.strip()}")
            return 0, len(defectos)

        todas = nombres(salida, "OK ")
        vistas_fallar: set[str] = set()

        cazados = 0
        for defecto in defectos:
            # Tercer campo opcional `todas`: si el defecto es «se cae un
            # tema», hay que quitarlo de TODAS partes, no de la primera
            # aparición — si no, el tema sigue en el documento y el arnés
            # apunta un «no detectado» que es culpa de la prueba, no del
            # auditor. Antes esto se decidía por el PREFIJO del nombre del
            # defecto («se cae…»), y eso es una convención que se rompe en
            # cuanto alguien redacta el nombre de otra manera: el capítulo 1
            # perdió así cinco inyecciones de golpe. Ahora se declara.
            if len(defecto) == 4:
                nombre_d, busca, pone, en_todas = defecto
            else:
                nombre_d, busca, pone = defecto
                en_todas = nombre_d.startswith("se cae")
            if original.count(busca) < 1:
                print(f"  MAL  {nombre_d}")
                print(f"        el texto a sustituir no aparece: {busca[:74]!r}")
                continue
            # La cifra falsa NO puede existir ya en el archivo: si existe,
            # el auditor la da por buena y el «no detectado» sería culpa de
            # la prueba, no del auditor.
            nuevo = original.replace(busca, pone) if en_todas \
                else original.replace(busca, pone, 1)
            solo_nuevo = pone.strip()
            if solo_nuevo and original.count(solo_nuevo) > 0:
                print(f"  MAL  {nombre_d}")
                print(f"        el valor inyectado YA existe en el archivo; "
                      f"la prueba no probaría nada")
                continue
            copia.write_text(nuevo, encoding="utf-8")
            codigo, salida = corre(clave, copia)
            ok = codigo != 0
            cazados += ok
            vistas_fallar |= nombres(salida, "MAL")
            print(f"  {'OK ' if ok else 'MAL'}  {nombre_d}")
            print(f"        {resumen(salida)}")

        # --- USOS LEGÍTIMOS (R4, ronda 3): frases que no son el error. Aquí
        # el acierto es que el auditor NO salte; cuentan como una prueba más.
        legitimos = LEGITIMOS[clave]() if clave in LEGITIMOS else []
        for nombre_d, busca, pone in legitimos:
            if original.count(busca) < 1:
                print(f"  MAL  uso legítimo · {nombre_d}")
                print(f"        el texto a sustituir no aparece: {busca[:74]!r}")
                continue
            copia.write_text(original.replace(busca, pone, 1), encoding="utf-8")
            codigo, salida = corre(clave, copia)
            ok = codigo == 0
            cazados += ok
            print(f"  {'OK ' if ok else 'MAL'}  uso legítimo, no salta · {nombre_d}")
            print(f"        {resumen(salida)}")
            if not ok:
                for linea in salida.strip().splitlines():
                    if linea.strip().startswith("- "):
                        print(f"        {linea.strip()[:200]}")
        defectos = list(defectos) + list(legitimos)

        # --- CONTROL FINAL: el capítulo original sigue limpio.
        shutil.copy(capitulo, copia)
        codigo, salida = corre(clave, copia)
        print(f"  {'OK ' if codigo == 0 else 'MAL'}  control final · el capítulo sigue limpio")
        print(f"        {resumen(salida)}")
        if codigo != 0:
            return 0, len(defectos)

        # La pregunta que un 17 de 17 no contesta: ¿y las OTRAS
        # comprobaciones? Un arnés mide lo que se le ocurrió inyectar, no
        # lo que el auditor cubre. Se publica la brecha en vez de dejar
        # que el 100 % la tape.
        sin_probar = sorted(todas - vistas_fallar)
        print(f"\n  Cobertura del arnés: {len(vistas_fallar)} de {len(todas)} "
              f"comprobaciones se han VISTO fallar.")
        if sin_probar:
            print(f"  Las otras {len(sin_probar)} pueden estar bien escritas o ser")
            print("  incapaces de fallar; desde fuera se ven igual. Muestra:")
            for x in sin_probar[:8]:
                print(f"    · {x}")
        return cazados, len(defectos)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        # El capítulo publicado no se ha tocado en ningún momento.
        assert capitulo.read_text(encoding="utf-8") == original, \
            f"el capítulo {nombre} cambió durante la prueba"


def main(argv: list[str]) -> int:
    pedidos = argv or sorted(SUJETOS)
    malos = [c for c in pedidos if c not in SUJETOS]
    if malos:
        sys.exit(f"PARADO: no hay auditor de prosa para {malos}")

    print("\n=== prueba_texto.py ===")
    total_ok = total = 0
    por_sujeto = {}
    for clave in pedidos:
        ok, n = prueba(clave)
        por_sujeto[clave] = (ok, n)
        total_ok += ok
        total += n

    print("\n=== RESULTADO =============================================")
    for clave, (ok, n) in por_sujeto.items():
        print(f"  {clave}: {ok} de {n}"
              + ("" if ok == n else "   ← HAY DEFECTOS QUE PASAN INADVERTIDOS"))
    print(f"\n  {total} defectos inyectados · {total_ok} detectados")
    if total_ok == total:
        print(f"  El auditor de prosa los caza los {total}.\n")
        return 0
    print("  HAY DEFECTOS QUE PASAN INADVERTIDOS.\n")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
