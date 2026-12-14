#!/usr/bin/env python3
"""
prueba_ensambla_cap2.py — las guardas de «Describir el mapa» y de los botones
de las proyecciones saben parar el ensamblado

Material de Estadística Espacial 2026-II (20929). 2026-11-02.

POR QUÉ EXISTE. Desde esa fecha cada mapa del capítulo 2 lleva una
descripción larga —lo que se VE en él, para quien no lo ve— y
`ensambla_cap2.py` comprueba contra el dato lo que esas frases afirman de la
forma: que con Mercator las elipses crecen hasta las filas extremas, que el
error de 3116 es más claro en la franja central, que las estaciones
invertidas caen al sur del golfo de Guinea… El mismo día los dos mapas de
proyecciones ganaron los botones de vista que su prosa prometía desde el
primer día, y otra guarda vigila que sigan ahí. Un `MAL` que nadie ha visto
salir puede estar bien escrito o puede ser incapaz de dispararse, y desde
fuera se ven igual: es la lección de T0.5. Aquí cada guarda se rompe a
propósito y tiene que parar.

CÓMO. El ensamblador se ejecuta en COPIA, en un directorio temporal, con
`CAP2_DESTINO` fuera de lo publicado (escribe el HTML antes de correr sus
guardas) y con UNA sustitución cada vez. Unos mutantes rompen el texto o el
cableado; otros, el dato que una frase afirma, inyectado justo después de que
el ensamblador lo lea: las dos cosas son lo que la guarda vigila. Cada copia
tiene que salir con error y nombrar el defecto. Un mutante cuya cadena no
aparece exactamente una vez es INERTE y también falla: no estaría probando
nada. Y antes de los mutantes, una copia SIN mutar tiene que salir limpia;
si no, un «cazado» no diría nada.

Desde la ronda 3 de la mejora del capítulo (2026-12-08) se rompen también sus
guardas: la nota del extracto en el módulo 4, Mollweide, las localidades
excluidas y el estrato del módulo 9, el panel DE-9IM, la celda del geohash, la
tabla de costes, los bloques que leen lo que no viaja o lo que su nota no
enlaza, la frase de atribución, la crónica de producción en la prosa y en el
JavaScript, y una duración declarada lejos de la medida. En la segunda pasada de
esa ronda (R3_verificacion.md), las dos guardas nuevas: el primer paso del
módulo 9 con su error de Monte Carlo (V-03) y el cierre que separa lo que avisa
de lo que calla (V-02).

Uso:  python3 precalculo/prueba_ensambla_cap2.py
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
ENSAMBLADOR = RAIZ / "precalculo" / "ensambla_cap2.py"
CAPITULO = RAIZ / "Htmls_Espacial" / "capitulo-2-crs-georreferenciacion.html"

# Donde se inyecta un dato: justo después de que el ensamblador arme sus
# atajos, antes de escribir ninguna descripción.
TRAS_LOS_DATOS = '_IC = {v["nombre"]: k for k, v in enumerate(_PCV)}\n'
# R5 · T5.2: los ejercicios, antes de que se escriba el módulo 12.
TRAS_EJ = 'N_EJERCICIOS = S["meta"]["n_ejercicios"]\n'

# (nombre, texto que aparece UNA vez en `ensambla_cap2.py`, su sustituto, lo
# que la salida tiene que decir).
MUTANTES = [
    ("un mapa de proyecciones sin `descripcion` en el registro",
     '              vista="vistaCo2", descripcion=DESC_COLOMBIA)',
     '              vista="vistaCo2", descripcion=DESC_COLOMBIA).replace("      descripcion:", "      nada:")',
     "no trae `descripcion`"),
    ("la descripción del sesgo, corta",
     "DESCRIPCIONES = {", 'DESC_SESGO = "Corto."\nDESCRIPCIONES = {', "caracteres"),
    ("la descripción del geohash, igual a su etiqueta",
     "DESCRIPCIONES = {",
     'DESC_GEOHASH = "Las celdas son rectángulos de la rejilla del geohash, no unidades administrativas."'
     '\nDESCRIPCIONES = {',
     "repite la etiqueta"),
    ("Mercator deja de ser redonda",
     # La tabla no lleva la vista plana que abre el mapa (R2, C2-02): la fila de una
     # proyección es su vista menos uno. Con el índice de la vista, el mutante tocaba
     # Web Mercator y se colaba sin probar nada.
     TRAS_LOS_DATOS, TRAS_LOS_DATOS + 'PT["omega_max_grados"][_IV["Mercator"] - 1] = 0.5\n', "Mercator:"),
    ("la rejilla del mundo, con la longitud corrida",
     TRAS_LOS_DATOS, TRAS_LOS_DATOS + '_RM["lon"] = _RM["lon"][1:] + _RM["lon"][:1]\n',
     "en las esquinas» ya no vale"),
    ("la azimutal, con la más lejana en otro sitio",
     TRAS_LOS_DATOS, TRAS_LOS_DATOS + '_RM["dist_centro_km"][0] = 19000.0\n', "azimutal:"),
    ("el meridiano de 3116, en otra columna",
     TRAS_LOS_DATOS, TRAS_LOS_DATOS + '_RC["meridiano_3116"] = -71.0\n', "Colombia, MAGNA-SIRGAS / Bogotá"),
    ("el error de 3116, lo más claro fuera de la franja central",
     TRAS_LOS_DATOS, TRAS_LOS_DATOS + '_VI["error_3116"]["menores"][1]["zona"] = "oriente"\n',
     "lo más claro ya no está en la franja central"),
    ("las invertidas, lejos del meridiano de Greenwich",
     TRAS_LOS_DATOS, TRAS_LOS_DATOS + 'cs["caja_mal"][0] = 1.5\n', "al sur del golfo de Guinea"),
    ("el sesgo nombra una tasa que el mapa no pinta",
     TRAS_LOS_DATOS, TRAS_LOS_DATOS + '_VI["sesgo"]["pct"][0] = 12.9\n', "sesgo:"),
    # Adaptado en la segunda pasada de R2 (V-12): sin Sumapaz las claras son 6 (3 + 1 + 1 y una
    # sin localidad) y subir la primera a 4 ya no rompe la mayoría; se rompe el orden, que la
    # guarda exige ahora junto a la mayoría cuando el texto dice «sobre todo en».
    ("las celdas claras del geohash, repartidas",
     TRAS_LOS_DATOS, TRAS_LOS_DATOS + '_VI["geohash"]["claras_n"][0] = 0\n', "geohash:"),
    ("el geohash pierde una celda de las que quedan fuera del encuadre",
     TRAS_LOS_DATOS, TRAS_LOS_DATOS + '_VI["geohash"]["fuera"]["n_celdas"] -= 1\n', "geohash:"),
    ("los botones de las proyecciones, sin la llamada que los pone",
     '                    "        iniciarGeomapas();\\n        cablearCap2();\\n",',
     '                    "        iniciarGeomapas();\\n        cablearCap2 && 0;\\n",',
     "sin botones de vista"),
    # --- Las guardas de la ronda 2 (las gráficas, 2026-12-07) ---------------
    ("la curva densa pierde el punto de la prosa en 150 m",
     '_GD = G["degradar"]\n', '_GD = G["degradar"]\n_GD["pct_medio"][5] = 3.1\n',
     "la curva densa de `degradar`"),
    ("el mecanismo deja de explicar mejor que perímetro/área",
     '_mc9 = po["mecanismo"]\n', '_mc9 = po["mecanismo"]\n_mc9["corr_localidades"] = 0.5\n',
     "el mecanismo ya no se mide"),
    ("«dentro» deja de ser la traspuesta de «contiene»",
     'if not (_de["caso"] == ["disjuntos"',
     '_de["matriz"][5] = _de["matriz"][3]\nif not (_de["caso"] == ["disjuntos"',
     "una sexta, dentro"),
    # --- Segunda pasada de R2 (V-01): quién gana, por lados ----------------
    ("9377 gana un municipio del oeste lejos del meridiano",
     '_ld = ep["lados"]\n', '_ld = ep["lados"]\n_ld["oeste"]["gana_9377"][3] = 1\n',
     "quien gana depende del lado"),
    ("las cuentas por lado dejan de ser las de la nube",
     '_ld = ep["lados"]\n', '_ld = ep["lados"]\n_ld["este"]["n"][0] -= 1; _ld["cerca"]["este_n"] -= 1; _ld["oeste"]["n"][0] += 1\n',
     "quien gana depende del lado"),
    ("la barra de s2 deja de rodear el radio pedido",
     '_rs2 = _bl["con_s2"]["radio_rango_1000_m"]\n', '_rs2 = [1001.0, 1016.85]\n',
     "los radios del buffer ya no quedan"),
    # --- Las guardas de la ronda 3 (2026-12-08) -----------------------------
    ("Mollweide se aparta un 2 % de s = 1",
     '_i_moll = PT["nombre"].index("Mollweide")\n',
     '_i_moll = PT["nombre"].index("Mollweide")\nPT["s_max"][_i_moll] = 1.02\n',
     "Mollweide ya no se"),
    ("la razón mínima del extracto deja de bajar de k₀²",
     '_cc = EX["cifras"]["completo"]\n',
     '_cc = EX["cifras"]["completo"]\n_cx = dict(_cx, razon_min_9377=_cc["razon_min_9377"])\n',
     "la razón mínima del extracto"),
    ("una localidad de 30 sedes o más queda fuera de las correlaciones",
     '_UMB = D["visto"]["sesgo"]["umbral_cuadro"]\n',
     '_UMB = D["visto"]["sesgo"]["umbral_cuadro"]\n_UMB = 20\n',
     "las localidades excluidas"),
    ("la tasa por estrato pasa a ser monótona",
     '_pe = po["por_estrato"]\n', '_pe = dict(po["por_estrato"], monotono_en_estrato=True)\n',
     "la tasa por estrato"),
    ("el patrón F***1**** pasa a cumplirse en la esquina",
     '_pl = _dp["patron_linea"]\n', '_pl = dict(_dp["patron_linea"], esquina=True)\n',
     "el panel DE-9IM ya no"),
    ("la celda de siete caracteres deja de medir como el vecino",
     '_niv, _fro = _gh["niveles"], _gh["frontera"]\n',
     '_niv, _fro = _gh["niveles"], _gh["frontera"]\n_gh = dict(_gh, d_vecino_mediana_m=100.0)\n',
     "la celda de siete caracteres"),
    ("la tabla de costes, con estaciones invertidas dentro de Colombia",
     'if not (ig["geohash"]["niveles"][2]["longitud"] == 6 and cs["coma_decimal"]',
     'cs["n_en_colombia"] = 3\nif not (ig["geohash"]["niveles"][2]["longitud"] == 6 and cs["coma_decimal"]',
     "la tabla de costes"),
    ("un bloque vuelve a leer datos/procesado",
     'est = pd.read_csv("entrega/datos/cap2_estaciones.csv")',
     'est = pd.read_csv("datos/procesado/cap2_estaciones.csv")',
     "lee algo que no viaja"),
    ("un bloque lee un archivo que su nota no enlaza",
     'sedes = pd.read_csv("entrega/datos/cap2_sedes.csv")',
     'sedes = pd.read_csv("entrega/datos/cap2_sedes_todas.csv")',
     "y su nota no lo enlaza"),
    ("las notas de descarga pierden la frase de atribución",
     'FRASE_TERCEROS = "Son datos de terceros que se redistribuyen <strong>con atribución</strong>:"',
     'FRASE_TERCEROS = "Son datos de terceros:"',
     "frase de atribución"),
    ("la crónica de producción vuelve a la prosa",
     "<p>El segundo paso baja de la localidad a la sede.",
     "<p>El generador baja de la localidad a la sede.",
     "T3.4: crónica"),
    ("la crónica de producción vuelve a una retroalimentación del quiz",
     "Primero se corrige la etiqueta. Módulo 5.' }",
     "Primero se corrige la etiqueta, como pide el plan del curso. Módulo 5.' }",
     "T3.4: crónica"),
    ("la duración del módulo 2 se declara lejos de la medida",
     '"Cuánto mide un grado", "7 min"', '"Cuánto mide un grado", "12 min"',
     "T3.1: la duración declarada del módulo 2"),
    # Segunda pasada de la ronda 3 (R3_verificacion.md, 2026-12-08).
    ("V-03 · el estrato sale monótono en muchas remuestras",
     '_MC1 = _sg["mc"]\n', '_sg["mc"]["pct_estrato_monotono"] = 40.0\n_MC1 = _sg["mc"]\n',
     "el primer paso ya no sale igual"),
    ("V-03 · el rango del factor deja fuera el de R",
     '_MC1 = _sg["mc"]\n', '_sg["mc"]["factor_rango"] = [60.0, 80.0]\n_MC1 = _sg["mc"]\n',
     "el primer paso ya no sale igual"),
    ("V-03 · la mejor localidad cambia en muchas remuestras",
     '_MC1 = _sg["mc"]\n', '_sg["mc"]["pct_mejor_igual"] = 60.0\n_MC1 = _sg["mc"]\n',
     "el primer paso ya no sale igual"),
    ("V-02 · el archivo mezclado pasa a avisar en st_as_sf",
     "# R3, segunda pasada (V-02): el cierre separa",
     'cs["coma_decimal"]["mezcla"]["st_as_sf_avisa"] = True\n# R3, segunda pasada (V-02): el cierre separa',
     "el cierre dice que avisan"),
    ("V-02 · st_set_crs deja de avisar",
     "# R3, segunda pasada (V-02): el cierre separa",
     'et["avisos"]["set_crs_avisa"] = False\n# R3, segunda pasada (V-02): el cierre separa',
     "el cierre dice que avisan"),
    ("V-02 · as.numeric deja de avisar",
     "# R3, segunda pasada (V-02): el cierre separa",
     'cs["coma_decimal"]["as_numeric_avisa"] = False\n# R3, segunda pasada (V-02): el cierre separa',
     "el cierre dice que avisan"),
    # R5 · T5.1 (2026-12-11): las guardas de las dos autoevaluaciones. Un
    # mutante con una LISTA de pares (viejo, nuevo) y `None` aplica todos.
    ("T5.1 · la baraja vuelve a la semilla fija del capítulo, sin repartir",
     '    doc = baraja_repartida(doc, "cap2", semilla_conocida=SEMILLA_CONOCIDA, donde="ensambla_cap2.py",\n',
     '    doc = baraja_documento(doc, "cap2"); _x = dict(semilla_conocida=SEMILLA_CONOCIDA, donde="ensambla_cap2.py",\n',
     "acierta de más"),
    ("T5.1 · la correcta del módulo 1 delata por su longitud",
     "{ texto: 'Un corrimiento de casi el mismo tamaño en todo el mapa, sin aviso.', correcta: true,",
     "{ texto: 'Un corrimiento de casi el mismo tamaño en todo el mapa, sin aviso, que ningún programa detecta al cargar.', correcta: true,",
     "delata por su longitud"),
    ("T5.1 · la correcta vuelve a ser la más larga en cuatro de once",
     [("{ texto: 'Ningún aviso: el objeto es válido, y casi todas caen en la Antártida.', correcta: true,",
       "{ texto: 'Ningún aviso: el objeto es válido, y casi todas las estaciones caen en la Antártida.', correcta: true,"),
      ("{ texto: 'Que dos vecinos muy próximos caen a menudo en celdas distintas.', correcta: true,",
       "{ texto: 'Que dos vecinos muy próximos caen a menudo en celdas distintas del geohash.', correcta: true,")],
     None, "la correcta es la opción más larga en 4 de las 11"),
    # Con tres ciertas de cuatro ninguna semilla reparte las letras, y la
    # baraja PARA antes: el mutante baraja con la semilla fija para llegar a
    # la guarda de la forma.
    ("T5.1 · una de varias respuestas con una sola falsa",
     [("{ texto: 'Con s2 apagado, el área de Colombia sale mayor que con s2 encendido.', correcta: false,",
       "{ texto: 'Con s2 apagado, el área de Colombia sale mayor que con s2 encendido.', correcta: true,"),
      ('    doc = baraja_repartida(doc, "cap2", semilla_conocida=SEMILLA_CONOCIDA, donde="ensambla_cap2.py",\n',
       '    doc = baraja_documento(doc, "cap2"); _x = dict(semilla_conocida=SEMILLA_CONOCIDA, donde="ensambla_cap2.py",\n')],
     None, "hacen falta al menos dos de cada"),
    ("T5.1 · los absolutos vuelven a vivir solo en las falsas",
     [("{ texto: 'Sí: con una correlación así, vale para el vecino y para el umbral.', correcta: false,",
       "{ texto: 'Sí: una correlación tan alta la valida para cualquier uso que se le dé.', correcta: false,"),
      ("{ texto: 'No: los grados no son metros, y la matriz no se puede usar tal cual.', correcta: false,",
       "{ texto: 'No: los grados no son metros, así que la matriz no sirve para nada.', correcta: false,"),
      ("{ texto: 'Para el vecino más próximo sí, el orden aguanta; para un umbral en km, no.', correcta: true,",
       "{ texto: 'Para el vecino más próximo sí; para un umbral de vecindad en km, no.', correcta: true,")],
     None, "el absoluto delata las falsas"),
    ("T5.1 · la pregunta del índice declara otro módulo",
     "tipo: 'opcion', modulo: 11,\n        pregunta: 'La unión de las '",
     "tipo: 'opcion', modulo: 9,\n        pregunta: 'La unión de las '",
     "declara `modulo: 9`"),
    ("T5.1 · lo que se lee al fallar la numérica manda a otro módulo",
     "En el meridiano central k vale k₀, y es su mínimo. Módulo 4.'",
     "En el meridiano central k vale k₀, y es su mínimo. Módulo 3.'",
     "manda sobre todo al módulo 3"),
    ("T5.1 · la pregunta del módulo 3 cambia de caso sin revisar su clave",
     "pregunta: 'Vas a colorear los países del mundo según su densidad de población,",
     "pregunta: 'Vas a colorear los países del mundo según su renta por habitante,",
     "ya no dice «densidad de población»"),
    ("T5.1 · el gráfico del módulo 3 vuelve a no dibujarse",
     "dibujar: graficoEscalaArea2, descripcionGrafico:", "descripcionGrafico:",
     "no trae `dibujar`"),
    ("T5.1 · la numérica pide tres decimales con la tolerancia de cuatro",
     "Da cuatro decimales.'", "Da tres decimales.'",
     "media unidad del último"),
    ("T5.1 · la entradilla del final vuelve a prometer los once módulos",
     "' preguntas sobre los módulos ' + CUBRE_FINAL + '.')}",
     "' preguntas sobre los once módulos anteriores.')}",
     "promete todos los módulos"),
    ("T5.1 · el anuncio de las trampas cuenta otra cosa",
     "Antes de seguir, {_en_letra(N_TRAMPAS)} preguntas,", "Antes de seguir, cinco preguntas,",
     "el módulo 6 anuncia"),
    ("T5.1 · una cifra escrita a mano en una retroalimentación",
     "' m respecto de WGS84, entre '", "' m (unos 500) respecto de WGS84, entre '",
     "cifra escrita a mano"),
    # Revisión de la T5.1: la lista blanca, anclada a sus frases. Una medida con las cifras de
    # las excepciones («2 puntos», «a 1 km», «de 1 m»…) ya no pasa.
    ("T5.1 · «2 puntos» de margen escritos a mano (lista blanca: la DE-9IM)",
     "'El panel «Ver de dónde sale Φ(−d/σ)» lo deduce paso a paso. Módulo 9.'",
     "'El panel «Ver de dónde sale Φ(−d/σ)» lo deduce paso a paso, con 2 puntos de margen. Módulo 9.'",
     "cifra escrita a mano"),
    ("T5.1 · «1 punto» de cada cuatro, a mano",
     "'La proximidad en el texto no es la proximidad en el espacio. Módulo 11.'",
     "'La proximidad en el texto no es la proximidad en el espacio: falla en 1 punto de cada cuatro. Módulo 11.'",
     "cifra escrita a mano"),
    ("T5.1 · «a 1 km» escrito a mano (lista blanca: s = 1)",
     "'bordes, no el tamaño: afinar la rejilla lo empeora. Módulo 11.'",
     "'bordes, no el tamaño: a 1 km ya los hay. Módulo 11.'",
     "cifra escrita a mano"),
    ("T5.1 · «de 1 m» escrito a mano",
     "'Un polígono repetido suma su área dos veces: la suma saldría mayor, no menor. Módulo 10.'",
     "'Un polígono repetido suma su área dos veces (con un margen de 1 m): la suma saldría mayor. Módulo 10.'",
     "cifra escrita a mano"),
    ("T5.1 · «vale 1» con unidad, a mano",
     "'Hace falta que s no se aparte de 1 en ningún sitio. Módulo 3.'",
     "'Hace falta que s no se aparte de 1 en ningún sitio; la celda vale 1 km. Módulo 3.'",
     "cifra escrita a mano"),
    ("T5.1 · la peor localidad deja de salir igual en todas las remuestras",
     '    pt, fm, cs, po = D["proyecciones"]["tabla"], D["formatos"], D["csv_sf"], D["posicional"]\n',
     '    D["posicional"]["sesgo"]["mc"]["pct_peor_igual"] = 99.6\n'
     '    pt, fm, cs, po = D["proyecciones"]["tabla"], D["formatos"], D["csv_sf"], D["posicional"]\n',
     "del mecanismo del módulo 9"),
    ("T5.1 · la entradilla del final vuelve a sugerir que el 4, el 5 y el 6 salen en ella",
     'módulos {CUBRE_FINAL}; {SOLO_TRAMPAS}. Ninguna',
     'módulos {CUBRE_FINAL}; los del 3 al 6 tienen además las suyas en las trampas del módulo 6. Ninguna',
     "sugiere que salen"),
    ("T5.1 · una cifra calculada en el quiz",
     "n5(DATOS_CAP2.elipsoide.datum.desp_medio_m, 0)", "n5(DATOS_CAP2.elipsoide.datum.desp_medio_m * 1.0, 0)",
     "calcula o escribe el número"),
    ("T5.1 · la esquina pasa a compartir lindero (la clave de la DE-9IM ya no se sostiene)",
     '    pt, fm, cs, po = D["proyecciones"]["tabla"], D["formatos"], D["csv_sf"], D["posicional"]\n',
     '    D["topologia"]["de9im_panel"]["patron_linea"]["matriz_esquina"] = "FF2F11212"\n'
     '    pt, fm, cs, po = D["proyecciones"]["tabla"], D["formatos"], D["csv_sf"], D["posicional"]\n',
     "DE-9IM del módulo 10"),
    ("T5.1 · una estación invertida cae en Colombia (la clave de lon/lat ya no se sostiene)",
     '    pt, fm, cs, po = D["proyecciones"]["tabla"], D["formatos"], D["csv_sf"], D["posicional"]\n',
     '    D["csv_sf"]["n_en_colombia"] = 3\n'
     '    pt, fm, cs, po = D["proyecciones"]["tabla"], D["formatos"], D["csv_sf"], D["posicional"]\n',
     "lon/lat del módulo 8"),
    # R5 · T5.2 (2026-12-11): las guardas de los ejercicios. Los datos se inyectan antes de
    # que el módulo 12 se escriba, donde el ensamblador cuenta los ejercicios.
    ("T5.2 · el ejercicio 7 pierde su código",
     "ejercicio(k, S[f'e{k}'], CODIGOS[k - 1])", "ejercicio(k, S[f'e{k}'], CODIGOS[k - 1] if k != 7 else '')",
     "la solución del ejercicio 7 no trae su código de r"),
    ("T5.2 · el código del ejercicio 9 pierde su salida anunciada",
     TRAS_EJ, TRAS_EJ + 'CODIGOS[8] = CODIGOS[8].replace("#&gt;", "# ")\n',
     "no trae su código de r con salida anunciada"),
    ("T5.2 · un ejercicio sin pista",
     TRAS_EJ, TRAS_EJ + 'S["e8"]["pista"] = ""\n', "el ejercicio 8 no trae su pista"),
    ("T5.2 · un apartado sin su fila en la tabla de pasos",
     TRAS_EJ, TRAS_EJ + 'S["e11"]["pasos"].pop()\n', "el apartado (c) del ejercicio 11"),
    ("T5.2 · el ejercicio 1 repite una cifra del módulo 4",
     TRAS_EJ, TRAS_EJ + 'S["e1"]["pasos"][2]["valor"] = [_co["max_3116_pct"], 0.5765863243]\n',
     "el ejercicio 1 publica cifras que ya publica el módulo 4"),
    ("T5.2 · el ejercicio 1 vuelve a los municipios",
     TRAS_EJ, TRAS_EJ + 'S["e1"]["enunciado"] = S["e1"]["enunciado"].replace("DEPARTAMENTO", "MUNICIPIO")\n',
     "el ejercicio 1 ya no trabaja por departamento"),
    ("T5.2 · el ejercicio 3 deja de medir el fallo de la caja",
     TRAS_EJ, TRAS_EJ + 'S["e3"]["solucion"]["desplazado"]["caja"] = [43, 0, 0]\n',
     "el ejercicio 3 ya no mide un caso"),
    ("T5.2 · la lectura del ejercicio 3 calla lo que la caja deja pasar",
     TRAS_EJ, TRAS_EJ + 'S["e3"]["lectura"] = S["e3"]["lectura"].replace("filas invertidas que deja pasar", "filas que deja")\n',
     "la lectura del ejercicio 3 no cuenta"),
    ("T5.2 · un ejercicio lee la capa completa, fuera del extracto",
     TRAS_EJ, TRAS_EJ + 'CODIGOS[9] = CODIGOS[9].replace("entrega/datos/taller2_localidades.gpkg", "datos/procesado/bogota_localidades.gpkg")\n',
     "fuera de entrega/datos/"),
    # Verificación de la T5.2 (H8 y H9): la ruta partida en trozos y la cifra del M4 en la lectura.
    ("T5.2 · un ejercicio lee la capa completa con file.path en trozos",
     TRAS_EJ, TRAS_EJ + 'CODIGOS[9] = CODIGOS[9].replace(\'st_read("entrega/datos/taller2_localidades.gpkg"\', '
     '\'st_read(file.path("datos", "procesado", "bogota_localidades.gpkg")\')\n',
     "lee bogota_localidades.gpkg, que el extracto no publica"),
    ("T5.2 · la lectura del ejercicio 1 escribe una cifra del módulo 4",
     TRAS_EJ, TRAS_EJ + 'S["e1"]["lectura"] += " El módulo 4 daba " + n(_co["max_9377_pct"]) + " %."\n',
     "el texto del ejercicio 1 escribe cifras que ya publica el módulo 4"),
    # Reverificación (O6): la ruta en una variable, en R y en Python.
    ("T5.2 · un ejercicio lee la capa completa por una variable de ruta, en R",
     TRAS_EJ, TRAS_EJ + 'CODIGOS[9] = CODIGOS[9].replace(\'st_read("entrega/datos/taller2_localidades.gpkg"\', '
     '\'ruta = file.path("datos", "procesado"); st_read(file.path(ruta, "bogota_localidades.gpkg")\')\n',
     "lee bogota_localidades.gpkg, que el extracto no publica"),
    ("T5.2 · un ejercicio lee la capa completa por una variable de ruta, en Python",
     TRAS_EJ, TRAS_EJ + 'CODIGOS[9] = CODIGOS[9].replace(\'gpd.read_file("entrega/datos/taller2_localidades.gpkg")\', '
     '\'gpd.read_file(d / "bogota_localidades.gpkg")\').replace("import geopandas as gpd\\n", '
     '"import geopandas as gpd\\nimport pathlib\\nd = pathlib.Path(\\"datos\\", \\"procesado\\")\\n", 1)\n',
     "lee bogota_localidades.gpkg, que el extracto no publica"),
    # Reverificación (O7): la cifra del M4 en la pista, en una fila de texto y con dos decimales.
    ("T5.2 · la pista del ejercicio 1 escribe una cifra del módulo 4",
     TRAS_EJ, TRAS_EJ + 'S["e1"]["pista"] += " El módulo 4 daba " + n(_co["max_9377_pct"]) + " %."\n',
     "el texto del ejercicio 1 escribe cifras que ya publica el módulo 4"),
    ("T5.2 · una fila de texto del ejercicio 1 lleva una cifra del módulo 4",
     TRAS_EJ, TRAS_EJ + 'S["e1"]["pasos"].append({"paso": "(c) Del módulo 4", "valor": n(_co["max_9377_pct"]) + " %"})\n',
     "el texto del ejercicio 1 escribe cifras que ya publica el módulo 4"),
    ("T5.2 · la lectura del ejercicio 1 lleva una cifra del módulo 4 con dos decimales",
     TRAS_EJ, TRAS_EJ + 'S["e1"]["lectura"] += " El módulo 4 daba " + n(_co["max_9377_pct"], 2) + " %."\n',
     "el texto del ejercicio 1 escribe cifras que ya publica el módulo 4"),
    ("T5.2 · la entradilla vuelve a decir cinco ejercicios",
     "<p>Y {_en_letra(N_EJERCICIOS)} ejercicios guiados,", "<p>Y cinco ejercicios guiados,",
     "la entradilla del módulo 12 no dice que hay 11 ejercicios"),
    ("T5.2 · la entradilla dice otros módulos",
     "      {_tramos(MODULOS_EJ)}; cada uno dice de cuál es.", "      {_tramos(MODULOS_EJ[1:])}; cada uno dice de cuál es.",
     "dice otros módulos"),
    ("T5.2 · la barra vuelve a contar cinco ejercicios",
     'f"{N_FINAL} preguntas y {N_EJERCICIOS} ejercicios"', 'f"{N_FINAL} preguntas y 5 ejercicios"',
     "la barra no cuenta los ejercicios"),
]

# Reverificación (O6): lo que la guarda de archivos NO debe parar. Escribir en una carpeta
# temporal y volver a leerlo es legítimo; antes paraba con «lee copia.gpkg».
LEGITIMOS = [
    ("T5.2 · R escribe una copia en tempdir()",
     TRAS_EJ, TRAS_EJ + 'CODIGOS[9] = CODIGOS[9].replace("library(sf)\\n", '
     '"library(sf)\\nst_write(st_read(\\"entrega/datos/taller2_localidades.gpkg\\"), '
     'file.path(tempdir(), \\"copia.gpkg\\"))\\n", 1)\n'
     'assert "tempdir(), \\"copia.gpkg" in CODIGOS[9], "legítimo inerte"\n'),
    ("T5.2 · Python escribe una copia en tempfile.mkdtemp()",
     TRAS_EJ, TRAS_EJ + 'CODIGOS[9] = CODIGOS[9].replace("import geopandas as gpd\\n", '
     '"import geopandas as gpd\\nimport pathlib, tempfile\\n'
     'gpd.read_file(\\"entrega/datos/taller2_localidades.gpkg\\").to_file('
     'pathlib.Path(tempfile.mkdtemp()) / \\"copia.gpkg\\")\\n", 1)\n'
     'assert "mkdtemp()) / \\"copia.gpkg" in CODIGOS[9], "legítimo inerte"\n'),
]

# La copia vive en un directorio temporal: sus dos rutas relativas a
# `__file__` se fijan al árbol de verdad, y la salida va a `CAP2_DESTINO`.
RUTAS_DE_LA_COPIA = [
    ("RAIZ = pathlib.Path(__file__).resolve().parent.parent",
     f"RAIZ = pathlib.Path({str(RAIZ)!r})"),
]


def ensambla_en_copia(fuente: str, tmp: pathlib.Path) -> tuple[int, str]:
    for viejo, nuevo in RUTAS_DE_LA_COPIA:
        fuente = fuente.replace(viejo, nuevo)
    copia = tmp / "ensambla_cap2.py"
    copia.write_text(fuente, encoding="utf-8")
    entorno = dict(os.environ, CAP2_DESTINO=str(tmp / "salida.html"),
                   PYTHONPATH=str(RAIZ / "precalculo"))
    r = subprocess.run([sys.executable, str(copia)], cwd=RAIZ, env=entorno,
                       capture_output=True, text=True, timeout=600)
    return r.returncode, r.stdout + r.stderr


def main() -> int:
    if not CAPITULO.exists():
        sys.exit(f"PARADO: no existe {CAPITULO.relative_to(RAIZ)}; ensámblalo con ensambla_cap2.py")
    fuente = ENSAMBLADOR.read_text(encoding="utf-8")
    publicado_antes = CAPITULO.read_bytes()
    print("=== prueba_ensambla_cap2.py — las guardas de «Describir el mapa» y de los botones ===")
    for viejo, _ in RUTAS_DE_LA_COPIA:
        if fuente.count(viejo) != 1:
            print(f"  MAL  la copia del ensamblador no se puede fijar al árbol: «{viejo}» "
                  f"aparece {fuente.count(viejo)} veces")
            return 1

    cazados, colados, inertes = 0, [], []
    with tempfile.TemporaryDirectory(prefix="prueba_ensambla_cap2_") as d:
        tmp = pathlib.Path(d)
        cod, sal = ensambla_en_copia(fuente, tmp)
        if cod != 0:
            print("  MAL  la copia del ensamblador SIN mutar no sale limpia; los mutantes no medirían nada")
            print("       " + sal[-400:].replace("\n", "\n       "))
            return 1
        print("  OK   control: la copia sin mutar ensambla limpia fuera de lo publicado")
        for nombre, viejo, nuevo, espera in MUTANTES:
            pares = viejo if isinstance(viejo, list) else [(viejo, nuevo)]
            malos = [v for v, _ in pares if fuente.count(v) != 1]
            if malos:
                inertes.append(nombre)
                print(f"  INERTE  «{nombre}»: la cadena a mutar aparece {fuente.count(malos[0])} veces y debía ser 1")
                continue
            mutada = fuente
            for v, nv in pares:
                mutada = mutada.replace(v, nv)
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

        for nombre, viejo, nuevo in LEGITIMOS:
            if fuente.count(viejo) != 1:
                inertes.append(nombre)
                print(f"  INERTE  «{nombre}»: la cadena a mutar no aparece una sola vez")
                continue
            mutada = fuente.replace(viejo, nuevo)
            if mutada == fuente or "CODIGOS[9] = CODIGOS[9].replace" not in mutada:
                inertes.append(nombre)
                continue
            cod, sal = ensambla_en_copia(mutada, tmp)
            if cod == 0:
                print(f"  OK   legítimo «{nombre}» ensambla limpio")
            else:
                colados.append(nombre)
                linea = next((l.strip() for l in sal.splitlines() if "T5.2" in l), sal[-200:])
                print(f"  MAL  legítimo «{nombre}» para el ensamblado: {linea[:120]}")

    intacto = CAPITULO.read_bytes() == publicado_antes
    if not intacto:
        print("  MAL  el capítulo publicado cambió durante los mutantes: CAP2_DESTINO no lo protegió")
    print("\n" + "=" * 70)
    print(f"  {cazados} de {len(MUTANTES)} mutantes paran el ensamblado · {len(LEGITIMOS)} legítimos"
          + (f" · {len(inertes)} inerte(s)" if inertes else "")
          + (f" · {len(colados)} colado(s)" if colados else ""))
    print("=" * 70)
    return 0 if (intacto and not colados and not inertes) else 1


if __name__ == "__main__":
    sys.exit(main())
