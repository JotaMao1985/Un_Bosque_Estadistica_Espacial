#!/usr/bin/env python3
"""
audita_cap3.py — auditoría independiente del precálculo del capítulo 3 (T2.4b)

Material de Estadística Espacial 2026-II (20929).

NO comprueba que los JSON existan: comprueba que sus NÚMEROS sean ciertos,
por caminos que no pasan por R.

POR QUÉ EN PYTHON, otra vez. Es la lección de A.10: un control que comparte
el entorno con lo que audita no es independiente. Aquí el intérprete es
otro y, sobre todo, **las bibliotecas que deciden los resultados son
otras**:

  · las clases las calcula `mapclassify`, no `classInt`;
  · el daltonismo se recalcula con las matrices de Machado escritas AQUÍ
    en numpy, no con `colorspace`;
  · las áreas de los cartogramas salen de shapely, no de GEOS vía sf
    (bueno: GEOS es el mismo — declarado abajo con salta());
  · la escalera ecológica se reconstruye con pandas desde el CSV crudo de
    130 MB, sin tocar ningún agregado que R haya escrito.

Y ESTE CAPÍTULO TIENE UN FRENTE QUE NINGUNO ANTERIOR TENÍA: la
clasificación. El anexo A.2 dejó dicho que `classInt` y `mapclassify` NO
dan las mismas clases por cuantiles —uno cierra [a,b) y el otro (a,b]— y
que Fisher-Jenks sí coincide. Aquí eso no puede tratarse como un fallo ni
como una excusa: la discrepancia de cuantiles se comprueba que sea
EXACTAMENTE la esperada —misma causa, mismos empates— y Fisher se exige
idéntico. Una discrepancia declarada es material didáctico; una sin
explicar es un fallo.

HASTA DÓNDE LLEGA LA INDEPENDENCIA, DECLARADO Y NO INSINUADO
  · TOTAL para la clasificación, el daltonismo, la escalera ecológica, el
    gerrymandering y toda la aritmética de agregación.
  · PARCIAL para las áreas: GEOS es el MISMO motor en los dos lados
    (shapely y sf lo llaman igual). Ahí esto verifica el ANÁLISIS de lo
    que GEOS devolvió, no que GEOS acierte. Declarado con salta().
  · NULA para `cartogram_cont`: es un ajuste iterativo del paquete de R y
    no hay segunda implementación. Lo que sí se comprueba es su
    propiedad —que NO alcanza la proporcionalidad exacta— y que la cifra
    publicada corresponda a la geometría publicada.

CINCO FRENTES
  1. R <-> PYTHON. Recalcula desde las fuentes primarias.
  2. COHERENCIA INTERNA. Que las relaciones que el capítulo afirma se
     sostengan, y que ninguna bandera se crea a sí misma.
  3. PROPIEDADES EXACTAS. Los dos cartogramas propios y el reparto del
     hexbin tienen un valor teórico; se exige, no se estima.
  4. LOS MAPAS. Caja, cuantización, presupuesto, capas y superpuestos.
  5. FORMATO. JSON válido, tildes intactas, sin NaN, redondeo declarado.

Uso:  python3 precalculo/audita_cap3.py     (desde `Estadistica espacial/`)
Con el intérprete de geo_env; `audita_todo.sh` ya lo hace.
Devuelve 1 si algo falla.

CAP3_DATOS, CAP3_MAPAS y CAP3_SOLUCIONES permiten apuntar a copias con
defectos inyectados: es lo que hace `prueba_auditor_cap3.py`. Los archivos
publicados no se tocan nunca.

LOS RÓTULOS TIENEN PRESUPUESTO: 57 CARACTERES, PREFIJO INCLUIDO.
`Auditoria.cierto()` rellena el rótulo hasta 58 antes del detalle, así que
uno de 58 o más queda pegado a su detalle por un solo espacio y
`prueba_auditor_base.py` —que lee este informe con una expresión regular
para saber qué comprobaciones se han visto fallar— no puede separarlos.
El detalle cambia entre la pasada limpia y la rota, así que la
comprobación deja de contarse como cubierta AUNQUE HAYA FALLADO. No rompe
nada que se vea: corrompe el recuento de cobertura, en silencio.

Este archivo llegó a tener 12 rótulos pasados —el que menos de los
cuatro—. Se acortaron el 2026-08-24 moviendo el matiz al DETALLE, que no
paga presupuesto («conserva topología» se lee mejor al lado del `corr =
0.98…` que lo sostiene), o al comentario cuando era una referencia interna
(«la causa de A.2»). Seis quedan entre 55 y 57: al añadir o renombrar
cualquier cosa aquí, medir.
"""
from __future__ import annotations

import hashlib
import inspect
import json
import math
import pathlib
import sys
import warnings

warnings.filterwarnings("ignore")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from audita_base import (Auditoria, audita_geomapa, carga as _carga,
                         decimales, sin_nan)

import numpy as np
import pandas as pd

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PRECALCULO = RAIZ / "precalculo"
SALIDAS = PRECALCULO / "salidas"
PROCESADO = RAIZ / "datos" / "procesado"
CRUDO = RAIZ / "datos" / "crudo"


def carga(var: str, nombre: str):
    return _carga(var, nombre, SALIDAS)


# =====================================================================
# El daltonismo POR EL CAMINO PROPIO
#
# Las matrices de Machado, Oliveira & Fernandes (2009) para dicromacia
# completa, transcritas del artículo. `geo_cvd()` las toma de
# `colorspace`; aquí se escriben a mano, así que si el paquete cambiara
# de valores o R los leyera del índice equivocado —que es justo el error
# que casi se comete: la lista va de "0" a "10" y `[["11"]]` es NULL—
# esto no coincidiría.
# =====================================================================
M_CVD = {
    "deuteranopia": np.array([[0.367322, 0.860646, -0.227968],
                              [0.280085, 0.672501,  0.047413],
                              [-0.011820, 0.042940, 0.968881]]),
    "protanopia":   np.array([[0.152286, 1.052583, -0.204868],
                              [0.114503, 0.786281,  0.099216],
                              [-0.003882, -0.048116, 1.051998]]),
    "tritanopia":   np.array([[1.255528, -0.076749, -0.178779],
                              [-0.078411, 0.930809,  0.147602],
                              [0.004733, 0.691367,  0.303900]]),
}


def _lineal(u):
    return np.where(u <= 0.04045, u / 12.92, ((u + 0.055) / 1.055) ** 2.4)


def _gamma(u):
    return np.where(u <= 0.0031308, u * 12.92, 1.055 * np.power(u, 1 / 2.4) - 0.055)


def hex_a_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


def cvd(hexes, tipo):
    rgb = np.array([hex_a_rgb(h) for h in hexes])
    out = _lineal(rgb) @ M_CVD[tipo].T
    out = _gamma(np.clip(out, 0, 1))
    out = np.clip(out, 0, 1)
    return ["#%02X%02X%02X" % tuple(int(round(c * 255)) for c in fila) for fila in out]


def srgb_a_lab(hexes):
    """sRGB -> CIELAB con blanco D65, escrito aquí y no importado."""
    rgb = np.array([hex_a_rgb(h) for h in hexes])
    lin = _lineal(rgb)
    M = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = lin @ M.T
    blanco = np.array([0.95047, 1.00000, 1.08883])
    t = xyz / blanco
    d = 6 / 29
    f = np.where(t > d ** 3, np.cbrt(t), t / (3 * d ** 2) + 4 / 29)
    L = 116 * f[:, 1] - 16
    a = 500 * (f[:, 0] - f[:, 1])
    b = 200 * (f[:, 1] - f[:, 2])
    return np.column_stack([L, a, b])


# La tolerancia de CIELAB, RECALIBRADA Y DECLARADA (no aflojada a ojo).
#
# Este CIELAB y el de `colorspace` son dos implementaciones distintas del
# mismo estándar, y el estándar admite más de un redondeo del blanco de
# referencia D65. Medido sobre las siete paletas del capítulo, la
# discrepancia máxima es de 3,3e-3 unidades de dE.
#
# 1e-4 —la tolerancia de las demás familias— hacía fallar 30
# comprobaciones correctas, y una comprobación demasiado estricta miente
# igual que una permisiva. 1e-2 deja pasar el redondeo del blanco y sigue
# estando DOS ÓRDENES DE MAGNITUD por debajo del umbral perceptible
# (~1 dE), así que cualquier error con significado didáctico —un color
# mal simulado, una paleta cambiada, una caída mal calculada— se sigue
# viendo. El arnés lo comprueba inyectando justamente eso.
TOL_LAB = 1e-2
# Módulo 9: la holgura que se añade a los cuatro errores al comparar las particiones contiguas de R con las del
# muestreador de aquí. Los dos crecen regiones desde semillas, pero no con el mismo orden de turnos ni de frontera.
HOL_R = 0.005
HOL_PARTES = 0.75      # puntos de porcentaje


def dmin_lab(hexes):
    """Mínimo entre clases CONTIGUAS, en el orden dado. Ya no es la medida del
    módulo 5 —depende del orden de la leyenda—; sirve para comprobar el
    recorrido de Set1 en sus 120 órdenes."""
    lab = srgb_a_lab(hexes)
    if len(lab) < 2:
        return float("nan")
    return float(np.min(np.sqrt(((lab[1:] - lab[:-1]) ** 2).sum(axis=1))))


def par_lab(hexes, gris=False):
    """(distancia, i, j) del par de clases más parecido, todas contra todas,
    con índices desde 1 como en R. En gris solo cuenta L*: |ΔL*|."""
    lab = srgb_a_lab(hexes)
    if gris:
        lab = lab[:, :1]
    mejor = (float("inf"), 0, 0)
    for i in range(len(lab)):
        for j in range(i + 1, len(lab)):
            d = float(np.sqrt(((lab[i] - lab[j]) ** 2).sum()))
            if d < mejor[0]:
                mejor = (d, i + 1, j + 1)
    return mejor


def dpar_lab(hexes, gris=False):
    """La medida del módulo 5: la distancia entre las dos clases más parecidas."""
    return par_lab(hexes, gris)[0]


def enumera_trazados(lado, n_dist, por_dist):
    """Todos los trazados contiguos (vecindad de torre) de una rejilla lado×lado en n_dist distritos
    de por_dist casillas, con los distritos numerados 1..n_dist por su primera casilla.

    No repite el método de `genera_cap3.R`, que crece cada distrito casilla a casilla: aquí se
    filtran por conexión todas las combinaciones de por_dist casillas y se cubre la rejilla con las
    que no se pisan, tomando siempre la que contiene a la primera casilla libre."""
    from itertools import combinations
    n = lado * lado

    def vecinos(i):
        f, c = divmod(i, lado)
        return [j for j, ok in ((i - lado, f > 0), (i + lado, f < lado - 1),
                                (i - 1, c > 0), (i + 1, c < lado - 1)) if ok]

    def conexa(cs):
        dentro = set(cs)
        visto, pila = {cs[0]}, [cs[0]]
        while pila:
            for j in vecinos(pila.pop()):
                if j in dentro and j not in visto:
                    visto.add(j)
                    pila.append(j)
        return len(visto) == len(cs)

    por_primera: dict[int, list[tuple[int, tuple[int, ...]]]] = {}
    for cs in combinations(range(n), por_dist):
        if conexa(cs):
            por_primera.setdefault(cs[0], []).append((sum(1 << i for i in cs), cs))
    lleno = (1 << n) - 1
    salida: list[tuple[int, ...]] = []

    def cubre(usadas, elegidas):
        if usadas == lleno:
            z = [0] * n
            for d, cs in enumerate(elegidas, 1):
                for i in cs:
                    z[i] = d
            salida.append(tuple(z))
            return
        libre = next(i for i in range(n) if not usadas >> i & 1)
        for mascara, cs in por_primera.get(libre, []):
            if not usadas & mascara:
                cubre(usadas | mascara, elegidas + [cs])

    cubre(0, [])
    assert all(max(z) == n_dist for z in salida)
    return salida


