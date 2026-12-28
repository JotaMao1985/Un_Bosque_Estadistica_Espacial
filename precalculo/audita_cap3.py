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
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import warnings

warnings.filterwarnings("ignore")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

PERIODO_S11 = "20224"    # el periodo del archivo crudo; el capítulo lo lee de `fuente.periodo`, no lo escribe a mano (R2 · V-30)

from audita_base import (Auditoria, audita_geomapa, carga as _carga,
                         decimales, sin_nan)

import numpy as np
import pandas as pd
from scipy.stats import t as _t_dist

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


# =====================================================================# ---------------------------------------------------------------------
# R5 · T5.2: los diez ejercicios, rehechos aquí
# ---------------------------------------------------------------------
# Todo se vuelve a calcular en Python desde `entrega/datos/`, que es lo que tiene el estudiante, y se compara con
# la solución Y con la fila de la tabla que se publica. Lo que R sortea (las particiones del ejercicio 8) se
# vuelve a sortear llamando a `rscript.sh` con la semilla y el número de réplicas QUE DICE EL ENUNCIADO.
_E8_R = r"""
suppressPackageStartupMessages({library(spdep); library(sf)})
ent <- commandArgs(TRUE)[1]
d <- st_drop_geometry(st_read(file.path(ent, "cap1_municipios.gpkg"), quiet = TRUE))
s <- read.csv(file.path(ent, "cap3_municipios_conteo_puntaje.csv"), colClasses = c(divipola = "character"))
i <- match(d$divipola, s$divipola); n <- s$n[i]; p <- s$punt[i]
nb <- suppressWarnings(read.gal(file.path(ent, "cap1_municipios_reina.gal"), override.id = TRUE))
np <- n * p
cinco <- function(z) {
  ok <- !is.na(z) & !is.na(p)
  m <- tapply(np[ok], z[ok], sum) / tapply(n[ok], z[ok], sum)
  elegidas <- as.integer(names(sort(m))[1:5])
  !is.na(z) & z %in% elegidas
}
zonas <- function(k) {
  z <- rep(NA_integer_, length(nb)); sem <- sample(length(nb), k); z[sem] <- seq_len(k)
  borde <- lapply(sem, function(a) { v <- nb[[a]]; v[v > 0 & is.na(z[v])] })
  while (any(lengths(borde) > 0)) {
    for (j in sample(which(lengths(borde) > 0))) {
      libres <- borde[[j]][is.na(z[borde[[j]]])]
      if (!length(libres)) { borde[[j]] <- integer(0); next }
      a <- libres[sample.int(length(libres), 1)]; z[a] <- j
      v <- nb[[a]]; v <- v[v > 0]
      borde[[j]] <- unique(c(setdiff(borde[[j]], a), v[is.na(z[v])]))
    }
  }
  z
}
dep <- cinco(as.integer(factor(substr(d$divipola, 1, 2))))
set.seed(as.integer(commandArgs(TRUE)[2])); R <- as.integer(commandArgs(TRUE)[3])
veces <- function(r) rowSums(vapply(seq_len(r), function(i) cinco(zonas(33)), logical(length(nb))))
f <- veces(R) / R
base <- c(sum(f > 0), sum(f > 0.5), sum(dep & f > 0.5))
set.seed(as.integer(commandArgs(TRUE)[2])); mas <- sum(veces(as.integer(commandArgs(TRUE)[4])) > 0)
otras <- vapply(seq_len(as.integer(commandArgs(TRUE)[5])), function(z) {
  set.seed(z); as.integer(sum(dep & veces(R) / R > 0.5)) }, integer(1))
cat(base, mas, min(otras), max(otras), "\n")
"""


def _guardado(nombre: str, clave: list, calcula):
    """Un cálculo caro, guardado en `precalculo/cache/` con la huella de TODO lo que lo decide: el guion, los
    archivos que lee y sus parámetros. El arnés de defectos corre este auditor cientos de veces."""
    h = hashlib.sha256()
    for c in clave:
        h.update(c if isinstance(c, bytes) else str(c).encode())
    ruta = PRECALCULO / "cache" / f"audita_cap3_{nombre}.json"
    if ruta.exists():
        g = json.loads(ruta.read_text(encoding="utf-8"))
        if g.get("huella") == h.hexdigest():
            return g["valor"]
    valor = calcula()
    if valor:
        ruta.parent.mkdir(exist_ok=True)
        ruta.write_text(json.dumps({"huella": h.hexdigest(), "valor": valor}), encoding="utf-8")
    return valor


def _sorteo_e8(semilla: int, replicas: int, mas: int, otras: int) -> list[int]:
    ent = RAIZ / "entrega" / "datos"
    args = [str(semilla), str(replicas), str(mas), str(otras)]

    def calcula():
        with tempfile.TemporaryDirectory() as td:
            guion = pathlib.Path(td) / "e8.R"
            guion.write_text(_E8_R, encoding="utf-8")
            sal = subprocess.run(["sh", str(PRECALCULO / "rscript.sh"), str(guion), str(ent), *args],
                                 capture_output=True, text=True, timeout=1800, cwd=str(RAIZ))
        return [] if sal.returncode else [int(x) for x in sal.stdout.strip().splitlines()[-1].split()]

    leidos = [(ent / f).read_bytes() for f in ("cap1_municipios.gpkg", "cap3_municipios_conteo_puntaje.csv",
                                                 "cap1_municipios_reina.gal")]
    return _guardado("e8", [_E8_R, *args, *leidos], calcula)


def _submuestras_e9(n: int, veces: int) -> list[float]:
    """La ponderada de la cohorte entera y el 95 % central de `veces` submuestras de `n`, con el sorteo de numpy
    (no es el de R: las dos colas solo pueden coincidir hasta el ruido del muestreo)."""
    crudo = RAIZ / "datos" / "crudo" / "saber11_20224.csv"

    def calcula():
        c = pd.read_csv(crudo, usecols=["estu_estadoinvestigacion", "cole_cod_mcpio_ubicacion",
                                        "fami_estratovivienda", "punt_global"])
        c = c[(c.estu_estadoinvestigacion == "PUBLICAR") & c.fami_estratovivienda.str.fullmatch(r"Estrato [1-6]",
                                                                                               na=False)]
        c = c.dropna(subset=["cole_cod_mcpio_ubicacion", "punt_global"])
        muni = pd.factorize(c.cole_cod_mcpio_ubicacion)[0]
        x, y = c.fami_estratovivienda.str[-1].astype(float).to_numpy(), c.punt_global.to_numpy(float)

        def pond(idx):
            m = muni[idx]
            w = np.bincount(m).astype(float)
            ok = w > 0
            mx, my = np.bincount(m, x[idx])[ok] / w[ok], np.bincount(m, y[idx])[ok] / w[ok]
            v = np.cov(mx, my, aweights=w[ok])
            return float(v[0, 1] / math.sqrt(v[0, 0] * v[1, 1]))

        rng = np.random.default_rng(3126)
        sub = [pond(rng.choice(len(x), n, replace=False)) for _ in range(veces)]
        return [pond(np.arange(len(x))), float(np.quantile(sub, 0.025)), float(np.quantile(sub, 0.975))]

    return _guardado("e9", [n, veces, crudo.stat().st_size, crudo.stat().st_mtime_ns], calcula)


# Las cifras ESCRITAS de un texto de ejercicio, en orden: enteros, decimales, millares con su espacio fino y números
# en letra. «Saber 11», el nombre del examen, y lo que va entre comillas de código no son cifras.
# Con su signo, si va pegado a la cifra. «uno» y «una» quedan fuera: casi siempre son artículo. Las fracciones en letra
# («un cuarto», «más de la mitad») cuentan como cifras.
_EN_LETRA = ("cero|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|dieciséis|diecisiete|"
             "dieciocho|diecinueve|veinte|veintiún|veintiuno|veintiuna|veintidós|veintitrés|veinticuatro|veinticinco|"
             "veintiséis|veintisiete|veintiocho|veintinueve|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|"
             "cien|ciento|doscient[oa]s|trescient[oa]s|cuatrocient[oa]s|quinient[oa]s|seiscient[oa]s|setecient[oa]s|"
             "ochocient[oa]s|novecient[oa]s|mil|millón|millones|mitad|tercios?|cuartos?|quintos?|doble|triple")


def _escritas(texto: str) -> list[str]:
    t = re.sub(r"`[^`]*`|Saber 11", " ", texto)
    return [c.lower().replace("\u2212", "-") for c in re.findall(
        rf"(?<![\w.])(?:[-\u2212](?=\d))?\d+(?:\u202f\d{{3}})*(?:\.\d+)?(?!\w)|(?i:\b(?:{_EN_LETRA})\b)", t)]


def _mil(x: int) -> str:
    return f"{int(x):,}".replace(",", "\u202f")


def _numeros(x):
    if isinstance(x, list):
        return [z for y in x for z in _numeros(y)]
    return [x]


def _como_r(cortes_de, x, k):
    """La clase de cada valor con intervalos que incluyen su límite inferior, como `classInt`."""
    return np.searchsorted(cortes_de(x, k), x, side="right")


_q = lambda x, k: np.quantile(x, np.arange(1, k) / k)
_ig = lambda x, k: np.linspace(x.min(), x.max(), k + 1)[1:-1]


