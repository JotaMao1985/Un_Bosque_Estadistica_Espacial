#!/usr/bin/env python3
"""
audita_cap4.py — auditoría independiente del precálculo del capítulo 4 (T3.1b)

Material de Estadística Espacial 2026-II (20929).

NO comprueba que los JSON existan: comprueba que sus NÚMEROS sean ciertos,
por caminos que no pasan por R ni por spatstat.

POR QUÉ EN PYTHON, y qué significa «independiente» AQUÍ. Es la lección de
A.10: un control que comparte el entorno con lo que audita no es un
control. En este capítulo la independencia es más fuerte que en ninguno
anterior, porque **la función K de Ripley se vuelve a implementar entera**:

  · las distancias entre puntos salen de scipy.spatial, no de spatstat;
  · el peso de la corrección de traslación se escribe AQUÍ con su fórmula
    cerrada para ventanas rectangulares —(a-|dx|)(b-|dy|)—, que es una
    segunda derivación de la misma matemática, no una llamada a la misma;
  · los conteos por cuadrante se binan aquí con el convenio de `cut()`,
    reproducido a mano;
  · las esperanzas de cada celda salen de recortar la celda contra la
    ventana con shapely;
  · la Poisson del módulo 4 la pone scipy.stats.

TRES CONVENIOS QUE SE FIJARON MIDIENDO, NO SUPONIENDO. Los tres se
probaron contra las cifras publicadas antes de escribir una línea de esto,
y cada uno costaba una auditoría entera de falsos fallos:

  1. LA NORMALIZACIÓN ES n(n-1), NO n². Con n² la K recalculada se separa
     un 2 % de la publicada en `cells` y en `redwood`; con n(n-1) coincide
     a 5e-6, que es el redondeo a 6 cifras significativas del JSON.
  2. SE CUENTA CON `<=`, NO CON `<`. Lo decide `cells`, que tiene una
     pareja a distancia exactamente igual a un nodo de la rejilla (r =
     0,125) y spatstat la INCLUYE: con `<` la K cae un 16 % en ese nodo.
  3. EL ÚLTIMO NODO ES OTRA HISTORIA. `japanesepines` tiene DOCE parejas
     a distancia exactamente r_max = 0,25 —sus coordenadas están a dos
     decimales— y ahí spatstat NO las cuenta, al revés que en los nodos
     interiores. En todos los demás nodos el acuerdo es de 4e-6; solo en
     ése se va al 1,5 %. No se disimula con una tolerancia ancha: el
     auditor DETECTA los empates exactos y salta ese nodo diciéndolo.

HASTA DÓNDE LLEGA LA INDEPENDENCIA, DECLARADO Y NO INSINUADO
  · TOTAL para K, las distancias al vecino más próximo, Clark-Evans, la G
    empírica, los cuadrantes, el chi2 y toda la aritmética.
  · PARCIAL para las áreas: GEOS es el MISMO motor en los dos lados
    (shapely y sf lo llaman igual). Se verifica el ANÁLISIS de lo que GEOS
    devolvió, no que GEOS acierte.
  · NULA para `pcf` (g) y para los estimadores Kaplan-Meier de G y F: son
    suavizados y estimadores de supervivencia con convenios internos de
    spatstat, y no hay segunda implementación. Lo que sí se comprueba son
    sus PROPIEDADES: que g teórica valga 1, que G empírica en r = 0 sea
    exactamente la fracción de puntos coincidentes, y que los resúmenes
    publicados correspondan a las curvas publicadas.
  · NULA para las envolventes: dependen del generador de números
    aleatorios de R. Se auditan sus PROPIEDADES —orden de la banda,
    niveles, p mínimo, monotonías que el capítulo afirma— y no sus valores.
  · NULA, y declarada dos veces, para los TIEMPOS del módulo 10: dependen
    de la máquina. Lo que se audita es la relación entre ellos.

Ejecutar con el Python de geo_env (el que tiene geopandas):
    "$(python3 -c 'import json;print(json.load(open("precalculo/versiones_py.json"))["ejecutable"])')" \\
        precalculo/audita_cap4.py

LOS RÓTULOS TIENEN PRESUPUESTO: 57 CARACTERES, PREFIJO INCLUIDO.
`Auditoria.cierto()` rellena el rótulo hasta 58 antes del detalle, así que
uno de 58 o más queda pegado a su detalle por un solo espacio y
`prueba_auditor_base.py` —que lee este informe con una expresión regular
para saber qué comprobaciones se han visto fallar— no puede separarlos.
El detalle cambia entre la pasada limpia y la rota, así que la
comprobación deja de contarse como cubierta AUNQUE HAYA FALLADO. No rompe
nada que se vea: corrompe el recuento de cobertura, en silencio.

Este archivo llegó a tener 82 rótulos pasados, el que más de los cuatro.
Se acortaron el 2026-08-24 sin perder nada: el matiz que sobraba bajó al
DETALLE, que no paga presupuesto —«sin corregir parecía menos agregado»
se lee mejor al lado del `1.02 < 1.14` que lo sostiene—, o a un comentario
cuando era una nota para quien lee el código y no para quien lee el
informe. Catorce quedan entre 55 y 57: al añadir o renombrar cualquier
cosa aquí, medir. Desde este mismo día el arnés lo avisa solo
(`avisa_rotulos_largos()` en `prueba_auditor_base.py`).
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import subprocess
import sys
import tempfile
import warnings

warnings.filterwarnings("ignore")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from audita_base import (Auditoria, audita_geomapa, carga as _carga,
                         decimales, sin_nan)

import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist
from scipy import stats
from scipy.stats import chi2 as chi2_dist, poisson
import shapely
from shapely.geometry import Point, box
from shapely.prepared import prep

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PRECALCULO = RAIZ / "precalculo"
SALIDAS = PRECALCULO / "salidas"
PROCESADO = RAIZ / "datos" / "procesado"

# El JSON publica las curvas con 6 cifras significativas, y K crece como
# r²: sobre una curva empinada, ese redondeo se amplifica. La tolerancia
# relativa de las curvas es 1e-4 por eso y no por comodidad; las cifras
# sueltas se exigen a 1e-6 como en el resto del proyecto.
TOL_CURVA = 1e-4


def _log_sf_chi2(x: float, gl: int) -> float:
    """log P(χ² con `gl` grados > x), sin desbordar cuando p no cabe en la máquina."""
    v = float(chi2_dist.logsf(x, gl))
    if math.isfinite(v):
        return v
    # Fracción continua de la gamma incompleta superior (Lentz), en logaritmos.
    a, z = gl / 2, x / 2
    b = z + 1 - a
    c, d = 1e300, 1 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = 1 / (an * d + b)
        c = b + an / c
        h *= d * c
        if abs(d * c - 1) < 1e-14:
            break
    return -z + a * math.log(z) - math.lgamma(a) + math.log(h)


def carga(var: str, nombre: str):
    return _carga(var, nombre, SALIDAS)


# =====================================================================
# El convenio de celda de `cut()`, reproducido a mano
#
# `quadratcount()` bina con `cut()`: intervalos abiertos por la izquierda
# y cerrados por la derecha, con el más bajo cerrado por los dos lados.
# Reproducirlo aquí es lo que hace que este control sea un control: si se
# llamara a la misma función que el generador, no comprobaría nada.
# =====================================================================
def celda_cut(v, lo, hi, n):
    bordes = np.linspace(lo, hi, n + 1)
    idx = np.searchsorted(bordes, v, side="left") - 1
    idx = np.clip(idx, 0, n - 1)          # include.lowest para el borde bajo
    return idx


def conteos_rejilla(x, y, caja, nx, ny):
    """La matriz de conteos por celda, con el convenio de `cut()`."""
    ix = celda_cut(x, caja[0], caja[2], nx)
    iy = celda_cut(y, caja[1], caja[3], ny)
    m = np.zeros((nx, ny), dtype=int)
    np.add.at(m, (ix, iy), 1)
    return m


def areas_celdas(poligono, caja, nx, ny):
    """Área de cada celda RECORTADA contra la ventana, con shapely."""
    bx = np.linspace(caja[0], caja[2], nx + 1)
    by = np.linspace(caja[1], caja[3], ny + 1)
    a = np.zeros((nx, ny))
    for i in range(nx):
        for j in range(ny):
            a[i, j] = poligono.intersection(
                box(bx[i], by[j], bx[i + 1], by[j + 1])).area
    return a


def chi2_cuadrantes(obs, esp):
    ok = esp > 0
    return float(np.sum((obs[ok] - esp[ok]) ** 2 / esp[ok])), int(np.sum(ok))


# =====================================================================
# La K de Ripley, reimplementada
# =====================================================================
def k_traslacion_rect(x, y, caja, r_nodos, n_fino=513):
    """K con corrección de traslación sobre una ventana RECTANGULAR.

    El peso de traslación es el área de solape de la ventana consigo misma
    desplazada por el vector que une los dos puntos. Para un rectángulo
    a x b eso es exactamente (a-|dx|)(b-|dy|), sin integrar nada: es la
    fórmula cerrada, escrita aquí, no la de spatstat.

    Devuelve (K interpolada a r_nodos, empates exactos por nodo).
    """
    a = caja[2] - caja[0]
    b = caja[3] - caja[1]
    W = a * b
    n = len(x)
    dx = np.abs(x[:, None] - x[None, :])
    dy = np.abs(y[:, None] - y[None, :])
    dist = np.hypot(dx, dy)
    solape = np.clip(a - dx, 0, None) * np.clip(b - dy, 0, None)
    fuera_diag = ~np.eye(n, dtype=bool)
    d = dist[fuera_diag]
    w = 1.0 / solape[fuera_diag]
    orden = np.argsort(d)
    d, w = d[orden], w[orden]
    acum = np.concatenate([[0.0], np.cumsum(w)])
    r_fino = np.linspace(0, float(np.max(r_nodos)), n_fino)
    # `side="right"` es el `<=` del convenio 2 de la cabecera.
    K_fino = acum[np.searchsorted(d, r_fino, side="right")] / (n * (n - 1) / W ** 2)
    K = np.interp(r_nodos, r_fino, K_fino)
    empates = np.array([int(np.sum(d == rr)) for rr in r_nodos])
    return K, empates


def k_sin_correccion(x, y, area, r_nodos, n_fino=513):
    """K SIN corregir el borde: el conteo crudo de parejas.

    Con 2 107 puntos son 2,2 millones de parejas; el árbol k-d las cuenta
    sin materializar la matriz de distancias, que ocuparía 35 GB.
    """
    n = len(x)
    arbol = cKDTree(np.c_[x, y])
    r_fino = np.linspace(0, float(np.max(r_nodos)), n_fino)
    pares = arbol.count_neighbors(arbol, r_fino) - n     # quita la diagonal
    K_fino = pares * area / (n * (n - 1))
    return np.interp(r_nodos, r_fino, K_fino)


def clark_evans_ingenuo(x, y, area):
    n = len(x)
    arbol = cKDTree(np.c_[x, y])
    d, _ = arbol.query(np.c_[x, y], k=2)
    nn = d[:, 1]
    return float(np.mean(nn) / (0.5 / math.sqrt(n / area))), nn


# =====================================================================
# LAS FIGURAS (R2). Todo lo que las figuras nuevas y corregidas pintan o
# leen, rehecho por otro camino.
def audita_r4(a, D, XY, w_urb, n_urb):
    """R4: el nivel del DCLF, repetido con numpy, y las cifras que acompañan a las definiciones."""
    a.titulo("16 · R4: nivel del DCLF, unidad de swedishpines, tope de r y ancho de g")
    nv = D["m11"]["nivel"]
    R = nv["replicas"]
    for clave in ("libre", "fijo"):
        p = nv[f"{clave}_pct"] / 100
        a.cerca(100 * math.sqrt(p * (1 - p) / R), nv[f"ee_{clave}_pct"], f"nivel: el error de Monte Carlo ({clave})", 1e-4)
    a.cerca((nv["fijo_pct"] - nv["libre_pct"]) / nv["ee_dif_pct"], nv["dif_en_ee"],
            "nivel: la diferencia medida en errores", 1e-3)
    reg = pd.read_csv(SALIDAS / "cap4_regimenes.csv")
    a.cierto(nv["n"] == int((reg.patron == "japanesepines").sum()) and nv["nsim"] == 39,
             "nivel: el tamaño es el de los pinos japoneses y las simulaciones son 39")

    # Otro generador, otra semilla y otra implementación de la K de traslación.
    rr = np.linspace(0, 0.25, 101)
    teo = math.pi * rr ** 2
    rng = np.random.default_rng(271828)

    def T(n):
        P = rng.random((n, 2))
        i, j = np.triu_indices(n, 1)
        dx, dy = np.abs(P[i, 0] - P[j, 0]), np.abs(P[i, 1] - P[j, 1])
        d = np.hypot(dx, dy)
        s = d <= 0.25
        o = np.argsort(d[s])
        cs = np.concatenate([[0], np.cumsum((2 / ((1 - dx[s]) * (1 - dy[s])))[o])])
        K = cs[np.searchsorted(d[s][o], rr, side="right")] / (n * (n - 1))
        return float(((K - teo) ** 2).sum())

    M, m = 2500, nv["nsim"]
    lib = fij = 0
    for _ in range(M):
        n = int(rng.poisson(nv["n"]))
        t0 = T(n)
        # Con m = 39, rechazar al 5 % es que a lo sumo una simulada alcance a la observada.
        for esquema in ("libre", "fijo"):
            llegan = 0
            for _k in range(m):
                llegan += T(int(rng.poisson(n)) if esquema == "libre" else n) >= t0
                if llegan > 1:
                    break
            if llegan <= 1:
                if esquema == "libre":
                    lib += 1
                else:
                    fij += 1
    for clave, x in (("libre", lib), ("fijo", fij)):
        p = nv[f"{clave}_pct"] / 100
        ee = math.sqrt(p * (1 - p) * (1 / M + 1 / R))
        a.cierto(abs(x / M - p) < 3.5 * ee, f"nivel: numpy mide la misma tasa con n {clave}",
                 f"{100 * x / M:.2f} % frente a {100 * p:.2f} %")

    a.cerca(9600 * 0.1 ** 2, D["m3"]["swedishpines"]["area_m2"], "swedishpines: 9600 unidades de 0.1 m son 96 m²", 1e-9)
    t = D["m8"]["tope"]
    a.cerca(math.sqrt(1000 * 1.0 / (math.pi * t["puntos"])), t["r_max"], "el tope de r por número de puntos", 1e-5)
    a.cierto(t["r_max"] < 0.25, "con muchos puntos el tope baja del cuarto del lado")
    an = D["m9"]["ancho"]
    n_red = int((reg.patron == "redwood").sum())
    a.cerca(an["stoyan"] / math.sqrt(n_red), an["redwood"], "ancho de g en las secuoyas", 1e-5)
    a.cerca(an["stoyan"] / math.sqrt(n_urb / w_urb.area), an["bogota_m"], "ancho de g en Bogotá (m)", 1e-3)
    # La R sin las sedes repetidas, con un solo punto por coordenada.
    xy = np.asarray(XY)[:, :2]
    uno = np.unique(xy[shapely.contains_xy(w_urb, xy[:, 0], xy[:, 1])], axis=0)
    a.cerca(clark_evans_ingenuo(uno[:, 0], uno[:, 1], w_urb.area)[0], D["m7"]["duplicados"]["clark_evans_sin"],
            "R de Clark-Evans con una sede por coordenada", 1e-4)
    a.cerca(math.sqrt(0.25 * an["redwood"]), an["redwood_cero"], "hasta dónde mezcla g en r = 0, secuoyas", 1e-5)
    a.cerca(math.sqrt(D["m8"]["bogota"]["r"][-1] * an["bogota_m"]), an["bogota_cero_m"],
            "hasta dónde mezcla g en r = 0, Bogotá (m)", 1e-4)


def audita_r3(a, D, XY):
    """R3: el sesgo sin corregir deducido, la g cruda de Python y el extracto publicado."""
    a.titulo("15 · R3: sesgo de borde, g cruda y el extracto")
    st = D["m10"]["sesgo_teorico"]
    r = np.array(st["r"])
    formula = math.pi * r ** 2 - 8 * r ** 3 / 3 + r ** 4 / 2
    for k, rr in enumerate(st["r"]):
        a.cerca(formula[k], st["esperada"][k], f"sesgo: la fórmula del cuadrado a r={rr}", 1e-5)
        a.cerca(math.pi * rr ** 2, st["teorica"][k], f"sesgo: πr² a r={rr}", 1e-5)
        a.cerca(100 * (1 - formula[k] / (math.pi * rr ** 2)), st["perdida_pct"][k],
                f"sesgo: la pérdida en % a r={rr}", 1e-4)
        # La fórmula, contra una simulación con OTRO generador (numpy) y otra semilla.
        rng = np.random.default_rng(12345)
        v = []
        for _ in range(1500):
            P = rng.random((st["n"], 2))
            d = pdist(P)
            v.append(2 * (d <= rr).sum() / (st["n"] * (st["n"] - 1)))
        med, ee = float(np.mean(v)), float(np.std(v, ddof=1) / math.sqrt(len(v)))
        a.cierto(abs(med - formula[k]) < 4 * ee, f"sesgo: numpy simula la media deducida a r={rr}",
                 f"{med:.6f} frente a {formula[k]:.6f}")
        a.cierto(abs(st["simulada"][k] - formula[k]) < 4 * st["ee"][k],
                 f"sesgo: la simulada publicada cuadra a r={rr}", f"{st['simulada'][k]}")

    reg = pd.read_csv(SALIDAS / "cap4_regimenes.csv")
    P = reg[reg.patron == "redwood"][["x", "y"]].to_numpy()
    n = len(P)
    dx = np.abs(P[:, None, 0] - P[None, :, 0]); dy = np.abs(P[:, None, 1] - P[None, :, 1])
    m = ~np.eye(n, dtype=bool)
    d2 = np.hypot(dx, dy)[m]
    bordes = np.linspace(0, 0.25, 26)
    anillo = math.pi * np.diff(bordes ** 2)
    cruda = np.histogram(d2, bins=bordes)[0] / (n * n * anillo)
    peso = 1 / ((1 - dx[m]) * (1 - dy[m]))
    corr = np.histogram(d2, bins=bordes, weights=peso)[0] / (n * (n - 1) * anillo)
    gc = D["m9"]["redwood_cruda"]
    a.cerca(cruda.max(), gc["g_max"], "g cruda: su máximo sin corregir", 1e-5)
    a.cerca(corr.max(), gc["g_max_corregida"], "g cruda: su máximo con borde y n(n-1)", 1e-5)
    a.cerca((bordes[cruda.argmax()] + bordes[cruda.argmax() + 1]) / 2, gc["r_g_max"],
            "g cruda: dónde cae el máximo", 1e-6)
    a.cierto(gc["g_max_corregida"] > gc["g_max"] > D["m9"]["redwood"]["g_max"],
             "corregir el borde aleja la cruda de pcf()", f"{gc['g_max_corregida']}")

    ex = D["extracto"]
    destino = RAIZ / "entrega" / "datos"
    for clave in ("sedes", "urbana", "dc", "regimenes"):
        f = destino / ex[clave]["archivo"]
        a.cierto(f.is_file() and ex[clave]["ruta"] == f"entrega/datos/{ex[clave]['archivo']}",
                 f"extracto: está {clave} donde se enlaza", ex[clave]["archivo"])
        if not f.is_file():
            continue
        a.igual(round(f.stat().st_size / 1024), ex[clave]["kb"], f"extracto: el tamaño de {clave} en KB", 0.5)
    for nm, fuente in (("urbana", "urbana"), ("dc", "dc")):
        a.cierto((destino / f"cap4_ventana_{nm}.gpkg").read_bytes()
                 == (PROCESADO / f"bogota_ventana_{nm}.gpkg").read_bytes(),
                 f"extracto: la ventana {nm} es copia exacta")
    reg2 = pd.read_csv(destino / "cap4_regimenes.csv")
    a.cierto(reg2.equals(reg), "extracto: el CSV de regímenes es el auditado")
    a.igual(len(reg2), ex["regimenes"]["filas"], "extracto: filas del CSV de regímenes")
    sed = gpd.read_file(destino / "taller2_sedes.gpkg")
    a.cierto(len(sed) == len(XY) and np.array_equal(np.c_[sed.geometry.x.values, sed.geometry.y.values], XY),
             "extracto: las sedes del Taller 2 son las mismas")
    a.igual(len(sed), ex["sedes"]["filas"], "extracto: filas de las sedes")

    pr = json.loads((PROCESADO / "procedencia.json").read_text(encoding="utf-8"))
    pe = ex["procedencia"]
    for clave, origen in (("sedes", "BOGOTA_COLEGIOS"), ("urbana", "BOGOTA_VENTANA_URBANA"),
                          ("localidades", "BOGOTA_VENTANA_DC")):
        a.cierto(pe[clave]["licencia"] == pr[origen]["licencia"], f"licencia de {clave}: la de procedencia",
                 pe[clave]["licencia"])
    a.cierto(pe["sedes"]["version"] == pr["BOGOTA_COLEGIOS"]["version"], "la versión de las sedes",
             pe["sedes"]["version"])
    a.cierto(all(pr[k]["geometrias_reparadas"] == 0 for k in ("BOGOTA_VENTANA_URBANA", "BOGOTA_VENTANA_DC")),
             "las ventanas no tuvieron geometrías reparadas")
    a.cierto(pe["epsg"] == 9377 and sed.crs.to_epsg() == 9377, "el EPSG publicado es el de las sedes")


# =====================================================================
def audita_figuras(a, D, M, XU, XY, dentro_urb, w_urb, w_dc):
    F = D["fig"]
    reg = pd.read_csv(SALIDAS / "cap4_regimenes.csv")
    patrones = {nm: (reg[reg.patron == nm].x.values, reg[reg.patron == nm].y.values,
                     D["m3"][nm]["ventana"]) for nm in ("cells", "swedishpines", "japanesepines", "redwood")}
    xs, ys = XU[:, 0], XU[:, 1]

    def area(v):
        return (v[2] - v[0]) * (v[3] - v[1])

    def vecinos(x, y):
        d, i = cKDTree(np.c_[x, y]).query(np.c_[x, y], k=2)
        return d[:, 1], i[:, 1]

    # --- el veredicto de cada patrón, el del color --------------------
    a.cierto([D["m3"][k]["regimen"] for k in ("cells", "swedishpines", "japanesepines", "redwood", "bogota")]
             == ["regular", "regular", "aleatorio", "agregado", "hacia agregado"],
             "figuras/regimenes: el régimen de cada patrón es el de la tabla y la prosa")
    R = F["regimenes"]
    br = np.asarray(R["bordes"])
    cdf = lambda u: 1 - np.exp(-np.pi * u ** 2 / 4)
    a.cierto(np.allclose(br, np.arange(13) * 0.25), "figuras/regimenes: tramos de 0.25 entre 0 y 3")
    a.cerca(np.abs(np.asarray(R["csr_pct"]) - 100 * np.diff(cdf(br))).max() + 1, 1,
            "figuras/regimenes: el porcentaje de CSR en cada tramo", 1e-4)
    us = np.asarray(R["curva_u"])
    a.cerca(np.abs(np.asarray(R["curva_pct"]) - 25 * (np.pi / 2) * us * np.exp(-np.pi * us ** 2 / 4)).max() + 1, 1,
            "figuras/regimenes: la densidad de CSR", 1e-4)
    for nm, (x, y, ar, n) in {**{k: (v[0], v[1], area(v[2]), len(v[0])) for k, v in patrones.items()},
                              "bogota": (xs, ys, w_urb.area, len(xs))}.items():
        d, _ = vecinos(x, y)
        u = d / (0.5 / math.sqrt(n / ar))
        k = np.array([np.sum((u > br[i]) & (u <= br[i + 1])) for i in range(12)])
        k[0] += np.sum(u == 0)
        a.cierto(k.tolist() == R[nm]["conteo"], f"figuras/regimenes/{nm}: puntos por tramo")
        a.igual(int(np.sum(u > 3)), R[nm]["fuera"], f"figuras/regimenes/{nm}: puntos fuera del eje")
        a.cerca(np.abs(np.asarray(R[nm]["pct"]) - 100 * k / n).max() + 1, 1, f"figuras/regimenes/{nm}: en %", 1e-4)
        a.cerca(float(u.max()), R[nm]["u_max"], f"figuras/regimenes/{nm}: la distancia mayor, en veces", 1e-4)
        a.cerca(float(d.max()), R[nm]["d_max"], f"figuras/regimenes/{nm}: y en sus unidades", 1e-4)

    # --- las realizaciones de CSR -------------------------------------
    C = F["csr"]
    a.igual(len(C["realizaciones"]), 6, "figuras/csr: seis realizaciones")
    for k, z in enumerate(C["realizaciones"]):
        x, y = np.asarray(z["x"]), np.asarray(z["y"])
        a.cierto(len(x) == z["n"] == len(y) and x.min() >= 0 and x.max() <= 1 and y.min() >= 0 and y.max() <= 1,
                 f"figuras/csr/{k + 1}: n puntos dentro del cuadrado", f"n = {z['n']}")
        if len(x) != len(y):
            continue
        ce, _ = clark_evans_ingenuo(x, y, 1.0)
        a.cerca(ce, z["clark_evans"], f"figuras/csr/{k + 1}: R de Clark-Evans", 2e-3)
    a.cierto(len({z["n"] for z in C["realizaciones"]}) > 1, "figuras/csr: n cambia de una a otra")

    # --- la rejilla sobre Bogotá --------------------------------------
    G = F["rejilla"]
    a.cierto(G["nxs"] == D["m6"]["nxs"], "figuras/rejilla: las rejillas del módulo 6")
    caja = np.array(w_urb.bounds)
    prep_u, frontera_u = prep(w_urb), w_urb.boundary
    for h in G["por_nx"]:
        k = h["nx"]
        obs = conteos_rejilla(xs, ys, caja, k, k)
        areas = areas_celdas(w_urb, caja, k, k)
        esp = areas / w_urb.area * len(xs)
        vivas = {(i + 1, j + 1) for i in range(k) for j in range(k) if esp[i, j] > 0}
        pub = list(zip(h["i"], h["j"]))
        a.cierto(set(pub) == vivas and len(pub) == len(vivas) == h["celdas"],
                 f"figuras/rejilla/{k}: las celdas vivas, una vez cada una", f"{len(vivas)}")
        if set(pub) == vivas:
            o = np.array([obs[i - 1, j - 1] for i, j in pub])
            e = np.array([esp[i - 1, j - 1] for i, j in pub])
            a.cierto(o.tolist() == h["obs"], f"figuras/rejilla/{k}: sedes por celda")
            a.cierto(np.allclose(e, h["esp"], rtol=1e-4, atol=1e-4), f"figuras/rejilla/{k}: esperadas λ|A|")
            a.cierto(np.allclose((o - e) / np.sqrt(e), h["res"], rtol=1e-4, atol=1e-4),
                     f"figuras/rejilla/{k}: residuos de Pearson")
            celda = (caja[2] - caja[0]) * (caja[3] - caja[1]) / k ** 2
            dentro = np.array([100 * areas[i - 1, j - 1] / celda for i, j in pub])
            a.cierto(np.abs(dentro - h["dentro_pct"]).max() < 0.06, f"figuras/rejilla/{k}: parte dentro de la ventana")
            a.cerca(float(np.sum((o - e) ** 2 / e)), h["chi2"], f"figuras/rejilla/{k}: χ²", 1e-3)
        # la cifra de cada celda se escribe dentro de su trozo, y el radio que dice si cabe es el que hay
        xb, yb = np.linspace(caja[0], caja[2], k + 1), np.linspace(caja[1], caja[3], k + 1)
        malos = []
        for i, j, x, y, r in zip(h["i"], h["j"], h["rx"], h["ry"], h["rr"]):
            p = Point(x, y)
            libre = min(x - xb[i - 1], xb[i] - x, y - yb[j - 1], yb[j] - y, frontera_u.distance(p))
            if r > 25 and (not prep_u.contains(p) or abs(libre - r) > 3):
                malos.append((i, j, r, round(libre)))
        a.cierto(not malos and len(h["rx"]) == len(pub), f"figuras/rejilla/{k}: la cifra cae dentro de su trozo de celda", str(malos[:3]))
        a.cerca(h["chi2"], D["m6"]["bogota"]["chi2"][G["nxs"].index(k)], f"figuras/rejilla/{k}: el χ² del barrido", 1e-6)

    # --- los valores críticos -----------------------------------------
    for nm in ("redwood", "japanesepines", "bogota"):
        gl = np.asarray(D["m6"][nm]["gl"])
        c = F["critico"][nm]
        a.cierto(np.allclose(c["crit_inf"], chi2_dist.ppf(0.025, gl), rtol=1e-4)
                 and np.allclose(c["crit_sup"], chi2_dist.ppf(0.975, gl), rtol=1e-4),
                 f"figuras/critico/{nm}: cuantiles 2.5 y 97.5 de cada rejilla")
        chi = np.asarray(D["m6"][nm]["chi2"])
        a.cierto(((chi < c["crit_inf"]) | (chi > c["crit_sup"])).astype(int).tolist() == D["m6"][nm]["rechaza"],
                 f"figuras/critico/{nm}: rechaza = fuera de los dos")

    # --- G y F, segmento a segmento -----------------------------------
    for nm, P in F["gf"].items():
        x, y, v = patrones[nm]
        a.cierto(np.allclose(P["x"], x, atol=1e-5) and np.allclose(P["y"], y, atol=1e-5),
                 f"figuras/gf/{nm}: los puntos del patrón")
        d, i = vecinos(x, y)
        a.cierto(np.allclose(P["d_g"], d, atol=1e-5) and
                 np.allclose(np.hypot(x - x[np.array(P["vecino"]) - 1], y - y[np.array(P["vecino"]) - 1]), d, atol=1e-5),
                 f"figuras/gf/{nm}: cada punto con su vecino más próximo")
        rec = int(np.sum(i[i] == np.arange(len(i)))) // 2
        a.cierto(P["recip"] == rec and P["trazos"] == len(x) - rec, f"figuras/gf/{nm}: vecinos recíprocos y trazos",
                 f"{rec} parejas, {len(x) - rec} trazos")
        sx = v[0] + (v[2] - v[0]) * (np.arange(1, 8) - 0.5) / 7
        sy = v[1] + (v[3] - v[1]) * (np.arange(1, 8) - 0.5) / 7
        gx, gy = np.tile(sx, 7), np.repeat(sy, 7)
        a.cierto(np.allclose(P["sx"], gx, atol=1e-5) and np.allclose(P["sy"], gy, atol=1e-5),
                 f"figuras/gf/{nm}: la rejilla de 7×7 sitios")
        ds, _ = cKDTree(np.c_[x, y]).query(np.c_[gx, gy], k=1)
        j = np.array(P["cercano"]) - 1
        a.cierto(np.allclose(P["d_f"], ds, atol=1e-5) and np.allclose(np.hypot(gx - x[j], gy - y[j]), ds, atol=1e-5),
                 f"figuras/gf/{nm}: cada sitio con su punto más cercano")
        r = np.asarray(P["r"])
        a.cierto(r[0] == 0 and r[-1] >= max(d.max(), ds.max()), f"figuras/gf/{nm}: el deslizador llega a todos")
        for clave, dist in (("g_k", d), ("f_k", ds)):
            pub = np.asarray(P[clave])
            cerca = np.array([np.sum(np.abs(dist - rr) < 1e-5) for rr in r])
            esp = np.array([np.sum(dist <= rr) for rr in r])
            a.cierto(np.all(np.abs(pub - esp) <= cerca), f"figuras/gf/{nm}: {clave}, segmentos de longitud r o menos")
        a.cierto(np.allclose(P["csr"], 1 - np.exp(-len(x) / area(v) * np.pi * r ** 2), atol=1e-5),
                 f"figuras/gf/{nm}: la curva de CSR")

    # --- L - r en el módulo 11 ----------------------------------------
    for nm, z in F["lmr"].items():
        e = D["m11"][nm]
        r = np.asarray(e["r"])
        for clave in ("obs", "lo95", "hi95"):
            esp = np.sqrt(np.maximum(np.asarray(e[clave]), 0) / np.pi) - r
            tol = 2e-5 * max(1, np.abs(np.asarray(e[clave])).max() ** 0.5)
            a.cierto(np.allclose(z[clave], esp, atol=tol), f"figuras/lmr/{nm}: {clave} es √(K/π) − r")
        a.cierto(z["nodos_cambian"] == 0 and z["sims_cambian"] == 0,
                 f"figuras/lmr/{nm}: recalcular los cuantiles en L no cambia el veredicto")
        a.cierto(0 <= z["dif_cuantil_max"] < 0.01 * z["ancho_medio"],
                 f"figuras/lmr/{nm}: y apenas mueve la banda", f"{z['dif_cuantil_max']:.2e}")
    b = F["borde_l"]
    j = int(np.argmin(np.abs(np.asarray(D["m10"]["r"]) - D["m10"]["r_sesgo_max"])))
    a.cerca(b["sin"], D["m10"]["correcciones"][0]["l_menos_r"][j], "figuras/borde: L − r sin corregir en el r del sesgo", 1e-9)
    a.cerca(b["traslacion"], D["m10"]["correcciones"][2]["l_menos_r"][j], "figuras/borde: L − r de traslación allí", 1e-9)

    # --- la envolvente formándose --------------------------------------
    E = F["envolvente"]
    r = np.asarray(E["r"])
    sims = np.asarray(E["sims"])
    a.cierto(sims.shape == (99, len(r)), "figuras/envolvente: 99 curvas", str(sims.shape))
    a.cierto([z["k"] for z in E["bandas"]] == [19, 39, 99, 999], "figuras/envolvente: las cuatro bandas")
    a.igual(E["bandas"][3]["fuera"], D["m11"]["japanesepines"]["tasa_salida"]["fuera"],
            "figuras/envolvente: con 999, las mismas que se salen en el simulador")
    a.cierto(r[0] == 0 and abs(r[-1] - D["m11"]["japanesepines"]["r"][-1]) < 1e-9,
             "figuras/envolvente: el mismo tramo de r")
    h = E["resaltada"] - 1
    a.cierto(0 <= h < 19, "figuras/envolvente: la resaltada está entre las 19 primeras")
    for z in E["bandas"]:
        k, lo, hi = z["k"], np.asarray(z["lo"]), np.asarray(z["hi"])
        a.cerca(100 * z["fuera"] / k, z["pct"], f"figuras/envolvente/{k}: el porcentaje", 1e-3)
        # en un r sin empates, los cuantiles 2.5 y 97.5 de k curvas dejan fuera, por cada lado, las que quedan
        # por debajo de la posición 1 + 0.025 (k - 1)
        fuera_r = 2 * (int(math.floor(0.025 * (k - 1))) + 1)
        a.cierto(z["en_un_r"] == fuera_r, f"figuras/envolvente/{k}: cuántas deja fuera en un mismo r", f"{fuera_r} de {k}")
        a.cerca(100 * z["en_un_r"] / k, z["en_un_r_pct"], f"figuras/envolvente/{k}: y en %", 1e-3)
        if k <= 99:
            M_ = sims[:k]
            # la banda es el 95 % central en cada r: la misma receta, sobre las curvas publicadas
            # (los cuantiles se toman en K y se transforman, como la banda)
            q = np.sqrt(np.quantile(np.pi * (M_ + r) ** 2, [0.025, 0.975], axis=0) / np.pi) - r
            a.cierto(np.abs(q[0] - lo).max() < 2e-4 and np.abs(q[1] - hi).max() < 2e-4,
                     f"figuras/envolvente/{k}: el 95 % central de las {k}")
            # los nodos publicados son parte de la rejilla fina: en ellos no pueden salirse más de las publicadas
            vistas = int(np.sum(np.any((M_ > hi + 1e-4) | (M_ < lo - 1e-4), axis=1)))
            a.cierto(vistas <= z["fuera"] <= k, f"figuras/envolvente/{k}: cuántas se salen",
                     f"{vistas} en los nodos publicados ≤ {z['fuera']}")
        a.cierto(bool(np.any((sims[h] > hi) | (sims[h] < lo))),
                 f"figuras/envolvente/{k}: la resaltada se sale de la banda")
    ex = np.maximum(sims[h] - np.asarray(E["bandas"][3]["hi"]), np.asarray(E["bandas"][3]["lo"]) - sims[h])
    a.cerca(float(r[int(np.argmax(ex))]), E["r_sale"], "figuras/envolvente: dónde más se sale", 1e-6)
    x, y, v = patrones["japanesepines"]
    K, empates = k_traslacion_rect(x, y, v, r)
    esp = np.sqrt(K / np.pi) - r
    a.cierto(np.all((np.abs(esp - E["obs"]) < 1e-5) | (empates > 0)),
             "figuras/envolvente: la observada, con la K rehecha aquí", f"{np.abs(esp - E['obs']).max():.1e}")

    # --- los pesos de una pareja --------------------------------------
    P = F["pesos"]
    x, y, v = patrones["japanesepines"]
    a.cierto(v == [0, 0, 1, 1] and np.allclose(P["x"], x, atol=1e-5) and np.allclose(P["y"], y, atol=1e-5),
             "figuras/pesos: los pinos en la ventana unidad")
    A_, B_ = P["i"] - 1, P["j"] - 1
    d = math.hypot(x[A_] - x[B_], y[A_] - y[B_])
    a.cerca(d, P["d"], "figuras/pesos: la distancia de la pareja", 1e-6)
    sol = (1 - abs(x[A_] - x[B_])) * (1 - abs(y[A_] - y[B_]))
    a.cerca(sol, P["area_solape"], "figuras/pesos: el área del solape", 1e-6)
    a.cerca(1 / sol, P["peso_traslacion"], "figuras/pesos: el peso de traslación", 1e-5)
    bordes = np.minimum.reduce([x, 1 - x, y, 1 - y])
    a.igual(int(np.sum(bordes > d)), P["m_r"], "figuras/pesos: los centros que quedan a r = d")
    for lado, c in (("desde_i", A_), ("desde_j", B_)):
        L = P[lado]
        a.cerca(float(bordes[c]), L["b"], f"figuras/pesos/{lado}: distancia al borde", 1e-6)
        # la fracción de circunferencia dentro, exacta: los arcos que se salen por cada lado, y lo que
        # se solapan en una esquina
        fuera = []
        for dist, ang in ((1 - x[c], 0.0), (1 - y[c], math.pi / 2), (x[c], math.pi), (y[c], 3 * math.pi / 2)):
            if dist < d:
                m = math.acos(dist / d)
                fuera.append((ang - m, ang + m))
        total, marca = 0.0, []
        for ini, fin in fuera:
            a0 = ini % (2 * math.pi)
            a1 = a0 + (fin - ini)
            marca += [(a0, min(a1, 2 * math.pi))] + ([(0.0, a1 - 2 * math.pi)] if a1 > 2 * math.pi else [])
        hasta = 0.0
        for a0, a1 in sorted(marca):
            total += max(0.0, a1 - max(a0, hasta))
            hasta = max(hasta, a1)
        frac = 1 - total / (2 * math.pi)
        a.cerca(frac, L["iso"]["fraccion"], f"figuras/pesos/{lado}: circunferencia dentro", 1e-4)
        a.cerca(1 / frac, L["iso"]["peso"], f"figuras/pesos/{lado}: peso isótropo", 1e-4)
        esp = (len(x) - 1) / P["m_r"] if bordes[c] > d else 0
        a.cerca(esp + 1, L["peso_borde"] + 1, f"figuras/pesos/{lado}: peso de borde", 1e-5)
        a.cierto(L["dentro_de_borde"] == bool(bordes[c] > d), f"figuras/pesos/{lado}: si sirve de centro")
    a.cierto(P["desde_i"]["peso_borde"] == 0 and P["desde_j"]["peso_borde"] > 1
             and P["desde_i"]["iso"]["peso"] > P["peso_traslacion"] > 1 == round(P["desde_j"]["iso"]["peso"], 6),
             "figuras/pesos: la pareja enseña las cuatro cosas distintas")

    # --- los mapas: ventana, escala y contorno -------------------------
    for nm in ("cells", "japanesepines", "redwood"):
        m = M[nm]
        v = patrones[nm][2]
        a.cierto(np.allclose(m["caja"], v), f"figuras/mapas/{nm}: la caja es la ventana", str(m["caja"]))
        q = m["q"]
        a.cierto(sorted(m.get("ventana", [])) == sorted([0, q, q, 0]) or
                 sorted(m.get("ventana", [])) == [0, 0, q, q], f"figuras/mapas/{nm}: y se dibuja", str(m.get("ventana")))

    def metros(seg, caja, q):
        r = max(caja[2] - caja[0], caja[3] - caja[1])
        cx, cy = (caja[0] + caja[2]) / 2 - r / 2, (caja[1] + caja[3]) / 2 - r / 2
        p = np.asarray(seg, float).reshape(-1, 2) / q * r
        return p + [cx, cy]
    for nm in ("patron_urbano", "patron_dc"):
        m = M[nm]
        linea = metros(m["escala"][0], m["caja"], m["q"])
        a.cerca(float(np.hypot(*(linea[1] - linea[0]))), 5000, f"figuras/mapas/{nm}: la barra mide 5 km", 2e-2)
        p = np.vstack([metros(t, m["caja"], m["q"]) for t in m["escala"]])
        c = m["caja"]
        a.cierto(bool(p[:, 0].min() >= c[0] and p[:, 0].max() <= c[2] and p[:, 1].min() >= c[1] and p[:, 1].max() <= c[3]),
                 f"figuras/mapas/{nm}: la barra cae dentro del encuadre que se dibuja")
    m = M["patron_dc"]
    pts = np.vstack([metros(s, m["caja"], m["q"]) for s in m["urbano"]])
    b = w_urb.bounds
    a.cierto(np.abs([pts[:, 0].min() - b[0], pts[:, 1].min() - b[1], pts[:, 0].max() - b[2], pts[:, 1].max() - b[3]]).max() < 400,
             "figuras/mapas/patron_dc: el contorno urbano ocupa la caja de la ventana urbana")


# =====================================================================
# Los once ejercicios del módulo 12 (R5 · T5.2)
# =====================================================================
# Todo se recalcula desde `entrega/datos/`, que es lo que lee quien hace el ejercicio. Lo que sale de un sorteo se
# repite en R con la semilla del enunciado, con un guion propio de este auditor (no el del generador), y además se
# contrasta aquí por una segunda vía: la p de Dclf con su fórmula, el Monte Carlo del 5 simulado en numpy y la
# traslación del 10 con la covarianza de la ventana rasterizada.
R_EJERCICIOS = r'''
suppressPackageStartupMessages({library(sf); library(spatstat); library(jsonlite)})
sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
XY <- st_coordinates(sedes)
W <- as.owin(st_geometry(st_read("entrega/datos/cap4_ventana_urbana.gpkg", quiet = TRUE)))
reg <- read.csv("entrega/datos/cap4_regimenes.csv")
vecino <- function(x, y) { d <- as.matrix(dist(cbind(x, y))); diag(d) <- Inf; apply(d, 1, min) }
salida <- list()
# E3
salida$e3 <- lapply(list(sedes$estrato_txt == "No indica estrato", sedes$caracter == "Tecnico"), function(g) {
  k <- which(g); k <- k[inside.owin(XY[k, 1], XY[k, 2], W)]; n <- length(k)
  R <- function(x, y) mean(vecino(x, y)) * 2 * sqrt(n / area.owin(W))
  obs <- R(XY[k, 1], XY[k, 2])
  set.seed(2026); sim <- sapply(1:999, function(i) { p <- runifpoint(n, W); R(p$x, p$y) })
  L <- sqrt(area.owin(W))
  set.seed(2026); plano <- sapply(1:999, function(i) {
    p <- runifpoint(n, square(L))
    dx <- abs(outer(p$x, p$x, "-")); dy <- abs(outer(p$y, p$y, "-"))
    d <- sqrt(pmin(dx, L - dx)^2 + pmin(dy, L - dy)^2); diag(d) <- Inf
    mean(apply(d, 1, min)) * 2 * sqrt(n / L^2) })
  list(banda = unname(quantile(sim, c(0.025, 0.5, 0.975))), menores = sum(sim <= obs), sin_borde = median(plano))
})
# E4
jp <- reg[reg$patron == "japanesepines", ]
set.seed(2026)
salida$e4 <- unname(quantile(sapply(1:999, function(i) { p <- runifpoint(nrow(jp), square(1))
  mean(vecino(p$x, p$y)) * 2 * sqrt(nrow(jp)) }), c(0.025, 0.975)))
# E5
k <- which(sedes$caracter == "Tecnico"); k <- k[inside.owin(XY[k, 1], XY[k, 2], W)]
p <- ppp(XY[k, 1], XY[k, 2], window = W)
salida$e5_mc <- sapply(2:6, function(m) { set.seed(2026)
  suppressWarnings(quadrat.test(p, m, m, method = "MonteCarlo", nsim = 9999, verbose = FALSE))$p.value })
# E8
x <- c(2, 2.3, 7, 7.4, 5, 1); y <- c(2, 2.4, 4, 4.3, 1, 5)
Kde <- function(x, y, r) { s <- numeric(length(r))
  for (i in 1:6) for (j in 1:6) if (i != j) {
    dx <- abs(x[i] - x[j]); dy <- abs(y[i] - y[j])
    s <- s + (round(sqrt(dx^2 + dy^2), 9) <= r) * 60 / ((10 - dx) * (6 - dy)) }
  60 / 30 * s }
r2 <- seq(0.51, 1.5, 0.01); K6 <- Kde(x, y, 0.6); K15 <- Kde(x, y, 1.5)
set.seed(2026)
res <- matrix(FALSE, 9999, 3)
for (s in 1:9999) {
  u <- runif(6, 0, 10); v <- runif(6, 0, 6)
  dx <- abs(outer(u, u, "-")); dy <- abs(outer(v, v, "-")); d <- sqrt(dx^2 + dy^2); diag(d) <- Inf
  w <- 60 / ((10 - dx) * (6 - dy))
  K <- 2 * cumsum(c(0, w[order(d)]))[findInterval(c(0.6, 1.5, r2), sort(d)) + 1]
  res[s, ] <- c(K[1] >= K6, K[2] >= K15, all(K[-(1:2)] > pi * r2^2))
}
salida$e8_azar <- colMeans(res)
# E10: la traslación, pareja a pareja, con las parejas sacadas de la matriz de distancias
k <- which(sedes$sector == "Oficial"); k <- k[inside.owin(XY[k, 1], XY[k, 2], W)]
q <- ppp(XY[k, 1], XY[k, 2], window = W)
D <- as.matrix(dist(cbind(q$x, q$y))); diag(D) <- Inf
par <- which(D <= 3000, arr.ind = TRUE)
w <- edge.Trans(q[par[, 1]], q[par[, 2]], W = W, paired = TRUE)
al_w <- bdist.points(q)
salida$e10 <- lapply(c(500, 1000, 3000), function(r) { s <- D[par] <= r; en <- al_w[par[, 1]] > r
  list(trans = sum(w[s]) / npoints(q), restringida = sum(w[s & en]) / sum(al_w > r)) })
# E11
d <- reg[reg$patron == "swedishpines", ]
p <- ppp(d$x, d$y, window = owin(c(0, 96), c(0, 100)))
r <- seq(0, 24, 0.25)
e11 <- list()
for (nm in c("L", "K")) {
  set.seed(2026)
  e <- envelope(p, if (nm == "L") Lest else Kest, nsim = 999, nrank = 25, correction = "translate", r = r,
                fix.n = TRUE, savefuns = TRUE, verbose = FALSE)
  sim <- as.matrix(as.data.frame(attr(e, "simfuns")))[, -1]
  pv <- function(h) { m <- r <= h; t <- function(f) sum((f[m] - e$theo[m])^2)
                      (1 + sum(apply(sim, 2, t) >= t(e$obs))) / 1000 }
  o <- apply(sim, 1, sort)
  suma <- function(f, h) sum((f[r <= h] - e$theo[r <= h])^2)
  s12 <- apply(sim, 2, suma, h = 12); s24 <- apply(sim, 2, suma, h = 24)
  e11[[nm]] <- list(lejos = 1 - sum(s12) / sum(s24), q95 = unname(c(quantile(s12, 0.95), quantile(s24, 0.95))),
                    p12 = pv(12), p24 = pv(24), sd = apply(sim[match(c(3, 12, 24), r), ], 1, sd),
                    fuera = which(e$obs < o[25, ] | e$obs > o[975, ]) - 1, abajo = sum(e$obs < o[25, ]))
}
salida$e11 <- e11
# M11 (las células) y M3 (Donnelly)
data(cells)
set.seed(4128); ek <- envelope(cells, Kest, nsim = 999, correction = "translate", savefuns = TRUE, verbose = FALSE)
set.seed(4128); el <- envelope(cells, Lest, nsim = 999, correction = "translate", savefuns = TRUE, verbose = FALSE)
rm_ <- max(ek$r)
salida$m11 <- list(completo = dclf.test(ek, rinterval = c(0, rm_))$p.value,
                   corto = dclf.test(ek, rinterval = c(0, 0.4 * rm_))$p.value, L = dclf.test(el)$p.value)
salida$donnelly <- "Donnelly" %in% names(suppressWarnings(clarkevans(q)))
cat("\n@@JSON@@", toJSON(salida, auto_unbox = TRUE, digits = 12), "\n")
'''


def repite_en_r() -> dict:
    with tempfile.TemporaryDirectory(prefix="audita_cap4_") as d:
        guion = pathlib.Path(d) / "ejercicios.R"
        guion.write_text(R_EJERCICIOS, encoding="utf-8")
        r = subprocess.run(["sh", str(RAIZ / "precalculo" / "rscript.sh"), str(guion)], cwd=RAIZ,
                           capture_output=True, text=True, timeout=1200)
    if "@@JSON@@" not in r.stdout:
        sys.exit("PARADO: no se pudo repetir en R lo que los ejercicios sortean:\n" + (r.stdout + r.stderr)[-2000:])
    return json.loads(r.stdout.split("@@JSON@@", 1)[1])


_PALABRAS = ("cero dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis "
             "diecisiete dieciocho diecinueve veinte treinta cuarenta cincuenta sesenta setenta ochenta noventa "
             "cien mil mitad doble triple tercio cuarto quinto décimo").split()
_CIFRA = re.compile("(?<![\\w.])\u2212?\\d{1,3}(?:\u202f\\d{3})+(?:\\.\\d+)?|(?<![\\w])\u2212?\\d+(?:\\.\\d+)?"
                    "(?:e-?\\d+)?|\\b(?:" + "|".join(_PALABRAS) + r")\b", re.I)


def cifras_de(texto: str) -> list[str]:
    """Las cifras de un texto, en orden: en guarismos y en letra (no «un», «uno» ni «una»). El código entre
    acentos graves no cuenta."""
    return [t.lower() for t in _CIFRA.findall(re.sub(r"`[^`]*`", " ", texto))]


def _mil(x) -> str:
    return f"{round(float(x)):,}".replace(",", "\u202f")


def _men(x, d=3) -> str:
    return f"{x:.{d}f}".replace("-", "\u2212")


def _junta(xs) -> str:
    return " · ".join(str(x) for x in xs)


def audita_ejercicios(a, S, w_urb, w_dc) -> None:
    DIR = RAIZ / "entrega" / "datos"
    sed = gpd.read_file(DIR / "taller2_sedes.gpkg")
    urb = gpd.read_file(DIR / "cap4_ventana_urbana.gpkg").union_all()
    dc = gpd.read_file(DIR / "cap4_ventana_dc.gpkg").union_all()
    reg = pd.read_csv(DIR / "cap4_regimenes.csv")
    a.cerca(urb.area, w_urb.area, "ejercicios: la ventana urbana publicada", 1e-6)
    a.cerca(dc.area, w_dc.area, "ejercicios: la ventana del D.C. publicada", 1e-6)
    shapely.prepare(urb)
    shapely.prepare(dc)
    XY = np.c_[sed.geometry.x.values, sed.geometry.y.values]
    dentro = lambda w, z: shapely.intersects_xy(w, z[:, 0], z[:, 1])
    ofi = XY[(sed.sector == "Oficial").values]
    u_ofi = ofi[dentro(urb, ofi)]
    patron = lambda nm: reg.loc[reg.patron == nm, ["x", "y"]].to_numpy()
    nn = lambda z: cKDTree(z).query(z, k=2)[0][:, 1]
    Rce = lambda z, A: nn(z).mean() * 2 * math.sqrt(len(z) / A)
    R = repite_en_r()

    a.igual(S["meta"]["n_ejercicios"], 11, "las soluciones traen once ejercicios")
    a.igual(S["meta"]["capitulo"], 4, "y dicen ser del capítulo 4")
    MODULOS = {1: [1], 2: [2], 3: [3, 4], 4: [5], 5: [6], 6: [7], 7: [7], 8: [8], 9: [9], 10: [10], 11: [11]}
    for i in range(1, 12):
        e = S.get(f"e{i}", {})
        for campo in ("titulo", "modulos", "enunciado", "pista", "pasos", "solucion", "lectura"):
            a.cierto(bool(e.get(campo)), f"E{i}: tiene `{campo}`")
        a.cierto(e.get("modulos") == MODULOS[i], f"E{i}: dice sus módulos", str(e.get("modulos")))

    def filas(i, esperadas):
        """Cada fila de la tabla contra el valor recalculado aquí, en su orden."""
        pasos = S[f"e{i}"]["pasos"]
        a.igual(len(pasos), len(esperadas), f"E{i}: filas de la tabla")
        for k, (p, v) in enumerate(zip(pasos, esperadas), 1):
            pub = p["valor"]
            if isinstance(v, str):
                a.cierto(pub == v, f"E{i}: fila {k}", f"{pub!r} contra {v!r}")
            elif isinstance(v, (int, np.integer)):
                a.cierto(pub == int(v), f"E{i}: fila {k}", f"{pub!r} contra {v}")
            else:
                a.cierto(isinstance(pub, (int, float)) and abs(pub - v) <= 1e-6 * max(1.0, abs(v)),
                         f"E{i}: fila {k}", f"{pub!r} contra {v}")

    def textos(i, enunciado, pista, lectura):
        """Las cifras de cada texto, en guarismos y en letra, contra la lista recalculada o de diseño."""
        for campo, v in (("enunciado", enunciado), ("pista", pista), ("lectura", lectura)):
            hay = cifras_de(S[f"e{i}"][campo])
            v = [str(x) for x in v]
            dif = next((f"{h} contra {w}" for h, w in zip(hay, v) if h != w), f"{len(hay)} cifras contra {len(v)}")
            a.cierto(hay == v, f"E{i}: las cifras de su {campo}", dif)

    def sentido(i, cifra, dice, no_dice):
        """El sentido de la lectura, atado a la cifra que lo sostiene: con la cifra a favor, la frase que concluye
        está y la contraria no."""
        lec = S[f"e{i}"]["lectura"]
        faltan = [f for f in dice if f not in lec]
        hay = [f for f in no_dice if f in lec]
        a.cierto(bool(cifra) and not faltan and not hay, f"E{i}: la lectura concluye lo que su cifra sostiene",
                 f"cifra {bool(cifra)}; faltan {faltan}; sobran {hay}")

    # --- E1 -------------------------------------------------------------
    casco = shapely.MultiPoint(ofi).convex_hull
    v = []
    for w in (urb, dc, casco):
        n = int(shapely.intersects_xy(w, ofi[:, 0], ofi[:, 1]).sum())
        v.append((n, w.area / 1e6, n / (w.area / 1e6)))
    fuera_km2 = casco.difference(dc).area / 1e6
    razon = casco.area / dc.area
    est = int(sed.dane_est[(sed.sector == "Oficial").values][dentro(urb, ofi)].nunique())
    filas(1, [x[0] for x in v] + [x[1] for x in v] + [x[2] for x in v] + ["perímetro urbano", est, est / v[0][1], razon,
                                                                          fuera_km2])
    a.cierto(est < v[0][0], "E1: hay establecimientos con más de una sede")
    a.cierto(len(ofi) == v[2][0] and v[2][1] > v[1][1], "E1: la envolvente las contiene y es mayor que el D.C.")
    textos(1, ["9377", "tres", "tres", f"{v[0][2]:.1f}"], [],
           ["dos", f"{v[0][2]:.1f}", _mil(v[0][0]), _mil(v[0][0]), _mil(est), f"{est / v[0][1]:.2f}", f"{v[1][2]:.2f}",
            "cuatro", _mil(fuera_km2)])
    sentido(1, est < v[0][0] and v[1][2] < v[0][2], ["solo vale con el perímetro urbano y contando sedes"],
            ["vale con el Distrito"])
    # --- E2 -------------------------------------------------------------
    en_u, en_d = dentro(urb, ofi), dentro(dc, ofi)
    Au, Ad = urb.area / 1e6, dc.area / 1e6
    n2 = [int(en_u.sum()), int(en_d.sum() - en_u.sum()), int(en_d.sum())]
    lam = [n2[0] / Au, n2[1] / (Ad - Au), n2[2] / Ad]
    x0, y0, x1, y1 = urb.bounds
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    O, A = [], []
    for alta in (True, False):
        for derecha in (False, True):
            caja = shapely.box(xm if derecha else x0, ym if alta else y0, x1 if derecha else xm, y1 if alta else ym)
            A.append(urb.intersection(caja).area)
            O.append(int((((u_ofi[:, 0] > xm) == derecha) & ((u_ofi[:, 1] > ym) == alta)).sum()))
    O, A = np.array(O), np.array(A)
    E = O.sum() * A / A.sum()
    X2 = float(((O - E) ** 2 / E).sum())
    pX = 2 * min(stats.chi2.sf(X2, 3), stats.chi2.cdf(X2, 3))
    ind, ref = O.var(ddof=1) / O.mean(), 1 + E.var(ddof=1) / E.mean()
    filas(2, [lam[0], lam[1], lam[2], lam[0] / lam[1], n2[2] * Au / Ad, n2[0], n2[2] * (Ad - Au) / Ad, n2[1],
              _junta(O), _junta(f"{x:.1f}" for x in E), ind, ref, X2, f"{pX:.1e}"])
    textos(2, ["dos", "dos", "2", "2", "cuatro", "1", "1", "dos"], ["1", "dos"],
           [f"{lam[0] / lam[1]:.1f}", f"{lam[2]:.2f}", "dos", O.min(), O.max(), f"{E.min():.1f}", f"{E.max():.1f}",
            f"{ind:.2f}", f"{ref:.2f}", "5", "dos"])
    lec = S["e2"]["lectura"]
    a.cierto("cambie de un lugar a otro" in lec and "se agrupen" in lec and "Lo que falta" not in lec,
             "E2: la lectura nombra las dos explicaciones del rechazo")
    # --- E3 -------------------------------------------------------------
    g = []
    for k, sel in enumerate((sed.estrato_txt == "No indica estrato", sed.caracter == "Tecnico")):
        z = XY[sel.values]
        z = z[dentro(urb, z)]
        g.append(dict(n=len(z), R=Rce(z, urb.area), **R["e3"][k]))
    ver = ["por debajo de la banda" if x["R"] < x["banda"][0] else
           "por encima de la banda" if x["R"] > x["banda"][2] else "dentro de la banda" for x in g]
    filas(3, [g[0]["n"], g[0]["R"], g[1]["n"], g[1]["R"]] + [_junta(f"{x:.3f}" for x in q["banda"]) for q in g]
             + [q["menores"] for q in g] + ver + [q["sin_borde"] for q in g])
    textos(3, ["dos", "2", "1", "999", "2026", "2.5", "50", "97.5", "1", "dos"], ["1"],
           ["dos", "1", "1", "dos", f"{g[0]['R']:.2f}", f"{g[1]['R']:.2f}", g[1]["menores"], "999",
            f"{g[0]['banda'][1]:.2f}", "1", f"{g[0]['sin_borde']:.2f}"])
    sentido(3, ver == ["dentro de la banda", "por debajo de la banda"],
            ["está dentro de la banda", "está por debajo de lo que produce el azar", "no prueba CSR"],
            ["está por encima de lo que produce el azar"])
    # --- E4 -------------------------------------------------------------
    pa = patron("japanesepines")
    centro = (np.minimum(np.floor(3 * pa), 2) + 0.5) / 3
    pb = centro + 0.5 * (pa - centro)
    q = []
    for z in (pa, pb):
        o = np.histogram2d(z[:, 0], z[:, 1], bins=3, range=[[0, 1], [0, 1]])[0].ravel()
        esp = len(z) / 9
        x2 = float(((o - esp) ** 2 / esp).sum())
        q.append((o, esp, x2, 2 * min(stats.chi2.sf(x2, 8), stats.chi2.cdf(x2, 8)), float(nn(z).mean()), Rce(z, 1)))
    a.cierto(np.array_equal(q[0][0], q[1][0]), "E4: el patrón contraído conserva los conteos")
    filas(4, [_junta(int(x) for x in np.sort(q[0][0])), q[0][1], q[0][2], q[0][3], q[0][4], q[1][4], q[0][5], q[1][5],
              _junta(f"{x:.3f}" for x in R["e4"]), "una medida de distancias, contra su referencia"])
    banda4 = R["e4"]
    a.cierto(q[1][5] < banda4[0] < q[0][5] < banda4[1], "E4: la banda del azar separa los dos patrones")
    textos(4, ["0", "1", "0", "1", "3", "3", "mitad", "0.5", "dos", "dos", "dos", "999", "2026",
               f"{banda4[0]:.2f}", f"{banda4[1]:.2f}", "2.5", "97.5"], ["dos"],
           [f"{q[0][2]:.2f}", f"{q[0][3]:.3f}", "mitad", f"{q[0][4]:.3f}", f"{q[1][4]:.3f}", f"{q[0][5]:.2f}",
            f"{q[1][5]:.2f}", "nueve", f"{q[1][5]:.2f}", f"{banda4[0]:.2f}", f"{banda4[1]:.2f}", "4"])
    sentido(4, q[1][5] < banda4[0], ["contesta otra pregunta", "queda por debajo de la banda del azar"],
            ["compatible con el azar"])
    # --- E5 -------------------------------------------------------------
    t = XY[(sed.caracter == "Tecnico").values]
    t = t[dentro(urb, t)]
    cel, emin, chi, pv, mc_np = [], [], [], [], []
    rng = np.random.default_rng(11)
    for k in range(2, 7):
        xs, ys = np.linspace(x0, x1, k + 1), np.linspace(y0, y1, k + 1)
        ix = np.clip(np.searchsorted(xs, t[:, 0], side="left") - 1, 0, k - 1)
        iy = np.clip(np.searchsorted(ys, t[:, 1], side="left") - 1, 0, k - 1)
        o, ar = [], []
        for i in range(k):
            for j in range(k):
                s = urb.intersection(shapely.box(xs[i], ys[j], xs[i + 1], ys[j + 1])).area
                if s > 0:
                    ar.append(s)
                    o.append(int(((ix == i) & (iy == j)).sum()))
        o, ar = np.array(o), np.array(ar)
        esp = len(t) * ar / ar.sum()
        x2 = float(((o - esp) ** 2 / esp).sum())
        sim = ((rng.multinomial(len(t), ar / ar.sum(), size=99999) - esp) ** 2 / esp).sum(axis=1)
        cel.append(len(o))
        emin.append(float(esp.min()))
        chi.append(x2)
        pv.append(2 * min(stats.chi2.sf(x2, len(o) - 1), stats.chi2.cdf(x2, len(o) - 1)))
        mc_np.append(2 * min(np.mean(sim >= x2 - 1e-9), np.mean(sim <= x2 + 1e-9)))
    mc = R["e5_mc"]
    for k, x, y in zip(range(2, 7), mc, mc_np):
        a.cierto(abs(x - y) < 0.006 and (x < 0.05) == (y < 0.05), f"E5: el Monte Carlo de {k}×{k}, aquí",
                 f"{y:.4f} contra {x:.4f}")
    cambia = [f"{k}×{k}" for k, x, y in zip(range(2, 7), pv, mc) if (x < 0.05) != (y < 0.05)]
    filas(5, [len(t), _junta(cel), _junta(f"{x:.2f}" for x in emin), _junta(f"{x:.2f}" for x in chi),
              _junta(f"{x:.4f}" for x in pv), _junta(f"{x:.4f}" for x in mc), " y ".join(cambia),
              "2×2, con su esperanza mínima"])
    a.cierto([k for k, x in zip(range(2, 7), emin) if x >= 5] == [2], "E5: solo la 2×2 cumple la regla")
    textos(5, ["dos", "2", "2", "3", "3", "4", "4", "5", "5", "6", "6", "5", "9999", "2026", "5"], [],
           ["2", "2", f"{emin[0]:.2f}", "dos", f"{pv[0]:.4f}", f"{mc[0]:.4f}", "4", "4", "6", "6", "2", "2"])
    sentido(5, pv[0] < 0.05 and mc[0] < 0.05, ["Se publica la 2×2", "La rejilla no se elige por su p"],
            ["Se publica la 4×4"])
    # --- E6 -------------------------------------------------------------
    p6 = patron("swedishpines")
    gx, gy = np.meshgrid(np.arange(0.5, 96, 1), np.arange(0.5, 100, 1))
    sit = np.c_[gx.ravel(), gy.ravel()]
    al_p = cKDTree(p6).query(sit)[0]
    al_v = nn(p6)
    borde = lambda z: np.minimum.reduce([z[:, 0], 96 - z[:, 0], z[:, 1], 100 - z[:, 1]])
    bp, bs = borde(p6), borde(sit)
    lam6 = len(p6) / 9600
    rr = np.arange(0, 49) / 4
    G = np.array([(al_v[bp > u] <= u).mean() for u in rr])
    F = np.array([(al_p[bs > u] <= u).mean() for u in rr])
    C = 1 - np.exp(-lam6 * math.pi * rr ** 2)
    k6 = [8, 16, 24, 32]
    J = (1 - G[k6]) / (1 - F[k6])
    mG, mF, mC = float(np.median(al_v)), float(np.median(al_p)), math.sqrt(math.log(2) / (math.pi * lam6))
    malla = lambda xs, ys: np.array([(x, y) for y in ys for x in xs], float)
    rejillas = [sit, malla(np.arange(0.25, 96, 0.5), np.arange(0.25, 100, 0.5)), malla(range(97), range(101))]
    dif, J2 = [], []
    for z in rejillas:
        d, b = cKDTree(p6).query(z)[0], borde(z)
        f2_6 = [(d[b > u] <= u).mean() for u in (2, 6)]
        dif.append([f - (1 - math.exp(-lam6 * math.pi * u ** 2)) for f, u in zip(f2_6, (2, 6))])
        J2.append((1 - G[8]) / (1 - f2_6[0]))
    d2, d6 = [x[0] for x in dif], [x[1] for x in dif]
    filas(6, [_junta(f"{x:.4f}" for x in Z[k6]) for Z in (G, F, C)] +
             ["regular: G por debajo y F por encima", float(al_v.min()), _junta(f"{x:.2f}" for x in J[:3]), mG, mF, mC,
              _junta(len(z) for z in rejillas), _junta(_men(x, 4) for x in d2), _junta(_men(x, 4) for x in d6)])
    a.cierto(bool(np.all(G[1:] <= C[1:])), "E6: G queda bajo la CSR en todo el tramo")
    a.cierto(d2[0] < 0 < min(d2[1:]) and min(d6) > 0.1, "E6: F − CSR cambia de signo en r = 2 y no en r = 6")
    a.cierto(G[8] == 0 and min(J2) > 1, "E6: J en r = 2 es mayor que 1 con las tres rejillas porque G es 0")
    a.cierto(mF < mC < mG, "E6: las dos medianas apuntan a regularidad")
    textos(6, ["0", "96", "0", "100", "9600", "1", "0.5", "95.5", "0.5", "99.5", "dos", "1", "0", "12", "0.25", "2",
               "4", "6", "8", "1", "1", "2", "4", "6", "2", "dos", "0.5", "0.25", "1", "0", "2", "6", "tres", "2"], [],
           [f"{al_v.min():.1f}", "mitad", f"{mG:.1f}", f"{mC:.1f}", "mitad", f"{mF:.1f}", "dos", "1", "2",
            _men(d2[0], 4), "1", f"{d2[1]:.4f}", f"{d2[2]:.4f}", "dos", "6", f"{min(d6):.3f}",
            f"{max(d6):.3f}", "2", "1", "tres", "0", "11", "11"])
    sentido(6, mF < mC < mG, ["apuntan a regularidad", "el signo lo pone la rejilla"], ["apuntan a agrupamiento"])
    # --- E7 -------------------------------------------------------------
    s7 = sed[(sed.sector == "No oficial").values]
    z = np.c_[s7.geometry.x.values, s7.geometry.y.values]
    k7 = dentro(urb, z)
    s7, z = s7[k7], z[k7]
    tab = pd.DataFrame({"x": z[:, 0], "y": z[:, 1], "est": s7.dane_est.to_numpy()})
    rep = tab[tab.duplicated(["x", "y"], keep=False)]
    grupos = rep.groupby(["x", "y"]).est.nunique()
    U = np.unique(z, axis=0)
    d7, d7u = nn(z), nn(U)
    G0 = float((d7 == 0).mean())
    l7, l7u = len(z) / urb.area * 1e6, len(U) / urb.area * 1e6
    filas(7, [len(z), len(rep), len(grupos), G0, int((grupos > 1).sum()), Rce(z, urb.area), Rce(U, urb.area),
              float(np.median(d7)), float(np.median(d7u)), len(U), l7, l7u])
    textos(7, ["0"], ["dos", "cero"], [len(rep), len(grupos), f"{100 * G0:.1f}", "cero", _mil(np.median(d7)),
                                       _mil(np.median(d7u)), f"{l7:.2f}", f"{l7u:.2f}"])
    sentido(7, int((grupos > 1).sum()) == len(grupos), ["se conservan", "colapsar quitaría", "si se ignoran los pesos"],
            ["se colapsan"])
    # --- E8 -------------------------------------------------------------
    px = np.array([2, 2.3, 7, 7.4, 5, 1.]); py = np.array([2, 2.4, 4, 4.3, 1, 5.])
    mx, my = px.copy(), py.copy(); mx[1], my[1] = 3.5, 3

    def K6(x, y, r):
        dx, dy = np.abs(x[:, None] - x[None, :]), np.abs(y[:, None] - y[None, :])
        d = np.round(np.hypot(dx, dy), 9)
        w = 60 / ((10 - dx) * (6 - dy))
        s = (d <= r) & ~np.eye(6, dtype=bool)
        return int(s.sum()), float(w[s].sum()), float(2 * w[s].sum()), d[~np.eye(6, dtype=bool)]
    LmR = lambda K, r: math.sqrt(K / math.pi) - r
    c06, c15, m06, m15 = K6(px, py, 0.6), K6(px, py, 1.5), K6(mx, my, 0.6), K6(mx, my, 1.5)
    entre = int(((c06[3] > 0.6) & (c06[3] <= 1.5)).sum())
    curva = [(u, LmR(K6(px, py, u)[2], u)) for u in np.arange(5, 151) / 100]
    r_max, L_max = max(curva, key=lambda par: par[1])
    az = R["e8_azar"]
    filas(8, [c06[0], c06[1], c06[2], c15[2], math.pi * 0.36, math.pi * 2.25, LmR(c06[2], 0.6), LmR(c15[2], 1.5),
              entre, L_max, f"{r_max:.2f}", m06[0], m06[2], LmR(m06[2], 0.6), LmR(m15[2], 1.5), az[0], az[1], az[2],
              "no, a partir de la curva sola"])
    textos(8, ["seis", "0", "10", "0", "6", "2", "2", "2.3", "2.4", "7", "4", "7.4", "4.3", "5", "1", "1", "5", "1",
               "1", "0.6", "1.5", "0.05", "1.5", "0.01", "0.6", "1.5", "3.5", "3", "seis", "cero",
               "0.51", "1.5", "9999", "6", "2026", "0.6", "1.5", "cero", "0.51", "1.5"], [],
           ["cero", "dos", "0.5", "mitad", f"{c06[2] - m06[2]:.2f}", f"{c06[2]:.2f}", "1.5", "1.5", "seis",
            round(10 * az[1]), "10", "cero", round(100 * az[2]), "100", "0.6", round(1000 * az[0]), "1000", "11",
            "dos", "0.5", "1.5", "cuarto"])
    sentido(8, az[0] < 0.02 and az[1] > 0.3, ["no se puede escribir a partir de la curva"], ["sí se puede escribir"])
    # --- E9 -------------------------------------------------------------
    p9 = patron("swedishpines")
    dx = np.abs(p9[:, None, 0] - p9[None, :, 0]); dy = np.abs(p9[:, None, 1] - p9[None, :, 1])
    fuera_d = ~np.eye(len(p9), dtype=bool)
    dx, dy = dx[fuera_d], dy[fuera_d]
    d = np.hypot(dx, dy)
    w = 9600 / ((96 - dx) * (100 - dy))

    def anillos(ancho):
        hi = np.arange(ancho, 25, ancho)
        g = np.array([w[(d > h - ancho) & (d <= h)].sum() for h in hi])
        return hi, 9600 / (len(p9) * (len(p9) - 1)) * g / (math.pi * (hi ** 2 - (hi - ancho) ** 2))
    an = [anillos(k) for k in (1, 2, 3)]
    en3 = [float(g[hi >= 3][0]) for hi, g in an]
    max9 = [float(g[hi <= 9].max()) for hi, g in an]
    filas(9, [_junta(f"{x:.3f}" for x in an[1][1][k:k + 4]) for k in (0, 4, 8)] + [float(d.min()), int((d <= 5).sum() // 2),
              _junta(f"{x:.3f}" for x in en3), _junta(f"{x:.3f}" for x in max9)])
    textos(9, ["96", "100", "1", "0", "24", "1", "2", "3", "2", "dos", "5", "3", "mitad", "3", "tres", "tres"], ["0"],
           ["mitad", "3", f"{en3[0]:.2f}", f"{en3[1]:.2f}", f"{en3[2]:.2f}", int((d <= 5).sum() // 2), "5", "tres",
            f"{d.min():.1f}",
            _mil(10 * d.min()), "9", f"{max(max9):.2f}", "11"])
    sentido(9, max(max9) < 1, ["hay menos parejas que las esperadas", "lo decide un test global"],
            ["más parejas que las esperadas"])
    # --- E10 ------------------------------------------------------------
    n10 = len(u_ofi)
    pts = shapely.points(u_ofi)
    al_per = shapely.distance(urb.boundary, pts)
    al_dc = shapely.distance(dc.boundary, pts)
    arb, arb_t = cKDTree(u_ofi), cKDTree(ofi)
    # la covarianza de la ventana, rasterizada a 25 m: |W ∩ (W+v)| para todo v de una vez
    h = 25.0
    cx, cy = np.meshgrid(np.arange(x0 + h / 2, x1, h), np.arange(y0 + h / 2, y1, h))
    M = shapely.contains_xy(urb, cx, cy).astype(float)
    ny, nx_ = M.shape
    F2 = np.fft.rfft2(M, s=(2 * ny, 2 * nx_))
    cov = np.fft.irfft2(F2 * np.conj(F2), s=(2 * ny, 2 * nx_))
    pares = np.array(list(arb.query_pairs(3000)))
    delta = u_ofi[pares[:, 1]] - u_ofi[pares[:, 0]]
    ix, iy = delta[:, 0] / h, delta[:, 1] / h
    i0, j0 = np.floor(iy).astype(int), np.floor(ix).astype(int)
    ty, tx = iy - i0, ix - j0
    at = lambda i, j: cov[i % (2 * ny), j % (2 * nx_)]
    solape = ((1 - ty) * (1 - tx) * at(i0, j0) + (1 - ty) * tx * at(i0, j0 + 1)
              + ty * (1 - tx) * at(i0 + 1, j0) + ty * tx * at(i0 + 1, j0 + 1))
    peso = M.sum() / solape
    dist = np.hypot(delta[:, 0], delta[:, 1])
    p10 = []
    for k, r in enumerate((500, 1000, 3000)):
        comp, cen = al_dc > r, al_per > r
        den = np.array([len(v) - 1 for v in arb.query_ball_point(u_ofi, r)])
        real = np.array([len(v) - 1 for v in arb_t.query_ball_point(u_ofi, r)])
        s = dist <= r
        tr = 2 * peso[s].sum() / n10
        tr_c = (peso[s] * (cen[pares[s, 0]].astype(float) + cen[pares[s, 1]])).sum() / cen.sum()
        a.cierto(abs(tr / R["e10"][k]["trans"] - 1) < 2e-3 and abs(tr_c / R["e10"][k]["restringida"] - 1) < 2e-3,
                 f"E10: la traslación a {r} m, por otra vía",
                 f"{tr:.3f}/{tr_c:.3f} contra {R['e10'][k]['trans']:.3f}/{R['e10'][k]['restringida']:.3f}")
        p10.append(dict(r=r, completas=int(comp.sum()), incompletas=int((~comp).sum()), centros=int(cen.sum()),
                        crudo=den.mean(), borde=den[cen].mean(), archivo=real.mean(), crudo_c=den[comp].mean(),
                        reales_c=real[comp].mean(), reales_borde=real[cen].mean(), **R["e10"][k]))
    tres = lambda c: _junta(f"{q[c]:.3f}" for q in p10)
    q3 = p10[2]
    filas(10, [tres("crudo"), tres("borde"), _junta(q["centros"] for q in p10), tres("trans"), tres("archivo"),
               int(round(float(al_per.max()))), _junta(q["completas"] for q in p10), _junta(q["incompletas"] for q in p10),
               tres("crudo_c"), tres("reales_c"), q3["centros"],
               f"{q3['borde']:.1f} · {q3['restringida']:.1f}",
               f"al menos {q3['archivo']:.1f}; {q3['reales_c']:.1f} donde se puede contar",
               "una corregida, igual en el dato y en las simulaciones"])
    l_resto, l_urb = lam[1], lam[0]
    textos(10, [_mil(n10), "500", "1000", "3000", "cuatro", "3000", "3"], ["cuatro"],
           [f"{q3['reales_c']:.1f}", "3", q3["completas"], _mil(n10), q3["incompletas"], f"{q3['archivo']:.1f}",
            q3["completas"], f"{q3['crudo_c']:.1f}", _mil(n10), f"{q3['trans']:.1f}", f"{q3['archivo']:.1f}",
            q3["centros"], "3", f"{q3['borde']:.1f}", f"{q3['restringida']:.1f}", q3["centros"],
            f"{q3['borde']:.1f}", f"{q3['archivo']:.1f}", f"{q3['reales_c']:.1f}", q3["completas"]])
    a.cierto(q3["restringida"] > 1.15 * q3["borde"],
             "E10: la traslación restringida se pasa de lo que cuentan sus centros")
    sentido(10, q3["incompletas"] > 0 and q3["archivo"] < q3["reales_c"],
            ["es una cota inferior", "no es una cuenta de vecinas que existan", "no de si a ese centro le falta disco"],
            ["cota superior"])
    a.cierto("solo es real donde el archivo llega" in S["e10"]["pista"],
             "E10: la pista dice hasta dónde es real una cuenta")
    # --- E11 ------------------------------------------------------------
    eL, eK = R["e11"]["L"], R["e11"]["K"]
    obsK = {u: 9600 / (len(p9) * (len(p9) - 1)) * w[d <= u].sum() for u in (3, 12, 24)}
    desvK = [obsK[u] - math.pi * u ** 2 for u in (3, 12, 24)]
    desvL = [math.sqrt(obsK[u] / math.pi) - u for u in (3, 12, 24)]
    fuera = [i * 0.25 for i in eL["fuera"]]
    rr11 = np.arange(97) / 4
    obs_t = np.array([9600 / (len(p9) * (len(p9) - 1)) * w[d <= u].sum() for u in rr11])
    o12, o24 = (float(((obs_t - math.pi * rr11 ** 2)[rr11 <= h] ** 2).sum()) for h in (12, 24))
    filas(11, [len(fuera), f"{min(fuera):g} · {max(fuera):g}", eL["p12"], eL["p24"], eK["p12"], eK["p24"],
               _junta(f"{x:.3f}" for x in eK["sd"]), _junta(_men(x) for x in desvK),
               _junta(f"{x:.3f}" for x in eL["sd"]), _junta(_men(x) for x in desvL),
               f"{100 * (1 - o12 / o24):.0f} % · {100 * eK['lejos']:.0f} %", _junta(f"{x:.0f}" for x in eK["q95"]),
               f"{o12:.0f} · {o24:.0f}", "no: se rotula exploratorio"])
    a.cierto(len(fuera) == eL["abajo"], "E11: la banda solo se sale por debajo")
    textos(11, ["0", "12", "999", "71", "2026", "95", "25", "999", "0", "0.25", "24", "97", "0", "24", "0", "12", "0",
                "24", "5", "3", "12", "24", "6", "9"], [],
           [f"{eL['p12']:.3f}", "tres", "cuatro", "0", "24", round(eK["sd"][2] / eK["sd"][0]), "24", "3",
            f"{eL['sd'][2] / eL['sd'][0]:.1f}", "0", "24", f"{100 * eK['lejos']:.0f}", "12",
            f"{100 * (1 - o12 / o24):.0f}", "0", "12", "0", "24", "95", f"{eK['q95'][1] / eK['q95'][0]:.1f}",
            f"{o24 / o12:.2f}", "6", "9"])
    sentido(11, eK["p24"] > 0.1 and eK["lejos"] > 0.85 and o24 / o12 < 1.5,
            ["El p se rotula exploratorio", "no la señal"], ["sigue siendo confirmatorio"])
    # --- Lo que antes decían dos ejercicios y ahora dice la prosa -------
    mc11 = S["m11_celulas"]
    for clave, k in (("dclf_K_completo", "completo"), ("dclf_K_corto", "corto"), ("dclf_L", "L")):
        a.igual(R["m11"][k], mc11[clave], f"M11: células, p de {clave}", 5e-6)
    a.cierto(R["donnelly"] is False and S["m3_borde"]["donnelly_en_bogota"] is False,
             "M3: Donnelly no existe para el perímetro urbano", str(R["donnelly"]))


def main() -> int:
    a = Auditoria("Precálculo del capítulo 4 verificado")
    D, p_datos = carga("CAP4_DATOS", "cap4_datos.json")
    M, p_mapas = carga("CAP4_MAPAS", "cap4_mapas.json")
    S, p_sol = carga("CAP4_SOLUCIONES", "cap4_soluciones.json")

    # -----------------------------------------------------------------
    a.titulo("1 · Los datos primarios, releídos con geopandas")
    # -----------------------------------------------------------------
    cole = gpd.read_file(PROCESADO / "bogota_colegios.gpkg")
    v_urb = gpd.read_file(PROCESADO / "bogota_ventana_urbana.gpkg")
    v_dc = gpd.read_file(PROCESADO / "bogota_ventana_dc.gpkg")
    a.igual(len(cole), D["m1"]["sedes_total"], "sedes leídas del GeoPackage")
    a.cierto(cole.crs.to_epsg() == 9377, "el CRS de las sedes es EPSG:9377",
             str(cole.crs.to_epsg()))

    w_urb = v_urb.union_all() if hasattr(v_urb, "union_all") else v_urb.unary_union
    w_dc = v_dc.union_all() if hasattr(v_dc, "union_all") else v_dc.unary_union
    XY = np.c_[cole.geometry.x.values, cole.geometry.y.values]

    a.salta("que GEOS acierte las áreas",
            "shapely y sf llaman al MISMO GEOS: aquí se audita el análisis, no el motor")

    for clave, w in (("urbana", w_urb), ("dc", w_dc)):
        pub = D["m1"][clave]
        a.cerca(w.area / 1e6, pub["area_km2"], f"m1/{clave}: área en km²", 1e-6)
        a.cerca(w.length / 1000, pub["perimetro_km"],
                f"m1/{clave}: perímetro en km", 1e-6)
        # PIEZAS Y AGUJEROS, POR SEPARADO. Esta comprobación falló la
        # primera vez y tenía razón: el generador publicaba
        # `length(owin$bdry)` bajo el nombre `partes`, y eso no son
        # piezas —son componentes de frontera, o sea piezas MÁS
        # agujeros—. Aquí las piezas las cuenta shapely y los agujeros
        # son los anillos interiores, que es la estructura explícita.
        piezas = list(w.geoms) if hasattr(w, "geoms") else [w]
        agujeros = sum(len(g.interiors) for g in piezas)
        a.igual(len(piezas), pub["piezas"], f"m1/{clave}: piezas disjuntas de la ventana")
        a.igual(agujeros, pub["agujeros"], f"m1/{clave}: agujeros de la ventana")
        a.igual(len(piezas) + agujeros, pub["componentes_frontera"],
                f"m1/{clave}: piezas + agujeros = componentes")
        # Los puntos dentro, con el criterio de shapely. Que coincida con
        # el de spatstat NO es trivial —son dos motores decidiendo qué es
        # «dentro»— y por eso se comprueba en vez de suponerse.
        dentro = gpd.GeoSeries(cole.geometry).covered_by(w).values
        a.igual(int(dentro.sum()), pub["n"], f"m1/{clave}: sedes dentro de la ventana")
        a.igual(len(cole) - int(dentro.sum()), pub["fuera"],
                f"m1/{clave}: sedes descartadas por caer fuera")
        a.cerca(int(dentro.sum()) / (w.area / 1e6), pub["lambda_km2"],
                f"m1/{clave}: lambda por km²", 1e-6)

    dentro_urb = gpd.GeoSeries(cole.geometry).covered_by(w_urb).values
    dentro_dc = gpd.GeoSeries(cole.geometry).covered_by(w_dc).values
    XU = XY[dentro_urb]
    A_URB = w_urb.area
    a.cerca(D["m1"]["urbana"]["lambda_km2"] / D["m1"]["dc"]["lambda_km2"],
            D["m1"]["factor_lambda"], "m1: el factor entre las dos lambdas", 1e-9)
    a.igual(int(dentro_dc.sum()) - int(dentro_urb.sum()), D["m1"]["diferencia_n"],
            "m1: cuántas sedes más caben en la ventana grande")
    a.cerca(w_dc.area / w_urb.area, D["m1"]["cociente_area"],
            "m1: cuántas veces más grande es la ventana del D.C.", 1e-9)
    # La afirmación del módulo, comprobada como afirmación y no como cifra:
    # el numerador apenas se mueve y el denominador se cuadruplica.
    a.cierto(D["m1"]["aumento_n_pct"] < 10 and D["m1"]["cociente_area"] > 4,
             "m1: n sube poco y el área se multiplica",   # la tesis del módulo
             f"n +{D['m1']['aumento_n_pct']:.1f} %, área x{D['m1']['cociente_area']:.2f}")

    # -----------------------------------------------------------------
    a.titulo("2 · Intensidad y cuadrantes, recontados con el convenio de cut()")
    # -----------------------------------------------------------------
    q = D["m2"]["urbana"]
    caja_u = np.array(w_urb.bounds)[[0, 1, 2, 3]]
    obs = conteos_rejilla(XU[:, 0], XU[:, 1], caja_u, q["nx"], q["ny"])
    a.igual(int(obs.sum()), q["n_obs"], "m2: los conteos suman las sedes de dentro")
    esp = areas_celdas(w_urb, caja_u, q["nx"], q["ny"]) / A_URB * int(obs.sum())
    # Las celdas que no tocan la ventana no son celdas: spatstat las
    # descarta y aquí también, o los grados de libertad no cuadran.
    vivas = esp > 0
    a.igual(int(vivas.sum()), q["celdas"], "m2: celdas que tocan la ventana")
    a.igual(int(vivas.sum()) - 1, q["gl"], "m2: grados de libertad = celdas - 1")
    chi2, _ = chi2_cuadrantes(obs[vivas], esp[vivas])
    a.cerca(chi2, q["chi2"], "m2: chi² del test de cuadrantes", 1e-3)
    a.igual(float(np.mean(obs[vivas])), q["media"], "m2: media de conteos por celda", 1e-6)
    a.cerca(float(np.var(obs[vivas], ddof=1)), q["var"], "m2: varianza de los conteos", 1e-6)
    a.cerca(float(np.var(obs[vivas], ddof=1) / np.mean(obs[vivas])), q["dispersion"],
            "m2: índice de dispersión = var/media", 1e-6)
    # La REFERENCIA del módulo, que hasta T2.4 no se recalculaba aquí: lo que
    # un Poisson homogéneo daría de media sobre esta misma rejilla. La caja de
    # derivación la deduce, así que conviene medirla y no creerla.
    a.cerca(float(1 + np.var(esp[vivas], ddof=1) / np.mean(esp[vivas])), q["dispersion_nula"],
            "m2: la referencia 1 + S²(E)/Ē", 1e-6)
    # Y la identidad que la caja usa para decir que Ē ya está a la vista: las
    # esperanzas suman n, luego su media es la media de los conteos.
    a.cerca(float(np.mean(esp[vivas])), q["media"],
            "m2: Ē es la media de los conteos, porque las esperanzas suman n", 1e-6)
    a.igual(int(np.sum(obs[vivas] == 0)), q["vacios"], "m2: celdas vacías")
    a.igual(int(np.max(obs[vivas])), q["maximo"], "m2: la celda más poblada")
    a.igual(int(np.sum(esp[vivas] < 5)), q["celdas_esperanza_baja"],
            "m2: celdas con esperanza < 5")   # el supuesto que discute el módulo 5

    # LAS LÍNEAS DEL SIMULADOR (auditoría R2, V02), rehechas con las
    # esperanzas de aquí. La naranja es la del Poisson homogéneo celda a celda: la
    # suma, celda a celda, de la probabilidad Poisson de caer en cada clase
    # con la media de SU celda recortada. La gris, una Poisson de media
    # común, la que el recuadro descarta. Las clases son las de `hist()`:
    # (b_k, b_k+1], salvo la primera, que incluye el 0.
    hu = D["m2"]["urbana_hist"]
    bordes = np.array(hu["bordes"], dtype=float)

    def en_clase(mu):
        pr = np.diff(poisson.cdf(bordes, mu))
        pr[0] += poisson.pmf(0, mu)
        return pr
    ov = obs[vivas]
    clase = np.clip(np.searchsorted(bordes, ov, side="left") - 1, 0, len(bordes) - 2)
    a.cierto(np.array_equal(np.bincount(clase, minlength=len(bordes) - 1), hu["conteo"]),
             "m2/simulador: las barras son el reparto de los conteos")
    mezcla = np.sum([en_clase(e) for e in esp[vivas]], axis=0)
    comun = en_clase(float(np.mean(ov))) * len(ov)
    a.cierto(np.allclose(mezcla, hu["teorico"], rtol=1e-5, atol=1e-9),
             "m2/simulador: la del Poisson homogéneo es la mezcla de las celdas",
             f"máx. dif. {float(np.max(np.abs(mezcla - np.array(hu['teorico'])))):.2e}")
    a.cierto(np.allclose(comun, hu["teorico_media_comun"], rtol=1e-5, atol=1e-9),
             "m2/simulador: la gris es una Poisson de media común")
    # La cola que la prosa lee: desde la primera clase en que la mezcla ya no
    # espera, entre todas las que quedan, ni una vigésima de celda.
    cola = hu["cola"]
    resto = np.cumsum(mezcla[::-1])[::-1]
    k = int(np.argmax(resto < 0.05))
    a.igual(bordes[k], cola["desde"], "m2/cola: empieza donde la mezcla ya no espera nada")
    en_cola = ov[ov > bordes[k]]
    a.igual(len(en_cola), cola["celdas"], "m2/cola: celdas observadas en ella", 0)
    a.igual(int(en_cola.min()), cola["minimo"], "m2/cola: la menos poblada", 0)
    a.igual(int(en_cola.max()), cola["maximo"], "m2/cola: la más poblada", 0)
    a.cierto(en_cola.min() > esp[vivas].max(),
             "m2/cola: todas superan la esperanza de la celda más grande",
             f"{int(en_cola.min())} > {esp[vivas].max():.2f}")
    a.cierto(q["p_valor"] > 0, "m2: el p-valor publicado no es cero",
             f"{q['p_valor']:.3g}")
    a.cerca(math.log10(q["p_valor"]), q["p_log10"], "m2: el log10 del p-valor", 1e-6)
    # Las tres unidades de la misma intensidad, que el módulo publica para
    # que el estudiante reconozca 5,7e-06 cuando lo calcule en m².
    # LA TOLERANCIA AQUÍ ES ABSOLUTA, y no por comodidad. El JSON redondea
    # a 10 DECIMALES, no a 10 cifras significativas, y lambda en m² vale
    # 5,7e-06: a diez decimales de eso solo sobreviven cinco cifras. Una
    # tolerancia relativa de 1e-9 exigiría una precisión que el propio
    # formato de publicación ya destruyó. Se comprueba contra el redondeo
    # que de verdad hay.
    a.igual(D["m2"]["lambda_urbana_km2"] / 1e6, D["m2"]["lambda_urbana_m2"],
            "m2: lambda en m² es la de km² dividida por 1e6", 1e-10)
    a.cerca(D["m2"]["lambda_urbana_km2"] / 100, D["m2"]["lambda_urbana_ha"],
            "m2: lambda en hectáreas", 1e-9)

    # La identidad exacta que el generador ancla: en celdas de ÁREA IGUAL,
    # el chi2 es el índice de dispersión por los grados de libertad. Vale
    # para japanesepines (cuadrado unidad) y no para Bogotá.
    qj = D["m2"]["japanesepines"]
    a.cerca(qj["dispersion"] * qj["gl"], qj["chi2"],
            "m2: chi² = dispersión x gl en celdas de igual área", 1e-6)
    a.cierto(abs(q["dispersion"] * q["gl"] - q["chi2"]) > 1e-6,
             "m2: y NO vale sobre la ventana urbana",   # sus celdas no son iguales
             f"{q['dispersion'] * q['gl']:.2f} contra {q['chi2']:.2f}")

    # -----------------------------------------------------------------
    a.titulo("3 · Los tres regímenes, con las distancias de scipy")
    # -----------------------------------------------------------------
    reg = pd.read_csv(SALIDAS / "cap4_regimenes.csv")
    a.salta("que R leyera bien spatstat.data",
            "las coordenadas canónicas vienen del CSV que escribió R; aquí se audita "
            "la matemática sobre ellas, no la lectura del paquete")
    # CUATRO en el módulo 3 y TRES con curva. `swedishpines` publica
    # cifras y no tiene mapa ni funciones de resumen; separarlos evita
    # auditar lo que no existe y, sobre todo, evita NO auditar lo que sí:
    # hasta que el arnés lo señaló, swedishpines no lo miraba nadie.
    CANON = ("cells", "japanesepines", "redwood", "swedishpines")
    CON_CURVA = ("cells", "japanesepines", "redwood")
    for nm in CANON:
        d = reg[reg.patron == nm]
        pub = D["m3"][nm]
        x, y = d.x.values, d.y.values
        a.igual(len(x), pub["n"], f"m3/{nm}: número de puntos")
        v = pub["ventana"]
        a.cerca((v[2] - v[0]) * (v[3] - v[1]), pub["area"],
                f"m3/{nm}: el área es la de su ventana rectangular", 1e-9)
        a.cierto(pub["ventana_rectangular"] == 1,
                 f"m3/{nm}: la ventana es un rectángulo")
        a.cerca(2 * ((v[2] - v[0]) + (v[3] - v[1])), pub["perimetro"],
                f"m3/{nm}: perímetro del rectángulo", 1e-9)
        a.cierto(x.min() >= v[0] and x.max() <= v[2] and
                 y.min() >= v[1] and y.max() <= v[3],
                 f"m3/{nm}: todos los puntos caen en la ventana")
        ce, nn = clark_evans_ingenuo(x, y, pub["area"])
        a.cerca(float(np.mean(nn)), pub["nn_media"], f"m3/{nm}: distancia media al vecino")
        a.cerca(float(np.std(nn, ddof=1)), pub["nn_sd"], f"m3/{nm}: desviación de esa distancia")
        a.cerca(float(np.min(nn)), pub["nn_min"], f"m3/{nm}: la menor")
        a.cerca(float(np.max(nn)), pub["nn_max"], f"m3/{nm}: la mayor")
        a.cerca(0.5 / math.sqrt(len(x) / pub["area"]), pub["nn_esperada"],
                f"m3/{nm}: la del azar, 1/(2 raíz de lambda)")
        a.cerca(ce, pub["clark_evans"], f"m3/{nm}: R de Clark-Evans ingenuo")
        # Donnelly, escrito aquí con su fórmula: es la tercera vez que se
        # escribe en el proyecto (R, el capítulo 1 y esto) y las tres tienen
        # que coincidir o alguna transcribió mal el 0,0412.
        n_, ar = len(x), pub["area"]
        den = (0.5 * math.sqrt(ar / n_) +
               (0.0514 + 0.0412 / math.sqrt(n_)) * pub["perimetro"] / n_)
        a.cerca(float(np.mean(nn)) / den, pub["clark_evans_donnelly"],
                f"m3/{nm}: R con la corrección de Donnelly")

    ce_bog, nn_bog = clark_evans_ingenuo(XU[:, 0], XU[:, 1], A_URB)
    a.cerca(ce_bog, D["m3"]["bogota"]["clark_evans"], "m3/bogota: R de Clark-Evans")
    a.cierto(D["m3"]["bogota"]["ventana_rectangular"] == 0,
             "m3/bogota: su ventana NO es un rectángulo")
    a.cierto(D["m3"]["swedishpines"]["clark_evans"] > 1,
             "m3/swedishpines: es regular, como el módulo afirma",
             f"{D['m3']['swedishpines']['clark_evans']:.4f}")
    a.cierto(D["m3"]["cells"]["clark_evans"] > 1 > D["m3"]["redwood"]["clark_evans"],
             "m3: los regímenes se ordenan como el módulo afirma",
             f"cells {D['m3']['cells']['clark_evans']:.4f} > 1 > "
             f"redwood {D['m3']['redwood']['clark_evans']:.4f}")

    # -----------------------------------------------------------------
    a.titulo("4 · CSR: la Poisson, con scipy")
    # -----------------------------------------------------------------
    m4 = D["m4"]
    a.igual(len(m4["hist_k"]), len(m4["hist_obs"]), "m4: el histograma tiene tantas alturas como valores")
    a.igual(int(np.sum(m4["hist_obs"])), m4["n_realizaciones"],
            "m4: el histograma suma las realizaciones simuladas")
    teo = poisson.pmf(np.array(m4["hist_k"]), m4["lambda"]) * m4["n_realizaciones"]
    a.cierto(float(np.max(np.abs(teo - np.array(m4["hist_teorico"])))) < 1e-4,
             "m4: la curva teórica publicada es la Poisson de scipy",
             f"máxima diferencia {float(np.max(np.abs(teo - np.array(m4['hist_teorico'])))):.2e}")
    # Las dos propiedades de Poisson que el módulo enseña.
    a.cierto(abs(m4["conteo_media"] - m4["lambda"]) < 0.6,
             "m4: la media del conteo es lambda|W|", f"{m4['conteo_media']:.3f}")
    a.cierto(abs(m4["conteo_var"] - m4["lambda"]) < 3.5,
             "m4: la varianza también, que es la firma de Poisson",
             f"{m4['conteo_var']:.3f}")
    R = m4["R_csr"]
    a.igual(R["bajo_1"] + R["sobre_1"], R["n"],
            "m4: las R por debajo y por encima de 1 suman todas")
    a.cierto(R["min"] < 0.9 and R["max"] > 1.1,
             "m4: el azar puro llega a R lejos de 1 por los dos lados",
             f"[{R['min']:.4f}, {R['max']:.4f}]")
    a.cierto(R["q025"] > R["min"] and R["q975"] < R["max"],
             "m4: el intervalo central queda dentro del recorrido")
    for i, z in enumerate(m4["realizaciones"]):
        a.igual(len(z["x"]), z["n"], f"m4: la realización {i+1} publica tantas x como puntos")
        a.igual(len(z["y"]), z["n"], f"m4: y tantas y como puntos")

    # -----------------------------------------------------------------
    a.titulo("5 · La ceguera del chi², rehecha desde las coordenadas publicadas")
    # -----------------------------------------------------------------
    m5 = D["m5"]
    v_red = D["m3"]["redwood"]["ventana"]
    x1, y1 = np.array(m5["x1"]), np.array(m5["y1"])
    x2, y2 = np.array(m5["x2"]), np.array(m5["y2"])
    a.igual(len(x1), m5["n"], "m5: el patrón original publica n coordenadas")
    a.igual(len(x2), m5["n"], "m5: el rebarajado publica las mismas")
    c1 = conteos_rejilla(x1, y1, v_red, m5["nx"], m5["nx"])
    c2 = conteos_rejilla(x2, y2, v_red, m5["nx"], m5["nx"])
    # LA COMPROBACIÓN QUE SOSTIENE EL MÓDULO. No se compara el chi2: se
    # comparan los CONTEOS celda a celda, que es lo que la rebaraja
    # promete conservar. Dos vectores distintos pueden dar chi2 parecidos.
    a.cierto(np.array_equal(c1, c2),
             "m5: el rebarajado conserva cada conteo",
             f"difieren en {int(np.sum(c1 != c2))} celdas")

    # LOS 25 CONTEOS PUBLICADOS, uno a uno contra este recuento (T3.3).
    #
    # El capítulo los saca a la tabla de respaldo del mapa: para quien no
    # ve los dos lienzos, esa tabla ES el módulo, así que sus cifras
    # necesitan el mismo control que las de la prosa. Hasta aquí el
    # auditor comprobaba que c1 y c2 coinciden ENTRE SÍ, que es otra cosa:
    # los dos podrían coincidir y ninguno ser el reparto que el JSON
    # publica.
    #
    # ORIENTACIÓN, que es donde esto se rompe si se rompe: el JSON publica
    # las filas de ARRIBA ABAJO —el orden en que `quadratcount()` las
    # imprime y en que se ven en el mapa— mientras que `conteos_rejilla`
    # indexa [ix, iy] con iy creciendo HACIA ARRIBA. La fila k de arriba
    # es, por tanto, iy = ny - 1 - k. Comparar sin darle la vuelta pasaría
    # sobre una matriz simétrica y fallaría sobre cualquier otra.
    cel = m5["celdas"]
    ny5 = cel["ny"]
    a.igual(len(cel["original"]), ny5, "m5: la tabla publica ny filas")
    a.igual(len(cel["columnas_x"]), cel["nx"], "m5: y nx columnas")
    pub1 = np.array([[cel["original"][k][i] for i in range(cel["nx"])]
                     for k in range(ny5)])
    pub2 = np.array([[cel["rebarajado"][k][i] for i in range(cel["nx"])]
                     for k in range(ny5)])
    rec = np.array([[int(c1[i, ny5 - 1 - k]) for i in range(cel["nx"])]
                    for k in range(ny5)])
    a.cierto(np.array_equal(pub1, rec),
             "m5: los 25 conteos son los del recuento propio",
             f"difieren en {int(np.sum(pub1 != rec))} celdas")
    a.cierto(np.array_equal(pub2, rec),
             "m5: y los del rebarajado, los mismos",
             f"difieren en {int(np.sum(pub2 != rec))} celdas")
    a.igual(int(pub1.sum()), m5["n"], "m5: los 25 conteos suman los puntos del patrón")
    esp5 = np.full(c1.shape, c1.sum() / c1.size)
    chi5, _ = chi2_cuadrantes(c1.ravel(), esp5.ravel())
    a.cerca(chi5, m5["original"]["chi2"], "m5: chi² del original, recalculado", 1e-6)
    a.cerca(chi5, m5["rebarajado"]["chi2"], "m5: y el del rebarajado es el mismo", 1e-6)
    a.igual(m5["original"]["chi2"], m5["rebarajado"]["chi2"],
            "m5: los dos chi² coinciden al último decimal", 1e-9)
    # Y lo que sí los separa.
    arb1 = cKDTree(np.c_[x1, y1]); arb2 = cKDTree(np.c_[x2, y2])
    nn1 = arb1.query(np.c_[x1, y1], k=2)[0][:, 1]
    nn2 = arb2.query(np.c_[x2, y2], k=2)[0][:, 1]
    a.cerca(float(np.mean(nn1)), m5["nn_original"], "m5: distancia media al vecino, original")
    a.cerca(float(np.mean(nn2)), m5["nn_rebarajado"], "m5: la del rebarajado")
    a.cerca(float(np.mean(nn2) / np.mean(nn1)), m5["nn_cociente"], "m5: su cociente")
    a.cierto(m5["nn_cociente"] > 1.2,
             "m5: rebarajar separa a los vecinos de forma apreciable",
             f"x{m5['nn_cociente']:.2f}")

    # -----------------------------------------------------------------
    a.titulo("6 · El barrido del tamaño de cuadrante")
    # -----------------------------------------------------------------
    m6 = D["m6"]
    for clave in ("redwood", "japanesepines", "bogota"):
        b = m6[clave]
        n_filas = len(b["nx"])
        a.igual(n_filas, len(m6["nxs"]), f"m6/{clave}: una fila por tamaño barrido")
        for campo in ("celdas", "chi2", "gl", "p_valor", "dispersion", "rechaza"):
            a.igual(len(b[campo]), n_filas, f"m6/{clave}: la columna `{campo}` está completa")
        a.cierto(all(b["gl"][i] == b["celdas"][i] - 1 for i in range(n_filas)),
                 f"m6/{clave}: los grados de libertad son celdas - 1")
        a.cierto(all((b["p_valor"][i] < 0.05) == (b["rechaza"][i] == 1)
                     for i in range(n_filas)),
                 f"m6/{clave}: la bandera de rechazo cuadra con su p")
        a.cierto(all(b["celdas"][i] <= m6["nxs"][i] ** 2 for i in range(n_filas)),
                 f"m6/{clave}: no hay más celdas vivas que de rejilla")
    # La afirmación del módulo: al afinar la celda se rompe el supuesto.
    b = m6["redwood"]
    primera = next((m6["nxs"][i] for i in range(len(b["nx"]))
                    if b["celdas_esperanza_baja"][i] > 0), None)
    a.igual(primera, m6["redwood_nx_esperanza_baja"],
            "m6: el primer tamaño con esperanza < 5 es el publicado")
    a.igual(sum(b["rechaza"]), m6["redwood_rechazos"], "m6: el conteo de rechazos de redwood")
    # POR QUÉ EMPEORA EL p DE LA REJILLA FINA (auditoría R2, V05). Las
    # parejas que comparten celda salen de los conteos de la rejilla de 20×20
    # sobre las coordenadas publicadas, y en celdas iguales el χ² es función
    # de ellas: X² = 2m·parejas/n + m − n. El p de Monte Carlo sale del
    # generador aleatorio de R; se auditan su sentido y su cociente.
    rf = m6["redwood_fina"]
    xr, yr = np.array(D["m5"]["x1"]), np.array(D["m5"]["y1"])
    cf = conteos_rejilla(xr, yr, D["m3"]["redwood"]["ventana"], rf["nx"], rf["nx"])
    n_r, m_r = int(cf.sum()), rf["nx"] ** 2
    parejas = int(np.sum(cf * (cf - 1) // 2))
    a.igual(parejas, rf["parejas"], "m6/fina: parejas de plántulas en la misma celda", 0)
    a.cerca(n_r * (n_r - 1) / 2 / m_r, rf["parejas_azar"], "m6/fina: las que daría el azar, C(n,2)/m")
    a.cerca(2 * m_r * parejas / n_r + m_r - n_r, b["chi2"][-1],
            "m6/fina: el χ² es función de las parejas", 1e-6)
    a.cierto(rf["p_mc"] > b["p_valor"][-1] and rf["p_mc"] > rf["p_mc_10"],
             "m6/fina: simulando la nula, el p es mayor que el asintótico y que el de 10×10")
    a.cerca(rf["p_mc"] / b["p_valor"][-1], rf["veces_mc"], "m6/fina: cuántas veces el de la tabla", 1e-6)
    # Y POR QUÉ NO RECHAZA LA MÁS GRUESA: le falta potencia, no vista. El χ²
    # de cola superior con sus grados de libertad, y su inverso redondeado.
    rg = m6["redwood_gruesa"]
    a.igual(rg["nx"], m6["nxs"][0], "m6/gruesa: es la primera rejilla del barrido", 0)
    a.igual(rg["dispersion"], b["dispersion"][0], "m6/gruesa: su índice de dispersión es el del barrido")
    a.igual(rg["gl"], b["gl"][0], "m6/gruesa: sus grados de libertad", 0)
    p_arr = float(chi2_dist.sf(b["chi2"][0], b["gl"][0]))
    a.cerca(p_arr, rg["p_arriba"], "m6/gruesa: el p por arriba, con scipy", 1e-6)
    a.igual(round(1 / p_arr), rg["una_de_cada"], "m6/gruesa: «una vez de cada»", 0)
    a.cierto(rg["dispersion"] > 2 and not b["rechaza"][0],
             "m6/gruesa: más del doble de dispersa, y aun así no rechaza")

    # -----------------------------------------------------------------
    a.titulo("7 · G y F: el átomo de los duplicados")
    # -----------------------------------------------------------------
    m7 = D["m7"]
    dup = m7["duplicados"]
    XU_t = [tuple(p) for p in np.round(XU, 6)]
    unicos = len(set(XU_t))
    a.igual(len(XU_t) - unicos, dup["repetidos"],
            "m7: coordenadas repetidas contadas con python puro")
    arb = cKDTree(XU)
    nn_u = arb.query(XU, k=2)[0][:, 1]
    a.igual(int(np.sum(nn_u == 0)), dup["implicados"],
            "m7: sedes con un vecino a distancia cero")
    a.igual(int(np.sum(nn_u == 0)), m7["bogota"]["coincidentes"],
            "m7: y el módulo publica ese mismo número")
    from collections import Counter
    a.igual(max(Counter(XU_t).values()), dup["maximo_por_sitio"],
            "m7: el máximo de sedes en un mismo punto")
    # LA IDENTIDAD DEL MÓDULO: la G empírica en r = 0 ES la fracción de
    # puntos coincidentes. Es exacta, así que se exige exacta.
    a.cerca(float(np.mean(nn_u == 0)), dup["g_empirica_en_cero"],
            "m7: G empírica en r=0 = fracción de puntos coincidentes", 1e-6)
    a.igual(dup["g_km_en_cero"], 0.0,
            "m7: y Kaplan-Meier la pone a cero por convenio")
    a.cerca(100 * float(np.mean(nn_u == 0)), m7["bogota"]["coincidentes_pct"],
            "m7: el porcentaje de coincidentes", 1e-6)
    # El distractor de la retro del cuestionario: la fracción publicada por
    # TODAS las sedes georreferenciadas, no por las de la ventana.
    a.igual(round(dup["g_empirica_en_cero"] * D["m1"]["sedes_total"]),
            dup["con_todas_las_sedes"], "m7: la fracción por todas las sedes (retro)")
    a.salta("el estimador km de G",
            "es un estimador de supervivencia con convenio interno de spatstat; "
            "no hay segunda implementación. Se audita la G empírica, que sí es exacta")

    # -----------------------------------------------------------------
    # LA F, RECALCULADA AQUÍ. Hasta el 2026-09-08 esto era una SALTADA
    # —«no hay segunda implementación»— y el defecto vivía justo dentro:
    # `Fest` se apoya en `distmap()`, que en la máquina del precálculo
    # devuelve 0,492 donde la distancia exacta es 0,7071, y la F publicada
    # era falsa por medio punto. La figura del módulo 7 enseñaba lo
    # contrario de lo que su propio párrafo decía y nadie lo veía, porque
    # el único sitio donde se habría visto estaba declarado como no
    # auditable.
    #
    # LA LECCIÓN, y va escrita para que no se repita: cuando no hay
    # segunda implementación, la salida NO es dejar de mirar. O se
    # escribe la segunda —esto son quince líneas— o se audita una
    # PROPIEDAD que sí se pueda comprobar. Aquí se hacen las dos cosas.
    # -----------------------------------------------------------------
    a.titulo("7b · la F de espacio vacío, reimplementada")

    def f_borde(P, x0, y0, x1, y1, rg, lado=400):
        """F por muestra reducida sobre una ventana RECTANGULAR.

        Los tres canónicos viven en un rectángulo, así que la distancia
        al borde es exacta y de una línea. Bogotá no, y por eso se audita
        aparte: ver más abajo.
        """
        gx = np.linspace(x0, x1, lado)
        gy = np.linspace(y0, y1, lado)
        S = np.stack(np.meshgrid(gx, gy, indexing="ij"), -1).reshape(-1, 2)
        d = cKDTree(P).query(S, k=1)[0]
        b = np.minimum.reduce([S[:, 0] - x0, x1 - S[:, 0],
                               S[:, 1] - y0, y1 - S[:, 1]])
        return np.array([np.mean(d[b > r] <= r) if np.any(b > r) else np.nan
                         for r in rg])

    for nm in ("cells", "japanesepines", "redwood"):
        g = m7[nm]
        P = reg[reg.patron == nm][["x", "y"]].to_numpy()
        x0, y0, x1, y1 = D["m3"][nm]["ventana"]
        rg = np.array(g["r_f"])
        mio = f_borde(P, x0, y0, x1, y1, rg)
        # La tolerancia es de rejilla, no de fórmula: R muestrea 400x400
        # sobre la caja y Python otro tanto, y los sitios no caen en los
        # mismos sitios. 0,01 sobre una curva que va de 0 a 1 es holgado
        # para eso y ridículamente estrecho para el defecto que se busca,
        # que erraba por más de 0,5.
        # `igual` y no `cerca`: `cerca` es tolerancia RELATIVA y aquí el
        # valor publicado es 0, así que su base sería 1e-12 y cualquier
        # diferencia fallaría.
        a.igual(float(np.nanmax(np.abs(mio - np.array(g["f_obs"])))), 0.0,
                f"m7/{nm}: la F publicada, recalculada en Python", tol=0.01)
        # Y LA PROPIEDAD, que es lo que de verdad protege: bajo CSR la F
        # empírica sigue a la teórica. Aquí se comprueba que la teórica
        # publicada es la fórmula y no otra cosa.
        lam = len(P) / ((x1 - x0) * (y1 - y0))
        a.igual(float(np.max(np.abs(1 - np.exp(-lam * np.pi * rg ** 2)
                                    - np.array(g["f_teo"])))), 0.0,
                f"m7/{nm}: la F teórica es 1 - exp(-lambda pi r^2)", tol=1e-5)

    # LA AFIRMACIÓN DEL MÓDULO, auditada: G y F separan los regímenes en
    # direcciones OPUESTAS. Mientras la F estuvo rota esto era falso en
    # los tres, y ninguna comprobación de cifras podía decirlo porque
    # ninguna cifra suelta estaba mal: lo que estaba mal era la curva.
    def _mitad(r, y):
        return r[int(np.argmin(np.abs(np.array(y) - 0.5)))]

    for nm, agregado in (("cells", False), ("redwood", True)):
        g = m7[nm]
        rG = _mitad(g["r_g"], g["g_obs"])
        rF = _mitad(g["r_f"], g["f_obs"])
        a.cierto((rG < rF) == agregado,
                 f"m7/{nm}: {'G sube antes que F' if agregado else 'F sube antes que G'}"
                 f", como afirma el módulo",
                 f"G→0,5 en {rG:.4f} · F→0,5 en {rF:.4f}")

    # LA F DE BOGOTÁ, RECALCULADA, y esto era una SALTADA hasta el
    # 2026-09-17 con el argumento de que «la distancia al borde de un
    # polígono con agujeros no se escribe en una línea». Con shapely se
    # escribe en una, y tarda dos segundos. Y el defecto vivía otra vez
    # dentro de la saltada: `ppp_F_borde()` contaba como espacio vacío los
    # sitios de la rejilla que caen FUERA de la ventana —160 000 en vez de
    # 62 762— y la F publicada no pasaba de 0,363. Es la lección escrita
    # más arriba, repetida un mes después sobre la misma curva.
    import shapely

    x0u, y0u, x1u, y1u = w_urb.bounds
    borde_urb = w_urb.boundary
    shapely.prepare(w_urb)
    shapely.prepare(borde_urb)

    def rejilla_poligono(W, x0, y0, x1, y1, lado=400):
        gx = np.linspace(x0, x1, lado)
        gy = np.linspace(y0, y1, lado)
        S = np.stack(np.meshgrid(gx, gy, indexing="ij"), -1).reshape(-1, 2)
        return S[shapely.contains_xy(W, S[:, 0], S[:, 1])]

    S_urb = rejilla_poligono(w_urb, x0u, y0u, x1u, y1u)
    d_sit = cKDTree(XU).query(S_urb, k=1)[0]
    b_sit = shapely.distance(shapely.points(S_urb), borde_urb)
    gb = m7["bogota"]
    a.igual(len(S_urb), gb["f_sitios"],
            "m7/bogota: sitios de F dentro de la ventana")
    a.igual(int(np.sum(b_sit > max(gb["r_f"]))), gb["f_sitios_efectivos"],
            "m7/bogota: sitios que sobreviven al mayor r", tol=50)
    f_urb = np.array([np.mean(d_sit[b_sit > r] <= r) for r in gb["r_f"]])
    a.igual(float(np.max(np.abs(f_urb - np.array(gb["f_obs"])))), 0.0,
            "m7/bogota: la F publicada, recalculada en Python", tol=0.01)
    a.igual(float(np.max(np.abs(
                1 - np.exp(-len(XU) / A_URB * np.pi * np.array(gb["r_f"]) ** 2)
                - np.array(gb["f_teo"])))), 0.0,
            "m7/bogota: la F teórica es 1 - exp(-lambda pi r^2)", tol=1e-5)

    # LA PROPIEDAD QUE HABRÍA PARADO EL DEFECTO SIN RECALCULAR NADA: la
    # fracción de la rejilla que cae dentro es la fracción de la caja que
    # ocupa la ventana. Para los canónicos, las dos valen 1.
    a.igual(gb["f_sitios"] / gb["f_rejilla"],
            A_URB / ((x1u - x0u) * (y1u - y0u)),
            "m7/bogota: sitios/rejilla = ventana/caja",
            tol=0.02)
    for nm in ("cells", "japanesepines", "redwood"):
        a.igual(m7[nm]["f_sitios"], m7[nm]["f_rejilla"],
                f"m7/{nm}: en un rectángulo, todos dentro")

    # -----------------------------------------------------------------
    # LA J DE VAN LIESHOUT Y BADDELEY, rehecha desde cero: la G de muestra
    # reducida con el mismo umbral que la F (b > r, d <= r), el cociente, y
    # el tramo F <= 0,9 que el `alim` de `Jest` recomienda leer.
    # -----------------------------------------------------------------
    a.titulo("7c · la J, rehecha")

    def g_borde(nn, b, rg):
        return np.array([np.mean(nn[b > r] <= r) if np.any(b > r) else np.nan
                         for r in rg])

    for nm in ("cells", "japanesepines", "redwood", "bogota"):
        g = m7[nm]
        rg = np.array(g["r_f"])
        F = np.array(g["f_obs"])
        if nm == "bogota":
            P = XU
            b_pts = shapely.distance(shapely.points(XU), borde_urb)
        else:
            P = reg[reg.patron == nm][["x", "y"]].to_numpy()
            x0, y0, x1, y1 = D["m3"][nm]["ventana"]
            b_pts = np.minimum.reduce([P[:, 0] - x0, x1 - P[:, 0],
                                       P[:, 1] - y0, y1 - P[:, 1]])
        nn = cKDTree(P).query(P, k=2)[0][:, 1]
        G = g_borde(nn, b_pts, rg)
        hasta = int(np.max(np.nonzero(F <= 0.9)[0])) + 1
        # LA LONGITUD PRIMERO, y si no cuadra no se compara nada más: el
        # arnés publicó J un nodo más allá del tramo y el auditor murió con
        # un error de numpy en vez de decir qué estaba mal.
        largo_ok = (len(g["j_obs"]) == hasta and len(g["r_j"]) == hasta)
        a.cierto(largo_ok, f"m7/{nm}: J solo donde F <= 0,9",
                 f"{len(g['j_obs'])} nodos publicados, {hasta} en el tramo")
        if not largo_ok:
            continue
        a.igual(float(np.max(np.abs(np.array(g["r_j"]) - rg[:hasta]))), 0.0,
                f"m7/{nm}: J en la rejilla de F", tol=1e-9)
        J = (1 - G[:hasta]) / (1 - F[:hasta])
        # Relativa: J llega a 9 en las células, y un 1 % ahí es 0,09.
        rel = np.abs(J - np.array(g["j_obs"])) / np.maximum(1.0, np.abs(J))
        a.igual(float(np.max(rel)), 0.0,
                f"m7/{nm}: la J, recalculada", tol=0.02)
        k = slice(1, hasta)
        a.cerca(float(np.min(J[k])) + 1, g["j_min"] + 1, f"m7/{nm}: el mínimo de J", 0.02)
        a.cerca(float(np.max(J[k])), g["j_max"], f"m7/{nm}: el máximo de J", 0.02)
        a.igual(int(np.sum(J[k] < 1)), g["j_bajo_1"],
                f"m7/{nm}: los nodos con J < 1", tol=1)
        a.igual(hasta - 1, g["j_nodos"], f"m7/{nm}: los nodos con r > 0")
        a.cerca(float(np.sqrt(np.log(2) / (len(P) / (A_URB if nm == "bogota" else
                (x1 - x0) * (y1 - y0)) * np.pi))), g["csr_mediana"],
                f"m7/{nm}: la mediana bajo CSR", 1e-5)
        i5 = int(np.nonzero(F >= 0.5)[0][0])
        fm = rg[i5 - 1] + (0.5 - F[i5 - 1]) * (rg[i5] - rg[i5 - 1]) / (F[i5] - F[i5 - 1])
        a.cerca(float(fm), g["f_mediana"], f"m7/{nm}: la r a la que F llega a 1/2", 1e-4)

    a.igual(m7["j_umbral_f"], 0.9, "m7: el umbral de J es el alim de Jest")

    # EL ÁTOMO LLEGA A J: su G no tiene convenio en r = 0.
    a.cerca(m7["bogota"]["j_en_cero"], 1 - float(np.mean(nn_u == 0)),
            "m7/bogota: J(0) = 1 − fracción de coincidentes", 1e-6)

    for nm in ("cells", "japanesepines", "redwood", "bogota"):
        g = m7[nm]
        a.cierto(all(g["f_obs"][i] <= g["f_obs"][i + 1] + 1e-9
                     for i in range(len(g["f_obs"]) - 1)),
                 f"m7/{nm}: F no decrece, es una distribución")
        a.cierto(0.0 <= min(g["f_obs"]) and max(g["f_obs"]) <= 1.0 + 1e-9,
                 f"m7/{nm}: F se queda entre 0 y 1")
        a.cierto(g["f_sitios"] > 10000,
                 f"m7/{nm}: F sobre sitios suficientes",
                 g["f_sitios"])
        a.cierto(g["f_sitios_efectivos"] > 0,
                 f"m7/{nm}: quedan sitios en el mayor r",
                 g["f_sitios_efectivos"])
    for nm in ("cells", "japanesepines", "redwood", "bogota"):
        g = m7[nm]
        a.igual(len(g["r_g"]), len(g["g_obs"]), f"m7/{nm}: la curva G tiene una r por valor")
        a.igual(len(g["r_f"]), len(g["f_obs"]), f"m7/{nm}: y la F también")
        a.cierto(all(g["g_obs"][i] <= g["g_obs"][i + 1] + 1e-9
                     for i in range(len(g["g_obs"]) - 1)),
                 f"m7/{nm}: G no decrece, es una distribución")
        a.cierto(g["g_obs"][-1] <= 1.0 + 1e-9, f"m7/{nm}: G no pasa de 1")
        a.cierto(0 <= g["g_mediana"], f"m7/{nm}: la mediana al vecino es positiva")

    # -----------------------------------------------------------------
    a.titulo("8 · K de Ripley, reimplementada")
    # -----------------------------------------------------------------
    a.cierto(D["meta"]["correccion_envolventes"] == "translate",
             "la corrección declarada es la de traslación",   # decisión 1
             D["meta"]["correccion_envolventes"])
    for nm in CON_CURVA:
        d = reg[reg.patron == nm]
        pub = D["m8"][nm]
        v = D["m3"][nm]["ventana"]
        r = np.array(pub["r"])
        K, empates = k_traslacion_rect(d.x.values, d.y.values, v, r)
        # El último nodo, aparte: si hay parejas a esa distancia exacta,
        # spatstat NO las cuenta y este control sí, así que se salta
        # DICIÉNDOLO en vez de ensanchar la tolerancia hasta que pase.
        n_comp = len(r) - 1 if empates[-1] > 0 else len(r)
        if empates[-1] > 0:
            a.salta(f"m8/{nm}: el último nodo de K (r = {r[-1]:g})",
                    f"hay {empates[-1]} parejas a esa distancia EXACTA y el convenio de "
                    f"empate del último nodo difiere; los otros {n_comp} nodos sí se comparan")
        err = float(np.max(np.abs(K[:n_comp] - np.array(pub["k_obs"][:n_comp])) /
                           np.maximum(np.abs(pub["k_obs"][:n_comp]), 1e-12)))
        a.cierto(err < TOL_CURVA,
                 f"m8/{nm}: K de traslación, reimplementada",
                 f"error relativo máximo {err:.2e} en {n_comp} nodos")
        # K teórica ES pi r², exacto.
        a.cierto(float(np.max(np.abs(np.array(pub["k_teo"]) - math.pi * r ** 2))) < 1e-5,
                 f"m8/{nm}: la K teórica publicada es pi r²")
        # L = raíz(K/pi), y L - r, exactos sobre lo publicado.
        L = np.sqrt(np.array(pub["k_obs"]) / math.pi)
        a.cierto(float(np.max(np.abs(L - np.array(pub["l_obs"])))) < 1e-4,
                 f"m8/{nm}: L es la raíz de K/pi")
        a.cierto(float(np.max(np.abs(L - r - np.array(pub["l_menos_r"])))) < 1e-4,
                 f"m8/{nm}: L - r corresponde a L y a r")
        i = int(np.argmax(np.abs(np.array(pub["l_menos_r"]))))
        a.cerca(abs(pub["l_menos_r"][i]), pub["max_desvio"],
                f"m8/{nm}: el máximo desvío es el de su curva", 1e-6)
        a.cerca(r[i], pub["r_max_desvio"], f"m8/{nm}: y la r en que ocurre", 1e-6)

    # -----------------------------------------------------------------
    a.titulo("8b · Las piezas de K, y sus ventajas y desventajas")
    # -----------------------------------------------------------------
    # Lo que entró el 2026-09-23: la fórmula pieza a pieza sobre las sedes
    # a 1 km, el peso de traslación según la distancia, el alcance de r y
    # el abanico de las simulaciones. Todo se rehace aquí desde el dato o
    # desde lo publicado, salvo los pesos de spatstat, que se MUESTREAN
    # contra el solape exacto de shapely (ver abajo por qué).
    m8 = D["m8"]
    for nm in CON_CURVA + ("bogota",):
        pub = m8[nm]
        if nm == "bogota":
            x0, y0, x1, y1 = w_urb.bounds
            P = XU
        else:
            x0, y0, x1, y1 = D["m3"][nm]["ventana"]
            d = reg[reg.patron == nm]
            P = np.c_[d.x.values, d.y.values]
        corto = min(x1 - x0, y1 - y0)
        # `cerca` es RELATIVA: las dos van a seis cifras significativas.
        a.cerca(corto, pub["lado_corto"], f"m8/{nm}: el lado corto del marco", 1e-5)
        a.cerca(corto / 4, pub["r"][-1], f"m8/{nm}: la r máxima es su cuarta parte", 1e-5)
        nn_max = float(np.max(cKDTree(P).query(P, k=2)[0][:, 1]))
        a.cerca(nn_max, pub["vecino_max"], f"m8/{nm}: la mayor distancia al vecino", 1e-5)
        a.cierto(pub["vecino_max"] < pub["r"][-1],
                 f"m8/{nm}: K sigue midiendo donde G ya vale 1",
                 f"{pub['vecino_max']:g} < {pub['r'][-1]:g}")
    for nm in ("japanesepines", "redwood"):
        a.igual(float(np.max(np.abs(np.array(m8[nm]["k_teo"]) - np.array(m8["cells"]["k_teo"])))),
                0.0, f"m8/{nm}: comparte la K teórica de las células", tol=1e-12)

    pz = m8["piezas"]
    n_u = len(XU)
    a.igual(pz["n"], n_u, "m8/piezas: n son las sedes de la ventana")
    a.igual(pz["parejas"], n_u * (n_u - 1), "m8/piezas: parejas ordenadas n(n − 1)")
    a.cerca(A_URB / 1e6, pz["area_km2"], "m8/piezas: el área de la ventana", 1e-5)
    a.cerca((n_u - 1) / A_URB * 1e6, pz["lambda_otros_km2"],
            "m8/piezas: la intensidad de los otros n − 1", 1e-5)
    # count_neighbors cuenta las parejas ordenadas CON la de cada punto
    # consigo mismo, y a distancia <= r, que es el convenio de closepairs.
    arbol_u = cKDTree(XU)
    parejas_1k = int(arbol_u.count_neighbors(arbol_u, pz["r"])) - n_u
    a.igual(parejas_1k, pz["parejas_r"], "m8/piezas: parejas ordenadas a 1 km o menos")
    # Las identidades de la fórmula. Todas con tolerancia RELATIVA de
    # 1e-5, que es lo que dejan seis cifras significativas por factor.
    a.cerca(parejas_1k / n_u, pz["vecinas_crudas"], "m8/piezas: vecinas sin corregir", 1e-5)
    a.cerca(pz["suma_pesos"] / n_u, pz["vecinas"], "m8/piezas: vecinas = suma de pesos / n", 1e-5)
    a.cerca(pz["suma_pesos"] / parejas_1k, pz["peso_medio"],
            "m8/piezas: peso medio = suma / parejas", 1e-5)
    a.cerca(pz["area_km2"] * pz["suma_pesos"] / pz["parejas"], pz["k_km2"],
            "m8/piezas: K = |W| · suma / (n(n − 1))", 1e-5)
    a.cerca(math.pi * (pz["r"] / 1000) ** 2, pz["pir2_km2"], "m8/piezas: π r² en km²", 1e-5)
    a.cerca(pz["k_km2"] / pz["pir2_km2"], pz["cociente"], "m8/piezas: K / π r²", 1e-5)
    a.cerca(pz["lambda_otros_km2"] * pz["pir2_km2"], pz["vecinas_csr"],
            "m8/piezas: las vecinas bajo CSR", 1e-5)
    a.cerca(pz["vecinas"] / pz["vecinas_csr"], pz["cociente"],
            "m8/piezas: el cociente de vecinas es el de K", 1e-5)
    a.cierto(1 <= pz["peso_medio"] <= pz["peso_max"], "m8/piezas: los pesos no bajan de 1",
             f"medio {pz['peso_medio']:g} · máximo {pz['peso_max']:g}")
    # K a 1 km contra la curva publicada: sus dos nodos vecinos la encierran.
    rb, kb = np.array(m8["bogota"]["r"]), np.array(m8["bogota"]["k_obs"])
    j = int(np.searchsorted(rb, pz["r"]))
    a.cierto(kb[j - 1] <= pz["k_km2"] * 1e6 <= kb[j],
             "m8/piezas: K a 1 km cae entre sus dos nodos publicados",
             f"{kb[j - 1]:.0f} ≤ {pz['k_km2'] * 1e6:.0f} ≤ {kb[j]:.0f}")

    # LOS PESOS, MUESTREADOS. Con una ventana poligonal spatstat no mide el
    # solape del polígono con su copia desplazada: lo lee en una imagen de
    # la covarianza de la ventana (`setcov`). Medido el 2026-09-23 sobre 300
    # parejas por banda, cada peso se aparta del exacto hasta un 2,3 % a
    # 1 km y un 5,9 % a doce kilómetros, y la media un 0,04 % y un 0,7 %.
    # Rehacer las 50 368 parejas con shapely son cuatro minutos; una
    # muestra con semilla, unos segundos. La tolerancia es cinco errores
    # típicos de la muestra más ese sesgo, y está escrita por banda.
    from shapely import affinity
    pares_u = arbol_u.query_pairs(2 * m8["bogota"]["r"][-1] * 1.0001, output_type="ndarray")
    dist_u = np.hypot(*(XU[pares_u[:, 1]] - XU[pares_u[:, 0]]).T)
    rng_w = np.random.default_rng(20260923)
    pb = m8["pesos_borde"]
    # Los bordes de cada banda se rehacen desde la r máxima, como en R: los
    # publicados van a seis cifras, y con ellos la banda del doble pierde
    # diez parejas por el camino.
    r_mx = m8["bogota"]["r"][-1]
    for clave, f0, f1 in (("hasta_rmax", 0.9, 1.0), ("al_doble", 1.8, 2.0)):
        a.cerca(f0 * r_mx, pb[clave]["desde"], f"m8/pesos: la banda {clave} empieza en {f0} r", 1e-5)
        a.cerca(f1 * r_mx, pb[clave]["hasta"], f"m8/pesos: y acaba en {f1} r", 1e-5)
    for etq, desde, hasta, pub_medio, pub_par, k_mue, tol in (
            ("a 1 km o menos", 0.0, pz["r"], pz["peso_medio"], None, 300, 0.012),
            ("cerca de la r máxima", 0.9 * r_mx, r_mx,
             pb["hasta_rmax"]["peso_medio"], pb["hasta_rmax"]["parejas"], 300, 0.06),
            ("al doble de la r máxima", 1.8 * r_mx, 2 * r_mx,
             pb["al_doble"]["peso_medio"], pb["al_doble"]["parejas"], 800, 0.33)):
        # La banda de 1 km incluye las parejas a distancia CERO —las sedes
        # coincidentes, que pesan exactamente 1—, como las incluye closepairs.
        en = np.flatnonzero(((dist_u > desde) | (desde == 0)) & (dist_u <= hasta))
        if pub_par is not None:
            a.igual(2 * len(en), pub_par, f"m8/pesos: parejas {etq}", tol=0)
        mue = rng_w.choice(en, size=k_mue, replace=False)
        v = XU[pares_u[mue, 1]] - XU[pares_u[mue, 0]]
        w_ex = np.array([A_URB / shapely.intersection(w_urb, affinity.translate(w_urb, dx, dy)).area
                         for dx, dy in v])
        a.igual(float(w_ex.mean()), pub_medio, f"m8/pesos: peso medio {etq}", tol=tol)
    a.cierto(pz["peso_medio"] < pb["hasta_rmax"]["peso_medio"] < pb["al_doble"]["peso_medio"],
             "m8/pesos: el peso medio crece con la distancia")
    a.cierto(pb["hasta_rmax"]["hasta"] == m8["bogota"]["r"][-1],
             "m8/pesos: la banda alta acaba en la r máxima")

    # EL ABANICO, sobre lo publicado del módulo 11: la más baja y la más
    # alta de las simulaciones, y L como la raíz de cada extremo entre π.
    for nm, ab in m8["abanico"].items():
        e = D["m11"][nm]
        lo, hi = np.array(e["lo"]), np.array(e["hi"])
        a.cerca(e["r"][10], ab["r_a"], f"m8/abanico {nm}: se mide a una décima de r", 1e-6)
        a.cerca(e["r"][-1], ab["r_b"], f"m8/abanico {nm}: y en la r máxima", 1e-6)
        ak = hi - lo
        al = np.sqrt(hi / math.pi) - np.sqrt(lo / math.pi)
        a.cerca(ak[10], ab["ancho_k_a"], f"m8/abanico {nm}: ancho de K a r/10", 1e-5)
        a.cerca(ak[-1], ab["ancho_k_b"], f"m8/abanico {nm}: ancho de K al final", 1e-5)
        a.cerca(ak[-1] / ak[10], ab["veces_k"], f"m8/abanico {nm}: cuánto crece el de K", 1e-5)
        a.cerca(al[10], ab["ancho_l_a"], f"m8/abanico {nm}: ancho de L a r/10", 1e-5)
        a.cerca(al[-1], ab["ancho_l_b"], f"m8/abanico {nm}: ancho de L al final", 1e-5)
        a.cerca(al[-1] / al[10], ab["veces_l"], f"m8/abanico {nm}: cuánto crece el de L", 1e-5)
    a.cierto(all(m8["abanico"][nm]["veces_l"] < 2 for nm in ("redwood", "japanesepines"))
             and m8["abanico"]["bogota"]["veces_l"] > 2,
             "m8/abanico: L casi quieta en los de libro, no en Bogotá")

    # -----------------------------------------------------------------
    a.titulo("9 · La correlación de pares g(r)")
    # -----------------------------------------------------------------
    a.salta("la estimación de g(r)",
            "`pcf` es un suavizado por núcleo con ancho de banda y convenios internos "
            "de spatstat; no hay segunda implementación. Se auditan sus propiedades")
    for nm in ("cells", "japanesepines", "redwood", "bogota"):
        g = D["m9"][nm]
        a.igual(len(g["r"]), len(g["g_obs"]), f"m9/{nm}: la curva tiene una r por valor")
        a.cierto(all(abs(v - 1.0) < 1e-12 for v in g["g_teo"]),
                 f"m9/{nm}: g teórica vale 1 en todo r (CSR)")
        a.cerca(max(g["g_obs"][1:]), g["g_max"],
                f"m9/{nm}: la g máxima publicada es la de su curva", 1e-6)
        a.cierto(g["correccion"] == "translate", f"m9/{nm}: declara la corrección usada")
        # LAS DOS DISTANCIAS DEL MÓDULO, que no son la misma y que el
        # simulador llegó a publicar con la etiqueta cambiada: el último r
        # en que g se aparta de 1, y el primero DESPUÉS del máximo en que
        # regresa. La segunda es nula cuando no regresa dentro del barrido.
        rr = np.array(g["r"]); gg = np.array(g["g_obs"])
        lejos = np.flatnonzero(np.abs(gg - 1) > 0.05)
        a.cerca(float(rr[lejos.max()]), g["r_ultimo_cruce"],
                f"m9/{nm}: el último r que se aparta de 1", 1e-6)
        i_max = int(np.argmax(gg))
        vuelve = np.flatnonzero(gg[i_max:] <= 1)
        esperado = float(rr[i_max + vuelve[0]]) if vuelve.size else None
        a.cierto(g["r_vuelve_a_1"] == esperado if esperado is None
                 else abs(g["r_vuelve_a_1"] - esperado) < 1e-6,
                 f"m9/{nm}: el r en que g regresa a 1",
                 f"{g['r_vuelve_a_1']} / {esperado}")
    a.cierto(D["m9"]["redwood"]["g_max"] > D["m9"]["japanesepines"]["g_max"],
             "m9: el agregado tiene la g más alta")

    # -----------------------------------------------------------------
    a.titulo("10 · Efectos de borde")
    # -----------------------------------------------------------------
    m10 = D["m10"]
    r10_ = np.array(m10["r"])
    corr = {c["correccion"]: c for c in m10["correcciones"]}
    a.cierto(set(corr) == {"none", "border", "translate", "isotropic"},
             "m10: están las cuatro correcciones", str(sorted(corr)))
    # LA K SIN CORREGIR SE RECALCULA ENTERA sobre las 2 107 sedes: es el
    # conteo crudo de parejas, y ahí no hay convenio de borde que valga.
    K_un = k_sin_correccion(XU[:, 0], XU[:, 1], A_URB, r10_)
    err = float(np.nanmax(np.abs(K_un[1:] - np.array(corr["none"]["k"][1:])) /
                          np.maximum(np.abs(corr["none"]["k"][1:]), 1e-12)))
    a.cierto(err < TOL_CURVA,
             "m10: la K SIN corregir, recontada con un árbol k-d",
             f"error relativo máximo {err:.2e} sobre 2,2 millones de parejas")
    # La dirección del sesgo: sin corregir SIEMPRE por debajo. Es la
    # afirmación del módulo y se comprueba nodo a nodo, no de media.
    kn = np.array(corr["none"]["k"]); kt = np.array(corr["translate"]["k"])
    # EN r > 0, y el «> 0» lo puso esta comprobación al fallar. En r = 0
    # la K sin corregir NO vale cero: vale lo que aportan las parejas a
    # distancia exactamente cero, que son las 79 sedes coincidentes del
    # módulo 7. El átomo de los duplicados se cuela también en K, y ahí
    # la desigualdad se invierte por un motivo que es material del
    # capítulo, no un defecto.
    a.cierto(bool(np.all(kn[1:] <= kt[1:] + 1e-9)),
             "m10: para r > 0, K sin corregir < corregida",   # en TODOS los nodos
             f"nodos incumplidos: {int(np.sum(kn[1:] > kt[1:] + 1e-9))}")
    a.igual(kn[0], m10["k_cero_sin_corregir"],
            "m10: la K sin corregir en r = 0 es la publicada")
    a.igual(kt[0], m10["k_cero_traslacion"], "m10: y la corregida vale cero ahí")
    a.cierto(m10["k_cero_sin_corregir"] > 0,
             "m10: el átomo de los duplicados asoma en K",   # igual que en G
             f"K(0) sin corregir = {m10['k_cero_sin_corregir']:g}")
    # Y la identidad que lo cierra: ese K(0) son exactamente las parejas
    # coincidentes, con la normalización del estimador.
    n_u = len(XU)
    pares_cero = int(np.sum(cKDTree(XU).count_neighbors(cKDTree(XU), 0.0)) - n_u)
    a.cerca(pares_cero * A_URB / (n_u * (n_u - 1)), m10["k_cero_sin_corregir"],
            "m10: y son las parejas a distancia cero", TOL_CURVA)
    i = int(np.argmax((kt - kn) / np.maximum(kt, 1e-9)))
    a.cerca(100 * (kt[i] - kn[i]) / kt[i], m10["sesgo_max_pct"],
            "m10: el sesgo máximo es el de las curvas", 1e-4)
    a.cerca(r10_[i], m10["r_sesgo_max"], "m10: y la r en que ocurre", 1e-4)
    a.igual(m10["ventana"]["piezas"], D["m1"]["urbana"]["piezas"],
            "m10: la ventana que describe es la misma del módulo 1")
    a.igual(m10["ventana"]["componentes_frontera"],
            D["m1"]["urbana"]["componentes_frontera"],
            "m10: y con las mismas componentes de frontera")
    a.igual(m10["ventana"]["vertices"], D["m1"]["urbana"]["vertices"],
            "m10: y con los mismos vértices")
    # LOS TIEMPOS: no reproducibles, declarados dos veces.
    a.salta("los segundos que tarda cada corrección",
            "dependen de la máquina; no son reproducibles por naturaleza. Se audita "
            "la RELACIÓN entre ellos, que es lo que el capítulo afirma")
    coste = m10["coste"]
    t_iso = corr["isotropic"]["segundos"]; t_tr = corr["translate"]["segundos"]
    a.cierto(t_iso > t_tr, "m10: la isotrópica es más cara que la de traslación",
             f"{t_iso:.1f} s contra {t_tr:.2f} s")
    a.cerca(t_iso / t_tr, coste["veces_isotropica_sobre_traslacion"],
            "m10: cuántas veces más cara, con los tiempos", 1e-4)
    a.cerca(t_iso * D["meta"]["nsim_envolventes"] / 3600,
            coste["horas_envolvente_isotropica"],
            "m10: las horas que costaría una envolvente isotrópica", 1e-4)
    a.cerca(t_tr * D["meta"]["nsim_envolventes"] / 60,
            coste["minutos_envolvente_traslacion"],
            "m10: los minutos que cuesta con traslación", 1e-4)
    a.cierto(coste["veces_isotropica_sobre_traslacion"] > 50,
             "m10: el coste difiere en dos órdenes",   # la decisión 1
             f"x{coste['veces_isotropica_sobre_traslacion']:.0f}")

    # -----------------------------------------------------------------
    a.titulo("11 · Envolventes: propiedades, no valores")
    # -----------------------------------------------------------------
    a.salta("los valores de las envolventes",
            "salen del generador de números aleatorios de R y no hay forma de "
            "reproducirlos desde Python. Se auditan sus propiedades")
    m11 = D["m11"]
    a.cerca(1 / (m11["nsim"] + 1), m11["p_minimo"],
            "m11: el p mínimo alcanzable es 1/(nsim+1)", 1e-9)
    a.igual(m11["nsim"], D["meta"]["nsim_envolventes"],
            "m11: el nsim del módulo es el de la meta")
    for nm in ("bogota", "redwood", "japanesepines"):
        e = m11[nm]
        lo, hi, obs = np.array(e["lo"]), np.array(e["hi"]), np.array(e["obs"])
        lo95, hi95 = np.array(e["lo95"]), np.array(e["hi95"])
        a.igual(len(lo), len(hi), f"m11/{nm}: tantos suelos como techos")
        a.cierto(bool(np.all(lo <= hi + 1e-12)),
                 f"m11/{nm}: el suelo nunca supera al techo")
        # LA BANDA QUE SE DIBUJA es la del 95 % (auditoría R2, V01), y va
        # dentro del mínimo y el máximo de las mismas simulaciones.
        a.igual(len(lo95), len(obs), f"m11/{nm}: la banda del 95 % tiene un nodo por r")
        tol = 1e-5 * np.maximum(np.abs(hi), 1e-12)
        a.cierto(bool(np.all((lo95 <= hi95 + tol) & (lo <= lo95 + tol) & (hi95 <= hi + tol))),
                 f"m11/{nm}: la del 95 % va dentro del mínimo y el máximo")
        fuera = (obs < lo95 - 1e-9) | (obs > hi95 + 1e-9)
        a.igual(int(bool(np.any(fuera))), e["sale"],
                f"m11/{nm}: «se sale» cuadra con curva y banda del 95 %")
        a.igual(int(np.sum(fuera)), e["sale_nodos"], f"m11/{nm}: en cuántos nodos se sale", 0)
        a.cierto(e["sale_r_desde"] <= e["sale_r_hasta"],
                 f"m11/{nm}: el tramo en que se sale está bien orientado")
        a.cierto(e["correccion"] == "translate", f"m11/{nm}: declara su corrección")
        a.igual(e["nsim"], m11["nsim"], f"m11/{nm}: declara su nsim")
    # LA CIFRA DEL MÓDULO: la tasa de salida bajo CSR no se parece al 5 %.
    for clave in ("tasa_salida_bogota", "tasa_salida_redwood"):
        ts = m11[clave]
        a.cerca(100 * ts["fuera"] / ts["nsim"], ts["pct"],
                f"m11: {clave} es el % de sus conteos", 1e-6)
        a.cierto(ts["fuera"] <= ts["nsim"], f"m11: {clave} no cuenta más salidas que nsim")
    a.cierto(m11["tasa_salida_bogota"]["pct"] > 20,
             "m11: bajo CSR la banda puntual se cruza mucho más",
             f"{m11['tasa_salida_bogota']['pct']:.1f} %")
    # La escala de nsim, y las dos afirmaciones opuestas del módulo.
    esc = m11["escala_nsim"]
    for z in esc:
        a.cerca(2 / (z["nsim"] + 1), z["nivel_defecto"],
                f"m11/nsim={z['nsim']}: el nivel por defecto es 2/(nsim+1)", 1e-9)
        a.cerca((z["nsim"] + 1) * 0.05 / 2, z["nrank_para_5pct"],
                f"m11/nsim={z['nsim']}: el nrank que daría el 5 %", 1e-9)
        a.cerca(2 * z["nrank_usado"] / (z["nsim"] + 1), z["nivel_real"],
                f"m11/nsim={z['nsim']}: el nivel que de verdad se consigue", 1e-9)
        a.cerca(1 / (z["nsim"] + 1), z["p_minimo"],
                f"m11/nsim={z['nsim']}: su p mínimo", 1e-9)
        a.igual(int(abs(z["nivel_real"] - 0.05) < 0.005), z["alcanza_5pct"],
                f"m11/nsim={z['nsim']}: la bandera de alcanzable cuadra")
    anchos_def = [z["ancho_defecto"] for z in esc]
    a.cierto(all(anchos_def[i] < anchos_def[i + 1] for i in range(len(anchos_def) - 1)),
             "m11: a nrank = 1 la banda SE ENSANCHA con nsim",   # lo contrario de lo que se supone
             str([round(v, 5) for v in anchos_def]))
    alc = [z for z in esc if z["alcanza_5pct"] == 1]
    a.cierto(len(alc) >= 2, "m11: al menos dos nsim del barrido alcanzan el 5 %")
    # A NIVEL FIJO, con UNA semilla la banda se estrechaba; con varias no
    # siempre (R1b). Lo que el módulo afirma es lo de las varias semillas.
    sem = m11["semillas"]
    a.cierto(sem["veces_defecto_min"] > 1 and sem["veces_defecto_max"] >= sem["veces_defecto_min"],
             "m11: la banda por defecto se ensancha en todas las semillas",
             f"de x{sem['veces_defecto_min']} a x{sem['veces_defecto_max']}")
    a.cierto(0 < sem["estrecha"] < sem["n"],
             "m11: a nivel fijo, unas semillas estrechan la banda y otras no",
             f"{sem['estrecha']} de {sem['n']}")
    a.cierto(sem["fijo999_max"] - sem["fijo999_min"] <
             (sem["fijo39_max"] - sem["fijo39_min"]) / 3,
             "m11: a nivel fijo, con más simulaciones la banda tiembla mucho menos")
    a.cierto(esc[0]["alcanza_5pct"] == 0,
             "m11: con 19 simulaciones no hay banda al 5 %",   # nrank tendría que ser 0,5
             f"nrank necesario {esc[0]['nrank_para_5pct']}")
    tg = m11["test_global"]
    a.cierto(tg["referencia"] == "theoretical", "m11: el DCLF compara con la K teórica")
    for k, v in tg.items():
        if k == "referencia":
            continue
        a.cierto(0 < v <= 1, f"m11: el p-valor de {k} está en (0, 1]", str(v))
        a.cierto(v >= m11["p_minimo"] - 1e-12,
                 f"m11: {k} no baja del p mínimo de nsim", str(v))

    # -----------------------------------------------------------------
    a.titulo("11b · R1b: lo que la prosa afirma, recalculado aquí")
    # -----------------------------------------------------------------
    n_u = len(XU)
    X_out = XY[~dentro_urb]
    a.igual(D["m1"]["plot_rechazados"], len(X_out),
            "m1: plot() avisa de las mismas sedes que caen fuera", 0)
    _u, _c = np.unique(XU, axis=0, return_counts=True)
    a.igual(D["m7"]["duplicados"]["sitios"], int(np.sum(_c > 1)),
            "m7: sitios con dos o más sedes", 0)
    cd = D["m7"]["control_distmap"]
    a.cerca(math.sqrt(0.5), cd["exacto"], "m7: del centro del cuadrado a su esquina", 1e-6)
    a.cierto(cd["exacto"] - cd["visto"] > 0.05, "m7: distmap() se quedaba corta")

    # El cuadro «lo añadido / lo real». La suma de pesos sale de la K de
    # traslación publicada, que el generador calculó por otro camino.
    fr = m10["frontera"]
    a.igual(fr["sedes_fuera"], len(X_out), "m10/frontera: sedes fuera del perímetro", 0)
    arbol_u, arbol_f = cKDTree(XU), cKDTree(X_out)
    for clave in ("a_1km", "a_rmax"):
        z = fr[clave]
        rr = z["r"]
        obs = int(arbol_u.count_neighbors(arbol_u, rr)) - n_u
        rea = int(arbol_u.count_neighbors(arbol_f, rr))
        a.igual(obs, z["observadas"], f"m10/{clave}: parejas ordenadas observadas", 10 if clave == "a_rmax" else 0)
        a.igual(rea, z["reales"], f"m10/{clave}: parejas reales con sedes de fuera", 2 if clave == "a_rmax" else 0)
        a.igual(round(z["ponderadas"] - z["observadas"]), z["anadidas"],
                f"m10/{clave}: lo añadido es ponderadas menos observadas", 0)
        a.cerca(z["anadidas"] / n_u, z["anadidas_por_sede"], f"m10/{clave}: añadidas por sede", 1e-4)
        a.cerca(z["reales"] / n_u, z["reales_por_sede"], f"m10/{clave}: reales por sede", 1e-5)
    k_fin = corr["translate"]["k"][-1]
    a.cerca(k_fin * n_u * (n_u - 1) / A_URB, fr["a_rmax"]["ponderadas"],
            "m10: la suma de pesos al r máximo sale de la K publicada", 1e-4)
    a.cerca(D["m8"]["piezas"]["suma_pesos"], fr["a_1km"]["ponderadas"],
            "m10: y la de 1 km es la de las piezas del módulo 8", 1e-6)
    _lim = w_dc.boundary.buffer(fr["tolerancia_m"])
    a.cerca(100 * w_urb.boundary.intersection(_lim).length / w_urb.boundary.length,
            fr["pct_perimetro_en_limite"],
            "m10: cuánto del perímetro urbano corre junto al límite del D.C.", 1e-2)

    sc = m10["sin_corregir_csr"]
    teo = 1 - math.exp(-sc["lambda"] * math.pi * sc["r"] ** 2)
    a.cerca(teo, sc["teorica"], "m10: la G y la F teóricas de CSR", 1e-5)
    rng = np.random.default_rng(20261227)
    _g = (np.arange(100) + 0.5) / 100
    rejilla = np.array(np.meshgrid(_g, _g)).reshape(2, -1).T
    gs, fs, js = [], [], []
    for _ in range(sc["nsim"]):
        P = rng.random((rng.poisson(sc["lambda"]), 2))
        t = cKDTree(P)
        g_ = np.mean(t.query(P, k=2)[0][:, 1] <= sc["r"])
        f_ = np.mean(t.query(rejilla, k=1)[0] <= sc["r"])
        gs.append(g_); fs.append(f_); js.append((1 - g_) / (1 - f_))
    for nombre, val, pub in (("G", np.mean(gs), sc["g"]), ("F", np.mean(fs), sc["f"]),
                             ("J", np.mean(js), sc["j"])):
        a.cierto(abs(val - pub) < 0.012, f"m10: la {nombre} sin corregir, simulada aquí",
                 f"{val:.4f} contra {pub}")
    a.cierto(np.mean(gs) < teo and np.mean(fs) < teo and abs(np.mean(js) - 1) < 0.02,
             "m10: sin corregir, G y F quedan por debajo y J casi en 1")

    bf = m10["borde_formula"]
    xr, yr = np.array(D["m5"]["x1"]), np.array(D["m5"]["y1"])
    P = np.c_[xr, yr]
    x0, y0, x1, y1 = D["m3"]["redwood"]["ventana"]
    bd = np.minimum.reduce([P[:, 0] - x0, x1 - P[:, 0], P[:, 1] - y0, y1 - P[:, 1]])
    d = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(d, np.inf)
    centros = bd > bf["r"]
    a.igual(int(centros.sum()), bf["centros"], "m10: centros que usa la corrección de borde", 0)
    a.cerca((x1 - x0) * (y1 - y0) * np.sum(d[centros] <= bf["r"]) / (len(P) * centros.sum()), bf["k"],
            "m10: la K de borde sale de su fórmula", 1e-5)
    a.cerca((len(P) - 1) / centros.sum(), bf["peso_equivalente"], "m10: su peso equivalente", 1e-5)
    a.cierto(m10["k_cero_juntas"] == 0 and m10["k_cero_borde"] > 0,
             "m10: K en r = 0 depende de cómo se pida")

    th = D["m9"]["thomas"]
    for rr, gg in zip(th["r"], th["g"]):
        a.cerca(1 + math.exp(-rr ** 2 / (4 * th["sigma"] ** 2)) / (4 * math.pi * th["kappa"] * th["sigma"] ** 2),
                gg, f"m9: g teórica del Thomas en r = {rr:g}", 1e-8)
    a.cierto(all(g > 1 for g in th["g"]), "m9: la g del Thomas no baja de 1")
    sp = D["m9"]["redwood"]["sin_parejas"]
    a.cerca(float(d.min()), sp["r_hasta"], "m9: la pareja más próxima de secuoyas", 1e-5)
    g_r = [g for r, g in zip(D["m9"]["redwood"]["r"], D["m9"]["redwood"]["g_obs"]) if 0 < r < sp["r_hasta"]]
    a.cerca(min(g_r), sp["g_min"], "m9: la g dibujada donde no hay parejas, mínimo", 1e-5)
    a.cerca(max(g_r), sp["g_max"], "m9: y máximo", 1e-5)
    tm = D["m9"]["bogota"]["tramo"]
    g_t = [g for r, g in zip(D["m9"]["bogota"]["r"], D["m9"]["bogota"]["g_obs"]) if r >= tm["desde"]]
    a.cierto(abs(float(np.mean(g_t)) - tm["media"]) < 0.01,
             "m9: la media de g en el tramo es la de la curva publicada", f"{np.mean(g_t):.4f}")
    a.cierto(tm["media"] > tm["sim_media_max"] and tm["sim_superan_media"] == 0,
             "m9: ninguna simulación llega a la media observada del tramo")
    a.cierto(tm["sim_ultimo_min"] <= D["m9"]["bogota"]["g_obs"][-1] <= tm["sim_ultimo_max"],
             "m9: el último nodo de g, solo, está dentro de lo simulado")

    # El χ² de las secuoyas simulando la nula, con otro generador: en
    # celdas iguales la nula condicionada es un reparto multinomial.
    rd = m6["redwood"]
    a.igual(sum(p < 0.05 for p in rd["p_mc"]), rd["rechazos_mc"], "m6: rechazos por Monte Carlo", 0)
    rng = np.random.default_rng(271226)
    for i, k in enumerate(m6["nxs"]):
        obs = conteos_rejilla(xr, yr, D["m3"]["redwood"]["ventana"], k, k).ravel()
        esp = obs.sum() / k ** 2
        chi = lambda c: ((c - esp) ** 2 / esp).sum(axis=-1)
        sim = chi(rng.multinomial(int(obs.sum()), np.full(k * k, 1 / k ** 2), size=20000))
        p2 = min(1.0, 2 * min(np.mean(sim >= chi(obs) - 1e-9), np.mean(sim <= chi(obs) + 1e-9)))
        a.cierto(abs(p2 - rd["p_mc"][i]) < 0.02 and (p2 < 0.05) == (rd["p_mc"][i] < 0.05),
                 f"m6: el p de Monte Carlo de {k}×{k}, simulado aquí", f"{p2:.4f} contra {rd['p_mc'][i]}")

    # -----------------------------------------------------------------
    a.titulo("12 · Los once ejercicios")
    # -----------------------------------------------------------------
    audita_ejercicios(a, S, w_urb, w_dc)
    # El módulo 10 publica la curva de borde solo donde tiene centros.
    _b5 = np.array([w_urb.boundary.distance(q) for q in gpd.points_from_xy(XU[:, 0], XU[:, 1])])
    _vac = [r for r, k in zip(m10["r"], corr["border"]["k"]) if k is None]
    a.cierto(bool(_vac) and min(_vac) >= float(_b5.max()) - 1e-3 and
             all(k is not None for r, k in zip(m10["r"], corr["border"]["k"]) if r < float(_b5.max()) - 1e-3),
             "m10: la curva de borde se publica solo donde tiene centros", str(_vac))
    a.igual(int(np.sum(_b5 > 5000)), bf["centros_bogota"], "m10: sedes a más de 5 km del borde", 0)
    a.cerca(float(_b5.max()), bf["r_sin_centros"], "m10: desde dónde la de borde no existe", 1e-5)

    # -----------------------------------------------------------------
    a.titulo("13 · Los mapas")
    # -----------------------------------------------------------------
    esperados = ("patron_urbano", "patron_dc", "cells", "japanesepines", "redwood",
                 "ceguera_original", "ceguera_rebarajado")
    for nombre in esperados:
        a.cierto(nombre in M, f"mapas: está `{nombre}`")
        if nombre in M:
            audita_geomapa(a, M[nombre], nombre, presupuesto_kb=150.0)
            a.cierto(M[nombre]["modo"] == "puntos",
                     f"mapas/{nombre}: es del modo `puntos`", "el del capítulo")
    a.igual(M["patron_urbano"]["n"], D["m1"]["urbana"]["n"],
            "mapas: el urbano pinta las sedes del módulo 1")
    a.igual(M["patron_dc"]["n"], D["m1"]["dc"]["n"],
            "mapas: y el del D.C., las suyas")
    a.igual(M["redwood"]["n"], D["m3"]["redwood"]["n"], "mapas: redwood, sus plántulas")
    a.igual(M["ceguera_original"]["n"], M["ceguera_rebarajado"]["n"],
            "mapas: los dos patrones del módulo 5, mismo n")
    a.cierto(len(M["patron_urbano"].get("lineas", [])) > 1,
             "mapas: el contorno urbano son varias polilíneas",
             f"{len(M['patron_urbano'].get('lineas', []))} partes")
    # El contorno DIBUJADO es más simple que el ANALIZADO, a propósito, y
    # el capítulo lo dice. Aquí se comprueba que de verdad lo sea.
    vert_dibujados = sum(len(l) // 2 for l in M["patron_urbano"].get("lineas", []))
    a.cierto(vert_dibujados < D["m1"]["urbana"]["vertices"],
             "mapas: el contorno dibujado va simplificado",
             f"{vert_dibujados} contra {D['m1']['urbana']['vertices']}")
    kb = p_mapas.stat().st_size / 1024
    a.cierto(kb <= 150, "mapas: el archivo cabe en su presupuesto",
             f"{kb:.1f} KB de 150")

    # -----------------------------------------------------------------
    a.titulo("13c · Lo que se ve en cada mapa")
    # -----------------------------------------------------------------
    # «Describir el mapa» (2026-11-02): la densidad de sedes en cada zona del
    # dibujo (tercios de la caja del mapa), medida sobre la parte de la
    # ventana que cae en ella, y en el D.C. cuántas caen en cada franja de
    # norte a sur. Se rehace con shapely sobre el GeoPackage, no sobre el
    # JSON: las frases del ensamblador dicen dónde se apiñan las sedes, y una
    # zona cambiada de sitio no movería ninguna cifra de la prosa.
    from shapely.geometry import box
    from describe_mapa import zona_por_tercios

    def _zona(x, y, caja):
        return zona_por_tercios((x - caja[0]) / (caja[2] - caja[0]),
                                1 - (y - caja[1]) / (caja[3] - caja[1]))

    for clave, w, xy, mapa in (("urbano", w_urb, XY[dentro_urb], M["patron_urbano"]),
                               ("dc", w_dc, XY[dentro_dc], M["patron_dc"])):
        caja, pub = mapa["caja"], D["visto"][clave]
        xs, ys = np.linspace(caja[0], caja[2], 4), np.linspace(caja[1], caja[3], 4)
        zonas_pts = [_zona(x, y, caja) for x, y in xy]
        filas, franjas = [], {}
        for i in range(3):
            for j in range(3):
                a_km2 = w.intersection(box(xs[i], ys[j], xs[i + 1], ys[j + 1])).area / 1e6
                if a_km2 <= 0:
                    continue
                z = _zona((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, caja)
                k = zonas_pts.count(z)
                filas.append((z, k, a_km2, k / a_km2))
                fr = ("sur", "centro", "norte")[j]
                franjas[fr] = (franjas.get(fr, (0, 0.0))[0] + k, franjas.get(fr, (0, 0.0))[1] + a_km2)
        filas.sort(key=lambda f: (-f[3], f[0]))
        ok = (len(filas) == len(pub["zona"])
              and [f[0] for f in filas] == pub["zona"] and [f[1] for f in filas] == pub["n"]
              and all(abs(f[2] - x) < 1e-4 and abs(f[3] - d) < 1e-6
                      for f, x, d in zip(filas, pub["area_km2"], pub["dens_km2"])))
        a.cierto(ok, f"visto/{clave}: sedes por km² en cada zona",
                 ", ".join(f"{z} {d:.2f}" for z, _, _, d in filas[:4]))
        if clave == "urbano":
            # Los claros: el círculo vacío más grande con el centro dentro de
            # la ventana, en la misma rejilla, y los dos siguientes que no se
            # solapan. Con scipy, no con spatstat.
            # Con alias: un `import` dentro de main() vuelve local el nombre en
            # TODA la función, y el cKDTree del módulo 5, más arriba, revienta.
            from scipy.spatial import cKDTree as _arbol
            import shapely as _shp
            paso = pub["claros_paso_m"]
            minx, miny, maxx, maxy = w.bounds
            gx, gy = np.meshgrid(np.arange(minx, maxx + paso / 2, paso), np.arange(miny, maxy + paso / 2, paso))
            nod = np.c_[gx.ravel(), gy.ravel()]
            nod = nod[_shp.contains_xy(w, nod[:, 0], nod[:, 1])]
            dn, _ = _arbol(xy).query(nod)
            el = []
            for i in np.argsort(-dn, kind="stable"):
                if all(np.hypot(*(nod[i] - nod[j])) > dn[i] + dn[j] for j in el):
                    el.append(i)
                if len(el) == 3:
                    break
            esp = [(dn[i] / 1000, _zona(nod[i][0], nod[i][1], caja)) for i in el]
            ok = (len(pub["claros_radio_km"]) == 3
                  and all(abs(r - rp) < paso / 1000 and z == zp
                          for (r, z), rp, zp in zip(esp, pub["claros_radio_km"], pub["claros_zona"])))
            a.cierto(ok, "visto/urbano: los tres claros más grandes",
                     ", ".join(f"{r:.2f} km {z}" for r, z in esp))
        if clave == "dc":
            esp = [(fr, franjas[fr][0], franjas[fr][1]) for fr in ("norte", "centro", "sur")]
            ok = (pub["franja"] == [e[0] for e in esp] and pub["franja_n"] == [e[1] for e in esp]
                  and all(abs(e[2] - x) < 1e-4 for e, x in zip(esp, pub["franja_area_km2"])))
            a.cierto(ok, "visto/dc: las sedes de cada franja de norte a sur",
                     ", ".join(f"{fr} {k}" for fr, k, _ in esp))

    # -----------------------------------------------------------------
    a.titulo("13b · La animación de K y g (módulos 8 y 9), recalculada")
    # -----------------------------------------------------------------
    # `genera_cap4_kanillo2d.R` cuenta las parejas a mano en R; aquí se cuentan otra vez con numpy
    # (`hypot`, otro camino que el `sqrt(dx^2 + dy^2)` de R y del motor), con la misma regla de los
    # empates: una pareja a distancia r está DENTRO del disco de radio r, con tolerancia EPS.
    KA, _ = carga("CAP4_KANILLO2D", "cap4_kanillo2d.json")
    KR, _ = carga("CAP4_KANILLO2D_RESUMEN", "cap4_kanillo2d_resumen.json")
    reg = pd.read_csv(SALIDAS / "cap4_regimenes.csv")
    eps, h = KA["meta"]["eps"], KA["meta"]["h_anillo"]
    rk = np.asarray(KA["meta"]["r"])
    a.igual(len(rk), 101, "anim: la rejilla de r tiene 101 nodos")
    a.igual(np.abs(rk - np.arange(101) * 0.0025).max(), 0.0, "anim: y son 0, 0.0025, …, 0.25", tol=1e-15)
    a.igual(h, 0.01, "anim: el medio ancho del anillo", tol=0)
    recalc = {}
    for nm in ("cells", "japanesepines", "redwood"):
        pz = KA["patrones"][nm]
        x, y = np.asarray(pz["x"]), np.asarray(pz["y"])
        rr = reg[reg.patron == nm]
        a.igual(np.abs(np.r_[x - rr.x.values, y - rr.y.values]).max(), 0.0,
                f"anim/{nm}: coordenadas del CSV", tol=0)
        a.igual(pz["n"], D["m3"][nm]["n"], f"anim/{nm}: n")
        a.igual(np.abs(np.asarray(pz["ventana"]) - np.asarray(D["m3"][nm]["ventana"])).max(), 0.0,
                f"anim/{nm}: ventana del módulo 3", tol=1e-12)
        v = pz["ventana"]
        aa, bb = v[2] - v[0], v[3] - v[1]
        dx, dy = x[:, None] - x[None, :], y[:, None] - y[None, :]
        dist = np.hypot(dx, dy)
        w = (aa * bb) / ((aa - np.abs(dx)) * (bb - np.abs(dy)))
        fuera = ~np.eye(len(x), dtype=bool)
        n = len(x)
        kt = np.array([(aa * bb) / (n * (n - 1)) * w[fuera & (dist <= r + eps)].sum() for r in rk])
        ks = np.array([(aa * bb) / (n * (n - 1)) * (fuera & (dist <= r + eps)).sum() for r in rk])
        a.igual(np.abs(kt - np.asarray(pz["k_traslacion"])).max(), 0.0, f"anim/{nm}: K con peso, recontada", tol=1e-12)
        a.igual(np.abs(ks - np.asarray(pz["k_sin"])).max(), 0.0, f"anim/{nm}: K sin peso, recontada", tol=1e-12)
        emp = np.array([int(np.sum(np.abs(dist[fuera] - r) < eps) // 2) for r in rk])
        a.igual(np.abs(emp - np.asarray(pz["empates"])).max(), 0, f"anim/{nm}: nodos con empates")
        limpio = emp == 0
        a.igual(np.abs((kt - np.asarray(pz["kest_traslacion"]))[limpio]).max(), 0.0,
                f"anim/{nm}: Kest fuera de los empates", tol=1e-12)
        a.cierto(np.all(ks <= kt + 1e-15), f"anim/{nm}: K sin corregir ≤ corregida")
        dpub = np.abs(kt - np.asarray(D["m8"][nm]["k_obs"]))[limpio].max()
        a.igual(pz["dif_publicada_sin_empates"], dpub, f"anim/{nm}: lo que se aparta del capítulo", tol=1e-12)
        a.cierto(dpub < 0.005, f"anim/{nm}: y se aparta poco",
                 f"{dpub:.1e} < 5e-3")
        a.igual(pz["peso_max"], w[fuera & (dist <= rk[-1] + eps)].max(), f"anim/{nm}: el mayor peso", tol=1e-12)
        dd = dc = 0.0
        for c in pz["cuentas"]:
            r = c["r"]
            disco = fuera & (dist <= r + eps)
            anillo = fuera & (dist >= max(0.0, r - h) - eps) & (dist <= r + h + eps)
            dd = max(dd, np.abs(disco.sum(1) - np.asarray(c["disco"])).max(), np.abs(anillo.sum(1) - np.asarray(c["anillo"])).max())
            dc = max(dc, np.abs(np.where(disco, w, 0).sum(1) - np.asarray(c["disco_peso"])).max())
        a.igual(dd, 0, f"anim/{nm}: vecinos en disco y anillo")
        a.igual(dc, 0.0, f"anim/{nm}: vecinos con su peso", tol=1e-12)
        recalc[nm] = (kt, ks)
    # El resumen que cita la prosa, contra lo recalculado aquí y contra el capítulo.
    G = D["m9"]["redwood"]
    a.igual(KR["secuoyas_r_g_vuelve"], G["r_vuelve_a_1"], "resumen: r en que g vuelve a 1", tol=0)
    j1 = int(round(G["r_vuelve_a_1"] / 0.0025))
    kt, ks = recalc["redwood"]
    a.igual(KR["secuoyas_k_razon_g_vuelve"], kt[j1] / (np.pi * rk[j1] ** 2), "resumen: K/πr² de las secuoyas allí", tol=1e-12)
    a.igual(KR["secuoyas_k_razon_final"], kt[-1] / (np.pi * rk[-1] ** 2), "resumen: y en r = 0.25", tol=1e-12)
    a.igual(KR["secuoyas_sin_sobre_con_final"], ks[-1] / kt[-1], "resumen: sin corregir / corregida en 0.25", tol=1e-12)
    a.igual(KR["h_anillo"], h, "resumen: el medio ancho del anillo", tol=0)
    # Lo que la prosa afirma con esas cifras: donde g vuelve a 1, K está claramente por encima (arrastra).
    a.cierto(abs(G["g_obs"][j1] - 1) < 0.05 and KR["secuoyas_k_razon_g_vuelve"] > 1.5,
             "resumen: allí K sigue por encima (arrastra)",
             f"g = {G['g_obs'][j1]:.3f}, K/πr² = {KR['secuoyas_k_razon_g_vuelve']:.3f}")
    desde = rk >= D["m3"]["redwood"]["nn_min"] - 1e-12
    a.cierto(np.all(kt[desde] > np.pi * rk[desde] ** 2), "resumen: K ≥ πr² desde la pareja más próxima")

    # -----------------------------------------------------------------
    a.titulo("15 · Los datos de las figuras (R2), rehechos con numpy, scipy y shapely")
    # -----------------------------------------------------------------
    audita_figuras(a, D, M, XU, XY, dentro_urb, w_urb, w_dc)

    audita_r3(a, D, XY)

    audita_r4(a, D, XY, w_urb, D["m1"]["urbana"]["n"])

    # -----------------------------------------------------------------
    a.titulo("14 · Formato")
    # -----------------------------------------------------------------
    for nombre, obj in (("datos", D), ("mapas", M), ("soluciones", S)):
        nans = list(sin_nan(obj))
        a.cierto(not nans, f"{nombre}: sin NaN ni infinitos", str(nans[:3]))
    txt = p_datos.read_text(encoding="utf-8")
    a.cierto("Ã" not in txt and "�" not in txt,
             "datos: las tildes están intactas en el archivo")
    a.cierto("ó" in txt or "í" in txt, "y hay tildes de verdad que comprobar")
    excesivos = [(r, n) for r, n in decimales(D) if n > 10]
    a.cierto(not excesivos, "datos: ningún flotante pasa de 10 decimales",
             str(excesivos[:3]))
    a.igual(D["meta"]["capitulo"], 4, "la metainformación dice capítulo 4")
    a.cierto(D["meta"]["n_anclas"] >= 20, "el generador comprobó sus anclas",
             f"{D['meta']['n_anclas']} anclas")
    sem = D["meta"]["semillas"]
    a.cierto(len(set(sem.values())) == len(sem),
             "las semillas del capítulo son todas distintas", str(sem))
    a.cierto(D["meta"]["semilla"] not in sem.values(),
             "y ninguna repite la semilla global", str(D["meta"]["semilla"]))

    return a.cierre()


if __name__ == "__main__":
    sys.exit(main())
