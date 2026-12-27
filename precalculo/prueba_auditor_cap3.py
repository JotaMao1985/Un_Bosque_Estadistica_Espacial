#!/usr/bin/env python3
"""
prueba_auditor_cap3.py — le rompe el precálculo al auditor y exige que lo cace

Material de Estadística Espacial 2026-II (20929). T2.4b.

POR QUÉ EXISTE. Un auditor que informa «0 fallos» la primera vez que corre
no ha demostrado nada: puede estar comprobando bien o puede estar
comprobando cosas incapaces de fallar. Es la regla 1 de
[[feedback-auditar-trabajo]], y en T0.5 ese recuento empezó siendo 14 de 76.

La maquinaria vive en `prueba_auditor_base.py`. Aquí solo se declara QUÉ
romper, que es lo único propio del capítulo.

LAS FAMILIAS DE DEFECTO. Cada una imita un fallo que ya ocurrió de verdad
en este proyecto o que este capítulo puede sufrir:

   1. cifra publicada que deja de cuadrar con la fuente primaria
   2. cifra derivada que deja de cuadrar con las que la generan
   3. relación cualitativa que se rompe (monotonías, órdenes, signos)
   4. BANDERA que deja de coincidir con el hecho que afirma   ← T1.1, regla 4
   5. propiedad TEÓRICA exacta que se viola (corr = 1 de los cartogramas)
   6. discrepancia declarada que pierde su explicación         ← A.2
   7. simulación de daltonismo alterada                        ← T2.4
   8. cortes, capas, caja o cuantización del .geomapa          ← T0.3
   9. tilde convertida en bytes crudos <c3><b3>                ← T0.5
  10. flotante con más decimales de los declarados             ← T0.5
  11. solución de un ejercicio guiado alterada
  12. coherencia entre módulos rota
  13. recuento del gerrymandering que no cuadra con su rejilla

UNA INYECCIÓN NO PUEDE USAR UN VALOR QUE YA ESTÉ EN EL ARCHIVO. Si la
cifra falsa coincide con otra real, el auditor podría «cazarla» por el
motivo equivocado y el arnés se felicitaría solo.

Uso:  python3 precalculo/prueba_auditor_cap3.py
Devuelve 1 si algún defecto se cuela.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from prueba_auditor_base import arnes

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PRECALCULO = RAIZ / "precalculo"
SALIDAS = PRECALCULO / "salidas"
AUDITOR = PRECALCULO / "audita_cap3.py"

ARCHIVOS = {
    "datos": ("CAP3_DATOS", "cap3_datos.json"),
    "mapas": ("CAP3_MAPAS", "cap3_mapas.json"),
    "soluciones": ("CAP3_SOLUCIONES", "cap3_soluciones.json"),
}

PY = json.loads((PRECALCULO / "versiones_py.json").read_text(
    encoding="utf-8"))["ejecutable"]


def capa(m, id_):
    """La capa del mapa municipal por su id, no por su lugar: añadir una capa (R2 · V-13) corría todos los índices."""
    return next(c for c in m["municipios"]["capas"] if c["id"] == id_)


def defectos():
    """(nombre, archivo, tipo, acción). tipo ∈ {'obj', 'txt'}."""
    D = []

    def obj(nombre, clave, fn):
        D.append((nombre, clave, "obj", fn))

    def txt(nombre, clave, busca, pone):
        D.append((nombre, clave, "txt", (busca, pone)))

    # --- 1. Cifras contra la fuente primaria --------------------------
    obj("1 · la deserción media deja de cuadrar con el CSV",
        "datos", lambda d: d["m1"]["desercion"].__setitem__("media", 7.7313131313))
    obj("1 · el nº de municipios con dato cambia",
        "datos", lambda d: d["m1"].__setitem__("n_con_dato", 1077))
    obj("1 · los registros publicables de Saber 11 cambian",
        "datos", lambda d: d["fuente"].__setitem__("n_publicable", 1065433))
    # R4 · T4.2 (A-006): el recuento por calendario de la cohorte, que ahora la prosa publica.
    obj("1 · R4 · los colegios de calendario A de la cohorte dejan de cuadrar con el archivo",
        "datos", lambda d: d["fuente"]["calendario"].__setitem__("n_A", 1060977))
    obj("1 · R4 · los colegios de calendario B de la cohorte dejan de cuadrar con el archivo",
        "datos", lambda d: d["fuente"]["calendario"].__setitem__("n_B", 1359))
    obj("1 · R4 · los colegios de calendario «OTRO» de la cohorte dejan de cuadrar con el archivo",
        "datos", lambda d: d["fuente"]["calendario"].__setitem__("n_otro", 3093))
    obj("1 · R4 · los registros sin calendario dejan de cuadrar con el archivo",
        "datos", lambda d: d["fuente"]["calendario"].__setitem__("n_vacio", 7))
    obj("1 · R4 · el % de calendario A no sale de sus recuentos",
        "datos", lambda d: d["fuente"]["calendario"].__setitem__("pct_A", 98.1234567))
    obj("1 · la r individual de la escalera deja de ser la del microdato",
        "datos", lambda d: d["m8"].__setitem__("r_individuo", 0.4413131313))
    obj("1 · el nº de condados empatados de nc cambia",
        "datos", lambda d: d["m3"].__setitem__("n_empatados", 37))
    obj("1 · el solape de los dos top-20 del módulo 2 cambia",
        "datos", lambda d: d["m2"].__setitem__("solape_top20", 7))
    obj("1 · los estudiantes sin polígono cambian",
        "datos", lambda d: d["m11"]["sin_poligono"].__setitem__("n_estudiantes", 431))

    # --- 2. Cifras derivadas que dejan de cuadrar ---------------------
    obj("2 · el % de mapas distintos no sale de sus dos números",
        "datos", lambda d: d["m1"].__setitem__("pct_distintos", 71.4285714286))
    obj("2 · la caída de una paleta no sale de sus dos distancias",
        "datos", lambda d: d["m5"]["paletas"][0]["simulaciones"][0].__setitem__(
            "caida_pct", 51.1717171717))
    obj("2 · la brecha ponderada del módulo 9 no sale de sus dos medias",
        "datos", lambda d: d["m9"]["sin_ponderar"].__setitem__(
            "brecha_ponderada", 0.1919191919))
    obj("2 · el radio de los símbolos deja de ser la raíz de la razón",
        "datos", lambda d: d["m7"]["simbolos"].__setitem__("radio_max_rel", 41.1717171717))
    obj("2 · el desvío por quedarse fuera del mapa no sale de sus dos r",
        "datos", lambda d: d["m8"]["cartografica"].__setitem__(
            "desvio_departamental", 0.0313131313))
    obj("2 · el % del top-10 del módulo 2 deja de cuadrar",
        "datos", lambda d: d["m2"].__setitem__("pct_estudiantes_top10", 41.7171717171))

    # --- 3. Relaciones cualitativas ----------------------------------
    obj("3 · la nube individual deja de ser monótona",
        "datos", lambda d: d["m10"]["nube_individual"][7].__setitem__("media", 191.7171717171))
    obj("3 · los cuantiles de una familia del módulo 9 se desordenan",
        "datos", lambda d: d["m9"]["contiguas"].__setitem__("q50", 0.0313131313))
    obj("3 · el cartograma contiguo deja de mejorar al iterar más",
        "datos", lambda d: d["m7"]["barrido_contiguo"][3].__setitem__(
            "max_error_rel", 9.1717171717))
    obj("3 · el histograma del módulo 9 deja de sumar las 1 000",
        "datos", lambda d: d["m9"]["hist_contiguas"]["conteo"].__setitem__(0, 77))
    obj("3 · el mínimo y el máximo de escaños dejan de diferir",
        "datos", lambda d: d["m9"]["gerrymandering"].__setitem__("escanos_min",
                                                                 d["m9"]["gerrymandering"]["escanos_max"]))

    # --- 4. Banderas contra el hecho que afirman ---------------------
    # Hasta el 2026-12-14 aquí se apagaba `invierte_signo`, una bandera escrita a mano: la r sin
    # filtrar no se distingue de cero, así que no hay signo que invertir. Queda el intervalo.
    obj("4 · la r del estrato sin filtrar pasa a distinguirse de cero",
        "datos", lambda d: d["m11"]["estrato"]["barrido"][0].__setitem__("hi", -0.0171717171))

    # --- 5. Propiedades teóricas exactas -----------------------------
    obj("5 · el cartograma de Olson deja de ser exactamente proporcional",
        "datos", lambda d: d["m7"]["cartogramas"][0].__setitem__("corr", 0.9917171717))
    obj("5 · el de Dorling publica un error relativo que ya no es exacto",
        "datos", lambda d: d["m7"]["cartogramas"][1].__setitem__(
            "max_error_rel", 0.0313131313))
    obj("5 · el contiguo pasa a declararse exactamente proporcional",
        "datos", lambda d: d["m7"]["cartogramas"][2].__setitem__("corr", 1.0))
    obj("5 · el reparto del hexbin deja de conservar el total",
        "datos", lambda d: d["m7"]["hexbin"].__setitem__("error_reparto_rel", 0.0171717171))
    obj("5 · el Olson propio y el del paquete dejan de diferir en un factor global",
        "datos", lambda d: d["m7"]["contraste_olson"].__setitem__("cv_razon", 0.0031313131))

    # --- 6. La discrepancia declarada de A.2 -------------------------
    obj("6 · los empates en los cortes de cuantiles desaparecen",
        "datos", lambda d: [e.__setitem__("n_iguales", 0)
                            for e in d["m3"]["empates_en_cortes"]])
    obj("6 · el convenio de intervalo de Python se iguala al de R",
        "datos", lambda d: d["m3"].__setitem__("convenio_python", "[a, b)"))
    obj("6 · los cuantiles pasan a coincidir con Python (se pierde A.2)",
        "datos", lambda d: d["m3"]["esquemas"][1].__setitem__("tam", [24, 27, 11, 19, 19]))
    obj("6 · Fisher-Jenks deja de coincidir entre R y Python",
        "datos", lambda d: d["m3"]["esquemas"][2].__setitem__("tam", [30, 36, 19, 11, 4]))

    # --- 7. La simulación de daltonismo ------------------------------
    obj("7 · un color simulado de las anclas cambia",
        "datos", lambda d: d["m5"]["anclas_cvd"][0]["salida"].__setitem__(0, "#7B7B17"))
    obj("7 · la matriz de deuteranopia deja de ser la de Machado",
        "datos", lambda d: d["m5"]["matriz_deuteranopia"].__setitem__(0, 0.3173131313))
    obj("7 · el dE del rojo/verde bajo daltonismo se infla",
        "datos", lambda d: d["m5"]["rojo_verde"].__setitem__(
            "dE_deuteranopia", 71.7171717171))
    obj("7 · el rango de luminosidad de una paleta cambia",
        "datos", lambda d: d["m5"]["paletas"][3].__setitem__(
            "rango_luminosidad", 31.7171717171))

    # --- 8. El .geomapa ----------------------------------------------
    obj("8 · el mapa municipal pierde su cuantización reducida",
        "mapas", lambda m: m["municipios"].__setitem__("q", 4096))
    obj("8 · un municipio queda clasificado fuera de su intervalo",
        "mapas", lambda m: m["municipios"]["capas"][0]["cortes"].__setitem__(
            1, m["municipios"]["capas"][0]["cortes"][1] * 0.31))
    obj("8 · los mapas del módulo 7 que se comparan en área dejan de compartir caja",
        "mapas", lambda m: m["dep_dorling"]["caja"].__setitem__(
            0, m["dep_dorling"]["caja"][0] - 171717.0))
    obj("8 · una capa del mapa municipal pierde valores",
        "mapas", lambda m: m["municipios"]["capas"][1].__setitem__(
            "valor", m["municipios"]["capas"][1]["valor"][:1100]))
    obj("8 · el nº de sin-dato declarado deja de cuadrar con los nulos",
        "mapas", lambda m: m["municipios"]["capas"][0].__setitem__("n_sin_dato", 7))
    obj("8 · una capa superpuesta pierde el modo declarado desde R",
        "mapas", lambda m: m["dep_coropleto"]["superpuestos"][0].__setitem__(
            "modo", "inventado"))
    obj("8 · el cartograma de Olson pasa a ocupar más lienzo que el coropleto",
        "mapas", lambda m: m["dep_ncont"].__setitem__(
            "geom", m["dep_coropleto"]["geom"]))
    obj("8 · el mapa de nc pierde uno de sus esquemas",
        "mapas", lambda m: m["nc_esquemas"]["capas"][0].__setitem__(
            "vistas", list(m["nc_esquemas"]["capas"][0]["vistas"])[:4]))
    obj("8 · las vistas dejan de ser una lista y pasan a ser un objeto",
        "mapas", lambda m: m["nc_esquemas"]["capas"][0].__setitem__(
            "vistas", {v["estilo"]: v for v in m["nc_esquemas"]["capas"][0]["vistas"]}))

    # --- 9. La codificación ------------------------------------------
    txt("9 · una tilde se convierte en bytes crudos", "datos",
        "Educación profesional completa", "EducaciÃ³n profesional completa")

    # --- 10. El redondeo ---------------------------------------------
    obj("10 · un flotante se publica con más decimales de los declarados",
        "datos", lambda d: d["m8"].__setitem__("r_municipio", 0.303331313131313131))

    # --- 11. Los ejercicios ------------------------------------------
    obj("11 · un ejercicio se queda sin enunciado",
        "soluciones", lambda s: s["ejercicios"][1].__setitem__("enunciado", ""))
    obj("11 · un ejercicio se queda sin solución",
        "soluciones", lambda s: s["ejercicios"][3].__setitem__("solucion", {}))
    obj("11 · un ejercicio se queda sin lectura",
        "soluciones", lambda s: s["ejercicios"][2].__setitem__("lectura", ""))
    obj("11 · un ejercicio se queda con dos pasos",
        "soluciones", lambda s: s["ejercicios"][0].__setitem__(
            "pasos", s["ejercicios"][0]["pasos"][:2]))

    obj("11 · desaparece un ejercicio de los diez",
        "soluciones", lambda s: s.__setitem__("ejercicios", s["ejercicios"][:9]))
    obj("11 · un ejercicio se queda sin pista",
        "soluciones", lambda s: s["ejercicios"][4].__setitem__("pista", ""))
    obj("11 · un ejercicio deja de decir de qué módulo es",
        "soluciones", lambda s: s["ejercicios"][5].__setitem__("modulos", []))

    # --- 22. R5 · T5.2: cada ejercicio, una cifra o una frase que se corre ------------------------
    def _ej(k):
        return lambda d: d["ejercicios"][k - 1]

    def _fila(k, j, valor):
        obj(f"22 · E{k}: la fila {j + 1} de su tabla se corre", "soluciones",
            lambda d: _ej(k)(d)["pasos"][j].__setitem__("valor", valor))

    obj("22 · E1: el recuento del umbral 100 cambia", "soluciones",
        lambda d: _ej(1)(d)["solucion"]["umbrales"][1].__setitem__("sigue_bajo", 13))
    _fila(1, 4, 45)
    obj("22 · E2: la tasa cambia con un k más", "soluciones",
        lambda d: _ej(2)(d)["solucion"]["cambian_74"].__setitem__(2, 3))
    _fila(2, 0, 24)
    obj("22 · E3: la clase relativa cambia el recuento de la alta", "soluciones",
        lambda d: _ej(3)(d)["solucion"].__setitem__("n_alcanza_alta", 371))
    obj("22 · E3: el ejemplo deja de ser un camaleón", "soluciones",
        lambda d: _ej(3)(d)["solucion"]["ejemplo"].__setitem__("desercion", 7.1717171717))
    obj("22 · E3: cuenta las configuraciones que no entregan k", "soluciones",
        lambda d: _ej(3)(d)["solucion"].__setitem__("n_configuraciones", 28))
    obj("22 · E4: la luminosidad de un espejo se aparta", "soluciones",
        lambda d: _ej(4)(d)["solucion"]["medidas"]["PiYG"].__setitem__("espejo_15", 3.1717))
    obj("22 · E4: una clase se descuadra", "soluciones",
        lambda d: _ej(4)(d)["solucion"]["tam"].__setitem__(0, 88))
    obj("22 · E5: con k = 6 deja de cambiar uno", "soluciones",
        lambda d: _ej(5)(d)["solucion"].__setitem__("cambian_k6", 0))
    _fila(5, 1, 8)
    obj("22 · E6: el barrido de puntos se corre", "soluciones",
        lambda d: _ej(6)(d)["solucion"]["barrido"][1].__setitem__("sin_puntos", 3))
    _fila(6, 3, 11.1717171717)
    _fila(7, 4, [-0.3326732197, -0.1171717171])
    obj("22 · E7: la lectura publica otra cifra municipal", "soluciones",
        lambda d: _ej(7)(d).__setitem__("lectura", _ej(7)(d)["lectura"].replace("-0.135", "-0.171")))
    obj("22 · E8: el número de cubiertos sorteado se corre", "soluciones",
        lambda d: _ej(8)(d)["solucion"].__setitem__("al_menos_una", 771))
    obj("22 · E8: la semilla del enunciado no es la de la solución", "soluciones",
        lambda d: _ej(8)(d).__setitem__("enunciado", _ej(8)(d)["enunciado"].replace("set.seed(3126)", "set.seed(3127)")))
    _fila(8, 2, [787, 71])
    _fila(9, 6, [22, 28])
    obj("22 · E9: la correlación dentro de los municipios se corre", "soluciones",
        lambda d: _ej(9)(d)["solucion"].__setitem__("r_dentro", 0.1717171717))
    _fila(10, 2, 1071)
    obj("22 · E10: la lectura publica otra parte del área", "soluciones",
        lambda d: _ej(10)(d).__setitem__("lectura", _ej(10)(d)["lectura"].replace("5.4 %", "7.1 %")))

    def _texto(nombre, k, campo, antes, despues):
        def muta(d):
            assert antes in _ej(k)(d)[campo], (nombre, _ej(k)(d)[campo])
            _ej(k)(d)[campo] = _ej(k)(d)[campo].replace(antes, despues, 1)
        obj(f"22 · {nombre}", "soluciones", muta)

    # Verificación de T5.2: los tres defectos que pasaban, y sus parientes en enunciados, pistas y lecturas.
    _texto("E1: «18 de 20» pasa a «8 de 20»", 1, "lectura", "en 18 de 20", "en 8 de 20")
    _texto("E9: «7 de los 28» pasa a «2 de los 28»", 9, "lectura", "En 7 de los 28", "En 2 de los 28")
    obj("22 · E8: la fila (d) pasa a «declarar nada»", "soluciones",
        lambda d: _ej(8)(d)["pasos"][6].__setitem__("valor", "declarar nada"))
    _texto("E2: el enunciado dice otros tantos condados", 2, "enunciado", "los 100 condados", "los 101 condados")
    _texto("E4: el enunciado dice en letra otras tantas clases", 4, "enunciado", "cinco clases", "tres clases")
    _texto("E5: el enunciado dice en letra otras tantas clases", 5, "enunciado", "cinco clases", "cuatro clases")
    _texto("E6: la lectura redondea de otra forma el factor", 6, "lectura", "12.9 veces", "13 veces")
    _texto("E8: el rango entre semillas se estrecha", 8, "lectura", "va de 9 a 19", "va de 16 a 19")
    _texto("E9: la lectura publica otra cota de las submuestras", 9, "lectura", "va de 0.16", "va de 0.19")
    # Segunda verificación: el signo, los números en letra que faltaban, las fracciones y las etiquetas de las filas.
    _texto("E7: una cota de la lectura pierde el signo", 7, "lectura", "de -0.192", "de 0.192")
    obj("22 · E3: la cuenta de mapclassify con clases de un cuarto se corre", "soluciones",
        lambda d: _ej(3)(d)["solucion"].__setitem__("n_alta_cuarto_py", 225))
    _texto("E4: un corte del enunciado pierde el signo", 4, "enunciado", "−0.5, 0.5", "0.5, 0.5")
    _texto("E3: «un cuarto» pasa a «un tercio»", 3, "enunciado", "un cuarto", "un tercio")
    _texto("E8: «más de la mitad» pasa a «más de un tercio»", 8, "enunciado", "más de la mitad", "más de un tercio")
    _texto("E8: aparece una cifra en letra que no se vigilaba", 8, "pista", "un vector", "dieciocho vectores")

    def _etiqueta(nombre, k, j, antes, despues):
        def muta(d):
            p = _ej(k)(d)["pasos"][j]
            assert antes in p["paso"], (nombre, p["paso"])
            p["paso"] = p["paso"].replace(antes, despues, 1)
        obj(f"22 · {nombre}", "soluciones", muta)

    _etiqueta("E1: la etiqueta de una fila cambia un umbral", 1, 0, "300", "200")
    _etiqueta("E2: la etiqueta de una fila cambia el año", 2, 3, "1979", "1978")
    _etiqueta("E3: la etiqueta pone el municipio en otro departamento", 3, 5, "Antioquia", "Chocó")
    _etiqueta("E6: la etiqueta nombra otro departamento", 6, 2, "Guainía", "Vaupés")
    obj("22 · E3: la configuración nombrada no es la que más reúne", "soluciones",
        lambda d: _ej(3)(d)["solucion"]["ejemplo"].update(config_alta="quantile/k=4", tam_clase_alta=281))
    obj("22 · E3: el recuento con clases de un cuarto se corre", "soluciones",
        lambda d: _ej(3)(d)["solucion"].__setitem__("n_baja_cuarto", 281))
    obj("22 · E8: la unión con más sorteos se corre", "soluciones",
        lambda d: _ej(8)(d)["solucion"].__setitem__("al_menos_una_mas", 947))
    obj("22 · E8: los elegidos con pocos estudiantes se corren", "soluciones",
        lambda d: _ej(8)(d)["solucion"].__setitem__("pocos_directo", 5))
    obj("22 · E9: la cota alta de las submuestras se corre", "soluciones",
        lambda d: _ej(9)(d)["solucion"].__setitem__("sub_hi", 0.5171717171))
    obj("22 · M7: los departamentos sin punto sin el mínimo se corren", "datos",
        lambda d: d["m7"]["dot_density"]["minimo"].__setitem__("n_anadidos", 1))

    # --- 12. Coherencia entre módulos --------------------------------
    obj("12 · dentro + entre deja de sumar el 100 % de la varianza",
        "datos", lambda d: d["m10"].__setitem__("pct_var_dentro", 77.1717171717))
    obj("12 · la referencia del módulo 9 deja de ser la del módulo 8",
        "datos", lambda d: d["m9"].__setitem__("r_real", 0.4713131313))
    obj("12 · dos semillas del capítulo pasan a ser la misma",
        "datos", lambda d: d["meta"]["semillas"].__setitem__(
            "particiones_arbitrarias", d["meta"]["semillas"]["particiones_contiguas"]))

    # --- 13. El gerrymandering ---------------------------------------
    obj("13 · un ejemplo publica más escaños de los que su trazado da",
        "datos", lambda d: d["m9"]["gerrymandering"]["ejemplos"][0].__setitem__(
            "escanos_A", d["m9"]["gerrymandering"]["ejemplos"][0]["escanos_A"] + 1))
    obj("13 · un trazado deja un distrito con una casilla de más",
        "datos", lambda d: d["m9"]["gerrymandering"]["ejemplos"][0]["particion"].__setitem__(
            0, 1 + d["m9"]["gerrymandering"]["ejemplos"][0]["particion"][0] % 5))
    obj("13 · el porcentaje de A deja de cuadrar con su rejilla",
        "datos", lambda d: d["m9"]["gerrymandering"].__setitem__("pct_A", 57.1717171717))
    obj("13 · la distribución deja de sumar las particiones válidas",
        "datos", lambda d: d["m9"]["gerrymandering"]["distribucion"][3].__setitem__("n", 7))
    # La enumeración independiente (2026-10-01): el defecto que sustituyó al sorteo no se vería con la suma sola.
    obj("13 · un trazado pasa de un resultado a otro y la suma sigue cuadrando",
        "datos", lambda d: (d["m9"]["gerrymandering"]["distribucion"][2].__setitem__("n", 135),
                            d["m9"]["gerrymandering"]["distribucion"][3].__setitem__("n", 2943)))
    obj("13 · el porcentaje de un resultado vuelve a ser el del muestreador (1.82 %)",
        "datos", lambda d: d["m9"]["gerrymandering"]["distribucion"][2].__setitem__("pct", 1.817119865))
    obj("13 · el total de trazados deja de ser el de la enumeración",
        "datos", lambda d: (d["m9"]["gerrymandering"].__setitem__("n_trazados", 15409),
                            d["m9"]["gerrymandering"]["distribucion"][3].__setitem__("n", 2944 + 11403)))
    obj("13 · el tablero muestra una casilla de A de más en un distrito",
        "datos", lambda d: d["m9"]["gerrymandering"]["ejemplos"][0]["votos_A"].__setitem__(
            0, d["m9"]["gerrymandering"]["ejemplos"][0]["votos_A"][0] + 1))
    obj("13 · un ejemplo reparte las casillas en distritos de 5 pero dispersos (no contiguos)",
        "datos", lambda d: d["m9"]["gerrymandering"]["ejemplos"][1].__setitem__(
            "particion", [(i * 7) % 25 // 5 + 1 for i in range(25)]))

    # --- 15. El par más parecido del módulo 5 (2026-09-24) ------------
    # La medida pasó de «clases contiguas» a «el par más parecido», y el
    # recuadro afirma siete cosas de la tabla. Cada una, rota por separado.
    obj("15 · el par más parecido de una paleta cambia de distancia",
        "datos", lambda d: d["m5"]["paletas"][5]["simulaciones"][0].__setitem__(
            "dpar", 9.9171717171))
    obj("15 · el par que RdYlGn pierde deja de ser el 2-4",
        "datos", lambda d: d["m5"]["paletas"][2]["simulaciones"][0].__setitem__("par", [1, 5]))
    obj("15 · la distancia en gris de una paleta cambia",
        "datos", lambda d: d["m5"]["paletas"][4]["gris"].__setitem__("dpar", 3.1717171717))
    obj("15 · una divergente pasa a tener L* monótona",
        "datos", lambda d: d["m5"]["paletas"][4].__setitem__("luminosidad_monotona", True))
    obj("15 · en gris cae más una divergente",
        "datos", lambda d: d["m5"]["vistas"][3].update(peor="RdBu", peor_tipo="divergente"))
    obj("15 · el suelo de las secuenciales cambia de vista",
        "datos", lambda d: d["m5"]["suelo_secuenciales"].__setitem__("tipo", "tritanopia"))
    obj("15 · la peor secuencial en gris cambia",
        "datos", lambda d: d["m5"].__setitem__("gris_secuenciales_min", 6.0171717171))
    obj("15 · una cualitativa recorre tanta L* como una divergente",
        "datos", lambda d: d["m5"]["paletas"][6].__setitem__("rango_luminosidad", 57.1717171717))
    obj("15 · el recorrido de Set1 en sus órdenes se estrecha",
        "datos", lambda d: d["m5"]["orden_set1"].__setitem__("contiguas_max", 92.8717171717))
    obj("15 · el peor orden de Set1 deja de dar su par",
        "datos", lambda d: d["m5"]["orden_set1"].__setitem__("contiguas_min", 41.1717171717))

    # --- 16. La curva del módulo 8 y su forma (2026-09-24) ------------
    # Con 30 particiones el capítulo leyó en la curva una cima y un bache que
    # eran ruido. Lo que ahora dice de su forma se comprueba, y se rompe aquí.
    obj("16 · el error de la media deja de ser sd/raíz(n)",
        "datos", lambda d: d["m8"]["curva"][3].__setitem__("ee", 0.0031717171))
    obj("16 · la banda deja de ser la media ± 2 errores",
        "datos", lambda d: d["m8"]["curva"][3].__setitem__("hi", 0.5571717171))
    obj("16 · la cima publicada pasa a otra escala",
        "datos", lambda d: d["m8"]["forma"].__setitem__("cima_zonas", 50))
    obj("16 · un paso de la subida deja de medir 3 errores",
        "datos", lambda d: d["m8"]["curva"][5].update(
            media=0.5371717171, lo=0.5371717171 - 2 * d["m8"]["curva"][5]["ee"],
            hi=0.5371717171 + 2 * d["m8"]["curva"][5]["ee"]))
    obj("16 · la desviación deja de crecer al bajar de zonas",
        "datos", lambda d: d["m8"]["curva"][2].update(
            sd=0.0617171717, ee=0.0617171717 / 5000 ** 0.5))
    obj("16 · la razón de desviaciones cambia",
        "datos", lambda d: d["m8"]["forma"].__setitem__("razon_sd", 11.7171717171))
    obj("16 · la curva de 30 deja de ser la que se publicó",
        "datos", lambda d: d["m8"]["curva_30"][3].__setitem__("media", 0.5271717171))
    obj("16 · el bache de la curva de 30 pasa a medir 2 errores",
        "datos", lambda d: d["m8"]["forma_30"].__setitem__("z_bache_max", 2.1717171717))
    obj("16 · el módulo 9 se aparta de la curva del 8",
        "datos", lambda d: d["m9"]["contiguas"].__setitem__("media", 0.5171717171))

    # --- 14. Las fuentes citadas del módulo 11 ------------------------
    obj("14 · un caso histórico se queda sin fuente",
        "datos", lambda d: d["m11"]["casos_citados"][0].__setitem__("fuente", ""))

    # --- 17. k es lo que se pide, no lo que sale (2026-10-27) ---------
    # Las cuatro primeras devuelven exactamente lo que se publicaba antes: `tam` cortado a k, los
    # ceros de relleno de Head/tails y las «siete clases vacías». Tienen que caer todas.
    obj("17 · SID74 «sd» vuelve a contar solo 5 de sus 6 clases",
        "datos", lambda d: d["m3"]["esquemas"][3].__setitem__("tam", [66, 22, 7, 2, 1]))
    obj("17 · el mapa de SID74 vuelve a contar 5 de 6",
        "mapas", lambda d: d["nc_esquemas"]["capas"][0]["vistas"][3].__setitem__("tam", [66, 22, 7, 2, 1]))
    obj("17 · Head/tails vuelve a rellenar con ceros hasta k",
        "mapas", lambda d: d["municipios"]["capas"][0]["vistas"][4].__setitem__("tam", [623, 498, 0, 0, 0]))
    obj("17 · vuelven las siete clases vacías",
        "datos", lambda d: d["m1"].__setitem__("n_con_clase_vacia", 7))
    obj("17 · una configuración de la rejilla pierde su última clase",
        "datos", lambda d: d["m1"]["rejilla"][21]["tam"].pop())
    obj("17 · la rejilla cuenta un k incumplido de menos",
        "datos", lambda d: d["m1"].__setitem__("n_k_no_respetado", 11))
    obj("17 · Head/tails pasa a dar 2 o 3 clases",
        "datos", lambda d: d["m1"]["k_no_respetado"][1].__setitem__("salen", [2, 3]))
    obj("17 · la rejilla y el mapa dejan de decir lo mismo con k = 5",
        "datos", lambda d: next(r for r in d["m1"]["rejilla"]
                                if r["esquema"] == "quantile" and r["k"] == 5)["tam"].reverse())
    obj("17 · Fisher-Jenks con k = 7 cambia sus tamaños sin cambiar el total",
        "datos", lambda d: next(r for r in d["m1"]["rejilla"]
                                if r["esquema"] == "fisher" and r["k"] == 7)["tam"].reverse())
    obj("17 · la nube municipal se corre un nivel en un punto",
        "datos", lambda d: d["m10"]["nube_municipal"]["x"].__setitem__(
            0, d["m10"]["nube_municipal"]["x"][0] + 1))
    obj("17 · la nube municipal se desordena",
        "datos", lambda d: d["m10"]["nube_municipal"]["n"].reverse())
    obj("17 · la nube departamental pierde un departamento",
        "datos", lambda d: [d["m10"]["nube_departamental"][k].pop() for k in ("x", "p", "n")])

    # --- 18. Lo que se ve en cada mapa (2026-11-02) ----------------------
    # La descripción larga de cada mapa dice DÓNDE pasa algo y QUIÉN lo
    # ocupa; un dato con otro nombre o en otra zona no cambia ninguna cifra
    # de la prosa y pone la frase en falso.
    obj("18 · el puntaje medio más alto cambia de municipio",
        "datos", lambda d: d["visto"]["m2"]["tasa_altos"][0].__setitem__("municipio", "Paipa"))
    obj("18 · un puntaje bajo cambia de número de estudiantes",
        "datos", lambda d: d["visto"]["m2"]["tasa_bajos"][1].__setitem__("n", 417))
    obj("18 · la mediana de estudiantes por municipio se corre",
        "datos", lambda d: d["visto"]["m2"].__setitem__("mediana_n", 317))
    obj("18 · la clase alta del conteo gana municipios",
        "datos", lambda d: d["visto"]["m2"].__setitem__("conteo_alta_n", 231))
    obj("18 · la clase alta del conteo pierde estudiantes",
        "datos", lambda d: d["visto"]["m2"].__setitem__("conteo_alta_pct_estudiantes", 71.4172))
    obj("18 · la deserción por cuantiles pone más en el norte",
        "datos", lambda d: d["visto"]["m4"]["oscura"][1]["zonas_n"].__setitem__(1, 61))
    obj("18 · un municipio de la clase más oscura cambia de nombre",
        "datos", lambda d: d["visto"]["m4"]["oscura"][0]["municipios"].__setitem__(0, "Mitú"))
    obj("18 · el departamento que más pone en head/tails cambia",
        "datos", lambda d: d["visto"]["m4"]["oscura"][4]["deptos"].__setitem__(0, "Boyacá"))
    obj("18 · la parte de los estudiantes de Bogotá se corre",
        "datos", lambda d: d["visto"]["m7"]["est_pct"].__setitem__(2, 12.4172))
    obj("18 · el contiguo deja al Amazonas más grande de lo que es",
        "datos", lambda d: d["visto"]["m7"]["area_pct_cont"].__setitem__(28, 0.6417))
    obj("18 · el Olson deja de ser exacto en Bogotá",
        "datos", lambda d: d["visto"]["m7"]["area_pct_ncont"].__setitem__(2, 14.0172))
    obj("18 · el área de la clase más clara del coropleto se corre",
        "datos", lambda d: d["visto"]["m7"].__setitem__("clase_baja_area_pct", 30.4172))
    obj("18 · los puntos del dot density cambian de zona",
        "datos", lambda d: d["visto"]["m7"]["puntos_zonas_n"].__setitem__(0, 331))
    obj("18 · el hexágono más oscuro cambia de valor",
        "datos", lambda d: d["visto"]["m7"].__setitem__("hex_max", 140417.0))
    obj("18 · el hexágono más oscuro lo aporta quien no puede",
        "datos", lambda d: d["visto"]["m7"].__setitem__("hex_max_aporta", "Cundinamarca"))
    obj("18 · un municipio sin estudiantes cambia de zona",
        "datos", lambda d: d["visto"]["m11"]["sin_estudiantes"][0].__setitem__("zona", "norte"))
    obj("18 · se pierde un municipio sin estudiantes",
        "datos", lambda d: d["visto"]["m11"]["sin_estudiantes"].pop())

    # --- 19. Ronda 1 de la mejora (2026-12-14) ------------------------
    # Los tres primeros devuelven lo que el capítulo publicaba con Head/tails dentro de la cuenta.
    m4 = lambda d: d["m4"]
    obj("19 · los estables vuelven a ser los de cinco esquemas (224)",
        "datos", lambda d: m4(d).update(n_estables=224, pct_estables=100 * 224 / 1121))
    obj("19 · la clase alta vuelve a llevar el cero de Head/tails",
        "datos", lambda d: m4(d).__setitem__("n_en_clase_alta", [2, 225, 48, 1, 0]))
    obj("19 · Head/tails vuelve a la matriz de parejas",
        "datos", lambda d: m4(d)["pares"][0].__setitem__("b", "headtails"))
    obj("19 · los estables dejan de ser casi todos de la clase 1",
        "datos", lambda d: m4(d).__setitem__("estables_por_clase", [200, 0, 0, 0, 25]))
    obj("19 · el municipio volátil cambia una de sus clases",
        "datos", lambda d: m4(d)["municipio_volatil"].__setitem__("clases", [3, 5, 4, 3]))
    obj("19 · los que reciben cuatro clases distintas cambian",
        "datos", lambda d: m4(d).__setitem__("n_con_clases_distintas_max", 47))
    obj("19 · redondear a un decimal deja de mover clases",
        "datos", lambda d: next(x for x in m4(d)["redondeo"] if x["decimales"] == 1)["cambian"][0].__setitem__("n", 0))
    obj("19 · las particiones distintas de un esquema cambian",
        "datos", lambda d: d["m1"]["distintos_por_esquema"][3].__setitem__("n_distintos", 4))
    # Módulo 2
    tam = lambda d: d["m2"]["tamano"]
    obj("19 · los veinte puntajes más altos vuelven a ser de municipios diminutos",
        "datos", lambda d: tam(d)["altos"].__setitem__("n_mediana", 41))
    obj("19 · los pequeños entre los veinte más bajos cambian",
        "datos", lambda d: tam(d)["bajos"].__setitem__("n_pocos", 15))
    obj("19 · el error de muestreo del quinto más pequeño se infla",
        "datos", lambda d: tam(d)["quintiles"][0].__setitem__("ee", 16.5171717171))
    obj("19 · la rho entre tamaño y puntaje pasa a ser significativa",
        "datos", lambda d: d["m2"].__setitem__("rho_p", 0.0017171717))
    # Módulo 3: lo que hace cada paquete
    obj("19 · Head/tails de mapclassify pasa a dar las dos clases de classInt",
        "datos", lambda d: d["m3"]["programas"]["headtails"].__setitem__("mapclassify_desercion", [623, 498]))
    obj("19 · StdMean de mapclassify cambia sus tamaños",
        "datos", lambda d: d["m3"]["programas"]["desv"]["mapclassify_desercion"].reverse())
    obj("19 · ggplot2 pasa a cerrar por la izquierda",
        "datos", lambda d: d["m3"]["programas"]["cierre"].__setitem__("ggplot2", "[a, b)"))
    # R4 · fase 3: el umbral y los pasos de Head/tails, y que Fisher-Jenks es la partición óptima.
    obj("19 · el umbral de Head/tails en classInt pasa a ser otro",
        "datos", lambda d: d["m3"]["programas"]["headtails"].__setitem__("umbral_pct", 50.0))
    obj("19 · un paso de Head/tails sobre SID74 cuenta otra cabeza",
        "datos", lambda d: d["m3"]["programas"]["headtails"]["pasos_sid"][1].__setitem__("cabeza", 13))
    obj("19 · Head/tails sobre SID74 ya no tiene su último paso",
        "datos", lambda d: d["m3"]["programas"]["headtails"]["pasos_sid"].pop())
    obj("19 · un paso de Head/tails sobre SID74 corta en otra media",
        "datos", lambda d: d["m3"]["programas"]["headtails"]["pasos_sid"][2].__setitem__("corte", 23.5))
    obj("19 · Fisher-Jenks sobre SID74 pasa a ser una partición que no es la óptima",
        "datos", lambda d: next(e for e in d["m3"]["esquemas"] if e["esquema"] == "fisher").__setitem__(
            "tam", [60, 25, 10, 4, 1]))
    # Módulo 5 y 6
    obj("19 · bajo daltonismo no queda ninguna no secuencial por encima",
        "datos", lambda d: d["m5"]["vistas"][0].__setitem__("otras_por_encima", []))
    obj("19 · GeoPandas pasa a tener un esquema por defecto",
        "datos", lambda d: d["m6"]["defecto"]["geopandas"].__setitem__("scheme", "quantiles"))
    obj("19 · tmap entrega las cinco clases que pide",
        "datos", lambda d: d["m6"]["defecto"]["tmap"].update(n_clases_desercion=5))
    obj("19 · el código de tmap 3 deja de correr",
        "datos", lambda d: d["m6"]["codigo_tmap3"].__setitem__("corre", False))
    # Módulo 7
    pp = lambda d: d["m7"]["prepare_contiguo"]
    obj("19 · prepare = none también se estanca",
        "datos", lambda d: pp(d)["none"][-1].__setitem__("corr", 0.8417171717))
    obj("19 · prepare = adjust deja de estancarse",
        "datos", lambda d: pp(d)["adjust"][-1].__setitem__("corr", 0.9917171717))
    obj("19 · los 120 km vuelven a ser el lado del hexágono",
        "datos", lambda d: d["m7"]["hexbin"].__setitem__("lado_km", 120.0))
    obj("19 · el área del hexágono cambia",
        "datos", lambda d: d["m7"]["hexbin"].__setitem__("area_km2", 37412.2974))
    # Módulo 8: el mecanismo
    me = lambda d: d["m8"]["mecanismo"]
    obj("19 · la parte de la covarianza entre municipios cambia",
        "datos", lambda d: me(d)["municipios"].__setitem__("cov", 11.4171717171))
    obj("19 · agrupar al azar pasa a subir la correlación",
        "datos", lambda d: me(d)["azar"].__setitem__("r_media", 0.6217171717))
    obj("19 · la escalera pesada de los municipios cambia",
        "datos", lambda d: d["m8"]["ponderada"].__setitem__("r_municipio", 0.3071717171))
    # Módulo 9
    pz = lambda d: d["m9"]["partes_entre_zonas"]
    obj("19 · la brecha sin ponderador se cierra",
        "datos", lambda d: d["m9"]["sin_ponderar"].__setitem__("brecha_sin_ponderar", 0.0171717171))
    obj("19 · la covarianza entre zonas contiguas pasa a ser como en las arbitrarias",
        "datos", lambda d: pz(d)["contiguas"]["por_municipios"].__setitem__("cov", 16.4171717171))
    obj("19 · las arbitrarias concentran el puntaje entre zonas",
        "datos", lambda d: pz(d)["arbitrarias"]["por_municipios"].__setitem__("puntaje", 9.1717171717))
    # Verificación de la R1 (2026-12-15): la cuenta por estudiantes, las medias de r y los errores por grupo
    obj("20 · por estudiantes, la covarianza entre contiguas vuelve a ser casi nada",
        "datos", lambda d: pz(d)["contiguas"]["por_estudiantes"].__setitem__("cov", -3.6171717171))
    obj("20 · por estudiantes, las contiguas igualan a las arbitrarias en c/√(ab)",
        "datos", lambda d: pz(d)["contiguas"]["por_estudiantes"].__setitem__("factor", pz(d)["arbitrarias"]["por_estudiantes"]["factor"]))
    obj("20 · c/√(ab) es menor que 1 en todas las contiguas",
        "datos", lambda d: pz(d)["contiguas"]["por_estudiantes"].__setitem__("pct_factor_menor_1", 100.0))
    obj("20 · la r de la identidad de los departamentos pasa a ser la de cada zona una vez",
        "datos", lambda d: pz(d)["real"]["por_municipios"].__setitem__("r_identidad", d["m9"]["sin_ponderar"]["real"]))
    obj("20 · con pesos la media al azar deja de depender del número de zonas",
        "datos", lambda d: d["m9"]["arbitrarias_por_zonas"][-1].__setitem__("media", 0.8171717171))

    def corre_arb(d, dif):
        """Mueve a la vez la media y la brecha: la coherencia interna no lo ve; el muestreador del auditor, sí."""
        d["m9"]["arbitrarias"]["media"] += dif
        d["m9"]["sin_ponderar"]["brecha_ponderada"] += dif
    obj("20 · la media de las arbitrarias se corre con su brecha, sin romper la coherencia",
        "datos", lambda d: corre_arb(d, 0.06))

    def corre_sin(d, dif):
        sp_ = d["m9"]["sin_ponderar"]
        sp_["contiguas_media"] += dif
        sp_["arbitrarias_media"] += dif
        sp_["real_desviaciones"] = (sp_["real"] - sp_["contiguas_media"]) / sp_["contiguas_sd"]
    obj("20 · las dos medias de r sin pesos se corren juntas, sin romper la brecha",
        "datos", lambda d: corre_sin(d, -0.07))
    obj("20 · el error del quinto pequeño vuelve a salir de una sola desviación para todo el país",
        "datos", lambda d: d["m2"]["tamano"]["quintiles"][0].update(
            sd_dentro=47.8, ee=6.55, pct_muestreo=100 * 6.55 ** 2 / d["m2"]["tamano"]["quintiles"][0]["sd"] ** 2))
    obj("20 · el error de muestreo de los veinte más bajos crece",
        "datos", lambda d: d["m2"]["tamano"]["bajos_ruido"].__setitem__("ee_max", 16.4171717171))
    obj("20 · los veinte más bajos cambian de departamento",
        "datos", lambda d: d["m2"]["tamano"]["bajos_ruido"].__setitem__("n_depto", 5))
    obj("21 · el cuantil alto del recorte deja de ser el simétrico del bajo",
        "datos", lambda d: d["m7"]["prepare_contiguo"].__setitem__("umbral_alto_pct", 90))
    obj("21 · con 33 grupos al azar la correlación pasa a subir",
        "datos", lambda d: me(d)["azar_pocos"].__setitem__("r_sin_media", 0.5217171717))
    obj("21 · las contiguas se corren tres centésimas con pesos",
        "datos", lambda d: d["m9"]["contiguas"].__setitem__("media", d["m9"]["contiguas"]["media"] + 0.03))
    obj("19 · la r de las piezas cambia",
        "datos", lambda d: d["m9"]["piezas"].__setitem__("r_ponderada", 0.3717171717))
    obj("19 · el intervalo de muestreo de una r con 33 unidades se estrecha",
        "datos", lambda d: d["m9"]["muestreo"].__setitem__("lo90", 0.4917171717))
    obj("19 · el ancho del 90 % central deja de salir de sus cuantiles",
        "datos", lambda d: d["m9"].__setitem__("ancho90_contiguas", 0.6771717171))
    # Módulo 11 y ejercicios
    obj("19 · los municipios que el umbral deja fuera vuelven a ser un puñado",
        "datos", lambda d: d["m11"]["estrato"]["barrido"][-1].__setitem__("n_fuera", 12))
    obj("19 · un caso citado vuelve a traer una lección sin fuente leída",
        "datos", lambda d: d["m11"]["casos_citados"][0].__setitem__("leccion", "una lección"))

    # --- 20. R2 (2026-12-17) · las figuras nuevas: cada control, un defecto --------------------------
    # El embudo del módulo 2
    obj("20 · el embudo cuenta de más a los de arriba de la banda",
        "datos", lambda d: d["m2"]["embudo"]["fuera_n"].__setitem__("arriba", 271))
    obj("20 · el centro del embudo ya no es la media de los estudiantes",
        "datos", lambda d: d["m2"]["embudo"].__setitem__("centro", 253.1717))
    obj("20 · un municipio del embudo cambia de tamaño",
        "datos", lambda d: d["m2"]["embudo"]["n"].__setitem__(7, d["m2"]["embudo"]["n"][7] + 1717))
    obj("20 · la banda de un quinto del embudo deja de ser la media ± 2 errores",
        "datos", lambda d: d["m2"]["embudo"]["banda"][0]["lo"].__setitem__(3, d["m2"]["embudo"]["banda"][0]["lo"][3] - 1.5))
    obj("20 · el embudo pierde uno de sus extremos nombrados",
        "datos", lambda d: d["m2"]["embudo"]["extremos"].pop())
    obj("20 · el porcentaje fuera de la banda se aparta del recuento",
        "datos", lambda d: d["m2"]["embudo"].__setitem__("fuera_pct", 41.7))
    # Módulo 3: R y Python, y la tasa
    obj("21 · SID74: los condados que cambian entre R y Python dejan de ser 39",
        "datos", lambda d: d["m3"]["python"].__setitem__("n_cambian", 38))
    obj("21 · SID74: el tamaño de una clase de Python deja de ser el que mapclassify da",
        "datos", lambda d: d["m3"]["python"]["tam"].__setitem__(0, 25))
    obj("21 · SID74: un corte empatado cambia de clase",
        "datos", lambda d: d["m3"]["python"]["cambian_por_corte"][0].__setitem__("a_clase_python", 3))
    obj("21 · la tasa declara empates en los cortes",
        "datos", lambda d: d["m3"]["tasa"].__setitem__("n_empatados", 3))
    obj("21 · la tasa deja de repartir 20 condados por clase",
        "datos", lambda d: d["m3"]["tasa"]["tam"].__setitem__(0, 21))
    obj("21 · el condado con más muertes súbitas ya no es el de más nacimientos",
        "datos", lambda d: d["m3"]["condado_mayor"].__setitem__("nacimientos", 20000))
    obj("21 · la rho entre muertes y nacimientos cambia",
        "datos", lambda d: d["m3"]["condado_mayor"].__setitem__("rho_sid_nacimientos", 0.4171717))
    obj("21 · el mapa de nc: una clase de la partición de Python cambia",
        "mapas", lambda m: m["nc_esquemas"]["capas"][0]["vistas"][-1]["clase"].__setitem__(
            0, (m["nc_esquemas"]["capas"][0]["vistas"][-1]["clase"][0] % 5) + 1))
    obj("21 · el mapa de nc: un rótulo de clase del conteo deja de ser su intervalo entero",
        "mapas", lambda m: m["nc_esquemas"]["capas"][0]["vistas"][1]["rotulos"].__setitem__(1, "2 – 3"))
    obj("21 · el mapa de nc: la capa «quiénes cambian» se aparta del recuento",
        "mapas", lambda m: m["nc_esquemas"]["capas"][2].__setitem__("tam", [60, 40]))
    obj("21 · la tasa del mapa de nc deja de ser la del CSV",
        "mapas", lambda m: m["nc_esquemas"]["capas"][1]["valor"].__setitem__(0, 9.1717))
    obj("21 · la deserción: los municipios que cambian entre tmap y GeoPandas dejan de ser 11",
        "datos", lambda d: d["m6"]["desercion_py"].__setitem__("n_cambian", 12))
    obj("21 · la deserción: una clase de tmap cambia de tamaño",
        "datos", lambda d: d["m6"]["desercion_py"]["tam_tmap"].__setitem__(0, 225))
    # Módulo 5: el gris
    obj("22 · el gris de una paleta ya no es la luminosidad de su color",
        "datos", lambda d: d["m5"]["paletas"][0]["gris"]["colores"].__setitem__(0, "#171717"))
    obj("22 · un «gris» publicado trae croma",
        "datos", lambda d: d["m5"]["paletas"][1]["gris"]["colores"].__setitem__(0, "#a01717"))
    # Módulo 7: el Olson a factor común, los nombres, las leyendas de tamaño
    obj("23 · el factor común del Olson cambia",
        "datos", lambda d: d["m7"]["olson"].__setitem__("factor", 1.5))
    obj("23 · el área que ocupa el Olson deja de ser la de su geometría",
        "datos", lambda d: d["m7"]["olson"].__setitem__("area_pct_pais", 5.1717))
    obj("23 · el Olson vuelve a la caja común (el dibujo ocupa una parte menor del encuadre que dice el dato)",
        "mapas", lambda m: m["dep_ncont"].__setitem__("caja", list(m["dep_coropleto"]["caja"])))
    obj("23 · un nombre del Olson deja de ser el de uno de los seis mayores",
        "mapas", lambda m: m["dep_ncont"]["superpuestos"][0]["textos"].__setitem__(0, "Chocó"))
    obj("23 · un nombre del Dorling cae lejos de su departamento",
        "mapas", lambda m: m["dep_dorling"]["superpuestos"][0]["pts"].__setitem__(0, 17))
    obj("23 · los círculos de referencia de los símbolos dejan de ser los de R",
        "mapas", lambda m: m["dep_coropleto"]["superpuestos"][0].__setitem__("referencias", [5, 6, 7]))
    obj("23 · «1 punto = N estudiantes» deja de ser el N con que R sembró los puntos",
        "mapas", lambda m: m["dep_coropleto"]["superpuestos"][1].__setitem__("por_punto", 7171))
    # Módulos 8 y 9: las bandas, las particiones dibujadas, el histograma común
    obj("24 · la banda ancha de una escala deja de ser la media ± 2 desviaciones",
        "datos", lambda d: d["m8"]["curva"][2].__setitem__("lo_sd", d["m8"]["curva"][2]["lo_sd"] + 0.3))
    obj("24 · el factor del azar deja de ser r_entre sobre r_individuo",
        "datos", lambda d: d["m8"]["mecanismo"]["azar"].__setitem__("factor", 1.2))
    obj("24 · la correlación de una partición dibujada del módulo 8 se aparta de sus colores",
        "datos", lambda d: d["m8"]["mapa_zonas"][0].__setitem__("r", 0.5385))
    obj("24 · dos zonas dibujadas del módulo 8 se funden en un color",
        "mapas", lambda m: [capa(m, "zonas8_33").__setitem__(
            "valor", [(1 if v == 2 else v) for v in capa(m, "zonas8_33")["valor"]])])
    obj("24 · una partición del módulo 9 pierde su municipio sin zona",
        "mapas", lambda m: capa(m, "zonas9_real").__setitem__("n_sin_dato", 3))
    obj("24 · el histograma común del módulo 9 deja de sumar las particiones",
        "datos", lambda d: d["m9"]["hist_comun"]["contiguas"].__setitem__(20, d["m9"]["hist_comun"]["contiguas"][20] + 5))
    obj("24 · el histograma común cambia el ancho de sus clases",
        "datos", lambda d: d["m9"]["hist_comun"].__setitem__("ancho", 0.1))
    obj("24 · la correlación de la partición real dibujada deja de ser la de los departamentos",
        "datos", lambda d: d["m9"]["mapa_zonas"][0].__setitem__("r", 0.6171717))
    # Módulo 11 y el conteo
    obj("25 · el conteo vuelve a dejar a un municipio sin estudiantes como «sin dato»",
        "mapas", lambda m: capa(m, "conteo")["valor"].__setitem__(capa(m, "presencia")["valor"].index(1), None))
    obj("25 · la presencia deja de contar a los municipios sin estudiantes",
        "mapas", lambda m: capa(m, "presencia").__setitem__("tam", [10, 1112]))
    obj("25 · la presencia pierde el color de uno de sus niveles",
        "mapas", lambda m: capa(m, "presencia")["colores"].pop())
    obj("25 · los mapas pasan de su presupuesto declarado",
        "mapas", lambda m: m["municipios"].__setitem__("relleno", "x" * 90000))

    # --- 26. La verificación independiente de la R2 (2026-12-17): un defecto por cada hueco que ella encontró -------
    # (V-16 a) el botón puesto es la vista dibujada: no es del JSON sino del ensamblado, y lo cubren la PROHIBIDA
    # `controlesMapa3(..., <número>)` y su frase falsa en `prueba_texto.py`, y `prueba_ensambla_cap3.py`.
    # (V-16 b) qué pares se solapan en el Olson
    obj("26 · el Olson declara que se solapa otro par de departamentos que el publicado",
        "datos", lambda d: d["m7"]["olson"].__setitem__("par_solapado", ["Bogotá, D.C.", "Boyacá"]))
    obj("26 · el Olson deja de declarar el par que se solapa",
        "datos", lambda d: d["m7"]["olson"].__setitem__("par_solapado", ["Bogotá, D.C."]))
    # (V-16 c) los colores de cada zonificación y su zona
    obj("26 · una zona de 5 deja de ser una sola mancha de color: dos municipios de otra zona se pintan con el color de la primera",
        "mapas", lambda m: [capa(m, "zonas8_5")["valor"].__setitem__(i, 1) for i, z in enumerate(capa(m, "zonas8_5")["zona"])
                            if z == 2][:40])
    obj("26 · cada zona de 200 deja de llevar un solo color",
        "mapas", lambda m: capa(m, "zonas8_200")["valor"].__setitem__(
            capa(m, "zonas8_200")["zona"].index(7), (capa(m, "zonas8_200")["valor"][capa(m, "zonas8_200")["zona"].index(7)] % 7) + 1))
    obj("26 · la partición de 5 zonas usa un color por zona (la leyenda dice que el color se repite)",
        "mapas", lambda m: capa(m, "zonas8_5").__setitem__(
            "valor", [z if z is not None else None for z in capa(m, "zonas8_5")["zona"]]))
    def cambia_zona(m):
        zz = capa(m, "zonas9_arbitraria")["zona"]
        i = next(k for k, v in enumerate(zz) if v is not None)
        zz[i] = (zz[i] % 33) + 1

    def intercambia_zonas(m):
        zz = capa(m, "zonas9_arbitraria")["zona"]
        i = next(k for k, v in enumerate(zz) if v is not None)
        j = next(k for k, v in enumerate(zz) if v is not None and v != zz[i] and k > i + 50)
        zz[i], zz[j] = zz[j], zz[i]
        vv = capa(m, "zonas9_arbitraria")["valor"]
        vv[i], vv[j] = vv[j], vv[i]     # con su color: cada zona sigue llevando uno solo, y solo la r puede delatarlo

    obj("26 · la zona de un municipio de la arbitraria cambia (antes ni se miraba)", "mapas", cambia_zona)
    obj("26 · dos municipios de la arbitraria intercambian zona (los tamaños siguen cuadrando, la r no)", "mapas", intercambia_zonas)
    obj("26 · el tamaño de una zona deja de ser los municipios que tiene",
        "mapas", lambda m: capa(m, "zonas9_min")["tam_zona"].__setitem__(0, capa(m, "zonas9_min")["tam_zona"][0] + 1))
    obj("26 · una zona de los departamentos reales se llama como otro",
        "mapas", lambda m: capa(m, "zonas9_real")["zona_nombres"].__setitem__(0, "Chocó"))
    obj("26 · la arbitraria deja de repartirse en siete colores",
        "mapas", lambda m: capa(m, "zonas9_arbitraria").__setitem__(
            "valor", [(1 if (v is not None and v > 5) else v) for v in capa(m, "zonas9_arbitraria")["valor"]]))
    # (V-16 d) los colores que una descripción nombra
    obj("26 · la presencia vuelve a pintar a los municipios sin estudiantes de café, y la descripción dice naranja",
        "mapas", lambda m: capa(m, "presencia")["colores"].__setitem__(0, "#8a5a2b"))
    obj("26 · la capa «quiénes cambian» de la deserción cambia el color de los que cambian",
        "mapas", lambda m: capa(m, "des_cambian")["colores"].__setitem__(1, "#1a7358"))
    # V-13 y V-18: la tercera vista y los empates
    obj("26 · un municipio que cambia entre tmap y GeoPandas deja de estar en la capa «quiénes cambian»",
        "mapas", lambda m: capa(m, "des_cambian")["valor"].__setitem__(capa(m, "des_cambian")["valor"].index(2), 1))
    obj("26 · la lista de los once cambia el valor de uno",
        "datos", lambda d: d["m6"]["desercion_py"]["cambian"][0].__setitem__("valor", 7.17))
    obj("26 · la lista de los once pierde a uno",
        "datos", lambda d: d["m6"]["desercion_py"]["cambian"].pop())
    obj("26 · uno de los once se queda en la misma clase con los dos cierres",
        "datos", lambda d: d["m6"]["desercion_py"]["cambian"][0].__setitem__("clase_python", 2))
    obj("26 · los datos pegados a un corte, pero que no cambian, dejan de ser 2",
        "datos", lambda d: d["m6"]["desercion_py"]["empates"].__setitem__("n_por_ruido", 3))
    obj("26 · el corte de classInt deja de traer el ruido que se explica",
        "datos", lambda d: d["m6"]["desercion_py"]["empates"]["cortes"][2].__setitem__("corte_completo", "3.7"))
    # Las cuatro cifras que la prosa restaba o sumaba por su cuenta y ahora publica R.
    obj("26 · embudo: el total de los de fuera no es la suma de los dos lados",
        "datos", lambda d: d["m2"]["embudo"].__setitem__("fuera_total", 874))
    obj("26 · SID74: los condados que no cambian de clase, uno de más",
        "datos", lambda d: d["m3"]["python"].__setitem__("n_iguales", 62))
    obj("26 · deserción: los municipios que no cambian de clase, uno de menos",
        "datos", lambda d: d["m6"]["desercion_py"].__setitem__("n_iguales", 1109))
    obj("26 · tasa de Carolina del Norte: los condados sin nombrar de la clase más alta",
        "datos", lambda d: d["m3"]["tasa"]["oscura"][1].__setitem__("n_sin_nombrar", 16))
    # V-01, V-02, V-10, V-15, V-20, V-22, V-30
    obj("26 · la desviación de un quinto del embudo se dispara (los puntos SÍ formarían un embudo)",
        "datos", lambda d: d["m2"]["tamano"]["quintiles"][0].__setitem__("sd", 30.0))
    obj("26 · un nombre del embudo pierde su tilde",
        "datos", lambda d: [x.__setitem__("municipio", "Bojaya") for x in d["m2"]["embudo"]["extremos"] if x["municipio"] == "Bojayá"])
    obj("26 · la parte de particiones dentro de la banda ancha se publica como 100 %",
        "datos", lambda d: d["m8"]["curva"][3].__setitem__("pct_en_banda", 100.0))
    obj("26 · la parte dentro de la banda ancha se aparta del sorteo propio",
        "datos", lambda d: d["m8"]["curva"][3].__setitem__("pct_en_banda", 99.5))
    obj("26 · el rótulo de una clase de un mapa departamental repite el extremo en dos clases",
        "mapas", lambda m: m["dep_coropleto"]["rotulos"].__setitem__(1, "7\u202f078 – 19\u202f483"))
    obj("26 · el rótulo de la primera clase del hexbin deja fuera a su hexágono más bajo",
        "mapas", lambda m: m["dep_hexbin"]["rotulos"].__setitem__(0, "[0.5, 124.4)"))
    obj("26 · el hexbin deja de decir qué lado cierra cada clase",
        "mapas", lambda m: m["dep_hexbin"]["rotulos"].__setitem__(1, "124.4 – 529.4"))
    obj("26 · la base de la identidad del módulo 9 deja de ser los municipios con estudiantes y mapa",
        "datos", lambda d: d["m9"]["piezas"].__setitem__("n_municipios", 1114))
    obj("26 · el año de Saber 11 deja de ser el del periodo del archivo",
        "datos", lambda d: d["fuente"].__setitem__("anio", 2023))

    # --- 27. R3 (2026-12-17) · las poblaciones, el tipo de unidad, el extracto y la procedencia -------------------
    # Cada cifra que el módulo 2 concilia, que el módulo 11 reparte por tipo y que el módulo 12 cita de dónde sale.
    # Los valores inyectados no están en el archivo: ninguna cifra falsa coincide con una verdadera.
    for k_, v_ in (("cohorte", 1065437), ("con_municipio", 1065431), ("con_puntaje_en_mapa", 1065141),
                   ("sin_poligono", 293), ("con_educacion_madre", 975953), ("con_educacion_madre_sin_poligono", 265),
                   ("con_educacion_madre_en_mapa", 975691), ("con_estrato", 954085)):
        obj(f"27 · la población «{k_}» del módulo 2 deja de ser la del crudo",
            "datos", lambda d, k_=k_, v_=v_: d["fuente"]["poblaciones"][k_].__setitem__("n", v_))
    obj("27 · el nº de municipios de la fila 3 cambia",
        "datos", lambda d: d["fuente"]["poblaciones"]["con_puntaje_en_mapa"].__setitem__("n_municipios", 1112))
    obj("27 · el nº de municipios de la fila 5 cambia",
        "datos", lambda d: d["fuente"]["poblaciones"]["con_educacion_madre"].__setitem__("n_municipios", 1115))
    obj("27 · el código sin polígono deja de ser el 27086",
        "datos", lambda d: d["fuente"]["poblaciones"]["sin_poligono"].__setitem__("codigo", "27087"))
    obj("27 · los registros sin código de municipio cambian",
        "datos", lambda d: d["fuente"]["poblaciones"]["con_municipio"].__setitem__("sin_municipio", 3))
    obj("27 · el puntaje global máximo deja de ser el del archivo",
        "datos", lambda d: d["fuente"]["puntaje_global"].__setitem__("max", 478))
    obj("27 · la desviación del puntaje global cambia",
        "datos", lambda d: d["fuente"]["puntaje_global"].__setitem__("sd", 52.1717171717))
    obj("27 · los estudiantes de una categoría de educación de la madre cambian",
        "datos", lambda d: d["m8"]["codificacion_edu"][3].__setitem__("n", 139735))
    obj("27 · dos categorías de la tabla de códigos cambian de orden",
        "datos", lambda d: d["m8"].__setitem__("codificacion_edu",
            d["m8"]["codificacion_edu"][:2][::-1] + d["m8"]["codificacion_edu"][2:]))
    obj("27 · los estudiantes de un nivel de estrato cambian",
        "datos", lambda d: d["m11"]["estrato"]["niveles"][2].__setitem__("n", 220519))
    obj("27 · la r del estrato entre estudiantes cambia",
        "datos", lambda d: d["m11"]["estrato"].__setitem__("r_individuo", 0.2717171717))
    obj("27 · la r del estrato con los municipios pesados cambia",
        "datos", lambda d: d["m11"]["estrato"].__setitem__("r_ponderada", 0.3131313131))
    obj("27 · las unidades de un tipo del módulo 11 cambian",
        "datos", lambda d: d["m11"]["por_tipo"][2].__setitem__("unidades", 19))
    obj("27 · las unidades con estudiantes de un tipo cambian",
        "datos", lambda d: d["m11"]["por_tipo"][2].__setitem__("con_estudiantes", 12))
    obj("27 · los estudiantes de un tipo cambian",
        "datos", lambda d: d["m11"]["por_tipo"][1].__setitem__("n", 915))
    obj("27 · el puntaje medio de un tipo cambia",
        "datos", lambda d: d["m11"]["por_tipo"][3].__setitem__("media", 189.25))
    obj("27 · el MEN pasa a publicarse con otra licencia",
        "datos", lambda d: d["fuente"]["procedencia"]["men"].__setitem__("licencia", "CC BY 4.0"))
    obj("27 · el recurso del MEN deja de ser el de procedencia.json",
        "datos", lambda d: d["fuente"]["procedencia"]["men"].__setitem__("recurso", "xxxx-1234"))
    obj("27 · el periodo de Saber 11 de la procedencia deja de ser el del archivo",
        "datos", lambda d: d["fuente"]["procedencia"]["saber11"].__setitem__("periodo", "20214"))
    obj("27 · el n de Saber 11 de la procedencia deja de ser el del crudo",
        "datos", lambda d: d["fuente"]["procedencia"]["saber11"].__setitem__("n", 1065435))
    obj("27 · los límites de geoBoundaries pasan a otra licencia",
        "datos", lambda d: d["fuente"]["procedencia"]["adm2"].__setitem__("licencia", "CC BY-SA 4.0"))
    obj("27 · el sistema de referencia con que se miden las áreas deja de ser el 9377",
        "datos", lambda d: d["m7"].__setitem__("crs_epsg", 4326))
    obj("27 · un archivo del extracto pesa otra cosa que la que el capítulo dice",
        "datos", lambda d: d["extracto"]["conteo_puntaje"].__setitem__("bytes", 28966))
    obj("27 · el extracto dice otro nº de filas para la tabla de educación de la madre",
        "datos", lambda d: d["extracto"]["edu_madre"].__setitem__("filas", 1113))
    obj("27 · el tamaño de otro archivo reutilizado cambia",
        "datos", lambda d: d["extracto"]["municipios_poligonos"].__setitem__("bytes", 4345857))
    obj("27 · la submuestra dice tocar otro nº de municipios",
        "datos", lambda d: d["extracto"]["submuestra"]["medida"].__setitem__("municipios", 674))
    obj("27 · la submuestra dice otras combinaciones distintas",
        "datos", lambda d: d["extracto"]["submuestra"]["medida"].__setitem__("combinaciones_distintas", 3645))
    obj("27 · la submuestra dice otros municipios con una sola fila",
        "datos", lambda d: d["extracto"]["submuestra"]["medida"].__setitem__("municipios_con_1_fila", 256))
    obj("27 · los vértices del extracto cambian",
        "datos", lambda d: d["extracto"]["cifras"]["extracto"].__setitem__("n_vertices", 207521))
    obj("27 · los vértices completos cambian",
        "datos", lambda d: d["extracto"]["cifras"]["completo"].__setitem__("n_vertices", 5031859))
    obj("27 · la parte de Bogotá sobre el extracto cambia",
        "datos", lambda d: d["extracto"]["cifras"]["extracto"].__setitem__("bogota_area_pct", 0.1523636866))
    obj("27 · la parte de Bogotá sobre los polígonos completos cambia",
        "datos", lambda d: d["extracto"]["cifras"]["completo"].__setitem__("bogota_area_pct", 0.1533386167))
    obj("27 · el cartograma contiguo del extracto da lo mismo que el completo: el extracto no movería nada",
        "datos", lambda d: d["extracto"]["cifras"]["extracto"].__setitem__("r_contiguo_60", 0.816941034))
    obj("27 · el cartograma contiguo del extracto se aparta una décima del completo",
        "datos", lambda d: d["extracto"]["cifras"]["extracto"].__setitem__("r_contiguo_60", 0.917029))
    obj("27 · el cartograma de Olson deja de ser exacto sobre el extracto",
        "datos", lambda d: d["extracto"]["cifras"]["extracto"].__setitem__("r_olson", 0.9999))

    # --- 29. R3 · la verificación (V-02, V-03, V-14, V-15, 2026-12-17) -------------------------------------------------
    # Las pérdidas por categoría de las filas 5 y 8, el cero inicial del DIVIPOLA, el p del estrato y la fila 1b de
    # FUENTES.md. Ningún valor inyectado está en el archivo.
    for k_, c_, v_ in (("con_educacion_madre", "sin_dato", 62013), ("con_educacion_madre", "no_sabe", 25271),
                       ("con_educacion_madre", "no_aplica", 2197), ("con_educacion_madre", "n", 89481),
                       ("con_educacion_madre", "pct", 8.5123456789), ("con_estrato", "sin_dato", 71809),
                       ("con_estrato", "sin_estrato", 39541), ("con_estrato", "n", 111347),
                       ("con_estrato", "pct", 10.5123456789)):
        obj(f"29 · lo que deja fuera la fila «{k_}»: {c_} deja de ser el del crudo",
            "datos", lambda d, k_=k_, c_=c_, v_=v_: d["fuente"]["poblaciones"][k_]["pierde"].__setitem__(c_, v_))
    obj("29 · el p de la r del estrato sin filtrar cambia",
        "datos", lambda d: d["m11"]["estrato"]["barrido"][0].__setitem__("p", 0.0437171717))
    obj("29 · el p de la r del estrato con n >= 100 cambia",
        "datos", lambda d: d["m11"]["estrato"]["barrido"][3].__setitem__("p", 0.0213131313))
    for c_, v_ in (("n_pierde", 149), ("n_cruzan_leido_como_numero", 964), ("n_con_puntaje", 1112),
                   ("n_edu_madre", 1115), ("n_pierde_edu_madre", 147), ("n_cruzan_edu_leido_como_numero", 964),
                   ("n_departamentos_con_cero", 3)):
        obj(f"29 · el cero inicial del DIVIPOLA: {c_} deja de ser el medido",
            "datos", lambda d, c_=c_, v_=v_: d["extracto"]["codigo_texto"].__setitem__(c_, v_))
    obj("29 · el cero inicial: los departamentos que lo pierden dejan de ser Antioquia y Atlántico",
        "datos", lambda d: d["extracto"]["codigo_texto"].__setitem__("departamentos_con_cero", ["Antioquia", "Bolívar"]))
    obj("29 · el cero inicial: el municipio del ejemplo cambia",
        "datos", lambda d: d["extracto"]["codigo_texto"]["ejemplo"].__setitem__("municipio", "Bello"))
    obj("29 · el cero inicial: el código del ejemplo cambia",
        "datos", lambda d: d["extracto"]["codigo_texto"]["ejemplo"].__setitem__("texto", "05002"))
    for c_, v_ in (("recurso", "abcd-1234"), ("licencia", "CC BY 4.0"), ("fuente", "IGAC"), ("portal", "dane.gov.co")):
        obj(f"29 · el DIVIPOLA oficial: {c_} deja de ser el de la fila 1b de FUENTES.md",
            "datos", lambda d, c_=c_, v_=v_: d["fuente"]["procedencia"]["divipola"].__setitem__(c_, v_))

    return D


# --- 28. R3 · los archivos de `entrega/datos/` -------------------------------------------------------------------
# El arnés de arriba envenena el JSON; los archivos que viajan con el capítulo no están en él. Aquí se copia la
# carpeta, se le rompe un archivo y se exige que el auditor, apuntado a esa copia con `CAP3_ENTREGA`, falle.
def _cambia_csv(ruta, fn):
    t = ruta.read_text(encoding="utf-8")
    n = fn(t)
    if n == t:
        raise RuntimeError(f"la mutación no cambió {ruta.name}")
    ruta.write_text(n, encoding="utf-8")


def defectos_de_archivo():
    """(nombre, acción sobre la copia de entrega/datos). Los valores inyectados no están en el archivo."""
    def csv(nombre_arch, fn):
        return lambda d: _cambia_csv(d / nombre_arch, fn)

    def primera_fila(t, f):
        enc, *filas = t.split("\n")
        cols = filas[0].split(",")
        return "\n".join([enc, ",".join(f(cols))] + filas[1:])

    def cambia(i, v):
        def g(cols):
            cols[i] = v
            return cols
        return g

    L = []
    L.append(("28 · conteo_puntaje.csv: el conteo de un municipio cambia",
              csv("cap3_municipios_conteo_puntaje.csv", lambda t: primera_fila(t, cambia(1, "55329")))))
    L.append(("28 · conteo_puntaje.csv: el puntaje medio de un municipio cambia",
              csv("cap3_municipios_conteo_puntaje.csv", lambda t: primera_fila(t, cambia(2, "250.69")))))
    L.append(("28 · conteo_puntaje.csv: pierde una fila",
              csv("cap3_municipios_conteo_puntaje.csv", lambda t: t.rstrip("\n").rsplit("\n", 1)[0] + "\n")))
    L.append(("28 · conteo_puntaje.csv: la columna del puntaje cambia de nombre",
              csv("cap3_municipios_conteo_puntaje.csv", lambda t: t.replace("divipola,n,punt\n", "divipola,n,tasa\n", 1))))
    L.append(("28 · edu_madre.csv: la educación media de un municipio cambia",
              csv("cap3_municipios_edu_madre.csv", lambda t: primera_fila(t, cambia(2, "3.5")))))
    L.append(("28 · edu_madre.csv: un municipio pierde su fila",
              csv("cap3_municipios_edu_madre.csv", lambda t: t.rstrip("\n").rsplit("\n", 1)[0] + "\n")))
    L.append(("28 · departamentos.csv: los estudiantes de un departamento cambian",
              csv("cap3_departamentos.csv", lambda t: primera_fila(t, cambia(1, "144715")))))
    L.append(("28 · departamentos.csv: pierde un departamento",
              csv("cap3_departamentos.csv", lambda t: t.rstrip("\n").rsplit("\n", 1)[0] + "\n")))
    L.append(("28 · submuestra: un estrato deja de existir (7)",
              csv("cap3_saber11_submuestra.csv", lambda t: primera_fila(t, cambia(1, "7")))))
    L.append(("28 · submuestra: un puntaje no es el de nadie en ese municipio y estrato",
              csv("cap3_saber11_submuestra.csv", lambda t: primera_fila(t, cambia(2, "501")))))
    L.append(("28 · submuestra: gana una columna que identifica",
              csv("cap3_saber11_submuestra.csv", lambda t: "\n".join(
                  (l + ",colegio" if i == 0 else l + ",x") for i, l in enumerate(t.rstrip("\n").split("\n"))) + "\n")))
    L.append(("28 · submuestra: pierde filas",
              csv("cap3_saber11_submuestra.csv", lambda t: "\n".join(t.split("\n")[:3990]) + "\n")))
    L.append(("28 · desercion_clases.csv: un municipio cambia de clase con los intervalos iguales",
              csv("cap3_desercion_clases.csv", lambda t: primera_fila(t, cambia(1, "5")))))
    L.append(("28 · desercion_clases.csv: un municipio cambia de clase con Fisher-Jenks",
              csv("cap3_desercion_clases.csv", lambda t: primera_fila(t, cambia(3, "5")))))
    L.append(("28 · desercion_clases.csv: un municipio cambia de clase con los cuantiles",
              csv("cap3_desercion_clases.csv", lambda t: primera_fila(t, cambia(2, "5")))))
    L.append(("28 · desercion_clases.csv: Head/tails deja de partir en dos",
              csv("cap3_desercion_clases.csv", lambda t: primera_fila(t, cambia(5, "3")))))
    L.append(("28 · el archivo de polígonos del capítulo 2 es otro (el de Carolina del Norte)",
              lambda d: shutil.copy(d / "cap1_nc.gpkg", d / "cap2_municipios.gpkg")))
    L.append(("28 · el archivo de puntos del capítulo 1 es otro",
              lambda d: shutil.copy(d / "cap1_nc.gpkg", d / "cap1_municipios.gpkg")))
    L.append(("28 · el archivo de la vecindad desaparece",
              lambda d: (d / "cap1_municipios_reina.gal").unlink()))
    L.append(("28 · el CSV de departamentos desaparece",
              lambda d: (d / "cap3_departamentos.csv").unlink()))
    return L


def prueba_de_archivos() -> int:
    print("\n" + "=" * 66 + "\n  Los archivos de entrega/datos/: cada defecto, un fallo del auditor\n" + "=" * 66)
    nombres = ("cap3_municipios_conteo_puntaje.csv", "cap3_desercion_clases.csv", "cap3_departamentos.csv",
               "cap3_municipios_edu_madre.csv", "cap3_saber11_submuestra.csv", "cap1_municipios.gpkg",
               "cap1_municipios_reina.gal", "cap1_nc.gpkg", "cap2_municipios.gpkg")
    ent = RAIZ / "entrega" / "datos"
    base = pathlib.Path(tempfile.mkdtemp(prefix="entrega_arnes_"))
    try:
        def corre(carpeta):
            r = subprocess.run([PY, str(AUDITOR)], capture_output=True, text=True,
                               env={**os.environ, "CAP3_ENTREGA": str(carpeta)})
            return r.returncode, r.stdout + r.stderr

        limpia = base / "limpia"
        limpia.mkdir()
        for n_ in nombres:
            shutil.copy(ent / n_, limpia / n_)
        cod, sal = corre(limpia)
        print(f"  {'OK ' if cod == 0 else 'MAL'}  control de entrada · la copia sin tocar")
        if cod != 0:
            print("\n".join("        " + l for l in sal.splitlines()[-8:]))
            return 1
        cazados, lista = 0, defectos_de_archivo()
        for i, (nombre, fn) in enumerate(lista):
            rota = base / f"rota{i}"
            shutil.copytree(limpia, rota)
            try:
                fn(rota)
            except Exception as e:                      # noqa: BLE001
                print(f"  MAL  {nombre}\n        la mutación reventó: {e}")
                continue
            cod, sal = corre(rota)
            murio = "Traceback" in sal
            ok = cod != 0 and not murio
            cazados += ok
            print(f"  {'OK ' if ok else 'MAL'}  {nombre}")
            if murio:
                print("        REVENTÓ · el auditor murió en vez de informar: " + sal.strip().splitlines()[-1][:80])
            elif not ok:
                print("        NO DETECTADO — el auditor dio la carpeta por buena")
        print(f"\n  {cazados} de {len(lista)} defectos de archivo cazados")
        return 0 if cazados == len(lista) else 1
    finally:
        shutil.rmtree(base, ignore_errors=True)


def main() -> int:
    rc = arnes("prueba_auditor_cap3.py — el arnés de inyección del capítulo 3",
               PY, AUDITOR, SALIDAS, ARCHIVOS, defectos(),
               "genera_cap3.R y genera_soluciones.R 3")
    return 1 if (rc or prueba_de_archivos()) else 0


if __name__ == "__main__":
    sys.exit(main())
