#!/usr/bin/env python3
"""
prueba_auditor_cap4.py — le rompe el precálculo al auditor y exige que lo cace

Material de Estadística Espacial 2026-II (20929). T3.1b.

POR QUÉ EXISTE. Un auditor que informa «0 fallos» la primera vez que corre
no ha demostrado nada: puede estar comprobando bien o puede estar
comprobando cosas incapaces de fallar. `audita_cap4.py` dio 390/0 en su
primera pasada limpia —después de cazar cuatro defectos reales—, y sin
este arnés esa cifra sería una promesa.

La maquinaria vive en `prueba_auditor_base.py`. Aquí solo se declara QUÉ
romper, que es lo único propio del capítulo.

LAS FAMILIAS DE DEFECTO. Cada una imita un fallo que ya ocurrió en este
proyecto o que este capítulo puede sufrir:

   1. cifra publicada que deja de cuadrar con la fuente primaria
   2. cifra derivada que deja de cuadrar con las que la generan
   3. relación cualitativa que se rompe (órdenes, monotonías, signos)
   4. BANDERA que deja de coincidir con el hecho que afirma   ← T1.1, regla 4
   5. propiedad TEÓRICA exacta violada (K = pi r², g = 1, p = 1/(nsim+1))
   6. la demostración del módulo 5, que se apoya en un chi2 IDÉNTICO
   7. una curva alterada en un solo nodo                       ← lo caza la
      reimplementación de K, no una comparación consigo misma
   8. caja, cuantización o contenido de un `.geomapa`          ← T0.3
   9. tilde convertida en bytes crudos <c3><b3>                ← T0.5
  10. flotante con más decimales de los declarados             ← T0.5
  11. solución de un ejercicio guiado alterada
  12. coherencia entre módulos rota
  13. el conteo de piezas y agujeros de la ventana             ← el defecto
      REAL que este auditor cazó: `partes` no eran partes
  15. la animación de K y g (módulos 8 y 9): coordenadas, K con y sin peso,
      los nodos con empates, las cuentas de cada punto y el resumen que cita
      la prosa, todo contra lo que el auditor recuenta con numpy

UNA INYECCIÓN NO PUEDE USAR UN VALOR QUE YA ESTÉ EN EL ARCHIVO. Si la
cifra falsa coincidiera con otra real, el auditor podría «cazarla» por el
motivo equivocado y el arnés se felicitaría solo. De ahí los valores con
pinta de matrícula: 0,1717171717 y 41,3131313131 no salen de ningún
cálculo de este capítulo.

Uso:  python3 precalculo/prueba_auditor_cap4.py
Devuelve 1 si algún defecto se cuela.
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from prueba_auditor_base import arnes

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PRECALCULO = RAIZ / "precalculo"
SALIDAS = PRECALCULO / "salidas"
AUDITOR = PRECALCULO / "audita_cap4.py"

ARCHIVOS = {
    "datos": ("CAP4_DATOS", "cap4_datos.json"),
    "mapas": ("CAP4_MAPAS", "cap4_mapas.json"),
    "soluciones": ("CAP4_SOLUCIONES", "cap4_soluciones.json"),
    "kanillo": ("CAP4_KANILLO2D", "cap4_kanillo2d.json"),
    "kresumen": ("CAP4_KANILLO2D_RESUMEN", "cap4_kanillo2d_resumen.json"),
}

PY = json.loads((PRECALCULO / "versiones_py.json").read_text(
    encoding="utf-8"))["ejecutable"]


def defectos():
    """(nombre, archivo, tipo, acción). tipo ∈ {'obj', 'txt'}."""
    D = []

    def obj(nombre, clave, fn):
        D.append((nombre, clave, "obj", fn))

    def txt(nombre, clave, busca, pone):
        D.append((nombre, clave, "txt", (busca, pone)))

    # --- 1. Cifras contra la fuente primaria --------------------------
    obj("1 · la lambda urbana deja de cuadrar con la ventana y las sedes",
        "datos", lambda d: d["m1"]["urbana"].__setitem__("lambda_km2", 5.7171717171))
    obj("1 · el área de la ventana urbana cambia",
        "datos", lambda d: d["m1"]["urbana"].__setitem__("area_km2", 371.3131313131))
    obj("1 · el perímetro de la ventana del D.C. cambia",
        "datos", lambda d: d["m1"]["dc"].__setitem__("perimetro_km", 313.1313131313))
    obj("1 · las sedes dentro del perímetro urbano cambian",
        "datos", lambda d: d["m1"]["urbana"].__setitem__("n", 2103))
    obj("1 · las sedes descartadas por caer fuera cambian",
        "datos", lambda d: d["m1"]["urbana"].__setitem__("fuera", 97))
    obj("1 · el total de sedes del GeoPackage cambia",
        "datos", lambda d: d["m1"].__setitem__("sedes_total", 2213))
    obj("1 · la distancia media al vecino de cells cambia",
        "datos", lambda d: d["m3"]["cells"].__setitem__("nn_media", 0.1313131313))
    obj("1 · la R de Clark-Evans de redwood cambia",
        "datos", lambda d: d["m3"]["redwood"].__setitem__("clark_evans", 0.7171717171))
    obj("1 · la R de Donnelly de swedishpines cambia",
        "datos", lambda d: d["m3"]["swedishpines"].__setitem__(
            "clark_evans_donnelly", 1.3131313131))
    obj("1 · el número de puntos de japanesepines cambia",
        "datos", lambda d: d["m3"]["japanesepines"].__setitem__("n", 67))
    obj("1 · las sedes coincidentes del módulo 7 cambian",
        "datos", lambda d: d["m7"]["bogota"].__setitem__("coincidentes", 83))
    obj("1 · el máximo de sedes en un mismo punto cambia",
        "datos", lambda d: d["m7"]["duplicados"].__setitem__("maximo_por_sitio", 4))
    obj("1 · las coordenadas repetidas cambian",
        "datos", lambda d: d["m7"]["duplicados"].__setitem__("repetidos", 47))

    # --- 13. Piezas y agujeros: EL defecto que este auditor cazó ------
    obj("13 · las piezas de la ventana urbana vuelven a ser las componentes",
        "datos", lambda d: d["m1"]["urbana"].__setitem__("piezas", 27))
    obj("13 · los agujeros de la ventana urbana cambian",
        "datos", lambda d: d["m1"]["urbana"].__setitem__("agujeros", 2))
    obj("13 · piezas y agujeros dejan de sumar las componentes",
        "datos", lambda d: d["m1"]["dc"].__setitem__("componentes_frontera", 4))

    # --- 2. Cifras derivadas que dejan de cuadrar ---------------------
    obj("2 · el factor entre las dos lambdas no sale de sus dos lambdas",
        "datos", lambda d: d["m1"].__setitem__("factor_lambda", 4.1717171717))
    obj("2 · el cociente de áreas no sale de sus dos áreas",
        "datos", lambda d: d["m1"].__setitem__("cociente_area", 4.3131313131))
    obj("2 · lambda en m² deja de ser la de km² entre un millón",
        "datos", lambda d: d["m2"].__setitem__("lambda_urbana_m2", 0.0000061717))
    obj("2 · el índice de dispersión no sale de su media y su varianza",
        "datos", lambda d: d["m2"]["urbana"].__setitem__("dispersion", 7.1717171717))
    obj("2 · la referencia del índice no sale de las esperanzas de las celdas",
        "datos", lambda d: d["m2"]["urbana"].__setitem__("dispersion_nula", 7.3131313131))
    obj("2 · el log10 del p-valor no corresponde al p-valor",
        "datos", lambda d: d["m2"]["urbana"].__setitem__("p_log10", -41.3131313131))
    obj("2 · el porcentaje de coincidentes no sale de su conteo",
        "datos", lambda d: d["m7"]["bogota"].__setitem__("coincidentes_pct", 4.1717171717))
    obj("2 · el máximo desvío de L no es el de su propia curva",
        "datos", lambda d: d["m8"]["redwood"].__setitem__("max_desvio", 0.1717171717))
    obj("2 · la r del máximo desvío no es la de su curva",
        "datos", lambda d: d["m8"]["cells"].__setitem__("r_max_desvio", 0.1313131313))
    obj("2 · la g máxima no es el máximo de su curva",
        "datos", lambda d: d["m9"]["redwood"].__setitem__("g_max", 4.1717171717))
    obj("2 · el r en que g regresa a 1 no es el de su curva",
        "datos", lambda d: d["m9"]["redwood"].__setitem__("r_vuelve_a_1", 0.1717171717))
    obj("2 · g declara que regresa a 1 y su curva no regresa",
        "datos", lambda d: d["m9"]["japanesepines"].__setitem__("r_vuelve_a_1", 0.1313131313))
    obj("2 · el último r que se aparta de 1 no es el de su curva",
        "datos", lambda d: d["m9"]["cells"].__setitem__("r_ultimo_cruce", 0.1313131313))
    obj("2 · el sesgo máximo por no corregir no es el de las curvas",
        "datos", lambda d: d["m10"].__setitem__("sesgo_max_pct", 41.3131313131))
    obj("2 · la r del sesgo máximo no es la de las curvas",
        "datos", lambda d: d["m10"].__setitem__("r_sesgo_max", 4171.7171717171))
    obj("2 · las veces que la isotrópica supera a la traslación no cuadran",
        "datos", lambda d: d["m10"]["coste"].__setitem__(
            "veces_isotropica_sobre_traslacion", 417.1717171717))
    obj("2 · las horas de la envolvente isotrópica no salen de su tiempo",
        "datos", lambda d: d["m10"]["coste"].__setitem__(
            "horas_envolvente_isotropica", 41.3131313131))
    obj("2 · el porcentaje de salidas no sale de sus dos conteos",
        "datos", lambda d: d["m11"]["tasa_salida_bogota"].__setitem__("pct", 41.7171717171))
    obj("2 · los grados de libertad dejan de ser celdas menos una",
        "datos", lambda d: d["m2"]["urbana"].__setitem__("gl", 71))

    # --- 5. Propiedades teóricas exactas ------------------------------
    obj("5 · la K teórica deja de ser pi r²",
        "datos", lambda d: d["m8"]["cells"]["k_teo"].__setitem__(50, 0.1717171717))
    obj("5 · la g teórica deja de valer 1",
        "datos", lambda d: d["m9"]["cells"]["g_teo"].__setitem__(30, 1.1717171717))
    obj("5 · L deja de ser la raíz de K entre pi",
        "datos", lambda d: d["m8"]["redwood"]["l_obs"].__setitem__(40, 0.3131313131))
    obj("5 · L - r deja de corresponder a L y a r",
        "datos", lambda d: d["m8"]["japanesepines"]["l_menos_r"].__setitem__(
            60, 0.1717171717))
    obj("5 · el p mínimo deja de ser 1/(nsim+1)",
        "datos", lambda d: d["m11"].__setitem__("p_minimo", 0.0017171717))
    obj("5 · el nivel de la banda por defecto deja de ser 2/(nsim+1)",
        "datos", lambda d: d["m11"]["escala_nsim"][2].__setitem__(
            "nivel_defecto", 0.0317171717))
    obj("5 · el nrank que daría el 5 % deja de cuadrar con nsim",
        "datos", lambda d: d["m11"]["escala_nsim"][3].__setitem__(
            "nrank_para_5pct", 17.1717171717))
    obj("5 · chi² deja de ser la dispersión por los grados de libertad",
        "datos", lambda d: d["m2"]["japanesepines"].__setitem__("chi2", 31.3131313131))
    obj("5 · la G empírica en r=0 deja de ser la fracción de coincidentes",
        "datos", lambda d: d["m7"]["duplicados"].__setitem__(
            "g_empirica_en_cero", 0.0417171717))
    obj("5 · el error de la retro deja de ser fracción × todas las sedes",
        "datos", lambda d: d["m7"]["duplicados"].__setitem__("con_todas_las_sedes", 87))
    obj("5 · la G de Kaplan-Meier en r=0 deja de valer cero",
        "datos", lambda d: d["m7"]["duplicados"].__setitem__("g_km_en_cero", 0.0171717171))
    obj("5 · la curva teórica del histograma deja de ser la Poisson",
        "datos", lambda d: d["m4"]["hist_teorico"].__setitem__(10, 41.7171717171))
    obj("5 · el histograma deja de sumar las realizaciones",
        "datos", lambda d: d["m4"]["hist_obs"].__setitem__(5, 171))
    obj("5 · K en r=0 sin corregir deja de ser las parejas coincidentes",
        "datos", lambda d: d["m10"].__setitem__("k_cero_sin_corregir", 7171.7171717171))

    # --- 3. Relaciones cualitativas ----------------------------------
    obj("3 · los tres regímenes dejan de ordenarse",
        "datos", lambda d: d["m3"]["cells"].__setitem__("clark_evans", 0.9171717171))
    obj("3 · G deja de ser no decreciente",
        "datos", lambda d: d["m7"]["redwood"]["g_obs"].__setitem__(60, 0.0171717171))
    obj("3 · la banda por defecto deja de ensancharse con nsim",
        "datos", lambda d: d["m11"]["escala_nsim"][1].__setitem__(
            "ancho_defecto", 0.0917171717))
    obj("3 · a nivel fijo, más simulaciones dejan de estabilizar la banda",
        "datos", lambda d: d["m11"]["semillas"].__setitem__(
            "fijo999_max", 0.0517171717))
    obj("3 · sin corregir, K deja de quedar por debajo en algún r > 0",
        "datos", lambda d: [c for c in d["m10"]["correcciones"]
                           if c["correccion"] == "none"][0]["k"].__setitem__(
            80, 99171717.17))
    obj("3 · la g del agregado deja de superar a la del aleatorio",
        "datos", lambda d: d["m9"]["japanesepines"].__setitem__("g_max", 9.1717171717))
    obj("3 · la tasa de salida bajo CSR se parece al 5 %",
        "datos", lambda d: d["m11"]["tasa_salida_bogota"].__setitem__("fuera", 41))

    # --- 4. Banderas que dejan de coincidir con su hecho --------------
    obj("4 · la bandera «se sale de la banda» miente",
        "datos", lambda d: d["m11"]["bogota"].__setitem__("sale", 0))
    # La fila 0 de redwood (nx = 2) tiene p = 0,178 y NO rechaza, así que
    # poner ahí un 0 no cambiaba nada: el arnés se lo reprochó a sí mismo
    # como inyección inerte, que es exactamente para lo que existe esa
    # comprobación. Se afirma un rechazo donde el p-valor no lo permite.
    obj("4 · una bandera afirma rechazo con p = 0,178",
        "datos", lambda d: d["m6"]["redwood"]["rechaza"].__setitem__(0, 1))
    obj("4 · una bandera niega el rechazo con p minúsculo",
        "datos", lambda d: d["m6"]["redwood"]["rechaza"].__setitem__(3, 0))
    obj("4 · la bandera de «alcanza el 5 %» miente",
        "datos", lambda d: d["m11"]["escala_nsim"][0].__setitem__("alcanza_5pct", 1))
    obj("4 · la ventana de Bogotá se declara rectangular",
        "datos", lambda d: d["m3"]["bogota"].__setitem__("ventana_rectangular", 1))
    obj("4 · una ventana canónica se declara NO rectangular",
        "datos", lambda d: d["m3"]["cells"].__setitem__("ventana_rectangular", 0))
    obj("4 · la corrección declarada en la metainformación cambia",
        "datos", lambda d: d["meta"].__setitem__("correccion_envolventes", "isotropic"))
    obj("4 · un módulo declara una corrección que no es la del capítulo",
        "datos", lambda d: d["m9"]["bogota"].__setitem__("correccion", "isotropic"))

    # --- 6. La demostración del módulo 5 ------------------------------
    obj("6 · el rebarajado deja de conservar el conteo de una celda",
        "datos", lambda d: d["m5"]["x2"].__setitem__(0, 0.9171717171))
    obj("6 · los dos chi² del módulo 5 dejan de ser el mismo",
        "datos", lambda d: d["m5"]["rebarajado"].__setitem__("chi2", 64.7171717171))
    obj("6 · el chi² publicado deja de ser el de sus conteos",
        "datos", lambda d: (d["m5"]["original"].__setitem__("chi2", 61.3131313131),
                            d["m5"]["rebarajado"].__setitem__("chi2", 61.3131313131)))
    obj("6 · la distancia media al vecino del rebarajado cambia",
        "datos", lambda d: d["m5"].__setitem__("nn_rebarajado", 0.0717171717))
    obj("6 · rebarajar deja de separar a los vecinos",
        "datos", lambda d: d["m5"].__setitem__("nn_cociente", 1.0171717171))
    # LOS 25 CONTEOS QUE EL CAPÍTULO SACA A LA TABLA DE RESPALDO (T3.3).
    # Sin estas cuatro, las comprobaciones que los contrastan nunca se
    # habrían visto fallar, que es indistinguible desde fuera de ser
    # incapaces de fallar.
    obj("6 · un conteo publicado del original deja de ser el del recuento",
        "datos", lambda d: d["m5"]["celdas"]["original"][2].__setitem__(0, 7))
    obj("6 · un conteo publicado del rebarajado deja de ser el mismo",
        "datos", lambda d: d["m5"]["celdas"]["rebarajado"][0].__setitem__(4, 3))
    # LA ORIENTACIÓN, que es donde esto se rompe si se rompe: la tabla
    # publica las filas de arriba abajo y el recuento las indexa hacia
    # arriba. Invertirlas deja las 25 cifras intactas —suman lo mismo, son
    # las mismas— y sin embargo la tabla diría otra cosa que el mapa. Una
    # comparación escrita sin darle la vuelta pasaría esta inyección.
    obj("6 · las filas de la tabla del módulo 5 salen del revés",
        "datos", lambda d: d["m5"]["celdas"].__setitem__(
            "original", list(reversed(d["m5"]["celdas"]["original"])))),
    obj("6 · los 25 conteos dejan de sumar los puntos del patrón",
        "datos", lambda d: (d["m5"]["celdas"]["original"][1].__setitem__(3, 8),
                            d["m5"]["celdas"]["rebarajado"][1].__setitem__(3, 8)))

    # --- 7. Curvas alteradas en un solo nodo --------------------------
    obj("7 · la K de cells cambia en un nodo interior",
        "datos", lambda d: d["m8"]["cells"]["k_obs"].__setitem__(50, 0.0717171717))
    obj("7 · la K de redwood cambia en un nodo interior",
        "datos", lambda d: d["m8"]["redwood"]["k_obs"].__setitem__(30, 0.0317171717))
    obj("7 · la K sin corregir de Bogotá cambia en un nodo",
        "datos", lambda d: [c for c in d["m10"]["correcciones"]
                           if c["correccion"] == "none"][0]["k"].__setitem__(
            40, 17171717.17))
    obj("7 · el suelo de la banda supera al techo en un nodo",
        "datos", lambda d: d["m11"]["redwood"]["lo"].__setitem__(50, 91.7171717171))

    # --- La F de Bogotá y la J del módulo 7 (2026-09-17) --------------
    # La F de Bogotá contó durante un mes los sitios de FUERA de la
    # ventana, dentro de una comprobación SALTADA. Estas son las formas en
    # que podría volver, y cada una tiene que ponerse en rojo.
    obj("7 · la F de Bogotá cambia en un nodo interior",
        "datos", lambda d: d["m7"]["bogota"]["f_obs"].__setitem__(
            30, round(d["m7"]["bogota"]["f_obs"][30] - 0.0317171717, 10)))
    obj("4 · los sitios de F de Bogotá vuelven a ser los de la caja",
        "datos", lambda d: d["m7"]["bogota"].__setitem__("f_sitios", 151717))
    obj("7 · la J de las células cambia en un nodo",
        "datos", lambda d: d["m7"]["cells"]["j_obs"].__setitem__(15, 3.1717171717))
    obj("12 · la J se publica más allá de donde F <= 0,9",
        "datos", lambda d: (d["m7"]["redwood"]["r_j"].append(
                                d["m7"]["redwood"]["r_f"][len(d["m7"]["redwood"]["r_j"])]),
                            d["m7"]["redwood"]["j_obs"].append(0.1717171717)))
    obj("2 · la r a la que F llega a 1/2 deja de cuadrar con la curva",
        "datos", lambda d: d["m7"]["redwood"].__setitem__("f_mediana", 0.0717171717))
    obj("5 · la mediana bajo CSR deja de ser sqrt(ln 2 / (lambda pi))",
        "datos", lambda d: d["m7"]["japanesepines"].__setitem__("csr_mediana", 0.0617171717))
    obj("5 · J en r=0 deja de ser 1 menos la fracción de coincidentes",
        "datos", lambda d: d["m7"]["bogota"].__setitem__("j_en_cero", 0.9717171717))
    obj("2 · el mínimo de J deja de ser el de la curva",
        "datos", lambda d: d["m7"]["japanesepines"].__setitem__("j_min", 0.4171717171))

    # --- Las piezas de K y sus límites (2026-09-23) -------------------
    # El módulo 8 publica ahora la fórmula de K sumada a mano sobre las
    # sedes a 1 km, el peso de traslación según la distancia, el alcance de
    # r y el abanico de las simulaciones. Una por cada manera de mentir.
    obj("1 · las parejas ordenadas a 1 km dejan de ser las del dato",
        "datos", lambda d: d["m8"]["piezas"].__setitem__("parejas_r", 51717))
    obj("2 · la K a 1 km deja de ser |W| · suma / (n(n − 1))",
        "datos", lambda d: d["m8"]["piezas"].__setitem__("k_km2", 4.1717171717))
    obj("2 · las vecinas bajo CSR se calculan con otra intensidad",
        "datos", lambda d: d["m8"]["piezas"].__setitem__("vecinas_csr", 17.1717171717))
    obj("1 · el peso medio a 1 km deja de ser el de spatstat",
        "datos", lambda d: (d["m8"]["piezas"].__setitem__("peso_medio", 1.1717171717),
                            d["m8"]["piezas"].__setitem__(
                                "suma_pesos", round(1.1717171717 * d["m8"]["piezas"]["parejas_r"], 4))))
    obj("1 · el peso medio al doble de la r máxima se infla",
        "datos", lambda d: d["m8"]["pesos_borde"]["al_doble"].__setitem__("peso_medio", 4.1717171717))
    obj("1 · la r máxima deja de ser un cuarto del lado corto",
        "datos", lambda d: d["m8"]["bogota"].__setitem__("lado_corto", 21717.1717))
    obj("1 · la mayor distancia al vecino de las sedes cambia",
        "datos", lambda d: d["m8"]["bogota"].__setitem__("vecino_max", 2171.71717))
    obj("5 · los de libro dejan de compartir la K teórica",
        "datos", lambda d: d["m8"]["redwood"]["k_teo"].__setitem__(60, 0.1171717171))
    obj("2 · el abanico de L de Bogotá deja de salir de la banda",
        "datos", lambda d: d["m8"]["abanico"]["bogota"].__setitem__("veces_l", 1.7171717171))
    obj("3 · el abanico de K crece como el de L",
        "datos", lambda d: d["m8"]["abanico"]["japanesepines"].__setitem__("veces_k", 1.3171717171))

    # --- 12. Coherencia entre módulos ---------------------------------
    obj("12 · el módulo 10 describe otra ventana que el módulo 1",
        "datos", lambda d: d["m10"]["ventana"].__setitem__("piezas", 19))
    obj("12 · el nsim del módulo 11 no es el de la metainformación",
        "datos", lambda d: d["m11"].__setitem__("nsim", 499))
    obj("12 · una envolvente declara otro nsim que su módulo",
        "datos", lambda d: d["m11"]["japanesepines"].__setitem__("nsim", 499))
    obj("12 · el conteo de anclas del generador desaparece",
        "datos", lambda d: d["meta"].__setitem__("n_anclas", 3))
    obj("12 · dos semillas del capítulo se repiten",
        "datos", lambda d: d["meta"]["semillas"].__setitem__("ciego", 4026))
    obj("12 · una semilla repite la semilla global",
        "datos", lambda d: d["meta"]["semillas"].__setitem__("thomas", 2026))

    # --- 11. Las soluciones de los once ejercicios (R5 · T5.2) --------
    def paso(i, k, valor):
        obj(f"E· E{i}: la fila {k} de la tabla cambia", "soluciones",
            lambda s: s[f"e{i}"]["pasos"][k - 1].__setitem__("valor", valor))

    def texto(i, campo, busca, pone):
        def romper(s, i=i, campo=campo, busca=busca, pone=pone):
            s[f"e{i}"][campo] = s[f"e{i}"][campo].replace(busca, pone, 1)
        obj(f"E· E{i}: {campo}, «{busca}» pasa a «{pone}»", "soluciones", romper)

    paso(1, 12, 517.1717171717)
    paso(2, 14, "8.7e-17")
    paso(3, 9, "por debajo de la banda")
    paso(4, 6, 0.0471717171)
    paso(5, 6, "0.0070 · 0.0102 · 0.1717 · 0.0048 · 0.0704")
    paso(6, 7, 3.17)
    paso(6, 11, "−0.0035 · −0.0035 · 0.0025")
    paso(1, 11, 398)
    paso(4, 9, "0.917 · 1.193")
    paso(7, 9, 171.7171717171)
    paso(8, 18, 0.1717171717)
    paso(9, 6, "0.766 · 0.748 · 0.517")
    paso(10, 4, "2.299 · 9.505 · 71.717")
    paso(11, 6, 0.0431717)
    for i, campo, busca, pone in (
            (1, "enunciado", "1.9", "2.9"), (1, "lectura", "cuatro", "cinco"),
            (2, "enunciado", "cuatro", "cinco"), (2, "pista", "dos", "tres"), (2, "lectura", "264.2", "267.1"),
            (3, "enunciado", "999", "998"), (3, "pista", "1", "2"), (3, "lectura", "1.11", "1.17"),
            (4, "enunciado", "0.5", "0.7"), (4, "pista", "dos", "tres"), (4, "lectura", "nueve", "ocho"),
            (5, "enunciado", "9999", "9998"), (5, "lectura", "7.90", "7.17"),
            (6, "enunciado", "9600", "9700"), (6, "lectura", "8.2", "7.2"),
            (1, "lectura", "388", "398"), (2, "lectura", "se agrupen", "se junten"), (4, "enunciado", "1.19", "1.17"),
            (6, "lectura", "0.0025", "0.0027"), (6, "enunciado", "0.25)", "0.75)"),
            (7, "enunciado", "r = 0", "r = 1"), (7, "pista", "cero", "tres"), (7, "lectura", "166", "176"),
            (8, "enunciado", "2.3", "2.7"), (8, "lectura", "4 de cada", "5 de cada"),
            (9, "enunciado", "96", "97"), (9, "pista", "g = 0", "g = 1"), (9, "lectura", "22 cm", "27 cm"),
            (10, "enunciado", "3000", "4000"), (10, "pista", "cuatro", "tres"), (10, "lectura", "237", "273"),
            (11, "enunciado", "999", "998"), (11, "lectura", "13 veces", "17 veces")):
        texto(i, campo, busca, pone)
    paso(10, 12, "67.4 · 71.7")
    paso(11, 11, "20 % · 71 %")
    paso(9, 1, "0.000 · 0.748 · 0.132 · 0.171")
    paso(8, 11, "0.51")
    # el sentido de cada lectura, sin mover una sola cifra
    for i, busca, pone in (
            (1, "y contando sedes", "y contando colegios"), (2, "se agrupen", "se junten"),
            (3, "no prueba CSR", "prueba CSR"), (4, "contesta otra pregunta", "contesta la misma pregunta"),
            (5, "La rejilla no se elige por su p", "La rejilla se elige por su p"),
            (6, "apuntan a regularidad", "apuntan a agrupamiento"), (7, "se conservan", "se colapsan"),
            (8, "no se puede escribir", "sí se puede escribir"),
            (9, "hay menos parejas que las esperadas", "hay más parejas que las esperadas"),
            (10, "es una cota inferior", "es una cota superior"),
            (11, "El p se rotula exploratorio", "El p sigue siendo confirmatorio")):
        texto(i, "lectura", busca, pone)
    texto(10, "pista", "solo es real donde el archivo llega", "es real aunque el archivo no llegue")
    obj("E· un ejercicio se queda sin lectura", "soluciones", lambda s: s["e3"].__setitem__("lectura", ""))
    obj("E· un ejercicio se queda sin pista", "soluciones", lambda s: s["e2"].__setitem__("pista", ""))
    obj("E· un ejercicio declara otro módulo", "soluciones", lambda s: s["e4"].__setitem__("modulos", [6]))
    obj("E· un ejercicio pierde filas de su tabla", "soluciones",
        lambda s: s["e2"].__setitem__("pasos", s["e2"]["pasos"][:2]))
    obj("E· las soluciones dicen traer otro número", "soluciones",
        lambda s: s["meta"].__setitem__("n_ejercicios", 12))
    obj("E· las soluciones dicen ser de otro capítulo", "soluciones",
        lambda s: s["meta"].__setitem__("capitulo", 5))
    for clave in ("dclf_K_completo", "dclf_K_corto", "dclf_L"):
        obj(f"E· M11: el p de las células, {clave}", "soluciones",
            lambda s, clave=clave: s["m11_celulas"].__setitem__(clave, 0.0317171))
    obj("E· M3: Donnelly se declara disponible para Bogotá", "soluciones",
        lambda s: s["m3_borde"].__setitem__("donnelly_en_bogota", True))

    # --- 8. Los mapas -------------------------------------------------
    obj("8 · el mapa urbano pinta otras tantas sedes",
        "mapas", lambda m: m["patron_urbano"].__setitem__("n", 2071))
    obj("8 · la caja de un mapa se desordena",
        "mapas", lambda m: m["redwood"].__setitem__(
            "caja", [1.0, 0.0, 0.0, -1.0]))
    obj("8 · la cuantización declarada de un mapa cambia",
        "mapas", lambda m: m["cells"].__setitem__("q", 1024))
    obj("8 · un mapa cambia de modo",
        "mapas", lambda m: m["japanesepines"].__setitem__("modo", "poligonos"))
    obj("8 · el contorno urbano se empalma en una sola polilínea",
        "mapas", lambda m: m["patron_urbano"].__setitem__(
            "lineas", [m["patron_urbano"]["lineas"][0]]))
    obj("8 · los dos patrones del módulo 5 dejan de tener los mismos puntos",
        "mapas", lambda m: m["ceguera_rebarajado"].__setitem__("n", 61))

    # --- 9 y 10. Formato ----------------------------------------------
    txt("9 · una tilde se convierte en bytes crudos",
        "datos", "Perímetro urbano", "PerÃ­metro urbano")
    obj("10 · un flotante pasa de los 10 decimales declarados",
        "datos", lambda d: d["m1"].__setitem__("factor_lambda", 4.21101234567891))
    obj("10 · se cuela un NaN en una curva",
        "datos", lambda d: d["m8"]["cells"]["k_obs"].__setitem__(
            50, float("nan")))

    # --- 15. La animación de K y g ---------------------------------------
    def pz(d, nm="redwood"):
        return d["patrones"][nm]
    obj("15 · una coordenada de la animación se mueve", "kanillo",
        lambda d: pz(d)["x"].__setitem__(4, 0.4171717171))
    obj("15 · la animación cambia de ventana", "kanillo",
        lambda d: pz(d, "cells").__setitem__("ventana", [0, 0, 1, 1.1717171717]))
    obj("15 · un nodo de la K con peso cambia", "kanillo",
        lambda d: pz(d)["k_traslacion"].__setitem__(40, 0.0717171717))
    obj("15 · la K sin peso se publica como la corregida", "kanillo",
        lambda d: pz(d, "japanesepines").__setitem__("k_sin", list(pz(d, "japanesepines")["k_traslacion"])))
    obj("15 · los empates de un nodo se pierden", "kanillo",
        lambda d: pz(d, "japanesepines")["empates"].__setitem__(4, 0))
    obj("15 · la K de Kest de un nodo cambia", "kanillo",
        lambda d: pz(d)["kest_traslacion"].__setitem__(30, 0.0317171717))
    obj("15 · lo que se aparta del capítulo se publica a cero", "kanillo",
        lambda d: pz(d, "cells").__setitem__("dif_publicada_sin_empates", 0.0))
    obj("15 · el mayor peso cambia", "kanillo",
        lambda d: pz(d).__setitem__("peso_max", 1.4171717171))
    obj("15 · un punto gana un vecino en su disco", "kanillo",
        lambda d: pz(d)["cuentas"][4]["disco"].__setitem__(31, 13))
    obj("15 · un punto gana un vecino en su anillo", "kanillo",
        lambda d: pz(d, "cells")["cuentas"][2]["anillo"].__setitem__(5, 7))
    obj("15 · los vecinos con peso de un punto cambian", "kanillo",
        lambda d: pz(d, "japanesepines")["cuentas"][3]["disco_peso"].__setitem__(9, 3.1717171717))
    obj("15 · el anillo se publica más ancho", "kanillo",
        lambda d: d["meta"].__setitem__("h_anillo", 0.0171717171))
    obj("15 · la rejilla de r se corre", "kanillo",
        lambda d: d["meta"]["r"].__setitem__(10, 0.0261717171))
    obj("15 · el r en que g vuelve a 1 del resumen no es el del capítulo", "kresumen",
        lambda d: d.__setitem__("secuoyas_r_g_vuelve", 0.1475))
    obj("15 · K/πr² del resumen cambia", "kresumen",
        lambda d: d.__setitem__("secuoyas_k_razon_g_vuelve", 1.7171717171))
    obj("15 · K/πr² del final del barrido cambia", "kresumen",
        lambda d: d.__setitem__("secuoyas_k_razon_final", 1.0171717171))
    obj("15 · el cociente sin corregir / corregida cambia", "kresumen",
        lambda d: d.__setitem__("secuoyas_sin_sobre_con_final", 0.8717171717))
    obj("15 · el anillo del resumen se publica más estrecho", "kresumen",
        lambda d: d.__setitem__("h_anillo", 0.005))

    # --- 16. Lo que se ve en cada mapa (2026-11-02) ----------------------
    # La descripción larga de los mapas de sedes dice DÓNDE se apiñan; una
    # zona cambiada de sitio no mueve ninguna cifra de la prosa.
    obj("16 · la zona más densa del urbano gana sedes", "datos",
        lambda d: d["visto"]["urbano"]["n"].__setitem__(0, 265))
    obj("16 · dos zonas del urbano cambian de nombre entre sí", "datos",
        lambda d: d["visto"]["urbano"]["zona"].__setitem__(
            slice(0, 2), d["visto"]["urbano"]["zona"][1::-1]))
    obj("16 · la densidad de una zona del urbano se corre", "datos",
        lambda d: d["visto"]["urbano"]["dens_km2"].__setitem__(2, 6.9171717171))
    obj("16 · el área de una zona del D.C. se corre", "datos",
        lambda d: d["visto"]["dc"]["area_km2"].__setitem__(1, 506.8348660982))
    obj("16 · la franja norte del D.C. pierde sedes", "datos",
        lambda d: d["visto"]["dc"]["franja_n"].__setitem__(0, 2071))
    obj("16 · las franjas del D.C. cambian de orden", "datos",
        lambda d: d["visto"]["dc"]["franja"].reverse())
    obj("16 · el claro más grande del urbano se agranda", "datos",
        lambda d: d["visto"]["urbano"]["claros_radio_km"].__setitem__(0, 3.4171717171))
    obj("16 · un claro del urbano cambia de zona", "datos",
        lambda d: d["visto"]["urbano"]["claros_zona"].__setitem__(2, "centro"))

    # --- Los rojos de la auditoría R2 (2026-10-27), y cómo volverían ----
    # Cada uno imita la vuelta atrás del arreglo: si el precálculo volviera
    # a publicar lo de antes, el auditor tiene que ponerse en rojo. Los dos
    # que copian un campo en otro (la línea y la banda) rompen a propósito
    # la regla de los valores con matrícula: lo que se prueba es justo que
    # el valor viejo, que sigue en el archivo, ya no pase.
    def media_comun(d):
        h = d["m2"]["urbana_hist"]
        h["teorico"] = list(h["teorico_media_comun"])
    obj("12 · la línea de cuadrantes vuelve a ser una Poisson de media común (V02)",
        "datos", media_comun)
    obj("2 · la cola de cuadrantes cuenta una celda de más (V02)",
        "datos", lambda d: d["m2"]["urbana_hist"]["cola"].__setitem__("celdas", 71))

    def banda_minmax(d):
        e = d["m11"]["japanesepines"]
        e["lo95"], e["hi95"] = list(e["lo"]), list(e["hi"])
    obj("4 · la banda dibujada vuelve al mínimo y el máximo (V01)", "datos", banda_minmax)
    obj("4 · los pinos vuelven a «no se sale» (V01)",
        "datos", lambda d: d["m11"]["japanesepines"].__setitem__("sale", 0))
    obj("2 · las parejas de la rejilla fina de las secuoyas cambian (V05)",
        "datos", lambda d: d["m6"]["redwood_fina"].__setitem__("parejas", 1717))
    obj("3 · el p de Monte Carlo de 20×20 queda por debajo del asintótico (V05)",
        "datos", lambda d: d["m6"]["redwood_fina"].__setitem__("p_mc", 0.0001717171))
    obj("2 · «una vez de cada» de la 2×2 de las secuoyas cambia",
        "datos", lambda d: d["m6"]["redwood_gruesa"].__setitem__("una_de_cada", 71))

    # --- R1b (2026-12-27): una inyección por guarda nueva -------------
    def pon(nombre, ruta, valor, archivo="datos"):
        def fn(d):
            for k in ruta[:-1]:
                d = d[k]
            d[ruta[-1]] = valor
        obj("R1b · " + nombre, archivo, fn)
    pon("plot() deja de dibujar las mismas sedes", ["m1", "plot_rechazados"], 93)
    pon("los sitios vuelven a ser las repeticiones", ["m7", "duplicados", "sitios"], 43)
    pon("distmap() sale sano sin decirlo", ["m7", "control_distmap", "visto"], 0.7071717)
    pon("las parejas reales cambian", ["m10", "frontera", "a_rmax", "reales"], 13131)
    pon("las parejas añadidas cambian", ["m10", "frontera", "a_1km", "anadidas"], 4717)
    pon("la suma de pesos deja de salir de K", ["m10", "frontera", "a_rmax", "ponderadas"], 1471717.5)
    pon("el perímetro junto al límite cambia", ["m10", "frontera", "pct_perimetro_en_limite"], 31.31)
    pon("la F sin corregir se va al otro lado", ["m10", "sin_corregir_csr", "f"], 0.4317)
    pon("el peso de la corrección de borde cambia", ["m10", "borde_formula", "peso_equivalente"], 3.1717)
    pon("el átomo aparece pidiendo las dos", ["m10", "k_cero_juntas"], 6839.09)
    pon("el Thomas cruza el 1", ["m9", "thomas", "g"], [4.443, 2.626, 0.9717])
    pon("la g donde no hay parejas vuelve a cero", ["m9", "redwood", "sin_parejas", "g_min"], 0.0)
    pon("una simulación alcanza el tramo", ["m9", "bogota", "tramo", "sim_media_max"], 1.1717)
    pon("el último nodo sale de la banda", ["m9", "bogota", "tramo", "sim_ultimo_max"], 1.0017)
    pon("un p de Monte Carlo cambia", ["m6", "redwood", "p_mc"],
        [0.0177, 0.0077, 0.0007, 0.0001, 0.0008, 0.0001, 0.0001, 0.0001, 0.0009, 0.0024])
    pon("el DCLF vuelve a compararse con la media", ["m11", "test_global", "referencia"], "mean")
    pon("a nivel fijo estrecha en todas las semillas", ["m11", "semillas", "estrecha"], 21)
    pon("una semilla no ensancha la banda por defecto", ["m11", "semillas", "veces_defecto_min"], 0.9717)
    pon("la curva de borde se alarga donde no hay centros",
        ["m10", "correcciones", 1, "k", 100], 127345000)

    # --- R2 (gráficas): una inyección por guarda nueva -----------------
    def fig(nombre, ruta, fn, archivo="datos"):
        def romper(d):
            for k in ruta[:-1]:
                d = d[k]
            d[ruta[-1]] = fn(d[ruta[-1]])
        obj("R2 · " + nombre, archivo, romper)

    def suma(x, i=0, q=0.0717):
        return x[:i] + [x[i] + q] + x[i + 1:]
    fig("un régimen deja de ser el de la tabla", ["m3", "japanesepines", "regimen"], lambda v: "regular")
    fig("un tramo de la figura de regímenes cambia", ["fig", "regimenes", "redwood", "conteo"], lambda v: suma(v, 2, 3))
    fig("la curva de CSR de los regímenes cambia", ["fig", "regimenes", "csr_pct"], lambda v: suma(v, 3, 0.71))
    fig("se pierden sedes fuera del eje", ["fig", "regimenes", "bogota", "fuera"], lambda v: v - 1)
    fig("la R de una realización de CSR cambia", ["fig", "csr", "realizaciones", 2, "clark_evans"], lambda v: v + 0.0717)
    fig("una realización pierde un punto", ["fig", "csr", "realizaciones", 4, "x"], lambda v: v[:-1])
    fig("el conteo de una celda cambia", ["fig", "rejilla", "por_nx", 6, "obs"], lambda v: suma(v, 20, 1))
    fig("la esperanza de una celda cambia", ["fig", "rejilla", "por_nx", 6, "esp"], lambda v: suma(v, 30, 0.71))
    fig("el residuo de una celda cambia", ["fig", "rejilla", "por_nx", 3, "res"], lambda v: suma(v, 5, 0.31))
    fig("el χ² de una rejilla de la figura cambia", ["fig", "rejilla", "por_nx", 1, "chi2"], lambda v: v + 0.71)
    fig("un valor crítico cambia", ["fig", "critico", "redwood", "crit_sup"], lambda v: suma(v, 1, 1.7))
    fig("un segmento de G apunta a otro punto", ["fig", "gf", "redwood", "vecino"],
        lambda v: [v[0] % 62 + 1] + v[1:])
    fig("la distancia de un sitio de F cambia", ["fig", "gf", "cells", "d_f"], lambda v: suma(v, 7, 0.0171))
    fig("la escalera de G cambia", ["fig", "gf", "cells", "g_k"], lambda v: suma(v, 40, 3))
    fig("la L − r observada de la envolvente cambia", ["fig", "lmr", "redwood", "obs"], lambda v: suma(v, 50, 0.0071))
    fig("la banda en L − r cambia", ["fig", "lmr", "bogota", "hi95"], lambda v: suma(v, 70, 7.1))
    fig("transformar la banda cambiaría el veredicto", ["fig", "lmr", "redwood", "nodos_cambian"], lambda v: 3)
    fig("el L − r de la prosa del módulo 10 cambia", ["fig", "borde_l", "sin"], lambda v: v + 71)
    fig("se salen otras tantas con 999", ["fig", "envolvente", "bandas", 3, "fuera"], lambda v: v - 7)
    fig("una banda acumulada cambia", ["fig", "envolvente", "bandas", 1, "hi"], lambda v: suma(v, 12, 0.0071))
    fig("la resaltada deja de salirse", ["fig", "envolvente", "sims"],
        lambda v: v[:13] + [[0.0] * len(v[13])] + v[14:])
    fig("la observada de la formación cambia", ["fig", "envolvente", "obs"], lambda v: suma(v, 9, 0.0171))
    fig("el peso de traslación cambia", ["fig", "pesos", "peso_traslacion"], lambda v: v + 0.0717)
    fig("el peso isótropo cambia", ["fig", "pesos", "desde_i", "iso", "peso"], lambda v: v + 0.0717)
    fig("el peso de borde cambia", ["fig", "pesos", "desde_j", "peso_borde"], lambda v: v + 0.0717)
    fig("los centros a r = d cambian", ["fig", "pesos", "m_r"], lambda v: v + 1)
    fig("una cifra de la rejilla cae en otra celda", ["fig", "rejilla", "por_nx", 6, "rx"], lambda v: suma(v, 30, 2500))
    fig("cambian los vecinos recíprocos", ["fig", "gf", "redwood", "trazos"], lambda v: v + 7)
    fig("la banda deja fuera otras tantas en un r", ["fig", "envolvente", "bandas", 0, "en_un_r"], lambda v: v - 1)
    fig("un canónico pierde su contorno", ["cells"], lambda v: {k: z for k, z in v.items() if k != "ventana"}, "mapas")
    fig("la barra de 5 km mide otra cosa", ["patron_dc", "escala"],
        lambda v: [[v[0][0], v[0][1], v[0][2] + 171, v[0][3]]] + v[1:], "mapas")

    fig("la barra se sale del encuadre", ["patron_urbano", "escala"],
        lambda v: [[x - 700 if i % 2 == 0 else x for i, x in enumerate(t)] for t in v], "mapas")

    # --- R4: las cifras de las fuentes -------------------------------
    obj("R4 · la tasa de rechazo con n libre se aleja de la medida",
        "datos", lambda d: d["m11"]["nivel"].__setitem__("libre_pct", 1.1717))
    obj("R4 · la tasa de rechazo con n fijo se aleja de la medida",
        "datos", lambda d: d["m11"]["nivel"].__setitem__("fijo_pct", 8.1717))
    obj("R4 · el error de Monte Carlo publicado cambia",
        "datos", lambda d: d["m11"]["nivel"].__setitem__("ee_fijo_pct", 0.0717171))
    obj("R4 · la diferencia en errores cambia",
        "datos", lambda d: d["m11"]["nivel"].__setitem__("dif_en_ee", 7.1717))
    obj("R4 · el área de swedishpines en m² cambia",
        "datos", lambda d: d["m3"]["swedishpines"].__setitem__("area_m2", 9600))
    obj("R4 · el tope de r por número de puntos cambia",
        "datos", lambda d: d["m8"]["tope"].__setitem__("r_max", 0.21717))
    obj("R4 · el ancho de g en las secuoyas cambia",
        "datos", lambda d: d["m9"]["ancho"].__setitem__("redwood", 0.0317171))
    obj("R4 · el ancho de g en Bogotá cambia",
        "datos", lambda d: d["m9"]["ancho"].__setitem__("bogota_m", 71.717))
    obj("R4 · hasta dónde mezcla g en r = 0 cambia en las secuoyas",
        "datos", lambda d: d["m9"]["ancho"].__setitem__("redwood_cero", 0.0190501))
    obj("R4 · hasta dónde mezcla g en r = 0 cambia en Bogotá",
        "datos", lambda d: d["m9"]["ancho"].__setitem__("bogota_cero_m", 717.17))
    obj("R4 · la R de Clark-Evans sin duplicados cambia",
        "datos", lambda d: d["m7"]["duplicados"].__setitem__("clark_evans_sin", 0.81717))

    # --- R3: sesgo de borde deducido, g cruda y extracto ---------------
    obj("R3 · la media deducida sin corregir deja de ser la de la fórmula",
        "datos", lambda d: d["m10"]["sesgo_teorico"]["esperada"].__setitem__(1, 0.1717171717))
    obj("R3 · la pérdida por el borde cambia",
        "datos", lambda d: d["m10"]["sesgo_teorico"]["perdida_pct"].__setitem__(1, 41.3131313131))
    obj("R3 · la media simulada publicada se aleja de la fórmula",
        "datos", lambda d: d["m10"]["sesgo_teorico"]["simulada"].__setitem__(1, 0.1517171717))
    obj("R3 · el máximo de la g cruda cambia",
        "datos", lambda d: d["m9"]["redwood_cruda"].__setitem__("g_max", 6.1717171717))
    obj("R3 · el máximo de la g cruda corregida cambia",
        "datos", lambda d: d["m9"]["redwood_cruda"].__setitem__("g_max_corregida", 7.3131313131))
    obj("R3 · el tamaño publicado de un archivo del extracto cambia",
        "datos", lambda d: d["extracto"]["urbana"].__setitem__("kb", 413))
    obj("R3 · las filas del CSV de regímenes cambian",
        "datos", lambda d: d["extracto"]["regimenes"].__setitem__("filas", 241))
    obj("R3 · la licencia de las sedes deja de ser la de procedencia",
        "datos", lambda d: d["extracto"]["procedencia"]["sedes"].__setitem__("licencia", "CC0"))

    return D


def main() -> int:
    return arnes("prueba_auditor_cap4.py — el arnés de inyección del capítulo 4",
                 PY, AUDITOR, SALIDAS, ARCHIVOS, defectos(),
                 "genera_cap4.R, genera_soluciones.R 4 y genera_cap4_kanillo2d.R")


if __name__ == "__main__":
    sys.exit(main())