def audita_ejercicios(a, S, rejilla, D_EMBUDO, D_FUENTE) -> None:
    import geopandas as gpd
    import libpysal
    import mapclassify as mc
    from scipy import stats

    ent = RAIZ / "entrega" / "datos"
    ej = S["ejercicios"]
    a.igual(len(ej), 10, "diez ejercicios, como el capítulo 2")
    for i, e in enumerate(ej, 1):
        a.cierto(bool(e.get("enunciado")) and bool(e.get("lectura")), f"E{i}: tiene enunciado y lectura", e["titulo"])
        a.cierto(len(e.get("pista", "")) >= 40, f"E{i}: tiene pista")
        a.cierto(bool(e.get("modulos")), f"E{i}: dice de qué módulo es")
        a.cierto(len(e.get("pasos", [])) >= 3, f"E{i}: al menos tres pasos", f"{len(e.get('pasos', []))} pasos")
        a.cierto(bool(e.get("solucion")), f"E{i}: tiene solución calculada")
    mods = set()
    for e in ej:
        mods |= set(_numeros(e.get("modulos", [])))
    a.cierto(sorted(mods) == list(range(1, 12)), "entre todos cubren los módulos 1 a 11", str(sorted(mods)))
    if len(ej) != 10 or not all(e.get("solucion") and e.get("pasos") for e in ej):
        return

    d = gpd.read_file(ent / "cap1_municipios.gpkg")
    g = gpd.read_file(ent / "cap2_municipios.gpkg")
    area = d.divipola.map(dict(zip(g.divipola, g.area))).to_numpy()
    nombre = dict(zip(g.divipola, g.municipio))
    depto = dict(zip(g.divipola, g.departamento))
    s = pd.read_csv(ent / "cap3_municipios_conteo_puntaje.csv", dtype={"divipola": str})

    def tabla(k, esperado):
        """La tabla publicada del ejercicio `k`, fila por fila, contra lo recalculado aquí (None: no se mira)."""
        pasos = ej[k - 1]["pasos"]
        a.igual(len(pasos), len(esperado), f"E{k}: filas de su tabla")
        for j, (p, esp) in enumerate(zip(pasos, esperado), 1):
            if esp is None:
                continue
            v, w = _numeros(p["valor"]), _numeros(esp)
            igual = len(v) == len(w) and all(
                (x == y) if isinstance(y, str) else
                (not isinstance(x, str) and abs(float(x) - float(y)) <= 2e-6 * max(1.0, abs(float(y))))
                for x, y in zip(v, w))
            a.cierto(igual, f"E{k}: fila {j} de su tabla", f"publica {p['valor']} · aquí {esp}")

    def sol(k, clave, esperado, tol=2e-6):
        v, w = _numeros(ej[k - 1]["solucion"].get(clave, [])), _numeros(esperado)
        a.cierto(len(v) == len(w) and all(abs(float(x) - float(y)) <= tol * max(1.0, abs(float(y)))
                                          for x, y in zip(v, w)),
                 f"E{k}: {clave}", f"publica {ej[k - 1]['solucion'].get(clave)} · aquí {esperado}")

    # --- E1: el umbral -------------------------------------------------
    um = [int(x) for x in re.findall(r"\d+", re.search(r"umbrales ([\d, y]+) \(", ej[0]["enunciado"]).group(1))]
    top = lambda x: set(x.sort_values(["punt", "divipola"], ascending=[False, True]).divipola.head(20))
    low = lambda x: set(x.sort_values(["punt", "divipola"]).divipola.head(20))
    fuera, pct, al, ba = [], [], [], []
    for u in um:
        q = s[s.n >= u]
        fuera.append(len(s) - len(q))
        pct.append(100 * (1 - q.n.sum() / s.n.sum()))
        al.append(len(top(s) & top(q)))
        ba.append(len(low(s) & low(q)))
    peor = int(s.sort_values(["punt", "divipola"]).n.iloc[0])
    a.cierto([z["umbral"] for z in ej[0]["solucion"]["umbrales"]] == um, "E1: los umbrales son los del enunciado", str(um))
    for clave, val in (("fuera", fuera), ("pct_estudiantes", pct), ("sigue_alto", al), ("sigue_bajo", ba)):
        a.cierto(all(abs(z[clave] - y) < 1e-6 for z, y in zip(ej[0]["solucion"]["umbrales"], val)),
                 f"E1: {clave}, rehecho", str(val))
    sol(1, "n_peor", peor)
    tabla(1, [fuera, pct, al, ba, peor])

    # --- E2: tasa y empates -------------------------------------------
    nc = gpd.read_file(ent / "cap1_nc.gpkg")

    def cambian(x, k):
        x = np.asarray(x, float)
        return int((mc.Quantiles(x, k=k).yb != _como_r(_q, x, k)).sum())

    c79 = cambian(nc.SID79, 5)
    empatan = int(np.isin(np.asarray(nc.SID79, float), _q(np.asarray(nc.SID79, float), 5)).sum())
    t79 = cambian(1000 * nc.SID79 / nc.BIR79, 5)
    b = {y: [cambian(1000 * nc["SID" + y] / nc["BIR" + y], k) for k in range(3, 9)] for y in ("74", "79")}
    difieren = [k for k, v in zip(range(3, 9), b["74"]) if v]
    ceros = [int((nc.SID74 == 0).sum()), int((nc.SID79 == 0).sum())]
    a.cierto(difieren == [k for k, v in zip(range(3, 9), b["79"]) if v], "E2: 1974 y 1979 fallan en los mismos k")
    a.cierto(difieren == [k for k in range(3, 9) if any(99 * j % k == 0 for j in range(1, k))],
             "E2: son los k en que el corte cae en un dato", str(difieren))
    sol(2, "cambian_74", b["74"])
    sol(2, "cambian_79", b["79"])
    sol(2, "ks_con_diferencias", difieren)
    tabla(2, [c79, empatan, t79, difieren, b["74"], b["79"], "el esquema, el k y el programa (o el lado cerrado)"])
    a.cierto(not any((_q(np.asarray(1000 * nc["SID" + y] / nc["BIR" + y], float), k) == 0).any()
                     for y in ("74", "79") for k in range(3, 9)), "E2: los ceros no tocan ningún corte")

    # --- E3: el mapa que quieras --------------------------------------
    # El mismo de la R1. Aquí la respuesta tiene que ser la misma con classInt (rehecho) y con mapclassify.
    des = d.desercion.dropna().to_numpy()
    cod = d.divipola[d.desercion.notna()].to_numpy()
    ks = range(3, 10)
    e3 = ej[2]["solucion"]
    valen = [r for r in rejilla if r["esquema"] != "headtails" and r["n_clases"] == r["k"]]
    a.igual(len(valen), e3["n_configuraciones"], "E3: las configuraciones que entregan k")
    a.igual(sum(1 for r in rejilla if r["esquema"] != "headtails"), e3["n_probadas"], "E3: las probadas")

    def extremos(clases):
        alta, baja = np.zeros(len(des), bool), np.zeros(len(des), bool)
        for k_ in ks:
            for c_ in clases(k_):
                alta |= c_ == k_ - 1
                baja |= c_ == 0
        return alta, baja

    en_r = extremos(lambda k_: (_como_r(_ig, des, k_), _como_r(_q, des, k_), mc.FisherJenks(des, k=k_).yb))
    en_py = extremos(lambda k_: (mc.EqualInterval(des, k=k_).yb, mc.Quantiles(des, k=k_).yb,
                                 mc.FisherJenks(des, k=k_).yb))
    for nom, (al_, ba_) in (("classInt", en_r), ("mapclassify", en_py)):
        a.igual(int(al_.sum()), e3["n_alcanza_alta"], f"E3, {nom}: alcanzan la más alta")
        a.igual(int(ba_.sum()), e3["n_alcanza_baja"], f"E3, {nom}: alcanzan la más baja")
        a.igual(int((al_ & ba_).sum()), e3["n_camaleon"], f"E3, {nom}: alcanzan las dos")
    a.cierto(bool(np.array_equal(en_r[0] & en_r[1], en_py[0] & en_py[1])), "E3: en R y Python, los mismos")
    cam = en_r[0] & en_r[1]
    ej3 = e3["ejemplo"]
    i_peor = np.where(cam)[0][np.argmax(des[cam])]
    a.cierto(ej3["municipio"] == nombre[cod[i_peor]] and abs(ej3["desercion"] - des[i_peor]) < 1e-9
             and int((des < des[i_peor]).sum()) == ej3["n_por_debajo"], "E3: el ejemplo", ej3["municipio"])
    tam_de = lambda cfg_: next(r["tam"] for r in valen if f"{r['esquema']}/k={r['k']}" == cfg_)
    a.cierto(tam_de(ej3["config_alta"])[-1] == ej3["tam_clase_alta"]
             and tam_de(ej3["config_baja"])[0] == ej3["tam_clase_baja"], "E3: el tamaño de sus dos clases")
    a.igual(100.0 * ej3["tam_clase_baja"] / len(des), ej3["pct_clase_baja"], "E3: su clase baja, en %", tol=1e-6)
    a.igual(e3["n_camaleon_cuarto"], 0, "E3: con clases de un cuarto, ninguno")
    a.igual(100 * e3["n_camaleon"] / len(des), e3["pct_camaleon"], "E3: su porcentaje", tol=1e-6)
    a.cierto(abs(des[cam].min() - e3["desercion_camaleones"]["min"]) < 1e-9
             and abs(des[cam].max() - e3["desercion_camaleones"]["max"]) < 1e-9, "E3: entre qué valores están")
    CUARTO = len(des) / 4
    alta4, baja4 = np.zeros(len(des), bool), np.zeros(len(des), bool)
    for k_ in ks:
        for c_ in (_como_r(_ig, des, k_), _como_r(_q, des, k_), mc.FisherJenks(des, k=k_).yb):
            if (c_ == k_ - 1).sum() <= CUARTO:
                alta4 |= c_ == k_ - 1
            if (c_ == 0).sum() <= CUARTO:
                baja4 |= c_ == 0
    sol(3, "n_alta_cuarto", int(alta4.sum()))
    sol(3, "n_baja_cuarto", int(baja4.sum()))
    alta4p, baja4p = np.zeros(len(des), bool), np.zeros(len(des), bool)
    for k_ in ks:
        for c_ in (mc.EqualInterval(des, k=k_).yb, mc.Quantiles(des, k=k_).yb, mc.FisherJenks(des, k=k_).yb):
            if (c_ == k_ - 1).sum() <= CUARTO:
                alta4p |= c_ == k_ - 1
            if (c_ == 0).sum() <= CUARTO:
                baja4p |= c_ == 0
    sol(3, "n_alta_cuarto_py", int(alta4p.sum()))
    sol(3, "n_baja_cuarto_py", int(baja4p.sum()))
    a.igual(int((alta4p & baja4p).sum()), 0, "E3: con mapclassify y clases de un cuarto, tampoco ninguno")
    tabla(3, [e3["n_probadas"], len(valen), int(en_r[0].sum()), int(en_r[1].sum()), int(cam.sum()),
              float(des[i_peor]), tam_de(ej3["config_alta"])[-1], tam_de(ej3["config_baja"])[0],
              [int(alta4.sum()), int(baja4.sum()), int((alta4 & baja4).sum())]])
    # B2: de las configuraciones que ponen al municipio del ejemplo en cada extremo, las nombradas son las que
    # lo ponen junto a más municipios.
    for extremo, cfg, pos_ in (("alta", ej3["config_alta"], -1), ("baja", ej3["config_baja"], 0)):
        con = []
        for r_ in valen:
            if r_["esquema"] == "sd":
                continue
            k_ = r_["k"]
            c_ = (_como_r(_ig, des, k_) if r_["esquema"] == "equal" else _como_r(_q, des, k_)
                  if r_["esquema"] == "quantile" else mc.FisherJenks(des, k=k_).yb)
            if c_[i_peor] == (k_ - 1 if pos_ == -1 else 0):
                con.append(int((c_ == c_[i_peor]).sum()))
        a.cierto(tam_de(cfg)[pos_] == max(con), f"E3: {cfg} es la que más municipios reúne en su clase {extremo}")

    # --- E4: las paletas ----------------------------------------------
    e4 = ej[3]["solucion"]
    cortes = [float(x.replace("−", "-")) for x in re.findall(r"−?\d+(?:\.\d+)?", re.search(
        r"cortes en (.*?) puntos", ej[3]["enunciado"]).group(1).replace(" y ", ", "))]
    a.cierto(cortes == [-2.0, -0.5, 0.5, 2.0], "E4: los cortes del enunciado", str(cortes))
    clase = np.searchsorted(cortes, des - np.median(des), side="right")
    tam = [int(x) for x in np.bincount(clase, minlength=5)]
    sol(4, "tam", tam)
    medidas = {}
    for p, hexes in e4["colores"].items():
        L = srgb_a_lab(hexes)[:, 0]
        lab_d = srgb_a_lab(cvd(hexes, "deuteranopia"))
        mini = lambda v: min(float(np.linalg.norm(v[i] - v[j])) for i in range(5) for j in range(i + 1, 5))
        medidas[p] = [mini(lab_d), mini(L[:, None]), abs(float(L[0] - L[4])), abs(float(L[1] - L[3]))]
        for que, val in zip(("deut", "gris", "espejo_15", "espejo_24"), medidas[p]):
            a.cierto(abs(e4["medidas"][p][que] - val) < 0.3, f"E4: {p}, {que}",
                     f"R {e4['medidas'][p][que]:.2f} · py {val:.2f}")
    a.cierto([h.upper() for h in e4["colores"]["viridis"]] ==
             [h.upper() for h in ("#4B0055", "#00588B", "#009B95", "#53CC67", "#FDE333")],
             "E4: viridis es la de hcl.colors(5)")
    nombres = ("BrBG", "PiYG", "viridis")
    tabla(4, [tam] + [[e4["medidas"][p][q] for p in nombres] for q in ("deut", "gris", "espejo_15", "espejo_24")]
          + ["BrBG o PiYG con la mediana rotulada; una secuencial o dos mapas"])
    a.cierto(medidas["BrBG"][2] < 3 and medidas["BrBG"][3] < 3 and medidas["PiYG"][3] < 6
             and medidas["PiYG"][2] > 10 and medidas["viridis"][2] > 40 and medidas["viridis"][3] > 30,
             "E4: lo que la lectura dice de los espejos en gris")

    # --- E5: el mapa con huecos ---------------------------------------
    x = d.s11_punt_medio.to_numpy()
    xv = x[np.isfinite(x)]
    camb = {k: int((mc.Quantiles(xv, k=k).yb != _como_r(_q, xv, k)).sum()) for k in (5, 6)}
    br = np.quantile(xv, np.arange(6) / 5)
    sol(5, "cambian_k5", camb[5])
    sol(5, "cambian_k6", camb[6])
    sol(5, "cortes", list(br))
    sol(5, "n_sin_dato", int(np.isnan(x).sum()))
    tabla(5, [len(xv), int(np.isnan(x).sum()), "Missing", camb[5], camb[6], list(br)])

    # --- E6: el valor del punto ---------------------------------------
    dp = pd.read_csv(ent / "cap3_departamentos.csv", dtype={"cod_dep": str}).set_index("cod_dep")
    dp["km2"] = pd.Series(g.area.to_numpy()).groupby(g.divipola.str[:2].to_numpy()).sum() / 1e6
    valores = [int(z.replace("\u202f", "")) for z in re.findall(r"\d+(?:\u202f\d{3})*", re.search(
        r"Con ((?:\d|\u202f|, | y )+) estudiantes por punto", ej[5]["enunciado"]).group(1))]
    pts = [np.round(dp.n_est / v).astype(int) for v in valores]
    chico = int(dp.n_est.min())
    km = lambda c: float(dp.km2[c] / np.round(dp.n_est[c] / 2000))
    top5 = dp.nlargest(5, "km2")
    parte = [100 * top5.km2.sum() / dp.km2.sum(), 100 * top5.n_est.sum() / dp.n_est.sum()]
    a.cierto(all(z["puntos"] == int(q.sum()) and z["sin_puntos"] == int((q == 0).sum())
                 for z, q in zip(ej[5]["solucion"]["barrido"], pts)), "E6: el barrido de puntos")
    sol(6, "factor_pequeno", 10000 / chico)
    sol(6, "km2_antioquia", km("05"), 1e-5)
    sol(6, "km2_bogota", km("11"), 1e-5)
    tabla(6, [[int(q.sum()) for q in pts], [int((q == 0).sum()) for q in pts], chico, 10000 / chico,
              [km("05"), km("11")], [int(dp.n_est["05"]), int(dp.n_est["11"])], parte])

    # --- E7: la escala ------------------------------------------------
    y = d.dropna(subset=["desercion", "s11_punt_medio"])
    ag = y.groupby(y.divipola.str[:2])[["desercion", "s11_punt_medio"]].mean()

    def nivel(t):
        r = stats.pearsonr(t.desercion, t.s11_punt_medio)
        ic = r.confidence_interval(0.95)
        return (float(r.statistic), float(ic.low), float(ic.high),
                float(stats.spearmanr(t.desercion, t.s11_punt_medio).statistic), len(t))

    nm_, nd_ = nivel(y), nivel(ag)
    loo = [float(np.corrcoef(*ag.drop(i).to_numpy().T)[0, 1]) for i in ag.index]
    tabla(7, [[nm_[0], nd_[0]], [nm_[3], nd_[3]], [nm_[1], nm_[2]], [nd_[1], nd_[2]], [min(loo), max(loo)],
              [nm_[4], nd_[4]]])
    a.cierto(nm_[2] < 0 and nd_[1] < 0 < nd_[2], "E7: el intervalo departamental incluye el cero")

    # --- E8: la zonificación ------------------------------------------
    e8 = ej[7]["solucion"]
    sem = int(re.search(r"set\.seed\((\d+)\)", ej[7]["enunciado"]).group(1))
    rep = int(re.search(r"Haz (\d+) particiones", ej[7]["enunciado"]).group(1))
    a.cierto(sem == e8["semilla"] and rep == e8["n_replicas"], "E8: la semilla y las réplicas, del enunciado")
    t = d[["divipola"]].merge(s, on="divipola", how="left")
    z = pd.factorize(t.divipola.str[:2], sort=True)[0]
    u = t.assign(z=z, np_=t.n * t.punt)[t.punt.notna()].groupby("z")[["np_", "n"]].sum()
    elegidas = (u.np_ / u.n).sort_values().index[:5]
    dep = np.isin(z, elegidas)
    directo = t.dropna(subset=["punt"]).sort_values(["punt", "divipola"]).index[:dep.sum()]
    sel = t.index.isin(directo)
    pc = lambda m: float(100 * t.n[m].sum() / t.n.sum())
    deps = list(dict.fromkeys(depto[c] for c in t.divipola[dep]))
    a.cierto(deps == e8["departamentos"], "E8: los cinco departamentos", "; ".join(deps))
    n_mas, n_otras = e8["n_replicas_mas"], e8["semillas_otras"]
    a.cierto(n_mas > rep and n_otras >= 10, "E8: hay más sorteos y más semillas que las del enunciado")
    pocos = int((t.n[sel] < 30).sum())
    sorteo = _sorteo_e8(sem, rep, n_mas, n_otras)
    a.cierto(len(sorteo) == 6, "E8: las particiones se vuelven a sortear en R")
    if len(sorteo) != 6:
        sorteo = [-1] * 6
    for clave, val in zip(("al_menos_una", "mas_de_mitad", "dep_mas_de_mitad", "al_menos_una_mas", "dep_mitad_min",
                           "dep_mitad_max"), sorteo):
        a.igual(val, e8[clave], f"E8: {clave}, sorteado de nuevo")
    sol(8, "pocos_directo", pocos)
    tabla(8, ["; ".join(deps), [int(dep.sum()), pc(dep)], sorteo[:2], sorteo[2], [int((dep & sel).sum()), pocos],
              pc(sel), "declarar la unidad; por municipio, con umbral o intervalo"])
    a.cierto(sorteo[0] > 2 * dep.sum() and sorteo[3] > sorteo[0] and sorteo[5] < dep.sum() / 2 and pocos > 0
             and (dep & sel).sum() < dep.sum(), "E8: lo que la lectura dice del trazado")
    a.cierto(libpysal.io.open(str(ent / "cap1_municipios_reina.gal")).read().n == len(d),
             "E8: el grafo publicado es el de la capa")

    # --- E9: dentro y entre -------------------------------------------
    ve = pd.read_csv(ent / "cap3_saber11_submuestra.csv", dtype={"divipola": str}).dropna()
    gr = ve.groupby("divipola")
    m = gr.agg(n=("estrato", "size"), mx=("estrato", "mean"), my=("punt_global", "mean"))
    rm = stats.pearsonr(m.mx, m.my)
    ic = rm.confidence_interval(0.95)
    c = np.cov(m.mx, m.my, aweights=m.n)
    rp = float(c[0, 1] / math.sqrt(c[0, 0] * c[1, 1]))
    rd = float((ve.estrato - gr.estrato.transform("mean")).corr(ve.punt_global - gr.punt_global.transform("mean")))
    ri = float(ve.estrato.corr(ve.punt_global))
    umbral = int(re.search(r"al menos (\d+) estudiantes", ej[8]["enunciado"]).group(1))
    rg = [float(q.estrato.corr(q.punt_global)) for _, q in gr if len(q) >= umbral]
    pos = sum(1 for v in rg if v > 0)
    sol(9, "r_dentro", rd)
    sol(9, "r_ponderada", rp)
    sol(9, "r_individuo", ri)
    tabla(9, [ri, float(rm.statistic), [float(ic.low), float(ic.high)], rp, rd,
              [int((m.n == 1).sum()), len(m)], [pos, len(rg)], [min(rg), max(rg)],
              "la de (a), o la de (c) entre quienes comparten municipio"])
    negativas = [q for _, q in gr if len(q) >= umbral and q.estrato.corr(q.punt_global) < 0]
    a.cierto(all(stats.pearsonr(q.estrato, q.punt_global).confidence_interval(0.95).low < 0 <
                 stats.pearsonr(q.estrato, q.punt_global).confidence_interval(0.95).high for q in negativas),
             "E9: ninguna negativa se distingue de cero", f"{len(negativas)} negativas")
    a.cierto(ic.low < 0 < ic.high and 0 < rd < ri < rp, "E9: lo que la lectura dice de las tres")
    e9 = ej[8]["solucion"]
    cohorte = _submuestras_e9(len(ve), e9["n_submuestras"])
    a.cierto(len(cohorte) == 3 and abs(e9["sub_lo"] - cohorte[1]) < 0.02 and abs(e9["sub_hi"] - cohorte[2]) < 0.02,
             "E9: las submuestras de la cohorte, con otro sorteo, dan el mismo rango",
             f"R [{e9['sub_lo']:.3f}, {e9['sub_hi']:.3f}] · py {cohorte[1:]}")
    a.cierto(cohorte[2] < cohorte[0] - 0.1 and e9["sub_lo"] <= rp <= e9["sub_hi"],
             "E9: submuestrear basta para la bajada que la lectura le atribuye")

    # --- E10: lo que queda en blanco ----------------------------------
    falta = ~np.isfinite(x)
    pc_a = lambda mk: float(100 * area[mk].sum() / area.sum())
    x0 = np.where(falta, 0, x)
    cq = int((_como_r(_q, x[~falta], 5) != _como_r(_q, x0, 5)[~falta]).sum())
    ci = int((_como_r(_ig, x[~falta], 5) != _como_r(_ig, x0, 5)[~falta]).sum())
    ch = sorted(int(v) + 1 for v in np.unique(_como_r(_q, x0, 5)[falta]))
    u1 = [int((_como_r(_q, x[~falta], 5) == 0).sum()), int((_como_r(_q, x0, 5) == 0).sum())]
    sol(10, "cambian_cuantiles", cq)
    sol(10, "cambian_iguales", ci)
    tabla(10, [[pc_a(falta), pc_a(d.desercion.isna().to_numpy())], cq, ci, ch, u1,
               [float(x[~falta].mean()), float(x0.mean())], "cuántos faltan, por qué, y que el blanco es área y no personas"])
    a.cierto(not set(d.divipola[falta]) & set(s.divipola), "E10: los sin puntaje no tienen estudiantes")

    # --- Las cifras escritas en enunciados, pistas y lecturas ---------
    # Cada cifra, en cifras o en letra, en su orden: las calculadas, con lo rehecho aquí; las que son parámetro
    # declarado del ejercicio (umbrales, k, semillas, nivel de confianza, número de módulo), por su valor. Comparar
    # la lista entera, y no «está entre las cifras de la solución», caza una cifra cambiada por otra que también está.
    u_, sd1 = um, D_EMBUDO[0]["sd_dentro"]
    margen = 2 * sd1 / math.sqrt(peor)
    n_top = 20
    anio = str(D_FUENTE["anio"])
    ESPERADO = {
        1: (["%d" % u for u in u_] + [str(n_top), str(n_top), "dos"], [str(n_top)],
            [str(u_[0]), str(fuera[0]), f"{pct[0]:.2f}", "dos", str(u_[2]), str(fuera[2]), str(n_top), str(ba[2]),
             str(u_[0]), "2", "quinto", f"{sd1:.0f}", str(peor), f"{margen:.0f}", "dos", str(u_[0]), str(u_[2]),
             str(n_top - ba[2]), str(n_top)]),
        2: (["3", "1974", str(len(nc)), "1979", _mil(1000), "5", "1979", "5", "1979", "1974", "3", "8"],
            [str(len(nc)), str(len(nc)), "1"],
            [str(difieren[0]), str(difieren[1]), str(len(nc)), "3", "8", "1", str(difieren[0]), str(difieren[1]), "7",
             str(max(b["74"])), str(c79), "5", "6"]),
        3: (["3", "9", "0", "1", "dos", "dos", "tres", "cuarto"], [],
            [str(int(cam.sum())), "dos", "3", str(tam_de(ej3["config_alta"])[-1] - 1), "3",
             str(tam_de(ej3["config_baja"])[0] - 1), f"{100.0 * ej3['tam_clase_baja'] / len(des):.0f}",
             str(int((des < des[i_peor]).sum())), "cuarto", str(int(alta4.sum())), str(int(baja4.sum())), "dos", "dos", "dos",
             "dos", str(int(alta4p.sum())), str(int(baja4p.sum())), "dos", "dos"]),
        4: (["mitad", "cinco", "-2", "-0.5", "0.5", "2", "tres", "cinco", "dos", "1", "5", "2", "4"], ["dos"],
            ["tres", "dos", "1", "5", f"{medidas['BrBG'][2]:.1f}", "2", "4", f"{medidas['BrBG'][3]:.1f}",
             f"{medidas['PiYG'][2]:.1f}", "2", "4", f"{medidas['PiYG'][3]:.1f}", "dos"]),
        5: ([anio, "cinco", "4", "dos", "dos", "5", "6"], ["dos"], ["dos", "5", "6", anio, "5"]),
        6: ([_mil(v) for v in valores] + [_mil(valores[2]), _mil(valores[1]), "cinco"], ["dos"],
            ["cinco", f"{parte[0]:.1f}", f"{parte[1]:.1f}", _mil(valores[2]), f"{10000 / chico:.1f}", "cero", "tres",
             str(valores[0]), "7", _mil(valores[1])]),
        7: ([anio, "dos", "dos", "95"], ["dos", str(nd_[4])],
            ["cero", f"{nm_[0]:.3f}", f"{nm_[1]:.3f}", f"{nm_[2]:.3f}", "dos"]),
        8: (["5", "33", "33", "33", str(rep), "mitad", "mitad", "30"], [],
            [str(rep), str(sorteo[0]), _mil(n_mas), str(sorteo[3]), str(int(dep.sum())), str(sorteo[2]), "mitad", "1",
             str(n_otras), str(sorteo[4]), str(sorteo[5]), "2", "1", str(int(dep.sum())), str(pocos), "30",
             str(int((dep & sel).sum()))]),
        9: (["95", "dos", str(umbral)], ["cero", "dos"],
            ["cero", "dos", str(len(rg) - pos), str(len(rg)), "cero", "10", str(e9["n_submuestras"]), _mil(len(ve)),
             "95", f"{e9['sub_lo']:.2f}", f"{e9['sub_hi']:.2f}"]),
        10: (["0", "cinco", "0"], ["0"],
             ["0", str(cq), _mil(ci), _mil(int((~falta).sum())), "0", f"{pc_a(falta):.1f}"]),
    }
    for i, e in enumerate(ej, 1):
        for campo, esperado in zip(("enunciado", "pista", "lectura"), ESPERADO[i]):
            a.cierto(_escritas(e[campo]) == esperado, f"E{i}: las cifras escritas en su {campo}",
                     f"publica {_escritas(e[campo])} · aquí {esperado}")
    # Las etiquetas de las filas también llevan cifras y nombres: una lista por fila, en su orden.
    um3 = [str(u) for u in u_]
    k_de = lambda cfg_: cfg_.split("k=")[1]
    ETIQUETAS = {
        1: [um3, um3, [str(n_top)] + um3, [str(n_top)] + um3, []],
        2: [["1979", "5"], [], ["1979", "5"], ["1974", "1979"], ["1974", "3", "8"], ["1979", "3", "8"], []],
        3: [[], [], [], [], ["dos"], [], [k_de(ej3["config_alta"])], [k_de(ej3["config_baja"])], ["cuarto", "dos"]],
        4: [["1", "5"], [], [], ["1", "5"], ["2", "4"], []],
        5: [[], [], [], ["5"], ["6"], ["5"]],
        6: [[_mil(v) for v in valores], [], [], [_mil(valores[2])], [], [], ["cinco"]],
        7: [[], [], ["95"], ["95"], [], []],
        8: [[], [], ["mitad"], ["mitad"], ["30"], [], []],
        9: [[], [], ["95"], [], [], [], [str(umbral)], [], []],
        10: [[], [], [], [], ["1"], ["0"], []],
    }
    for i, e in enumerate(ej, 1):
        hay = [_escritas(p["paso"]) for p in e["pasos"]]
        a.cierto(hay == ETIQUETAS[i], f"E{i}: las cifras escritas en las etiquetas de su tabla",
                 f"publica {hay} · aquí {ETIQUETAS[i]}")
    a.cierto(f"{nombre[cod[i_peor]]} ({depto[cod[i_peor]]})" in ej[2]["pasos"][5]["paso"],
             "E3: la fila nombra el municipio y su departamento", ej[2]["pasos"][5]["paso"])
    menor_ = depto[next(c for c in depto if c[:2] == dp.n_est.idxmin())]
    a.cierto(ej[5]["pasos"][2]["paso"].endswith(menor_), "E6: la fila nombra el departamento con menos estudiantes", menor_)


