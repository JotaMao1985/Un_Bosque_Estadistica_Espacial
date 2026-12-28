#!/usr/bin/env python3
"""
prueba_ensambla_cap3.py — las guardas del ensamblador («Describir el
mapa», T3, T4 y el quiz de T5.1) saben parar el ensamblado

Material de Estadística Espacial 2026-II (20929). 2026-11-02.

POR QUÉ EXISTE. Desde esa fecha cada mapa del capítulo 3 lleva una
descripción larga —lo que se VE en él, para quien no lo ve—, y los
conmutables una por estado: cinco esquemas en Carolina del Norte y cinco en
la deserción, dos capas en el conteo y tres superposiciones en el coropleto
departamental. `ensambla_cap3.py` comprueba contra el dato lo que esas frases
afirman de la forma: que con intervalos iguales casi todo Carolina del Norte
cae en la primera clase, que la clase más oscura de la deserción no tiene
ningún municipio en el norte con intervalos iguales, que Bogotá apenas se ve
en el coropleto, que el contiguo encoge la Amazonía… Un `MAL` que nadie ha
visto salir puede estar bien escrito o puede ser incapaz de dispararse, y
desde fuera se ven igual: es la lección de T0.5. Aquí cada guarda se rompe a
propósito y tiene que parar.

CÓMO. El ensamblador se ejecuta en COPIA, en un directorio temporal, con
`CAP3_DESTINO` fuera de lo publicado (escribe el HTML antes de correr sus
guardas) y con UNA sustitución cada vez. Unos mutantes rompen el texto o el
cableado; otros, el dato que una frase afirma, inyectado justo después de que
el ensamblador lo lea: las dos cosas son lo que la guarda vigila. Cada copia
tiene que salir con error y nombrar el defecto. Un mutante cuya cadena no
aparece exactamente una vez es INERTE y también falla: no estaría probando
nada. Y antes de los mutantes, una copia SIN mutar tiene que salir limpia;
si no, un «cazado» no diría nada.

Uso:  python3 precalculo/prueba_ensambla_cap3.py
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
ENSAMBLADOR = RAIZ / "precalculo" / "ensambla_cap3.py"
CAPITULO = RAIZ / "Htmls_Espacial" / "capitulo-3-cartografia-maup.html"

# Donde se inyecta un dato: con todas las descripciones ya escritas y antes de
# las guardas, que corren en `main()`. La guarda ve el dato roto; el texto se
# escribió con el bueno, que es justo el desajuste que tiene que cazar.
ANTES_DE_LA_TABLA = "DESCRIPCIONES = {\n"
_CE_ANCLA = '_CE, _CC = EX["cifras"]["extracto"], EX["cifras"]["completo"]\n'

# (nombre, texto que aparece UNA vez en `ensambla_cap3.py`, su sustituto, lo
# que la salida tiene que decir).
MUTANTES = [
    ("Carolina del Norte sin `descripcion` en el registro",
     '''              ", descripcion: () => ncCapa === 'cambian' ? DESC3_NX : (ncCapa === 'conteo' ? DESC3_NC : DESC3_NT)[ncVista]"''',
     '''              ""''',
     "no trae `descripcion`"),
    ("la descripción de la presencia, corta",
     ANTES_DE_LA_TABLA, 'DESC_PRESENCIA = "Corto."\n' + ANTES_DE_LA_TABLA, "caracteres"),
    ("un esquema de Carolina del Norte, igual a la etiqueta",
     ANTES_DE_LA_TABLA,
     'DESC_NC[0] = "Los 100 condados de Carolina del Norte coloreados por SID74, por su tasa por 1 000 '
     'nacimientos o por si cambian de clase entre R y Python, con el esquema de clasificación que se elija."\n'
     + ANTES_DE_LA_TABLA, "repite la etiqueta"),
    ("intervalos iguales deja de llenar la primera clase",
     ANTES_DE_LA_TABLA, '_VNC["equal"]["tam"][0] = 40\n' + ANTES_DE_LA_TABLA, "intervalos iguales:"),
    ("los tres puntajes más bajos, de dos departamentos",
     ANTES_DE_LA_TABLA, '_baj[1]["depto"] = "Nariño"\n' + ANTES_DE_LA_TABLA, "puntaje medio:"),
    ("la deserción por intervalos iguales gana un municipio en el norte",
     ANTES_DE_LA_TABLA, '_OSC["equal"]["zonas"] = ["norte", "sur"]\n' + ANTES_DE_LA_TABLA,
     "dos municipios y ninguno en el norte"),
    ("la deserción por Fisher-Jenks se llena de norte",
     ANTES_DE_LA_TABLA, '_OSC["fisher"]["zonas_n"][_OSC["fisher"]["zonas"].index("norte")] = 20\n'
     + ANTES_DE_LA_TABLA, "Fisher-Jenks:"),
    ("head/tails pasa a tres clases",
     ANTES_DE_LA_TABLA, '_VDES["headtails"]["tam"].append(5)\n' + ANTES_DE_LA_TABLA, "head/tails:"),
    ("Bogotá deja de ser casi invisible en el coropleto",
     ANTES_DE_LA_TABLA, '_m7["area_pct_mapa"][_ix[_B]] = 2.0\n' + ANTES_DE_LA_TABLA, "coropleto:"),
    ("el dot density llena el oriente",
     ANTES_DE_LA_TABLA, '_dd["oriente"] = 100\n' + ANTES_DE_LA_TABLA, "dot density:"),
    ("el contiguo hace crecer la Amazonía",
     ANTES_DE_LA_TABLA, '_m7["area_pct_cont"][_ix[_AMZ]] = 12.0\n' + ANTES_DE_LA_TABLA, "contiguo:"),
    ("el hexágono más oscuro deja de ser casi todo de Bogotá",
     ANTES_DE_LA_TABLA, '_m7["hex_max_aporta_pct"] = 40.0\n' + ANTES_DE_LA_TABLA, "hexbin:"),
    # Del 2026-11-17: en un cartograma el área es el dato, y la silueta del motor
    # la falsea. La guarda mira el registro publicado de los cuatro mapas.
    ("el cartograma no contiguo vuelve a llevar silueta",
     '''    + geomapa('cap3-carto-ncont', 'dep_ncont', 'verde',
              ", silueta: false, altoMax: 560, superpuestas: ['nombres']"''', '''    + geomapa('cap3-carto-ncont', 'dep_ncont', 'verde',
              ", altoMax: 560, superpuestas: ['nombres']"''', "no apaga la silueta"),
    ("el cartograma contiguo vuelve a llevar silueta",
     '''    + geomapa('cap3-carto-cont', 'dep_cont', 'verde',
              ", silueta: false, altoMax: 560, superpuestas: ['nombres']"''', '''    + geomapa('cap3-carto-cont', 'dep_cont', 'verde',
              ", altoMax: 560, superpuestas: ['nombres']"''', "no apaga la silueta"),
    ("un municipio sin estudiantes aparece en el norte",
     ANTES_DE_LA_TABLA, '_SIN[0]["zona"] = "norte"\n' + ANTES_DE_LA_TABLA, "presencia:"),
    # Las guardas de la ronda 2 (2026-12-17): las figuras nuevas atan su prosa a un dato, y el dato se rompe justo
    # donde la guarda lo lee.
    ("el embudo deja de tener más de la mitad de los municipios fuera de la banda",
     '_EM = m2["embudo"]\n', '_EM = m2["embudo"]\n_EM["fuera_pct"] = 40.0\n', "la prosa del embudo"),
    ("la tasa vuelve a tener empates en los cortes",
     '_NCM, _NT, _PYM = m3["condado_mayor"], m3["tasa"], m3["python"]\n',
     '_NCM, _NT, _PYM = m3["condado_mayor"], m3["tasa"], m3["python"]\n_NT["n_empatados"] = 3\n',
     "la tasa no tiene empates"),
    ("la matriz del módulo 4 abrevia un esquema que ya no existe",
     '_ESQ_CORTO_M4 = {"Intervalos iguales"', '_ESQ_CORTO_M4 = {"Intervalos desiguales"', "abrevia los nombres"),
    ("tmap y GeoPandas dejan de discrepar en algún municipio",
     '_DPY = m6["desercion_py"]\n', '_DPY = m6["desercion_py"]\n_DPY["n_cambian"] = 0\n', "casi el mismo coropleto"),
    ("el Olson con factor común deja de ocupar más área que con Bogotá",
     '_OL = m7["olson"]\n', '_OL = m7["olson"]\n_OL["factor"] = 0.9\n', "el Olson, con un factor común"),
    ("la identidad del módulo 8 deja de cumplirse",
     '_ARIA_DESCOMP = (\n', '_mm["factor"] = 5.0\n_ARIA_DESCOMP = (\n', "descomposición del módulo 8"),
    ("la identidad del módulo 9 deja de cumplirse",
     '_base9 = {', '_pz["real"]["por_estudiantes"]["factor"] = 3.0\n_base9 = {', "descomposición del módulo 9"),
    ("el mapa de presencia cuenta otras unidades que las del módulo 11",
     'if _PRES["tam"][0] != len(_SIN):', '_PRES["tam"][0] = 3\nif _PRES["tam"][0] != len(_SIN):', "el mapa de presencia"),
    # Las guardas de la ronda 1 (2026-12-14): la prosa explica un mecanismo o nombra un orden, y el dato
    # que los sostiene se rompe justo después de leerlo.
    ("los puntajes más altos pasan a ser de municipios pequeños",
     '_tm = m2["tamano"]\n', '_tm = m2["tamano"]\n_tm["altos"]["n_mediana"] = 40\n', "módulo 2"),
    ("las repeticiones del módulo 1 pasan a ser de los que respetan k",
     "_NO_K = [e[\"esquema\"] for e in _kno]\n", "_NO_K = [e[\"esquema\"] for e in _kno]\nm1[\"n_distintos_respetan_k\"] = 20\n",
     "particiones repetidas"),
    ("head/tails de classInt deja de pararse en la deserción",
     "_HTP, _SDP = _PR[\"headtails\"], _PR[\"desv\"]\n",
     "_HTP, _SDP = _PR[\"headtails\"], _PR[\"desv\"]\n_HTP[\"cabeza_pct_desercion\"] = 31.0\n", "módulo 3"),
    ("los estables del módulo 4 dejan de ser de la clase 1",
     '_ht4 = m4["headtails"]\n', '_ht4 = m4["headtails"]\nm4["estables_por_clase"] = [200, 0, 0, 0, 25]\n', "módulo 4"),
    ("una cualitativa aguanta en gris",
     '_prot = _V5["protanopia"]\n', '_prot = _V5["protanopia"]\n_V5["gris"]["otras_por_encima"] = [{"id": "Set2"}]\n',
     "módulo 5"),
    ("tmap entrega las clases que pide",
     '_ggq = m6["ggplot2_cuantiles"]\n', '_ggq = m6["ggplot2_cuantiles"]\n_dfT["n_clases_desercion"] = _dfT["n"]\n',
     "módulo 6"),
    ("el contiguo sin `prepare` también se estanca",
     '_pp = m7["prepare_contiguo"]\n', '_pp = m7["prepare_contiguo"]\n[b.__setitem__("corr", 0.84) for b in _pp["none"]]\n',
     "módulo 7"),
    ("la covarianza entre municipios deja de estar más concentrada",
     '_me, _po = m8["mecanismo"], m8["ponderada"]\n',
     '_me, _po = m8["mecanismo"], m8["ponderada"]\n_me["municipios"]["cov"] = 9.0\n', "módulo 8"),
    ("sin ponderador la brecha se cierra",
     '_pz, _pie9 = m9["partes_entre_zonas"], m9["piezas"]\n',
     '_pz, _pie9 = m9["partes_entre_zonas"], m9["piezas"]\n_sp["brecha_sin_ponderar"] = 0.01\n', "módulo 9"),
    ("por estudiantes las contiguas dejan tanta covarianza como las arbitrarias",
     '_apz = m9["arbitrarias_por_zonas"]\n', '_apz = m9["arbitrarias_por_zonas"]\n_ce["factor"] = 0.99 * _ae["factor"]\n', "módulo 9"),
    ("c/√(ab) pasa a ser menor que 1 en todas las contiguas",
     '_apz = m9["arbitrarias_por_zonas"]\n', '_apz = m9["arbitrarias_por_zonas"]\n_ce["pct_factor_menor_1"] = 100.0\n', "módulo 9"),
    ("la media al azar deja de depender del número de zonas",
     '_apz = m9["arbitrarias_por_zonas"]\n', '_apz = m9["arbitrarias_por_zonas"]\n_apz[-1]["media"] = _apz[0]["media"]\n', "módulo 9"),
    ("a los veinte más bajos los explica el ruido",
     '_br = _tm["bajos_ruido"]\n', '_br = _tm["bajos_ruido"]\n_br["ee_max"] = 30.0\n', "módulo 2"),
    ("entre departamentos la covarianza deja de ir con el puntaje",
     '_mm, _md, _mz = _me["municipios"], _me["departamentos"], _me["azar"]\n',
     '_mm, _md, _mz = _me["municipios"], _me["departamentos"], _me["azar"]\n_md["cov"] = 9.5\n', "módulo 8"),
    ("la r del estrato sin filtrar se distingue de cero",
     '_b0, _b1 = _est["barrido"][0], _est["barrido"][-1]\n',
     '_b0, _b1 = _est["barrido"][0], _est["barrido"][-1]\n_b0["hi"] = -0.01\n', "módulo 11"),
    # Las guardas de la verificación independiente de la R2 (2026-12-17): lo que cada frase corregida afirma, atado al dato.
    ("el Olson se solapa con otro par que Bogotá y Cundinamarca",
     '_OL = m7["olson"]\n', '_OL = m7["olson"]\n_OL["par_solapado"] = ["Bogotá, D.C.", "Boyacá"]\n',
     "solo se pisan Bogotá y Cundinamarca"),
    ("el Olson deja de declarar el par que se pisa",
     '_OL = m7["olson"]\n', '_OL = m7["olson"]\n_OL["par_solapado"] = []\n', "solo se pisan Bogotá y Cundinamarca"),
    ("la desviación del puntaje medio de un quinto se dispara: los puntos sí formarían un embudo",
     '_sds = [q["sd"] for q in _tm["quintiles"]]\n', '_sds = [q["sd"] for q in _tm["quintiles"]]\n_sds[0] = 40.0\n',
     "la prosa del módulo 2 sobre el tamaño"),
    ("la banda ancha deja dentro al 100 % de las particiones de una escala",
     '_pb = [c["pct_en_banda"] for c in m8["curva"]]\n', '_pb = [c["pct_en_banda"] for c in m8["curva"]]\n_pb[2] = 100.0\n',
     "deja dentro a casi todas las particiones"),
    ("la banda ancha de 5 zonas deja de pasar de 1",
     '_c_hi = max(m8["curva"], key=lambda c: c["hi_sd"])\n', '_c_hi = max(m8["curva"], key=lambda c: c["hi_sd"])\n_c_hi["hi_sd"] = 0.9\n',
     "deja dentro a casi todas las particiones"),
    ("uno de los once que cambian entre tmap y GeoPandas desaparece de la lista",
     '_DPY = m6["desercion_py"]\n', '_DPY = m6["desercion_py"]\n_DPY["cambian"] = _DPY["cambian"][:-1]\n', "casi el mismo coropleto"),
    ("los datos pegados a un corte que no cambian dejan de existir (nada explicaría el ruido)",
     '_DPY = m6["desercion_py"]\n', '_DPY = m6["desercion_py"]\n_DPY["empates"]["n_por_ruido"] = 0\n', "casi el mismo coropleto"),
    ("la presencia vuelve a pintarse de un color que ninguna descripción sabe nombrar",
     "_dep_sin = []\n", '_PRES["colores"][0] = "#8a5a2b"\n_dep_sin = []\n', "ninguna descripción sabe cómo se llama ese color"),
    ("la base de la identidad del módulo 9 pasa a ser los 1 122 y no los municipios con estudiantes y mapa",
     '_base9 = {', 'm9["piezas"]["n_municipios"] = m8["n_municipios"]\n_base9 = {', "descomposición del módulo 9"),
    # Las guardas de la ronda 3 (2026-12-17): lo que el capítulo afirma de sus poblaciones, de su extracto, de sus tipos
    # de unidad y de dónde se evalúa, atado al dato; y las guardas del documento (T3.3 y T3.4) sobre el texto ya armado.
    ("el registro de las poblaciones deja de ser A menos B: los que no traen municipio no cuadran",
     '_PB = D["fuente"]["poblaciones"]\n',
     '_PB = D["fuente"]["poblaciones"]\n_PB["con_municipio"]["sin_municipio"] = 3\n', "«Quién entra»"),
    ("los 262 que contestaron la educación de la madre pasan a ser más que los 290 sin polígono",
     '_PB = D["fuente"]["poblaciones"]\n',
     '_PB = D["fuente"]["poblaciones"]\n_PB["con_educacion_madre_sin_poligono"]["n"] = 300\n', "«Quién entra»"),
    ("la fila 7 deja de ser la 5 menos la 6",
     '_PB = D["fuente"]["poblaciones"]\n',
     '_PB = D["fuente"]["poblaciones"]\n_PB["con_educacion_madre_en_mapa"]["n"] += 1\n', "«Quién entra»"),
    ("el código sin polígono pasa a ser dos",
     '_PB = D["fuente"]["poblaciones"]\n',
     '_PB = D["fuente"]["poblaciones"]\n_PB["sin_poligono"]["n_codigos"] = 2\n', "«Quién entra»"),
    ("el extracto del módulo 7 cambia también el Olson",
     _CE_ANCLA, _CE_ANCLA + '_CE["r_olson"] = 0.9\n', "la nota del módulo 7"),
    ("el extracto del módulo 7 deja de mover el cartograma contiguo",
     _CE_ANCLA, _CE_ANCLA + '_CE["r_contiguo_60"] = _CC["r_contiguo_60"]\n', "la nota del módulo 7"),
    ("el extracto del módulo 7 cambia la parte de Bogotá en el área",
     _CE_ANCLA, _CE_ANCLA + '_CE["bogota_area_pct"] = 0.9\n', "la nota del módulo 7"),
    ("la r del estrato entre estudiantes deja de ser positiva",
     '_EST10 = m11["estrato"]\n', '_EST10 = m11["estrato"]\n_EST10["r_individuo"] = -0.1\n', "el caso del estrato"),
    ("el estrato ponderado deja de ser fuerte",
     '_EST10 = m11["estrato"]\n', '_EST10 = m11["estrato"]\n_EST10["r_ponderada"] = 0.3\n', "el caso del estrato"),
    ("los seis niveles de estrato dejan de sumar los estudiantes con estrato",
     '_EST10 = m11["estrato"]\n', '_EST10 = m11["estrato"]\n_EST10["niveles"][0]["n"] += 1\n', "el caso del estrato"),
    ("la isla pasa a ser dos unidades",
     '_PT = {t["tipo"]: t for t in m11["por_tipo"]}\n',
     '_PT = {t["tipo"]: t for t in m11["por_tipo"]}\n_PT["Isla"]["unidades"] = 2\n', "define los cuatro tipos"),
    ("las áreas no municipalizadas con estudiantes dejan de ser las que no son «sin estudiantes»",
     '_PT = {t["tipo"]: t for t in m11["por_tipo"]}\n',
     '_PT = {t["tipo"]: t for t in m11["por_tipo"]}\n_PT["Área no municipalizada"]["con_estudiantes"] = 17\n',
     "define los cuatro tipos"),
    ("el puntaje de los municipios deja de ser el más alto de los cuatro tipos",
     '_PT = {t["tipo"]: t for t in m11["por_tipo"]}\n',
     '_PT = {t["tipo"]: t for t in m11["por_tipo"]}\n_PT["Isla"]["media"] = 260.0\n', "define los cuatro tipos"),
    ("el «sin clasificar» deja de ser el código de Mapiripana",
     '_PT = {t["tipo"]: t for t in m11["por_tipo"]}\n',
     '_PT = {t["tipo"]: t for t in m11["por_tipo"]}\nm11["sin_poligono"]["casos_documentados"][1]["codigo_usado_por_icfes"] = "94000"\n',
     "define los cuatro tipos"),
    ("un ejercicio pasa a leer un archivo que el extracto no publica",
     '    9: ("cap3_saber11_submuestra.csv",),\n', '    9: ("cap3_saber11_completo.csv",),\n', "un ejercicio lee un archivo"),
    ("un ejercicio nombra en su enunciado un archivo que su línea de datos no enlaza",
     '    3: ("cap1_municipios.gpkg", "cap2_municipios.gpkg"),\n', '    3: ("cap1_municipios.gpkg",),\n',
     "el enunciado del ejercicio 3 nombra"),
    ("los ejercicios dejan de decir de qué archivos salen",
     'EJ = "".join(ejercicio(i + 1, e, _datos_ejercicio(i + 1), CODIGOS[i]) for i, e in enumerate(S["ejercicios"]))',
     'EJ = "".join(ejercicio(i + 1, e, "", CODIGOS[i]) for i, e in enumerate(S["ejercicios"]))', "no dice de qué archivo sale"),
    # ---- R5 · T5.2: los diez ejercicios ----
    ("T5.2 · la pista de los ejercicios sale vacía",
     """<p style="margin:0;">{_codigo(e['pista'])}</p>""", '<p style="margin:0;"></p>', "no tiene pista"),
    ("T5.2 · los ejercicios dejan de decir de qué módulo son",
     '<span class="ejercicio-modulo text-sm">({de}.)</span>', "", "no dice de qué módulo es"),
    ("T5.2 · los ejercicios pierden su código",
     "{codigo}          </div>", "          </div>", "no trae código de r"),
    ("T5.2 · la tabla pierde la fila del último apartado",
     'celda_ancha(valor_paso(p["valor"]), "44cqw")) for p in e["pasos"])',
     'celda_ancha(valor_paso(p["valor"]), "44cqw")) for p in e["pasos"][:-1])', "apartados sin fila"),
    ("T5.2 · la lectura publica la cifra con la que el módulo 2 ya contesta",
     """<p class="ejercicio-lectura">{_codigo(e['lectura'])}</p>""",
     """<p class="ejercicio-lectura">{_codigo(e['lectura'])} {n(D["m2"]["r_conteo_tasa"])}</p>""",
     "con la que su módulo ya lo contesta"),
    ("T5.2 · un bloque de ejercicio arma la ruta por trozos",
     'dp <- fread("entrega/datos/cap3_departamentos.csv"',
     'dp <- fread(file.path("entrega", "datos", "cap3_departamentos.csv")', "arma rutas por trozos"),
    ("T5.2 · un ejercicio declara un archivo que su código no lee",
     '    10: ("cap1_municipios.gpkg", "cap2_municipios.gpkg"),\n',
     '    10: ("cap1_municipios.gpkg", "cap2_municipios.gpkg", "cap1_nc.gpkg"),\n', "y declara"),
    ("T5.2 · el código de R del ejercicio 5 publica la leyenda sin su título",
     'fill.legend = tm_legend(title = "Puntaje', 'fill.legend = tm_legend(titulo = "Puntaje', "no publica el mapa"),
    ("T5.2 · el código de Python del ejercicio 5 deja de rotular los sin dato",
     '"label": "Sin estudiantes con puntaje"}', '"label": "Missing"}', "no publica el mapa"),
    ("T5.2 · el código de Python del ejercicio 5 no muestra el mapa",
     "\nplt.show()\n", "\n", "no publica el mapa"),
    ("T5.2 · el código de R del ejercicio 5 no muestra el mapa que publica",
     "\npublicado\n", "\n", "no publica el mapa"),
    ("T5.2 · un bloque de ejercicio pierde una de las salidas que anuncia",
     "#> al menos una vez «au» | en más de la mitad «mm»\n", "", "líneas de salida"),
    ("T5.2 · un bloque de ejercicio arma la ruta con paste0",
     'dp <- fread("entrega/datos/cap3_departamentos.csv"',
     'dp <- fread(paste0("entrega/datos/", "cap3_departamentos.csv")', "arma rutas por trozos"),
    ("T5.2 · la lectura publica la correlación del estrato con la que el módulo 10 ya contesta",
     """<p class="ejercicio-lectura">{_codigo(e['lectura'])}</p>""",
     """<p class="ejercicio-lectura">{_codigo(e['lectura'])} {n(D["m11"]["estrato"]["r_individuo"])}</p>""",
     "con la que su módulo ya lo contesta"),
    ("T5.2 · el pie del mapa de puntos calla el mínimo de uno por departamento",
     "la dan los puntos, al menos uno por departamento.' : ", "la dan los puntos.' : ", "el pie del mapa de puntos"),
    ("T5.2 · el módulo 7 sostiene un mínimo de puntos que los datos no dan",
     '_MIN_DD = m7["dot_density"]["minimo"]\n', '_MIN_DD = dict(m7["dot_density"]["minimo"], n_anadidos=0)\n',
     "al menos un punto por departamento"),
    ("el simulacro del capítulo 4 deja de traer preguntas de este capítulo",
     'if not _SIM_C3:\n', '_SIM_C3 = []\nif not _SIM_C3:\n', "dónde se evalúa el capítulo"),
    ("el capítulo 1 deja de declarar la licencia de nc",
     'if l["archivo"] == "cap1_nc.gpkg"), None)', 'if l["archivo"] == "cap1_nada.gpkg"), None)',
     "ya no declara la licencia del paquete"),
    ("un eslabón de la tesis del módulo 12 deja de mover la cifra: la r individual pasa a ser mayor que la departamental",
     '_S5 = next(pl for pl in m5["paletas"] if pl["id"] == "Set1")\n',
     '_S5 = next(pl for pl in m5["paletas"] if pl["id"] == "Set1")\nm8["r_individuo"] = 0.9\n', "la síntesis del módulo 12"),
    ("el umbral del módulo 10 deja de subir la r",
     '_S5 = next(pl for pl in m5["paletas"] if pl["id"] == "Set1")\n',
     '_S5 = next(pl for pl in m5["paletas"] if pl["id"] == "Set1")\nm10["barrido"][0]["r"] = 0.99\n', "la síntesis del módulo 12"),
    ("un bloque del módulo 5 vuelve a leer datos/procesado",
     "'''library(colorspace); library(RColorBrewer)\n",
     "'''library(colorspace); library(RColorBrewer)\nx &lt;- read.csv(\"datos/procesado/municipios_llave.csv\")\n",
     "lee algo que no viaja"),
    ("un bloque del módulo 6 vuelve a hacer source() de precalculo",
     "'''library(tmap); library(sf)\n", "'''library(tmap); library(sf)\nsource(\"precalculo/geo.R\")\n",
     "lee algo que no viaja"),
    ("un bloque del módulo 6 vuelve a llamar a carga_municipios()",
     "'''library(tmap); library(sf)\n", "'''library(tmap); library(sf)\nm &lt;- carga_municipios()\n",
     "lee algo que no viaja"),
    ("un bloque de R mide áreas sobre lon/lat sin decir el motor",
     "'''library(tmap); library(sf)\n",
     "'''library(tmap); library(sf)\nz &lt;- st_area(st_transform(pol, 4326))\n", "sin decir el motor"),
    ("la nota del módulo 6 pierde la frase de atribución",
     "{FRASE_TERCEROS} la deserción es del <strong>Ministerio de Educación Nacional</strong> (CC BY-SA 4.0) y los",
     "La deserción es del <strong>Ministerio de Educación Nacional</strong> (CC BY-SA 4.0) y los",
     "no lleva la frase de atribución"),
    ("una nota enlaza un archivo que no existe",
     'EX = D["extracto"]\n', 'EX = D["extracto"]\nEX["municipios_puntos"]["ruta"] = "entrega/datos/cap1_no_existe.gpkg"\n',
     "que no existe"),
    ("el recuadro del entorno olvida el primer paquete de R que cargan los bloques",
     "[f'\"{x}\"' for x in r]", "[f'\"{x}\"' for x in r[1:]]", "el recuadro del entorno no instala"),
    ("el recuadro del entorno olvida el módulo de Python que los bloques importan",
     '("@@ORDEN_PIP3@@", "\\n".join(pip))', '("@@ORDEN_PIP3@@", "pip install nada")', "el recuadro del entorno no instala"),
    ("un módulo de Python se importa sin nombre de pip declarado",
     '_PIP3 = {"geopandas": "geopandas", ', '_PIP3 = {', "no tienen nombre de pip declarado"),
    ("la crónica de producción vuelve a la prosa («no publica impresiones»)",
     'deja ver el tamaño de las unidades; <span data-afirma="c3-m2-02">',
     'deja ver el tamaño de las unidades, y el capítulo no publica impresiones; <span data-afirma="c3-m2-02">',
     "crónica de producción"),
    # ---- la verificación de la ronda 3 (V-01 a V-18, 2026-12-17) ----
    ("V-05 (E1) · la crónica de producción vuelve a la prosa («se añadió en la ronda 3»)",
     'deja ver el tamaño de las unidades; <span data-afirma="c3-m2-02">',
     'deja ver el tamaño de las unidades, y esta nota se añadió en la ronda 3; <span data-afirma="c3-m2-02">',
     "crónica de producción"),
    ("V-01 · un bloque de Python que dibuja deja de pedir matplotlib al recuadro del entorno",
     '        if _DIBUJA_PY.search(c) and "matplotlib" not in py:\n            py.append("matplotlib")\n',
     '        c = c.replace("import matplotlib.pyplot as plt", "")\n',
     "V-01: un bloque de Python dibuja"),
    ("V-02 · el cruce con el código leído como número ya no pierde lo que el capítulo dice",
     '_CT = EX["codigo_texto"]\n', '_CT = EX["codigo_texto"]\n_CT["n_pierde"] = 1\n', "la advertencia del cero inicial"),
    ("V-02 · el cero inicial deja de ser de dos departamentos",
     '_CT = EX["codigo_texto"]\n', '_CT = EX["codigo_texto"]\n_CT["departamentos_con_cero"] = ["Antioquia"]\n',
     "la advertencia del cero inicial"),
    ("V-02 · un ejercicio que cruza por el código deja de llevar la advertencia (el 8 ya no lee un CSV con código)",
     'if any(a.endswith(".csv") and "divipola"', 'if any(a.endswith(".txt") and "divipola"', "la advertencia del cero inicial va en los ejercicios"),
    ("V-03 · las categorías que deja fuera la fila 5 dejan de sumar lo que falta frente a la cohorte",
     '_PE, _PH = _PB["con_educacion_madre"]["pierde"], _PB["con_estrato"]["pierde"]\n',
     '_PE, _PH = _PB["con_educacion_madre"]["pierde"], _PB["con_estrato"]["pierde"]\n_PE["no_sabe"] += 1\n',
     "dice qué categorías dejan fuera"),
    ("V-03 · las de la fila 8 dejan de sumar lo que falta",
     '_PE, _PH = _PB["con_educacion_madre"]["pierde"], _PB["con_estrato"]["pierde"]\n',
     '_PE, _PH = _PB["con_educacion_madre"]["pierde"], _PB["con_estrato"]["pierde"]\n_PH["sin_estrato"] -= 1\n',
     "dice qué categorías dejan fuera"),
    ("V-04 · el preparcial 1 deja un hueco en los módulos que evalúa (falta el 8)",
     '_P1_ENTRA, _P1_SALE = lee_parcial_corte_1(_PRE1.read_text(encoding="utf-8"))\n',
     '_P1_ENTRA, _P1_SALE = [1, 2, 3, 4, 5, 6, 7], [9, 10, 11]\n', "el preparcial 1 ya no evalúa"),
    ("V-04 · el preparcial 1 deja fuera menos módulos de los que quedan",
     '_P1_ENTRA, _P1_SALE = lee_parcial_corte_1(_PRE1.read_text(encoding="utf-8"))\n',
     '_P1_ENTRA, _P1_SALE = [1, 2, 3, 4, 5, 6, 7, 8], [9, 10]\n', "el preparcial 1 ya no evalúa"),
    ("V-12 · las filas de «Quién entra» cambian de orden en `fuente.poblaciones`",
     '_ORDEN_PB = ("cohorte", "con_municipio",', '_ORDEN_PB = ("con_municipio", "cohorte",', "claves ya no son las ocho"),
    ("V-15 · el p de la r municipal del estrato deja de rozar el cero (módulo 10)",
     '_EST10 = m11["estrato"]\n', '_EST10 = m11["estrato"]\n_EST10["barrido"][0]["p"] = 0.4\n', "el caso del estrato"),
    ("V-15 · el p de la r municipal del estrato deja de rozar el cero (módulo 11)",
     '_b0, _b1 = _est["barrido"][0], _est["barrido"][-1]\n', '_b0, _b1 = _est["barrido"][0], _est["barrido"][-1]\n_b0["p"] = 0.4\n',
     "el módulo 11 dice que sin filtrar"),
    ("V-05 (iv) · el MEN y el ICFES pasan a tener licencias distintas y la nota seguiría diciendo una",
     '_PROC = D["fuente"]["procedencia"]   # lo que',
     '_PROC = D["fuente"]["procedencia"]; _PROC["men"]["licencia"] = "CC BY 4.0"   # lo que', "UNA licencia"),
    ("la duración declarada de un módulo se sale de ±15 % de la medida",
     '("Color", "Paletas, luminosidad y daltonismo", "20 min"),', '("Color", "Paletas, luminosidad y daltonismo", "30 min"),',
     "la duración declarada del módulo 5"),
    # --- R5 · T5.1: las guardas del quiz -------------------------------------
    ("quiz · una pregunta deja de declarar su módulo",
     "tipo: 'opcion', modulo: 1,\n        pregunta: 'Un compañero", "tipo: 'opcion',\n        pregunta: 'Un compañero",
     "no declara `modulo`"),
    ("quiz · una pregunta remite a un módulo que no es el suyo",
     "tipo: 'opcion', modulo: 5,\n        pregunta: 'Con visión normal", "tipo: 'opcion', modulo: 4,\n        pregunta: 'Con visión normal",
     "TEMAS_QUIZ la pone en el módulo 5"),
    ("quiz · el cuestionario final deja un módulo sin preguntar",
     "tipo: 'opcion', modulo: 11,", "tipo: 'opcion', modulo: 10,", "el cuestionario final cubre los módulos"),
    ("quiz · una medida escrita a mano («2 puntos»)",
     "hace falta un esquema que lo entregue.",
     "hace falta un esquema que lo entregue, y mueve 2 puntos.", "una cifra escrita a mano"),
    ("quiz · una distancia escrita a mano («a 1 km»)",
     "Cada alternativa al coropleto tiene una propiedad que la juzga, y hay que pedirla.",
     "Cada alternativa al coropleto tiene una propiedad que la juzga, a 1 km.", "una cifra escrita a mano"),
    ("quiz · una cifra en letra fuera de las frases comprobadas",
     "El percentil vale respecto de lo que se sorteó, y eso se declara.",
     "El percentil vale respecto de once sorteos, y eso se declara.", "la cifra en letra «once»"),
    ("quiz · la entradilla miente sobre los módulos que cubre",
     'sobre los módulos {_tramos(_cubre("cap3-unidades"))}', "sobre los módulos 8 a 11", "no dice qué módulos cubre"),
    ("quiz · la opción correcta se delata por la longitud",
     "con este esquema, pedir otra k no cambia las clases.",
     "con este esquema, pedir otra k no cambia las clases, y además la función no avisa de nada en absoluto.",
     "delata por su longitud"),
    ("quiz · una de varias respuestas se queda con una sola falsa",
     "como si dentro de cada unidad fuera uniforme.', correcta: true",
     "como si dentro de cada unidad fuera uniforme.', correcta: false", "al menos dos de cada"),
    ("quiz · el gráfico deja de dibujar",
     "        dibujar: graficoTresMapas3,\n", "", "no trae `dibujar`"),
    ("quiz · el enunciado cambia de caso",
     "Copias de un tutorial antiguo", "Copias de un manual", "el enunciado de cap3-quiz #6 ya no dice"),
    ("quiz · con la tasa vuelve a haber empates y la trampa del módulo 3 queda mintiendo",
     ANTES_DE_LA_TABLA, 'D["m3"]["tasa"]["n_empatados"] = 3\n' + ANTES_DE_LA_TABLA, "de la trampa del módulo 3"),
    ("quiz · sin condados empatados, el paquete deja de mover unidades",
     ANTES_DE_LA_TABLA, 'D["m3"]["n_empatados"] = 0\n' + ANTES_DE_LA_TABLA, "de las decisiones que mueven unidades"),
    ("quiz · la clave se mueve a un distractor (unidades 1)",
     ["y agregar puede subir o bajar la cifra.', correcta: true,", "la cifra de municipios tiene un error de cálculo.',"],
     ["y agregar puede subir o bajar la cifra.',", "la cifra de municipios tiene un error de cálculo.', correcta: true,"],
     "la clave de cap3-unidades #1 se movió"),
    ("quiz · una medida pegada a su unidad («16km»)",
     "Cada alternativa al coropleto tiene una propiedad que la juzga, y hay que pedirla.",
     "Cada alternativa al coropleto tiene una propiedad que la juzga, a 16km.", "una cifra escrita a mano"),
    ("quiz · «treinta» escrito a mano",
     "El percentil vale respecto de lo que se sorteó, y eso se declara.",
     "El percentil vale respecto de treinta sorteos, y eso se declara.", "la cifra en letra «treinta»"),
    ("quiz · un fragmento ya admitido dentro de otra frase («las tres»)",
     "El percentil vale respecto de lo que se sorteó, y eso se declara.",
     "El percentil vale respecto de las tres reglas, y eso se declara.", "la cifra en letra «tres»"),
    ("quiz · sin barajar, la letra de la correcta queda cargada",
     '    doc = baraja_repartida(doc, "cap3",', '    doc = doc or baraja_repartida(doc, "cap3",', "la correcta cae en la"),
    ("quiz · las claves de las trampas salen en escalera",
     ["return not posiciones_cargadas(quices) and not _en_escalera(quices)", 'SEMILLA_CONOCIDA = "cap3-r5-151"'],
     ["return not posiciones_cargadas(quices)", 'SEMILLA_CONOCIDA = "cap3-r5-3"'], "las claves salen en escalera"),
    ("quiz · la frase de fallo de una de varias respuestas remite a otro módulo",
     "o se rotula el mapa. Módulo 1.", "o se rotula el mapa. Módulo 6.", "no nombra el módulo 1 que declara"),
]

# La copia vive en un directorio temporal: sus dos rutas relativas a
# `__file__` se fijan al árbol de verdad, y la salida va a `CAP3_DESTINO`.
RUTAS_DE_LA_COPIA = [
    ("RAIZ = pathlib.Path(__file__).resolve().parent.parent",
     f"RAIZ = pathlib.Path({str(RAIZ)!r})"),
]


def ensambla_en_copia(fuente: str, tmp: pathlib.Path) -> tuple[int, str]:
    for viejo, nuevo in RUTAS_DE_LA_COPIA:
        fuente = fuente.replace(viejo, nuevo)
    copia = tmp / "ensambla_cap3.py"
    copia.write_text(fuente, encoding="utf-8")
    entorno = dict(os.environ, CAP3_DESTINO=str(tmp / "salida.html"),
                   PYTHONPATH=str(RAIZ / "precalculo"))
    r = subprocess.run([sys.executable, str(copia)], cwd=RAIZ, env=entorno,
                       capture_output=True, text=True, timeout=600)
    return r.returncode, r.stdout + r.stderr


def main() -> int:
    if not CAPITULO.exists():
        sys.exit(f"PARADO: no existe {CAPITULO.relative_to(RAIZ)}; ensámblalo con ensambla_cap3.py")
    fuente = ENSAMBLADOR.read_text(encoding="utf-8")
    publicado_antes = CAPITULO.read_bytes()
    print("=== prueba_ensambla_cap3.py — las guardas de «Describir el mapa» ===")
    for viejo, _ in RUTAS_DE_LA_COPIA:
        if fuente.count(viejo) != 1:
            print(f"  MAL  la copia del ensamblador no se puede fijar al árbol: «{viejo}» "
                  f"aparece {fuente.count(viejo)} veces")
            return 1

    cazados, colados, inertes = 0, [], []
    with tempfile.TemporaryDirectory(prefix="prueba_ensambla_cap3_") as d:
        tmp = pathlib.Path(d)
        cod, sal = ensambla_en_copia(fuente, tmp)
        if cod != 0:
            print("  MAL  la copia del ensamblador SIN mutar no sale limpia; los mutantes no medirían nada")
            print("       " + sal[-400:].replace("\n", "\n       "))
            return 1
        print("  OK   control: la copia sin mutar ensambla limpia fuera de lo publicado")
        for nombre, viejo, nuevo, espera in MUTANTES:
            # Un mutante de dos piezas (mover una marca de una opción a otra) da listas; cada pieza, una sola vez.
            pares = list(zip(viejo, nuevo)) if isinstance(viejo, list) else [(viejo, nuevo)]
            veces = [fuente.count(v) for v, _ in pares]
            if any(x != 1 for x in veces):
                inertes.append(nombre)
                print(f"  INERTE  «{nombre}»: la cadena a mutar aparece {veces} veces y debía ser 1")
                continue
            mutada = fuente
            for v, x in pares:
                mutada = mutada.replace(v, x)
            cod, sal = ensambla_en_copia(mutada, tmp)
            linea = next((l.strip() for l in sal.splitlines() if espera in l), None)
            if cod != 0 and linea:
                cazados += 1
                print(f"  OK   mutante «{nombre}» para el ensamblado: {linea[:90]}")
            else:
                colados.append(nombre)
                print(f"  MAL  mutante «{nombre}» NO para el ensamblado (código {cod}; "
                      f"la salida no dice «{espera}»)")
                print("       " + sal[-300:].replace("\n", "\n       "))

    intacto = CAPITULO.read_bytes() == publicado_antes
    if not intacto:
        print("  MAL  el capítulo publicado cambió durante los mutantes: CAP3_DESTINO no lo protegió")
    print("\n" + "=" * 70)
    print(f"  {cazados} de {len(MUTANTES)} mutantes paran el ensamblado"
          + (f" · {len(inertes)} inerte(s)" if inertes else "")
          + (f" · {len(colados)} colado(s)" if colados else ""))
    print("=" * 70)
    return 0 if (intacto and not colados and not inertes) else 1


if __name__ == "__main__":
    sys.exit(main())