# =====================================================================
def main() -> int:
    a = Auditoria("Precálculo del capítulo 3 verificado")
    D, p_datos = carga("CAP3_DATOS", "cap3_datos.json")
    M, p_mapas = carga("CAP3_MAPAS", "cap3_mapas.json")
    S, p_sol = carga("CAP3_SOLUCIONES", "cap3_soluciones.json")
    print(f"Auditando:\n  {p_datos}\n  {p_mapas}\n  {p_sol}\n")

    # -----------------------------------------------------------------
    a.titulo("Fuentes: los conteos que todo lo demás supone")
    mun = pd.read_csv(PROCESADO / "municipios_llave.csv", dtype={"divipola": str})
    a.igual(len(mun), D["fuente"]["n_municipios"], "municipios de la capa")
    a.igual(len(mun), 1122, "y son los 1 122 oficiales")
    a.igual(mun["divipola"].nunique(), 1122, "sin códigos DIVIPOLA repetidos")

    print("\n  leyendo los microdatos crudos (130 MB)...")
    s11 = pd.read_csv(
        CRUDO / "saber11_20224.csv",
        usecols=["estu_estadoinvestigacion", "cole_cod_mcpio_ubicacion",
                 "fami_educacionmadre", "fami_estratovivienda", "punt_global"],
        dtype={"cole_cod_mcpio_ubicacion": "Int64"}, low_memory=False)
    s11 = s11[s11["estu_estadoinvestigacion"] == "PUBLICAR"].copy()
    a.igual(len(s11), D["fuente"]["n_publicable"], "registros publicables de Saber 11")

    EDU = {"Ninguno": 0, "Primaria incompleta": 1, "Primaria completa": 2,
           "Secundaria (Bachillerato) incompleta": 3,
           "Secundaria (Bachillerato) completa": 4,
           "Técnica o tecnológica incompleta": 5, "Técnica o tecnológica completa": 6,
           "Educación profesional incompleta": 7, "Educación profesional completa": 8,
           "Postgrado": 9}
    s11["edu_madre"] = s11["fami_educacionmadre"].map(EDU)
    s11["divipola"] = s11["cole_cod_mcpio_ubicacion"].map(
        lambda x: None if pd.isna(x) else f"{int(x):05d}")
    s11["estrato"] = s11["fami_estratovivienda"].str.extract(r"^Estrato (\d)$")[0].astype("float")

    # La guarda de codificación: aquí se comprueba la HUELLA DE LA
    # CORRUPCIÓN, no la presencia de la cadena buena. Buscar «Bogotá» y
    # encontrarlo no prueba nada porque aparece mil veces; lo que prueba
    # algo es que NO aparezca ninguna secuencia mal decodificada.
    cats = s11["fami_educacionmadre"].dropna().unique().tolist()
    huella = [c for c in cats if "Ã" in c or "<U+" in c or "�" in c]
    a.cierto(not huella, "ninguna categoría con la huella de mala codificación",
             f"{len(cats)} categorías" + (f" · SOSPECHOSAS: {huella}" if huella else ""))
    n_tilde = int(s11["fami_educacionmadre"].isin([
        "Técnica o tecnológica incompleta", "Técnica o tecnológica completa",
        "Educación profesional incompleta", "Educación profesional completa"]).sum())
    a.igual(n_tilde, D["fuente"]["n_acentuados"], "registros en categorías acentuadas")

    # -----------------------------------------------------------------
    a.titulo("Módulos 1, 3 y 4 · la clasificación, con mapclassify")
    import mapclassify as mc

    des = mun["desercion"].dropna().to_numpy()
    a.igual(len(des), D["m1"]["n_con_dato"], "municipios con dato de deserción")
    a.igual(float(np.mean(des)), D["m1"]["desercion"]["media"], "deserción media", tol=1e-6)
    a.igual(float(np.std(des, ddof=1)), D["m1"]["desercion"]["sd"], "deserción sd", tol=1e-6)
    a.igual(float(np.median(des)), D["m1"]["desercion"]["mediana"], "deserción mediana", tol=1e-6)
    a.igual(float(np.max(des)), D["m1"]["desercion"]["max"], "deserción máxima", tol=1e-6)

    # El barrido del módulo 1: se recuenta cuántas configuraciones hay y
    # se recalcula el nº de mapas DISTINTOS con las clases de Python.
    # Ojo: el número de particiones distintas NO tiene por qué coincidir
    # entre R y Python (los cuantiles difieren, A.2), así que lo que se
    # exige es la CUENTA de configuraciones y que el porcentaje publicado
    # sea coherente con sus propios dos números.
    a.igual(D["m1"]["n_configuraciones"], 5 * 7, "configuraciones = 5 esquemas x 7 valores de k")
    a.igual(D["m1"]["pct_distintos"],
            100 * D["m1"]["n_mapas_distintos"] / D["m1"]["n_configuraciones"],
            "el % de mapas distintos cuadra con sus dos números", tol=1e-6)
    a.cierto(D["m1"]["n_mapas_distintos"] <= D["m1"]["n_configuraciones"],
             "no hay más mapas distintos que configuraciones",
             f"{D['m1']['n_mapas_distintos']} de {D['m1']['n_configuraciones']}")

    # k ES LO QUE SE PIDE, NO LO QUE SALE (2026-10-27). Aquí había un recuento de «clases vacías»
    # que terminaba en `vacias_py >= 0`, que no puede fallar; y R publicaba 7, las siete de
    # Head/tails, que no tienen ninguna clase vacía: salen con 2 clases y `geo_cortes` rellenaba con
    # ceros hasta k. R publica ahora las 35 configuraciones con las clases que SALEN, y aquí se
    # recuentan las dos cosas por separado: cuántas no dan las k pedidas y cuántas dejan de verdad
    # una clase sin municipios.
    M1 = D["m1"]
    rej = M1["rejilla"]
    a.igual(len(rej), M1["n_configuraciones"], "la rejilla trae todas las configuraciones")
    a.cierto(all(len(r["tam"]) == r["n_clases"] for r in rej),
             "cada configuración, una cifra por clase que sale")
    a.cierto(all(sum(r["tam"]) == M1["n_con_dato"] for r in rej),
             "y reparte todos los municipios con dato")
    otro = [r for r in rej if r["n_clases"] != r["k"]]
    a.igual(len(otro), M1["n_k_no_respetado"], "configuraciones que no dan las k pedidas")
    a.igual(sum(1 for r in rej if 0 in r["tam"]), M1["n_con_clase_vacia"],
            "configuraciones con una clase vacía, recontadas")
    kno = {e["esquema"]: e for e in M1["k_no_respetado"]}
    a.cierto(sorted(kno) == sorted({r["esquema"] for r in otro}),
             "los esquemas que no respetan k", str(sorted(kno)))
    for e, d in kno.items():
        a.cierto(d["salen"] == sorted({r["n_clases"] for r in rej if r["esquema"] == e})
                 and d["ks"] == [r["k"] for r in otro if r["esquema"] == e],
                 f"{e}: las clases que salen, recontadas", f"salen {d['salen']}")
    # De dónde salen las particiones repetidas: cada esquema, las distintas que deja. Con los que
    # respetan k ninguna se puede repetir (dos k dan dos números de clases); los otros dos se
    # recuentan por sus tamaños.
    dist = {d["esquema"]: d["n_distintos"] for d in M1["distintos_por_esquema"]}
    for e, nd in dist.items():
        a.igual(len({tuple(r["tam"]) for r in rej if r["esquema"] == e}), nd,
                f"{e}: particiones distintas, recontadas")
    a.igual(sum(dist.values()), M1["n_mapas_distintos"], "y entre todas, los mapas distintos")
    resp = [e for e in dist if e not in kno]
    a.igual(sum(dist[e] for e in resp), M1["n_distintos_respetan_k"],
            "las distintas de los esquemas que respetan k")
    a.igual(sum(1 for r in rej if r["esquema"] in resp), M1["n_config_respetan_k"],
            "y sus configuraciones")
    # Los tres esquemas que SÍ toman k se rehacen con mapclassify en todas las k. Intervalos iguales y
    # Fisher-Jenks tienen que dar LOS MISMOS tamaños de clase que R; Cuantiles, las mismas k clases y el
    # mismo total, con tamaños distintos por el convenio del intervalo (la discrepancia esperada de A.2).
    ks_todas = range(M1["ks"][0], M1["ks"][1] + 1)
    for est, nom in (("EqualInterval", "equal"), ("FisherJenks", "fisher"), ("Quantiles", "quantile")):
        dif = []
        for k in ks_todas:
            py = np.bincount(getattr(mc, est)(des, k=k).yb, minlength=k).tolist()
            r_ = next(r for r in rej if r["esquema"] == nom and r["k"] == k)
            if nom == "quantile":
                if r_["n_clases"] != k or len(py) != k or sum(py) != sum(r_["tam"]):
                    dif.append(k)
            elif py != r_["tam"]:
                dif.append(k)
        a.cierto(not dif, f"{nom}: los tamaños de las k de R, también en Python"
                 if nom != "quantile" else "quantile: k clases y el total, también en Python",
                 f"discrepan en k = {dif}" if dif else f"k = {M1['ks'][0]} a {M1['ks'][1]}")
    # Head/tails NO coincide entre lenguajes, y se declara como discrepancia ESPERADA, igual que la de
    # A.2: classInt se detiene cuando la cabeza pasa del 40 % (sale con 2), mapclassify sigue partiendo.
    # El capítulo usa las clases de R también en la pestaña de Python. Si algún día coinciden, esto avisa.
    ht_py = len(mc.HeadTailBreaks(des).bins)
    ht_r = kno.get("headtails", {}).get("salen", [])
    a.cierto(ht_r == [2] and ht_py > 2, "head/tails: R y Python discrepan, y se sabe",
             f"classInt {ht_r}, mapclassify {ht_py}")
    # El simulador del módulo 1 y el mapa de abajo cuentan lo mismo con k = 5.
    vd = next(c for c in M["municipios"]["capas"] if c["id"] == "desercion")["vistas"]
    for v in (vd if isinstance(vd, list) else []):
        r5 = next((r for r in rej if r["esquema"] == v["estilo"] and r["k"] == v["n"]), None)
        a.cierto(r5 is not None and r5["tam"] == v["tam"],
                 f"{v['estilo']}, k = {v['n']}: el simulador y el mapa dicen lo mismo")

    # --- SID74: el hallazgo A.2, comprobado como discrepancia ESPERADA
    nc = pd.read_csv(SALIDAS / "cap3_nc.csv")
    sid = nc["sid74"].to_numpy(dtype=float)
    a.igual(len(sid), D["m3"]["n"], "condados de nc")
    a.igual(int((sid == 0).sum()), D["m3"]["sid_resumen"]["n_ceros"], "condados con SID74 = 0")
    a.igual(float(sid.mean()), D["m3"]["sid_resumen"]["media"], "SID74 medio", tol=1e-6)

    esq = {e["esquema"]: e for e in D["m3"]["esquemas"]}

    # UNA CIFRA POR CLASE QUE SALE (2026-10-27). «sd» da seis clases sobre SID74 aunque se pidan
    # cinco, y `tam` contaba solo las cinco primeras: sumaba 98 de 100 y el gráfico apilado perdía
    # los 2 condados de la sexta. Se recuenta cada esquema desde sus propios cortes, con el convenio
    # de classInt ([a, b), el último cerrado), y lo mismo cada vista de los dos mapas desde sus clases.
    for e in D["m3"]["esquemas"]:
        c = e["cortes"]
        rec = np.bincount(np.clip(np.searchsorted(c[1:-1], sid, side="right"), 0, len(c) - 2),
                          minlength=len(c) - 1).tolist()
        a.cierto(len(e["tam"]) == len(c) - 1 and e["tam"] == rec,
                 f"SID74, {e['esquema']}: una cifra por clase, recontada", f"{e['tam']} · {rec}")
    # Las vistas pueden llegar rotas (un objeto en vez de una lista: el arnés lo inyecta, y la
    # sección de los mapas lo denuncia): aquí se recuentan solo si son lo que dicen ser, para que
    # el auditor informe en vez de morir.
    for nom, vs in (("nc_esquemas", M["nc_esquemas"]["vistas"]),
                    ("municipios", M["municipios"]["capas"][0]["vistas"])):
        if not isinstance(vs, list):
            a.salta(f"{nom}: tam recontado desde las clases", "las vistas no son una lista")
            continue
        for v in vs:
            nk = len(v["cortes"]) - 1
            rec = np.bincount([k - 1 for k in v["clase"] if k is not None], minlength=nk).tolist()
            a.cierto(v["tam"] == rec, f"{nom}, {v['estilo']}: tam recontado desde las clases",
                     f"{v['tam']} · {rec}")

    # Fisher-Jenks: la partición TIENE que ser idéntica. A.2 lo midió y
    # dejó dicho que solo cambia cómo se IMPRIME la frontera.
    fj = mc.FisherJenks(sid, k=5)
    tam_fj_py = [int((fj.yb == i).sum()) for i in range(5)]
    a.cierto(tam_fj_py == list(esq["fisher"]["tam"]),
             "Fisher-Jenks: misma partición en R y en Python",
             f"py {tam_fj_py} · R {list(esq['fisher']['tam'])}")

    # Cuantiles: la partición TIENE que diferir, y por la causa
    # declarada. Que coincidieran sería la señal de alarma: significaría
    # que uno de los dos dejó de usar su convenio.
    qq = mc.Quantiles(sid, k=5)
    tam_q_py = [int((qq.yb == i).sum()) for i in range(5)]
    tam_q_r = list(esq["quantile"]["tam"])
    a.cierto(tam_q_py != tam_q_r,
             "Cuantiles: la partición DIFIERE, como A.2 documentó",
             f"py {tam_q_py} · R {tam_q_r}")
    a.igual(sum(tam_q_py), sum(tam_q_r), "y las dos reparten los 100 condados")

    # Y la CAUSA de A.2: los empates justo en los cortes. Se recuentan.
    cortes_r = D["m3"]["cortes_cuantiles"]
    n_emp_py = int(sum((sid == c).sum() for c in cortes_r[1:-1]))
    a.igual(n_emp_py, D["m3"]["n_empatados"],
            "empates justo en los cortes de cuantiles")
    a.cierto(n_emp_py > 0, "y hay empates de verdad", f"{n_emp_py} condados")
    for e in D["m3"]["empates_en_cortes"]:
        a.igual(int((sid == e["corte"]).sum()), e["n_iguales"],
                f"empatados en el corte {e['corte']:g}")
    a.cierto(D["m3"]["convenio_r"] == "[a, b)" and D["m3"]["convenio_python"] == "(a, b]",
             "los dos convenios quedan declarados en el JSON",
             f"{D['m3']['convenio_r']} vs {D['m3']['convenio_python']}")

    # LO QUE HACE mapclassify, medido en mapclassify (D7). R publica sus cifras repitiendo la regla;
    # aquí se le preguntan al paquete. Es lo que sostiene el recuadro «son otro algoritmo».
    PR = D["m3"]["programas"]
    reparte = lambda c: np.bincount(c.yb, minlength=len(c.bins)).tolist()
    for nom, dato in (("sid", sid), ("desercion", des)):
        a.cierto(reparte(mc.Quantiles(dato, k=5)) == PR["cuantiles_derecha"][nom],
                 f"cuantiles por la derecha ({nom}): mapclassify", str(PR["cuantiles_derecha"][nom]))
        a.cierto(reparte(mc.HeadTailBreaks(dato)) == PR["headtails"][f"mapclassify_{nom}"],
                 f"head/tails de mapclassify ({nom})", str(PR["headtails"][f"mapclassify_{nom}"]))
        a.cierto(reparte(mc.StdMean(dato)) == PR["desv"][f"mapclassify_{nom}"],
                 f"StdMean de mapclassify ({nom})", str(PR["desv"][f"mapclassify_{nom}"]))
        a.igual(100.0 * float((dato > dato.mean()).mean()), PR["headtails"][f"cabeza_pct_{nom}"],
                f"la primera cabeza de head/tails ({nom})", tol=1e-6)
        a.cierto(("k" in inspect.signature(mc.StdMean.__init__).parameters) is False,
                 f"StdMean no tiene k ({nom})")
    a.cierto(list(inspect.signature(mc.StdMean.__init__).parameters["multiples"].default) == [-2, -1, 1, 2],
             "StdMean corta a una y dos desviaciones POR DEFECTO, no siempre")
    a.cierto(PR["headtails"]["classint_desercion"] == [int((des <= des.mean()).sum()), int((des > des.mean()).sum())]
             and PR["headtails"]["classint_sid"] == esq["headtails"]["tam"]
             and PR["desv"]["classint_desercion"] == next(
                 r["tam"] for r in rej if r["esquema"] == "sd" and r["k"] == 5),
             "lo que da classInt, igual en programas y en las tablas")
    a.cierto(PR["cierre"] == {"classInt": "[a, b)", "tmap": "[a, b)", "ggplot2": "(a, b]", "mapclassify": "(a, b]"},
             "el lado que cierra cada paquete", str(PR["cierre"]))

    # --- Módulo 4: la matriz de discordancia, recalculada entera
    a.titulo("Módulo 4 · cuántos municipios cambian de clase")
    dcsv = pd.read_csv(SALIDAS / "cap3_desercion.csv", dtype={"divipola": str})
    a.igual(len(dcsv), D["m4"]["n"], "municipios del CSV de deserción")
    # SOLO LOS ESQUEMAS QUE ENTREGAN k (D2, 2026-12-14). La matriz contaba a Head/tails, que con
    # classInt da 2 clases: su «clase 2» se comparaba con la 2 de 5, y en la clase 5 ponía un 0 donde
    # su clase más alta tiene 498. Nada lo miraba porque el auditor repetía la misma cuenta.
    cols = {"equal": "clase_equal", "quantile": "clase_quantile", "fisher": "clase_fisher",
            "sd": "clase_sd"}
    K4 = D["m4"]["k"]
    usados = sorted({p["a"] for p in D["m4"]["pares"]} | {p["b"] for p in D["m4"]["pares"]})
    a.cierto(usados == sorted(cols), "la matriz compara los cuatro esquemas que dan k", str(usados))
    for e, c in cols.items():
        a.cierto(sorted(dcsv[c].unique()) == list(range(1, K4 + 1)), f"{e}: entrega las {K4} clases")
    a.igual(D["m4"]["n_esquemas"], len(cols), "los esquemas de la matriz")
    # Las clases del CSV son las de R. Lo que se recalcula aquí es la
    # ARITMÉTICA sobre ellas: los porcentajes publicados por pareja.
    for par in D["m4"]["pares"]:
        pct = 100.0 * (dcsv[cols.get(par["a"], "clase_headtails")]
                       != dcsv[cols.get(par["b"], "clase_headtails")]).mean()
        a.igual(pct, par["pct_cambian"], f"cambian de clase: {par['a']} vs {par['b']}", tol=1e-6)
    pcts = [p["pct_cambian"] for p in D["m4"]["pares"]]
    a.igual(max(pcts), D["m4"]["pct_max"], "el par más discordante es el máximo", tol=1e-9)
    a.igual(min(pcts), D["m4"]["pct_min"], "el par más concordante es el mínimo", tol=1e-9)
    a.igual(len(D["m4"]["pares"]), 6, "las seis parejas de cuatro esquemas")

    cl_mat = dcsv[[cols[e] for e in cols]].to_numpy()
    est_py = cl_mat.max(axis=1) == cl_mat.min(axis=1)
    n_est_py = int(est_py.sum())
    a.igual(n_est_py, D["m4"]["n_estables"], "municipios con la misma clase en los cuatro")
    a.igual(100.0 * n_est_py / len(dcsv), D["m4"]["pct_estables"], "y su porcentaje", tol=1e-6)
    a.cierto(np.bincount(cl_mat[est_py, 0] - 1, minlength=K4).tolist() == D["m4"]["estables_por_clase"],
             "en qué clase coinciden los estables", str(D["m4"]["estables_por_clase"]))
    rango = cl_mat.max(axis=1) - cl_mat.min(axis=1)
    a.igual(int(rango.max()), D["m4"]["rango_max"], "rango máximo de clases para un mismo municipio")
    a.igual(int((rango == rango.max()).sum()), D["m4"]["n_con_rango_max"], "y cuántos lo alcanzan")
    distintas = np.array([len(set(f)) for f in cl_mat.tolist()])
    a.igual(int(distintas.max()), D["m4"]["n_clases_distintas_max"], "clases distintas para un municipio")
    a.igual(int((distintas == distintas.max()).sum()), D["m4"]["n_con_clases_distintas_max"],
            "y cuántos reciben tantas")
    mv = D["m4"]["municipio_volatil"]
    fv = dcsv[(dcsv["municipio"] == mv["municipio"]) & (dcsv["departamento"] == mv["depto"])]
    a.cierto(len(fv) == 1 and fv[list(cols.values())].iloc[0].tolist() == mv["clases"]
             and abs(float(fv["desercion"].iloc[0]) - mv["desercion"]) < 1e-9,
             "el municipio volátil y sus clases", f"{mv['municipio']}: {mv['clases']}")
    alta_py = [int((dcsv[cols[e]] == K4).sum()) for e in cols]
    a.cierto(alta_py == list(D["m4"]["n_en_clase_alta"]),
             "municipios en la clase más alta por esquema",
             f"py {alta_py} · R {list(D['m4']['n_en_clase_alta'])}")
    # Head/tails, aparte: dos clases, partidas en la media.
    h4 = D["m4"]["headtails"]
    cht = np.bincount(dcsv["clase_headtails"] - 1).tolist()
    a.cierto(cht == h4["tam"] and len(cht) == h4["n_clases"], "head/tails, aparte: sus clases", str(cht))
    a.igual(float(des.mean()), h4["corte"], "head/tails corta en la media", tol=1e-6)
    a.igual(100.0 * cht[-1] / len(dcsv), h4["pct_alta"], "head/tails: el % de su clase alta", tol=1e-6)
    # Redondear el dato también mueve clases (la pregunta 3 del quiz decía que no).
    clase_izq = lambda x, c: np.clip(np.searchsorted(c[1:-1], x, side="right"), 0, len(c) - 2)
    corta = {"equal": lambda x: np.linspace(x.min(), x.max(), K4 + 1),
             "quantile": lambda x: np.quantile(x, np.linspace(0, 1, K4 + 1))}
    for rd in D["m4"]["redondeo"]:
        # `round()` de Python y no `np.round`: es el decimal más próximo al número, como el de R;
        # numpy multiplica por 10 antes y se va al otro lado en valores como 2,65.
        x2 = np.array([round(float(t), rd["decimales"]) for t in des])
        pub = {c["esquema"]: c["n"] for c in rd["cambian"]}
        for e, f in corta.items():
            a.igual(int((clase_izq(des, f(des)) != clase_izq(x2, f(x2))).sum()), pub[e],
                    f"a {rd['decimales']} decimales, {e}: cambian de clase")

    # -----------------------------------------------------------------
    a.titulo("Módulo 2 · conteo contra puntaje medio")
    agr = (s11.dropna(subset=["divipola", "punt_global"])
              .groupby("divipola")["punt_global"].agg(["size", "mean"]))
    agr = agr[agr.index.isin(set(mun["divipola"]))]
    a.igual(len(agr), D["m2"]["n_municipios"], "municipios con estudiantes")
    a.igual(int(agr["size"].sum()), D["m2"]["n_estudiantes"], "estudiantes repartidos")
    a.igual(float(np.corrcoef(agr["size"], agr["mean"])[0, 1]), D["m2"]["r_conteo_tasa"],
            "r(conteo, tasa) de Pearson", tol=1e-6)
    rho = float(pd.Series(agr["size"]).corr(pd.Series(agr["mean"]), method="spearman"))
    a.igual(rho, D["m2"]["rho_conteo_tasa"], "rho de Spearman", tol=1e-6)
    t20n = set(agr.sort_values("size", ascending=False).head(20).index)
    t20p = set(agr.sort_values("mean", ascending=False).head(20).index)
    a.igual(len(t20n & t20p), D["m2"]["solape_top20"], "solape de los dos top-20")
    top10 = agr.sort_values("size", ascending=False).head(10)
    a.igual(100.0 * top10["size"].sum() / agr["size"].sum(),
            D["m2"]["pct_estudiantes_top10"], "% de estudiantes en los 10 mayores", tol=1e-6)
    # El tamaño de los extremos y el ruido de muestreo, por quintos de tamaño (D4).
    T = D["m2"]["tamano"]
    a.igual(float(agr["size"].median()), T["n_mediana"], "mediana de estudiantes por municipio")
    for lado, d_ in (("altos", agr.sort_values("mean", ascending=False).head(20)),
                     ("bajos", agr.sort_values("mean").head(20))):
        a.igual(float(d_["size"].median()), T[lado]["n_mediana"], f"los 20 más {lado}: mediana de n")
        a.igual(int((d_["size"] < T["pocos"]).sum()), T[lado]["n_pocos"], f"los 20 más {lado}: los pequeños")
    var_in = s11.dropna(subset=["divipola", "punt_global"])
    # La desviación típica de DENTRO, por municipio y por su cuenta (V-04): hasta la verificación se usaba
    # una sola para todo el país, aquí y en R, y por eso el auditor no veía que inflaba el error de los pequeños.
    sd_mun = var_in.groupby("divipola")["punt_global"].std(ddof=1)
    oq = agr.sort_values("size", kind="stable")
    for q in T["quintiles"]:
        # Los empates en la frontera de un quinto los reparte el orden de las filas: se toma el tramo
        # por sus extremos publicados y se pide el valor con una holgura que los cubre.
        tr = oq[(oq["size"] >= q["n_min"]) & (oq["size"] <= q["n_max"])]
        ns, ss_ = tr["size"].to_numpy(dtype=float), sd_mun.loc[tr.index].fillna(0).to_numpy()
        sd_q = math.sqrt(float(((ns - 1) * ss_ ** 2).sum() / (ns - 1).sum()))
        ee = sd_q * math.sqrt(float((1 / ns).mean()))
        a.cierto(abs(len(tr) - q["n_municipios"]) <= 8 and abs(float(tr["mean"].std()) - q["sd"]) < 0.3
                 and abs(sd_q - q["sd_dentro"]) < 0.15 and abs(ee - q["ee"]) < 0.06 and abs(100 * q["ee"] ** 2 / q["sd"] ** 2 - q["pct_muestreo"]) < 1e-6,
                 f"de {q['n_min']} a {q['n_max']} estudiantes: sd y error",
                 f"py {float(tr['mean'].std()):.3f}, {sd_q:.3f} y {ee:.3f} · R {q['sd']:.3f}, {q['sd_dentro']:.3f} y {q['ee']:.3f}")
    # Los veinte de abajo: a qué distancia están, cuánto ruido cabe en cada uno y de dónde son (V-05).
    BR, low = T["bajos_ruido"], agr.sort_values("mean").head(20)
    a.igual(float(low["mean"].mean()), BR["media"], "los 20 más bajos: su media", tol=1e-6)
    a.igual(float(agr["mean"].mean()), BR["media_municipios"], "y la de los municipios", tol=1e-6)
    a.igual(BR["media_municipios"] - BR["media"], BR["distancia"], "y lo que les falta", tol=1e-6)
    a.igual(float(agr["mean"].mean() - low["mean"].max()), BR["distancia_min"], "al menos bajo de los 20", tol=1e-6)
    a.igual(float((sd_mun.loc[low.index] / np.sqrt(low["size"])).max()), BR["ee_max"], "el mayor error de muestreo de los 20", tol=1e-6)
    dep_low = mun.set_index("divipola").loc[low.index, "departamento"].value_counts()
    a.cierto(int(dep_low.iloc[0]) == BR["n_depto"] and dep_low.index[0] == BR["depto"],
             "y el departamento que más pone", f"{dep_low.index[0]}: {int(dep_low.iloc[0])}")
    a.cierto(BR["distancia_min"] > 4 * BR["ee_max"], "a los 20 más bajos no los pone ahí el ruido",
             f"{BR['distancia_min']:.1f} frente a {BR['ee_max']:.1f}")
    from scipy.stats import spearmanr
    a.igual(float(spearmanr(agr["size"], agr["mean"]).pvalue), D["m2"]["rho_p"], "p de la rho", tol=1e-3)

    # -----------------------------------------------------------------
    a.titulo("Módulo 5 · el daltonismo, con las matrices escritas aquí")
    n_anclas_ok = 0
    for anc in D["m5"]["anclas_cvd"]:
        mio = cvd(anc["entrada"], anc["tipo"])
        iguales = sum(1 for x, y in zip(mio, anc["salida"]) if x.upper() == y.upper())
        a.igual(iguales, len(anc["entrada"]),
                f"daltonismo {anc['tipo']}: colores como los publicados")
        n_anclas_ok += iguales
    a.cierto(n_anclas_ok == D["m5"]["n_comparaciones_cvd"],
             "y el total coincide con el que el JSON declara",
             f"py {n_anclas_ok} · R {D['m5']['n_comparaciones_cvd']}")

    # Las matrices publicadas, contra las transcritas del artículo
    for tipo, clave in (("deuteranopia", "matriz_deuteranopia"),
                        ("protanopia", "matriz_protanopia"),
                        ("tritanopia", "matriz_tritanopia")):
        pub = np.array(D["m5"][clave]).reshape(3, 3)
        a.igual(float(np.abs(pub - M_CVD[tipo]).max()), 0.0,
                f"matriz de {tipo} = la de Machado et al. (2009)", tol=1e-6)

    # Las distancias perceptuales, recalculadas con un CIELAB propio. La
    # medida es el par MÁS PARECIDO, todas las clases contra todas, y el par
    # se comprueba además de la distancia: cuál es el par es la mitad de la
    # explicación del módulo (en una divergente, uno de cada brazo).
    TIPOS = D["m5"]["tipos"]
    a.cierto(TIPOS[0] == "deuteranopia",
             "la primera simulación es la deuteranopía de la tabla", str(TIPOS))
    medida = {}          # (id, vista) -> (dpar, caída)
    for p in D["m5"]["paletas"]:
        d0, i0, j0 = par_lab(p["colores"])
        a.igual(d0, p["dpar_normal"], f"paleta {p['id']}: par más parecido, visión normal",
                tol=TOL_LAB)
        a.cierto([i0, j0] == list(p["par_normal"]), f"paleta {p['id']}: y es ese par",
                 f"py {[i0, j0]} · R {p['par_normal']}")
        for sim in p["simulaciones"]:
            d, i, j = par_lab(sim["colores"])
            a.igual(d, sim["dpar"], f"paleta {p['id']}: par bajo {sim['tipo'][:6]}", tol=TOL_LAB)
            a.cierto([i, j] == list(sim["par"]), f"paleta {p['id']}/{sim['tipo'][:6]}: el par",
                     f"py {[i, j]} · R {sim['par']}")
            a.igual(100 * (1 - sim["dpar"] / p["dpar_normal"]), sim["caida_pct"],
                    f"paleta {p['id']}/{sim['tipo'][:6]}: la caída cuadra", tol=1e-6)
            medida[(p["id"], sim["tipo"])] = (sim["dpar"], sim["caida_pct"])
        dg, ig, jg = par_lab(p["colores"], gris=True)
        a.igual(dg, p["gris"]["dpar"], f"paleta {p['id']}: par más parecido en gris", tol=TOL_LAB)
        a.cierto([ig, jg] == list(p["gris"]["par"]), f"paleta {p['id']}/gris: el par",
                 f"py {[ig, jg]} · R {p['gris']['par']}")
        a.igual(100 * (1 - p["gris"]["dpar"] / p["dpar_normal"]), p["gris"]["caida_pct"],
                f"paleta {p['id']}/gris: la caída cuadra", tol=1e-6)
        medida[(p["id"], "gris")] = (p["gris"]["dpar"], p["gris"]["caida_pct"])
        lab = srgb_a_lab(p["colores"])
        a.igual(float(lab[:, 0].max() - lab[:, 0].min()), p["rango_luminosidad"],
                f"paleta {p['id']}: rango de L*", tol=TOL_LAB)
        dl = np.diff(lab[:, 0])
        a.cierto(bool(np.all(dl > 0) or np.all(dl < 0)) == p["luminosidad_monotona"],
                 f"paleta {p['id']}: la bandera de L* monótona", str(p["luminosidad_monotona"]))

    # Las cuatro vistas del simulador: quién cae más y la secuencial más baja
    PAL = {p["id"]: p for p in D["m5"]["paletas"]}
    fam = {k: p["tipo"] for k, p in PAL.items()}
    for v in D["m5"]["vistas"]:
        vs = v["vista"]
        peor = max(PAL, key=lambda k: medida[(k, vs)][1])
        sec = min((k for k in PAL if fam[k] == "secuencial"), key=lambda k: medida[(k, vs)][0])
        a.cierto(v["peor"] == peor and v["peor_tipo"] == fam[peor],
                 f"vista {vs}: la que más cae", f"py {peor} · R {v['peor']}")
        a.igual(medida[(peor, vs)][1], v["peor_caida_pct"], f"vista {vs}: su caída")
        a.cierto(v["secuencial_min"] == sec, f"vista {vs}: la secuencial más baja",
                 f"py {sec} · R {v['secuencial_min']}")
        a.igual(medida[(sec, vs)][0], v["secuencial_min_dpar"], f"vista {vs}: su distancia")
        # Las que no son secuenciales y conservan más que la secuencial más baja. Con daltonismo las hay
        # siempre, y el capítulo decía «solo las secuenciales sobreviven a todo»; en gris, ninguna.
        sobre = sorted((k for k in PAL if fam[k] != "secuencial" and medida[(k, vs)][0] > medida[(sec, vs)][0]),
                       key=lambda k: medida[(k, vs)][0])
        a.cierto([o["id"] for o in v["otras_por_encima"]] == sobre, f"vista {vs}: las otras que quedan por encima",
                 ", ".join(sobre) or "ninguna")
        a.cierto((vs == "gris") == (not sobre), f"vista {vs}: solo en gris no queda ninguna")
        # 1. «La que más cae es siempre una cualitativa»
        a.cierto(fam[peor] == "cualitativo", f"vista {vs}: la que más cae es cualitativa", peor)
    a.cierto([v["vista"] for v in D["m5"]["vistas"]] == TIPOS + ["gris"],
             "las vistas son los tres tipos y el gris")

    # 2. El suelo de las secuenciales, y que queda sobre las cualitativas
    suelos = [(medida[(k, t)][0], k, t) for k in PAL if fam[k] == "secuencial" for t in TIPOS]
    s_d, s_id, s_t = min(suelos)
    su = D["m5"]["suelo_secuenciales"]
    a.igual(s_d, su["dpar"], "el suelo de las secuenciales bajo los tres tipos")
    a.cierto(su["id"] == s_id and su["tipo"] == s_t, "y es de esa paleta bajo ese tipo",
             f"py {s_id}/{s_t} · R {su['id']}/{su['tipo']}")
    cual_deu = [medida[(k, "deuteranopia")][0] for k in PAL if fam[k] == "cualitativo"]
    a.cierto(s_d > max(cual_deu), "el suelo queda sobre las cualitativas con deuteranopía",
             f"{s_d:.3f} > {max(cual_deu):.3f}")
    # 3. En gris solo sobreviven las secuenciales
    g_sec = [medida[(k, "gris")][0] for k in PAL if fam[k] == "secuencial"]
    g_otr = [medida[(k, "gris")][0] for k in PAL if fam[k] != "secuencial"]
    a.igual(min(g_sec), D["m5"]["gris_secuenciales_min"], "en gris, la peor secuencial")
    a.igual(min(g_otr), D["m5"]["gris_otras_min"], "en gris, la peor de las demás")
    a.igual(max(g_otr), D["m5"]["gris_otras_max"], "en gris, la mejor de las demás")
    a.cierto(min(g_sec) > max(g_otr), "en gris, toda secuencial sobre todas las demás",
             f"{min(g_sec):.3f} > {max(g_otr):.3f}")
    # 4. Solo las secuenciales recorren L* en un único sentido, y las
    #    cualitativas recorren menos que ninguna otra
    a.cierto(all(PAL[k]["luminosidad_monotona"] == (fam[k] == "secuencial") for k in PAL),
             "L* monótona si y solo si la paleta es secuencial")
    a.cierto(max(PAL[k]["rango_luminosidad"] for k in PAL if fam[k] == "cualitativo")
             < min(PAL[k]["rango_luminosidad"] for k in PAL if fam[k] != "cualitativo"),
             "las cualitativas recorren menos L* que las demás")
    # 5. En gris, cada divergente confunde un par de brazos distintos; y el
    #    par que RdYlGn pierde bajo deuteranopía es ese mismo
    for k in PAL:
        if fam[k] == "divergente":
            i, j = PAL[k]["gris"]["par"]
            c = (PAL[k]["k"] + 1) / 2
            a.cierto(i < c < j, f"{k}: en gris confunde un par de brazos distintos", f"{i}-{j}")
    rg = PAL["RdYlGn"]
    a.cierto(list(rg["simulaciones"][0]["par"]) == list(rg["gris"]["par"]),
             "RdYlGn pierde con deuteranopía el par que el gris junta",
             f"{rg['simulaciones'][0]['par']} · {rg['gris']['par']}")
    a.cierto(rg["simulaciones"][0]["dpar"] < s_d, "RdYlGn baja del suelo de las secuenciales")
    # 6. RdBu aguanta la deuteranopía
    a.cierto(abs(PAL["RdBu"]["simulaciones"][0]["caida_pct"]) < 5,
             "RdBu apenas cambia con deuteranopía",
             f"{PAL['RdBu']['simulaciones'][0]['caida_pct']:.2f} %")
    # 7. YlOrRd pierde casi la mitad y queda como Blues con visión normal
    yl = PAL["YlOrRd"]["simulaciones"][0]
    a.cierto(40 < yl["caida_pct"] < 50, "YlOrRd pierde casi la mitad con deuteranopía",
             f"{yl['caida_pct']:.2f} %")
    a.cierto(abs(yl["dpar"] / PAL["Blues"]["dpar_normal"] - 1) < 0.1,
             "y queda casi como Blues con visión normal",
             f"{yl['dpar']:.3f} · {PAL['Blues']['dpar_normal']:.3f}")

    # Por qué no las contiguas: Set1 en todos sus órdenes
    import itertools
    s1 = PAL["Set1"]["colores"]
    conts = [dmin_lab([s1[i] for i in o]) for o in itertools.permutations(range(len(s1)))]
    os1 = D["m5"]["orden_set1"]
    a.igual(len(conts), os1["n_ordenes"], "Set1: órdenes posibles")
    a.igual(min(conts), os1["contiguas_min"], "Set1: contiguas en el peor orden", tol=TOL_LAB)
    a.igual(max(conts), os1["contiguas_max"], "Set1: contiguas en el mejor orden", tol=TOL_LAB)
    a.igual(dmin_lab(s1), os1["contiguas_brewer"], "Set1: contiguas en el de ColorBrewer",
            tol=TOL_LAB)
    a.igual(os1["contiguas_min"], PAL["Set1"]["dpar_normal"],
            "el peor orden da el par más parecido", tol=1e-9)

    # La pareja rojo/verde: la afirmación fuerte del módulo
    rv = D["m5"]["rojo_verde"]
    lab_rv = srgb_a_lab(rv["colores"])
    d_norm = float(np.linalg.norm(lab_rv[0] - lab_rv[1]))
    a.igual(d_norm, rv["dE_normal"], "rojo/verde: dE con visión normal", tol=TOL_LAB)
    sim_rv = cvd(rv["colores"], "deuteranopia")
    lab_sim = srgb_a_lab(sim_rv)
    d_deu = float(np.linalg.norm(lab_sim[0] - lab_sim[1]))
    a.igual(d_deu, rv["dE_deuteranopia"], "rojo/verde: dE bajo deuteranopia", tol=TOL_LAB)
    a.cierto(d_deu < d_norm * 0.2,
             "y el colapso es masivo, no marginal",
             f"{d_norm:.3f} -> {d_deu:.3f} ({rv['caida_pct']:.3f} % menos)")
    # LA COMPROBACIÓN QUE CAZÓ EL DEFECTO: el capítulo afirma que la
    # pareja está a igual luminosidad, así que se MIDE en vez de creerlo.
    # La primera versión del generador usaba el rojo y el verde de
    # Tableau, que difieren once puntos de L*.
    a.cierto(abs(lab_rv[0, 0] - lab_rv[1, 0]) < 1.5,
             "la pareja está de verdad a igual luminosidad",
             f"L* {lab_rv[0,0]:.2f} y {lab_rv[1,0]:.2f}")

    # -----------------------------------------------------------------
    a.titulo("Módulo 6 · lo que hace cada sistema si no se le declara nada")
    from geopandas import plotting as _plotting
    prm = inspect.signature(_plotting.plot_dataframe).parameters
    df6 = D["m6"]["defecto"]
    a.cierto(str(prm["scheme"].default) == df6["geopandas"]["scheme"] and prm["k"].default == df6["geopandas"]["k"],
             "GeoPandas: scheme y k por defecto, en el paquete", f"{prm['scheme'].default}, {prm['k'].default}")
    ct = df6["tmap"]["cortes_desercion"]
    a.cierto(len(ct) - 1 == df6["tmap"]["n_clases_desercion"] != df6["tmap"]["n"]
             and ct[0] <= des.min() and ct[-1] >= des.max(),
             "tmap por defecto: pide n y dibuja otras", f"n = {df6['tmap']['n']}, {len(ct) - 1} clases")
    gq = D["m6"]["ggplot2_cuantiles"]
    a.cierto(np.allclose(gq["cortes"], np.quantile(des, np.linspace(0, 1, 6)))
             and gq["tam"] == reparte(mc.Quantiles(des, k=5)),
             "ggplot2 por cuantiles: como mapclassify", str(gq["tam"]))
    a.cierto(D["m6"]["codigo_tmap3"]["corre"] is True and D["m6"]["codigo_tmap3"]["n_mensajes"] > 0,
             "el código de tmap 3 corre y avisa", f"{D['m6']['codigo_tmap3']['n_mensajes']} mensajes")

    # -----------------------------------------------------------------
    a.titulo("Módulo 7 · las propiedades exactas de los cartogramas")
    a.salta("áreas con un motor geométrico distinto",
            "shapely y sf llaman al MISMO GEOS; aquí se verifica el análisis, no GEOS")
    for c in D["m7"]["cartogramas"]:
        if c["id"] in ("ncont", "dorling"):
            a.igual(c["corr"], 1.0, f"{c['id']}: corr(área, valor) es exactamente 1", tol=1e-9)
            a.cierto(c["max_error_rel"] < 1e-8,
                     f"{c['id']}: la proporcionalidad es exacta",
                     f"error relativo máximo {c['max_error_rel']:.3e}")
        else:
            a.cierto(c["corr"] < 0.99,
                     "cont: con las opciones por defecto no llega a 1",
                     f"corr = {c['corr']:.6f}")
    a.cierto(D["m7"]["contraste_olson"]["cv_razon"] < 1e-8,
             "Olson propio y el del paquete: solo un factor global",
             f"cv de la razón = {D['m7']['contraste_olson']['cv_razon']:.3e}")

    # El barrido del contiguo: tiene que MEJORAR el error al iterar más
    bc = D["m7"]["barrido_contiguo"]
    errs = [b["max_error_rel"] for b in bc]
    a.cierto(all(x >= y for x, y in zip(errs, errs[1:])),
             "el contiguo reduce su error al iterar más",
             " -> ".join(f"{e:.4f}" for e in errs))
    a.cierto(errs[-1] > 1e-6,
             "pero no llega a cero por muchas iteraciones que se le den",
             f"error final {errs[-1]:.5f}")

    # LO QUE ESTANCA AL CONTIGUO ES `prepare` (2026-12-14). El capítulo decía que «no puede ser
    # exacto» porque conserva la topología. Con las dos opciones sobre la misma geometría, una se queda
    # en 0,84 y la otra roza 1: se comprueba que las dos series digan eso. Las deforma R.
    pp = D["m7"]["prepare_contiguo"]
    a.cierto([b["itermax"] for b in pp["adjust"]] == [b["itermax"] for b in pp["none"]],
             "prepare: las dos series, con las mismas iteraciones")
    a.cierto(pp["umbral_pct"] + pp["umbral_alto_pct"] == 100 and 1000 * pp["tolerancia_km"] == pp["tolerancia_m"],
             "prepare: los dos cuantiles son simétricos y la tolerancia es la misma en m y en km")
    a.cierto(pp["adjust"][-1]["corr"] < 0.9 and abs(pp["adjust"][-1]["corr"] - pp["adjust"][-2]["corr"]) < 0.01,
             "prepare = adjust: se estanca lejos de 1", f"{pp['adjust'][-1]['corr']:.4f}")
    a.cierto(pp["none"][-1]["corr"] > 0.999 and abs(pp["none"][-1]["bogota_area_pct"] - pp["bogota_est_pct"]) < 0.1,
             "prepare = none: roza 1 y Bogotá ocupa su parte", f"{pp['none'][-1]['corr']:.5f}")
    a.cierto(abs(pp["adjust"][-2]["corr"] - bc[-1]["corr"]) < 0.04,
             "la geometría simplificada se estanca igual",
             f"{pp['adjust'][-2]['corr']:.4f} frente a {bc[-1]['corr']:.4f}")
    hb = D["m7"]["hexbin"]
    a.igual(hb["entre_lados_km"] / math.sqrt(3), hb["lado_km"], "hexágono: el lado es cellsize / raíz de 3", tol=1e-6)
    a.igual(math.sqrt(3) / 2 * hb["entre_lados_km"] ** 2, hb["area_km2"], "hexágono: su área", tol=1e-3)
    dd = D["m7"]["dot_density"]
    a.cierto(dd["proximo_min_km"] < dd["proximo_media_km"] < dd["proximo_max_km"] and dd["n_parejas"] >= 10,
             "dot density: la media de varias parejas de sorteos", f"{dd['n_parejas']} parejas")

    dep = pd.read_csv(SALIDAS / "cap3_departamentos.csv", dtype={"cod_dep": str})
    a.igual(100.0 * float(dep.set_index("cod_dep")["n_est"]["11"]) / float(dep["n_est"].sum()),
            pp["bogota_est_pct"], "la parte de los estudiantes que es de Bogotá", tol=1e-6)
    a.igual(len(dep), 33, "departamentos del CSV")
    a.igual(int(dep["n_est"].sum()), D["m7"]["total_estudiantes"], "estudiantes por departamento")
    a.igual(float(dep["n_est"].max() / dep["n_est"].min()), D["m7"]["simbolos"]["razon_valor"],
            "razón entre el mayor y el menor departamento", tol=1e-6)
    a.igual(math.sqrt(D["m7"]["simbolos"]["razon_valor"]), D["m7"]["simbolos"]["radio_max_rel"],
            "y el radio proporcional es su raíz", tol=1e-6)
    a.cierto(D["m7"]["hexbin"]["error_reparto_rel"] < 1e-9,
             "el reparto al hexbin conserva el total",
             f"error relativo {D['m7']['hexbin']['error_reparto_rel']:.3e}")

    # -----------------------------------------------------------------
    a.titulo("Módulos 8 y 10 · la escalera ecológica, desde el crudo")
    v = s11.dropna(subset=["edu_madre", "punt_global", "divipola"])
    r_ind = float(np.corrcoef(v["edu_madre"], v["punt_global"])[0, 1])
    a.igual(len(v), D["m8"]["n_estudiantes"], "estudiantes con las dos variables")
    a.igual(r_ind, D["m8"]["r_individuo"], "r a nivel de estudiante", tol=1e-6)

    pm = v.groupby("divipola").agg(n=("punt_global", "size"),
                                   x=("edu_madre", "mean"), p=("punt_global", "mean"))
    a.igual(len(pm), D["m8"]["n_municipios"], "municipios de la escalera")
    a.igual(float(np.corrcoef(pm["x"], pm["p"])[0, 1]), D["m8"]["r_municipio"],
            "r a nivel de municipio", tol=1e-6)
    v2 = v.copy()
    v2["dpto"] = v2["divipola"].str[:2]
    pd_ = v2.groupby("dpto").agg(x=("edu_madre", "mean"), p=("punt_global", "mean"))
    a.igual(len(pd_), D["m8"]["n_departamentos"], "departamentos de la escalera")
    a.igual(float(np.corrcoef(pd_["x"], pd_["p"])[0, 1]), D["m8"]["r_departamento"],
            "r a nivel de departamento", tol=1e-6)

    # La escalera CARTOGRÁFICA y el desvío que el módulo 11 publica.
    # Se recalcula el desvío desde los dos números, no se cree.
    vm = v2[v2["divipola"].isin(set(mun["divipola"]))]
    pdm = vm.groupby("dpto").agg(x=("edu_madre", "mean"), p=("punt_global", "mean"))
    r_dep_mapa = float(np.corrcoef(pdm["x"], pdm["p"])[0, 1])
    a.igual(r_dep_mapa, D["m8"]["cartografica"]["r_departamento"],
            "r departamental solo con lo que está en el mapa", tol=1e-6)
    a.igual(len(v) - len(vm), D["m8"]["cartografica"]["n_fuera_del_mapa"],
            "estudiantes que no caen en ningún polígono")
    a.igual(D["m8"]["r_departamento"] - r_dep_mapa,
            D["m8"]["cartografica"]["desvio_departamental"],
            "el desvío que provoca quedarse fuera del mapa", tol=1e-9)
    a.cierto(D["m8"]["cartografica"]["n_fuera_del_mapa"] > 0,
             "y hay estudiantes fuera de verdad",
             f"{D['m8']['cartografica']['n_fuera_del_mapa']} estudiantes")

    # La descomposición de la varianza: la que EXPLICA el efecto escala
    gm = float(v["punt_global"].mean())
    var_tot = float(v["punt_global"].var(ddof=1))
    var_entre = float((pm["n"] * (pm["p"] - gm) ** 2).sum() / (len(v) - 1))
    a.igual(var_tot, D["m8"]["var_total"], "varianza total del puntaje", tol=1e-4)
    a.igual(var_entre, D["m8"]["var_entre_municipios"], "varianza entre municipios", tol=1e-4)
    a.igual(100 * var_entre / var_tot, D["m8"]["pct_var_entre"], "y su porcentaje", tol=1e-6)
    a.igual(D["m8"]["pct_var_entre"] + D["m10"]["pct_var_dentro"], 100.0,
            "dentro + entre = 100 %", tol=1e-6)

    # EL MECANISMO (T1.2): r entre unidades, pesada, es la individual por c / sqrt(a b), con a, b y c
    # las partes «entre» de las dos varianzas y de la covarianza. Se rehacen las seis partes desde el
    # crudo, las dos r pesadas por su cuenta, y el contraste al azar con OTRO sorteo.
    x_, p_ = v["edu_madre"].to_numpy(dtype=float), v["punt_global"].to_numpy(dtype=float)
    dx, dp = x_ - x_.mean(), p_ - p_.mean()

    def partes(cod):
        f_ = pd.factorize(cod)[0]
        m_ = np.bincount(f_).astype(float)
        sx, sp_ = np.bincount(f_, weights=dx), np.bincount(f_, weights=dp)
        ent = np.array([(sx ** 2 / m_).sum(), (sp_ ** 2 / m_).sum(), (sx * sp_ / m_).sum()])
        return 100 * ent / np.array([(dx ** 2).sum(), (dp ** 2).sum(), (dx * dp).sum()]), \
            float(ent[2] / math.sqrt(ent[0] * ent[1])), float(np.corrcoef(sx / m_, sp_ / m_)[0, 1])

    ME = D["m8"]["mecanismo"]
    for nom, cod, pub in (("municipios", v["divipola"], "r_municipio"), ("departamentos", v2["dpto"], "r_departamento")):
        pt, r_e, _ = partes(cod)
        for q, k_ in enumerate(("edu", "puntaje", "cov")):
            a.igual(float(pt[q]), ME[nom][k_], f"{nom}: parte entre unidades, {k_}", tol=1e-6)
        a.igual(r_e, ME[nom]["r_entre"], f"{nom}: r entre medias, pesada", tol=1e-6)
        a.igual(r_e, D["m8"]["ponderada"][pub], f"{nom}: y es la de la segunda escalera", tol=1e-6)
        a.igual(r_ind * pt[2] / math.sqrt(pt[0] * pt[1]), ME[nom]["r_entre"],
                f"{nom}: la identidad de las tres partes", tol=1e-6)
    rng = np.random.default_rng(20261214)
    grupos = np.repeat(np.arange(len(pm)), pm["n"].to_numpy())
    az = [partes(rng.permutation(grupos)) for _ in range(30)]
    za = ME["azar"]
    r_az = float(np.mean([t[1] for t in az]))
    a.cierto(abs(r_az - za["r_media"]) < 4 * za["r_sd"] * math.sqrt(1 / 30 + 1 / za["n_rep"])
             and abs(za["r_media"] - r_ind) < 4 * za["r_sd"] / math.sqrt(za["n_rep"]),
             "al azar la correlación no se mueve, con otro sorteo", f"py {r_az:.4f} · R {za['r_media']:.4f}")
    a.cierto(all(abs(float(np.mean([t[0][q] for t in az])) - za[k_]) < 0.01
                 for q, k_ in enumerate(("edu", "puntaje", "cov"))),
             "al azar las tres partes son iguales y mínimas", f"{za['edu']:.3f} / {za['puntaje']:.3f} / {za['cov']:.3f}")
    # Con 33 grupos al azar la correlación es más imprecisa, pero no sube (pregunta 6).
    a3 = ME["azar_pocos"]
    g33 = pd.factorize(v2["dpto"])[0]
    r33 = np.array([partes(rng.permutation(g33))[2] for _ in range(200)])
    t33 = 4 * float(r33.std(ddof=1)) * math.sqrt(1 / 200 + 1 / a3["n_rep"])
    a.cierto(a3["n_grupos"] == len(np.unique(g33)) and abs(float(r33.mean()) - a3["r_sin_media"]) < t33
             and a3["r_sin_media"] < D["m8"]["r_departamento"] - 0.1,
             "al azar en pocos grupos la correlación tampoco sube", f"py {r33.mean():.3f} ± {t33:.3f} · R {a3['r_sin_media']:.3f}")

    # El barrido de umbral del módulo 10
    for b in D["m10"]["barrido"]:
        s = pm[pm["n"] >= b["umbral"]]
        a.igual(len(s), b["n_municipios"], f"municipios con n >= {b['umbral']}")
        a.igual(float(np.corrcoef(s["x"], s["p"])[0, 1]), b["r"],
                f"r municipal con n >= {b['umbral']}", tol=1e-6)

    # La nube individual: cada nivel con su n y su media
    niv = v.groupby("edu_madre")["punt_global"].agg(["size", "mean", "std"])
    a.igual(len(niv), len(D["m10"]["nube_individual"]), "niveles de educación de la madre")
    for fila in D["m10"]["nube_individual"]:
        a.igual(int(niv.loc[fila["nivel"], "size"]), fila["n"], f"nivel {fila['nivel']}: n")
        a.igual(float(niv.loc[fila["nivel"], "mean"]), fila["media"],
                f"nivel {fila['nivel']}: media", tol=1e-6)
    medias = [f["media"] for f in sorted(D["m10"]["nube_individual"], key=lambda z: z["nivel"])]
    a.cierto(all(x <= y for x, y in zip(medias, medias[1:])),
             "la nube individual es monótona creciente en el nivel",
             f"{medias[0]:.2f} -> {medias[-1]:.2f}")

    # LAS DOS NUBES AGREGADAS que dibuja el simulador del módulo 10 desde el 2026-10-27 (antes solo
    # daba su r en la lectura). Cada punto es un municipio o un departamento del recálculo de arriba,
    # redondeado a lo que se ve: se comparan punto a punto, sus n tienen que sumar los estudiantes de
    # la escalera, y las r que dan esos puntos redondeados tienen que ser las publicadas a 1e-3.
    n_dep = v2.groupby("dpto").size()
    for nom, nube, ref, nref, r_pub, r_pon in (
            ("municipal", D["m10"]["nube_municipal"], pm[["x", "p"]], pm["n"],
             D["m10"]["r_municipio"], D["m10"]["r_municipio_ponderado"]),
            ("departamental", D["m10"]["nube_departamental"], pd_[["x", "p"]], n_dep,
             D["m10"]["r_departamento"], None)):
        x, y, w = (np.asarray(nube[k], dtype=float) for k in ("x", "p", "n"))
        ref, nref = ref.sort_index(), nref.sort_index()
        a.cierto(len(x) == len(y) == len(w) == len(ref), f"nube {nom}: un punto por unidad",
                 f"{len(x)} de {len(ref)}")
        if len(x) == len(y) == len(w) == len(ref):
            # Una unidad del último decimal de holgura: R y numpy pueden redondear distinto un
            # valor que cae justo en la frontera (3,0565 y su representación binaria).
            a.cierto(np.allclose(x, ref["x"].round(3), atol=1.01e-3)
                     and np.allclose(y, ref["p"].round(1), atol=0.101)
                     and np.array_equal(w, nref.to_numpy(dtype=float)),
                     f"nube {nom}: cada punto es su unidad, redondeada")
        a.igual(int(w.sum()), len(v), f"nube {nom}: sus n suman los estudiantes")
        a.igual(float(np.corrcoef(x, y)[0, 1]), r_pub, f"nube {nom}: su r es la publicada", tol=1e-3)
        if r_pon is not None:
            q = w / w.sum()
            cx, cy = x - (q * x).sum(), y - (q * y).sum()
            a.igual(float((q * cx * cy).sum() / np.sqrt((q * cx ** 2).sum() * (q * cy ** 2).sum())),
                    r_pon, f"nube {nom}: y la ponderada por n", tol=1e-3)

    # -----------------------------------------------------------------
    a.titulo("Módulo 8 · la curva de escala y su forma")
    # Las particiones no se pueden rehacer aquí —el sorteo es el de R—, pero
    # todo lo que el texto AFIRMA de la curva sale de sus columnas publicadas
    # y se recalcula: la forma, los errores y la banda. Con 30 particiones el
    # capítulo leyó una cima y un bache que eran ruido, y nada lo miraba.
    m8 = D["m8"]
    for clave, n_rep in (("curva", m8["n_rep"]), ("curva_30", m8["n_rep_30"])):
        cv = m8[clave]
        a.cierto([c["zonas"] for c in cv] == m8["escalas"], f"{clave}: las escalas declaradas")
        for c in cv:
            z = c["zonas"]
            a.igual(c["n_rep"], n_rep, f"{clave} {z}: particiones por escala")
            a.igual(c["sd"] / math.sqrt(c["n_rep"]), c["ee"], f"{clave} {z}: el error de la media",
                    tol=1e-9)
            a.igual(c["media"] - 2 * c["ee"], c["lo"], f"{clave} {z}: la banda, abajo", tol=1e-9)
            a.igual(c["media"] + 2 * c["ee"], c["hi"], f"{clave} {z}: la banda, arriba", tol=1e-9)
            a.cierto(c["min"] <= c["media"] <= c["max"], f"{clave} {z}: la media entre min y max")
    a.igual(m8["curva_30"][m8["escalas"].index(33)]["media"], 0.5160460159,
            "curva_30: la de 33 zonas es la que se publicó", tol=1e-9)
    a.igual(m8["curva_30"][m8["escalas"].index(50)]["media"], 0.5392350527,
            "curva_30: la de 50 zonas es la que se publicó", tol=1e-9)

    def forma(cv):
        m = [c["media"] for c in cv]; e = [c["ee"] for c in cv]; sd = [c["sd"] for c in cv]
        zp = [(m[i + 1] - m[i]) / math.sqrt(e[i + 1] ** 2 + e[i] ** 2) for i in range(len(m) - 1)]
        return m, e, sd, zp, max(range(len(m)), key=lambda i: m[i])

    m, e, sd, zp, ic = forma(m8["curva"])
    fo, zs = m8["forma"], m8["escalas"]
    nz = len(zs)
    a.cierto(0 < ic < nz - 1, "la cima es interior", f"{zs[ic]} zonas")
    a.igual(zs[ic], fo["cima_zonas"], "las zonas de la cima")
    a.igual(m[ic], fo["cima_media"], "el r de la cima")
    a.igual(e[ic], fo["cima_ee"], "el error en la cima")
    a.igual(zs[-1], fo["inicio_zonas"], "la subida empieza en la escala más fina")
    a.igual(m[-1], fo["inicio_media"], "y en su r")
    subida = [-zp[i] for i in range(ic, nz - 1)]
    a.igual(min(subida), fo["z_subida_min"], "el paso más justo de la subida", tol=1e-6)
    a.cierto(min(subida) > 3, "cada paso de la subida mide más de 3 errores",
             f"{min(subida):.2f}")
    a.igual(zp[ic - 1], fo["z_bajada"], "la bajada tras la cima, en errores", tol=1e-6)
    a.cierto(zp[ic - 1] > 3, "la bajada tras la cima mide más de 3 errores", f"{zp[ic - 1]:.2f}")
    izq = m[:ic]
    a.igual(min(izq), fo["izq_media_min"], "bajo la cima, la media más baja")
    a.igual(max(izq), fo["izq_media_max"], "bajo la cima, la media más alta")
    a.cierto(max(izq) - min(izq) < min(sd[:ic]),
             "bajo la cima la media se mueve menos que una desv.",
             f"{max(izq) - min(izq):.4f} < {min(sd[:ic]):.4f}")
    a.cierto(all(sd[i] > sd[i + 1] for i in range(nz - 1)),
             "la desviación crece al haber menos zonas")
    a.igual(sd[-1], fo["sd_min"], "la desviación más pequeña")
    a.igual(sd[0], fo["sd_max"], "la desviación más grande")
    a.igual(sd[0] / sd[-1], fo["razon_sd"], "cuántas veces crece", tol=1e-6)
    a.igual(max(e), fo["ee_max"], "el mayor error de la media")

    m3, e3, sd3, zp3, ic3 = forma(m8["curva_30"])
    f30 = m8["forma_30"]
    a.igual(zs[ic3], f30["cima_zonas"], "curva_30: su cima")
    a.cierto(ic3 != ic, "curva_30: la cima en otra escala", f"{zs[ic3]} frente a {zs[ic]}")
    a.igual(zs[ic], f30["bache_zonas"], "curva_30: el bache, en la cima de verdad")
    a.igual(m3[ic], f30["bache_media"], "curva_30: el r del bache")
    bache = [-zp3[ic - 1], zp3[ic]]
    a.cierto(min(bache) > 0, "curva_30: es un bache, más bajo que sus vecinos",
             f"{bache[0]:.2f} y {bache[1]:.2f}")
    a.igual(min(bache), f30["z_bache_min"], "curva_30: el bache, lado corto", tol=1e-6)
    a.igual(max(bache), f30["z_bache_max"], "curva_30: el bache, lado largo", tol=1e-6)
    a.cierto(max(bache) < 2, "curva_30: el bache no llega a 2 errores", f"{max(bache):.2f}")
    a.igual(min(e3[ic - 1:ic + 2]), f30["ee_min"], "curva_30: el error menor del tramo")
    a.igual(max(e3[ic - 1:ic + 2]), f30["ee_max"], "curva_30: el error mayor del tramo")

    # -----------------------------------------------------------------
    a.titulo("Módulo 9 · zonificación y gerrymandering")
    m9 = D["m9"]
    a.igual(m9["n_particiones"], 1000, "particiones por familia")
    # Las dos medidas de las 33 zonas, con sorteos distintos, dentro de su error
    coh, c33 = m9["coherencia_curva"], D["m8"]["curva"][D["m8"]["escalas"].index(m9["n_zonas"])]
    ee_c = m9["contiguas"]["sd"] / math.sqrt(m9["n_particiones"])
    a.igual(ee_c, coh["ee_contiguas"], "el error de la media de las contiguas", tol=1e-9)
    a.igual(c33["media"], coh["media_curva"], "la curva del módulo 8 en 33 zonas", tol=1e-12)
    a.igual(c33["ee"], coh["ee_curva"], "y su error", tol=1e-12)
    z_c = (c33["media"] - m9["contiguas"]["media"]) / math.sqrt(c33["ee"] ** 2 + ee_c ** 2)
    a.igual(z_c, coh["z"], "la diferencia entre las dos, en errores", tol=1e-6)
    a.cierto(abs(z_c) < 3, "y las dos coinciden dentro de 3 errores", f"{z_c:.2f}")
    a.igual(m9["n_zonas"], 33, "zonas por partición = departamentos reales")
    a.igual(m9["r_real"], D["m8"]["cartografica"]["r_departamento"],
            "la referencia es la departamental cartográfica", tol=1e-9)
    for fam in ("contiguas", "arbitrarias"):
        f = m9[fam]
        a.cierto(f["min"] <= f["q05"] <= f["q50"] <= f["q95"] <= f["max"],
                 f"{fam}: los cuantiles están ordenados",
                 f"{f['min']:.4f} <= {f['q05']:.4f} <= {f['q50']:.4f} <= {f['q95']:.4f} <= {f['max']:.4f}")
        a.cierto(0 <= f["percentil_real"] <= 100, f"{fam}: el percentil es un porcentaje",
                 f"{f['percentil_real']:.3f}")
        # El percentil cuenta las que están POR DEBAJO (<=) y el conteo
        # las que están POR ENCIMA (>): son complementarios, no iguales.
        # La primera versión los comparaba de frente y fallaba siempre.
        a.igual(f["percentil_real"],
                100.0 - 100.0 * f["n_por_encima"] / m9["n_particiones"],
                f"{fam}: percentil y conteo son complementarios", tol=0.2)
        h = m9["hist_contiguas" if fam == "contiguas" else "hist_arbitrarias"]
        a.igual(sum(h["conteo"]), m9["n_particiones"], f"{fam}: el histograma suma las 1 000")
        a.igual(len(h["cortes"]), len(h["conteo"]) + 1,
                f"{fam}: un corte más que barras")
    a.igual(m9["recorrido_contiguas"], m9["contiguas"]["max"] - m9["contiguas"]["min"],
            "el recorrido de las contiguas cuadra", tol=1e-9)
    # El diagnóstico del mecanismo tiene que existir Y decir algo
    sp = m9["sin_ponderar"]
    a.igual(sp["brecha_ponderada"], m9["arbitrarias"]["media"] - m9["contiguas"]["media"],
            "la brecha ponderada cuadra con sus dos medias", tol=1e-9)
    a.igual(sp["brecha_sin_ponderar"], sp["arbitrarias_media"] - sp["contiguas_media"],
            "la brecha sin ponderar cuadra con sus dos medias", tol=1e-9)
    # EL PONDERADOR NO ES LA CAUSA (2026-12-14). Aquí se pedía que la brecha CAMBIARA al quitarlo y
    # se rotulaba «es el mecanismo»: cambiaba, sí, al doble. Si la causara, tendría que cerrarse.
    a.cierto(sp["brecha_sin_ponderar"] > sp["brecha_ponderada"] > 0,
             "sin ponderador la brecha crece: no es su causa",
             f"{sp['brecha_ponderada']:+.5f} -> {sp['brecha_sin_ponderar']:+.5f}")
    a.igual((sp["real"] - sp["contiguas_media"]) / sp["contiguas_sd"], sp["real_desviaciones"],
            "sin ponderar, a cuántas desviaciones queda la real", tol=1e-6)
    a.igual(m9["contiguas"]["q95"] - m9["contiguas"]["q05"], m9["ancho90_contiguas"],
            "el ancho del 90 % central", tol=1e-9)
    a.cierto(0 < m9["recorrido_200"] < m9["recorrido_contiguas"], "el recorrido crece con los sorteos",
             f"{m9['recorrido_200']:.3f} con 200, {m9['recorrido_contiguas']:.3f} con 1 000")
    mu = m9["muestreo"]
    z0, h0 = math.atanh(m9["contiguas"]["media"]), 1.6448536269514722 / math.sqrt(m9["n_zonas"] - 3)
    a.igual(math.tanh(z0 - h0), mu["lo90"], "intervalo del 90 % de una r con 33 unidades, abajo", tol=1e-6)
    a.igual(math.tanh(z0 + h0), mu["hi90"], "y arriba", tol=1e-6)
    a.igual(mu["hi90"] - mu["lo90"], mu["ancho90"], "y su ancho", tol=1e-9)
    # Las piezas: los municipios del mapa, con pesos y sin ellos.
    pmm = pm[pm.index.isin(set(mun["divipola"]))]
    w_ = pmm["n"].to_numpy(dtype=float) / float(pmm["n"].sum())
    X_, P_ = pmm["x"].to_numpy(), pmm["p"].to_numpy()
    cx_, cp_ = X_ - (w_ * X_).sum(), P_ - (w_ * P_).sum()
    a.igual(float((w_ * cx_ * cp_).sum() / math.sqrt((w_ * cx_ ** 2).sum() * (w_ * cp_ ** 2).sum())),
            m9["piezas"]["r_ponderada"], "r entre los municipios del mapa, pesada", tol=1e-6)
    a.igual(float(np.corrcoef(X_, P_)[0, 1]), m9["piezas"]["r_sin_ponderar"], "y sin pesos", tol=1e-6)
    # LAS PARTES ENTRE ZONAS Y LAS CUATRO MEDIAS DE r, con un muestreador escrito aquí: el grafo de reina sale de
    # la capa con geopandas (no de spdep), y las regiones crecen desde semillas de otro generador.
    import geopandas as gpd
    g2 = gpd.read_file(PROCESADO / "colombia_adm2.gpkg", columns=["shapeID"])
    cods = mun.set_index("shapeID").loc[g2["shapeID"], "divipola"].tolist()
    ia, ib = g2.sindex.query(g2.geometry, predicate="intersects")
    vec = [[] for _ in cods]
    for i_, j_ in zip(ia.tolist(), ib.tolist()):
        if i_ != j_:
            vec[i_].append(j_)
    fila_de = {c: i_ for i_, c in enumerate(pmm.index)}
    sitio = np.array([fila_de.get(c, -1) for c in cods])

    def crece(k):
        z = np.full(len(vec), -1)
        sem = rng.choice(len(vec), k, replace=False)
        z[sem] = np.arange(k)
        fr = [[j_ for j_ in vec[s_] if z[j_] < 0] for s_ in sem]
        while any(fr):
            for q in rng.permutation([q for q in range(k) if fr[q]]):
                fr[q] = [j_ for j_ in fr[q] if z[j_] < 0]
                if not fr[q]:
                    continue
                e_ = fr[q].pop(int(rng.integers(len(fr[q]))))
                z[e_] = q
                fr[q] = sorted(set(fr[q]) | {j_ for j_ in vec[e_] if z[j_] < 0})
        return z

    N_ = pmm["n"].to_numpy(dtype=float)

    def mide(z):
        """Las doce medidas de una partición: r de zona con y sin pesos (cada zona una vez) y, contando a los
        municipios por sus estudiantes y contándolos uno a uno, las tres partes, la r de la identidad y c/√(ab)."""
        ok_ = z >= 0
        f_, sal = np.unique(z[ok_], return_inverse=True)[1], []
        for w in (N_[ok_], np.ones(int(ok_.sum()))):
            mz = np.bincount(f_, weights=w)
            sal.append(float(np.corrcoef(np.bincount(f_, weights=w * X_[ok_]) / mz, np.bincount(f_, weights=w * P_[ok_]) / mz)[0, 1]))
        for w in (N_[ok_], np.ones(int(ok_.sum()))):
            dx_ = X_[ok_] - np.average(X_[ok_], weights=w)
            dp_ = P_[ok_] - np.average(P_[ok_], weights=w)
            mz, sx, sq = (np.bincount(f_, weights=q_) for q_ in (w, w * dx_, w * dp_))
            va, vb, vc = (sx ** 2 / mz).sum(), (sq ** 2 / mz).sum(), (sx * sq / mz).sum()
            fr_ = np.array([va / (w * dx_ ** 2).sum(), vb / (w * dp_ ** 2).sum(), vc / (w * dx_ * dp_).sum()])
            sal += [*(100 * fr_), vc / math.sqrt(va * vb), fr_[2] / math.sqrt(fr_[0] * fr_[1])]
        return [float(q_) for q_ in sal]

    def contigua():
        z, zz = crece(m9["n_zonas"]), np.full(len(pmm), -1)
        zz[sitio[sitio >= 0]] = z[sitio >= 0]
        return zz

    tam_d = np.bincount(pd.factorize(pd.Series(pmm.index).str[:2])[0])
    N_PY, ks_z = 600, [q["zonas"] for q in m9["arbitrarias_por_zonas"]]

    def sortea():
        al_azar = np.repeat(np.arange(len(tam_d)), tam_d)
        return {"contiguas": [mide(contigua()) for _ in range(N_PY)],
                "arbitrarias": [mide(rng.permutation(al_azar)) for _ in range(N_PY)],
                "por_zonas": [[mide(rng.permutation(np.arange(len(pmm)) % k_))[0] for _ in range(N_PY)] for k_ in ks_z]}

    # El sorteo depende del crudo y de este código, NO del JSON que se audita: se guarda con las dos cosas en la
    # llave, o cada mutante del arnés lo repetiría.
    rng = np.random.default_rng(20261215)
    llave = hashlib.sha256(b"".join([X_.tobytes(), P_.tobytes(), N_.tobytes(), sitio.tobytes(), json.dumps([vec, ks_z, m9["n_zonas"]]).encode()]
                                    + [inspect.getsource(q_).encode() for q_ in (crece, mide, contigua, sortea)] + [str(N_PY).encode()])).hexdigest()
    f_s = RAIZ / "precalculo" / "cache" / "audita_cap3_zonas.json"
    guardado = json.loads(f_s.read_text(encoding="utf-8")) if f_s.exists() else {}
    if guardado.get("llave") != llave:
        guardado = {"llave": llave, "sorteo": sortea()}
        f_s.parent.mkdir(parents=True, exist_ok=True)
        f_s.write_text(json.dumps(guardado), encoding="utf-8")
    SO = guardado["sorteo"]
    MED = ("edu", "puntaje", "cov", "r_identidad", "factor")
    sp_de = {"contiguas": sp["contiguas_media"], "arbitrarias": sp["arbitrarias_media"]}
    for fam in ("contiguas", "arbitrarias"):
        m_ = np.array(SO[fam])
        # Cuatro errores de la diferencia entre las dos medias y, en las contiguas, una holgura más: son DOS
        # muestreadores —crecen regiones en otro orden— y no hay por qué esperar la misma distribución exacta.
        def cerca(q, pub, rot, hol):
            med = float(m_[:, q].mean())
            tol_ = 4 * float(m_[:, q].std(ddof=1)) * math.sqrt(1 / N_PY + 1 / m9["n_particiones"]) + (hol if fam == "contiguas" else 0)
            a.cierto(abs(med - pub) < tol_, f"{fam}: {rot}", f"py {med:.3f} ± {tol_:.3f} · R {pub:.3f}")
        cerca(0, m9[fam]["media"], "r media de zona, con pesos", HOL_R)
        cerca(1, sp_de[fam], "r media de zona, sin pesos", HOL_R)
        for b_, cta in enumerate(("por_estudiantes", "por_municipios")):
            pub = m9["partes_entre_zonas"][fam][cta]
            for q, k_ in enumerate(MED):
                cerca(2 + 5 * b_ + q, pub[k_], f"entre zonas, {cta}, {k_}", (HOL_PARTES, HOL_PARTES, HOL_PARTES, HOL_R, 2 * HOL_R)[q])
            pct = 100 * float((m_[:, 6 + 5 * b_] < 1).mean())
            # Cuatro errores binomiales de la diferencia (con un punto de suelo, por si todas caen a un lado).
            t_p = max(1.0, 4 * math.sqrt(pct * (100 - pct) * (1 / N_PY + 1 / m9["n_particiones"])))
            a.cierto(abs(pct - pub["pct_factor_menor_1"]) < t_p, f"{fam}: {cta}, en cuántas c/√(ab) es menor que 1",
                     f"py {pct:.1f} % · R {pub['pct_factor_menor_1']:.1f} %")
    # Con los departamentos no hay sorteo: exacto.
    real_ = mide(pd.factorize(pd.Series(pmm.index).str[:2])[0])
    a.igual(real_[0], m9["r_real"], "departamentos: r de zona con pesos", tol=1e-6)
    a.igual(real_[1], sp["real"], "departamentos: r de zona sin pesos", tol=1e-6)
    for b_, cta in enumerate(("por_estudiantes", "por_municipios")):
        for q, k_ in enumerate(MED):
            a.igual(real_[2 + 5 * b_ + q], m9["partes_entre_zonas"]["real"][cta][k_], f"departamentos: {cta}, {k_}", tol=1e-5)
    # LO QUE LA PROSA AFIRMA, con las dos cuentas (V-01 y V-02).
    for cta in ("por_estudiantes", "por_municipios"):
        fc, fa = (m9["partes_entre_zonas"][f_][cta]["factor"] for f_ in ("contiguas", "arbitrarias"))
        a.cierto(fa - fc > 0.15, f"{cta}: con vecinos queda menos covarianza en proporción a las varianzas", f"{fc:.2f} frente a {fa:.2f}")
    a.cierto(abs(sp["arbitrarias_media"] - m9["piezas"]["r_sin_ponderar"]) < 0.05,
             "contando municipios, al azar se conserva su correlación",
             f"{sp['arbitrarias_media']:.3f} y {m9['piezas']['r_sin_ponderar']:.3f}")
    for q_, sor in zip(m9["arbitrarias_por_zonas"], SO["por_zonas"]):
        med, de = float(np.mean(sor)), float(np.std(sor, ddof=1))
        a.cierto(abs(med - q_["media"]) < 4 * de * math.sqrt(1 / N_PY + 1 / q_["n_rep"]),
                 f"al azar en {q_['zonas']} zonas iguales: r media", f"py {med:.3f} · R {q_['media']:.3f}")
    ap = [q_["media"] for q_ in m9["arbitrarias_por_zonas"]]
    a.cierto(all(x_ > y_ for x_, y_ in zip(ap, ap[1:])) and ap[0] - ap[-1] > 0.15,
             "con pesos, la r de las zonas al azar depende de cuántas sean", " > ".join(f"{q_:.2f}" for q_ in ap))

    # --- Gerrymandering: se recuentan los escaños desde la rejilla
    g = m9["gerrymandering"]
    voto = np.array(g["rejilla"])
    a.igual(len(voto), g["lado"] ** 2, "casillas de la rejilla")
    a.igual(int(voto.sum()), g["n_A"], "votos de A")
    a.igual(int((voto == 0).sum()), g["n_B"], "votos de B")
    a.igual(100.0 * voto.mean(), g["pct_A"], "porcentaje de A", tol=1e-6)
    a.igual(g["escanos_proporcionales"], g["n_distritos"] * voto.mean(),
            "escaños proporcionales", tol=1e-9)
    # Cada ejemplo publicado se recuenta: distritos del tamaño correcto,
    # contiguos, y el nº de escaños que dice.
    lado = g["lado"]
    for ej in g["ejemplos"]:
        z = np.array(ej["particion"])
        tam = [int((z == d).sum()) for d in range(1, g["n_distritos"] + 1)]
        a.cierto(all(t == g["casillas_por_distrito"] for t in tam),
                 f"ejemplo de {ej['escanos_A']} escaños: distritos iguales", str(tam))
        gana = sum(1 for d in range(1, g["n_distritos"] + 1) if voto[z == d].mean() > 0.5)
        a.igual(gana, ej["escanos_A"], f"ejemplo de {ej['escanos_A']} escaños: recuento")
        a.igual(ej["escanos_A"] + ej["escanos_B"], g["n_distritos"],
                f"ejemplo de {ej['escanos_A']} escaños: A + B = distritos")
        # Lo que lee el tablero del módulo: las casillas de A de cada distrito, recontadas desde la rejilla.
        a.cierto(list(ej["votos_A"]) == [int(voto[z == d].sum()) for d in range(1, g["n_distritos"] + 1)],
                 f"ejemplo de {ej['escanos_A']} escaños: casillas de A por distrito, recontadas",
                 str(ej["votos_A"]))
        # Contigüidad por torre, comprobada con una búsqueda en anchura
        ok_cont = True
        for d in range(1, g["n_distritos"] + 1):
            celdas = set(np.flatnonzero(z == d).tolist())
            pila = [next(iter(celdas))]; vistos = set(pila)
            while pila:
                i = pila.pop()
                f, c = divmod(i, lado)
                for j in ((i - lado if f > 0 else None), (i + lado if f < lado - 1 else None),
                          (i - 1 if c > 0 else None), (i + 1 if c < lado - 1 else None)):
                    if j is not None and j in celdas and j not in vistos:
                        vistos.add(j); pila.append(j)
            if vistos != celdas:
                ok_cont = False
        a.cierto(ok_cont, f"ejemplo de {ej['escanos_A']} escaños: distritos contiguos")
    escanos_ej = sorted(e["escanos_A"] for e in g["ejemplos"])
    a.igual(min(escanos_ej), g["escanos_min"], "el mínimo publicado tiene ejemplo")
    a.igual(max(escanos_ej), g["escanos_max"], "el máximo publicado tiene ejemplo")
    a.cierto(g["escanos_max"] > g["escanos_min"],
             "el trazado CAMBIA el resultado con los mismos votos",
             f"{g['escanos_min']} a {g['escanos_max']} de {g['n_distritos']}")
    a.igual(sum(d["n"] for d in g["distribucion"]), g["n_trazados"],
            "la distribución suma los trazados")

    # LA ENUMERACIÓN, por otro camino que el de R. R crece los distritos casilla a casilla; aquí se
    # filtran por conexión TODAS las combinaciones de 5 casillas de las 25 (53 130) y se cubre la
    # rejilla con ellas. Que las dos den 4 006 y el mismo reparto de escaños es lo que sostiene el
    # párrafo «están contadas todas».
    todos = enumera_trazados(lado, g["n_distritos"], g["casillas_por_distrito"])
    a.igual(len(todos), g["n_trazados"], "trazados contiguos: la enumeración independiente")
    gana_por_trazado = [sum(1 for d in range(1, g["n_distritos"] + 1)
                            if voto[np.array(z) == d].mean() > 0.5) for z in todos]
    for dd in g["distribucion"]:
        a.igual(sum(1 for e in gana_por_trazado if e == dd["escanos"]), dd["n"],
                f"trazados que dan {dd['escanos']} escaños a A: el recuento independiente")
        a.igual(100.0 * dd["n"] / len(todos), dd["pct"],
                f"porcentaje de los trazados que dan {dd['escanos']} escaños", tol=1e-8)
    a.cierto(all(tuple(ej["particion"]) in set(todos) for ej in g["ejemplos"]),
             "cada ejemplo publicado es uno de los trazados enumerados",
             "(etiquetados por su primera casilla, como los enumera R)")
    alcanzables = sorted(set(gana_por_trazado))
    a.cierto(alcanzables == sorted(e["escanos_A"] for e in g["ejemplos"]),
             "hay un ejemplo de cada resultado alcanzable", f"resultados posibles {alcanzables}")

    # -----------------------------------------------------------------
    a.titulo("Módulo 11 · el caso de aviso y quién falta del mapa")
    ve = s11.dropna(subset=["estrato", "punt_global", "divipola"])
    em = ve.groupby("divipola").agg(n=("punt_global", "size"),
                                    x=("estrato", "mean"), p=("punt_global", "mean"))
    a.igual(len(ve), D["m11"]["estrato"]["n_estudiantes"], "estudiantes con estrato")
    a.igual(len(em), D["m11"]["estrato"]["n_municipios"], "municipios con estrato")
    for b in D["m11"]["estrato"]["barrido"]:
        s = em[em["n"] >= b["umbral"]]
        a.igual(len(s), b["n_municipios"], f"estrato: municipios con n >= {b['umbral']}")
        a.igual(float(np.corrcoef(s["x"], s["p"])[0, 1]), b["r"],
                f"estrato: r con n >= {b['umbral']}", tol=1e-6)
        z1, h1 = math.atanh(b["r"]), 1.959963984540054 / math.sqrt(len(s) - 3)
        a.cierto(abs(math.tanh(z1 - h1) - b["lo"]) < 1e-6 and abs(math.tanh(z1 + h1) - b["hi"]) < 1e-6,
                 f"estrato: el intervalo del 95 % con n >= {b['umbral']}", f"{b['lo']:+.3f} a {b['hi']:+.3f}")
        a.igual(len(em) - len(s), b["n_fuera"], f"estrato: los que deja fuera n >= {b['umbral']}")
    # AQUÍ SE PEDÍA QUE EL SIGNO SE INVIRTIERA, con una bandera escrita a mano. La r sin filtrar es
    # negativa y no se distingue de cero, y la fuerte exige quitar casi nueve de cada diez municipios.
    bar = {b["umbral"]: b for b in D["m11"]["estrato"]["barrido"]}
    a.cierto(bar[0]["lo"] < 0 < bar[0]["hi"], "estrato: sin filtrar, la r no se distingue de cero",
             f"{bar[0]['lo']:+.3f} a {bar[0]['hi']:+.3f}")
    a.cierto(bar[1000]["lo"] > 0.4, "estrato: con los grandes, positiva y fuerte", f"desde {bar[1000]['lo']:+.3f}")
    a.igual(100.0 * bar[1000]["n_fuera"] / len(em), D["m11"]["estrato"]["pct_fuera_umbral_1000"],
            "estrato: qué parte de los municipios hay que quitar", tol=1e-6)

    huer = s11.dropna(subset=["divipola"])
    huer = huer[~huer["divipola"].isin(set(mun["divipola"]))]
    a.igual(len(huer), D["m11"]["sin_poligono"]["n_estudiantes"],
            "estudiantes cuyo municipio no está en el mapa")
    a.igual(huer["divipola"].nunique(), D["m11"]["sin_poligono"]["n_codigos"],
            "códigos DIVIPOLA sin polígono")
    a.igual(100.0 * len(huer) / len(s11), D["m11"]["sin_poligono"]["pct_cohorte"],
            "y su porcentaje de la cohorte", tol=1e-6)
    a.cierto(len(D["m11"]["sin_poligono"]["casos_documentados"]) >= 2,
             "los casos territoriales vienen documentados",
             f"{len(D['m11']['sin_poligono']['casos_documentados'])} casos")
    # Los dos casos históricos: se exige FUENTE, que es la regla del §6
    for c in D["m11"]["casos_citados"]:
        a.cierto(bool(c.get("fuente")) and bool(c.get("url")),
                 f"caso citado '{c['id']}': lleva fuente y URL", c.get("fuente", "")[:40])
        # ... y ninguna lección atribuida mientras no haya un pasaje leído que la sostenga (es de R4).
        a.cierto(bool(c.get("que_es")) and "leccion" not in c and "anos" not in c,
                 f"caso citado '{c['id']}': dice qué es, sin lección")

    # -----------------------------------------------------------------
    a.titulo("Los mapas")
    kb_total = 0.0
    for nombre, mapa in M.items():
        if nombre == "meta":
            continue
        kb_total += audita_geomapa(a, mapa, nombre, presupuesto_kb=260.0)

    muni = M["municipios"]
    a.igual(muni["n"], 1122, "el mapa municipal trae los 1 122")
    a.igual(muni["q"], 1024, "y va a la cuantización reducida declarada")
    a.igual(len(muni["geom"]), 1122, "un rasgo de geometría por municipio")
    ids = [c["id"] for c in muni["capas"]]
    a.cierto(ids == ["desercion", "conteo", "tasa", "presencia"],
             "las cuatro capas sobre una sola geometría", str(ids))
    for cp in muni["capas"]:
        a.igual(len(cp["valor"]), 1122, f"capa {cp['id']}: un valor por municipio")
        a.igual(len(cp["clase"]), 1122, f"capa {cp['id']}: una clase por municipio")
        # LA COMPROBACIÓN QUE ATA LOS CORTES AL DATO: no basta con que los
        # cortes estén ordenados; hay que confrontarlos con la asignación.
        cortes, val, cls = cp["cortes"], cp["valor"], cp["clase"]
        a.cierto(all(x <= y for x, y in zip(cortes, cortes[1:])),
                 f"capa {cp['id']}: cortes ordenados", f"{len(cortes)} cortes")
        malos = 0
        for x, k in zip(val, cls):
            if x is None or k is None:
                continue
            lo, hi = cortes[k - 1], cortes[k]
            if not (lo - 1e-9 <= x <= hi + 1e-9):
                malos += 1
        a.igual(malos, 0, f"capa {cp['id']}: cada valor cae en su intervalo")
        n_nulos = sum(1 for x in val if x is None)
        a.igual(n_nulos, cp["n_sin_dato"], f"capa {cp['id']}: los sin dato declarados")
        a.igual(sum(cp["tam"]), 1122 - n_nulos, f"capa {cp['id']}: las clases reparten el resto")
    vistas = muni["capas"][0].get("vistas", [])
    a.igual(len(vistas), 5, "la deserción trae los cinco esquemas como vistas")
    # Las vistas son SIEMPRE una lista, nunca un objeto con nombres: dos
    # formas para lo mismo obligarían al navegador a distinguirlas.
    for nom, m0 in (("municipios", muni["capas"][0]), ("nc_esquemas", M["nc_esquemas"])):
        a.cierto(isinstance(m0.get("vistas"), list),
                 f"{nom}: las vistas van como lista, no como objeto",
                 type(m0.get("vistas")).__name__)
    a.cierto(len({v["estilo"] for v in vistas}) == 5,
             "y los cinco estilos son distintos", str([v["estilo"] for v in vistas]))

    dc = M["dep_coropleto"]
    sup = {s["id"]: s for s in dc.get("superpuestos", [])}
    a.cierto(set(sup) == {"simbolos", "densidad"},
             "el mapa departamental lleva las dos capas superpuestas", str(list(sup)))
    a.igual(sup["simbolos"]["n"], 33, "un símbolo por departamento")
    a.igual(sup["densidad"]["n"], D["m7"]["dot_density"]["n_puntos"], "los puntos del dot density")
    for s in sup.values():
        a.cierto(s["modo"] in ("simbolo", "densidad"),
                 f"superpuesta {s['id']}: el modo va declarado desde R", s["modo"])
        a.igual(len(s["pts"]), 2 * s["n"], f"superpuesta {s['id']}: dos coordenadas por punto")

    # La caja COMPARTIDA del módulo 7: si no lo fuera, el navegador
    # reescalaría cada cartograma y desaparecería lo que enseñan.
    cajas7 = {k: tuple(M[k]["caja"]) for k in
              ("dep_coropleto", "dep_ncont", "dep_dorling", "dep_cont", "dep_hexbin")}
    a.igual(len(set(cajas7.values())), 1,
            "los cinco mapas del módulo 7 comparten caja")
    # Y la comprobación que puede fallar de verdad: el cartograma tiene
    # que ocupar MENOS lienzo que el coropleto.
    def extension(m):
        g = [c for f in m["geom"] for p in f for c in p]
        xs, ys = g[0::2], g[1::2]
        return (max(xs) - min(xs)) * (max(ys) - min(ys))
    a.cierto(extension(M["dep_ncont"]) < extension(M["dep_coropleto"]),
             "Olson ocupa menos lienzo que el coropleto",
             f"{extension(M['dep_ncont'])} < {extension(M['dep_coropleto'])}")

    a.igual(M["nc_esquemas"]["n"], 100, "el mapa de nc trae los 100 condados")
    a.igual(len(M["nc_esquemas"]["vistas"]), 5, "y sus cinco esquemas")
    a.cierto(kb_total <= 260, "los mapas caben en el presupuesto declarado del capítulo",
             f"{kb_total:.1f} KB de 260")

    # -----------------------------------------------------------------
    a.titulo("Lo que se ve en cada mapa")
    # «Describir el mapa» (2026-11-02): lo que R publica en `visto` para que
    # el ensamblador escriba qué se VE en cada mapa —dónde cae la clase más
    # oscura de cada esquema, qué departamentos encoge cada cartograma, qué
    # municipios no tienen estudiantes—. Se rehace aquí: los extremos del
    # puntaje desde los microdatos, las zonas desde la capa municipal con
    # geopandas, y las áreas de los cartogramas desde el CSV y la geometría
    # publicada, decodificada.
    import unicodedata
    from collections import Counter
    import geopandas as gpd
    from describe_mapa import zona_por_tercios

    def _ascii(s):
        return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()

    def _zona(x, y, caja):
        return zona_por_tercios((x - caja[0]) / (caja[2] - caja[0]),
                                1 - (y - caja[1]) / (caja[3] - caja[1]))

    def _real(qx, qy, caja, q):
        """De la cuantización de `geo_qxy` (un cuadrado centrado en la caja, y hacia arriba) a coordenadas."""
        r = max(caja[2] - caja[0], caja[3] - caja[1])
        cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
        return cx - r / 2 + qx / q * r, cy - r / 2 + qy / q * r

    def _top(cuenta, k=3):
        return sorted(cuenta.items(), key=lambda kv: (-kv[1], _ascii(kv[0])))[:k]

    V = D["visto"]
    capas = {c["id"]: c for c in M["municipios"]["capas"]}

    # Módulo 2: los extremos del puntaje medio, desde los microdatos.
    V2 = V["m2"]
    llave = mun.set_index("divipola")
    ag = agr.copy()
    ag["municipio"] = [llave.loc[d, "municipio"] for d in ag.index]
    ag["depto"] = [llave.loc[d, "departamento"] for d in ag.index]
    for clave, asc, que in (("tasa_altos", False, "más altos"), ("tasa_bajos", True, "más bajos")):
        esp = ag.sort_values("mean", ascending=asc).head(3)
        pub = V2[clave]
        ok = len(pub) == 3 and all(
            _ascii(p["municipio"]) == _ascii(m) and _ascii(p["depto"]) == _ascii(dd)
            and p["n"] == int(s) and abs(p["punt"] - x) < 1e-6
            for p, (m, dd, s, x) in zip(pub, zip(esp["municipio"], esp["depto"], esp["size"], esp["mean"])))
        a.cierto(ok, f"visto: los tres puntajes medios {que}",
                 ", ".join(f"{m} {int(s)} {x:.1f}" for m, s, x in zip(esp["municipio"], esp["size"], esp["mean"])))
    a.igual(float(ag["size"].median()), V2["mediana_n"], "visto: la mediana de estudiantes por municipio")
    # Toda comprobación nueva sobre una capa recalculada lleva su guarda de
    # «la capa está entera»: el arnés le quita valores a propósito, y un
    # auditor que revienta no informa de nada (la lección del cap. 5, R3).
    ct = capas["conteo"]
    if len(ct["valor"]) == len(ct["clase"]) == 1122:
        top_ct = max(k for k in ct["clase"] if k is not None)
        alta = [i for i, k in enumerate(ct["clase"]) if k == top_ct]
        tot = sum(x for x in ct["valor"] if x is not None)
        a.igual(len(alta), V2["conteo_alta_n"], "visto: municipios de la clase más alta del conteo")
        a.igual(100 * sum(ct["valor"][i] or 0 for i in alta) / tot, V2["conteo_alta_pct_estudiantes"],
                "visto: y su parte de los estudiantes", tol=1e-6)
    else:
        a.cierto(False, "visto: la capa del conteo está entera",
                 f"{len(ct['valor'])} valores y {len(ct['clase'])} clases para 1122 municipios")

    # Módulo 4: la clase más oscura de cada esquema, por zona y departamento,
    # con los centroides de la capa municipal (el del polígono mayor, como R).
    g = gpd.read_file(PROCESADO / "colombia_adm2.gpkg")
    ll = mun.set_index("shapeID") if "shapeID" in mun.columns else None
    if ll is None:
        ll = pd.read_csv(PROCESADO / "municipios_llave.csv", dtype=str).set_index("shapeID")
    g_mun = [ll.loc[s, "municipio"] for s in g["shapeID"]]
    g_dep = [ll.loc[s, "departamento"] for s in g["shapeID"]]
    a.cierto([_ascii(x) for x in g_mun] == [_ascii(x) for x in M["municipios"]["etiquetas"]],
             "visto: la capa y el mapa municipal, en el mismo orden", f"{len(g_mun)} municipios")

    def _centro(geom):
        if geom.geom_type == "MultiPolygon":
            geom = max(geom.geoms, key=lambda pp: pp.area)
        return geom.centroid

    cen = [_centro(x) for x in g.geometry]
    zonas_m = [_zona(c.x, c.y, M["municipios"]["caja"]) for c in cen]
    osc = {o["estilo"]: o for o in V["m4"]["oscura"]}
    for vv in capas["desercion"]["vistas"]:
        if len(vv["clase"]) != len(zonas_m):
            a.cierto(False, f"visto: deserción, {vv['estilo']}: la clase más oscura",
                     f"{len(vv['clase'])} clases para {len(zonas_m)} municipios")
            continue
        top = max(k for k in vv["clase"] if k is not None)
        en = [i for i, k in enumerate(vv["clase"]) if k == top]
        zt, dt = Counter(zonas_m[i] for i in en), Counter(g_dep[i] for i in en)
        o = osc.get(vv["estilo"], {})
        pub_z = list(zip(o.get("zonas", []), o.get("zonas_n", [])))
        ok = (o.get("n") == len(en) and o.get("clase") == top
              and sorted(pub_z) == sorted(zt.items())
              and [k for _, k in _top(dt)] == list(o.get("deptos_n", []))
              and all(dt.get(next((x for x in dt if _ascii(x) == _ascii(dd)), None), -1) == k
                      for dd, k in zip(o.get("deptos", []), o.get("deptos_n", []))))
        if len(en) <= 3:
            ok = ok and [(_ascii(g_mun[i]), _ascii(g_dep[i])) for i in en] == [
                (_ascii(m), _ascii(dd)) for m, dd in zip(o.get("municipios", []), o.get("municipios_depto", []))]
        a.cierto(ok, f"visto: deserción, {vv['estilo']}: la clase más oscura",
                 f"{len(en)} municipios · " + ", ".join(f"{z} {k}" for z, k in _top(zt, 4)))

    # Módulo 7: las partes del área y de los estudiantes, departamento a departamento.
    V7 = V["m7"]
    depc = dep.set_index("departamento")
    nom7 = V7["departamento"]
    est = [float(depc.loc[d0, "n_est"]) for d0 in nom7]
    are = [float(depc.loc[d0, "area_km2"]) for d0 in nom7]
    p_est = [100 * x / sum(est) for x in est]
    p_are = [100 * x / sum(are) for x in are]
    dif = lambda u, w: max(abs(x - y) for x, y in zip(u, w))
    a.cierto(dif(p_est, V7["est_pct"]) < 1e-6, "visto: la parte de los estudiantes, por departamento",
             f"peor dif {dif(p_est, V7['est_pct']):.1e}")
    a.cierto(dif(p_are, V7["area_pct_mapa"]) < 1e-4, "visto: la parte del área, por departamento",
             f"peor dif {dif(p_are, V7['area_pct_mapa']):.1e}")
    a.cierto(dif(V7["area_pct_ncont"], p_est) < 1e-6 and dif(V7["area_pct_dorling"], p_est) < 1e-6,
             "visto: Olson y Dorling, área igual a estudiantes")

    def _areas(m):
        """El área de cada rasgo de un mapa publicado, por la fórmula del cordón, en su cuantización."""
        out = []
        for rasgo in m["geom"]:
            tot_a = 0.0
            for parte in rasgo:
                xs, ys, ax, ay = [], [], 0, 0
                for i in range(0, len(parte), 2):
                    ax = parte[i] if (i == 0 or m.get("codificacion") != "delta") else ax + parte[i]
                    ay = parte[i + 1] if (i == 0 or m.get("codificacion") != "delta") else ay + parte[i + 1]
                    xs.append(ax); ys.append(ay)
                tot_a += abs(sum(xs[i] * ys[i - 1] - xs[i - 1] * ys[i] for i in range(len(xs)))) / 2
            out.append(tot_a)
        return out

    ac = _areas(M["dep_cont"])
    p_ac = [100 * x / sum(ac) for x in ac]
    orden = [M["dep_cont"]["etiquetas"].index(d0) for d0 in nom7]
    # 0.2 puntos de tolerancia, MEDIDOS: la geometría publicada va simplificada
    # a 1 400 vértices, y eso solo ya aparta del área de R 0.03 puntos en el
    # coropleto, 0.09 en el Olson y 0.14 en el contiguo (Risaralda y Caldas,
    # pequeños y quebrados). Un dato cambiado de sitio se mueve mucho más.
    a.cierto(dif([p_ac[i] for i in orden], V7["area_pct_cont"]) < 0.2,
             "visto: el contiguo, desde su geometría publicada",
             f"peor dif {dif([p_ac[i] for i in orden], V7['area_pct_cont']):.3f} puntos")
    cl = M["dep_coropleto"]["clase"]
    baja = [M["dep_coropleto"]["etiquetas"][i] for i, k in enumerate(cl) if k == min(cl)]
    a.igual(sum(p_are[nom7.index(d0)] for d0 in baja), V7["clase_baja_area_pct"],
            "visto: el área de la clase más clara", tol=1e-4)
    a.igual(sum(p_est[nom7.index(d0)] for d0 in baja), V7["clase_baja_est_pct"],
            "visto: y sus estudiantes", tol=1e-6)
    dc = M["dep_coropleto"]
    den = next(s for s in dc["superpuestos"] if s["id"] == "densidad")
    zp = Counter(_zona(*_real(den["pts"][i], den["pts"][i + 1], dc["caja"], dc["q"]), dc["caja"])
                 for i in range(0, len(den["pts"]), 2))
    a.cierto(sorted(zip(V7["puntos_zonas"], V7["puntos_zonas_n"])) == sorted(zp.items()),
             "visto: los puntos del dot density, por zona", ", ".join(f"{z} {k}" for z, k in _top(zp, 4)))
    hx = M["dep_hexbin"]
    a.igual(max(hx["valor"]), V7["hex_max"], "visto: el hexágono más oscuro", tol=1e-6)
    a.cierto(V7["hex_max_aporta"] in nom7 and 50 < V7["hex_max_aporta_pct"] <= 100
             and est[nom7.index(V7["hex_max_aporta"])] >= V7["hex_max"] * V7["hex_max_aporta_pct"] / 100 - 1e-6,
             "visto: quién lo aporta cabe en sus estudiantes",
             f"{V7['hex_max_aporta']} {V7['hex_max_aporta_pct']:.1f} %")

    # Módulo 11: los municipios sin un solo estudiante.
    con_est = set(s11["divipola"].dropna())
    sin = [i for i, s in enumerate(g["shapeID"]) if ll.loc[s, "divipola"] not in con_est]
    pub = V["m11"]["sin_estudiantes"]
    a.cierto([(_ascii(g_mun[i]), _ascii(g_dep[i]), zonas_m[i]) for i in sin]
             == [(_ascii(x["municipio"]), _ascii(x["depto"]), x["zona"]) for x in pub],
             "visto: los municipios sin un solo estudiante",
             ", ".join(g_mun[i] for i in sin))

    # -----------------------------------------------------------------
    a.titulo("Los ejercicios")
    a.igual(S["capitulo"], 3, "el JSON de soluciones es del capítulo 3")
    a.igual(len(S["ejercicios"]), 4, "cuatro ejercicios, el molde del capítulo 1")
    for i, e in enumerate(S["ejercicios"], 1):
        a.cierto(bool(e.get("enunciado")) and bool(e.get("lectura")),
                 f"E{i}: tiene enunciado y lectura", e["titulo"])
        a.cierto(len(e.get("pasos", [])) >= 3, f"E{i}: al menos tres pasos",
                 f"{len(e.get('pasos', []))} pasos")
        a.cierto(bool(e.get("solucion")), f"E{i}: tiene solución calculada")
    # Si a un ejercicio le falta la solución, se INFORMA: sin esto el auditor moría con un KeyError.
    CLAVES = ("n_camaleon", "medianas", "brecha_ponderada", "barrido")
    entero = len(S["ejercicios"]) == 4 and all(k_ in e["solucion"] for k_, e in zip(CLAVES, S["ejercicios"]))
    a.cierto(entero, "los cuatro ejercicios traen la solución que se rehace")
    if entero:
        # E1, REHECHO AQUÍ EN LOS DOS CONVENIOS (2026-12-14). La respuesta era 291 y salía casi entera de
        # Head/tails, que da 2 clases en classInt y 8 en mapclassify. Ahora solo cuentan las
        # configuraciones que entregan k, y la respuesta tiene que ser la misma en R y en Python.
        e1 = S["ejercicios"][0]["solucion"]
        valen = [r for r in rej if r["esquema"] != "headtails" and r["n_clases"] == r["k"]]
        a.igual(len(valen), e1["n_configuraciones"], "E1: las configuraciones que entregan k")
        a.igual(sum(1 for r in rej if r["esquema"] != "headtails"), e1["n_probadas"], "E1: las probadas")

        def extremos(clases):
            alta, baja = np.zeros(len(des), bool), np.zeros(len(des), bool)
            for k_ in ks_todas:
                for c_ in clases(k_):
                    alta |= c_ == k_ - 1
                    baja |= c_ == 0
            return alta, baja

        en_r = extremos(lambda k_: (clase_izq(des, np.linspace(des.min(), des.max(), k_ + 1)),
                                    clase_izq(des, np.quantile(des, np.linspace(0, 1, k_ + 1))), mc.FisherJenks(des, k=k_).yb))
        en_py = extremos(lambda k_: (mc.EqualInterval(des, k=k_).yb, mc.Quantiles(des, k=k_).yb,
                                     mc.FisherJenks(des, k=k_).yb))
        for nom, (al, ba) in (("classInt", en_r), ("mapclassify", en_py)):
            a.igual(int(al.sum()), e1["n_alcanza_alta"], f"E1, {nom}: alcanzan la más alta")
            a.igual(int(ba.sum()), e1["n_alcanza_baja"], f"E1, {nom}: alcanzan la más baja")
            a.igual(int((al & ba).sum()), e1["n_camaleon"], f"E1, {nom}: alcanzan las dos")
        a.cierto(bool(np.array_equal(en_r[0] & en_r[1], en_py[0] & en_py[1])),
                 "E1: en R y en Python son los mismos municipios")
        cam = des[en_r[0] & en_r[1]]
        a.cierto(abs(cam.min() - e1["desercion_camaleones"]["min"]) < 1e-9
                 and abs(cam.max() - e1["desercion_camaleones"]["max"]) < 1e-9, "E1: entre qué valores están")
        a.cierto(0 < e1["recorrido_medio"] < 1, "E1: el recorrido medio, entre 0 y 1", f"{e1['recorrido_medio']}")
        a.igual(100 * e1["n_camaleon"] / e1["n"], e1["pct_camaleon"], "E1: su porcentaje", tol=1e-6)
        ej1 = e1["ejemplo"]
        tam_de = lambda cfg_: next(r["tam"] for r in valen if f"{r['esquema']}/k={r['k']}" == cfg_)
        a.cierto(tam_de(ej1["config_alta"])[-1] == ej1["tam_clase_alta"]
                 and tam_de(ej1["config_baja"])[0] == ej1["tam_clase_baja"]
                 and abs(ej1["desercion"] - cam.max()) < 1e-9
                 and int((des < ej1["desercion"]).sum()) == ej1["n_por_debajo"],
                 "E1: el ejemplo y el tamaño de sus dos clases",
                 f"{ej1['municipio']}: {ej1['tam_clase_alta']} y {ej1['tam_clase_baja']}")
        a.igual(100.0 * ej1["tam_clase_baja"] / e1["n"], ej1["pct_clase_baja"], "E1: su clase baja, en %", tol=1e-6)
        # «Con clases de un cuarto no queda ninguno»: si la clase alta tiene como mucho un cuarto, nadie de
        # la mitad de abajo entra en ella, y al revés; basta con mirar los tamaños.
        a.igual(e1["n_camaleon_cuarto"], 0, "E1: con clases de un cuarto, ninguno")
        # E2: los tamaños de los extremos son los del módulo 2.
        e2 = S["ejercicios"][1]["solucion"]
        a.cierto(e2["medianas"] == {"todos": T["n_mediana"], "altos": T["altos"]["n_mediana"],
                                    "bajos": T["bajos"]["n_mediana"]}
                 and e2["n_top20_pequenos"] == T["altos"]["n_pocos"] and e2["n_bajos20_pequenos"] == T["bajos"]["n_pocos"],
                 "E2: los extremos, como en el módulo 2", str(e2["medianas"]))
        # E3: lo que se agrupa son los municipios, y sin ponderador la brecha crece.
        e3 = S["ejercicios"][2]["solucion"]
        a.cierto(abs(e3["r_municipios_sin_ponderar"] - m9["piezas"]["r_sin_ponderar"]) < 1e-9
                 and abs(e3["r_real_sin_ponderar"] - sp["real"]) < 1e-9, "E3: las piezas y la real, como en el módulo 9")
        a.cierto(e3["sin_ponderar"]["brecha"] > e3["brecha_ponderada"] > 0, "E3: sin ponderador la brecha crece",
                 f"{e3['brecha_ponderada']:.3f} -> {e3['sin_ponderar']['brecha']:.3f}")
        # Las cuatro medias, contra el sorteo de este guion (módulo 9) y con el error de las réplicas del ejercicio.
        for fam in ("contiguas", "arbitrarias"):
            for q, pub in enumerate((e3[fam]["media"], e3["sin_ponderar"][fam])):
                col = np.array(SO[fam])[:, q]
                tol_ = 4 * float(col.std(ddof=1)) * math.sqrt(1 / len(col) + 1 / e3["n_replicas"]) + (HOL_R if fam == "contiguas" else 0)
                a.cierto(abs(float(col.mean()) - pub) < tol_, f"E3: {fam}, media {'sin' if q else 'con'} pesos",
                         f"py {float(col.mean()):.3f} ± {tol_:.3f} · R {pub:.3f}")
        bajo = float((np.array(SO["contiguas"])[:, 1] <= e3["r_real_sin_ponderar"]).mean())
        a.cierto(bajo > 0.95, "E3: sin pesos, la real queda por encima de casi todos los trazados contiguos", f"{100 * bajo:.1f} %")
        # E4: cada r con su intervalo, y nada de «cambio de signo» si los intervalos tocan el cero.
        e4 = S["ejercicios"][3]["solucion"]
        for b in e4["barrido"]:
            z1, h1 = math.atanh(b["r"]), 1.959963984540054 / math.sqrt(b["n_municipios"] - 3)
            a.cierto(abs(math.tanh(z1 - h1) - b["lo"]) < 1e-6 and abs(math.tanh(z1 + h1) - b["hi"]) < 1e-6,
                     f"E4: el intervalo con n >= {b['umbral']}", f"{b['lo']:+.3f} a {b['hi']:+.3f}")
        a.igual(sum(1 for b in e4["barrido"] if b["lo"] < 0 < b["hi"]), e4["n_intervalos_con_cero"],
                "E4: intervalos que contienen el cero")
        a.cierto(e4["cambia_de_signo"] == (any(b["hi"] < 0 for b in e4["barrido"]) and any(b["lo"] > 0 for b in e4["barrido"])),
                 "E4: el cambio de signo exige dos intervalos a cada lado", str(e4["cambia_de_signo"]))

    # -----------------------------------------------------------------
    a.titulo("Formato")
    for nombre, obj in (("datos", D), ("mapas", M), ("soluciones", S)):
        nans = list(sin_nan(obj))
        a.cierto(not nans, f"{nombre}: sin NaN ni infinitos", str(nans[:3]))
    txt = p_datos.read_text(encoding="utf-8")
    a.cierto("Ã" not in txt and "�" not in txt,
             "datos: las tildes están intactas en el archivo")
    a.cierto("ó" in txt or "í" in txt, "y hay tildes de verdad que comprobar")

    # El redondeo: el JSON guarda con holgura por debajo de lo que la
    # prosa publica (5 decimales). Sobre magnitudes grandes la
    # comprobación es INCAPAZ de fallar —un double no lleva 10 decimales
    # si ya gasta siete cifras enteras—, así que se limita a los números
    # de orden 1, que es donde el redondeo importa.
    excesivos = [(r, n) for r, n in decimales(D) if n > 10]
    a.cierto(not excesivos, "datos: ningún flotante pasa de 10 decimales",
             str(excesivos[:3]))
    a.salta("el tope de decimales sobre magnitudes de 7 cifras enteras",
            "un double no puede llevar 10 decimales ahí: la comprobación no podría fallar")

    a.igual(D["meta"]["capitulo"], 3, "la metainformación dice capítulo 3")
    a.cierto(D["meta"]["n_anclas"] >= 10, "el generador comprobó sus anclas",
             f"{D['meta']['n_anclas']} anclas")
    sem = D["meta"]["semillas"]
    a.cierto(len(set(sem.values())) == len(sem),
             "las semillas del capítulo son todas distintas", str(sem))

    return a.cierre()


if __name__ == "__main__":
    sys.exit(main())