def _hojas(x):
    if isinstance(x, dict):
        return [z for v in x.values() for z in _hojas(v)]
    if isinstance(x, list):
        return [z for v in x for z in _hojas(v)]
    return [x]



def main() -> int:
    a = Auditoria("Precálculo del capítulo 3 verificado")
    D, p_datos = carga("CAP3_DATOS", "cap3_datos.json")
    M, p_mapas = carga("CAP3_MAPAS", "cap3_mapas.json")
    S, p_sol = carga("CAP3_SOLUCIONES", "cap3_soluciones.json")
    print(f"Auditando:\n  {p_datos}\n  {p_mapas}\n  {p_sol}\n")

    # -----------------------------------------------------------------
    a.titulo("Fuentes: los conteos que todo lo demás supone")
    mun = pd.read_csv(PROCESADO / "municipios_llave.csv", dtype={"divipola": str})
    a.cierto(D["fuente"]["periodo"] == PERIODO_S11 and D["fuente"]["anio"] == int(PERIODO_S11[:4]),
             "la fuente: el periodo y el año que el capítulo escribe son los del archivo que se audita (periodo 20224, de 2022)",
             f"{D['fuente']['periodo']} · {D['fuente']['anio']}")
    a.igual(len(mun), D["fuente"]["n_municipios"], "municipios de la capa")
    a.igual(len(mun), 1122, "y son los 1 122 oficiales")
    a.igual(mun["divipola"].nunique(), 1122, "sin códigos DIVIPOLA repetidos")

    print("\n  leyendo los microdatos crudos (130 MB)...")
    s11 = pd.read_csv(
        CRUDO / f"saber11_{PERIODO_S11}.csv",
        usecols=["estu_estadoinvestigacion", "cole_cod_mcpio_ubicacion",
                 "fami_educacionmadre", "fami_estratovivienda", "punt_global"],
        dtype={"cole_cod_mcpio_ubicacion": "Int64"}, low_memory=False)
    s11 = s11[s11["estu_estadoinvestigacion"] == "PUBLICAR"].copy()
    a.igual(len(s11), D["fuente"]["n_publicable"], "registros publicables de Saber 11")
    # R4 · A-006: el calendario de los colegios de la cohorte, recontado aparte (la prosa dice «casi todos»). Se lee
    # sin tratar lo vacío como ausente: son dos registros con la casilla en blanco.
    _c = pd.read_csv(CRUDO / f"saber11_{PERIODO_S11}.csv", usecols=["estu_estadoinvestigacion", "cole_calendario"],
                     dtype=str, keep_default_na=False)
    _cal = _c[_c["estu_estadoinvestigacion"] == "PUBLICAR"]["cole_calendario"].str.strip().value_counts()
    _dc = D["fuente"]["calendario"]
    for _k, _pub, _que in (("A", _dc["n_A"], "A"), ("B", _dc["n_B"], "B"), ("OTRO", _dc["n_otro"], "OTRO"),
                           ("", _dc["n_vacio"], "con la casilla vacía")):
        a.igual(int(_cal.get(_k, 0)), _pub, f"publicables de colegios de calendario {_que}")
    a.cierto(_dc["n_A"] + _dc["n_B"] + _dc["n_otro"] + _dc["n_vacio"] == D["fuente"]["n_publicable"]
             and abs(_dc["pct_A"] - 100 * _dc["n_A"] / D["fuente"]["n_publicable"]) < 1e-6 and 99 < _dc["pct_A"] < 100,
             "los cuatro calendarios suman la cohorte, y el A es el 99 % o más pero no todos", f"{_dc['pct_A']}")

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
        if v["estilo"] == "quantile_python":
            continue        # no es un esquema de la rejilla: es la partición de GeoPandas, y se comprueba más abajo con m6.desercion_py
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
    _ncc = {c["id"]: c for c in M["nc_esquemas"]["capas"]}
    for nom, vs in (("nc_esquemas, conteo", _ncc["conteo"]["vistas"]),
                    ("nc_esquemas, tasa", _ncc["tasa"]["vistas"]),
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

    # R4 · fase 3 (B2): el umbral de Head/tails lo lee R de classInt, y aquí se contrasta con lo que dice su ayuda
    # («By default the algorithm uses thr = 0.4»); y los PASOS que cuenta la prosa del módulo 3 (la cabeza se mide
    # contra lo que se acaba de partir) se repiten con otro código: el bucle de Head/tails, en numpy.
    a.igual(PR["headtails"]["umbral_pct"], 40.0, "el umbral por omisión de Head/tails en classInt (thr = 0.4)", tol=1e-9)

    def pasos_ht(x, thr):
        h, pasos = np.asarray(x, dtype=float), []
        for _ in range(100):
            mu, nt = float(h.mean()), len(h)
            h = h[h > mu]
            pasos.append({"corte": mu, "parte": nt, "cabeza": len(h), "pct": 100.0 * len(h) / nt})
            if not (len(h) / nt <= thr and len(h) > 1):
                break
        return pasos
    py_p, r_p = pasos_ht(sid, PR["headtails"]["umbral_pct"] / 100.0), PR["headtails"]["pasos_sid"]
    a.cierto(len(py_p) == len(r_p) and all(
        q["parte"] == p_["parte"] and q["cabeza"] == p_["cabeza"] and abs(q["pct"] - p_["pct"]) < 1e-6
        and abs(q["corte"] - p_["corte"]) < 1e-6 for q, p_ in zip(py_p, r_p)),
        "los pasos de Head/tails sobre SID74, repetidos en numpy", f"py {len(py_p)} · R {len(r_p)} pasos")
    a.cierto(len(r_p) + 1 == len(PR["headtails"]["classint_sid"]),
             "y cada paso por la media añade una clase: pasos + 1 = clases de classInt",
             f"{len(r_p)} pasos · {len(PR['headtails']['classint_sid'])} clases")

    # R4 · fase 3 (B1): «la partición óptima». Fisher-Jenks tiene que dejar la menor suma de cuadrados dentro de las
    # clases que admite CUALQUIER partición en cinco tramos de los valores ordenados (sin cortar entre iguales). R lo
    # exige con su programación dinámica; aquí se repite con otro código, sobre los tamaños que publica el JSON.
    def optimo_ss(x, k):
        x = np.sort(np.asarray(x, dtype=float)); x = x - x.mean(); n = len(x)
        s1, s2 = np.concatenate(([0.0], np.cumsum(x))), np.concatenate(([0.0], np.cumsum(x * x)))
        puede = np.concatenate((x[:-1] < x[1:], [True]))
        coste = lambda i, j: (s2[j] - s2[i - 1]) - (s1[j] - s1[i - 1]) ** 2 / (j - i + 1)
        D_ = np.full((k + 1, n + 1), np.inf)
        for j in range(1, n + 1):
            if puede[j - 1]:
                D_[1, j] = coste(1, j)
        for q in range(2, k + 1):
            for j in range(q, n + 1):
                if puede[j - 1]:
                    i = np.arange(q, j + 1)
                    D_[q, j] = np.min(D_[q - 1, i - 1] + coste(i, j))
        return float(D_[k, n])

    def ss_tamanos(x, tam):
        return float(sum(((c - c.mean()) ** 2).sum() for c in np.split(np.sort(np.asarray(x, dtype=float)),
                                                                       np.cumsum(tam)[:-1])))
    for nom, dato, tam in (("SID74", sid, list(esq["fisher"]["tam"])),
                           ("la deserción", des, next(r["tam"] for r in rej if r["esquema"] == "fisher" and r["k"] == 5))):
        opt, ss_fj = optimo_ss(dato, 5), ss_tamanos(dato, tam)
        a.cierto(len(tam) == 5 and abs(ss_fj - opt) <= 1e-9 * opt,
                 f"Fisher-Jenks es la partición óptima en cinco clases ({nom})", f"suma {ss_fj:.6f} · óptimo {opt:.6f}")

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
    # R5 · T5.1: la tabla del módulo 6 y una retroalimentación del quiz dicen que GeoPandas, sin esquema, pinta una
    # rampa continua. Se dibuja la deserción sin declarar nada y se mira el mapa que sale.
    import geopandas as gpd_
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt_
    from matplotlib.colors import BoundaryNorm
    ax_ = gpd_.GeoDataFrame({"v": des}, geometry=gpd_.points_from_xy(range(len(des)), des)).plot(column="v")
    col_ = ax_.collections[0]
    col_.update_scalarmappable()
    tonos_ = len(np.unique(col_.get_facecolors(), axis=0))
    a.cierto(not isinstance(col_.norm, BoundaryNorm) and col_.get_array() is not None
             and np.allclose(np.sort(col_.get_array()), np.sort(des)) and tonos_ > 50,
             "GeoPandas sin esquema: rampa continua, sin clases", f"{tonos_} tonos distintos")
    plt_.close(ax_.figure)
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
    _nd = pd.read_csv(RAIZ / "entrega" / "datos" / "cap3_departamentos.csv", dtype={"cod_dep": str})
    _por = dd["por_punto"]
    a.cierto(dd["minimo"]["n_bajo_valor"] == int((_nd.n_est < _por).sum())
             and dd["minimo"]["n_anadidos"] == int((np.round(_nd.n_est / _por) == 0).sum()) > 0
             and dd["minimo"]["menor_n"] == int(_nd.n_est.min()),
             "M7: los departamentos a los que el mapa de puntos pone su punto mínimo", str(dd["minimo"]))
    a.cierto(int(np.maximum(1, np.round(_nd.n_est / _por)).sum()) == dd["n_puntos"],
             "M7: los puntos del mapa son los redondeados con un mínimo de uno por departamento")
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
    # LA BANDA ANCHA RESUME, NO ENCIERRA (R2 · V-10): R publica qué parte de las particiones de cada escala cae dentro de
    # media ± 2 desviaciones, y la prosa dice «entre el X y el Y %»; con 5 zonas la banda se corta en 1.
    for c_ in D["m8"]["curva"]:
        a.cierto(90 < c_["pct_en_banda"] < 100, f"curva de {c_['zonas']} zonas: la banda ancha deja dentro casi todas las particiones, no todas",
                 f"{c_['pct_en_banda']} %")
    for c_ in D["m8"]["curva_30"]:     # con 30 particiones la parte es de a 3.3 puntos: solo se exige que sea una parte
        a.cierto(0 < c_["pct_en_banda"] <= 100 and abs(c_["pct_en_banda"] * c_["n_rep"] / 100 - round(c_["pct_en_banda"] * c_["n_rep"] / 100)) < 0.01,
                 f"curva_30 de {c_['zonas']} zonas: la parte dentro de la banda es un número entero de particiones sobre {c_['n_rep']}",
                 f"{c_['pct_en_banda']} %")
    a.cierto(D["m8"]["curva"][0]["hi_sd"] > 1 and all(c_["hi_sd"] <= 1 for c_ in D["m8"]["curva"][1:]),
             "solo con 5 zonas la banda ancha pasa de 1, y por eso se dibuja cortada")
    c33_ = D["m8"]["curva"][D["m8"]["escalas"].index(m9["n_zonas"])]
    r33_ = np.array(SO["contiguas"])[:, 0]
    dentro_py = 100 * float((np.abs(r33_ - r33_.mean()) <= 2 * r33_.std(ddof=1)).mean())
    t_b = 1.0 + 4 * math.sqrt(c33_["pct_en_banda"] * (100 - c33_["pct_en_banda"]) * (1 / N_PY + 1 / c33_["n_rep"]))
    a.cierto(abs(dentro_py - c33_["pct_en_banda"]) < t_b,
             f"con {m9['n_zonas']} zonas: la parte de las particiones dentro de la banda ancha, con un sorteo propio",
             f"py {dentro_py:.1f} % · R {c33_['pct_en_banda']:.1f} %")
    a.igual(m9["piezas"]["n_municipios"], len(pmm), "las piezas del módulo 9: los municipios con estudiantes y mapa (la base de la identidad)")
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
    a.titulo("Módulo 11 · el estrato y quién falta del mapa")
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
        # R3 · V-15: el p de la r (cor.test: t de Student con n - 2 grados de libertad), rehecho con scipy
        t_ = b["r"] * math.sqrt((len(s) - 2) / (1 - b["r"] ** 2))
        a.cierto(abs(2 * _t_dist.sf(abs(t_), len(s) - 2) - b["p"]) < 1e-8,
                 f"estrato: el p de la r con n >= {b['umbral']}", f"p = {b['p']:.5f}")
    # AQUÍ SE PEDÍA QUE EL SIGNO SE INVIRTIERA, con una bandera escrita a mano. La r sin filtrar es
    # negativa y no se distingue de cero, y la fuerte exige quitar casi nueve de cada diez municipios.
    bar = {b["umbral"]: b for b in D["m11"]["estrato"]["barrido"]}
    a.cierto(bar[0]["lo"] < 0 < bar[0]["hi"], "estrato: sin filtrar, la r no se distingue de cero",
             f"{bar[0]['lo']:+.3f} a {bar[0]['hi']:+.3f}")
    a.cierto(bar[1000]["lo"] > 0.4, "estrato: con los grandes, positiva y fuerte", f"desde {bar[1000]['lo']:+.3f}")
    a.cierto(0.05 < bar[0]["p"] < 0.10 and bar[1000]["p"] < 0.05,
             "estrato: sin filtrar el intervalo roza el cero (p entre 0.05 y 0.10); con los grandes, p < 0.05",
             f"p = {bar[0]['p']:.5f}")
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
    # R3 · T3.2–T3.4. Lo que el capítulo cuenta de sus poblaciones, de su extracto y de dónde salen sus datos, rehecho
    # aquí desde el crudo y desde los archivos que viajan, no desde el JSON.
    a.titulo("R3 · las poblaciones que concilia el módulo 2, rehechas desde el crudo")
    P3 = D["fuente"]["poblaciones"]
    en_mapa = set(mun["divipola"])
    pA = s11
    pB = s11[s11["divipola"].notna()]
    pC = s11[s11["divipola"].isin(en_mapa) & s11["punt_global"].notna()]
    pD = s11[s11["divipola"].notna() & ~s11["divipola"].isin(en_mapa) & s11["punt_global"].notna()]
    pE = s11[s11["edu_madre"].notna() & s11["divipola"].notna()]
    pF = pE[~pE["divipola"].isin(en_mapa)]
    pG = pE[pE["divipola"].isin(en_mapa)]
    pH = s11[s11["estrato"].notna() & s11["divipola"].notna()]
    a.igual(len(pA), P3["cohorte"]["n"], "1 · la cohorte con estado PUBLICAR")
    a.igual(len(pB), P3["con_municipio"]["n"], "2 · con código de municipio")
    a.igual(len(pA) - len(pB), P3["con_municipio"]["sin_municipio"], "y los que no lo traen")
    a.igual(len(pC), P3["con_puntaje_en_mapa"]["n"], "3 · con puntaje, en un municipio con polígono")
    a.igual(pC["divipola"].nunique(), P3["con_puntaje_en_mapa"]["n_municipios"], "3 · en cuántos municipios")
    a.igual(len(pD), P3["sin_poligono"]["n"], "4 · con puntaje, en un código sin polígono")
    a.cierto(pD["divipola"].nunique() == P3["sin_poligono"]["n_codigos"] == 1
             and pD["divipola"].iloc[0] == P3["sin_poligono"]["codigo"],
             "4 · y es un solo código", P3["sin_poligono"]["codigo"])
    a.igual(len(pE), P3["con_educacion_madre"]["n"], "5 · con una de las diez categorías de educación de la madre")
    a.igual(pE["divipola"].nunique(), P3["con_educacion_madre"]["n_municipios"], "5 · en cuántos municipios")
    a.igual(len(pF), P3["con_educacion_madre_sin_poligono"]["n"], "6 · de las de la fila 5, en el código sin polígono")
    a.igual(len(pG), P3["con_educacion_madre_en_mapa"]["n"], "7 · de las de la fila 5, en un municipio con polígono")
    a.igual(pG["divipola"].nunique(), P3["con_educacion_madre_en_mapa"]["n_municipios"], "7 · en cuántos municipios")
    a.igual(len(pH), P3["con_estrato"]["n"], "8 · con estrato, de 1 a 6")
    a.igual(pH["divipola"].nunique(), P3["con_estrato"]["n_municipios"], "8 · en cuántos municipios")
    a.cierto(len(pG) + len(pF) == len(pE) and len(pC) + len(pD) == int(pB["punt_global"].notna().sum()),
             "la fila 5 se parte exactamente en la 6 y la 7, y la 3 y la 4 son lo que tiene puntaje de la 2: nada se pierde ni se cuenta dos veces")
    # R3 · V-03 (verificación): lo que dejan fuera las filas 5 y 8 frente a la cohorte, por categoría, contado en el crudo.
    ed_, es_ = s11["fami_educacionmadre"], s11["fami_estratovivienda"]
    pe_, ph_ = P3["con_educacion_madre"]["pierde"], P3["con_estrato"]["pierde"]
    a.igual(int(ed_.isna().sum()), pe_["sin_dato"], "fila 5: los de la cohorte sin dato de educación de la madre")
    a.igual(int((ed_ == "No sabe").sum()), pe_["no_sabe"], "fila 5: los que contestaron «No sabe»")
    a.igual(int((ed_ == "No Aplica").sum()), pe_["no_aplica"], "fila 5: los que contestaron «No Aplica»")
    a.igual(len(pA) - len(pE), pe_["n"], "fila 5: lo que falta frente a la cohorte")
    a.igual(pe_["sin_dato"] + pe_["no_sabe"] + pe_["no_aplica"], pe_["n"], "fila 5: las tres categorías suman lo que falta")
    a.igual(100.0 * pe_["n"] / len(pA), pe_["pct"], "fila 5: lo que falta, en por ciento de la cohorte", tol=1e-6)
    a.igual(int(es_.isna().sum()), ph_["sin_dato"], "fila 8: los de la cohorte sin dato de estrato")
    a.igual(int((es_ == "Sin Estrato").sum()), ph_["sin_estrato"], "fila 8: los que traen «Sin Estrato»")
    a.igual(len(pA) - len(pH), ph_["n"], "fila 8: lo que falta frente a la cohorte")
    a.igual(ph_["sin_dato"] + ph_["sin_estrato"], ph_["n"], "fila 8: las dos categorías suman lo que falta")
    a.igual(100.0 * ph_["n"] / len(pA), ph_["pct"], "fila 8: lo que falta, en por ciento de la cohorte", tol=1e-6)
    a.cierto(not (s11["divipola"].isna() & (s11["edu_madre"].notna() | s11["estrato"].notna())).any(),
             "los registros sin código de municipio no traen educación de la madre ni estrato (ya están en las categorías sin dato)")
    pg = s11["punt_global"]
    for k_, v_ in (("min", float(pg.min())), ("max", float(pg.max())), ("media", float(pg.mean())),
                   ("sd", float(pg.std(ddof=1)))):
        a.igual(v_, D["fuente"]["puntaje_global"][k_], f"la escala del puntaje global: {k_}", tol=1e-6)
    ce = s11[s11["edu_madre"].notna() & s11["divipola"].notna()].groupby("edu_madre").size()
    cod = D["m8"]["codificacion_edu"]
    a.cierto([c["codigo"] for c in cod] == list(range(10)) and [c["categoria"] for c in cod] == list(EDU),
             "la tabla del módulo 8 trae las diez categorías en el orden de los códigos de 0 a 9")
    a.cierto([int(ce[c["codigo"]]) for c in cod] == [c["n"] for c in cod],
             "y los estudiantes de cada una", str([c["n"] for c in cod][:3]) + "…")
    a.igual(sum(c["n"] for c in cod), P3["con_educacion_madre"]["n"], "las diez categorías suman la fila 5")
    niv = D["m11"]["estrato"]["niveles"]
    cn = pH.groupby("estrato").size()
    a.cierto([int(cn[v["estrato"]]) for v in niv] == [v["n"] for v in niv] and [v["estrato"] for v in niv] == [1, 2, 3, 4, 5, 6],
             "los seis niveles de estrato y sus estudiantes", str([v["n"] for v in niv]))
    a.igual(float(np.corrcoef(ve["estrato"], ve["punt_global"])[0, 1]), D["m11"]["estrato"]["r_individuo"],
            "estrato: la r entre estudiantes", tol=1e-6)
    wm = em["n"].to_numpy(float)
    xm, pm = em["x"].to_numpy(float), em["p"].to_numpy(float)
    mx, mp = np.average(xm, weights=wm), np.average(pm, weights=wm)
    rw = np.average((xm - mx) * (pm - mp), weights=wm) / math.sqrt(
        np.average((xm - mx) ** 2, weights=wm) * np.average((pm - mp) ** 2, weights=wm))
    a.igual(rw, D["m11"]["estrato"]["r_ponderada"], "estrato: la r de los mismos municipios, pesados por sus estudiantes", tol=1e-6)

    a.titulo("R3 · el tipo de unidad: cuántas hay, cuántas aportan y qué puntaje tienen")
    pt = {t["tipo"]: t for t in D["m11"]["por_tipo"]}
    unid = mun.groupby("tipo").size()
    con_c = pC.groupby("divipola").size().rename("n").reset_index().merge(mun[["divipola", "tipo"]], on="divipola")
    con_c = con_c.groupby("tipo").size()
    gt = pG.merge(mun[["divipola", "tipo"]], on="divipola").groupby("tipo")["punt_global"].agg(["size", "mean", "std"])
    for t, v in pt.items():
        a.igual(int(unid[t]), v["unidades"], f"{t}: unidades de la capa")
        a.igual(int(con_c[t]), v["con_estudiantes"], f"{t}: unidades con al menos un estudiante con puntaje")
        a.igual(int(gt.loc[t, "size"]), v["n"], f"{t}: estudiantes de la fila 7")
        a.igual(float(gt.loc[t, "mean"]), v["media"], f"{t}: puntaje medio de sus estudiantes", tol=1e-6)
    a.igual(sum(v["unidades"] for v in pt.values()), len(mun), "los cuatro tipos suman las 1 122 unidades")
    a.igual(sum(v["n"] for v in pt.values()), P3["con_educacion_madre_en_mapa"]["n"], "y sus estudiantes suman la fila 7")
    a.cierto(unid["Isla"] == 1 and mun[mun["tipo"] == "Isla"]["divipola"].iloc[0] == "88001",
             "la única isla es San Andrés (88001)")
    sc = mun[mun["tipo"] == "Sin clasificar en DIVIPOLA vigente"]
    a.cierto(len(sc) == 1 and sc["divipola"].iloc[0] == "94663" and int(pG[pG["divipola"] == "94663"].shape[0]) == pt[
             "Sin clasificar en DIVIPOLA vigente"]["n"],
             "el «sin clasificar» es Mapiripana, código 94663, y sus estudiantes son los 32 de la tabla")

    a.titulo("R3 · el extracto que viaja con el capítulo, abierto desde fuera")
    # `CAP3_ENTREGA` apunta a otra copia de la carpeta: el arnés de `prueba_auditor_cap3.py` le rompe archivos a una
    # copia y exige que este auditor lo vea, como hace con el JSON.
    ENT = pathlib.Path(os.environ.get("CAP3_ENTREGA") or RAIZ / "entrega" / "datos")
    EX3 = D["extracto"]
    a.cierto(EX3["carpeta"] == "entrega/datos", "la carpeta del extracto es entrega/datos")
    for clave in ("conteo_puntaje", "clases", "departamentos", "edu_madre", "submuestra", "municipios_puntos", "reina",
                  "nc", "municipios_poligonos"):
        f = EX3[clave]
        ruta = ENT / pathlib.Path(f["ruta"]).name
        a.cierto(ruta.is_file() and ruta.stat().st_size == f["bytes"], f"{f['archivo']}: existe y pesa lo que el capítulo dice",
                 f"{f['bytes']} bytes")
    # El contenido de cada archivo nuevo, rehecho desde el crudo.
    try:
        cp = pd.read_csv(ENT / "cap3_municipios_conteo_puntaje.csv", dtype={"divipola": str})
        ref = pC.groupby("divipola").agg(n=("punt_global", "size"), punt=("punt_global", "mean")).reset_index()
        ref = ref.sort_values("divipola").reset_index(drop=True)
        cp = cp.sort_values("divipola").reset_index(drop=True)
        a.cierto(cp.columns.tolist() == ["divipola", "n", "punt"] and len(cp) == EX3["conteo_puntaje"]["filas"] == len(ref),
                 "conteo_puntaje.csv: columnas y 1 113 filas", str(cp.columns.tolist()))
        a.cierto(cp["divipola"].tolist() == ref["divipola"].tolist() and (cp["n"].to_numpy() == ref["n"].to_numpy()).all()
                 and np.allclose(cp["punt"], ref["punt"], rtol=0, atol=1e-9),
                 "conteo_puntaje.csv: el conteo y el puntaje medio de cada municipio salen del crudo")
    except Exception as e_:  # un archivo roto o ausente se informa como fallo, no revienta el auditor
        a.cierto(False, "conteo_puntaje.csv: se abre y trae lo que el capítulo dice", f"{type(e_).__name__}: {str(e_)[:80]}")
    try:
        em3 = pd.read_csv(ENT / "cap3_municipios_edu_madre.csv", dtype={"divipola": str}).sort_values("divipola").reset_index(drop=True)
        rf3 = pE.groupby("divipola").agg(n=("punt_global", "size"), x=("edu_madre", "mean"), p=("punt_global", "mean")).reset_index()
        rf3 = rf3.sort_values("divipola").reset_index(drop=True)
        a.cierto(em3.columns.tolist() == ["divipola", "n", "x", "p"] and len(em3) == EX3["edu_madre"]["filas"] == len(rf3)
                 and em3["divipola"].tolist() == rf3["divipola"].tolist() and (em3["n"].to_numpy() == rf3["n"].to_numpy()).all()
                 and np.allclose(em3[["x", "p"]], rf3[["x", "p"]], rtol=0, atol=1e-9),
                 "edu_madre.csv: n, educación media y puntaje medio de cada uno de los 1 114 municipios, desde el crudo")
        a.cierto(hashlib.md5((ENT / "cap3_municipios_edu_madre.csv").read_bytes()).hexdigest()
                 == hashlib.md5((SALIDAS / "cap3_municipios_edu_madre.csv").read_bytes()).hexdigest(),
                 "edu_madre.csv es, byte a byte, el que el precálculo usa (precalculo/salidas)")
    except Exception as e_:  # un archivo roto o ausente se informa como fallo, no revienta el auditor
        a.cierto(False, "edu_madre.csv: se abre y trae lo que el capítulo dice", f"{type(e_).__name__}: {str(e_)[:80]}")
    try:
        dp3 = pd.read_csv(ENT / "cap3_departamentos.csv", dtype={"cod_dep": str}).sort_values("cod_dep").reset_index(drop=True)
        rd3 = pB.assign(cod_dep=pB["divipola"].str[:2]).groupby("cod_dep").size().rename("n_est").reset_index()
        a.cierto(dp3.columns.tolist() == ["cod_dep", "n_est"] and len(dp3) == 33
                 and dp3["cod_dep"].tolist() == rd3["cod_dep"].tolist() and (dp3["n_est"].to_numpy() == rd3["n_est"].to_numpy()).all(),
                 "departamentos.csv: los estudiantes de cada uno de los 33 departamentos, desde el crudo")
        a.igual(int(dp3["n_est"].sum()), D["m7"]["total_estudiantes"], "departamentos.csv suma los 1 065 434 de la fila 2")
    except Exception as e_:  # un archivo roto o ausente se informa como fallo, no revienta el auditor
        a.cierto(False, "departamentos.csv: se abre y trae lo que el capítulo dice", f"{type(e_).__name__}: {str(e_)[:80]}")
    try:
        sm3 = pd.read_csv(ENT / "cap3_saber11_submuestra.csv", dtype={"divipola": str})
        a.cierto(sm3.columns.tolist() == ["divipola", "estrato", "punt_global"] and len(sm3) == 4000,
                 "submuestra: solo tres columnas, divipola, estrato y punt_global, y 4 000 filas")
        clave3 = set(zip(pH["divipola"], pH["estrato"].astype(int), pH["punt_global"].astype(int)))
        a.cierto(all((d_, int(e_), int(p_)) in clave3 for d_, e_, p_ in zip(sm3["divipola"], sm3["estrato"], sm3["punt_global"])),
                 "submuestra: cada fila es una combinación que existe en el crudo")
        sdm = EX3["submuestra"]["medida"]
        a.igual(sm3["divipola"].nunique(), sdm["municipios"], "submuestra: municipios que toca")
        comb = sm3.groupby(["divipola", "estrato", "punt_global"]).size()
        a.igual(len(comb), sdm["combinaciones_distintas"], "submuestra: combinaciones distintas de las tres columnas")
        a.igual(int((comb == 1).sum()), sdm["filas_unicas_en_su_combinacion"], "submuestra: filas únicas en su combinación")
        nm = sm3.groupby("divipola").size()
        a.igual(int((nm == 1).sum()), sdm["municipios_con_1_fila"], "submuestra: municipios con una sola fila")
        a.igual(int((nm == 2).sum()), sdm["municipios_con_2_filas"], "submuestra: municipios con dos filas")
        a.igual(int(nm.max()), sdm["max_filas_un_municipio"], "submuestra: el máximo de filas de un municipio")
    except Exception as e_:  # un archivo roto o ausente se informa como fallo, no revienta el auditor
        a.cierto(False, "cap3_saber11_submuestra.csv: se abre y trae lo que el capítulo dice", f"{type(e_).__name__}: {str(e_)[:80]}")
    try:
        cc3 = pd.read_csv(ENT / "cap3_desercion_clases.csv", dtype={"divipola": str})
        cols3 = ["divipola", "clase_equal", "clase_quantile", "clase_fisher", "clase_sd", "clase_headtails"]
        mun_d = mun.dropna(subset=["desercion"])
        a.cierto(cc3.columns.tolist() == cols3 and len(cc3) == EX3["clases"]["filas"] == len(mun_d)
                 and set(cc3["divipola"]) == set(mun_d["divipola"]),
                 "desercion_clases.csv: las cinco clasificaciones de los 1 121 municipios con dato")
        dz = mun_d.set_index("divipola")["desercion"].reindex(cc3["divipola"]).to_numpy()
        a.cierto((cc3["clase_equal"].to_numpy() - 1 == np.array(mc.EqualInterval(dz, k=5).yb)).all(),
                 "desercion_clases.csv: intervalos iguales, igual que mapclassify")
        a.cierto((cc3["clase_fisher"].to_numpy() - 1 == np.array(mc.FisherJenks(dz, k=5).yb)).all(),
                 "desercion_clases.csv: Fisher-Jenks, igual que mapclassify")
        brk = np.quantile(dz, np.linspace(0, 1, 6))
        a.cierto((cc3["clase_quantile"].to_numpy() == np.clip(np.searchsorted(brk[1:-1], dz, side="right"), 0, 4) + 1).all(),
                 "desercion_clases.csv: cuantiles, cerrados por la izquierda como classInt")
        a.cierto(sorted(cc3["clase_sd"].unique()) == [1, 2, 3, 4, 5],
                 "desercion_clases.csv: la desviación estándar entrega las cinco clases",
                 str(np.bincount(cc3["clase_sd"] - 1).tolist()))
        a.cierto(np.bincount(cc3["clase_headtails"] - 1).tolist() == D["m4"]["headtails"]["tam"],
                 "desercion_clases.csv: head/tails, con sus dos clases", str(D["m4"]["headtails"]["tam"]))
    except Exception as e_:  # un archivo roto o ausente se informa como fallo, no revienta el auditor
        a.cierto(False, "desercion_clases.csv: se abre y trae lo que el capítulo dice", f"{type(e_).__name__}: {str(e_)[:80]}")
    # Los de los capítulos 1 y 2, que aquí solo se leen: siguen siendo lo que `datos/procesado` dice.
    import geopandas as gpd
    import shapely
    pol = None
    try:
        pol = gpd.read_file(ENT / "cap2_municipios.gpkg")
        a.cierto(pol.crs is not None and pol.crs.to_epsg() == D["m7"]["crs_epsg"] == 9377 and "metre" in pol.crs.axis_info[0].unit_name.lower(),
                 "los polígonos que el capítulo mide están en EPSG:9377, cuya unidad es el metro", f"{pol.crs.to_epsg()}")
        a.cierto(pol["divipola"].tolist() == mun["divipola"].tolist() or set(pol["divipola"]) == set(mun["divipola"]),
                 "cap2_municipios.gpkg tiene los mismos 1 122 códigos que la capa")
    except Exception as e_:  # un archivo roto o ausente se informa como fallo, no revienta el auditor
        pol = None
        a.cierto(False, "cap2_municipios.gpkg: se abre y trae lo que el capítulo dice", f"{type(e_).__name__}: {str(e_)[:80]}")
    try:
        pt9 = gpd.read_file(ENT / "cap1_municipios.gpkg")
        a.cierto(set(pt9["divipola"]) == set(mun["divipola"]) and int(pt9["desercion"].notna().sum()) == D["m1"]["n_con_dato"],
                 "cap1_municipios.gpkg: los mismos códigos y 1 121 con deserción")
    except Exception as e_:  # un archivo roto o ausente se informa como fallo, no revienta el auditor
        a.cierto(False, "cap1_municipios.gpkg: se abre y trae lo que el capítulo dice", f"{type(e_).__name__}: {str(e_)[:80]}")
    try:
        gal = (ENT / "cap1_municipios_reina.gal").read_text().split("\n")
        a.cierto(int(gal[0].split()[1]) == len(mun), "cap1_municipios_reina.gal: la vecindad de los 1 122 municipios", gal[0])
        ncp = gpd.read_file(ENT / "cap1_nc.gpkg")
        a.cierto(len(ncp) == D["m3"]["n"] and "SID74" in ncp.columns, "cap1_nc.gpkg: los 100 condados con SID74")
    except Exception as e_:  # un archivo roto o ausente se informa como fallo, no revienta el auditor
        a.cierto(False, "cap1_municipios_reina.gal y cap1_nc.gpkg: se abre y trae lo que el capítulo dice", f"{type(e_).__name__}: {str(e_)[:80]}")
    if pol is not None:
        # El módulo 7 sobre el extracto y sobre los polígonos completos: los vértices y la parte de Bogotá, rehechos aquí.
        cx, cm = EX3["cifras"]["extracto"], EX3["cifras"]["completo"]
        a.igual(int(shapely.get_num_coordinates(pol.geometry.values).sum()), cx["n_vertices"], "vértices del extracto")
        comp = gpd.read_file(PROCESADO / "colombia_adm2.gpkg").to_crs(9377)
        a.igual(int(shapely.get_num_coordinates(comp.geometry.values).sum()), cm["n_vertices"], "vértices de los polígonos completos")

        def parte_bogota(g, col):
            d_ = g[col].str[:2]
            ar = g.geometry.area.groupby(d_).sum()
            return 100.0 * ar["11"] / ar.sum()

        a.igual(parte_bogota(pol, "divipola"), cx["bogota_area_pct"], "Bogotá en el área del país, con el extracto", tol=1e-8)
        comp["divipola"] = comp["shapeID"].map(dict(zip(mun["shapeID"], mun["divipola"])))
        a.igual(parte_bogota(comp, "divipola"), cm["bogota_area_pct"], "Bogotá en el área del país, con los polígonos completos", tol=1e-8)
        a.cierto(cx["r_olson"] == cm["r_olson"] == 1 and abs(cx["r_contiguo_60"] - cm["r_contiguo_60"]) < 1e-3
                 and abs(cx["r_contiguo_60"] - cm["r_contiguo_60"]) > 1e-6,
                 "lo único que mueve el extracto es el contiguo de 60 iteraciones, en la cuarta cifra decimal",
                 f"{cx['r_contiguo_60']:.6f} frente a {cm['r_contiguo_60']:.6f}")

    # R3 · V-02 (verificación): el cero inicial del DIVIPOLA. Se rehace el cruce de un lector sin cuidado: el código leído
    # como número, comparado como texto con el de los polígonos (lo que hace `merge(by = "divipola")` de R entre un
    # carácter y un entero).
    ct = EX3["codigo_texto"]
    try:
        poligonos = pd.read_csv(PROCESADO / "municipios_llave.csv", dtype={"divipola": str})
        for archivo, filas_, k_cruzan, k_pierde in (
                ("cap3_municipios_conteo_puntaje.csv", "n_con_puntaje", "n_cruzan_leido_como_numero", "n_pierde"),
                ("cap3_municipios_edu_madre.csv", "n_edu_madre", "n_cruzan_edu_leido_como_numero", "n_pierde_edu_madre")):
            d_ = pd.read_csv(ENT / archivo, dtype={"divipola": str})
            como_numero = d_["divipola"].astype(int).astype(str)
            cruzan = int(como_numero.isin(set(poligonos["divipola"])).sum())
            cruzan_bien = int(d_["divipola"].isin(set(poligonos["divipola"])).sum())
            a.cierto(len(d_) == ct[filas_] and cruzan == ct[k_cruzan] and cruzan_bien - cruzan == ct[k_pierde],
                     f"el cero inicial: {archivo} leído como número cruza {ct[k_cruzan]} códigos y pierde {ct[k_pierde]}",
                     f"{cruzan} cruzan, {cruzan_bien} con el código como texto")
        cero = poligonos[poligonos["divipola"].str.startswith("0")]
        a.cierto(sorted(cero["divipola"].str[:2].unique()) == sorted(ct["prefijos_con_cero"]) == ["05", "08"]
                 and sorted(cero["departamento"].unique()) == sorted(ct["departamentos_con_cero"]),
                 "los códigos con cero inicial son los de Antioquia (05) y Atlántico (08)", str(ct["departamentos_con_cero"]))
        a.cierto(ct["ejemplo"]["texto"] == sorted(cero["divipola"])[0] and ct["ejemplo"]["numero"] == int(ct["ejemplo"]["texto"])
                 and ct["ejemplo"]["municipio"] == cero.sort_values("divipola")["municipio"].iloc[0],
                 "el ejemplo del cero inicial (el primer código, su número y su municipio) es el de la capa",
                 ct["ejemplo"]["texto"])
        dd_ = pd.read_csv(ENT / "cap3_departamentos.csv", dtype={"cod_dep": str})
        a.igual(int((~dd_["cod_dep"].astype(int).astype(str).isin(set(dd_["cod_dep"]))).sum()), ct["n_departamentos_con_cero"],
                "cap3_departamentos.csv: los códigos de departamento que pierden el cero al leerse como número")
    except Exception as e_:
        a.cierto(False, "el cero inicial del DIVIPOLA se rehace desde los archivos del extracto", f"{type(e_).__name__}: {str(e_)[:80]}")

    a.titulo("R3 · de dónde sale cada dato: lo que el capítulo copia de procedencia.json")
    PJ = json.loads((PROCESADO / "procedencia.json").read_text(encoding="utf-8"))
    pr = D["fuente"]["procedencia"]
    a.cierto(pr["men"]["licencia"] == PJ["MEN_2024"]["licencia"] == "CC BY-SA 4.0" and pr["men"]["anio"] == PJ["MEN_2024"]["anio"]
             and pr["men"]["recurso"] == PJ["MEN_2024"]["fuente_url"].rsplit("/", 1)[-1]
             and pr["men"]["n"] == PJ["MEN_2024"]["n"], "MEN: año, recurso, licencia y n, los de procedencia.json",
             f"{pr['men']['recurso']} · {pr['men']['licencia']}")
    a.cierto(pr["saber11"]["licencia"] == PJ["SABER11"]["licencia"] == "CC BY-SA 4.0" and pr["saber11"]["periodo"] == PJ["SABER11"]["periodo"] == PERIODO_S11
             and pr["saber11"]["recurso"] == PJ["SABER11"]["recurso"] and pr["saber11"]["n"] == PJ["SABER11"]["n_registros"] == len(s11),
             "ICFES: periodo, recurso, licencia y n, los de procedencia.json y los del crudo", f"{pr['saber11']['recurso']}")
    a.cierto(pr["adm2"]["licencia"] == PJ["ADM2"]["licencia"] == "CC BY 4.0" and pr["adm2"]["n"] == PJ["ADM2"]["n"] == len(mun),
             "geoBoundaries: licencia y n, los de procedencia.json", pr["adm2"]["redistribuidor"][:30])
    # R3 · V-14: el DIVIPOLA oficial, de la fila 1b de FUENTES.md leída aquí por separado, y el guion que lo descarga.
    f1b = [l for l in (RAIZ / "precalculo" / "FUENTES.md").read_text(encoding="utf-8").splitlines() if l.startswith("| 1b |")]
    col = [c.strip() for c in f1b[0].split("|")] if len(f1b) == 1 else []
    m_rec = re.search(r"`([a-z0-9]{4}-[a-z0-9]{4})`", col[3]) if len(col) > 5 else None
    rec = m_rec.group(1) if m_rec else ""
    llave_r = (RAIZ / "precalculo" / "llave_divipola.R").read_text(encoding="utf-8")
    a.cierto(len(f1b) == 1 and "DIVIPOLA oficial" in col[2] and pr["divipola"]["recurso"] == rec != ""
             and pr["divipola"]["licencia"] == col[4] == "CC BY-SA 4.0" and f"**{pr['divipola']['fuente']}**" in col[3]
             and col[3].rstrip(")").endswith(pr["divipola"]["portal"]) and rec in llave_r,
             "DIVIPOLA oficial: entidad, portal, recurso y licencia, los de la fila 1b de FUENTES.md, y el guion que lo descarga usa el mismo recurso",
             f"{pr['divipola']['recurso']} · {pr['divipola']['licencia']}")
    c1 = json.loads((SALIDAS / "cap1_datos.json").read_text(encoding="utf-8"))
    lic_nc = [l for l in c1["ecosistema"]["licencias_datos"] if l["archivo"] == "cap1_nc.gpkg"]
    a.cierto(len(lic_nc) == 1 and lic_nc[0]["paquete"] == "sf", "la licencia de nc es la que el capítulo 1 declara, la del paquete sf",
             lic_nc[0]["licencia"] if lic_nc else "")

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
    a.cierto(ids == ["desercion", "conteo", "tasa", "presencia", "pal_ylorrd", "pal_rdylgn", "des_cambian", "zonas8_5", "zonas8_33",
                     "zonas8_200", "zonas9_real", "zonas9_min", "zonas9_max", "zonas9_arbitraria"],
             "las catorce capas sobre una sola geometría: tres numéricas, la presencia, las dos paletas, los que cambian de clase y las siete zonificaciones",
             str(ids))
    for cp in muni["capas"]:
        a.igual(len(cp["valor"]), 1122, f"capa {cp['id']}: un valor por municipio")
        if cp.get("tipo") == "categoria":
            # Una capa categórica no tiene cortes: sus valores son niveles 1..k, y lo que se cuenta es cada nivel.
            k_ = len(cp["niveles"])
            a.cierto(len(cp["colores"]) == k_ and all(v is None or (isinstance(v, int) and 1 <= v <= k_) for v in cp["valor"]),
                     f"capa {cp['id']}: cada municipio en un nivel declarado, con su color",
                     f"{k_} niveles")
            nulos_ = sum(1 for v in cp["valor"] if v is None)
            a.igual(nulos_, cp.get("n_sin_dato", 0), f"capa {cp['id']}: los sin dato declarados")
            if "tam" in cp:
                a.cierto(cp["tam"] == [sum(1 for v in cp["valor"] if v == j_) for j_ in range(1, k_ + 1)],
                         f"capa {cp['id']}: cuántos municipios hay en cada nivel", str(cp["tam"]))
            continue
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
    a.igual(len(vistas), 6, "la deserción trae los cinco esquemas de R y la partición de Python como vistas")
    # Las vistas son SIEMPRE una lista, nunca un objeto con nombres: dos
    # formas para lo mismo obligarían al navegador a distinguirlas.
    for nom, m0 in (("municipios", muni["capas"][0]), ("nc_esquemas, conteo", _ncc["conteo"]), ("nc_esquemas, tasa", _ncc["tasa"])):
        a.cierto(isinstance(m0.get("vistas"), list),
                 f"{nom}: las vistas van como lista, no como objeto",
                 type(m0.get("vistas")).__name__)
    a.cierto(len({v["estilo"] for v in vistas}) == 6,
             "y los seis estilos son distintos", str([v["estilo"] for v in vistas]))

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
              ("dep_coropleto", "dep_dorling", "dep_cont", "dep_hexbin")}
    a.igual(len(set(cajas7.values())), 1,
            "los cuatro mapas del módulo 7 que se comparan en área comparten caja")
    # El Olson va en SU encuadre (R2 · C3-03): con la caja común, aun con el factor común, ocupa el 3 % del país.
    # Su caja tiene que ser la de su dibujo, no la del país: no más que un 25 % mayor que lo que dibuja.
    def extension(m):
        g = [c for f in m["geom"] for p in f for c in p]
        xs, ys = g[0::2], g[1::2]
        return (max(xs) - min(xs)) * (max(ys) - min(ys))
    def _decod(m):
        """Los vértices de un mapa en sus unidades reales (la caja), desde la geometría publicada."""
        bx = m["caja"]; r_ = max(bx[2] - bx[0], bx[3] - bx[1]); cx_, cy_ = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        puntos = []
        for f in m["geom"]:
            for pp in f:
                ax_ = ay_ = 0
                for i_ in range(0, len(pp), 2):
                    ax_ = pp[i_] if (i_ == 0 or m.get("codificacion") != "delta") else ax_ + pp[i_]
                    ay_ = pp[i_ + 1] if (i_ == 0 or m.get("codificacion") != "delta") else ay_ + pp[i_ + 1]
                    puntos.append((cx_ - r_ / 2 + ax_ / m["q"] * r_, cy_ - r_ / 2 + ay_ / m["q"] * r_))
        return puntos
    bo = M["dep_ncont"]["caja"]; po = np.array(_decod(M["dep_ncont"]))
    anch_o, alto_o = po[:, 0].max() - po[:, 0].min(), po[:, 1].max() - po[:, 1].min()
    a.cierto(max(bo[2] - bo[0], bo[3] - bo[1]) < 1.25 * max(anch_o, alto_o) and po[:, 0].min() > bo[0] and po[:, 0].max() < bo[2]
             and po[:, 1].min() > bo[1] and po[:, 1].max() < bo[3],
             "el Olson se dibuja en su encuadre: su caja encierra el dibujo con un margen corto",
             f"caja {max(bo[2] - bo[0], bo[3] - bo[1]):.0f}, dibujo {max(anch_o, alto_o):.0f}")

    a.igual(M["nc_esquemas"]["n"], 100, "el mapa de nc trae los 100 condados")
    a.cierto(list(_ncc) == ["conteo", "tasa", "cambian"], "con tres capas: el conteo, la tasa y quiénes cambian", str(list(_ncc)))
    def _vl(capa):
        """Las vistas de una capa, o [] si no llegan como lista de objetos (la comprobación de arriba ya lo dice)."""
        vv_ = capa.get("vistas")
        return vv_ if isinstance(vv_, list) and all(isinstance(x_, dict) for x_ in vv_) else []
    a.cierto(all(len(_vl(_ncc[k_])) == 6 for k_ in ("conteo", "tasa"))
             and [v["estilo"] for v in _vl(_ncc["conteo"])] == [v["estilo"] for v in _vl(_ncc["tasa"])]
             and [v["estilo"] for v in _vl(_ncc["conteo"])][-1:] == ["quantile_python"],
             "y el conteo y la tasa, sus cinco esquemas de R y la partición de Python")
    # El presupuesto del capítulo se mide en KB COMPACTOS, los de `geo_escribe` (sin espacios tras las comas): con los
    # espacios que añade `json.dumps` por defecto la misma carga pesa un 28 % más y la cifra no sería la del archivo.
    kb_compacto = sum(len(json.dumps(m_, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) for k_, m_ in M.items()) / 1024
    a.cierto(kb_compacto <= 260, "los mapas caben en el presupuesto declarado del capítulo (KB compactos, como `geo_escribe`)",
             f"{kb_compacto:.1f} KB de 260")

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
    a.titulo("R2 · las figuras nuevas, rehechas aquí")
    # --- Módulo 2 · el embudo: un punto por municipio, la banda de cada quinto, y cuántos quedan fuera.
    EM = D["m2"]["embudo"]
    centro_e = float((agr["size"] * agr["mean"]).sum() / agr["size"].sum())
    a.igual(centro_e, EM["centro"], "embudo: el centro es la media de los estudiantes", tol=1e-6)
    par_py = sorted(zip(agr["size"].astype(int).tolist(), [float(x) for x in agr["mean"]]))
    par_r = sorted(zip(EM["n"], EM["punt"]))
    a.cierto(len(par_py) == len(par_r) and all(p_[0] == q_[0] and abs(p_[1] - q_[1]) < 1.5e-3 for p_, q_ in zip(par_py, par_r)),
             "embudo: un punto por municipio, con su n y su puntaje medio", f"{len(par_r)} puntos")
    qs_ = T["quintiles"]
    for b_, q_ in zip(EM["banda"], qs_):
        nb_ = np.array(b_["n"], dtype=float)
        a.cierto(abs(b_["sd_dentro"] - q_["sd_dentro"]) < 1e-6 and int(nb_[0]) == q_["n_min"] and int(nb_[-1]) == q_["n_max"]
                 and bool(np.all(np.diff(nb_) > 0))
                 and bool(np.allclose(b_["lo"], centro_e - 2 * q_["sd_dentro"] / np.sqrt(nb_), atol=2e-8))
                 and bool(np.allclose(b_["hi"], centro_e + 2 * q_["sd_dentro"] / np.sqrt(nb_), atol=2e-8)),
                 f"embudo, quinto {b_['quintil']}: la banda es la media ± 2 errores con la desviación del quinto",
                 f"de {q_['n_min']} a {q_['n_max']}")
    def _sd_q(nn):
        for q_ in qs_:
            if q_["n_min"] <= nn <= q_["n_max"]:
                return q_["sd_dentro"]
        return qs_[-1]["sd_dentro"]
    z_ = np.array([(m_ - centro_e) / (_sd_q(nn) / math.sqrt(nn)) for nn, m_ in zip(agr["size"], agr["mean"])])
    ar_, ab_ = int((z_ > 2).sum()), int((z_ < -2).sum())
    a.cierto(abs(ar_ - EM["fuera_n"]["arriba"]) <= 6 and abs(ab_ - EM["fuera_n"]["abajo"]) <= 6
             and EM["fuera_n"]["arriba"] + EM["fuera_n"]["abajo"] + EM["fuera_n"]["dentro"] == len(agr),
             "embudo: los municipios fuera de la banda, por arriba y por abajo",
             f"py {ar_} y {ab_} · R {EM['fuera_n']['arriba']} y {EM['fuera_n']['abajo']}")
    a.igual(100 * (ar_ + ab_) / len(agr), EM["fuera_pct"], "embudo: el porcentaje fuera", tol=0.5)
    a.cierto(EM["fuera_total"] == EM["fuera_n"]["arriba"] + EM["fuera_n"]["abajo"],
             "embudo: los de fuera son los de arriba más los de abajo", f"{EM['fuera_total']}")
    ext_py = sorted([(int(r_["size"]), round(float(r_["mean"]), 3)) for _, r_ in agr.sort_values("mean", ascending=False).head(10).iterrows()]
                    + [(int(r_["size"]), round(float(r_["mean"]), 3)) for _, r_ in agr.sort_values("mean").head(10).iterrows()])
    ext_r = sorted((x_["n"], round(x_["punt"], 3)) for x_ in EM["extremos"])
    a.cierto(ext_py == ext_r and [x_["lado"] for x_ in EM["extremos"]].count("alto") == 10,
             "embudo: los diez puntajes más altos y los diez más bajos, con su n")
    # LA AFIRMACIÓN DEL EMBUDO (R2 · V-01): los puntos NO se cierran hacia la derecha: su desviación es casi la misma en
    # los cinco quintos de tamaño, y es la BANDA la que se cierra (el error de muestreo cae con la raíz de n).
    sds_q = [q_["sd"] for q_ in qs_]
    a.cierto(max(sds_q) < 1.15 * min(sds_q) and qs_[0]["ee"] > 4 * qs_[-1]["ee"]
             and EM["fuera_pct_por_quintil"][0] < EM["fuera_pct_por_quintil"][-1],
             "embudo: los puntos no se cierran hacia la derecha (misma desviación en los cinco quintos); la que se cierra es la banda",
             f"desviación de {min(sds_q):.2f} a {max(sds_q):.2f} · error de {qs_[0]['ee']:.2f} a {qs_[-1]['ee']:.2f}")
    # Y los nombres, escritos como los escribe el capítulo: con su tilde, igual en el embudo, los diez y el mapa.
    et_mapa = {_ascii(x_): x_ for x_ in M["municipios"]["etiquetas"]}
    nom_rotulados = ([x_["municipio"] for x_ in EM["extremos"]] + [x_["municipio"] for x_ in D["m2"]["top10_conteo"]]
                     + [x_["municipio"] for x_ in D["m2"]["top10_tasa"]])
    a.cierto(all(et_mapa.get(_ascii(nm_), nm_) == nm_ for nm_ in nom_rotulados),
             "los nombres del embudo se escriben como en el mapa (con su tilde)",
             ", ".join(nm_ for nm_ in nom_rotulados if et_mapa.get(_ascii(nm_), nm_) != nm_) or "todos")

    # --- Módulo 3 · R y Python lado a lado, el dato y su tasa
    PY3, TS3, CM3 = D["m3"]["python"], D["m3"]["tasa"], D["m3"]["condado_mayor"]
    cq_ = np.array(esq["quantile"]["cortes"])
    cl_r_, cl_p_ = np.searchsorted(cq_[1:-1], sid, side="right"), mc.Quantiles(sid, k=5).yb
    a.cierto(PY3["tam"] == np.bincount(cl_p_, minlength=5).tolist() and PY3["tam_r"] == list(esq["quantile"]["tam"]),
             "SID74: los tamaños de clase de R y de Python, recontados")
    a.cierto(int((cl_r_ != cl_p_).sum()) == PY3["n_cambian"] == D["m3"]["n_empatados"]
             and bool(np.all((cl_r_ - cl_p_)[cl_r_ != cl_p_] == 1)),
             "SID74: cambian de clase los empatados en un corte, y R los sube una clase",
             f"{int((cl_r_ != cl_p_).sum())} de {len(sid)}")
    a.cierto(int((cl_r_ == cl_p_).sum()) == PY3["n_iguales"],
             "SID74: los condados que no cambian de clase entre R y Python", f"{PY3['n_iguales']}")
    vt3_ = {v_["estilo"]: v_ for v_ in {c_["id"]: c_ for c_ in M["nc_esquemas"]["capas"]}["tasa"]["vistas"]}
    top3_ = {e_: sum(k_ == max(v_["clase"]) for k_ in v_["clase"]) for e_, v_ in vt3_.items()}
    a.cierto({o_["estilo"]: (o_["n"], o_["n_sin_nombrar"]) for o_ in TS3["oscura"]}
             == {e_: (k_, max(k_ - 3, 0)) for e_, k_ in top3_.items()},
             "tasa de Carolina del Norte: los condados de la clase más alta de cada vista, y los que no se nombran",
             str(top3_))
    for cc_ in PY3["cambian_por_corte"]:
        a.cierto(int((sid == cc_["corte"]).sum()) == cc_["n"]
                 and set((cl_r_ + 1)[sid == cc_["corte"]]) == {cc_["de_clase_r"]}
                 and set((cl_p_ + 1)[sid == cc_["corte"]]) == {cc_["a_clase_python"]},
                 f"SID74: los {cc_['n']} condados empatados en {cc_['corte']}, de la clase de R a la de Python")
    bir_ = nc["bir74"].to_numpy(dtype=float)
    tasa_ = sid / bir_ * 1000
    ct_ = np.quantile(tasa_, np.linspace(0, 1, 6))
    clt_i, clt_d = np.searchsorted(ct_[1:-1], tasa_, side="right"), np.searchsorted(ct_[1:-1], tasa_, side="left")
    a.cierto(int(sum((tasa_ == c_).sum() for c_ in ct_[1:-1])) == TS3["n_empatados"] == 0
             and int((clt_i != clt_d).sum()) == TS3["n_cambian"] == 0
             and bool(np.array_equal(mc.Quantiles(tasa_, k=5).yb, clt_d))
             and np.bincount(clt_i, minlength=5).tolist() == TS3["tam"] == [20] * 5
             and bool(np.allclose(TS3["cortes"], ct_, atol=1e-6)),
             "la tasa por mil nacimientos: ningún empate en los cortes, y R y Python dan la misma partición",
             f"{TS3['tam']}")
    a.cierto(abs(TS3["max"] - float(tasa_.max())) < 1e-6 and abs(TS3["min"] - float(tasa_.min())) < 1e-6,
             "la tasa: su mínimo y su máximo")
    imax_ = int(np.argmax(sid))
    a.cierto(nc["condado"][imax_] == CM3["nombre"] and int(sid[imax_]) == CM3["sid"] and int(bir_[imax_]) == CM3["nacimientos"]
             and int(np.argmax(bir_)) == imax_,
             "el condado con más muertes súbitas es también el de más nacimientos", f"{CM3['nombre']}")
    from scipy.stats import spearmanr as _sp3
    a.igual(float(_sp3(sid, bir_).statistic), CM3["rho_sid_nacimientos"], "y la rho de Spearman entre muertes y nacimientos", tol=1e-6)
    # el mapa de Carolina del Norte, capa a capa
    ncm_ = {c_["id"]: c_ for c_ in M["nc_esquemas"]["capas"]}
    a.cierto(ncm_["conteo"]["valor"] == sid.tolist() and bool(np.allclose(ncm_["tasa"]["valor"], tasa_, atol=1e-6)),
             "el mapa de nc: el conteo y la tasa son los del CSV")
    vp_c, vp_t = (_vl(ncm_["conteo"]) or [{}])[-1], (_vl(ncm_["tasa"]) or [{}])[-1]
    a.cierto(vp_c.get("clase") == (cl_p_ + 1).tolist() and vp_t.get("clase") == (clt_d + 1).tolist()
             and vp_c.get("cierre") == vp_t.get("cierre") == "derecha",
             "el mapa de nc: la vista de Python es la de mapclassify, en el conteo y en la tasa")
    cb_ = ncm_["cambian"]
    a.cierto(cb_["valor"] == [1 + int(x_) for x_ in (cl_r_ != cl_p_)] and cb_["tam"] == [100 - PY3["n_cambian"], PY3["n_cambian"]],
             "el mapa de nc: quiénes cambian entre R y Python")
    def _rot_ent(cortes, val, cierre):
        c_ = list(cortes); c_[0] = max(c_[0], min(val)); c_[-1] = min(c_[-1], max(val)); n_ = len(c_) - 1; out_ = []
        for i_ in range(n_):
            if cierre == "izquierda":
                lo_ = c_[0] if i_ == 0 else math.ceil(c_[i_] - 1e-9)
                hi_ = c_[-1] if i_ == n_ - 1 else math.ceil(c_[i_ + 1] - 1e-9) - 1
            else:
                lo_ = c_[0] if i_ == 0 else math.floor(c_[i_] + 1e-9) + 1
                hi_ = math.floor(c_[i_ + 1] + 1e-9)
            out_.append(f"{int(lo_)}" if lo_ == hi_ else f"{int(lo_)} – {int(hi_)}")
        return out_
    for v_ in _vl(ncm_["conteo"]):
        if "rotulos" in v_:
            a.cierto(v_["rotulos"] == _rot_ent(v_["cortes"], sid.tolist(), v_.get("cierre", "izquierda")),
                     f"los rótulos de clase del conteo, {v_['estilo']}: enteros, con el lado que cierra cada programa",
                     " | ".join(v_["rotulos"]))
    # el mapa del módulo 6: la deserción con el lado que cierra ggplot2 y GeoPandas
    DP6 = D["m6"]["desercion_py"]
    qd_ = mc.Quantiles(des, k=5)
    cdq_ = np.quantile(des, np.linspace(0, 1, 6))
    cr_des_ = np.searchsorted(cdq_[1:-1], des, side="right")
    a.cierto(DP6["tam_python"] == np.bincount(qd_.yb, minlength=5).tolist() == D["m6"]["ggplot2_cuantiles"]["tam"]
             and DP6["tam_tmap"] == np.bincount(cr_des_, minlength=5).tolist()
             and DP6["n_cambian"] == int((cr_des_ != qd_.yb).sum()) and DP6["n_con_dato"] == len(des)
             and DP6["n_iguales"] == int((cr_des_ == qd_.yb).sum()),
             "la deserción: tmap y ggplot2/GeoPandas, los tamaños de clase y cuántos municipios cambian",
             f"{DP6['tam_tmap']} · {DP6['tam_python']} · {DP6['n_cambian']} cambian")

    # LOS QUE CAMBIAN, uno por uno (R2 · V-13): la tercera vista del mapa y la lista que la descripción nombra se rehacen aquí
    # desde la deserción de cada municipio y los cortes de cuantiles, con los dos cierres.
    cap_d_ = {c_["id"]: c_ for c_ in M["municipios"]["capas"]}
    val_d_ = cap_d_["desercion"]["valor"]
    fil_d_ = [i_ for i_, v_ in enumerate(val_d_) if v_ is not None]
    vv_ = np.array([val_d_[i_] for i_ in fil_d_])
    cl_t_ = np.searchsorted(cdq_[1:-1], vv_, side="right"); cl_p_d_ = np.searchsorted(cdq_[1:-1], vv_, side="left")
    cam_ = [fil_d_[i_] for i_ in np.flatnonzero(cl_t_ != cl_p_d_)]
    dc_ = cap_d_["des_cambian"]
    a.cierto(dc_["tam"] == [len(fil_d_) - len(cam_), len(cam_)] == [DP6["n_con_dato"] - DP6["n_cambian"], DP6["n_cambian"]]
             and [i_ for i_, v_ in enumerate(dc_["valor"]) if v_ == 2] == cam_,
             "el mapa «quiénes cambian» de la deserción: son los que cambian de clase entre los dos cierres, rehechos aquí",
             f"{len(cam_)} de {len(fil_d_)}")
    pub_c_ = sorted((_ascii(x_["municipio"]), _ascii(x_["depto"]), round(x_["valor"], 2), x_["clase_tmap"], x_["clase_python"]) for x_ in DP6["cambian"])
    mio_c_ = sorted((_ascii(g_mun[i_]), _ascii(g_dep[i_]), round(val_d_[i_], 2), int(cl_t_[fil_d_.index(i_)]) + 1, int(cl_p_d_[fil_d_.index(i_)]) + 1) for i_ in cam_)
    a.cierto(pub_c_ == mio_c_, "y los nombres, el departamento, el valor y las dos clases de cada uno son los que la descripción nombra",
             ", ".join(x_[0] for x_ in mio_c_))
    a.cierto(all(x_["clase_tmap"] == x_["clase_python"] + 1 for x_ in DP6["cambian"]),
             "los que cambian caen una clase más arriba con el cierre por la izquierda (tmap) que con el cierre por la derecha")
    # El corte que NO cambia a nadie: el de classInt trae ruido de coma flotante (3.61 + 1e-15), y los dos que valen 3.61 caen
    # en la clase de abajo con los dos cierres. Se cuenta cuántos datos hay a menos de 1e-9 de un corte y cuántos valen exactamente
    # lo que un corte; la diferencia son los que NO cambian.
    EMP = DP6["empates"]
    cortes_ex_ = [float(c_["corte_completo"]) for c_ in EMP["cortes"]]
    cerca_ = [int((np.abs(vv_ - c_) <= 1e-9).sum()) for c_ in (c_["corte"] for c_ in EMP["cortes"])]
    a.cierto(cerca_ == [c_["n_en_el_corte"] for c_ in EMP["cortes"]] and sum(cerca_) == EMP["n_en_un_corte"]
             and EMP["n_exactos"] == DP6["n_cambian"] and EMP["n_en_un_corte"] - EMP["n_exactos"] == EMP["n_por_ruido"] > 0
             and all(abs(float(c_["corte_completo"]) - c_["corte"]) < 1e-9 for c_ in EMP["cortes"])
             and sum(c_["n_exactos"] for c_ in EMP["cortes"]) == EMP["n_exactos"],
             "los empates en un corte: cuántos datos hay pegados a cada corte, y cuántos de ellos cambian (los exactos) y cuántos no (el ruido)",
             f"{EMP['n_en_un_corte']} en un corte · {EMP['n_exactos']} exactos · {EMP['n_por_ruido']} por ruido")

    # --- Módulo 5 · el gris de cada paleta, desde la L* de sus colores
    def _gris_hex(h_):
        L_ = srgb_a_lab([h_])[0][0]
        Y_ = ((L_ + 16) / 116) ** 3 if L_ > 8 else L_ / 903.3
        v_ = 12.92 * Y_ if Y_ <= 0.0031308 else 1.055 * Y_ ** (1 / 2.4) - 0.055
        return round(255 * min(1, max(0, v_)))
    for p_ in D["m5"]["paletas"]:
        pub_ = [int(c_[1:3], 16) for c_ in p_["gris"]["colores"]]
        mio_ = [_gris_hex(c_) for c_ in p_["colores"]]
        a.cierto(len(pub_) == len(mio_) and all(abs(x_ - y_) <= 2 for x_, y_ in zip(pub_, mio_))
                 and all(c_[1:3] == c_[3:5] == c_[5:7] for c_ in p_["gris"]["colores"]),
                 f"{p_['id']}: los grises publicados son la luminosidad de sus colores, sin croma", f"{pub_} · {mio_}")

    # --- Módulo 7 · el Olson a un factor común, los nombres y las leyendas de tamaño
    OL = D["m7"]["olson"]
    def _rasgos(m):
        bx = m["caja"]; r_ = max(bx[2] - bx[0], bx[3] - bx[1]); cx_, cy_ = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        out_ = []
        for f_ in m["geom"]:
            pts_ = []
            for pp_ in f_:
                ax_ = ay_ = 0
                for i_ in range(0, len(pp_), 2):
                    ax_ = pp_[i_] if (i_ == 0 or m.get("codificacion") != "delta") else ax_ + pp_[i_]
                    ay_ = pp_[i_ + 1] if (i_ == 0 or m.get("codificacion") != "delta") else ay_ + pp_[i_ + 1]
                    pts_.append((cx_ - r_ / 2 + ax_ / m["q"] * r_, cy_ - r_ / 2 + ay_ / m["q"] * r_))
            out_.append(np.array(pts_))
        return out_
    def _area_real(m):
        bx = m["caja"]; r_ = max(bx[2] - bx[0], bx[3] - bx[1])
        return sum(_areas(m)) * (r_ / m["q"]) ** 2
    pct_p = 100 * _area_real(M["dep_ncont"]) / _area_real(M["dep_coropleto"])
    a.cierto(OL["factor"] > 1 and abs(pct_p - OL["area_pct_pais"]) < 0.06 * OL["area_pct_pais"]
             and OL["area_pct_pais"] > 2 * OL["area_pct_pais_sin_factor"] and OL["corr"] > 0.999999
             and abs(OL["corr"] - D["m7"]["cartogramas"][0]["corr"]) < 1e-9,
             "el Olson: el factor común, y el área que ocupa frente al país, desde su geometría publicada",
             f"factor {OL['factor']} · {pct_p:.2f} % publicado {OL['area_pct_pais']:.2f} %")
    # Multiplicar todos los lados por f multiplica el área por f²: el factor publicado es el que lleva el área de Bogotá-como-
    # referencia a la del mapa. (Sin esto, un factor falso con el área bien publicada pasaba.)
    a.cierto(abs(OL["area_pct_pais"] / OL["area_pct_pais_sin_factor"] - OL["factor"] ** 2) < 0.002 * OL["factor"] ** 2,
             "el Olson: el área sube con el factor al cuadrado",
             f"{OL['area_pct_pais'] / OL['area_pct_pais_sin_factor']:.4f} frente a {OL['factor'] ** 2:.4f}")
    # QUÉ PARES SE SOLAPAN EN EL OLSON PUBLICADO (R2 · V-02, V-16 b). El capítulo dice «el mayor factor con el que no se
    # solapa ningún par de departamentos, salvo Bogotá y Cundinamarca»: aquí se cuentan los pares que de verdad se pisan en la
    # geometría publicada, y han de ser esos dos y solo esos.
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    def _poligonos(m):
        out_ = []
        for rasgo in m["geom"]:
            ps_ = []
            for parte in rasgo:
                xs_, ys_, ax_, ay_ = [], [], 0, 0
                for i_ in range(0, len(parte), 2):
                    ax_ = parte[i_] if (i_ == 0 or m.get("codificacion") != "delta") else ax_ + parte[i_]
                    ay_ = parte[i_ + 1] if (i_ == 0 or m.get("codificacion") != "delta") else ay_ + parte[i_ + 1]
                    xs_.append(ax_); ys_.append(ay_)
                if len(xs_) >= 3:
                    ps_.append(Polygon(zip(xs_, ys_)).buffer(0))
            out_.append(unary_union(ps_))
        return out_
    pol_o_ = _poligonos(M["dep_ncont"]); et_o_ = M["dep_ncont"]["etiquetas"]
    pisan_ = []
    for i_ in range(len(pol_o_)):
        for j_ in range(i_ + 1, len(pol_o_)):
            inter_ = pol_o_[i_].intersection(pol_o_[j_]).area
            if inter_ > 0.01 * min(pol_o_[i_].area, pol_o_[j_].area):
                pisan_.append((et_o_[i_], et_o_[j_]))
    a.cierto(len(pisan_) == 1 and sorted(pisan_[0]) == sorted(OL["par_solapado"]) == ["Bogotá, D.C.", "Cundinamarca"],
             "el Olson: los pares de departamentos que se solapan, en la geometría publicada, son exactamente Bogotá y Cundinamarca",
             " · ".join(f"{x_} y {y_}" for x_, y_ in pisan_) or "ninguno")
    top6_ = [nom7[i_] for i_ in np.argsort(-np.array(est), kind="stable")[:6]]
    for k_ in ("dep_ncont", "dep_dorling", "dep_cont"):
        m_ = M[k_]; sp_ = next(x_ for x_ in m_["superpuestos"] if x_["id"] == "nombres")
        a.cierto(sp_["modo"] == "rotulo" and sp_["n"] == 6 == len(sp_["textos"]) == len(sp_["pts"]) // 2
                 and sp_["textos"] == [x_.replace(", D.C.", "") for x_ in top6_],
                 f"{k_}: los seis nombres son los de los seis departamentos con más estudiantes", ", ".join(sp_["textos"]))
        rs_ = _rasgos(m_); bx_ = m_["caja"]; r0_ = max(bx_[2] - bx_[0], bx_[3] - bx_[1]); cx0_, cy0_ = (bx_[0] + bx_[2]) / 2, (bx_[1] + bx_[3]) / 2
        dentro_ = 0
        for j_, nm_ in enumerate(top6_):
            pa_ = rs_[m_["etiquetas"].index(nm_)]
            xr_ = cx0_ - r0_ / 2 + sp_["pts"][2 * j_] / m_["q"] * r0_
            yr_ = cy0_ - r0_ / 2 + sp_["pts"][2 * j_ + 1] / m_["q"] * r0_
            mg_ = 0.05 * max(pa_[:, 0].max() - pa_[:, 0].min(), pa_[:, 1].max() - pa_[:, 1].min())
            dentro_ += int(pa_[:, 0].min() - mg_ <= xr_ <= pa_[:, 0].max() + mg_ and pa_[:, 1].min() - mg_ <= yr_ <= pa_[:, 1].max() + mg_)
        a.igual(dentro_, 6, f"{k_}: cada nombre cae sobre su departamento")
    # LOS COLORES QUE UNA DESCRIPCIÓN NOMBRA son los que su capa pinta (R2 · V-06, V-16 d): el marrón de la presencia pasó a naranja y la
    # descripción siguió diciendo «café». El ensamblador nombra cada color desde su hex; aquí se fija a qué color corresponde cada
    # nombre, para que cambiar la capa sin cambiar la descripción —o al revés— no pase.
    NOMBRE_COLOR = {"naranja": "#FF6600", "verde": "#1a7358", "gris verdoso": "#c7d8d0"}
    a.cierto(cap_d_["presencia"]["colores"] == [NOMBRE_COLOR["naranja"], NOMBRE_COLOR["verde"]]
             and cap_d_["des_cambian"]["colores"] == [NOMBRE_COLOR["gris verdoso"], NOMBRE_COLOR["naranja"]]
             and M["nc_esquemas"]["capas"][2]["colores"] == [NOMBRE_COLOR["gris verdoso"], NOMBRE_COLOR["naranja"]],
             "los colores que las descripciones nombran: la presencia, naranja los que no aportan y verde los demás; quiénes cambian, naranja los que cambian y gris verdoso el resto",
             f"{cap_d_['presencia']['colores']} · {cap_d_['des_cambian']['colores']}")
    # Los rótulos de clase de los conteos por departamento no repiten el extremo en dos clases, y cada valor cae dentro del
    # rótulo de su clase (R2 · V-15); el hexbin dice qué lado cierra cada una, y su rótulo contiene a todos sus hexágonos.
    for k_ in ("dep_coropleto", "dep_ncont", "dep_dorling", "dep_cont"):
        rt_ = [x_.replace("\u202f", "") for x_ in M[k_]["rotulos"]]
        a.cierto(rt_ == _rot_ent(M[k_]["cortes"], est, "izquierda"),
                 f"{k_}: los rótulos de clase son enteros, sin repetir el corte en dos clases", " | ".join(rt_))
    hx_ = M["dep_hexbin"]
    def _pr_(l_):
        # Un rótulo que no es «[a, b)» o «[a, b]» no hace morir al auditor: cuenta como hexágono fuera (nan no cumple ninguna desigualdad).
        try:
            a_, b_ = l_.replace("\u202f", "")[1:-1].split(", ")
            return float(a_), float(b_)
        except ValueError:
            return float("nan"), float("nan")
    cl_hx_ = [None if x_ is None else min(int(np.searchsorted(hx_["cortes"], x_, side="right")) - 1, len(hx_["cortes"]) - 2) for x_ in hx_["valor"]]
    mal_hx_ = 0
    for x_, k_ in zip(hx_["valor"], cl_hx_):
        if x_ is None:
            continue
        lo_h_, hi_h_ = _pr_(hx_["rotulos"][k_])
        mal_hx_ += int(not (lo_h_ <= x_ < hi_h_ if k_ < len(hx_["rotulos"]) - 1 else lo_h_ <= x_ <= hi_h_))
    a.cierto(mal_hx_ == 0 and all(l_.startswith("[") for l_ in hx_["rotulos"])
             and [l_[-1] for l_ in hx_["rotulos"]] == [")"] * (len(hx_["rotulos"]) - 1) + ["]"],
             "hexbin: «[a, b)» por clase, la última «[a, b]», y cada hexágono cae dentro del rótulo de su clase",
             f"{mal_hx_} fuera · " + " | ".join(hx_["rotulos"]))
    supc = {s_["id"]: s_ for s_ in M["dep_coropleto"]["superpuestos"]}
    a.cierto(supc["simbolos"]["referencias"] == D["m7"]["simbolos"]["referencias"] == [10000, 50000, 100000]
             and max(est) > max(supc["simbolos"]["referencias"]) and min(supc["simbolos"]["referencias"]) < max(est),
             "los símbolos proporcionales: los tres círculos de referencia caben en el rango del dato")
    pp_ = supc["densidad"]["por_punto"]
    a.cierto(pp_ == D["m7"]["dot_density"]["por_punto"] > 0
             and abs(supc["densidad"]["n"] - sum(round(e_ / pp_) for e_ in est)) <= len(est),
             "el dot density: «1 punto = N estudiantes» es el N con que R sembró los puntos", f"{pp_}")

    # --- Módulos 8 y 9 · las bandas, las zonificaciones dibujadas y sus r, rehechas desde los colores
    for cv_ in D["m8"]["curva"] + D["m8"]["curva_30"]:
        a.cierto(abs(cv_["lo_sd"] - (cv_["media"] - 2 * cv_["sd"])) < 2e-9 and abs(cv_["hi_sd"] - (cv_["media"] + 2 * cv_["sd"])) < 2e-9
                 and cv_["lo_sd"] < cv_["lo"] < cv_["hi"] < cv_["hi_sd"],
                 f"curva de {cv_['zonas']} zonas: la banda ancha es la media ± 2 desviaciones, y encierra a la del error")
    MZ = D["m8"]["mecanismo"]
    a.igual(MZ["azar"]["r_entre"], D["m8"]["mecanismo"]["azar"]["r_media"], "el azar: r entre medias, la misma cifra con los dos nombres", tol=1e-9)
    a.igual(MZ["azar"]["r_entre"] / D["m8"]["r_individuo"], MZ["azar"]["factor"], "el azar: su factor, r_entre sobre r_individuo", tol=1e-6)
    cap_ = {c_["id"]: c_ for c_ in M["municipios"]["capas"]}
    def _zona_de(valor):
        """Las zonas de una partición CONTIGUA, desde los colores: dos vecinas nunca comparten color, así que cada
        componente conexa de un color es una zona."""
        z_ = np.full(len(valor), -1); k_ = 0
        for i0_ in range(len(valor)):
            if valor[i0_] is None or z_[i0_] >= 0:
                continue
            z_[i0_] = k_; pila_ = [i0_]
            while pila_:
                i_ = pila_.pop()
                for j_ in vec[i_]:
                    if z_[j_] < 0 and valor[j_] == valor[i0_]:
                        z_[j_] = k_; pila_.append(j_)
            k_ += 1
        return z_, k_
    def _r_zonas(valor):
        z_, k_ = _zona_de(valor)
        zz_ = np.full(len(pmm), -1); zz_[sitio[sitio >= 0]] = z_[sitio >= 0]
        return mide(zz_)[0], k_
    casos_ = [(f"zonas8_{z_['zonas']}", z_["r"], z_["zonas"], z_["n_sin_zona"]) for z_ in D["m8"]["mapa_zonas"]] + \
             [(f"zonas9_{z_['id']}", z_["r"], z_["zonas"], z_["n_sin_zona"]) for z_ in D["m9"]["mapa_zonas"]]
    for id_, r_pub_, zonas_, sin_ in casos_:
        cp_z = cap_[id_]
        a.cierto(cp_z.get("sin_clases") is True and cp_z["tipo"] == "categoria" and len(cp_z["niveles"]) == len(cp_z["colores"]) == 7,
                 f"{id_}: una capa categórica de siete colores, sin clases que listar")
        a.igual(sum(1 for v_ in cp_z["valor"] if v_ is None), sin_, f"{id_}: los municipios sin zona")
        # Y QUIÉNES son, que es lo que la leyenda y la descripción dicen: las islas en las contiguas, los municipios
        # sin un solo estudiante en la arbitraria.
        quienes_ = sorted(i_ for i_, v_ in enumerate(cp_z["valor"]) if v_ is None)
        if id_ == "zonas9_arbitraria":
            a.cierto(quienes_ == sin, f"{id_}: los que quedan sin zona son los municipios sin estudiantes", f"{len(quienes_)}")
        else:
            a.cierto(all(_ascii(g_mun[i_]) in ("San Andres", "Providencia") for i_ in quienes_),
                     f"{id_}: los que quedan sin zona son las islas de San Andrés y Providencia",
                     ", ".join(g_mun[i_] for i_ in quienes_) or "ninguno")
        # LA ZONA DE CADA MUNICIPIO es un dato publicado (R2 · V-04, V-16): con ella se rehace la correlación de TODAS las
        # particiones, también la arbitraria (antes saltada con un `continue`), y se cuenta lo que dicen la leyenda y la lectura.
        zb_ = cp_z["zona"]
        a.cierto(len(zb_) == 1122 and [v_ is None for v_ in zb_] == [v_ is None for v_ in cp_z["valor"]],
                 f"{id_}: hay zona exactamente donde hay color")
        zi_ = np.array([-1 if v_ is None else v_ - 1 for v_ in zb_])
        K_ = int(zi_.max()) + 1
        a.cierto(K_ == zonas_ and cp_z["tam_zona"] == np.bincount(zi_[zi_ >= 0], minlength=K_).tolist()
                 and sum(cp_z["tam_zona"]) == 1122 - sin_,
                 f"{id_}: {zonas_} zonas y cuántos municipios tiene cada una (lo que dice la lectura al señalar)",
                 f"de {min(cp_z['tam_zona'])} a {max(cp_z['tam_zona'])} municipios")
        zz_p_ = np.full(len(pmm), -1); zz_p_[sitio[sitio >= 0]] = zi_[sitio >= 0]
        r_zona_ = mide(zz_p_)[0]
        a.cierto(abs(r_zona_ - r_pub_) < 1e-6,
                 f"{id_}: la correlación de la partición, rehecha desde la zona de cada municipio (también la arbitraria)",
                 f"r = {r_zona_:.5f} · publicada {r_pub_:.5f}")
        # Cada zona lleva UN color, y cuántos colores usa la partición es lo que la leyenda dice: el color se repite en
        # zonas que no se tocan (menos colores que zonas), y solo en la arbitraria dos zonas vecinas pueden compartirlo.
        col_de_ = {}
        for zv_, cv_ in zip(zb_, cp_z["valor"]):
            if zv_ is not None:
                col_de_.setdefault(zv_, set()).add(cv_)
        usados_ = len({c_ for s_ in col_de_.values() for c_ in s_})
        a.cierto(all(len(s_) == 1 for s_ in col_de_.values()) and usados_ <= 7 and usados_ < zonas_,
                 f"{id_}: cada zona lleva un solo color, y la partición usa menos colores que zonas (el color se repite, como dice la leyenda)",
                 f"{usados_} colores para {zonas_} zonas")
        comparten_ = sum(1 for i_ in range(len(vec)) for j_ in vec[i_] if i_ < j_ and zb_[i_] is not None and zb_[j_] is not None
                         and zb_[i_] != zb_[j_] and cp_z["valor"][i_] == cp_z["valor"][j_])
        if id_ == "zonas9_arbitraria":
            a.cierto(comparten_ > 0 and usados_ == 7,
                     f"{id_}: siete colores repartidos entre las {zonas_} zonas, y las vecinas pueden compartir color (como dice la leyenda)",
                     f"{comparten_} pares de municipios vecinos de zonas distintas con el mismo color")
            continue    # sin contigüidad: no hay manchas que contar
        a.igual(comparten_, 0, f"{id_}: dos zonas vecinas nunca comparten color")
        if id_ != "zonas9_real":
            a.igual(_zona_de(list(zb_))[1], zonas_, f"{id_}: cada zona es una sola mancha (contigua)")
        if id_ == "zonas9_real":
            # Los departamentos reales no son «componentes de un color»: San Andrés y Providencia, dos municipios sin
            # frontera entre sí, forman un solo departamento. La zona es el prefijo del código, y lo que se comprueba
            # del mapa es que cada departamento lleva un solo color.
            zd_ = pd.factorize(pd.Series([c_[:2] for c_ in cods]))[0]
            col_por_dep = {}
            for i_, v_ in enumerate(cp_z["valor"]):
                if v_ is not None:
                    col_por_dep.setdefault(int(zd_[i_]), set()).add(v_)
            zz_ = np.full(len(pmm), -1); zz_[sitio[sitio >= 0]] = zd_[sitio >= 0]
            r_py_, k_py_ = mide(zz_)[0], (len(col_por_dep) if all(len(c_) == 1 for c_ in col_por_dep.values()) else -1)
            # La zona publicada de cada municipio es su departamento, y cada zona se llama como él (la lectura al señalar lo dice).
            nm_z_ = cp_z["zona_nombres"]
            a.cierto(len(set(zip(zi_.tolist(), zd_.tolist()))) == zonas_ == len(set(zd_.tolist())) and len(nm_z_) == zonas_
                     and all(_ascii(nm_z_[zi_[i_]]) == _ascii(g_dep[i_]) for i_ in range(len(zi_)) if zi_[i_] >= 0),
                     "zonas9_real: la zona de cada municipio es su departamento, y cada zona se llama como él")
        else:
            r_py_, k_py_ = _r_zonas(cp_z["valor"])
        a.cierto(k_py_ == zonas_ and abs(r_py_ - r_pub_) < 1e-6,
                 f"{id_}: las {zonas_} zonas que dibujan sus colores y la correlación de la partición, rehecha",
                 f"{k_py_} zonas, r = {r_py_:.5f} · publicada {r_pub_:.5f}")
    mz8_ = {z_["zonas"]: z_ for z_ in D["m8"]["mapa_zonas"]}
    a.cierto(all(abs(mz8_[c_["zonas"]]["media_escala"] - c_["media"]) < 1e-9 and abs(mz8_[c_["zonas"]]["sd_escala"] - c_["sd"]) < 1e-9
                 for c_ in D["m8"]["curva"] if c_["zonas"] in mz8_),
             "las particiones dibujadas del módulo 8: la media y la desviación de su escala son las de la curva")
    # la partición departamental, en el mapa: sus colores no repiten entre departamentos vecinos
    cdep_ = [c_[:2] for c_ in cods]
    veci_ = sum(1 for i_ in range(len(vec)) for j_ in vec[i_]
                if cdep_[i_] != cdep_[j_] and cap_["zonas9_real"]["valor"][i_] is not None
                and cap_["zonas9_real"]["valor"][i_] == cap_["zonas9_real"]["valor"][j_])
    a.igual(veci_, 0, "los departamentos reales dibujados: dos vecinos nunca comparten color")
    H9 = D["m9"]["hist_comun"]
    a.cierto(all(sum(H9[k_]) == D["m9"]["n_particiones"] for k_ in ("contiguas", "arbitrarias", "contiguas_sin_ponderar", "arbitrarias_sin_ponderar"))
             and bool(np.allclose(np.diff(H9["cortes"]), H9["ancho"], atol=1e-9))
             and all(len(H9[k_]) == len(H9["cortes"]) - 1 for k_ in ("contiguas", "arbitrarias", "contiguas_sin_ponderar", "arbitrarias_sin_ponderar"))
             and H9["cortes"][0] <= min(D["m9"]["contiguas"]["min"], D["m9"]["arbitrarias"]["min"])
             and H9["cortes"][-1] >= max(D["m9"]["contiguas"]["max"], D["m9"]["arbitrarias"]["max"]),
             "el histograma común de las dos familias: mismas clases, cada una suma las particiones, y cubre el recorrido",
             f"{len(H9['cortes']) - 1} clases de {H9['ancho']}")
    cen_ = [(H9["cortes"][i_] + H9["cortes"][i_ + 1]) / 2 for i_ in range(len(H9["contiguas"]))]
    mh_ = sum(c_ * k_ for c_, k_ in zip(cen_, H9["contiguas"])) / D["m9"]["n_particiones"]
    a.cierto(abs(mh_ - D["m9"]["contiguas"]["media"]) < H9["ancho"] / 2, "y la media que sale del histograma es la de las contiguas, a media clase")

    # --- Módulo 11 y el conteo · el 0 es un dato, y la presencia es una variable de dos niveles
    pres_ = cap_["presencia"]
    a.cierto([i_ for i_, v_ in enumerate(pres_["valor"]) if v_ == 1] == sin and pres_["tam"] == [len(sin), 1122 - len(sin)]
             and pres_["niveles"] == ["sin estudiantes", "con estudiantes"],
             "la presencia: una capa categórica, y las unidades «sin estudiantes» son las del módulo 11", f"{len(sin)} sin estudiantes")
    ct_c = cap_["conteo"]
    a.cierto(ct_c["n_sin_dato"] == 0 and all(ct_c["valor"][i_] == 0 for i_ in sin) and all(v_ is not None for v_ in ct_c["valor"]),
             "el conteo: los municipios sin estudiantes valen 0 y están en la primera clase, no «sin dato»")
    a.cierto(all(ct_c["clase"][i_] == 1 for i_ in sin), "y todos caen en la clase más baja")

    # -----------------------------------------------------------------
    a.titulo("Los ejercicios")
    a.igual(S["capitulo"], 3, "el JSON de soluciones es del capítulo 3")
    audita_ejercicios(a, S, rej, D["m2"]["embudo"]["banda"], D["fuente"])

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
