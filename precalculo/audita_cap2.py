#!/usr/bin/env python3
"""
audita_cap2.py — auditoría independiente del precálculo del capítulo 2 (T2.1d)

Material de Estadística Espacial 2026-II (20929).

NO comprueba que los JSON existan: comprueba que sus NÚMEROS sean ciertos,
por caminos que no pasan por R.

POR QUÉ EN PYTHON. Es la lección de A.10, la que costó 295 724 estudiantes
desaparecidos en silencio: un control que comparte el entorno con lo que
audita no es independiente. Aquí el intérprete es otro y, sobre todo, la
BIBLIOTECA GEODÉSICA ES OTRA: R mide con lwgeom y s2, y esto mide con
pyproj.Geod y shapely. Que las dos coincidan a ocho decimales sobre la
longitud de un grado o sobre el área de Colombia no es una tautología.

Y ESTE CAPÍTULO TIENE UN FRENTE QUE EL 1 NO TENÍA: la indicatriz de
Tissot. `geo_tissot()` la calcula por diferencias finitas y descomposición
en valores singulares; aquí se recalcula **con la trigonometría de Snyder
(1987, pp. 20-24)**, que es el camino largo y clásico. Dos implementaciones
distintas de la misma matemática, y si coinciden es que la matemática está
bien. Un solo camino habría verificado que el código hace lo que hace.

HASTA DÓNDE LLEGA LA INDEPENDENCIA, DECLARADO Y NO INSINUADO
  · TOTAL para los GeoPackage colombianos, `spData::world` (vía el JSON de
    mapas y las cifras derivadas) y todo lo que sale de pyproj.
  · PARCIAL para el shapefile del módulo 7: GDAL es el MISMO en los dos
    lados —geopandas y sf lo llaman igual—, así que ahí esto verifica el
    ANÁLISIS de lo que GDAL devolvió, no que GDAL se comporte así.
    Declarado con salta().

CUATRO FRENTES
  1. R <-> PYTHON. Recalcula desde las fuentes primarias.
  2. COHERENCIA INTERNA. Que las relaciones que el capítulo afirma se
     sostengan, y que ninguna bandera se crea a sí misma.
  3. LOS MAPAS. Caja, cuantización, presupuesto e indicatrices.
  4. FORMATO. JSON válido, tildes intactas, sin NaN, redondeo declarado.

Uso:  python3 precalculo/audita_cap2.py     (desde `Estadistica espacial/`)
Con el intérprete de geo_env; `audita_todo.sh` ya lo hace.
Devuelve 1 si algo falla.

CAP2_DATOS, CAP2_MAPAS y CAP2_SOLUCIONES permiten apuntar a copias con
defectos inyectados: es lo que hace `prueba_auditor_cap2.py`. Los archivos
publicados no se tocan nunca.

LOS RÓTULOS TIENEN PRESUPUESTO: 57 CARACTERES, PREFIJO INCLUIDO.
`Auditoria.cierto()` rellena el rótulo hasta 58 antes del detalle, así que
uno de 58 o más queda pegado a su detalle por un solo espacio y el arnés
—que lee el informe con una expresión regular para saber qué
comprobaciones se han visto fallar— no puede separarlos: la comprobación
deja de contarse como cubierta aunque haya fallado. No rompe nada que se
vea; corrompe el recuento de cobertura, en silencio.

Este archivo llegó a tener 69 rótulos pasados. Se acortaron el 2026-08-24
moviendo el matiz al DETALLE, que no paga presupuesto —«declara False,
recalculado False» dice más que «coincide con el recálculo» y ocupa cero—,
y acortando el nombre de las vistas de proyección con
`audita_base.rotulos_de_vistas()`. Nueve quedan justo en 57: al añadir o
renombrar cualquier cosa aquí, medir.
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import subprocess
import sys
import warnings

warnings.filterwarnings("ignore")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from audita_base import (Auditoria, audita_geomapa, carga as _carga,
                         decimales, rotulos_de_vistas, sin_nan)

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PRECALCULO = RAIZ / "precalculo"
SALIDAS = PRECALCULO / "salidas"
PROCESADO = RAIZ / "datos" / "procesado"
CRUDO = RAIZ / "datos" / "crudo"
# La semilla del Monte Carlo propio del auditor (la curva de `degradar`). Distinta de las de R a
# propósito: lo que se compara es el modelo, no la secuencia de números.
SEMILLA_AUDITOR = 20261027


def carga(var: str, nombre: str):
    return _carga(var, nombre, SALIDAS)


# =====================================================================
# La indicatriz de Tissot POR EL CAMINO LARGO
#
# `geo_tissot()` arma la jacobiana en la base este-norte y la descompone
# en valores singulares. Aquí se hace como en Snyder (1987, pp. 20-24):
#
#   h = (1/M) sqrt( (dx/dphi)^2 + (dy/dphi)^2 )        meridiano
#   k = (1/(N cos phi)) sqrt( (dx/dlam)^2 + (dy/dlam)^2 )  paralelo
#   sin(theta') = (dy/dphi dx/dlam - dx/dphi dy/dlam) / (M N cos phi h k)
#   a' = h^2 + k^2 + 2 h k sin theta' ; b' = h^2 + k^2 - 2 h k sin theta'
#   a = (sqrt(a') + sqrt(b'))/2 ; b = (sqrt(a') - sqrt(b'))/2
#   s = h k sin theta' ; sin(omega/2) = (a-b)/(a+b)
#
# Son las MISMAS derivadas parciales y matemáticas equivalentes por dos
# caminos distintos. Si el capítulo publicara un omega equivocado, tendría
# que estarlo por las dos vías a la vez.
# =====================================================================
def tissot_snyder(transformador, lon, lat, ea, e2, d=0.02):
    drad = math.radians(d)
    x1, y1 = transformador.transform(lon - d, lat)
    x2, y2 = transformador.transform(lon + d, lat)
    x3, y3 = transformador.transform(lon, lat - d)
    x4, y4 = transformador.transform(lon, lat + d)
    for v in (x1, y1, x2, y2, x3, y3, x4, y4):
        if not math.isfinite(v):
            return None
    dxdl = (x2 - x1) / (2 * drad); dydl = (y2 - y1) / (2 * drad)
    dxdp = (x4 - x3) / (2 * drad); dydp = (y4 - y3) / (2 * drad)

    phi = math.radians(lat)
    w = math.sqrt(1 - e2 * math.sin(phi) ** 2)
    M = ea * (1 - e2) / w ** 3
    N = ea / w
    Ncos = N * math.cos(phi)

    h = math.hypot(dxdp, dydp) / M
    k = math.hypot(dxdl, dydl) / Ncos
    sin_t = (dydp * dxdl - dxdp * dydl) / (M * Ncos * h * k)
    sin_t = max(-1.0, min(1.0, sin_t))
    ap = h * h + k * k + 2 * h * k * sin_t
    bp = h * h + k * k - 2 * h * k * sin_t
    ap = max(ap, 0.0); bp = max(bp, 0.0)
    a = (math.sqrt(ap) + math.sqrt(bp)) / 2
    b = (math.sqrt(ap) - math.sqrt(bp)) / 2
    s = h * k * abs(sin_t)
    omega = 2 * math.asin(min(1.0, (a - b) / (a + b))) if (a + b) > 0 else 0.0
    return {"a": a, "b": b, "s": s, "omega": omega, "h": h, "k": k}


# =====================================================================
# Geohash, reimplementado aquí
#
# No se importa ninguna biblioteca: el punto es que la implementación de
# R y esta se hayan escrito por separado. Si las dos dan `ezs42` para el
# mismo punto, es que las dos siguen el mismo estándar.
# =====================================================================
B32 = "0123456789bcdefghjkmnpqrstuvwxyz"


def geohash(lon, lat, n=8):
    lo, la = [-180.0, 180.0], [-90.0, 90.0]
    bits, par, out = [], True, []
    while len(bits) < n * 5:
        if par:
            mid = (lo[0] + lo[1]) / 2
            if lon >= mid: bits.append(1); lo[0] = mid
            else: bits.append(0); lo[1] = mid
        else:
            mid = (la[0] + la[1]) / 2
            if lat >= mid: bits.append(1); la[0] = mid
            else: bits.append(0); la[1] = mid
        par = not par
    for j in range(n):
        v = 0
        for b in bits[j * 5:(j + 1) * 5]:
            v = v * 2 + b
        out.append(B32[v])
    return "".join(out)


def geohash_caja(g):
    """(lon_min, lon_max, lat_min, lat_max) de la celda; el inverso de `geohash`."""
    lo, la, par = [-180.0, 180.0], [-90.0, 90.0], True
    for ch in g:
        v = B32.index(ch)
        for k in range(4, -1, -1):
            b = (v >> k) & 1
            if par:
                mid = (lo[0] + lo[1]) / 2
                if b: lo[0] = mid
                else: lo[1] = mid
            else:
                mid = (la[0] + la[1]) / 2
                if b: la[0] = mid
                else: la[1] = mid
            par = not par
    return lo[0], lo[1], la[0], la[1]


# =====================================================================
def main() -> int:
    import numpy as np
    import pandas as pd
    import geopandas as gpd
    import pyproj
    from shapely.geometry import Polygon
    from shapely import wkt  # noqa: F401

    a = Auditoria("Precálculo del capítulo 2 verificado")
    D, ruta_d = carga("CAP2_DATOS", "cap2_datos.json")
    M, ruta_m = carga("CAP2_MAPAS", "cap2_mapas.json")
    S, ruta_s = carga("CAP2_SOLUCIONES", "cap2_soluciones.json")
    # Los vectores que solo se dibujan (R2 de la mejora del capítulo, 2026-12-07): viajan aparte
    # de `cap2_datos.json` para que el auditor de la prosa no los indexe, y se auditan aquí igual.
    GR, ruta_g = carga("CAP2_GRAFICOS", "cap2_graficos.json")

    print(f"\n=== audita_cap2.py · {ruta_d.name} + {ruta_m.name} + {ruta_s.name} ===")
    print(f"    Python {sys.version.split()[0]} · geopandas {gpd.__version__} "
          f"· pyproj {pyproj.__version__}")

    GEOD = pyproj.Geod(ellps="WGS84")
    ELI = pyproj.CRS(4326).ellipsoid
    EA = ELI.semi_major_metre
    EB = ELI.semi_minor_metre
    E2 = (EA ** 2 - EB ** 2) / EA ** 2

    def area_geod(geom):
        """Área geodésica sobre el ELIPSOIDE, en m². El camino de pyproj,
        que no es el de lwgeom aunque los dos usen la misma geodesia."""
        return abs(GEOD.geometry_area_perimeter(geom)[0])

    # -----------------------------------------------------------------
    a.titulo("Módulo 1 · elipsoide y datum")
    E = D["elipsoide"]
    a.cerca(EA, E["a"], "semieje mayor del WGS84 (pyproj)")
    a.cerca(EB, E["b"], "semieje menor del WGS84 (pyproj)")
    a.cerca(EA - EB, E["a_menos_b"], "a - b, el abultamiento ecuatorial")
    a.igual(ELI.inverse_flattening, E["aplanamiento_inv"],
            "aplanamiento inverso", tol=1e-8)
    # Tolerancia 1e-10 y no 1e-12, con motivo: PROJ deriva el semieje
    # MENOR desde a y 1/f, y sf lo lee del propio CRS. Las dos rutas dan
    # el mismo número hasta el bit 40 y difieren en el 41, lo que sobre
    # e² son 1e-11. Aflojar un umbral sin decir por qué es lo que
    # convierte un auditor en un adorno; esto es una diferencia de
    # representación, no de geodesia.
    a.igual(E2, E["e2"], "primera excentricidad al cuadrado", tol=1e-10)

    for i, la in enumerate(E["radios"]["lat"]):
        phi = math.radians(la)
        w = math.sqrt(1 - E2 * math.sin(phi) ** 2)
        a.cerca(EA * (1 - E2) / w ** 3, E["radios"]["M"][i],
                f"radio de curvatura del meridiano a {la}°")
        a.cerca(EA / w, E["radios"]["N"][i],
                f"radio de curvatura del primer vertical a {la}°")
    a.cierto(all(E["radios"]["razon_N_M"][i] >= 1 for i in range(len(E["radios"]["lat"]))),
             "N >= M en toda latitud, como exige el elipsoide")

    ev = E["esfera_vs_elipsoide"]
    d_geod = GEOD.inv(-74.0721, 4.7110, 10.7522, 59.9139)[2]
    a.cerca(d_geod, ev["d_elipsoide_m"], "Bogotá-Oslo, geodésica elipsoidal", rel=1e-7)
    a.cierto(ev["d_esfera_m"] < ev["d_elipsoide_m"],
             "la esfera de s2 acorta esa distancia",
             f"{ev['dif_m']:.3f} m menos")
    a.igual(100 * (ev["d_elipsoide_m"] - ev["d_esfera_m"]) / ev["d_elipsoide_m"],
            ev["dif_pct"], "y el porcentaje cuadra con los dos metros", tol=1e-6)
    # R4 (A-016): el módulo 1 nombra el radio de la esfera de s2. Se comprueba que la
    # distancia «de la esfera» es la de una esfera de ESE radio, con haversine y sin s2.
    _r = ev["radio_s2_km"] * 1000
    _f1, _l1, _f2, _l2 = map(math.radians, (4.7110, -74.0721, 59.9139, 10.7522))
    _hav = 2 * _r * math.asin(math.sqrt(math.sin((_f2 - _f1) / 2) ** 2
                                        + math.cos(_f1) * math.cos(_f2) * math.sin((_l2 - _l1) / 2) ** 2))
    a.cerca(_hav, ev["d_esfera_m"], "Bogotá-Oslo sobre la esfera del radio publicado (haversine)", rel=1e-9)

    # El datum, recalculado con pyproj: 4326 -> 4218 y la distancia entre
    # el punto y su propia cifra leída como si fuera WGS84.
    dt = E["datum"]
    tr = pyproj.Transformer.from_crs(4326, 4218, always_xy=True)
    ciudades = {"Bogotá": (-74.0721, 4.7110), "Medellín": (-75.5636, 6.2518),
                "Cúcuta": (-72.5078, 7.8891), "Leticia": (-69.9406, -4.2150),
                "Quibdó": (-76.6612, 5.6947)}
    for i, nm in enumerate(dt["ciudad"]):
        lon, lat = ciudades[nm]
        lo2, la2 = tr.transform(lon, lat)
        a.cerca(GEOD.inv(lon, lat, lo2, la2)[2], dt["desplazamiento_m"][i],
                f"desplazamiento de datum en {nm}", rel=1e-5)
    a.cierto(all(x > 400 for x in dt["desplazamiento_m"]),
             "el datum viejo mueve más de 400 m en todas las ciudades",
             f"mínimo {min(dt['desplazamiento_m']):.2f} m")
    a.igual(sum(dt["desplazamiento_m"]) / len(dt["desplazamiento_m"]),
            dt["desp_medio_m"], "la media del desplazamiento", tol=1e-6)

    # LAS TRANSFORMACIONES ENTRE LOS DOS DATUMS (ronda 1 del capítulo, 2026-12-03). El capítulo
    # publicaba una terna escrita a mano, (307, 304, −318), de la que la tabla NO sale. Ahora R lee
    # de PROJ las transformaciones, nombra la que PROJ pone primero para cada ciudad y publica lo
    # que daría la de tres parámetros. Aquí se rehace con pyproj: la operación NOMBRADA tiene que
    # dar el desplazamiento publicado, y la de tres parámetros, el suyo.
    from pyproj.transformer import TransformerGroup
    grupo = [t for t in TransformerGroup(4326, 4218, always_xy=True).transformers
             if "Ballpark" not in t.description]

    def _op(nombre):
        casa = [t for t in grupo if ("Inverse of " + nombre + " ") in t.description]
        return casa[0] if len(casa) == 1 else None

    a.igual(len(grupo), dt["n_transformaciones"], "transformaciones Bogotá 1975–WGS 84 que conoce PROJ")
    a.cierto(sorted(dt["transformaciones"]["nombre"])
             == sorted(t.description.split("Inverse of ")[1].split(" + ")[0] for t in grupo),
             "y son las mismas que lista pyproj", f"{len(grupo)}")
    t3 = dt["tres_parametros"]
    op3 = _op(t3["nombre"])
    # (la operación de pyproj va de WGS 84 a Bogotá 1975: la terna aparece con el signo cambiado)
    tn = t3["terna"]
    a.cierto(op3 is not None and f"x={-tn['dx_m']:g} y={-tn['dy_m']:g} z={-tn['dz_m']:g}" in op3.definition
             and "rx=" not in op3.definition,
             "la terna de tres parámetros es la que define PROJ",
             f"({tn['dx_m']:g}, {tn['dy_m']:g}, {tn['dz_m']:g})")
    a.igual(op3.accuracy if op3 is not None else -1, t3["exactitud_m"],
            "y su exactitud declarada", tol=1e-9)
    for i, nm in enumerate(dt["ciudad"]):
        lon, lat = ciudades[nm]
        o = _op(dt["operacion"][i])
        if o is None or op3 is None:
            a.cierto(False, f"datum en {nm}: la operación nombrada existe", dt["operacion"][i])
            continue
        lo2, la2 = o.transform(lon, lat)
        a.cerca(GEOD.inv(lon, lat, lo2, la2)[2], dt["desplazamiento_m"][i],
                f"datum en {nm}: la operación nombrada da la tabla", rel=1e-6)
        a.igual(o.accuracy, dt["operacion_exactitud_m"][i],
                f"datum en {nm}: exactitud de esa operación", tol=1e-9)
        lo3, la3 = op3.transform(lon, lat)
        a.cerca(GEOD.inv(lon, lat, lo3, la3)[2], t3["desplazamiento_m"][i],
                f"datum en {nm}: lo que daría la de tres parámetros", rel=1e-6)
    a.cierto(t3["nombre"] not in dt["operacion"],
             "la tabla NO sale de la transformación de tres parámetros")
    # NO ES «LA» DE TRES PARÁMETROS: son dos (segunda pasada de la ronda 1, V-03). Se cuentan en
    # pyproj las que no llevan rotaciones, y la otra tiene que ser la más exacta de todas.
    D3 = dt["de_tres_parametros"]
    sin_rot = [t for t in grupo if "rx=" not in t.definition]
    a.igual(len(sin_rot), D3["n"], "transformaciones de tres parámetros (sin rotaciones)")
    otra = _op(D3["otra"])
    a.cierto(otra is not None and "rx=" not in otra.definition and D3["otra"] != t3["nombre"]
             and abs(otra.accuracy - D3["otra_exactitud_m"]) < 1e-9
             and otra.accuracy == min(t.accuracy for t in grupo)
             and (op3.accuracy if op3 is not None else -1) == max(t.accuracy for t in grupo),
             "la otra de tres parámetros es la más exacta; la (1), no",
             f"{D3['otra']}: {D3['otra_exactitud_m']} m")
    a.igual(max(abs(x - y) for x, y in zip(dt["desplazamiento_m"], t3["desplazamiento_m"])),
            t3["dif_max_con_la_tabla_m"], "y la mayor diferencia entre las dos", tol=1e-6)
    a.igual(min(t3["desplazamiento_m"]), t3["rango_m"][0], "tres parámetros: el mínimo", tol=1e-9)
    a.igual(max(t3["desplazamiento_m"]), t3["rango_m"][1], "tres parámetros: el máximo", tol=1e-9)
    a.igual((E["radios"]["N"][0] - E["radios"]["M"][0]) / 1000, E["radios"]["n_menos_m_km"][0],
            "N − M en el ecuador, en km", tol=1e-6)

    # EL REGISTRO: elipsoide, área de uso y ejes de cada CRS, por pyproj. El quiz decía que 4326 y
    # 9377 «comparten el elipsoide GRS80».
    RG = D["registro"]
    for clave, cod in (("e4326", "EPSG:4326"), ("crs84", "OGC:CRS84"), ("e3857", "EPSG:3857"),
                       ("e3116", "EPSG:3116"), ("e9377", "EPSG:9377"), ("e4686", "EPSG:4686"),
                       ("e4218", "EPSG:4218")):
        cr = pyproj.CRS(cod)
        r = RG[clave]
        a.cierto(r["elipsoide"] == cr.ellipsoid.name, f"registro {cod}: el elipsoide",
                 f"{r['elipsoide']} / {cr.ellipsoid.name}")
        a.igual(r["aplanamiento_inv"], cr.ellipsoid.inverse_flattening,
                f"registro {cod}: 1/f del elipsoide", tol=1e-9)
        a.cierto(r["ejes"] == [e.direction for e in cr.axis_info], f"registro {cod}: el orden de los ejes",
                 f"{r['ejes']}")
        au = cr.area_of_use
        a.cierto(len(r["caja"]) == 4
                 and max(abs(x - y) for x, y in zip(r["caja"], (au.west, au.south, au.east, au.north))) < 1e-9
                 and r["nombre"] == cr.name,
                 f"registro {cod}: nombre y caja del área de uso",
                 f"{r['nombre']} · {r['caja']}")
    a.cierto(RG["e4326"]["elipsoide"] == "WGS 84" and RG["e9377"]["elipsoide"] == "GRS 1980",
             "4326 va sobre WGS 84 y 9377 sobre GRS 1980: NO comparten",
             f"{RG['e4326']['elipsoide']} · {RG['e9377']['elipsoide']}")
    a.igual(1000 * (pyproj.CRS(4326).ellipsoid.semi_minor_metre
                    - pyproj.CRS(9377).ellipsoid.semi_minor_metre),
            RG["dif_b_wgs84_grs80_mm"], "y difieren esto en el semieje menor (mm)", tol=1e-5)

    # -----------------------------------------------------------------
    a.titulo("Módulo 2 · un grado, según dónde")
    G = D["grados"]
    for i, la in enumerate(G["lat"]):
        a.cerca(GEOD.inv(0, la, 1, la)[2], G["lon_m_elipsoide"][i],
                f"un grado de longitud a {la}°", rel=1e-8)
        a.cerca(GEOD.inv(0, la, 0, la + 1)[2], G["lat_m_elipsoide"][i],
                f"un grado de latitud a {la}°", rel=1e-8)
    # Las dos cifras que la geodesia elemental publica
    a.igual(G["lon_m_elipsoide"][0], 111319.49, "1° de longitud en el ecuador", tol=0.5)
    a.igual(G["lat_m_elipsoide"][0], 110574.39, "1° de latitud en el ecuador", tol=0.5)
    # La forma: el grado de longitud decrece con la latitud, el de
    # latitud CRECE. Que crezca es el achatamiento, y si saliera al revés
    # el elipsoide estaría del revés.
    a.cierto(all(G["lon_m_elipsoide"][i] > G["lon_m_elipsoide"][i + 1]
                 for i in range(len(G["lat"]) - 1)),
             "el grado de longitud decrece monótonamente con la latitud")
    a.cierto(all(G["lat_m_elipsoide"][i] < G["lat_m_elipsoide"][i + 1] + 1e-6
                 for i in range(len(G["lat"]) - 1)),
             "el grado de latitud CRECE con la latitud (achatamiento)")
    a.cierto(G["lat_esfera_constante"] < 1e-6,
             "sobre la esfera el grado de latitud es constante",
             f"recorrido {G['lat_esfera_constante']:.2e} m")
    a.cierto(G["lat_elipsoide_recorrido_m"] > 1000,
             "sobre el elipsoide recorre más de un kilómetro",
             f"{G['lat_elipsoide_recorrido_m']:.2f} m")

    est = pd.read_csv(SALIDAS / "cap2_estaciones.csv")
    a.igual(len(est), D["csv_sf"]["n"], "estaciones en el CSV exportado")
    eu = G["euclidea"]
    a.igual(len(est), eu["n_estaciones"], "y las que el módulo 2 dice usar")
    a.cierto(eu["km_por_grado_max"] > eu["km_por_grado_min"],
             "la razón km/grado NO es constante", f"recorrido {eu['recorrido_pct']:.4f} %")
    a.cierto(0.99 < eu["corr"] <= 1.0,
             "y aun así la correlación con la geodésica es altísima",
             f"{eu['corr']:.5f}")

    # -----------------------------------------------------------------
    a.titulo("Módulo 3 · las seis proyecciones, por el camino de Snyder")
    P = D["proyecciones"]
    T = P["tabla"]
    CRS_PROY = {
        "Mercator": "+proj=merc +ellps=WGS84 +units=m +no_defs",
        "Web Mercator (3857)": "EPSG:3857",
        "Mollweide": "+proj=moll +ellps=WGS84 +units=m +no_defs",
        "Equal Earth": "+proj=eqearth +ellps=WGS84 +units=m +no_defs",
        "Robinson": "+proj=robin +ellps=WGS84 +units=m +no_defs",
        "Azimutal equidistante (Bogotá)":
            "+proj=aeqd +lat_0=4.711 +lon_0=-74.0721 +ellps=WGS84 +units=m +no_defs",
        # R2 (C2-01): la vista de partida del mapa, la longitud y la latitud tomadas como plano.
        # No entra en la tabla del módulo; sí en el mapa y en lo que se ve en él.
        "Equirrectangular (lon/lat tal cual)": "+proj=eqc +ellps=WGS84 +units=m +no_defs",
    }
    rejilla = [(lo, la) for la in (-60, -30, 0, 30, 60)
               for lo in (-150, -90, -30, 30, 90, 150)]
    a.igual(len(rejilla), P["n_indicatrices"], "indicatrices de la rejilla")

    for i, nombre in enumerate(T["nombre"]):
        crs = CRS_PROY.get(nombre)
        if crs is None:
            a.cierto(False, f"{nombre}: el auditor conoce su CRS")
            continue
        trf = pyproj.Transformer.from_crs(4326, pyproj.CRS(crs), always_xy=True)
        vals = [tissot_snyder(trf, lo, la, EA, E2) for lo, la in rejilla]
        vals = [v for v in vals if v is not None]
        oms = sorted(v["omega"] for v in vals)
        ss = sorted(v["s"] for v in vals)
        med = lambda z: z[len(z) // 2] if len(z) % 2 else (z[len(z) // 2 - 1] + z[len(z) // 2]) / 2
        a.igual(math.degrees(med(oms)), T["omega_med_grados"][i],
                f"{nombre}: omega mediana (Snyder)", tol=2e-3)
        a.igual(math.degrees(max(oms)), T["omega_max_grados"][i],
                f"{nombre}: omega máxima (Snyder)", tol=2e-3)
        a.igual(med(ss), T["s_med"][i], f"{nombre}: escala de área mediana", tol=1e-4)
        a.igual(min(ss), T["s_min"][i], f"{nombre}: escala de área mínima", tol=1e-4)
        a.igual(max(ss), T["s_max"][i], f"{nombre}: escala de área máxima", tol=1e-4)
        # R3, segunda pasada (V-01): la prosa dice que Mollweide va sobre la esfera de radio a y que,
        # medida contra el elipsoide, su escala de área es a²/(MN) = w⁴/(1 − e²), w² = 1 − e² sen²φ:
        # la máxima en el ecuador y la mínima en la latitud más alta de la rejilla.
        if nombre == "Mollweide":
            s_esf = lambda phi: (1 - E2 * math.sin(math.radians(phi)) ** 2) ** 2 / (1 - E2)
            la_max = max(abs(la) for _, la in rejilla)
            a.igual(s_esf(0), T["s_max"][i], "Mollweide: la máxima es a²/(MN) en el ecuador", tol=1e-5)
            a.igual(s_esf(la_max), T["s_min"][i],
                    f"Mollweide: la mínima es a²/(MN) a {la_max}°", tol=1e-5)
        # LAS BANDERAS SE RECALCULAN, NO SE LEEN. Un JSON que dice de sí
        # mismo que una proyección es conforme no es evidencia de nada.
        a.cierto(T["conforme"][i] == (max(oms) < 1e-6),
                 f"{nombre}: «conforme» recalculada",
                 f"declara {T['conforme'][i]}, recalculado {max(oms) < 1e-6}")
        a.cierto(T["equivalente"][i] == (max(abs(x - 1) for x in ss) < 1e-3),
                 f"{nombre}: «equivalente» recalculada",
                 f"declara {T['equivalente'][i]}, "
                 f"recalculado {max(abs(x - 1) for x in ss) < 1e-3}")

    # El teorema de Tissot: ninguna proyección del plano puede ser las dos
    # cosas. Se comprueba sobre las banderas RECALCULADAS arriba.
    a.cierto(not any(c and e for c, e in zip(T["conforme"], T["equivalente"])),
             "ninguna es conforme Y equivalente (Tissot)")
    a.cierto(sum(T["conforme"]) >= 1 and sum(T["equivalente"]) >= 1,
             "hay al menos una de cada familia",
             f"{sum(T['conforme'])} conformes, {sum(T['equivalente'])} equivalentes")
    a.cierto(P["ninguna_conforme_y_equivalente"] is True,
             "y el JSON lo declara igual que el recálculo")

    # Mercator: el factor de escala tiene que ser sec(phi) sobre la esfera
    mer = P["mercator"]
    for i, la in enumerate(mer["lat"]):
        a.igual(mer["sec_phi"][i], 1 / math.cos(math.radians(la)),
                f"Mercator: sec({la}°) declarado", tol=1e-8)
        a.igual(mer["area"][i], mer["escala"][i] ** 2,
                f"Mercator a {la}°: s = k² porque es conforme", tol=1e-4)
        if la > 0:
            a.cierto(abs(mer["escala"][i] / mer["sec_phi"][i] - 1) < 0.005,
                     f"Mercator a {la}°: la escala elipsoidal se pega a sec(phi)",
                     f"{mer['escala'][i]:.5f} vs {mer['sec_phi'][i]:.5f}")

    # Web Mercator, el resultado que más se cita mal: NO es conforme.
    i3857 = T["nombre"].index("Web Mercator (3857)")
    a.cierto(T["omega_max_grados"][i3857] > 0.01,
             "EPSG:3857 NO es conforme sobre el elipsoide",
             f"omega máx {T['omega_max_grados'][i3857]:.5f}°")
    a.cierto(not T["conforme"][i3857] and not T["equivalente"][i3857],
             "y no es ninguna de las dos cosas")

    # -----------------------------------------------------------------
    a.titulo("Módulo 4 · los códigos EPSG, sobre los 1 122 municipios")
    mun = gpd.read_file(PROCESADO / "colombia_adm2.gpkg")
    llave = pd.read_csv(PROCESADO / "municipios_llave.csv", dtype={"divipola": str})
    mun = mun.merge(llave, on="shapeID", how="left")
    a.igual(len(mun), D["epsg"]["n_municipios"], "municipios de la capa")
    mun_ll = mun.to_crs(4326)
    ver = np.array([area_geod(g) for g in mun_ll.geometry])   # pyproj, no lwgeom

    areas_csv = pd.read_csv(SALIDAS / "cap2_areas.csv", dtype={"divipola": str})
    a.igual(len(areas_csv), len(mun), "filas del CSV de áreas")
    a.cierto(np.allclose(np.sort(ver) / 1e6,
                         np.sort(areas_csv["area_elipsoide_km2"].values), rtol=1e-4),
             "pyproj y lwgeom dan la misma área geodésica",
             f"máx dif rel {np.max(np.abs(np.sort(ver)/1e6 / np.sort(areas_csv['area_elipsoide_km2'].values) - 1)):.2e}")

    for cod, col in ((3116, "area_3116_km2"), (9377, "area_9377_km2"),
                     (3857, "area_3857_km2")):
        ap = mun_ll.to_crs(cod).area.values / 1e6
        orden = np.argsort(areas_csv["divipola"].values)
        a.cierto(np.allclose(np.sort(ap), np.sort(areas_csv[col].values), rtol=1e-6),
                 f"áreas en EPSG:{cod} recalculadas con geopandas")

    fila = {f["codigo"]: f for f in D["epsg"]["filas"]}
    for cod in (3116, 9377, 3857):
        rz = (mun_ll.to_crs(cod).area.values) / ver
        f = fila[cod]
        a.igual(float(np.median(rz)), f["razon_med"], f"EPSG:{cod}: razón mediana", tol=1e-5)
        a.igual(float(np.min(rz)), f["razon_min"], f"EPSG:{cod}: razón mínima", tol=1e-5)
        a.igual(float(np.max(rz)), f["razon_max"], f"EPSG:{cod}: razón máxima", tol=1e-5)
        a.igual(float(np.max(rz) / np.min(rz)), f["estiramiento"],
                f"EPSG:{cod}: estiramiento", tol=1e-5)
        a.igual(int(np.sum(np.abs(rz - 1) > 0.01)), f["n_sobre_1pct"],
                f"EPSG:{cod}: municipios con más del 1 % de error")

    # LAS DOS PROPIEDADES TEÓRICAS, que son exactas y no aproximadas:
    # una transversa de Mercator es conforme, así que su razón de área
    # mínima sobre todo el país es exactamente k².
    a.igual(fila[9377]["razon_min"], 0.9992 ** 2,
            "EPSG:9377: la razón mínima ES k² = 0,9992²", tol=5e-5)
    a.igual(fila[3116]["razon_min"], 1.0,
            "EPSG:3116: la razón mínima ES k² = 1", tol=5e-5)

    # El archipiélago, recalculado
    insular = mun["divipola"].astype(str).str.startswith("88").values
    e3116 = 100 * np.abs(mun_ll.to_crs(3116).area.values / ver - 1)
    e9377 = 100 * np.abs(mun_ll.to_crs(9377).area.values / ver - 1)
    C = D["epsg"]["continente"]; I = D["epsg"]["archipielago"]
    a.igual(int((~insular).sum()), C["n"], "municipios continentales")
    a.igual(int(insular.sum()), I["n"], "municipios insulares")
    a.igual(float(e3116[~insular].max()), C["max_3116_pct"],
            "continente: peor error de 3116", tol=1e-4)
    a.igual(float(e9377[~insular].max()), C["max_9377_pct"],
            "continente: peor error de 9377", tol=1e-4)
    a.igual(float(np.median(e3116[~insular])), C["med_3116_pct"],
            "continente: error mediano de 3116", tol=1e-4)
    a.igual(float(np.median(e9377[~insular])), C["med_9377_pct"],
            "continente: error mediano de 9377", tol=1e-4)
    # Las tres lecturas, RECALCULADAS. Es la regla 4 de la auditoría:
    # nunca auditar una bandera, auditar el hecho que la bandera afirma.
    a.cierto(D["epsg"]["gana_9377_peor_caso_continental"] ==
             bool(e9377[~insular].max() < e3116[~insular].max()),
             "«9377 gana el peor caso continental»",
             f"recalculado {bool(e9377[~insular].max() < e3116[~insular].max())}")
    a.cierto(D["epsg"]["gana_3116_mediana_continental"] ==
             bool(np.median(e3116[~insular]) < np.median(e9377[~insular])),
             "«3116 gana la mediana continental»",
             f"recalculado {bool(np.median(e3116[~insular]) < np.median(e9377[~insular]))}")
    a.cierto(D["epsg"]["gana_3116_pais_entero"] ==
             bool(e3116.max() < e9377.max()),
             "«3116 gana el país entero» coincide con el recálculo")
    a.cierto(e3116[insular].max() > e3116[~insular].max(),
             "y el archipiélago es de verdad el peor caso de 3116")
    # Y las cifras PUBLICADAS del archipiélago, contrastadas contra el
    # recálculo. Sin esto se podían cambiar a mano y el auditor no se
    # enteraba: comprobaba la RELACIÓN entre continente e islas pero no
    # los dos números que el capítulo imprime. Lo cazó el arnés.
    a.igual(float(e3116[insular].max()), I["max_3116_pct"],
            "archipiélago: peor error de 3116", tol=1e-4)
    a.igual(float(e9377[insular].max()), I["max_9377_pct"],
            "archipiélago: peor error de 9377", tol=1e-4)
    a.cierto(sorted(I["municipios"]) == sorted(mun["municipio"][insular].tolist()),
             "y son los dos municipios insulares que dice",
             ", ".join(I["municipios"]))

    # EPSG:3116 ES UNA ZONA (ronda 1, 2026-12-03). El capítulo la comparaba como si fuera un
    # sistema nacional. R lee su área de uso del registro y cuenta qué municipios caen dentro; aquí
    # se rehace con la caja que da pyproj, los centroides del CSV y las áreas ya auditadas arriba.
    Z = D["epsg"]["zona_3116"]
    au3 = pyproj.CRS(3116).area_of_use
    ZF, ZN = Z["franja"], Z["municipios"]
    a.cierto(abs(ZF["lon"][0] - au3.west) < 1e-9 and abs(ZF["lon"][1] - au3.east) < 1e-9
             and abs(ZF["ancho_grados"] - (au3.east - au3.west)) < 1e-9,
             "zona de 3116: su franja de longitudes, según pyproj", f"{au3.west} a {au3.east}")
    ac = areas_csv.set_index("divipola").loc[mun["divipola"].astype(str)]
    lonc = ac["lon_centroide"].to_numpy()
    dentro = (lonc >= au3.west) & (lonc <= au3.east)
    a.igual(int(dentro.sum()), ZN["n_dentro"], "zona de 3116: municipios con el centroide dentro")
    a.igual(int((~dentro).sum()), ZN["n_fuera"], "zona de 3116: municipios fuera")
    a.igual(int((~dentro & ~insular).sum()), ZN["n_fuera_continente"],
            "zona de 3116: continentales fuera")
    a.cierto(Z["archipielago_dentro"] is False and not dentro[insular].any(),
             "zona de 3116: el archipiélago queda fuera")
    for etq, mask, sub in (("dentro", dentro, Z["dentro"]),
                           ("fuera", ~dentro & ~insular, Z["fuera_continente"])):
        a.igual(float(e3116[mask].max()), sub["max_3116_pct"], f"zona de 3116, {etq}: peor error de 3116", tol=1e-4)
        a.igual(float(np.median(e3116[mask])), sub["med_3116_pct"], f"zona de 3116, {etq}: mediana de 3116", tol=1e-4)
        a.igual(float(e9377[mask].max()), sub["max_9377_pct"], f"zona de 3116, {etq}: peor error de 9377", tol=1e-4)
        a.igual(float(np.median(e9377[mask])), sub["med_9377_pct"], f"zona de 3116, {etq}: mediana de 9377", tol=1e-4)
    a.cierto(Z["dentro"]["med_3116_pct"] < Z["dentro"]["med_9377_pct"],
             "dentro de su franja, 3116 mide mejor que 9377")
    ZM = D["epsg"]["zonas_magna"]
    a.cierto(ZM["codigo"] == [3114, 3115, 3116, 3117, 3118]
             and all(abs(pyproj.CRS(c).area_of_use.west - lo) < 1e-9 and abs(pyproj.CRS(c).area_of_use.east - hi) < 1e-9
                     and pyproj.CRS(c).name == nb
                     for c, lo, hi, nb in zip(ZM["codigo"], ZM["lon_min"], ZM["lon_max"], ZM["nombre"])),
             "las cinco zonas de MAGNA-SIRGAS, con franja y nombre")
    a.cierto(all(lo < min(ZM["lon_min"]) for lo in I["lon_centroide"]),
             "el archipiélago queda al oeste de las cinco zonas", f"{I['lon_centroide']}")
    au9 = pyproj.CRS(9377).area_of_use
    a.cierto(au9.west < lonc.min() and au9.east > lonc.max(),
             "el área de uso de 9377 cubre todos los municipios", f"{au9.west} a {au9.east}")
    PTt = D["epsg"]["pais_total"]
    for cod, clave in ((3116, "err_3116_pct"), (9377, "err_9377_pct"), (3857, "err_3857_pct")):
        a.igual(float(100 * (mun_ll.to_crs(cod).area.sum() / ver.sum() - 1)), PTt[clave],
                f"área total del país: error de EPSG:{cod}", tol=1e-4)
    a.cierto(abs(PTt["err_9377_pct"]) < abs(PTt["err_3116_pct"]) < abs(PTt["err_3857_pct"]),
             "en el área total gana 9377, luego 3116, luego 3857")
    # El archipiélago, municipio a municipio, y su distancia al continente por otro camino:
    # shapely busca el tramo más corto en el plano de 9377 y pyproj lo mide sobre el elipsoide.
    a.cierto(np.allclose(np.sort(e3116[insular]), np.sort(I["err_3116_pct"]), atol=1e-4)
             and np.allclose(np.sort(e9377[insular]), np.sort(I["err_9377_pct"]), atol=1e-4),
             "archipiélago: el error de cada isla en los dos sistemas")
    uno_basta = all(max(C["max_3116_pct"], x3) < max(C["max_9377_pct"], x9)
                    for x3, x9 in zip(I["err_3116_pct"], I["err_9377_pct"]))
    a.cierto(I["cada_uno_invierte"] == uno_basta,
             "«cualquiera de las dos islas basta», recalculado", f"{uno_basta}")
    from shapely.ops import nearest_points
    m9 = mun.to_crs(9377)
    cont9 = m9.geometry[~insular].union_all()
    a_ll = pyproj.Transformer.from_crs(9377, 4326, always_xy=True)
    d_islas = []
    for g in m9.geometry[insular]:
        p1, p2 = nearest_points(g, cont9)
        (lo1, la1), (lo2, la2) = a_ll.transform(p1.x, p1.y), a_ll.transform(p2.x, p2.y)
        d_islas.append(GEOD.inv(lo1, la1, lo2, la2)[2] / 1000)
    a.cierto(np.allclose(sorted(d_islas), sorted(I["dist_continente_km"]), atol=0.05),
             "archipiélago: distancia de cada isla al continente (km)",
             ", ".join(f"{x:.2f}" for x in sorted(d_islas)))
    a.igual(min(I["dist_continente_km"]), I["dist_continente_min_km"], "y la menor de las dos", tol=1e-9)

    # QUIÉN GANA, POR LADO Y BANDA (verificación de R2, V-01). Hasta la segunda pasada se
    # auditaban las medianas por banda —que juntaban los dos lados del meridiano y fingían un
    # «cruce»— y el factor en la banda del cruce. Las mismas comprobaciones, sobre lo que las
    # sustituye: que las bandas repartan los 1 122 municipios, que lejos del meridiano 9377 mida
    # mejor (ahora: en todos los del este) y dónde cambia el ganador (ahora: la franja occidental,
    # con la línea de escala 1 de 9377 medida con pyproj). Con los centroides que publica R
    # (cap2_areas.csv) y las áreas de este archivo.
    LD = D["epsg"]["lados"]
    mc3116 = pyproj.CRS(3116).to_dict()["lon_0"]
    a.igual(LD["meridiano_3116"], mc3116, "lados: el meridiano de 3116, según pyproj", tol=1e-9)
    d_mc = np.abs(lonc - mc3116)
    i_b = np.digitize(d_mc, [1, 2, 3, 4, 5], right=True)        # (−∞,1] (1,2] … como cut() de R
    este = lonc > mc3116
    g9 = e9377 < e3116
    cuenta = lambda s: ([int(((i_b == k) & s).sum()) for k in range(6)],
                        [int(((i_b == k) & s & g9).sum()) for k in range(6)])
    (n_e, g_e), (n_o, g_o) = cuenta(este), cuenta(~este)
    a.cierto(LD["banda"] == ["<1°", "1-2°", "2-3°", "3-4°", "4-5°", ">5°"]
             and LD["este"]["n"] == n_e and LD["este"]["gana_9377"] == g_e
             and LD["oeste"]["n"] == n_o and LD["oeste"]["gana_9377"] == g_o,
             "lados: municipios y los que gana 9377, por lado y banda",
             f"este {list(zip(n_e, g_e))} · oeste {list(zip(n_o, g_o))}")
    a.igual(sum(n_e) + sum(n_o), len(mun), "las bandas de los dos lados reparten los 1 122 municipios")
    k0 = LD["desde_grados"]                       # «más allá de 2°»: bandas 2..5
    a.cierto(k0 == 2 and g_e[k0:] == n_e[k0:] and not any(g_o[k0:]),
             f"más allá de {k0}° del meridiano de 3116, 9377 mide mejor en todos los del este "
             "y en ninguno del oeste", f"este {sum(g_e[k0:])}/{sum(n_e[k0:])} · oeste {sum(g_o[k0:])}/{sum(n_o[k0:])}")
    a.cierto(LD["lejos"] == {"este_n": sum(n_e[k0:]), "oeste_n": sum(n_o[k0:])}
             and LD["cerca"] == {"este_n": sum(n_e[:k0]), "oeste_primera_n": n_o[0],
                                 "oeste_primera_gana_9377": g_o[0]}
             and not any(g_e[:k0]) and g_o[0] < n_o[0] / 10,
             "lados: lejos y cerca, sumados, y cerca gana 3116", f"{LD['lejos']} · {LD['cerca']}")
    # DÓNDE CAMBIA EL GANADOR: la franja occidental, y es la única banda del oeste que gana 9377
    i_fr = LD["banda"].index(LD["franja_oeste"]["banda"])
    a.cierto(LD["franja_oeste"]["n"] == n_o[i_fr] and LD["franja_oeste"]["gana_9377"] == g_o[i_fr]
             and g_o[i_fr] > 0.9 * n_o[i_fr]
             and all(g_o[k] < n_o[k] / 10 for k in range(6) if k != i_fr),
             "lados: la franja occidental es la única del oeste que gana 9377",
             f"{LD['franja_oeste']['banda']}: {g_o[i_fr]} de {n_o[i_fr]}")
    # la línea de escala 1 de 9377, a la latitud mediana de los continentales, con pyproj
    latc = ac["lat_centroide"].to_numpy()
    lat_e1 = float(np.median(latc[~insular]))
    p9 = pyproj.Proj(9377)
    s1 = lambda lo: float(p9.get_factors(lo, lat_e1).areal_scale) - 1

    def raiz(f, x0, x1):
        for _ in range(80):
            xm = (x0 + x1) / 2
            if (f(x0) > 0) == (f(xm) > 0): x0 = xm
            else: x1 = xm
        return (x0 + x1) / 2
    lon_e1 = [raiz(s1, -78.0, -73.0), raiz(s1, -73.0, -68.0)]
    E1 = LD["escala1_9377"]
    mc9377 = pyproj.CRS(9377).to_dict()["lon_0"]
    a.cierto(abs(E1["lat"] - lat_e1) < 1e-9
             and all(abs(x - y) < 1e-4 for x, y in zip(E1["lon"], lon_e1))
             and abs(E1["dist_3116_oeste_grados"] - (mc3116 - lon_e1[0])) < 1e-4
             and all(abs(x - abs(y - mc9377)) < 1e-4 for x, y in zip(E1["dist_9377_grados"], lon_e1)),
             "lados: la línea de escala 1 de 9377 a cada lado, con pyproj",
             f"{lon_e1[0]:.4f}° y {lon_e1[1]:.4f}° a {lat_e1:.4f}°")
    lo_fr, hi_fr = mc3116 - (i_fr + 1), mc3116 - i_fr
    a.cierto(lo_fr < lon_e1[0] < hi_fr,
             "lados: y la del oeste cae dentro de la franja occidental",
             f"{lo_fr:.3f} < {lon_e1[0]:.3f} < {hi_fr:.3f}")
    rz9 = mun_ll.to_crs(9377).area.values / ver
    a.igual(int((rz9 < 1).sum()), LD["n_9377_encoge"], "lados: municipios cuya área encoge 9377")

    # -----------------------------------------------------------------
    a.titulo("Módulo 5 · reetiquetar no es reproyectar")
    L = D["etiquetar"]
    loc = gpd.read_file(PROCESADO / "bogota_localidades.gpkg")
    a.igual(len(loc), L["n_localidades"], "localidades de Bogotá")
    a.igual(L["set_crs_max_delta"], 0.0,
            "st_set_crs no mueve NI UNA coordenada", tol=1e-12)
    a.cierto(L["transform_max_delta"] > 1e5,
             "st_transform las mueve todas, y por millones",
             f"{L['transform_max_delta']:.1f}")
    a.igual(L["transform_n_movidas"], L["n_vertices"],
            "y no deja ni un vértice en su sitio")
    a.cierto(L["lon_absurda"] > 1e6,
             "el delator: una «longitud» de millones de grados",
             f"{L['lon_absurda']:.0f}")
    bb = loc.to_crs(4326).total_bounds
    for j, v in enumerate(bb):
        a.igual(v, L["bbox_bien"][j], f"caja bien proyectada, componente {j}", tol=1e-6)
    a.cerca(sum(area_geod(g) for g in loc.to_crs(4326).geometry) / 1e6,
            L["area_bien_km2"], "área de Bogotá bien proyectada (km²)", rel=1e-4)

    # LOS AVISOS (ronda 1, 2026-12-03). El capítulo decía que reetiquetar «no da ningún aviso».
    # Lo que sf dice lo captura R y aquí solo se puede comprobar que el JSON lo trae entero; lo de
    # GeoPandas sí se mide: exige `allow_override=True` y, puesto, no dice nada.
    AV = L["avisos"]
    a.cierto(AV["set_crs_avisa"] is True and "does not reproject" in (AV["set_crs_aviso"] or ""),
             "sf AVISA al reetiquetar una capa que ya tiene CRS", AV["set_crs_aviso"])
    a.cierto(AV["set_crs_sin_crs_avisa"] is False,
             "y no avisa al ponerle CRS a una capa que no tenía")
    a.cierto(bool(AV["area_s2_error"]) and AV["area_sin_s2"] == "NaN",
             "medir lo reetiquetado: error con s2, NaN sin él", AV["area_s2_error"])
    # EL AVISO QUE SÍ DELATA (V-01): al medir lo reetiquetado, sf avisa de que la caja no es de
    # longitud y latitud, con s2 y sin él. La prosa decía que nada lo delataba.
    a.cierto(AV["area_avisa_con_s2"] is True and AV["area_avisa_sin_s2"] is True
             and "invalid value range" in (AV["area_aviso_caja"] or ""),
             "medir lo reetiquetado AVISA de la caja, con s2 y sin él", AV["area_aviso_caja"])
    a.salta("el texto de los avisos de sf", "son de R: aquí se comprueba que viajan, no que sf los emita")
    import warnings as _w
    try:
        loc.set_crs(4326)
        gp_exige = False
    except ValueError:
        gp_exige = True
    with _w.catch_warnings(record=True) as _rec:
        _w.simplefilter("always")
        loc_mal = loc.set_crs(4326, allow_override=True)
    a.cierto(gp_exige and len(_rec) == 0 and (loc_mal.geometry == loc.geometry).all(),
             "GeoPandas: exige allow_override y, puesto, no avisa",
             f"sin él, ValueError: {gp_exige}; avisos con él: {len(_rec)}")

    sil = L["silencioso"]
    tg_m = [t for t in TransformerGroup(4686, 4326, always_xy=True).transformers
            if "Ballpark" not in t.description]
    a.cierto(len(tg_m) == 1 and "noop" in tg_m[0].definition and sil["operacion_nula"] is True
             and sil["operacion"] in tg_m[0].description,
             "4686→4326 es la operación NULA de PROJ, no una medida",
             tg_m[0].description if tg_m else "—")
    a.igual(tg_m[0].accuracy if tg_m else -1, sil["exactitud_m"],
            "con la exactitud declarada que el capítulo cita", tol=1e-9)
    a.igual(sil["desplazamiento_m"], 0.0,
            "reetiquetar 4686 como 4326 NO mueve nada (operación nula)", tol=0.5)
    a.cierto(sil["contraste_desplazamiento_m"] > 400,
             "y el datum viejo sí desplaza",   # no toda etiqueta equivocada hace daño
             f"{sil['contraste_desplazamiento_m']:.2f} m")

    # -----------------------------------------------------------------
    a.titulo("Módulo 6 · la esfera y el elipsoide")
    ME = D["medir"]["colombia"]
    union = mun_ll.geometry.union_all()
    a.cerca(area_geod(union) / 1e6, ME["area_elipsoide_km2"],
            "área de Colombia sobre el elipsoide (pyproj)", rel=1e-4)
    a.cierto(ME["area_esfera_km2"] > ME["area_elipsoide_km2"],
             "la esfera de s2 la infla", f"+{ME['dif_esfera_km2']:.2f} km²")
    a.igual(100 * (ME["area_esfera_km2"] - ME["area_elipsoide_km2"]) / ME["area_elipsoide_km2"],
            ME["dif_esfera_pct"], "el porcentaje cuadra con los dos valores", tol=1e-6)
    a.cierto(0.3 < ME["dif_esfera_pct"] < 0.7,
             "y en el orden que predice la geodesia",
             f"{ME['dif_esfera_pct']:.5f} %")
    a.cierto(abs(ME["dif_9377_pct"]) < abs(ME["dif_esfera_pct"]),
             "9377 se acerca al elipsoide más que la esfera")
    MU = D["medir"]["municipios"]
    # CUÁNTOS MUNICIPIOS CABEN EN LA DIFERENCIA (ronda 1). El capítulo decía «la suma de los 1 078
    # más pequeños», que es medio país: 1 078 son los que, uno a uno, son menores que ella. Se
    # recalculan las dos cuentas con las áreas de pyproj.
    dif_m2 = (ME["area_esfera_km2"] - ME["area_elipsoide_km2"]) * 1e6
    orden_a = np.sort(ver)
    a.igual(int((np.cumsum(orden_a) <= dif_m2).sum()), MU["equivalente_a_municipios"],
            "municipios pequeños que CABEN, sumados, en la diferencia")
    a.igual(int((orden_a <= dif_m2).sum()), MU["n_menores_que_la_diferencia"],
            "municipios que, uno a uno, son menores que la diferencia")
    a.cerca(float(orden_a[:MU["equivalente_a_municipios"]].sum()) / 1e6, MU["suma_de_esos_km2"],
            "lo que suman los que caben (km²)", rel=1e-4)
    a.cierto(MU["suma_de_esos_km2"] <= ME["dif_esfera_km2"]
             and MU["equivalente_a_municipios"] < MU["n_menores_que_la_diferencia"],
             "y las dos cuentas no se confunden: caben menos",
             f"{MU['equivalente_a_municipios']} < {MU['n_menores_que_la_diferencia']}")

    # LA ESFERA TIENE UN ERROR CON DIRECCIÓN (ronda 1). El capítulo decía que una distancia
    # «promedia el achatamiento» y un área lo «acumula». R mide con s2 tramos de un grado de norte a
    # sur y de este a oeste; aquí se rehacen sobre una esfera del radio de s2 con pyproj.Geod, y
    # contra el elipsoide. El error de área tiene que ser el producto de los dos lineales.
    EL = D["medir"]["esfera_local"]
    a.cerca(G["lat_m_esfera"][0] * 180 / math.pi, EL["radio_s2_m"],
            "el radio de la esfera de s2, de lo que mide un grado", rel=1e-9)
    ESF = pyproj.Geod(a=EL["radio_s2_m"], b=EL["radio_s2_m"])
    lon_b = -74.0721
    for i, la in enumerate(EL["lat"]):
        ns = ESF.inv(lon_b, la - .5, lon_b, la + .5)[2] / GEOD.inv(lon_b, la - .5, lon_b, la + .5)[2]
        eo = ESF.inv(lon_b - .5, la, lon_b + .5, la)[2] / GEOD.inv(lon_b - .5, la, lon_b + .5, la)[2]
        a.igual(100 * (ns - 1), EL["ns_pct"][i], f"esfera a {la}°: error norte-sur (%)", tol=1e-5)
        a.igual(100 * (eo - 1), EL["eo_pct"][i], f"esfera a {la}°: error este-oeste (%)", tol=1e-5)
        a.igual(100 * (ns * eo - 1), EL["area_pct"][i], f"esfera a {la}°: error de área = producto", tol=1e-5)
    ib = EL["lat"].index(4.711) if 4.711 in EL["lat"] else 0
    io = EL["lat"].index(59.9139) if 59.9139 in EL["lat"] else 0
    a.cierto(EL["bogota"] == {k: EL[k][ib] for k in ("ns_pct", "eo_pct", "area_pct")}
             and EL["oslo"] == {k: EL[k][io] for k in ("ns_pct", "eo_pct", "area_pct")}
             and EL["lat"][ib] == 4.711 and EL["lat"][io] == 59.9139,
             "las filas de Bogotá y de Oslo son las de la tabla")
    a.cierto(EL["bogota"]["ns_pct"] > 0 > EL["bogota"]["eo_pct"]
             and EL["oslo"]["ns_pct"] < 0 and EL["oslo"]["eo_pct"] < 0,
             "alarga N-S y acorta E-O en Bogotá; acorta las dos en Oslo",
             f"{EL['bogota']['ns_pct']:.3f} / {EL['bogota']['eo_pct']:.3f} · "
             f"{EL['oslo']['ns_pct']:.3f} / {EL['oslo']['eo_pct']:.3f}")
    a.cierto(abs(EL["bogota"]["area_pct"] - 100 * (MU["razon_med"] - 1)) < 0.05,
             "y el área de Bogotá es la mediana de los municipios",
             f"{EL['bogota']['area_pct']:.4f} % vs {100 * (MU['razon_med'] - 1):.4f} %")
    DI = D["medir"]["distancias"]
    EX = DI["esfera_exceso"]
    a.igual(EX["pct_med"], -DI["dif_pct_med"],
            "distancias: el exceso mediano es la diferencia, con signo", tol=1e-9)
    a.cierto(EX["pct_rango"][0] < EX["pct_med"] < EX["pct_rango"][1]
             and abs(EX["pct_med"]) > 0.5 * ME["dif_esfera_pct"]
             and min(EL["eo_pct"][:2]) - 0.02 < EX["pct_rango"][0]
             and EX["pct_rango"][1] < max(EL["ns_pct"][:2]) + 0.02,
             "distancias: como el área, entre el E-O y el N-S locales",
             f"{EX['pct_rango'][0]:.3f} … {EX['pct_med']:.3f} … {EX['pct_rango'][1]:.3f} %")
    a.cierto(50 < EX["pct_pares_mas_larga"] <= 100,
             "en la mayoría de los pares la esfera sale más larga",
             f"{EX['pct_pares_mas_larga']:.2f} %")

    # La discrepancia declarada: el auditor la LEE. Declarada = material
    # didáctico; sin declarar = fallo.
    disc = D["discrepancias"]
    a.cierto(len(disc) >= 2, "el capítulo declara sus discrepancias", f"{len(disc)}")
    a.cierto(any("s2" in d["que"] or "s2" in d["motivo"] for d in disc),
             "y una de ellas es la de s2")
    for k, d in enumerate(disc):
        a.cierto(all(d.get(c) for c in ("que", "motivo", "donde", "como_recuperar")),
                 f"discrepancia {k + 1}: trae qué, por qué, dónde y cómo recuperar")

    # -----------------------------------------------------------------
    a.titulo("Módulo 7 · formatos vectoriales")
    F = D["formatos"]
    # QUIÉN LES CAMBIA EL NOMBRE A LOS CAMPOS (ronda 1, 2026-12-03). El capítulo, y este auditor
    # con él, decían que «GDAL no los trunca: los desfigura quitándoles vocales». Es al revés: quien
    # abrevia es `sf::st_write` (con `abbreviate()`, antes de llamar a GDAL), y GDAL TRUNCA. Lo de
    # sf solo lo puede medir R, y aquí se comprueba su análisis; lo de GDAL sí se mide, escribiendo
    # con GeoPandas —que no pasa por sf— una capa con los mismos nombres de campo.
    SH = F["shapefile"]
    a.salta("que sf abrevie con abbreviate() y avise",
            "es código de R: aquí se audita el análisis de lo que devolvió, no el comportamiento")
    a.igual(SH["n_archivos"], 4,
            "el shapefile son cuatro archivos (.shp .shx .dbf .prj)")
    a.cierto(not SH["tiene_cpg"] and not SH["tiene_cpg_gdal"] and SH["tiene_cpg_con_encoding"]
             and SH["cpg_dice"] == "UTF-8",
             "sin .cpg por defecto; aparece al pedir la codificación",
             f"sf {SH['tiene_cpg']} · ogr2ogr {SH['tiene_cpg_gdal']} · con ENCODING {SH['tiene_cpg_con_encoding']}")
    a.cierto(SH["n_campos_largos"] > 0,
             "hay campos con nombre de más de 10 caracteres",
             f"{SH['n_campos_largos']} de {SH['n_campos']}")
    a.cierto(SH["truncado_simple"] is False,
             "y sf no los TRUNCA: los abrevia quitándoles vocales")
    antes, n_sf, n_gd = SH["nombres_antes"], SH["nombres_sf"], SH["nombres_gdal"]
    a.cierto(len(antes) == len(n_sf) == len(n_gd) == SH["n_campos"]
             and len(set(n_sf)) == len(n_sf) and all(len(x) <= 10 for x in n_sf + n_gd),
             "las tres listas de nombres: mismos campos, únicos, ≤ 10")
    a.igual(sum(x != y for x, y in zip(antes, n_sf)), SH["n_cambiados_sf"], "nombres que cambia sf")
    a.igual(sum(x != y and len(x) <= 10 for x, y in zip(antes, n_sf)), SH["n_cortos_cambiados_sf"],
            "de ellos, los que no pasaban de 10 caracteres")
    a.cierto(SH["n_cortos_cambiados_sf"] > 0, "sf cambia también nombres que cabían",
             f"{SH['n_cortos_cambiados_sf']}")
    a.igual(sum(x != y for x, y in zip(antes, n_gd)), SH["n_cambiados_gdal"], "nombres que cambia GDAL")
    a.cierto(n_gd == [x[:10] for x in antes] and SH["gdal_trunca"] is True
             and SH["n_cambiados_gdal"] == SH["n_campos_largos"],
             "GDAL TRUNCA a diez, y solo los largos", f"{SH['n_cambiados_gdal']} de {SH['n_campos']}")
    a.cierto(bool(SH["aviso_sf"]) and "abbreviated" in SH["aviso_sf"]
             and len(SH["avisos_gdal"]) == SH["n_cambiados_gdal"],
             "los dos caminos avisan: sf una vez, GDAL campo a campo", SH["aviso_sf"])
    # GeoPandas, de verdad: mismos nombres de campo, escritos y releídos.
    import tempfile as _tf
    from shapely.geometry import Point as _Pt
    with _tf.TemporaryDirectory(prefix="audita_cap2_shp_") as _d:
        _g = gpd.GeoDataFrame({nm: ["x"] for nm in antes}, geometry=[_Pt(-74.07, 4.71)], crs=4326)
        with _w.catch_warnings(record=True) as _rec:
            _w.simplefilter("always")
            _g.to_file(pathlib.Path(_d) / "p.shp")
        _vuelta = [c for c in gpd.read_file(pathlib.Path(_d) / "p.shp").columns if c != "geometry"]
        _cpg = (pathlib.Path(_d) / "p.cpg").exists()
        _avisa = any("truncated" in str(x.message) or "laundered" in str(x.message) for x in _rec)
    a.cierto(_vuelta == n_gd, "GeoPandas (GDAL sin sf) da los nombres «de GDAL» del JSON",
             ", ".join(_vuelta[:3]) + "…")
    a.cierto(_cpg and _avisa, "y GeoPandas escribe el .cpg y avisa del truncado",
             f".cpg {_cpg} · aviso {_avisa}")
    BQ = SH["bloque"]
    i_des = antes.index("desercion_escolar_2024") if "desercion_escolar_2024" in antes else -1
    a.cierto(i_des >= 0 and BQ["tercero"] == n_sf[i_des] and BQ["tercero_gdal"] == n_gd[i_des]
             and BQ["nombres"][2] == BQ["tercero"] and BQ["n_archivos"] == SH["n_archivos"],
             "el bloque de código anuncia el nombre de SU campo", f"{BQ['tercero']} · {BQ['tercero_gdal']}")
    # POR QUÉ LLEGAN LAS TILDES (V-04): el .dbf lleva un byte de página de códigos y el texto va en
    # Latin-1. Leerlo ignorando ese byte es cosa de R; aquí, que cuadre con lo que se publica.
    COD = SH["codificacion"]
    a.cierto(len(COD["ldid"]) == 2 and COD["ldid"][0] == COD["ldid"][1] and COD["ldid"][0] > 0
             and COD["texto_en"] == "Latin-1"
             and len(COD["ejemplo"].encode("latin-1")) < len(COD["ejemplo"].encode("utf-8"))
             and COD["n_rotos_sin_ldid"] == SH["n_con_tilde"],
             "shapefile: página de códigos en el .dbf, texto en Latin-1",
             f"LDID {COD['ldid'][0]} · {COD['n_rotos_sin_ldid']} rotos si se ignora")
    a.cierto(SH["tildes_sobreviven"] == F["n_rasgos"] and SH["tipo_fecha_despues"] == "Date"
             and SH["tipo_logico_despues"] == "integer",
             "las tildes y la fecha sobreviven; el lógico vuelve entero",
             f"{SH['tildes_sobreviven']} de {F['n_rasgos']} · {SH['tipo_logico_despues']}")
    for j, (antes, despues) in enumerate(zip(F["shapefile"]["ejemplos_antes"],
                                             F["shapefile"]["ejemplos_despues"])):
        a.cierto(len(despues) <= 10 and despues != antes[:10],
                 f"campo {j + 1}: «{antes}» -> «{despues}»")
    a.cierto(F["shapefile"]["tipo_fecha_despues"] != "Date" or
             F["gpkg"]["tipo_fecha_despues"] == "Date",
             "el GeoPackage conserva el tipo fecha")
    a.cierto(F["gpkg"]["nombres_intactos"] is True,
             "y el GeoPackage conserva los nombres enteros")
    a.cierto(F["geojson"]["bytes"] > F["shapefile"]["bytes"],
             "GeoJSON pesa más que el shapefile",
             f"×{F['geojson']['razon_sobre_shp']:.4f}")
    # R3, segunda pasada (V-08): una sola unidad en todo el capítulo, el MB decimal de
    # `tam_archivo()` (10⁶ bytes). Antes este control dividía por 2²⁰: se reescribió, con su mutante.
    a.cerca((CRUDO / "COL_ADM2.geojson").stat().st_size / 1e6,
            F["pais"]["geojson_mb"], "el GeoJSON nacional, medido en disco (MB de 10⁶ bytes)", rel=1e-6)
    a.cerca((PROCESADO / "colombia_adm2.gpkg").stat().st_size / 1e6,
            F["pais"]["gpkg_mb"], "el GeoPackage nacional, medido en disco (MB de 10⁶ bytes)", rel=1e-6)
    a.igual(F["pais"]["geojson_mb"] / F["pais"]["gpkg_mb"], F["pais"]["razon"],
            "y la razón entre los dos", tol=1e-6)

    # -----------------------------------------------------------------
    a.titulo("Módulo 8 · lon/lat invertidos")
    CS = D["csv_sf"]
    lon = est["lon"].values; lat = est["lat"].values
    a.igual(float(lon.mean()), CS["centroide_bien"][0], "centroide correcto, longitud", tol=1e-6)
    a.igual(float(lat.mean()), CS["centroide_bien"][1], "centroide correcto, latitud", tol=1e-6)
    a.igual(CS["centroide_mal"][0], CS["centroide_bien"][1],
            "al invertir, la longitud pasa a ser la latitud media", tol=1e-9)
    d = GEOD.inv(lon, lat, lat, lon)[2] / 1000
    a.igual(float(np.mean(d)), CS["desplazamiento_km_med"],
            "desplazamiento medio al invertir (km)", tol=1e-3)
    a.igual(float(np.min(d)), CS["desplazamiento_km_min"], "el mínimo", tol=1e-3)
    a.igual(float(np.max(d)), CS["desplazamiento_km_max"], "el máximo", tol=1e-3)
    a.cierto(CS["desplazamiento_km_min"] > 8000,
             "ninguna estación se queda ni medianamente cerca",
             f"mínimo {CS['desplazamiento_km_min']:.1f} km")
    a.igual(sum(CS["destino"]["n"]), CS["n"], "el destino reparte las 361")
    a.igual(CS["n_en_colombia"], 0, "NINGUNA cae en Colombia al invertir")
    a.cierto("la Antártida" in CS["destino"]["nombre"],
             "y la mayoría aterriza en la Antártida",
             f"{max(CS['destino']['n'])} de {CS['n']}")
    a.cierto(all(-90 <= v <= 90 for v in (CS["caja_mal"][1], CS["caja_mal"][3])),
             "las invertidas siguen siendo latitudes válidas",
             "por eso nadie avisa")
    a.cierto(CS["hubo_aviso"] is False, "st_as_sf no dio ni un aviso")
    # LA COMA DECIMAL NO PASA «SIN RUIDO» (ronda 1): as.numeric avisa y st_as_sf se detiene; lo
    # que hace desaparecer las filas es quitarlas después. La cadena es de R; aquí se comprueba
    # que cuadre consigo misma y que el ejemplo se lea bien diciéndole a pandas cuál es el decimal.
    CD = CS["coma_decimal"]
    a.igual(CD["n_na"], 5,
            "y la coma decimal convierte las cinco coordenadas en NA")
    a.cierto(CD["clase_leida"] == "character" and CD["as_numeric_avisa"] is True
             and bool(CD["as_numeric_aviso"]) and bool(CD["st_as_sf_error"]),
             "coma decimal: texto, aviso de as.numeric, error de sf", CD["st_as_sf_error"])
    a.cierto(CD["n_na"] == CD["n_filas"] and CD["n_filas_tras_na_omit"] == 0
             and CD["n_bien_con_dec"] == CD["n_filas"] and CD["clase_con_dec"] == "numeric",
             "coma decimal: todas NA, 0 tras na.omit, todas con dec")
    # LO QUE PASA TRAS QUITAR LOS NA (V-02). Con cero filas no hay silencio: st_as_sf avisa y
    # plot se detiene. El silencio es del archivo mezclado. Y el aviso de as.numeric viaja en dos
    # idiomas, porque R base lo traduce. La cadena es de R; aquí se rehace la cuenta del archivo
    # mezclado con pandas y se comprueba que lo demás cuadre consigo mismo.
    VC, MZ = CD["vacio"], CD["mezcla"]
    a.cierto(VC["st_as_sf_avisa"] is True and len(VC["st_as_sf_avisos"]) >= 1
             and len(VC["st_as_sf_avisos_en"]) == len(VC["st_as_sf_avisos"])
             and bool(VC["plot_error"]) and bool(VC["plot_error_en"]),
             "coma decimal, 0 filas: st_as_sf avisa y plot se detiene", str(VC["plot_error_en"]))
    filas_m, con_coma_m, quedan_m = MZ["recuento"]
    mezcla = pd.DataFrame({"lon": [f"{v:.5f}".replace(".", ",") if i in (0, 2, 4) else f"{v:.5f}"
                                   for i, v in enumerate(lon[:5])]})
    quedan_py = int(pd.to_numeric(mezcla["lon"], errors="coerce").notna().sum())
    a.cierto(filas_m == 5 and quedan_py == quedan_m and filas_m - con_coma_m == quedan_m
             and MZ["st_as_sf_avisa"] is False and MZ["clase_leida"] == "character",
             "coma decimal, archivo mezclado: pasan las demás, calladas",
             f"{quedan_m} de {filas_m}")
    a.cierto(bool(CD["as_numeric_aviso_en"]) and CD["as_numeric_aviso_en"].isascii()
             and "NA" in CD["as_numeric_aviso_en"] and "NA" in CD["as_numeric_aviso"],
             "el aviso de as.numeric viaja también en inglés", CD["as_numeric_aviso_en"])
    import io as _io
    _leido = pd.read_csv(_io.StringIO("lon\n" + CD["ejemplo_lon"] + "\n"), sep=";", decimal=",")
    a.igual(float(_leido["lon"][0]), round(float(lon[0]), 5),
            "coma decimal: el ejemplo, leído con decimal=','", tol=1e-9)
    # EL ORDEN DE LOS EJES (ronda 1): el registro pone la latitud primero en 4326, sf no le hace
    # caso y pyproj sí, salvo `always_xy`. Se mide con pyproj: los ejes, y Bogotá en 9377 por los
    # dos caminos, que tienen que dar el mismo punto con las coordenadas en el otro orden.
    EJ = CS["ejes"]
    a.cierto(EJ["e4326"] == [e.direction for e in pyproj.CRS(4326).axis_info] == ["north", "east"]
             and EJ["yx_4326"] is True,
             "EPSG:4326 pone la LATITUD primero", f"{EJ['e4326']}")
    a.cierto(EJ["crs84"] == [e.direction for e in pyproj.CRS("OGC:CRS84").axis_info] == ["east", "north"]
             and EJ["yx_crs84"] is False,
             "OGC:CRS84 pone la longitud primero", f"{EJ['crs84']}")
    a.cierto(EJ["sf_obedece_al_registro"] is False, "sf no obedece al registro (st_axis_order FALSE)")
    con = pyproj.Transformer.from_crs(4326, 9377, always_xy=True).transform(-74.0721, 4.7110)
    sin_ = pyproj.Transformer.from_crs(4326, 9377).transform(4.7110, -74.0721)
    a.cierto(max(abs(con[0] - EJ["bogota_9377"][0]), abs(con[1] - EJ["bogota_9377"][1])) < 1e-3,
             "Bogotá en 9377 con always_xy: (este, norte) como en R", f"{con[0]:.1f}, {con[1]:.1f}")
    a.cierto(max(abs(sin_[0] - con[1]), abs(sin_[1] - con[0])) < 1e-6,
             "sin always_xy, pyproj toma y devuelve el otro orden", f"{sin_[0]:.1f}, {sin_[1]:.1f}")
    _cab = (CRUDO / "COL_ADM2.geojson").open(encoding="utf-8").read(400)
    a.cierto(EJ["geojson_declara"] in _cab and EJ["geojson_declara"].endswith("CRS84"),
             "el GeoJSON crudo declara OGC:CRS84", EJ["geojson_declara"])

    # -----------------------------------------------------------------
    a.titulo("Módulo 9 · error posicional y su sesgo")
    PO = D["posicional"]
    sedes = pd.read_csv(SALIDAS / "cap2_sedes.csv")
    a.igual(len(sedes), PO["n_sedes"], "sedes del CSV exportado")
    for r in PO["redondeos"]:
        dg = int(r["decimales"])
        n_pos = len(set(zip(np.round(sedes["lon"].values, dg),
                            np.round(sedes["lat"].values, dg))))
        a.igual(n_pos, r["n_posiciones"],
                f"posiciones distintas al redondear a {dg} decimales")
        a.cierto(r["desplaz_med_m"] > 0, f"y el desplazamiento medio a {dg} dec es positivo",
                 f"{r['desplaz_med_m']:.2f} m")
    a.cierto(PO["redondeos"][2]["n_posiciones"] < PO["n_sedes"] / 5,
             "con dos decimales quedan menos de n/5 posiciones",
             f"{PO['redondeos'][2]['n_posiciones']} de {PO['n_sedes']}")
    a.igual(PO["n_sedes"] / PO["redondeos"][2]["n_posiciones"],
            PO["sedes_por_posicion_2dec"], "sedes por posición", tol=1e-6)
    # EL ANCLA EXTERNA: la fuente del MEN que T0.4 descartó tenía dos
    # decimales de verdad, y allí la densidad fue 2 403/398. Degradar
    # nuestro dato bueno tiene que reproducirla.
    men = PO["men_descartada"]
    a.igual(men["n_sedes"] / men["n_posiciones"], men["sedes_por_posicion"],
            "la densidad de la fuente descartada del MEN", tol=1e-6)
    a.cierto(abs(PO["sedes_por_posicion_2dec"] / men["sedes_por_posicion"] - 1) < 0.25,
             "y nuestra degradación la reproduce",
             f"{PO['sedes_por_posicion_2dec']:.4f} vs {men['sedes_por_posicion']:.4f}")
    # El ruido tiene que crecer monótonamente
    sig = [r["sigma_m"] for r in PO["ruidos"]]
    pct = [r["pct_cambian"] for r in PO["ruidos"]]
    a.cierto(sig == sorted(sig) and pct == sorted(pct),
             "más ruido, más reasignaciones: la relación es monótona", str(pct))
    SG = PO["sesgo"]
    a.cierto(SG["n_replicas"] >= 100,
             "el sesgo se mide con réplicas, no con una realización",
             f"{SG['n_replicas']}")
    a.cierto(SG["emc_global_pct"] < SG["tasa_global_pct"] / 20,
             "y el error de Monte Carlo es pequeño frente a la tasa",
             f"{SG['emc_global_pct']:.4f} vs {SG['tasa_global_pct']:.4f}")
    a.igual(len(SG["localidad"]), SG["n_localidades_con_30"],
            "las localidades del cuadro del sesgo")
    a.cierto(all(SG["tasa_pct"][i] >= SG["tasa_pct"][i + 1]
                 for i in range(len(SG["tasa_pct"]) - 1)),
             "el cuadro va ordenado de peor a mejor")
    a.igual(max(SG["tasa_pct"]), SG["tasa_max_pct"], "la tasa máxima", tol=1e-6)
    a.igual(min(SG["tasa_pct"]), SG["tasa_min_pct"], "la mínima", tol=1e-6)
    a.cierto(SG["tasa_max_pct"] / SG["tasa_min_pct"] > 5,
             "el mismo error cuesta MUY distinto según la localidad",
             f"×{SG['razon_max_min']:.4f}")
    # La correlación con perímetro/área, recalculada desde los vectores
    tasa = np.array(SG["tasa_pct"]); comp = np.array(SG["compacidad"])
    a.igual(float(np.corrcoef(tasa, comp)[0, 1]), SG["corr_pearson"],
            "correlación de la tasa con perímetro/área", tol=1e-6)
    a.cierto(SG["corr_pearson"] > 0.4,
             "y es sustancial: el sesgo es GEOMÉTRICO",
             f"Pearson {SG['corr_pearson']:.5f}, Spearman {SG['corr_spearman']:.5f}")
    a.cierto(PO["por_estrato"]["monotono_en_estrato"] is False,
             "por estrato NO hay patrón monótono",
             "y eso también se publica")

    # LA CURVA DEL SIMULADOR `degradar` (2026-10-27). Hasta entonces unía las tres realizaciones
    # únicas de `ruidos` y su pie decía «cada punto es un promedio sobre réplicas»; en 150 m daba
    # otra cifra que la tasa global de su propia lectura. Ahora cada σ promedia `n_replicas`
    # realizaciones y el punto de la σ del sesgo ES esa tasa global. Aquí se rehace la curva con
    # OTRO generador: el mismo modelo —ruido gaussiano isótropo en metros de EPSG:9377 sobre las
    # sedes del CSV, reasignadas contra las localidades— con numpy, y cada punto tiene que caer a
    # menos de cuatro errores de Monte Carlo combinados del de R. No comparte semilla ni RNG: si la
    # curva viniera de otro modelo, o de una sola realización, aquí se vería.
    CV = PO["curva"]
    a.cierto(CV["sigma_m"] == sig, "la curva barre las mismas σ que la prosa",
             f"{CV['sigma_m']}")
    a.igual(CV["n_replicas"], SG["n_replicas"], "y con las réplicas del sesgo")
    i_sg = CV["sigma_m"].index(SG["sigma_m"]) if SG["sigma_m"] in CV["sigma_m"] else -1
    a.cierto(i_sg >= 0 and abs(CV["pct_medio"][i_sg] - SG["tasa_global_pct"]) < 1e-9
             and abs(CV["emc_pct"][i_sg] - SG["emc_global_pct"]) < 1e-9,
             "el punto de la σ del sesgo es la tasa global y su error",
             f"σ = {SG['sigma_m']} m: {CV['pct_medio'][i_sg] if i_sg >= 0 else '—'} "
             f"vs {SG['tasa_global_pct']}")
    a.cierto(all(p < q for p, q in zip(CV["pct_medio"], CV["pct_medio"][1:])),
             "la curva sube con σ, que es lo que dice su descripción", str(CV["pct_medio"]))
    import shapely
    loc9 = gpd.read_file(PROCESADO / "bogota_localidades.gpkg").to_crs(9377)
    pol9 = list(loc9.geometry)
    for g in pol9:
        shapely.prepare(g)
    xs, ys = sedes["x_9377"].to_numpy(float), sedes["y_9377"].to_numpy(float)

    def _localidad(x, y):
        out = np.full(len(x), -1)
        for j, g in enumerate(pol9):
            out[shapely.contains_xy(g, x, y)] = j
        return out

    verdad = _localidad(xs, ys)
    rng = np.random.default_rng(SEMILLA_AUDITOR)
    for s_m, p_r, e_r, ru in zip(CV["sigma_m"], CV["pct_medio"], CV["emc_pct"], PO["ruidos"]):
        tg = np.array([np.mean(_localidad(xs + rng.normal(0, s_m, len(xs)),
                                          ys + rng.normal(0, s_m, len(ys))) != verdad)
                       for _ in range(CV["n_replicas"])]) * 100
        p_py, e_py = float(tg.mean()), float(tg.std(ddof=1) / math.sqrt(len(tg)))
        a.cierto(abs(p_py - p_r) <= 4 * math.hypot(e_r, e_py),
                 f"σ = {s_m} m: la curva de R sale también en Python",
                 f"R {p_r:.4f} ± {e_r:.4f} · Python {p_py:.4f} ± {e_py:.4f}")
        # Y la realización única que cita la prosa es UNA de esas realizaciones: tiene que caer
        # dentro del reparto, a menos de cuatro desviaciones de réplica de la media.
        a.cierto(abs(ru["pct_cambian"] - p_r) <= 4 * e_r * math.sqrt(CV["n_replicas"]),
                 f"σ = {s_m} m: la realización de la prosa cae en el reparto",
                 f"{ru['pct_cambian']:.4f} contra {p_r:.4f} ± {e_r * math.sqrt(CV['n_replicas']):.4f} por réplica")

    # -----------------------------------------------------------------
    a.titulo("Módulo 10 · topología y DE-9IM")
    TP = D["topologia"]
    lazo = Polygon([(0, 0), (2, 2), (2, 0), (0, 2), (0, 0)])
    a.cierto(not lazo.is_valid, "shapely también dice que el lazo es inválido")
    a.igual(lazo.area, TP["lazo"]["area_antes"],
            "y su área es CERO, sin dar ningún error", tol=1e-12)
    from shapely.validation import make_valid
    a.igual(make_valid(lazo).area, TP["lazo"]["area_despues"],
            "tras repararlo, el área es 2", tol=1e-9)
    a.igual(TP["lazo"]["n_partes_despues"], 2,
            "y el polígono se ha convertido en dos triángulos")
    # EL CERO ES DEL LAZO SIMÉTRICO (ronda 1, 2026-12-03). El capítulo enseñaba «el área de una
    # geometría inválida es cero», y que un vértice repetido invalida. Los tres casos que R
    # publica se rehacen con shapely, que es otro envoltorio de GEOS.
    LA, HF, VR = TP["lazo_asimetrico"], TP["hueco_fuera"], TP["vertice_repetido"]
    asim = Polygon([(0, 0), (3, 3), (3, 0), (0, 1)])
    a.cierto(not asim.is_valid and LA["valido"] is False, "el lazo asimétrico también es inválido")
    a.igual(asim.area, LA["area"], "lazo asimétrico: el área que devuelve, y NO es cero", tol=1e-9)
    a.igual(make_valid(asim).area, LA["area_reparada"], "lazo asimétrico: el área reparada", tol=1e-9)
    a.cierto(0 < LA["area"] < LA["area_reparada"] and LA["area_avisa"] is False,
             "lazo asimétrico: un área plausible, menor y sin aviso",
             f"{LA['area']} donde había {LA['area_reparada']}")
    hueco = Polygon([(0, 0), (4, 0), (4, 4), (0, 4)], [[(5, 5), (6, 5), (6, 6), (5, 6)]])
    a.cierto(not hueco.is_valid and HF["valido"] is False, "el hueco fuera del exterior es inválido")
    a.igual(hueco.area, HF["area"], "hueco fuera: el área que devuelve", tol=1e-9)
    a.igual(make_valid(hueco).area, HF["area_reparada"], "hueco fuera: el área reparada", tol=1e-9)
    repe = Polygon([(0, 0), (4, 0), (4, 0), (4, 4), (0, 4)])
    a.cierto(repe.is_valid and VR["valido"] is True and VR["area"] == VR["area_reparada"] == repe.area,
             "un vértice repetido NO invalida el polígono", f"área {repe.area}")
    a.cierto(TP["lazo"]["area_avisa"] is False and bool(TP["lazo"]["area_lonlat_s2_error"]),
             "lazo: sin aviso en el plano, error con s2 en lon/lat",
             TP["lazo"]["area_lonlat_s2_error"])
    # El silencio no es «del plano» (V-05): en lon/lat, con s2 apagado, el lazo vuelve a dar 0. La
    # geodésica de pyproj da lo mismo: las dos mitades se cancelan también sobre el elipsoide.
    LS = TP["lazo"]["lonlat_sin_s2"]
    a.cierto(LS["avisa"] is False and LS["area"] == 0 and area_geod(lazo) < 1e-3,
             "lazo en lon/lat sin s2: otra vez 0, y sin avisar",
             f"R {LS['area']} · pyproj {area_geod(lazo):.2e} m²")
    a.igual(len(mun[~mun.is_valid]), TP["municipios"]["n_invalidos"],
            "geometrías inválidas en la capa municipal")
    a.igual(TP["municipios"]["n_invalidos"], 0, "y son cero")

    A = Polygon([(0, 0), (4, 0), (4, 4), (0, 4)])
    CASOS = {
        "disjuntos": Polygon([(6, 6), (8, 6), (8, 8), (6, 8)]),
        "tocan": Polygon([(4, 0), (6, 0), (6, 4), (4, 4)]),
        "solapan": Polygon([(2, 2), (6, 2), (6, 6), (2, 6)]),
        "contiene": Polygon([(1, 1), (3, 1), (3, 3), (1, 3)]),
        "iguales": Polygon([(0, 0), (4, 0), (4, 4), (0, 4)]),
        # R2 (C2-14): la sexta, la traspuesta de «contiene», con A dentro de B.
        "dentro": Polygon([(-1, -1), (5, -1), (5, 5), (-1, 5)]),
    }
    PRED = {"st_disjoint": "disjoint", "st_touches": "touches", "st_overlaps": "overlaps",
            "st_contains": "contains", "st_equals": "equals", "st_within": "within"}
    DE = TP["de9im"]
    a.igual(len(DE["caso"]), len(CASOS), "DE-9IM: seis casos (los cinco canónicos y «dentro»)")
    for j, nm in enumerate(DE["caso"]):
        a.cierto(A.relate(CASOS[nm]) == DE["matriz"][j],
                 f"DE-9IM de «{nm}» según shapely",
                 f"{A.relate(CASOS[nm])} / {DE['matriz'][j]}")
        # El predicado que la tabla nombra para cada caso es VERDADERO en shapely, y la caja con
        # la que el simulador dibuja B es la del polígono (R2: las cajas viajan en el JSON).
        pr = DE["predicado"][j]
        a.cierto(pr in PRED and getattr(A, PRED[pr])(CASOS[nm]),
                 f"DE-9IM de «{nm}»: su predicado, en shapely")
        a.cierto(list(CASOS[nm].bounds) == DE["caja_b"][j], f"DE-9IM de «{nm}»: la caja de B",
                 f"{list(CASOS[nm].bounds)} / {DE['caja_b'][j]}")
    a.cierto(list(A.bounds) == DE["caja_a"], "DE-9IM: la caja de A", str(DE["caja_a"]))
    a.cierto(len(set(DE["matriz"])) == len(DE["matriz"]),
             "las seis matrices son distintas entre sí")
    # «dentro» es «contiene» con A y B intercambiados: su matriz es la traspuesta.
    _tr = lambda m: "".join(m[3 * c + f] for f in range(3) for c in range(3))
    a.cierto(DE["matriz"][DE["caso"].index("dentro")] == _tr(DE["matriz"][DE["caso"].index("contiene")]),
             "«dentro» es la traspuesta de «contiene»")

    # EL BUFFER, MEDIDO IGUAL EN LOS TRES SISTEMAS (ronda 1, 2026-12-03). Estaba mal rotulado por
    # tres sitios: el área de 9377 se publicaba como «real» y era la PLANA de un polígono de 120
    # lados; su radio era un «1000.00 m» escrito en el JavaScript; y la barra «grados sobre 4326»
    # era un buffer de 1 cm, porque con s2 `dist` va en metros. Aquí se rehace con shapely (mismo
    # número de lados) y pyproj: el área, geodésica; el radio, del centro a cada vértice.
    from shapely.geometry import Point
    BF = TP["buffer"]
    lon0, lat0 = -74.0721, 4.7110

    def _buffer_real(epsg, dist):
        if epsg == 4326:
            b = Point(lon0, lat0).buffer(dist, quad_segs=BF["pedido"]["n_lados"] // 4)
            xy = list(b.exterior.coords)
            plano = b.area
        else:
            ida = pyproj.Transformer.from_crs(4326, epsg, always_xy=True)
            vuelta = pyproj.Transformer.from_crs(epsg, 4326, always_xy=True)
            b = Point(*ida.transform(lon0, lat0)).buffer(dist, quad_segs=BF["pedido"]["n_lados"] // 4)
            xy = [vuelta.transform(x, y) for x, y in b.exterior.coords]
            plano = b.area
        radios = [GEOD.inv(lon0, lat0, x, y)[2] for x, y in xy[:-1]]
        i_ns = max(range(len(radios)), key=lambda k: abs(xy[k][1] - lat0))
        i_eo = max(range(len(radios)), key=lambda k: abs(xy[k][0] - lon0))
        return {"plano": plano, "real": area_geod(Polygon(xy)), "min": min(radios), "max": max(radios),
                "media": sum(radios) / len(radios), "ns": radios[i_ns], "eo": radios[i_eo],
                "n": len(xy) - 1}

    B9, B8, BL = BF["e9377"], BF["e3857"], BF["lonlat"]
    R_NOM, N_LADOS = BF["pedido"]["radio_nominal_m"], BF["pedido"]["n_lados"]
    b9, b8, bg = _buffer_real(9377, R_NOM), _buffer_real(3857, R_NOM), _buffer_real(4326, BL["dist"])
    a.igual(b9["n"], N_LADOS, "buffer: lados del polígono")
    a.igual(b9["plano"] / 1e6, BF["m9377_area_km2"], "buffer en 9377: área PLANA (km²)", tol=1e-8)
    a.igual(N_LADOS / 2 * math.sin(2 * math.pi / N_LADOS), BF["m9377_area_km2"],
            "que es la del polígono regular, no pi", tol=1e-8)
    a.cierto(BF["m9377_area_km2"] < math.pi - 1e-3, "y queda por debajo de pi",
             f"{BF['m9377_area_km2']:.5f} < {math.pi:.5f}")
    a.cerca(b9["real"] / 1e6, B9["area_real_km2"], "buffer en 9377: área REAL (km²)", rel=1e-6)
    a.igual(b9["media"], B9["radio_real_m"], "buffer en 9377: radio real medio (m)", tol=1e-3)
    a.cierto(abs(b9["min"] - B9["radio_rango_m"][0]) < 1e-3 and abs(b9["max"] - B9["radio_rango_m"][1]) < 1e-3
             and B9["radio_rango_m"][0] > R_NOM,
             "buffer en 9377: un círculo de algo MÁS de 1 000 m",
             f"{B9['radio_rango_m'][0]:.3f} a {B9['radio_rango_m'][1]:.3f}")
    a.cerca(b8["real"] / 1e6, BF["m3857_area_real_km2"], "buffer en 3857: área real (km²)", rel=1e-6)
    a.igual(b8["media"], BF["m3857_radio_real_m"], "buffer en 3857: radio real medio (m)", tol=1e-3)
    a.cierto(abs(b8["min"] - B8["radio_rango_m"][0]) < 1e-3 and abs(b8["max"] - B8["radio_rango_m"][1]) < 1e-3
             and abs(b8["ns"] - B8["radio_ns_m"]) < 1e-3 and abs(b8["eo"] - B8["radio_eo_m"]) < 1e-3,
             "buffer en 3857: radios mínimo, máximo, N-S y E-O",
             f"{b8['min']:.2f} a {b8['max']:.2f}")
    a.cierto(B8["radio_rango_m"][1] < R_NOM and B8["radio_ns_m"] < B8["radio_eo_m"],
             "el buffer «de 1 000 m» en 3857 mide menos y no es redondo",
             f"N-S {B8['radio_ns_m']:.2f} · E-O {B8['radio_eo_m']:.2f}")
    SS2, CS2 = BL["sin_s2"], BL["con_s2"]
    a.cerca(bg["real"] / 1e6, SS2["area_real_km2"], "buffer de 0.01° sin s2: área real (km²)", rel=1e-6)
    a.cierto(abs(bg["ns"] - SS2["radio_m"]["ns"]) < 1e-3 and abs(bg["eo"] - SS2["radio_m"]["eo"]) < 1e-3,
             "buffer de 0.01° sin s2: radios N-S y E-O (m)",
             f"{bg['ns']:.1f} · {bg['eo']:.1f}")
    a.cierto(abs(bg["min"] - SS2["radio_rango_m"][0]) < 1e-3 and abs(bg["max"] - SS2["radio_rango_m"][1]) < 1e-3,
             "buffer de 0.01° sin s2: radio mínimo y máximo (m)",
             f"{bg['min']:.2f} a {bg['max']:.2f}")
    a.cierto(bool(SS2["avisos"]), "y sin s2 sf avisa de que buferea grados", str(SS2["avisos"]))
    a.cierto(CS2["area_m2"] < 1 and CS2["avisa"] is False,
             "con s2, ese 0.01 son METROS: menos de 1 m², y sin aviso",
             f"{CS2['area_m2']:.6f} m²")
    # El buffer de s2 no es un círculo (V-11): se publica cuántas veces ocupa lo que el círculo.
    VCI = CS2["veces_el_circulo"]
    a.cierto(abs(VCI[0] - CS2["area_m2"] / (math.pi * BL["dist"] ** 2)) < 1e-6
             and abs(VCI[1] - CS2["area_real_1000_km2"] / math.pi) < 1e-6 and VCI[0] > 1.5 > VCI[1] > 1,
             "buffer de s2: veces el círculo, a 1 cm y a 1 000 m", f"{VCI[0]:.3f} · {VCI[1]:.5f}")
    # La barra de s2 a 1 000 m (R2, C2-06): la teselación no se rehace, pero el rango tiene que
    # rodear al radio pedido sin alejarse más que el 3857, y quedar dentro de lo que dice la prosa.
    RS = CS2["radio_rango_1000_m"]
    a.cierto(RS[0] < R_NOM < RS[1] and RS[1] - RS[0] > B9["radio_rango_m"][1] - B9["radio_rango_m"][0]
             and abs(RS[0] - R_NOM) < R_NOM * 0.05 and abs(RS[1] - R_NOM) < R_NOM * 0.05,
             "buffer de s2 a 1 000 m: rodea al pedido, más ancho",
             f"{RS[0]:.2f} a {RS[1]:.2f}")
    a.salta("el área exacta del buffer de 1 cm con s2",
            "la teselación de s2 no se puede rehacer aquí: se comprueba el orden de magnitud")

    # -----------------------------------------------------------------
    a.titulo("Módulo 11 · índices y geohash")
    IN = D["ingenieria"]
    J = IN["join"]
    a.igual(J["n_puntos"] * J["n_poligonos"], J["pares_fuerza_bruta"],
            "los pares de la fuerza bruta")
    a.cierto(J["pares_tras_cajas"] < J["pares_fuerza_bruta"] / 5,
             "el filtro de cajas deja menos de un quinto",
             f"×{J['reduccion']:.4f}")
    a.igual(J["pares_fuerza_bruta"] / J["pares_tras_cajas"], J["reduccion"],
            "y la reducción declarada cuadra", tol=1e-6)
    a.cierto(J["aciertos_exactos"] <= J["pares_tras_cajas"],
             "los aciertos exactos son un subconjunto de los candidatos")

    GH = IN["geohash"]
    a.cierto(GH["alfabeto"] == B32, "el alfabeto base-32 es el estándar")
    for v in GH["vectores_canonicos"]:
        n = len(v["esperado"])
        a.cierto(geohash(v["lon"], v["lat"], n) == v["esperado"],
                 f"geohash de ({v['lon']}, {v['lat']}) según esta implementación",
                 f"{geohash(v['lon'], v['lat'], n)} / {v['esperado']}")
        a.cierto(v["obtenido"] == v["esperado"],
                 "y el de R coincide con el vector publicado")
    a.cierto(GH["round_trip"]["completo"] is True,
             "el round-trip cubre todos los puntos",
             f"{GH['round_trip']['n_dentro']} de {GH['round_trip']['n_puntos']}")
    a.igual(GH["round_trip"]["n_dentro"], GH["round_trip"]["n_puntos"],
            "y no se pierde ninguno")
    # El round-trip, rehecho AQUÍ sobre el CSV: es la comprobación que de
    # verdad prueba que las dos implementaciones son la misma.
    for niv in GH["niveles"]:
        L = int(niv["longitud"])
        g = [geohash(lo, la, L) for lo, la in zip(sedes["lon"], sedes["lat"])]
        a.igual(len(set(g)), niv["n_celdas"],
                f"celdas distintas de longitud {L}, recalculadas en Python")
    a.cierto(all(GH["niveles"][i]["celda_ancho_km"] > GH["niveles"][i + 1]["celda_ancho_km"]
                 for i in range(len(GH["niveles"]) - 1)),
             "la celda encoge al alargar el geohash")
    a.cierto(all(f["pct_distinto"] <= GH["frontera"][i + 1]["pct_distinto"]
                 for i, f in enumerate(GH["frontera"][:-1])),
             "más fino el geohash, más vecinos al otro lado")

    # -----------------------------------------------------------------
    a.titulo("Los mapas")
    kb_total = 0.0
    for nombre, mapa in M.items():
        kb_total += audita_geomapa(a, mapa, nombre)
    # 120 KB hasta el 2026-11-02, cuando los mapas del error de 3116 y del
    # sesgo ganaron el nombre de cada unidad (33 departamentos y 20
    # localidades): su tabla de respaldo numeraba las filas 1…33, y la
    # descripción larga necesita los nombres. 120.6 KB; el techo sube a 125.
    # 125 KB hasta la R2 de la mejora del capítulo (2026-12-07): el mapa del mundo ganó la
    # retícula, el borde y una séptima vista (la longitud y la latitud como plano), y el del
    # redondeo, la malla de 0.01°. Medido: de 120.6 KB a 199.1 KB (el del mundo solo pasa de
    # 40.9 a 117.4 KB, bajo su techo propio de 120); el techo del conjunto sube a 205.
    # QUÉ MIDE (verificación de R2, V-13): la suma de `json.dumps` de cada mapa, con los espacios
    # de Python tras «,» y «:». No es la cifra de `genera_cap2.R`, que mide el archivo compacto de
    # jsonlite (167.7 KB el mismo día) y lleva su propio techo, PRESUPUESTO_MAPAS_KB = 176. Tras la
    # segunda pasada esta medida da 200.3 KB: el techo de 205 queda a +2.3 %, dentro del ~5 % que
    # pidió la verificación, y no se sube.
    a.cierto(kb_total <= 205, "el conjunto de mapas cabe en el presupuesto del capítulo",
             f"{kb_total:.1f} KB de 205")

    pm = M["proyecciones_mundo"]
    a.igual(len(pm["vistas"]), 7, "el mapa del mundo trae las siete vistas")
    a.cierto(pm["vistas"][0]["nombre"] == "Equirrectangular (lon/lat tal cual)",
             "y abre con la longitud y la latitud como plano", pm["vistas"][0]["nombre"])
    # La retícula en todas; el borde del rectángulo lon/lat en todas MENOS la azimutal, donde
    # el meridiano ±180° cruza el interior y el borde de verdad es el antípoda: desde la
    # verificación de R2 (V-11) la azimutal trae el SUYO, un anillo alrededor del antípoda,
    # que proyectado queda a la distancia del antípoda (menos el anillo) del centro.
    sin_borde = [v["nombre"] for v in pm["vistas"] if not v.get("borde")]
    a.cierto(all(v.get("reticula") for v in pm["vistas"]) and not sin_borde,
             "retícula y borde en las siete vistas", f"sin borde: {sin_borde}")
    vaz = next((v for v in pm["vistas"] if v["nombre"].startswith("Azimutal")), None)
    # Sin la vista, o sin su anillo o su retícula, se informa y no se revienta (el mutante que
    # quita una vista se llevaba la azimutal y el auditor moría en un StopIteration).
    a.cierto(vaz is not None and bool(vaz.get("borde")) and bool(vaz.get("reticula")),
             "azimutal: la vista está, con su anillo y su retícula")
    if vaz is not None and vaz.get("borde") and vaz.get("reticula"):
        cz, rz_, qz = vaz["caja"], max(vaz["caja"][2] - vaz["caja"][0], vaz["caja"][3] - vaz["caja"][1]), vaz["q"]
        def _dq(f):
            xs = np.array(f[0::2], float) / qz * rz_ + (cz[0] + cz[2]) / 2 - rz_ / 2
            ys = np.array(f[1::2], float) / qz * rz_ + (cz[1] + cz[3]) / 2 - rz_ / 2
            return np.hypot(xs, ys) / 1000
        RMa = D["visto"]["proyecciones_mundo"]
        cxa, cya = RMa["centro_azimutal"]
        d_anti = GEOD.inv(cxa, cya, cxa + 180, -cya)[2] / 1000
        a.igual(RMa["antipoda_km"], d_anti, "azimutal: la distancia al antípoda (pyproj)", tol=1e-3)
        r_b = np.concatenate([_dq(f) for f in vaz["borde"]])
        r_r = np.concatenate([_dq(f) for f in vaz["reticula"]])
        paso_q = rz_ / qz / 1000
        a.cierto(len(vaz["borde"]) == 1 and r_b.max() < d_anti + paso_q and r_b.min() > d_anti - 2 * RMa["anillo_km"] - paso_q
                 and r_r.max() < r_b.max() + paso_q,
                 "azimutal: su borde es el anillo del antípoda, y la retícula queda dentro",
                 f"anillo {r_b.min():.0f}-{r_b.max():.0f} km; antípoda a {d_anti:.0f} km; retícula hasta {r_r.max():.0f}")
        # Y es un anillo, no un manojo de cuerdas: la primera versión (ida y vuelta por lon/lat)
        # tenía todos los vértices en el borde pero saltaba de un lado al otro del disco.
        fb = np.array(vaz["borde"][0], float)
        paso_b = float(np.max(np.hypot(np.diff(fb[0::2]), np.diff(fb[1::2])))) / qz * rz_ / 1000
        a.cierto(paso_b < 2 * math.pi * d_anti / 60,
                 "azimutal: el anillo del antípoda va de vecino en vecino, sin cuerdas",
                 f"tramo más largo {paso_b:.0f} km")
    for v in pm["vistas"]:
        ind = v.get("indicatrices")
        a.cierto(ind is not None, f"{v['nombre']}: trae sus indicatrices")
        if not ind:
            continue
        n = len(ind["x"])
        a.igual(n, P["n_indicatrices"], f"{v['nombre']}: y son las de la rejilla")
        for campo in ("y", "a", "b", "s", "omega", "orient"):
            a.igual(len(ind[campo]), n, f"{v['nombre']}: el vector {campo} tiene n")
        a.cierto(all(x >= y for x, y in zip(ind["a"], ind["b"])),
                 f"{v['nombre']}: a ≥ b en los semiejes",
                 "el semieje mayor nunca es menor que el menor")
        a.cierto(all(o >= 0 for o in ind["omega"]),
                 f"{v['nombre']}: omega nunca es negativa",
                 f"mínima {min(ind['omega']):.2e} (deformación angular)")
        a.cierto(all(s > 0 for s in ind["s"]),
                 f"{v['nombre']}: s siempre es positiva",
                 f"mínima {min(ind['s']):.4f} (escala de área)")
        a.cierto(ind["rq"] > 0, f"{v['nombre']}: el radio base es positivo",
                 f"{ind['rq']:.2f}")
        a.cierto(all(-4096 * 3 <= q <= 4096 * 4 for q in ind["x"] + ind["y"]),
                 f"{v['nombre']}: indicatrices en el lienzo",
                 f"[{min(ind['x'] + ind['y'])}, {max(ind['x'] + ind['y'])}] "
                 f"dentro de [{-4096 * 3}, {4096 * 4}]")
        # a*b tiene que ser s: son la misma cantidad por dos caminos
        peor = max(abs(aa * bb - ss) for aa, bb, ss in zip(ind["a"], ind["b"], ind["s"]))
        a.cierto(peor < 1e-3, f"{v['nombre']}: a·b = s en todas",
                 f"peor dif {peor:.2e}")

    # La relación de aspecto: el criterio duro de T0.3. Un mapa con la
    # escala en x distinta de la de y es un mapa mal dibujado.
    for nombre, mapa in M.items():
        # El MISMO rótulo corto que usa `audita_geomapa`, y por el mismo
        # motivo: si aquí se rotulara con el nombre largo de la vista, la
        # mitad de estas comprobaciones volvería a arrastrar su detalle.
        cajas = ([(e, v["caja"]) for e, v in
                  zip(rotulos_de_vistas([v["nombre"] for v in mapa["vistas"]]),
                      mapa["vistas"])]
                 if mapa.get("modo") == "proyeccion" else [("", mapa["caja"])])
        for etq, caja in cajas:
            ancho = caja[2] - caja[0]; alto = caja[3] - caja[1]
            a.cierto(ancho > 0 and alto > 0,
                     f"{nombre}{'/' + etq if etq else ''}: la caja tiene área",
                     f"{ancho:.1f} × {alto:.1f}, las dos positivas")

    # -----------------------------------------------------------------
    a.titulo("Lo que se ve en cada mapa")
    # «Describir el mapa» (2026-11-02): lo que R publica en `visto` para que
    # el ensamblador escriba qué se VE en cada mapa —dónde se deforman las
    # elipses, qué departamento sale más oscuro, en qué localidad caen las
    # celdas de geohash—. Se rehace aquí con pyproj, shapely y el geohash de
    # este archivo. La rejilla de las indicatrices se cruza con Snyder punto
    # a punto: una rejilla en otro orden pondría cada frase en el sitio
    # equivocado sin cambiar ni una cifra.
    import unicodedata
    from collections import Counter
    from describe_mapa import zona_por_tercios

    def _ascii(s):
        return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()

    def _zona(x, y, caja):
        return zona_por_tercios((x - caja[0]) / (caja[2] - caja[0]),
                                1 - (y - caja[1]) / (caja[3] - caja[1]))

    V = D["visto"]
    RM = V["proyecciones_mundo"]
    a.cierto(list(zip(RM["lon"], RM["lat"])) == rejilla, "visto: la rejilla del mundo, en su orden",
             f"{len(RM['lon'])} puntos, y la del auditor tiene {len(rejilla)}")
    cx, cy = RM["centro_azimutal"]
    a.cierto(f"lat_0={cy} +lon_0={cx}" in CRS_PROY["Azimutal equidistante (Bogotá)"],
             "visto: el centro es el de la azimutal", f"({cx}, {cy})")
    if len(RM["dist_centro_km"]) == len(rejilla):
        d_py = np.array(GEOD.inv([cx] * len(rejilla), [cy] * len(rejilla),
                                 [lo for lo, _ in rejilla], [la for _, la in rejilla])[2]) / 1000
        peor = max(abs(x - y) for x, y in zip(d_py, RM["dist_centro_km"]))
        a.cierto(peor < 1e-3, "visto: distancias al centro de la azimutal", f"peor dif {peor:.2e} km")
    else:
        a.cierto(False, "visto: distancias al centro de la azimutal",
                 f"{len(RM['dist_centro_km'])} y la rejilla tiene {len(rejilla)}")
    vistas_m = M["proyecciones_mundo"]["vistas"]
    for i, (v, etq) in enumerate(zip(vistas_m, rotulos_de_vistas([v["nombre"] for v in vistas_m]))):
        crs = CRS_PROY.get(v["nombre"])
        ind = v.get("indicatrices") or {}
        if crs is None or len(ind.get("s", [])) != len(rejilla):
            a.cierto(False, f"visto/{etq}: la rejilla casa con Snyder", "sin CRS o sin indicatrices")
            continue
        trf = pyproj.Transformer.from_crs(4326, pyproj.CRS(crs), always_xy=True)
        vals = [tissot_snyder(trf, lo, la, EA, E2) for lo, la in rejilla]
        ds = max(abs(w["s"] - s) for w, s in zip(vals, ind["s"]))
        dw = max(abs(w["omega"] - o) for w, o in zip(vals, ind["omega"]))
        a.cierto(ds < 2e-4 and dw < 2e-4, f"visto/{etq}: la rejilla casa con Snyder",
                 f"peor dif s {ds:.1e}, ω {dw:.1e} rad")
        a.igual(math.degrees(min(w["omega"] for w in vals)), RM["omega_min_grados"][i],
                f"visto/{etq}: ω mínima en grados", tol=2e-3)
        a.igual(math.degrees(max(w["omega"] for w in vals)), RM["omega_max_grados"][i],
                f"visto/{etq}: ω máxima en grados", tol=2e-3)

    RC = V["proyecciones_colombia"]
    CRS_CO = {"Web Mercator (3857)": "EPSG:3857", "MAGNA-SIRGAS / Bogotá (3116)": "EPSG:3116",
              "MAGNA-SIRGAS / Origen Nacional (9377)": "EPSG:9377"}
    rej_co = list(zip(RC["lon"], RC["lat"]))
    vistas_c = M["proyecciones_colombia"]["vistas"]
    for i, (v, etq) in enumerate(zip(vistas_c, rotulos_de_vistas([v["nombre"] for v in vistas_c]))):
        ind = v.get("indicatrices") or {}
        if v["nombre"] not in CRS_CO or len(ind.get("s", [])) != len(rej_co):
            a.cierto(False, f"visto/co {etq}: la rejilla casa con Snyder", "sin CRS o sin indicatrices")
            continue
        trf = pyproj.Transformer.from_crs(4326, pyproj.CRS(CRS_CO[v["nombre"]]), always_xy=True)
        vals = [tissot_snyder(trf, lo, la, EA, E2) for lo, la in rej_co]
        ds = max(abs(w["s"] - s) for w, s in zip(vals, ind["s"]))
        dw = max(abs(w["omega"] - o) for w, o in zip(vals, ind["omega"]))
        a.cierto(ds < 2e-4 and dw < 2e-4, f"visto/co {etq}: la rejilla casa con Snyder",
                 f"peor dif s {ds:.1e}, ω {dw:.1e} rad")
        a.igual(math.degrees(max(w["omega"] for w in vals)), RC["omega_max_grados"][i],
                f"visto/co {etq}: ω máxima en grados", tol=2e-3)
    for epsg, clave in ((3116, "meridiano_3116"), (9377, "meridiano_9377")):
        a.igual(pyproj.CRS(epsg).to_dict().get("lon_0"), RC[clave],
                f"visto: meridiano central de {epsg}", tol=1e-9)

    # El error de 3116 por departamento: el área plana de 3116 contra la
    # geodésica de pyproj, y los nombres, zonas y extremos que de ahí salen.
    E3 = M["error_3116"]
    dep = gpd.read_file(PROCESADO / "colombia_adm1.gpkg")
    dep_ll = dep.to_crs(4326)
    pct = 100 * (dep_ll.to_crs(3116).area.to_numpy()
                 / np.array([area_geod(g) for g in dep_ll.geometry]) - 1)
    peor = float(np.max(np.abs(pct - np.array(E3["valor"])))) if len(E3["valor"]) == len(pct) else 99.0
    a.cierto(peor < 1e-3, "visto: el error de 3116 de cada departamento",
             f"peor dif {peor:.1e} puntos")
    NOMBRE_DEP = {"Bogota Capital District": "Bogotá D. C."}
    nom = [NOMBRE_DEP.get(s, s) for s in dep["shapeName"]]
    a.cierto(E3.get("etiquetas") == nom, "visto: el mapa nombra cada departamento",
             "la tabla de respaldo numeraba 1…33 sin ellas")
    cen9 = dep.to_crs(9377).geometry.centroid
    zon = [_zona(c.x, c.y, E3["caja"]) for c in cen9]
    orden = sorted(range(len(pct)), key=lambda k: -pct[k])
    VE = V["error_3116"]
    for clave, ii in (("mayores", orden[:3]), ("menores", orden[::-1][:3])):
        pub = VE[clave]
        a.cierto([f["departamento"] for f in pub] == [nom[k] for k in ii]
                 and [f["zona"] for f in pub] == [zon[k] for k in ii]
                 and all(abs(f["pct"] - pct[k]) < 1e-3 for f, k in zip(pub, ii)),
                 f"visto: error de 3116, los tres {clave}",
                 ", ".join(f"{nom[k]} {pct[k]:.4f} {zon[k]}" for k in ii))
    lon_c = dep_ll.geometry.centroid.x.to_numpy()
    rk = lambda z: np.argsort(np.argsort(z))
    sp = float(np.corrcoef(rk(pct), rk(np.abs(lon_c - RC["meridiano_3116"])))[0, 1])
    a.igual(sp, VE["cor_spearman_distancia_meridiano"],
            "visto: Spearman del error con la distancia al meridiano", tol=0.02)

    # El sesgo: las 20 localidades del mapa, con sus sedes y su tasa, por un
    # Monte Carlo propio (otra semilla, otro generador) localidad a localidad.
    SS = V["sesgo"]
    ms = M["sesgo_localidades"]
    mapa_s = dict(zip(ms.get("etiquetas", []), ms["valor"]))
    a.cierto(sorted(SS["localidad"]) == sorted(mapa_s)
             and all(abs(mapa_s.get(lc, -1) - p) < 1e-6 for lc, p in zip(SS["localidad"], SS["pct"])),
             "visto: el sesgo nombra lo que pinta el mapa", f"{len(mapa_s)} localidades")
    a.cierto(SS["pct"] == sorted(SS["pct"], reverse=True), "visto: el sesgo va de más a menos")
    nombres9 = list(loc9["localidad"])
    # R2 (R-E, C2-09): el mapa encuadra la ciudad y deja fuera una localidad, Sumapaz.
    FUERA = PO["encuadre"]["localidad_fuera"]
    a.cierto(sorted(_ascii(x) for x in SS["localidad"]) == sorted(x for x in nombres9 if x != _ascii(FUERA))
             and all(_ascii(x) in nombres9 for x in mapa_s) and FUERA not in mapa_s
             and len(mapa_s) == len(nombres9) - 1,
             "visto: los nombres de la capa, con tildes, menos uno",
             f"{len(mapa_s)} de {len(nombres9)}; fuera {FUERA}")
    rng2 = np.random.default_rng(SEMILLA_AUDITOR + 1)
    reps = np.array([_localidad(xs + rng2.normal(0, SG["sigma_m"], len(xs)),
                                ys + rng2.normal(0, SG["sigma_m"], len(ys))) != verdad
                     for _ in range(SG["n_replicas"])])
    fuera, peor_z = [], 0.0
    for lc, p_r, k_r in zip(SS["localidad"], SS["pct"], SS["n_sedes"]):
        j = nombres9.index(_ascii(lc)) if _ascii(lc) in nombres9 else -1
        en = verdad == j
        if j < 0 or int(en.sum()) != k_r:
            fuera.append(f"{lc}: {int(en.sum()) if j >= 0 else '—'} sedes y declara {k_r}")
            continue
        tr = reps[:, en].mean(axis=1) * 100
        e = float(tr.std(ddof=1) / math.sqrt(len(tr))) or 1e-9
        z = abs(float(tr.mean()) - p_r) / (math.sqrt(2) * e)
        peor_z = max(peor_z, z)
        if z > 4:
            fuera.append(f"{lc}: R {p_r:.3f} · Python {tr.mean():.3f} ± {e:.3f}")
    a.cierto(not fuera, "visto: sedes y tasa del sesgo, localidad a localidad",
             "; ".join(fuera[:3]) if fuera else f"peor desvío {peor_z:.2f} errores de MC")

    # La cuadrícula del redondeo.
    G = V["degradado"]
    lat0, lon0 = float(np.median(sedes["lat"])), float(np.median(sedes["lon"]))
    a.igual(lat0, G["lat_referencia"], "visto: latitud de referencia del redondeo", tol=1e-8)
    a.igual(GEOD.inv(lon0, lat0, lon0, lat0 + G["paso_grados"])[2], G["paso_lat_m"],
            "visto: el paso norte-sur de la cuadrícula", tol=1e-3)
    a.igual(GEOD.inv(lon0, lat0, lon0 + G["paso_grados"], lat0)[2], G["paso_lon_m"],
            "visto: el paso oriente-occidente", tol=1e-3)
    cnt = Counter(zip(np.round(sedes["lon"].to_numpy(), 2), np.round(sedes["lat"].to_numpy(), 2)))
    a.igual(max(cnt.values()), G["max_sedes_posicion"], "visto: sedes en el cruce más lleno")

    # Las celdas de geohash: el geohash de este archivo, sobre el CSV.
    GV, gm = V["geohash"], M["geohash"]
    g5 = [geohash(lo, la, 5) for lo, la in zip(sedes["lon"], sedes["lat"])]
    celdas_todas = list(dict.fromkeys(g5))
    n_c = Counter(g5)
    # V-12: el mapa dibuja las celdas que tocan la caja del redondeo (la ciudad sin Sumapaz);
    # las que quedan enteras fuera se cuentan, con sus sedes.
    CJ = PO["encuadre"]["caja"]

    def toca_caja(c):
        x0, x1, y0, y1 = geohash_caja(c)
        return x0 <= CJ[2] and x1 >= CJ[0] and y0 <= CJ[3] and y1 >= CJ[1]
    celdas = [c for c in celdas_todas if toca_caja(c)]
    fuera_gh = [c for c in celdas_todas if not toca_caja(c)]
    a.cierto([n_c[c] for c in celdas] == [int(v) for v in gm["valor"]],
             "visto: las celdas del mapa, en su orden", f"{len(celdas)} celdas")
    GF = V["geohash"]["fuera"]
    a.cierto(GF == {"n_celdas": len(fuera_gh), "n_sedes": sum(n_c[c] for c in fuera_gh),
                    "localidad_fuera": PO["encuadre"]["localidad_fuera"]}
             and len(celdas) + len(fuera_gh) == IN["geohash"]["niveles"][1]["n_celdas"],
             "visto: geohash, las celdas que quedan fuera del encuadre y sus sedes",
             f"{len(fuera_gh)} celdas, {sum(n_c[c] for c in fuera_gh)} sedes")
    loc_sede = [nombres9[j] if j >= 0 else None for j in verdad]

    def mayoritaria(c):
        cuenta = Counter(lc for g, lc in zip(g5, loc_sede) if g == c and lc is not None)
        return sorted(cuenta.items(), key=lambda kv: (-kv[1], kv[0]))[0] if cuenta else (None, 0)

    top = sorted(celdas, key=lambda c: (-n_c[c], c))[:3]
    a.cierto([(c["n"], _ascii(c["localidad"]), c["sedes_localidad"]) for c in GV["mayores"]]
             == [(n_c[c], *mayoritaria(c)) for c in top],
             "visto: geohash, las tres celdas más llenas",
             ", ".join(f"{n_c[c]} {mayoritaria(c)}" for c in top))
    clase_min = min(gm["clase"])
    claras = [c for c, k in zip(celdas, gm["clase"]) if k == clase_min]
    rep_cl = Counter(mayoritaria(c)[0] for c in claras if mayoritaria(c)[0] is not None)
    rep_cl = sorted(rep_cl.items(), key=lambda kv: (-kv[1], kv[0]))
    a.cierto(GV["clase_clara"] == clase_min and GV["n_claras"] == len(claras)
             and [GV["claras_min"], GV["claras_max"]] == [min(n_c[c] for c in claras),
                                                          max(n_c[c] for c in claras)]
             and [(_ascii(x), k) for x, k in zip(GV["claras_localidad"], GV["claras_n"])] == rep_cl,
             "visto: geohash, las celdas del color más claro",
             f"{len(claras)} celdas: " + ", ".join(f"{x} {k}" for x, k in rep_cl))

    # -----------------------------------------------------------------
    a.titulo("Las gráficas y los mapas de la ronda 2")
    # R2 de la mejora del capítulo (2026-12-07). Las curvas densas, las nubes de municipios, el
    # mecanismo Φ(−d/σ), el encuadre urbano y las clases enteras del geohash: lo que los
    # simuladores y los mapas DIBUJAN también se rehace aquí, por otro camino.
    GRR = GR["radios"]
    la_r = np.radians(np.array(GRR["lat"], float))
    w_r = np.sqrt(1 - E2 * np.sin(la_r) ** 2)
    a.cierto(GRR["lat"] == list(range(0, 91, 5))
             and np.max(np.abs(EA * (1 - E2) / w_r ** 3 / 1000 - np.array(GRR["M_km"]))) < 6e-5
             and np.max(np.abs(EA / w_r / 1000 - np.array(GRR["N_km"]))) < 6e-5,
             "gráfica de los radios: M y N cada 5°, por la fórmula", f"{len(GRR['lat'])} latitudes")
    ER = D["elipsoide"]["radios"]
    a.cierto(all(la in ER["lat"] for la in GRR["ciudades"]["lat"]) and GRR["ciudades"]["nombre"] == ["Bogotá", "Oslo"],
             "gráfica de los radios: las ciudades son filas de la tabla",
             str(GRR["ciudades"]))
    GRG = GR["grados"]
    ESF_G = pyproj.Geod(a=D["medir"]["esfera_local"]["radio_s2_m"], b=D["medir"]["esfera_local"]["radio_s2_m"])
    peor_g = max(max(abs(GEOD.inv(0, la, 1, la)[2] - lo), abs(GEOD.inv(0, la, 0, la + 1)[2] - lt),
                     abs(ESF_G.inv(0, la, 0, la + 1)[2] - le))
                 for la, lo, lt, le in zip(GRG["lat"], GRG["lon_elip_m"], GRG["lat_elip_m"], GRG["lat_esf_m"]))
    a.cierto(GRG["lat"] == list(range(0, 86, 5)) and peor_g < 6e-3,
             "gráfica de los grados: elipsoide y esfera cada 5°", f"peor dif {peor_g:.1e} m")
    GEM = GR["error_municipios"]
    cen_ll = mun_ll.geometry.centroid
    a.cierto(len(GEM["lon"]) == len(mun)
             and float(np.max(np.abs(np.array(GEM["err_3116_pct"]) - e3116))) < 6e-5
             and float(np.max(np.abs(np.array(GEM["err_9377_pct"]) - e9377))) < 6e-5,
             "nube del módulo 4: el error de cada municipio",
             f"{len(GEM['lon'])} municipios")
    a.cierto(float(np.max(np.abs(np.array(GEM["lon"]) - cen_ll.x.to_numpy()))) < 2e-3
             and GEM["insular"] == [int(i) for i in np.where(insular)[0]],
             "nube del módulo 4: longitudes y los dos insulares",
             f"insulares {GEM['insular']}")
    a.cierto(all(abs(pyproj.CRS(e).to_dict().get("lon_0") - GEM["meridianos"][k]) < 1e-6
                 for e, k in ((3116, "e3116"), (9377, "e9377"))),
             "nube del módulo 4: los dos meridianos centrales", str(GEM["meridianos"]))
    rz9g = mun_ll.to_crs(9377).area.values / ver
    a.cierto(GEM["encoge_9377"] == [int(i) for i in np.where(rz9g < 1)[0]]
             and len(GEM["encoge_9377"]) == D["epsg"]["lados"]["n_9377_encoge"],
             "nube del módulo 4: los municipios cuya área encoge 9377 (V-10)",
             f"{len(GEM['encoge_9377'])} de {len(mun)}")
    GMM = GR["medir_municipios"]
    esf_mun = np.array([abs(ESF_G.geometry_area_perimeter(g)[0]) for g in mun_ll.geometry])
    exc = 100 * (esf_mun / ver - 1)
    a.cierto(float(np.max(np.abs(np.array(GMM["exceso_pct"]) - exc))) < 2e-4
             and float(np.max(np.abs(np.array(GMM["lat"]) - cen_ll.y.to_numpy()))) < 2e-3
             and min(GMM["exceso_pct"]) > 0,
             "nube del módulo 6: el exceso de la esfera, uno a uno",
             f"de {min(GMM['exceso_pct'])} a {max(GMM['exceso_pct'])} %")

    # EL MECANISMO (C2-11): la distancia de cada sede al conjunto de los bordes de las
    # localidades, en el plano de 9377, y P = Φ(−d/σ). Con shapely, no con GEOS de sf.
    from statistics import NormalDist
    Phi = np.vectorize(NormalDist().cdf)
    bordes = shapely.union_all(shapely.boundary(np.array(pol9, dtype=object)))
    d_b = shapely.distance(bordes, shapely.points(xs, ys))
    MEC = PO["mecanismo"]
    a.cierto(abs(float(np.median(d_b)) - MEC["d_mediana_m"]) < 1e-3 and abs(float(d_b.min()) - MEC["d_min_m"]) < 1e-3,
             "mecanismo: distancia al borde, mediana y mínima (m)",
             f"{np.median(d_b):.3f} · {d_b.min():.4f}")
    p150 = Phi(-d_b / MEC["sigma_m"])
    a.igual(100 * float(p150.mean()), MEC["tasa_pred_global_pct"], "mecanismo: tasa global predicha", tol=1e-6)
    a.igual(MEC["tasa_sim_global_pct"], SG["tasa_global_pct"], "mecanismo: la simulada es la del sesgo", tol=1e-12)
    a.cierto(MEC["sigma_m"] == SG["sigma_m"], "mecanismo: a la σ del sesgo")
    GL = GR["localidades"]
    sg_t = dict(zip(SG["localidad"], SG["tasa_pct"])); sg_c = dict(zip(SG["localidad"], SG["compacidad"]))
    mal = []
    for lc, n_l, t_l, p_l, c_l, en in zip(GL["localidad"], GL["n"], GL["tasa_pct"], GL["pred_pct"],
                                         GL["compacidad"], GL["en_correlacion"]):
        j = nombres9.index(_ascii(lc)) if _ascii(lc) in nombres9 else -1
        m = verdad == j
        if j < 0 or int(m.sum()) != n_l or abs(100 * float(p150[m].mean()) - p_l) > 2e-5 \
                or en != int(n_l >= 30) or (en and (abs(sg_t.get(lc, -1) - t_l) > 1e-5 or abs(sg_c.get(lc, -1) - c_l) > 1e-5)):
            mal.append(lc)
    a.cierto(not mal and len(GL["localidad"]) == len(nombres9) and sum(GL["en_correlacion"]) == MEC["n_localidades"] == SG["n_localidades_con_30"]
             and GL["tasa_pct"] == sorted(GL["tasa_pct"], reverse=True),
             "mecanismo: las 20 localidades, fila a fila",
             ", ".join(mal) or f"{sum(GL['en_correlacion'])} en la correlación")
    selc = [i for i, e in enumerate(GL["en_correlacion"]) if e]
    t_c = np.array([GL["tasa_pct"][i] for i in selc]); p_c = np.array([GL["pred_pct"][i] for i in selc])
    a.igual(float(np.corrcoef(t_c, p_c)[0, 1]), MEC["corr_localidades"], "mecanismo: r por localidad", tol=1e-4)
    a.igual(MEC["corr_compacidad"], SG["corr_pearson"], "mecanismo: el r de perímetro/área es el del cuadro", tol=1e-12)
    a.cierto(MEC["corr_localidades"] > MEC["corr_compacidad"],
             "mecanismo: predice mejor que perímetro/área",
             f"{MEC['corr_localidades']:.4f} > {MEC['corr_compacidad']:.4f}")
    dif_c = p_c - t_c
    k_d = int(np.argmax(np.abs(dif_c)))
    a.cierto(abs(float(dif_c[k_d]) - MEC["dif_max_pp"]) < 1e-4 and GL["localidad"][selc[k_d]] == MEC["dif_max_localidad"],
             "mecanismo: la localidad que más se aparta, y cuánto",
             f"{GL['localidad'][selc[k_d]]} {dif_c[k_d]:.4f} pp")
    # LO QUE NO DEPENDE DE LA SEMILLA (verificación de R2, V-02): la prosa no da r a cuatro
    # decimales ni nombra la localidad que más se aparta; dice que r pasa de `corr_supera`, que
    # cada tasa lleva un error de Monte Carlo en `emc_localidad_pp` y que la mayor diferencia
    # pasa de `z_supera` veces ese error. Las tres cosas, con el Monte Carlo propio (`reps`,
    # SEMILLA_AUDITOR + 1, otra semilla que la de R).
    RB = MEC["robusto"]
    t_py, emc_py = [], []
    for i in selc:
        j = nombres9.index(_ascii(GL["localidad"][i]))
        tr = reps[:, verdad == j].mean(axis=1) * 100
        t_py.append(float(tr.mean())); emc_py.append(float(tr.std(ddof=1) / math.sqrt(len(tr))))
    t_py, emc_py = np.array(t_py), np.array(emc_py)
    r_semilla = float(np.corrcoef(t_py, p_c)[0, 1])
    z_semilla = float(np.max(np.abs(p_c - t_py) / emc_py))
    a.cierto(r_semilla > RB["corr_supera"] and MEC["corr_localidades"] > RB["corr_supera"],
             "mecanismo: r pasa del umbral publicado también con otra semilla",
             f"{r_semilla:.4f} > {RB['corr_supera']}")
    a.cierto(z_semilla > RB["z_supera"] and abs(MEC["dif_max_pp"]) > RB["z_supera"] * RB["emc_localidad_pp"][0],
             "mecanismo: la mayor diferencia pasa de z_supera errores de Monte Carlo, también con otra semilla",
             f"{z_semilla:.2f} > {RB['z_supera']}")
    a.cierto(abs(emc_py.min() - RB["emc_localidad_pp"][0]) < 0.3 * RB["emc_localidad_pp"][0]
             and abs(emc_py.max() - RB["emc_localidad_pp"][1]) < 0.3 * RB["emc_localidad_pp"][1],
             "mecanismo: el error de Monte Carlo por localidad, con otra semilla (±30 %)",
             f"{emc_py.min():.3f}–{emc_py.max():.3f} frente a {RB['emc_localidad_pp']}")
    # Por sede, contra el Monte Carlo propio de arriba (`reps`, otra semilla): las dos tasas
    # simuladas por sede llevan su ruido, así que la tolerancia es la de dos Monte Carlo.
    t_sede = reps.mean(axis=0)
    con = verdad >= 0
    r_py = float(np.corrcoef(p150[con], t_sede[con])[0, 1])
    a.igual(r_py, MEC["corr_sedes"], "mecanismo: r por sede (Monte Carlo propio)", tol=0.01)

    # R3, SEGUNDA PASADA (V-03): EL PRIMER PASO, CON SU ERROR DE MONTE CARLO. R publica r, ρ, las
    # tasas extremas y las del estrato con los decimales que su error sostiene (`sesgo.mc`). Aquí,
    # con el Monte Carlo propio (`reps`, otra semilla): (1) cada cifra cae a menos de 4·√2 errores de
    # la de R; (2) el error que R publica es el de esta otra simulación, a un factor 2; (3) los
    # decimales publicados son la regla aplicada al error publicado; (4) la conclusión —r y ρ
    # positivas, el estrato no monótono, la misma peor y la misma mejor— sale igual con otra semilla.
    MC1 = SG["mc"]
    idx17 = [verdad == nombres9.index(_ascii(lc)) for lc in SG["localidad"]]
    comp17 = np.array(SG["compacidad"])
    est_py = pd.to_numeric(sedes["estrato"], errors="coerce").to_numpy()
    niv = sorted(int(e) for e in set(est_py[~np.isnan(est_py)]))

    def _primer_paso(ts):
        tl = np.array([ts[m].mean() for m in idx17])
        te = np.array([ts[est_py == e].mean() for e in niv]) * 100
        rho = float(pd.Series(tl).rank().corr(pd.Series(comp17).rank()))
        return (float(np.corrcoef(tl, comp17)[0, 1]), rho, 100 * tl.min(), 100 * tl.max(),
                int(np.argmax(tl)), int(np.argmin(tl)), te)
    r_p, rho_p, tmin_p, tmax_p, peor_p_, mejor_p_, te_p = _primer_paso(reps.mean(axis=0))
    rng4 = np.random.default_rng(SEMILLA_AUDITOR + 3)
    boot = [_primer_paso(reps[rng4.integers(0, len(reps), len(reps))].mean(axis=0)) for _ in range(200)]
    e_r = float(np.std([b[0] for b in boot], ddof=1)); e_rho = float(np.std([b[1] for b in boot], ddof=1))
    e_mn = float(np.std([b[2] for b in boot], ddof=1)); e_mx = float(np.std([b[3] for b in boot], ddof=1))
    k4 = 4 * math.sqrt(2)
    a.cierto(abs(r_p - SG["corr_pearson"]) < k4 * MC1["emc_corr_pearson"]
             and abs(rho_p - SG["corr_spearman"]) < k4 * MC1["emc_corr_spearman"]
             and abs(tmin_p - SG["tasa_min_pct"]) < k4 * MC1["emc_tasa_min_pct"]
             and abs(tmax_p - SG["tasa_max_pct"]) < k4 * MC1["emc_tasa_max_pct"]
             and all(abs(x - y) < k4 * e for x, y, e in zip(te_p, PO["por_estrato"]["pct"], MC1["emc_estrato_pct"])),
             "primer paso: r, ρ, las tasas extremas y las del estrato, con otra semilla (4·√2 EMC)",
             f"r {r_p:.4f}/{SG['corr_pearson']:.4f} · ρ {rho_p:.4f}/{SG['corr_spearman']:.4f} · "
             f"{tmin_p:.3f}/{SG['tasa_min_pct']:.3f} · {tmax_p:.3f}/{SG['tasa_max_pct']:.3f}")
    a.cierto(all(0.5 < x / y < 2 for x, y in ((e_r, MC1["emc_corr_pearson"]), (e_rho, MC1["emc_corr_spearman"]),
                                               (e_mn, MC1["emc_tasa_min_pct"]), (e_mx, MC1["emc_tasa_max_pct"]))),
             "primer paso: el error de Monte Carlo publicado es el de otra simulación, a un factor 2",
             f"r {e_r:.4f}/{MC1['emc_corr_pearson']:.4f} · ρ {e_rho:.4f}/{MC1['emc_corr_spearman']:.4f} · "
             f"mín {e_mn:.4f}/{MC1['emc_tasa_min_pct']:.4f} · máx {e_mx:.4f}/{MC1['emc_tasa_max_pct']:.4f}")
    dec = lambda e: max(0, math.floor(-math.log10(2 * e)))
    a.cierto(MC1["dec_corr"] == dec(max(MC1["emc_corr_pearson"], MC1["emc_corr_spearman"]))
             and MC1["dec_tasa_min"] == dec(MC1["emc_tasa_min_pct"])
             and MC1["dec_tasa_max"] == dec(MC1["emc_tasa_max_pct"])
             and MC1["dec_estrato"] == dec(max(MC1["emc_estrato_pct"])),
             "primer paso: los decimales publicados son los que sostiene su error (uno menos que 2·EMC)",
             f"{MC1['dec_corr']}, {MC1['dec_tasa_min']}, {MC1['dec_tasa_max']}, {MC1['dec_estrato']}")
    fac_p = tmax_p / tmin_p
    a.cierto(MC1["factor_rango"][0] < SG["razon_max_min"] < MC1["factor_rango"][1]
             and MC1["factor_rango"][0] / 2 < fac_p < 2 * MC1["factor_rango"][1]
             and MC1["corr_rango"][0] < SG["corr_pearson"] < MC1["corr_rango"][1],
             "primer paso: el factor y r de R caen en su rango, y el factor de otra semilla cerca de él",
             f"factor {fac_p:.1f} con otra semilla; rango {MC1['factor_rango'][0]:.1f}–{MC1['factor_rango'][1]:.1f}")
    mono = lambda v: bool(np.all(np.diff(v) >= 0) or np.all(np.diff(v) <= 0))
    te_red = [round(x, MC1["dec_estrato"]) for x in PO["por_estrato"]["pct"]]
    a.cierto(r_p > 0 and rho_p > 0 and not mono(te_p) and not mono(te_red)
             and SG["localidad"][peor_p_] == SG["peor"] and SG["localidad"][mejor_p_] == SG["mejor"]
             and MC1["pct_estrato_monotono"] < 5 and MC1["pct_peor_igual"] >= 95 and MC1["pct_mejor_igual"] >= 95,
             "primer paso: la conclusión no cambia con otra semilla (ni al redondear el estrato)",
             f"peor {SG['localidad'][peor_p_]}, mejor {SG['localidad'][mejor_p_]}, estrato {np.round(te_p, 2).tolist()}")

    # LA CURVA DENSA del simulador `degradar` (C2-12): contiene las tres σ de la prosa con SUS
    # cifras; la predicha se rehace exacta, y las demás σ, con el Monte Carlo de este archivo.
    GD = GR["degradar"]
    a.cierto(all(sv in GD["sigma_m"] for sv in CV["sigma_m"]) and GD["sigma_m"] == sorted(GD["sigma_m"])
             and GD["n_replicas"] == CV["n_replicas"],
             "curva densa: las σ de la prosa, en orden y réplicas", str(GD["sigma_m"]))
    for sv, pm_, em_ in zip(CV["sigma_m"], CV["pct_medio"], CV["emc_pct"]):
        k = GD["sigma_m"].index(sv)
        a.cierto(abs(GD["pct_medio"][k] - pm_) < 1e-5 and abs(GD["emc_pct"][k] - em_) < 1e-5,
                 f"curva densa: σ = {sv} m es el punto de la prosa", f"{GD['pct_medio'][k]} / {pm_}")
    peor_p = max(abs(100 * float(Phi(-d_b / sv).mean()) - pp) for sv, pp in zip(GD["sigma_m"], GD["pred_pct"]))
    a.cierto(peor_p < 2e-5, "curva densa: la predicha Φ(−d/σ) en cada σ", f"peor dif {peor_p:.1e} pp")
    rng3 = np.random.default_rng(SEMILLA_AUDITOR + 2)
    fuera_c = []
    for sv, pr_, er_ in zip(GD["sigma_m"], GD["pct_medio"], GD["emc_pct"]):
        if sv in CV["sigma_m"]:
            continue
        tg = np.array([np.mean(_localidad(xs + rng3.normal(0, sv, len(xs)), ys + rng3.normal(0, sv, len(ys))) != verdad)
                       for _ in range(GD["n_replicas"])]) * 100
        ep = float(tg.std(ddof=1) / math.sqrt(len(tg)))
        if abs(float(tg.mean()) - pr_) > 4 * math.hypot(er_, ep):
            fuera_c.append(f"σ {sv}: R {pr_:.4f} · Python {tg.mean():.4f}")
    a.cierto(not fuera_c and all(p < q for p, q in zip(GD["pct_medio"], GD["pct_medio"][1:]))
             and all(p < q for p, q in zip(GD["pred_pct"], GD["pred_pct"][1:])),
             "curva densa: las otras σ en Python, y las dos suben",
             "; ".join(fuera_c) or f"{len(GD['sigma_m']) - len(CV['sigma_m'])} σ propias")

    # EL ENCUADRE URBANO (R-E): la caja de las localidades salvo una, ajustada hacia fuera a la
    # centésima, y lo que queda fuera de ella, contado.
    EN = PO["encuadre"]
    loc_ll = loc9.to_crs(4326)
    bb = loc_ll[loc_ll["localidad"] != _ascii(EN["localidad_fuera"])].total_bounds
    caja_py = [math.floor(bb[0] * 100) / 100, math.floor(bb[1] * 100) / 100,
               math.ceil(bb[2] * 100) / 100, math.ceil(bb[3] * 100) / 100]
    a.cierto(all(abs(x - y) < 1e-9 for x, y in zip(caja_py, EN["caja"])) and EN["malla_grados"] == 0.01,
             "encuadre: la caja de la ciudad sin la localidad de fuera", f"{caja_py}")
    lo_s, la_s = sedes["lon"].to_numpy(), sedes["lat"].to_numpy()
    dentro_c = lambda x, y: (x >= EN["caja"][0]) & (x <= EN["caja"][2]) & (y >= EN["caja"][1]) & (y <= EN["caja"][3])
    red = np.unique(np.column_stack([np.round(lo_s, 2), np.round(la_s, 2)]), axis=0)
    n_lin = round((EN["caja"][2] - EN["caja"][0]) / 0.01) + 1 + round((EN["caja"][3] - EN["caja"][1]) / 0.01) + 1
    a.cierto(int((~dentro_c(lo_s, la_s)).sum()) == EN["n_sedes_fuera"]
             and int(dentro_c(red[:, 0], red[:, 1]).sum()) == EN["n_posiciones_dentro"]
             and int((~dentro_c(red[:, 0], red[:, 1])).sum()) == EN["n_posiciones_fuera"]
             and n_lin == EN["n_lineas_malla"],
             "encuadre: lo de fuera, lo de dentro y la malla",
             f"{EN['n_sedes_fuera']} · {EN['n_posiciones_dentro']} · {EN['n_posiciones_fuera']} · {n_lin}")
    MD = M["degradado"]
    a.cierto(MD["caja"] == EN["caja"] and MD["n"] == PO["n_muestra_mapa"] and MD["n2"] == EN["n_posiciones_dentro"]
             and len(MD["malla"]) == EN["n_lineas_malla"] and len(MD["pts"]) == 2 * MD["n"] and len(MD["puntos2"]) == 2 * MD["n2"],
             "mapa del redondeo: caja, muestra, posiciones y malla",
             f"{MD['n']} + {MD['n2']}, {len(MD['malla'])} líneas")
    # cada rombo cae en un cruce de la malla: sus coordenadas cuantizadas son las de una línea
    xs_m = {seg[0] for seg in MD["malla"] if seg[0] == seg[2]}
    ys_m = {seg[1] for seg in MD["malla"] if seg[1] == seg[3]}
    a.cierto(all(MD["puntos2"][2 * i] in xs_m and MD["puntos2"][2 * i + 1] in ys_m for i in range(MD["n2"])),
             "mapa del redondeo: cada rombo en un cruce de la malla")

    # LAS CLASES DEL GEOHASH (C2-16): cortes fijos y enteros, y los conteos por clase.
    gmh = M["geohash"]
    vals = [int(v) for v in gmh["valor"]]
    cort = gmh["cortes"]
    cl_py = [next(k + 1 for k in range(len(cort) - 1) if v < cort[k + 1] or k == len(cort) - 2) for v in vals]
    a.cierto(gmh.get("cortes_enteros") is True and all(float(c).is_integer() for c in cort)
             and cort[0] == min(vals) and cort[-1] == max(vals) and gmh["estilo"] == "fixed"
             and [int(c) for c in gmh["clase"]] == cl_py
             and gmh["tam"] == [cl_py.count(k) for k in range(1, len(cort))],
             "geohash: clases enteras fijas y sus conteos",
             f"cortes {cort}, tam {gmh['tam']}")

    # LA SEXTA RELACIÓN Y LO DEMÁS DEL TEXTO NUEVO
    # Las dos preguntas del simulador `etiquetar` (C2-04), vértice a vértice y con pyproj: ¿cambian
    # las cifras?, ¿siguen señalando su sitio? Reetiquetar deja todas las cifras y ninguna cabe en
    # una longitud y una latitud; reproyectar las cambia todas y, deshecho, vuelve a su sitio.
    ET = D["etiquetar"]["sitio"]
    xy_v = shapely.get_coordinates(loc.geometry.values)
    ida_v = pyproj.Transformer.from_crs(loc.crs, 4326, always_xy=True)
    vue_v = pyproj.Transformer.from_crs(4326, loc.crs, always_xy=True)
    lo_v, la_v = ida_v.transform(xy_v[:, 0], xy_v[:, 1])
    xv, yv = vue_v.transform(lo_v, la_v)
    iv = np.hypot(xv - xy_v[:, 0], yv - xy_v[:, 1])
    fuera_v = int(((np.abs(xy_v[:, 0]) > 180) | (np.abs(xy_v[:, 1]) > 90)).sum())
    a.cierto(len(xy_v) == D["etiquetar"]["n_vertices"] == ET["set_crs_mismas_cifras"] == ET["transform_siguen"]
             == ET["set_crs_fuera_de_rango"] == fuera_v
             and ET["transform_mismas_cifras"] == 0 and ET["set_crs_siguen"] == 0
             and float(iv.max()) < ET["umbral_m"] and ET["ida_vuelta_max_m"] < ET["umbral_m"],
             "etiquetar: cifras y sitio, vértice a vértice",
             f"{len(xy_v)} vértices; ida y vuelta {iv.max():.1e} m")
    a.igual(D["medir"]["colombia"]["area_9377_km2"] - D["medir"]["colombia"]["area_elipsoide_km2"],
            D["medir"]["colombia"]["dif_9377_km2"], "medir: la diferencia de 9377 en km² sale de sus dos áreas", tol=1e-6)
    a.cierto(D["formatos"]["pais"]["shapefile_en_datos"] is bool(list((RAIZ / "datos").rglob("*adm2*.shp"))
                                                             + list((RAIZ / "datos").rglob("*adm2*.SHP"))),
             "formatos: si el país está en shapefile en datos/", str(D["formatos"]["pais"]["shapefile_en_datos"]))
    RMw = V["proyecciones_mundo"]
    a.cierto(len(RMw["omega_min_grados"]) == len(RMw["omega_max_grados"]) == len(pm["vistas"]),
             "visto: ω mínima y máxima, una por vista", f"{len(RMw['omega_max_grados'])}")

    # -----------------------------------------------------------------
    # RONDA 3 de la mejora del capítulo (2026-12-08). Los tres paneles de derivación, el ejemplo
    # numérico del mecanismo, el arco de paralelo y el extracto que viaja con el capítulo
    # (entrega/datos), recalculados aquí con pyproj, shapely y geopandas: nada se copia de R.
    a.titulo("Ronda 3 · paneles, ejemplos y el extracto")
    TM = D["epsg"]["panel_tm"]
    k0_py = {c: float(next(p.value for p in pyproj.CRS(c).coordinate_operation.params
                          if "scale factor" in p.name.lower())) for c in (3116, 9377)}
    a.cierto(TM["k0"]["e3116"] == k0_py[3116] and TM["k0"]["e9377"] == k0_py[9377] and k0_py[9377] < 1,
             "panel TM: k₀ de 3116 y de 9377, del registro de pyproj", str(k0_py))
    a.igual(TM["k0"]["e9377_al_cuadrado"], k0_py[9377] ** 2, "panel TM: k₀² de 9377", tol=1e-12)
    a.igual(TM["lat"], lat_e1, "panel TM: la latitud es la de la línea de escala 1", tol=1e-9)
    ph = math.radians(lat_e1)
    w_ = math.sqrt(1 - E2 * math.sin(ph) ** 2)
    R_tm = EA * math.sqrt(1 - E2) / w_ ** 2                    # √(M N)
    a.igual(TM["radio_km"], R_tm / 1000, "panel TM: el radio medio local √(MN), km", tol=1e-6)
    T3 = TM["e3116"]
    p3 = pyproj.Proj(3116)
    for i, dl in enumerate(T3["dlon_grados"]):
        th = math.asin(math.cos(ph) * math.sin(math.radians(dl)))
        s_pr = float(p3.get_factors(mc3116 + dl, lat_e1).areal_scale)
        a.igual(T3["theta_grados"][i], math.degrees(th), f"panel TM: θ a {dl}° del meridiano", tol=1e-8)
        a.igual(T3["x_km"][i], R_tm * th / 1000, f"panel TM: x a {dl}° (km)", tol=1e-6)
        a.igual(T3["err_aprox_pct"][i], 100 * (k0_py[3116] ** 2 * (1 + th ** 2) - 1),
                f"panel TM: serie k₀²(1 + θ²) a {dl}°", tol=1e-8)
        a.igual(T3["err_esfera_pct"][i], 100 * (k0_py[3116] ** 2 / math.cos(th) ** 2 - 1),
                f"panel TM: esfera k₀²/cos²θ a {dl}°", tol=1e-8)
        # R mide la escala con geo_tissot (diferencias finitas); pyproj, con las derivadas de
        # PROJ: se separan en ~2·10⁻⁶ pp, ocho órdenes por debajo de lo que el panel imprime.
        a.igual(T3["err_proj_pct"][i], 100 * (s_pr - 1), f"panel TM: PROJ (pyproj) a {dl}°", tol=1e-5)
        a.igual(T3["dif_aprox_proj_pp"][i], T3["err_aprox_pct"][i] - T3["err_proj_pct"][i],
                f"panel TM: serie menos PROJ a {dl}°", tol=1e-8)
    a.cierto(T3["err_proj_pct"] == sorted(T3["err_proj_pct"])
             and max(abs(x) for x in T3["dif_aprox_proj_pp"]) < 0.1 * T3["err_proj_pct"][0],
             "panel TM: crece con θ y la serie no se aparta ni un 10 %",
             f"{T3['dif_aprox_proj_pp']}")
    T9 = TM["e9377"]
    s_mc = float(pyproj.Proj(9377).get_factors(mc9377, lat_e1).areal_scale)
    a.igual(T9["err_meridiano_pct"], 100 * (s_mc - 1), "panel TM: 9377 en su meridiano (pyproj)", tol=1e-5)
    a.igual(s_mc, k0_py[9377] ** 2, "panel TM: en el meridiano la escala de área ES k₀²", tol=1e-7)
    th_l = math.sqrt(1 / k0_py[9377] ** 2 - 1)
    dl_l = math.degrees(math.asin(math.sin(th_l) / math.cos(ph)))
    a.igual(T9["linea_theta_grados"], math.degrees(th_l), "panel TM: θ de la línea de escala 1", tol=1e-8)
    a.igual(T9["linea_x_km"], R_tm * th_l / 1000, "panel TM: x de la línea de escala 1 (km)", tol=1e-6)
    a.igual(T9["linea_dlon_aprox_grados"], dl_l, "panel TM: Δλ despejada de la serie", tol=1e-8)
    a.cierto(all(abs(x - abs(y - mc9377)) < 1e-4 for x, y in zip(T9["linea_dlon_medida_grados"], lon_e1))
             and all(abs(d - abs(dl_l - x)) < 1e-6 for d, x in zip(T9["dif_grados"], T9["linea_dlon_medida_grados"]))
             and max(T9["dif_grados"]) < 0.02,
             "panel TM: la línea medida con pyproj y su distancia a la serie",
             f"{dl_l:.4f}° frente a {[round(abs(y - mc9377), 4) for y in lon_e1]}")

    # EL PANEL DE LA MATRIZ (DE-9IM), celda a celda: cada intersección se construye con shapely
    # y su dimensión tiene que ser el dígito de la cadena; las medidas, las de esas piezas.
    DP = D["topologia"]["de9im_panel"]
    Bs = CASOS[DP["caso"]]
    fA, fB = A.boundary, Bs.boundary
    piezas = [A.intersection(Bs), fB.intersection(A).difference(fA), A.difference(Bs),
              fA.intersection(Bs).difference(fB), fA.intersection(fB), fA.difference(Bs),
              Bs.difference(A), fB.difference(A)]
    dim_py = lambda g: "F" if g.is_empty else str(max(
        {"Point": 0, "MultiPoint": 0, "LineString": 1, "MultiLineString": 1, "Polygon": 2,
         "MultiPolygon": 2}.get(p.geom_type, -1) for p in getattr(g, "geoms", [g])))
    cel_py = [dim_py(p) for p in piezas] + ["2"]
    a.cierto(DP["matriz"] == A.relate(Bs) == "".join(DP["celdas"]) == "".join(cel_py),
             "panel DE-9IM: las nueve celdas, construidas con shapely", f"{''.join(cel_py)} / {DP['matriz']}")
    MD = DP["medidas"]
    i_ii, i_ib, i_ie, i_bi, i_bb, i_be, i_ei, i_eb = range(8)
    a.cierto(MD["area_ii"] == piezas[i_ii].area and MD["area_ie"] == piezas[i_ie].area
             and MD["area_ei"] == piezas[i_ei].area and MD["long_ib"] == piezas[i_ib].length
             and MD["long_bi"] == piezas[i_bi].length and MD["long_be"] == piezas[i_be].length
             and MD["long_eb"] == piezas[i_eb].length,
             "panel DE-9IM: áreas y longitudes de cada pieza", str(MD))
    pts = sorted((p.x, p.y) for p in getattr(piezas[i_bb], "geoms", [piezas[i_bb]]))
    a.cierto(MD["n_bb"] == len(pts) and sorted(map(tuple, MD["puntos_bb"])) == pts,
             "panel DE-9IM: frontera con frontera, los dos puntos", str(pts))
    PL = DP["patron_linea"]
    C_esq = Polygon([(4, 4), (6, 4), (6, 6), (4, 6)])
    a.cierto(PL["lado"] is A.relate_pattern(CASOS["tocan"], PL["patron"]) is True
             and PL["esquina"] is A.relate_pattern(C_esq, PL["patron"]) is False
             and A.touches(CASOS["tocan"]) and A.touches(C_esq),
             "panel DE-9IM: F***1**** separa lado de esquina; touches no",
             f"lado {PL['lado']} · esquina {PL['esquina']}")
    a.cierto(list(C_esq.bounds) == PL["caja_esquina"] and A.relate(C_esq) == PL["matriz_esquina"],
             "panel DE-9IM: la caja y la matriz del cuadrado de esquina", A.relate(C_esq))

    # EL EJEMPLO DEL MECANISMO (M9): Φ(−d/σ) con la distribución normal de Python.
    EJ = MEC["ejemplo"]
    ND = NormalDist()
    sg_ = MEC["sigma_m"]
    a.igual(EJ["p_d_sigma_pct"], 100 * ND.cdf(-1), "ejemplo: P a d = σ (%)", tol=1e-8)
    a.igual(EJ["p_d_2sigma_pct"], 100 * ND.cdf(-2), "ejemplo: P a d = 2σ (%)", tol=1e-8)
    d1 = sg_ * ND.inv_cdf(0.99)
    a.igual(EJ["d_1pct_m"], d1, "ejemplo: la distancia a la que P baja al 1 % (m)", tol=1e-6)
    a.igual(EJ["pct_sedes_bajo_d_1pct"], 100 * float(np.mean(d_b < d1)),
            "ejemplo: sedes más cerca del borde que esa distancia", tol=1e-8)
    a.igual(EJ["p_d_mediana"], ND.cdf(-float(np.median(d_b)) / sg_),
            "ejemplo: P a la distancia mediana", tol=1e-10)

    # EL ARCO DE PARALELO (M2): (π/180)·N(φ)·cos φ, contra la geodésica de pyproj.
    PA = D["grados"]["paralelo"]
    for la, arc, dif in zip(PA["lat"], PA["arco_m"], PA["dif_m"]):
        f_ = math.radians(la)
        arc_py = math.pi / 180 * EA / math.sqrt(1 - E2 * math.sin(f_) ** 2) * math.cos(f_)
        a.igual(arc, arc_py, f"arco de paralelo a {la}° (m)", tol=1e-6)
        a.igual(dif, arc_py - GEOD.inv(0, la, 1, la)[2], f"arco menos geodésica a {la}° (m)", tol=1e-6)
    a.cierto(abs(PA["dif_m"][0]) < 1e-3 and PA["dif_m"][1] > 0,
             "el paralelo es geodésica en el ecuador y no en Oslo", str(PA["dif_m"]))

    # LOS DOS ARCHIVOS DEL MÓDULO 7: el CRS de la capa, leído de los archivos mismos.
    FP = D["formatos"]["pais"]
    a.igual(gpd.read_file(PROCESADO / "colombia_adm2.gpkg", rows=1).crs.to_epsg(), FP["crs_gpkg_epsg"],
            "formatos: el GPKG del país viene en EPSG:9377")
    # El GeoJSON crudo pesa 200 MB: su CRS se lee de la cabecera (pyogrio), sin cargar la capa.
    import pyogrio
    f_gj = RAIZ / "datos" / "crudo" / "COL_ADM2.geojson"
    if f_gj.exists():
        crs_gj = pyproj.CRS(pyogrio.read_info(f_gj)["crs"])
        a.cierto(FP["geojson_lonlat"] is crs_gj.is_geographic,
                 "formatos: el GeoJSON del país viene en grados", crs_gj.to_string())
    else:
        a.salta("formatos: el GeoJSON del país viene en grados", "no está datos/crudo/COL_ADM2.geojson")

    # EL EXTRACTO (T3.3): lo que viaja a entrega/datos se relee aquí entero.
    import hashlib
    EXT = D["extracto"]
    ENT = RAIZ / EXT["carpeta"]
    md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest()
    for k in ("municipios", "estaciones_csv", "sedes_csv", "sedes", "localidades", "estaciones",
              "departamentos"):
        f = EXT[k]
        p = RAIZ / f["ruta"]
        b = p.stat().st_size if p.exists() else -1
        a.cierto(b == f["bytes"] and f["kb"] == round(b / 1e3) and f["mb"] == round(b / 1e6, 1),
                 f"extracto: {f['archivo']}, su tamaño", f"{b} B")
    for k in ("estaciones_csv", "sedes_csv"):
        f = EXT[k]
        a.cierto(md5(RAIZ / f["ruta"]) == md5(SALIDAS / f["archivo"]),
                 f"extracto: {f['archivo']} es byte a byte el de salidas")
        t = pd.read_csv(RAIZ / f["ruta"])
        a.cierto(len(t) == f["filas"] and list(t.columns) == f["columnas"],
                 f"extracto: {f['archivo']}, filas y columnas", f"{len(t)} · {list(t.columns)}")
        # R3, segunda pasada (V-07): la nota del M8 llama a `estacion` «un número de orden (de 1 a n,
        # no el código del IDEAM)».
        if k == "estaciones_csv":
            a.cierto(t["estacion"].tolist() == list(range(1, len(t) + 1)),
                     "extracto: la columna estacion es un número de orden de 1 a n", f"{t['estacion'].iloc[-1]}")
    for k, orig in (("sedes", "bogota_colegios.gpkg"), ("localidades", "bogota_localidades.gpkg"),
                    ("estaciones", "colombia_estaciones_clima.gpkg"),
                    ("departamentos", "colombia_adm1.gpkg")):
        f = EXT[k]
        x, y = gpd.read_file(RAIZ / f["ruta"]), gpd.read_file(PROCESADO / orig)
        cols = [c for c in y.columns if c != y.geometry.name]
        a.cierto(len(x) == f["filas"] == len(y) and list(x.columns) == list(y.columns)
                 and [c for c in x.columns if c != x.geometry.name] == f["columnas"]
                 and x.crs == y.crs and bool(x.geometry.geom_equals_exact(y.geometry, 0).all())
                 and all(x[c].equals(y[c]) for c in cols),
                 f"extracto: {f['archivo']} es {orig}", f"{len(x)} filas")
    em = gpd.read_file(RAIZ / EXT["municipios"]["ruta"])
    FM = EXT["municipios"]
    a.cierto(len(em) == FM["filas"] == len(mun) and em.crs.to_epsg() == FM["crs_epsg"] == 9377
             and [c for c in em.columns if c != em.geometry.name] == FM["columnas"]
             and bool(em.is_valid.all()) and not bool(em.is_empty.any()),
             "extracto: municipios, filas, CRS, columnas y validez", f"{len(em)} · EPSG:{em.crs.to_epsg()}")
    a.cierto(sorted(em["divipola"]) == sorted(mun["divipola"].astype(str)),
             "extracto: los mismos 1 122 códigos DIVIPOLA que la capa")
    nv = lambda g: int(shapely.get_num_coordinates(np.asarray(g.values, dtype=object)).sum())
    SP = EXT["simplificacion"]
    CF = EXT["cifras"]
    a.cierto(nv(em.geometry) == SP["extracto_vertices"] == CF["extracto"]["n_vertices"]
             and nv(mun.geometry) == SP["completo_vertices"] == CF["completo"]["n_vertices"],
             "extracto: vértices del extracto y del completo",
             f"{nv(em.geometry)} de {nv(mun.geometry)}")
    a.igual(SP["pct_vertices"], 100 * SP["extracto_vertices"] / SP["completo_vertices"],
            "extracto: porcentaje de vértices que quedan", tol=1e-8)
    a.igual(SP["completo_mb"], round((PROCESADO / "colombia_adm2.gpkg").stat().st_size / 1e6, 1),
            "extracto: lo que pesa el completo (MB)", tol=0)
    a.igual(EXT["mb_nuevos"], round(sum((RAIZ / EXT[k]["ruta"]).stat().st_size
                                        for k in ("municipios", "estaciones_csv", "sedes_csv")) / 1e6, 1),
            "extracto: MB nuevos en entrega/datos", tol=0)
    # Las cifras de los bloques de los módulos 4 y 6, rehechas con pyproj sobre los dos.
    ESF2 = pyproj.Geod(a=D["medir"]["esfera_local"]["radio_s2_m"], b=D["medir"]["esfera_local"]["radio_s2_m"])
    for nm, capa in (("extracto", em), ("completo", mun)):
        c = CF[nm]
        ll = capa.to_crs(4326)
        ver_c = np.array([area_geod(g) for g in ll.geometry])
        rz = ll.to_crs(9377).area.values / ver_c
        a.igual(float(rz.min()), c["razon_min_9377"], f"{nm}: razón mínima de 9377", tol=2e-7)
        a.cerca(float(ll.to_crs(9377).area.sum()) / 1e6, c["suma_9377_km2"], f"{nm}: suma de áreas en 9377 (km²)", rel=1e-8)
        u = ll.geometry.union_all()
        a.cerca(area_geod(u) / 1e6, c["area_elipsoide_km2"], f"{nm}: área de la unión, elipsoide (km²)", rel=1e-6)
        a.cerca(area_geod(u) / 1e6, c["area_elipsoide_union_plana_km2"], f"{nm}: la unión plana, elipsoide (km²)", rel=1e-6)
        a.cerca(abs(ESF2.geometry_area_perimeter(u)[0]) / 1e6, c["area_esfera_km2"],
                f"{nm}: área de la unión, esfera de s2 (km²)", rel=1e-6)
        a.igual(c["dif_esfera_km2"], c["area_esfera_km2"] - c["area_elipsoide_km2"],
                f"{nm}: esfera menos elipsoide (km²)", tol=1e-6)
    a.cierto(abs(CF["completo"]["razon_min_9377"] - fila[9377]["razon_min"]) < 1e-9
             and abs(CF["completo"]["dif_esfera_km2"] - ME["dif_esfera_km2"]) < 1e-6
             and abs(CF["completo"]["area_elipsoide_km2"] - ME["area_elipsoide_km2"]) < 1e-6,
             "extracto: el completo da lo que el capítulo publica")
    pct_ = lambda z: round(100 * z["dif_esfera_km2"] / z["area_elipsoide_km2"], 2)
    a.cierto(CF["dif_esfera_pct"] == [pct_(CF["completo"]), pct_(CF["extracto"])]
             and pct_(CF["completo"]) == pct_(CF["extracto"])
             and round(CF["extracto"]["razon_min_9377"], 6) == round(CF["completo"]["razon_min_9377"], 6),
             "extracto: a las cifras que imprimen los bloques, no se nota",
             f"{CF['dif_esfera_pct']} % · {CF['extracto']['razon_min_9377']:.6f}")
    # LA COTA DEL MÓDULO 4: el completo no baja de k₀²; el extracto sí, por la simplificación,
    # y por eso el texto da la razón del completo.
    a.cierto(CF["completo"]["razon_min_9377"] >= k0_py[9377] ** 2 > CF["extracto"]["razon_min_9377"],
             "la razón mínima del completo no baja de k₀²; la del extracto sí",
             f"{CF['completo']['razon_min_9377']:.10f} ≥ {k0_py[9377] ** 2:.8f} > {CF['extracto']['razon_min_9377']:.10f}")

    # -----------------------------------------------------------------
    a.titulo("Formato y coherencia general")
    txt = json.dumps(D, ensure_ascii=False)
    for cad in ("Bogotá", "Colombia", "área"):
        a.cierto(cad in txt, f"las tildes llegan enteras: «{cad}»")
    # LA CORRUPCIÓN SE BUSCA POR SU HUELLA, no por la ausencia de la
    # cadena buena. Es la lección de T0.5 —las tildes no desaparecen, se
    # convierten en otra cosa— y aquí la volvió a demostrar el arnés: la
    # inyección corrompía UNA aparición de «Bogotá» de las muchas que
    # hay, y `"Bogotá" in txt` seguía siendo cierto. Buscar `<c3>` sí
    # falla, porque esa secuencia no puede estar en un texto sano.
    for archivo, obj in (("datos", D), ("soluciones", S), ("mapas", M), ("graficos", GR)):
        crudo = json.dumps(obj, ensure_ascii=False)
        malas = [h for h in ("<c3>", "<c2>", "Ã", "â€", "\ufffd") if h in crudo]
        a.cierto(not malas, f"{archivo}: ni una tilde convertida en bytes crudos",
                 "" if not malas else f"aparece {malas}")
    for etq, obj in (("datos", D), ("soluciones", S), ("mapas", M)):
        malos = list(sin_nan(obj))
        a.cierto(not malos, f"{etq}: ni un NaN ni un infinito",
                 "" if not malos else f"{len(malos)}, p. ej. {malos[:3]}")
    for etq, obj in (("datos", D), ("soluciones", S)):
        peor = [(r, n) for r, n in decimales(obj) if n > 10]
        a.cierto(not peor, f"{etq}: ningún flotante pasa de 10 decimales",
                 "" if not peor else f"{len(peor)}, p. ej. {peor[:3]}")
    # Y HAY QUE DECIR HASTA DÓNDE LLEGA ESA COMPROBACIÓN, porque el arnés
    # descubrió que sobre magnitudes grandes es INCAPAZ de fallar: un
    # `double` con parte entera de siete cifras no puede cargar más de
    # diez decimales, así que inyectarle once no cambia nada. La
    # comprobación es legítima —protege el doble redondeo de las cifras
    # pequeñas, que son casi todas las del capítulo— pero su cobertura
    # tiene un techo, y callarlo la convertiría en una garantía falsa.
    grandes = [r for r, _ in decimales(D) if True]
    a.salta("el tope de decimales con siete cifras enteras",
            "un double no puede llevar más de ~10 decimales ahí: la comprobación no puede fallar")

    a.igual(D["meta"]["capitulo"], 2, "el capítulo declarado")
    a.igual(D["meta"]["semilla"], 2026, "la semilla declarada")
    a.cierto(D["meta"]["anclas_verificadas"] >= 20,
             "el generador verificó sus anclas contra la literatura",
             str(D["meta"]["anclas_verificadas"]))
    a.cierto(D["meta"]["proj"].startswith("9."),
             "y declara la versión de PROJ con la que midió", D["meta"]["proj"])
    a.cierto(D["meta"]["controles_de_comportamiento"] >= 30,
             "el generador ejecutó sus controles de comportamiento (D6)",
             str(D["meta"]["controles_de_comportamiento"]))
    a.igual(S["meta"]["capitulo"], 2, "las soluciones son del capítulo 2")
    a.igual(S["meta"]["n_ejercicios"], 11, "y son ONCE ejercicios (R5 · T5.2)")
    a.igual(S["meta"]["semilla"], D["meta"]["semilla"], "los dos guiones comparten semilla")

    # Los ejercicios: sus conclusiones se recalculan desde sus propias cifras
    # y, desde R5 · T5.2, desde el extracto que leen, con pyproj y shapely.
    gpd_ext = lambda k: gpd.read_file(RAIZ / EXT[k]["ruta"])
    e1 = S["e1"]["solucion"]
    # E1 (R5 · T5.2): por departamento, y con cada uno en su zona. Se rehace
    # entero sobre el extracto: el área geodésica con pyproj, la proyectada
    # con cada CRS, y la zona por el meridiano central del registro.
    ll1 = em.to_crs(4326)
    dp1 = em["departamento"].values
    ver1 = pd.Series([abs(GEOD.geometry_area_perimeter(g)[0]) for g in ll1.geometry]).groupby(dp1).sum()
    err1 = lambda crs: 100 * (ll1.to_crs(crs).area.groupby(dp1).sum() / ver1 - 1)
    e3116_1, e9377_1 = err1(3116), err1(9377)
    isla1 = ver1.index.str.startswith("Archip")
    zonas1 = np.array([3114, 3115, 3116, 3117, 3118])
    mer1 = np.array([pyproj.CRS(int(z)).to_dict()["lon_0"] for z in zonas1])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        lonc1 = ll1.dissolve(by="departamento").geometry.centroid.x
    zona1 = zonas1[np.abs(lonc1.values[:, None] - mer1).argmin(axis=1)]
    ez1 = pd.Series([100 * (ll1[dp1 == d].to_crs(int(z)).area.sum() / ver1[d] - 1)
                     for d, z in zip(lonc1.index, zona1)], index=lonc1.index)
    c1 = lambda e: (float(e[~isla1].abs().max()), float(e[~isla1].abs().median()))
    C1 = e1["continente"]
    a.igual(int((e9377_1.abs() < e3116_1.abs()).sum()), e1["gana_9377"], "E1: departamentos en que 9377 gana a 3116")
    for etq, e, kp, km in (("3116", e3116_1, "peor_3116_pct", "mediano_3116_pct"),
                           ("9377", e9377_1, "peor_9377_pct", "mediano_9377_pct"),
                           ("su zona", ez1, "peor_zona_pct", "mediano_zona_pct")):
        a.igual(c1(e)[0], C1[kp], f"E1: peor error continental de {etq} (%)", tol=1e-6)
        a.igual(c1(e)[1], C1[km], f"E1: error mediano continental de {etq} (%)", tol=1e-6)
    a.cierto(sorted(zip(lonc1.index, zona1.tolist())) == sorted(zip(e1["departamentos"], e1["zona"])),
             "E1: la zona de cada departamento", f"{[int((zona1 == z).sum()) for z in zonas1]}")
    a.cierto([int((zona1 == z).sum()) for z in zonas1] == e1["zonas"]["n_departamentos"],
             "E1: departamentos por zona")
    a.igual(int((ez1.abs() < e9377_1.abs()).sum()), e1["gana_zona"], "E1: departamentos en que su zona gana a 9377")
    k1 = ver1.index[isla1][0]
    a.cierto(abs(abs(e3116_1[k1]) - e1["isla"]["err_3116_pct"]) < 1e-6
             and abs(abs(e9377_1[k1]) - e1["isla"]["err_9377_pct"]) < 1e-6
             and abs(abs(ez1[k1]) - e1["isla"]["err_zona_pct"]) < 1e-6
             and int(zona1[list(lonc1.index).index(k1)]) == e1["isla"]["zona"],
             "E1: el archipiélago en 3116, 9377 y su zona", f"EPSG:{e1['isla']['zona']}")
    au_isla = pyproj.CRS(e1["isla"]["zona"]).area_of_use
    a.cierto(e1["isla"]["en_area_de_uso"] is False and not (au_isla.west <= lonc1[k1] <= au_isla.east),
             "E1: el archipiélago, fuera del área de uso de su zona", f"{lonc1[k1]:.3f}")
    a.cierto(C1["peor_zona_pct"] < C1["peor_9377_pct"] < C1["peor_3116_pct"]
             and C1["mediano_zona_pct"] < C1["mediano_3116_pct"] < C1["mediano_9377_pct"],
             "E1: el orden de los tres criterios que dice la lectura")
    # Que no repite el módulo 4: ninguna cifra del ejercicio es una de las municipales.
    m4 = {round(abs(x), 5) for x in [D["epsg"]["continente"][k] for k in ("max_3116_pct", "max_9377_pct",
                                                                   "med_3116_pct", "med_9377_pct")]
          + D["epsg"]["archipielago"]["err_3116_pct"] + D["epsg"]["archipielago"]["err_9377_pct"]}
    e1v = {round(abs(v), 5) for v in [C1[k] for k in C1 if k.endswith("_pct")]
           + [e1["isla"][k] for k in ("err_3116_pct", "err_9377_pct", "err_zona_pct")]}
    a.cierto(not (m4 & e1v), "E1: ninguna cifra es una de las que publica el módulo 4", str(sorted(m4 & e1v)))
    a.cierto(e1["extracto"]["mismas_respuestas"] is True and e1["extracto"]["dif_err_max_pp"] < 0.01,
             "E1: el polígono completo no cambia ninguna respuesta", f"{e1['extracto']['dif_err_max_pp']:.5f} pp")
    e2 = S["e2"]["solucion"]
    a.cierto(all(e2["radios"][i]["n_cambian"] <= e2["radios"][i + 1]["n_cambian"]
                 for i in range(len(e2["radios"]) - 1)),
             "E2: cuanto mayor el radio, más sedes cambian de cuenta")
    a.cierto(e2["cuenta_de_menos"] is True,
             "E2: el buffer en grados cuenta de menos",
             "siempre, o sea sesgo con signo")
    # E2 (ronda 1): los radios se MIDEN sobre el elipsoide. Salían de dos constantes, una de la
    # esfera, y daban un radio norte-sur de 499.16 m, mayor que el este-oeste: al revés. Se rehacen
    # con pyproj. Y lo de s2: sin apagarlo, `dist` va en metros.
    kg2, al2, s2e = e2["km_por_grado"], e2["alcance_m"], e2["sin_apagar_s2"]
    la2, d500 = e2["lat_media_bogota"], 0.5 / kg2["conversion"]
    a.igual(d500, s2e["dist_500"], "E2: 500 m «en grados» con la constante del ecuador", tol=1e-9)
    for etq, la, k_ns, k_eo in (("Bogotá", la2, "ns_bogota", "eo_bogota"),
                                ("Oslo", 59.9139, "ns_oslo", "eo_oslo")):
        a.igual(GEOD.inv(lon0, la, lon0, la + d500)[2], al2[k_ns], f"E2: alcance norte-sur en {etq} (m)", tol=1e-3)
        a.igual(GEOD.inv(lon0, la, lon0 + d500, la)[2], al2[k_eo], f"E2: alcance este-oeste en {etq} (m)", tol=1e-3)
    a.igual(GEOD.inv(lon0, la2 - .5, lon0, la2 + .5)[2] / 1000, kg2["latitud_bogota"],
            "E2: un grado de latitud en Bogotá (km)", tol=1e-5)
    a.igual(GEOD.inv(lon0 - .5, la2, lon0 + .5, la2)[2] / 1000, kg2["longitud_bogota"],
            "E2: un grado de longitud en Bogotá (km)", tol=1e-5)
    # E2 (V-07): cada dirección tiene su causa. De este a oeste, el coseno.
    a.igual(GEOD.inv(lon0 - .5, 0, lon0 + .5, 0)[2] / 1000, kg2["longitud_ecuador"],
            "E2: un grado de longitud en el ecuador (km)", tol=1e-5)
    a.cierto(abs(kg2["longitud_ecuador"] - kg2["conversion"]) < 0.005
             and abs(kg2["conversion"] * math.cos(math.radians(la2)) - kg2["longitud_bogota"]) < 0.005,
             "E2: de este a oeste el déficit ES el coseno de la latitud",
             f"{kg2['conversion'] * math.cos(math.radians(la2)):.3f} vs {kg2['longitud_bogota']:.3f} km")
    a.cierto(kg2["latitud_bogota"] < kg2["longitud_bogota"] < kg2["conversion"],
             "E2: la causa es la constante: los dos grados son menores",
             f"{kg2['latitud_bogota']:.2f} < {kg2['longitud_bogota']:.2f} < {kg2['conversion']}")
    a.cierto(al2["ns_bogota"] < al2["eo_bogota"] < 500,
             "E2: en Bogotá queda corto por los dos lados, más de N a S",
             f"{al2['ns_bogota']:.2f} · {al2['eo_bogota']:.2f}")
    a.igual(al2["eo_bogota"] / al2["ns_bogota"], e2["forma_bogota"], "E2: la forma en Bogotá", tol=1e-8)
    a.igual(al2["eo_oslo"] / al2["ns_oslo"], e2["forma_oslo"], "E2: la forma en Oslo", tol=1e-8)
    a.cierto(e2["forma_oslo"] < 0.55 < 1 < e2["forma_bogota"],
             "E2: en Oslo mide de E a O la mitad; en Bogotá, no",
             f"{e2['forma_oslo']:.5f} vs {e2['forma_bogota']:.5f}")
    a.cierto(all(r["sentido"][1] == 0 and r["sentido"][0] == r["n_cambian"] for r in e2["radios"]),
             "E2: ninguna sede sale con vecinos de más")
    a.cierto(all(r["con_s2"][0] > 3 * r["n_cambian"] for r in e2["radios"])
             and s2e["area_buffer_500_m2"] < 1,
             "E2: sin apagar s2, el buffer mide milímetros",
             f"{[r['con_s2'][0] for r in e2['radios']]} · {s2e['area_buffer_500_m2']:.5f} m²")
    a.igual(1000 * s2e["dist_500"], s2e["dist_500_mm"], "E2: esos «grados», en milímetros", tol=1e-6)
    e3 = S["e3"]["solucion"]
    # E3 (R5 · T5.2): las dos reglas, en el caso real y con los rangos solapados, rehechas con
    # shapely sobre las filas que R invirtió (`filas_invertidas`, 1-based).
    est3 = gpd_ext("estaciones").to_crs(4326)
    dpt3 = gpd_ext("departamentos").to_crs(4326)
    xy3 = np.column_stack([est3.geometry.x, est3.geometry.y])
    malas3 = np.array(e3["filas_invertidas"]) - 1
    # Las filas son las del sorteo que el enunciado le da al estudiante, no un dato que se
    # crea porque viene de R: se vuelve a sortear con la semilla que el enunciado nombra.
    _sem3 = re.findall(r"set\.seed\((\d+)\)", " ".join(S["e3"]["enunciado"])
                       if isinstance(S["e3"]["enunciado"], list) else S["e3"]["enunciado"])
    _k3 = round(0.12 * len(xy3))
    _r3 = subprocess.run(["sh", str(RAIZ / "precalculo" / "rscript.sh"), "-e",
                          f"set.seed({_sem3[0] if _sem3 else 'NA'}L); "
                          f"cat(sort(sample({len(xy3)}, {_k3})))"],
                         cwd=RAIZ, capture_output=True, text=True, timeout=120)
    _sorteo3 = [int(v) for v in _r3.stdout.split()] if _r3.returncode == 0 else []
    a.cierto(len(_sem3) == 1 and _sorteo3 == list(e3["filas_invertidas"]),
             "E3: las filas invertidas son las del sorteo del enunciado",
             f"semilla {_sem3} · {_r3.stderr.strip()[-80:] if _r3.returncode else len(_sorteo3)}")
    verdad3 = np.isin(np.arange(len(xy3)), malas3)
    norm3 = lambda t: t.lower().translate(str.maketrans("áéíóúÁÉÍÓÚ", "aeiouAEIOU"))
    decl3 = np.array([norm3(t) for t in est3["departamento"]])
    nom3 = np.array([norm3(t) for t in dpt3["shapeName"]])

    def inv3(m):
        m = m.copy(); m[malas3] = m[malas3][:, ::-1]; return m

    def caja3(m, cj):
        return ~((m[:, 0] >= cj[0]) & (m[:, 0] <= cj[1]) & (m[:, 1] >= cj[2]) & (m[:, 1] <= cj[3]))

    def dpto3(m, geom):
        ip, iq = geom.sindex.query(gpd.GeoSeries(gpd.points_from_xy(m[:, 0], m[:, 1]), crs=4326),
                                   predicate="intersects")
        dentro = np.zeros(len(m), bool)
        dentro[ip[nom3[iq] == decl3[ip]]] = True
        return ~dentro

    def conf3(s, sucio, limpio):
        arr = sucio.copy(); arr[s] = sucio[s][:, ::-1]
        return ([int((s & verdad3).sum()), int((s & ~verdad3).sum()), int((~s & verdad3).sum())],
                int((np.abs(arr - limpio).sum(axis=1) < 1e-9).sum()))

    CJ3 = np.array(e3["caja"])
    s3 = inv3(xy3)
    rc, rcb = conf3(caja3(s3, CJ3), s3, xy3)
    rd, rdb = conf3(dpto3(s3, dpt3.geometry), s3, xy3)
    a.cierto(len(malas3) == e3["n_invertidas"] == round(0.12 * len(xy3)) and rc == e3["real"]["caja"]
             and rd == e3["real"]["departamento"] and [rcb, rdb] == e3["real"]["bien"],
             "E3: caja y departamento en el caso real", f"{rc} · {rd} · {[rcb, rdb]}")
    D3 = round(xy3[:, 1].mean() - xy3[:, 0].mean())
    xyd3 = xy3 + [D3, 0]
    gd3 = gpd.GeoSeries(dpt3.geometry.translate(xoff=D3), crs=4326)
    sd3 = inv3(xyd3)
    dc, dcb = conf3(caja3(sd3, CJ3 + [D3, D3, 0, 0]), sd3, xyd3)
    dd, ddb = conf3(dpto3(sd3, gd3), sd3, xyd3)
    a.cierto(D3 == e3["desplazamiento_grados"] and dc == e3["desplazado"]["caja"]
             and dd == e3["desplazado"]["departamento"] and [dcb, ddb] == e3["desplazado"]["bien"],
             "E3: caja y departamento con los rangos solapados", f"Δ {D3} · {dc} · {dd}")
    solapa = lambda cj: not (cj[1] < cj[2] or cj[3] < cj[0])
    a.cierto(e3["solapan_las_cajas"] is solapa(CJ3) is False and e3["solapan_desplazadas"] is True
             and solapa(CJ3 + [D3, D3, 0, 0]),
             "E3: los rangos no se solapan, y desplazados sí")
    a.cierto(dc[0] == 0 and dc[2] == e3["n_invertidas"] and 0 < dd[2] < dd[0],
             "E3: desplazada, la caja se calla y el dpto. ve casi todas", f"{dc} · {dd}")
    fnd3 = np.where(~dpto3(sd3, gd3) & verdad3)[0]
    _ip, _iq = gd3.sindex.query(gpd.GeoSeries(gpd.points_from_xy(sd3[fnd3, 0], sd3[fnd3, 1]), crs=4326),
                                predicate="intersects")
    _primero = {}
    for _a, _b in zip(_ip, _iq):
        _primero[_a] = min(_b, _primero.get(_a, _b))          # el primer polígono, como dpto_de() en R
    fn_suyo3 = len(fnd3) > 0 and all(_a in _primero and nom3[_primero[_a]] == decl3[fnd3[_a]]
                                     for _a in range(len(fnd3)))
    a.cierto(e3["desplazado"]["fn_caen_en_su_departamento"] is fn_suyo3 is True and len(fnd3) == dd[2],
             "E3: las que se escapan caen en su propio departamento", str(len(fnd3)))
    # (d) Verificación de la T5.2 (H1): la regla del municipio declarado, en el país desplazado.
    mun3 = em.to_crs(4326)
    sin3 = str.maketrans("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunAEIOUUN")
    cl3 = lambda ms, ds: np.array([f"{m.translate(sin3).lower()}|{d.translate(sin3).lower()}" for m, d in zip(ms, ds)])
    km3, kp3 = cl3(est3["municipio"], est3["departamento"]), cl3(mun3["municipio"], mun3["departamento"])
    gm3 = gpd.GeoSeries(mun3.geometry.translate(xoff=D3), crs=4326)
    ipm, iqm = gm3.sindex.query(gpd.GeoSeries(gpd.points_from_xy(sd3[:, 0], sd3[:, 1]), crs=4326),
                                predicate="intersects")
    dentro_m = np.zeros(len(sd3), bool)
    dentro_m[ipm[kp3[iqm] == km3[ipm]]] = True
    smun3 = ~dentro_m
    dm3, dmb3 = conf3(smun3, sd3, xyd3)
    sinp3 = ~np.isin(km3, kp3)
    M3 = e3["municipio"]
    a.cierto(dm3 == e3["desplazado"]["municipio"] and dmb3 == e3["desplazado"]["bien_municipio"],
             "E3: la regla del municipio, desplazada", f"{dm3} · bien {dmb3}")
    a.cierto([int(sinp3.sum()), int((smun3 & ~verdad3 & sinp3).sum()), int((smun3 & ~verdad3 & ~sinp3).sum()),
              int(smun3[fnd3].sum())] == [M3["sin_poligono"], M3["fp_nombre"], M3["fp_fuera"],
                                          M3["caza_fn_departamento"]]
             and M3["caza_fn_departamento"] == len(fnd3) > 0 and dm3[2] == 0 and dm3[1] > dd[1],
             "E3: el municipio caza las que se escapan, con más FP", f"{M3['fp_nombre']} + {M3['fp_fuera']}")
    # Reverificación (O5): de los FP por el nombre, los que son variantes de escritura.
    def _lev(x, y):
        fila = list(range(len(y) + 1))
        for i, cx in enumerate(x, 1):
            prev, fila[0] = fila[0], i
            for j, cy in enumerate(y, 1):
                prev, fila[j] = fila[j], min(fila[j] + 1, fila[j - 1] + 1, prev + (cx != cy))
        return fila[-1]
    _limpia = lambda t: re.sub(r"[^a-z ]", "", re.sub(r" *\(.*\)", "", t.translate(sin3).lower()))
    _ipv, _iqv = mun3.sindex.query(est3.geometry, predicate="intersects")
    _pv = {}
    for _a, _b in zip(_ipv, _iqv):
        _pv[_a] = min(_b, _pv.get(_a, _b))
    def _variante(k):
        if k not in _pv:
            return False
        x, y = _limpia(est3["municipio"].iloc[k]), _limpia(mun3["municipio"].iloc[_pv[k]])
        return x in y or y in x or _lev(x, y) <= 2
    var3 = sum(_variante(k) for k in np.where(smun3 & ~verdad3 & sinp3)[0])
    a.cierto(var3 == M3["fp_nombre_variante"] > M3["fp_nombre"] / 2
             and f"{M3['fp_nombre_variante']} de ellas son variantes de escritura" in S["e3"]["lectura"],
             "E3: los FP por el nombre, casi todos variantes", f"{var3} de {M3['fp_nombre']}")
    fp3 = np.where(dpto3(s3, dpt3.geometry) & ~verdad3)[0]
    a.cierto(sorted(est3["estacion"].iloc[fp3]) == sorted(e3["falsos_positivos"]["estacion"]),
             "E3: los falsos positivos son esas estaciones", str(len(fp3)))
    e4 = S["e4"]["solucion"]
    a.cierto(e4["vecino_intacto"] == (e4["n_cambia_vecino"] == 0),
             "E4: la bandera del vecino coincide con su conteo")
    a.cierto(e4["umbral_falla"] is True,
             "E4: y el umbral sí discrepa")
    a.cierto(all(e4["umbrales"][i]["discrepan"] <= e4["umbrales"][i + 1]["discrepan"]
                 for i in range(len(e4["umbrales"]) - 1)),
             "E4: las discrepancias crecen con el umbral")
    # E4 (ronda 1): la lectura decía que un grado de longitud mide «el 99.67 %» de uno de latitud y
    # que el umbral falla por pares que se mueven «un 0.3 %», las dos cifras a mano. Lo que falla es
    # la constante. Se rehace ENTERO sobre las estaciones del CSV, con pyproj: las dos matrices, los
    # umbrales, el sentido de las discrepancias y la razón km/grado de cada par.
    ii, jj = np.triu_indices(len(est), k=1)
    d_geo = np.array(GEOD.inv(lon[ii], lat[ii], lon[jj], lat[jj])[2])
    d_gra = np.hypot(lon[ii] - lon[jj], lat[ii] - lat[jj])
    a.igual(len(ii), e4["n_pares"], "E4: los pares de estaciones")
    kmg = (d_geo / 1000) / d_gra
    kg4 = e4["km_por_grado"]
    a.igual(float(kmg.min()), kg4["rango"][0], "E4: km por grado, el par mínimo", tol=1e-4)
    a.igual(float(np.median(kmg)), kg4["mediana"], "E4: km por grado, la mediana", tol=1e-4)
    a.igual(float(kmg.max()), kg4["rango"][1], "E4: km por grado, el par máximo", tol=1e-4)
    a.cierto(kg4["rango"][1] < kg4["conversion"],
             "E4: 111.32 km por grado supera a TODOS los pares",
             f"máximo {kg4['rango'][1]:.3f}")
    a.igual(100 * (kg4["conversion"] / kg4["mediana"] - 1), kg4["exceso_pct_med"],
            "E4: lo que se pasa la conversión, en mediana (%)", tol=1e-6)
    for u in e4["umbrales"]:
        ug = d_gra <= u["umbral_km"] / kg4["conversion"]
        ur = d_geo <= u["umbral_km"] * 1000
        um = d_gra <= u["umbral_km"] / float(np.median(kmg))
        a.cierto([int(ug.sum()), int(ur.sum()), int((ug != ur).sum()), int((~ug & ur).sum()),
                  int((ug & ~ur).sum()), int((um != ur).sum())]
                 == [u["pares_grados"], u["pares_geodesica"], u["discrepan"], u["sentido"][0], u["sentido"][1],
                     u["variantes"][0]],
                 f"E4 a {u['umbral_km']} km: vecinos, discrepancias y su sentido",
                 f"{int((ug != ur).sum())} discrepan · faltan {int((~ug & ur).sum())} · sobran {int((ug & ~ur).sum())}")
    a.cierto(e4["umbral_siempre_corto"] is True and all(u["sentido"][1] == 0 for u in e4["umbrales"]),
             "E4: el umbral en grados se queda corto SIEMPRE")
    la4 = float(lat.mean()); lo4 = float(lon.mean())
    a.igual(la4, e4["lat_media"], "E4: la latitud media de las estaciones", tol=1e-8)
    g_lon = GEOD.inv(lo4 - .5, la4, lo4 + .5, la4)[2] / 1000
    g_lat = GEOD.inv(lo4, la4 - .5, lo4, la4 + .5)[2] / 1000
    a.igual(g_lon / g_lat, e4["anisotropia"], "E4: grado de longitud entre grado de latitud", tol=1e-7)
    a.cierto(abs(g_lon - e4["grado_km"]["longitud"]) < 1e-5 and abs(g_lat - e4["grado_km"]["latitud"]) < 1e-5,
             "E4: lo que mide cada grado a la latitud media (km)", f"{g_lon:.3f} · {g_lat:.3f}")
    a.cierto(e4["anisotropia"] > 1,
             "E4: sobre el elipsoide el de longitud es el MÁS LARGO ahí",
             f"{e4['anisotropia']:.5f} (la esfera daría cos φ = {math.cos(math.radians(la4)):.5f})")
    e5 = S["e5"]["solucion"]
    a.cierto(all(e5["tasa_pct"][i] <= e5["tasa_pct"][i + 1] + 1e-9
                 for i in range(len(e5["tasa_pct"]) - 1)),
             "E5: la tasa crece monótonamente con sigma")
    # EL SIGMA DESPEJADO ESTÁ EN EL CRUCE, NO POR DEBAJO DE ÉL (2026-09-23).
    # Esto exigía «tasa ≤ 1,2 × objetivo», un margen a ojo que dejaba pasar
    # la tasa de 1,0036 % que la solución publicaba como si cumpliera el 1 %.
    # Lo que se puede exigir es que el objetivo quede a menos de tres errores
    # de Monte Carlo de la tasa medida, y el resto de la cadena se recalcula.
    a.cierto(abs(e5["tasa_en_sigma_max_pct"] - e5["objetivo_pct"]) <= 3 * e5["ee_tasa_400_pp"],
             "E5: el sigma despejado está en el cruce del 1 %",
             f"{e5['tasa_en_sigma_max_pct']:.4f} % ± {e5['ee_tasa_400_pp']:.4f}")
    a.cerca(e5["ee_tasa_40_pp"], e5["ee_tasa_400_pp"] * (400 / 40) ** 0.5,
            "E5: el error con 40 réplicas es el de 400 por raíz de 10", 1e-8)
    s_b, t_b = e5["sigma_barrido_m"], e5["tasa_pct"]
    i5 = max(i for i, s in enumerate(s_b) if s <= e5["sigma_max_m"])
    a.cerca((t_b[i5 + 1] - t_b[i5]) / (s_b[i5 + 1] - s_b[i5]), e5["pendiente_pp_por_m"],
            "E5: la pendiente, de los nodos que encierran el sigma", 1e-8)
    a.cerca(e5["ee_tasa_40_pp"] / e5["pendiente_pp_por_m"], e5["ee_sigma_m"],
            "E5: el error del sigma, error de la tasa entre pendiente", 1e-6)
    a.cierto(e5["ancho_biseccion_m"] < e5["ee_sigma_m"],
             "E5: la bisección afina por debajo del error del sigma")
    a.igual(round(e5["sigma_max_m"]), e5["sigma_redondeado_m"],
            "E5: el sigma redondeado al metro")
    a.igual(math.floor(e5["sigma_max_m"] - e5["k_prudencia"] * e5["ee_sigma_m"]),
            e5["sigma_prudente_m"], "E5: el sigma prudente, con su margen")
    # E5 (R5 · T5.2, C2-16): la precisión exigida en decimales de coordenada, MEDIDA, y la misma
    # que publica el módulo 9.
    r5, red9 = e5["redondeo"], {r["decimales"]: r for r in D["posicional"]["redondeos"]}
    a.cierto(all(abs(t - red9[d]["pct_cambian"]) < 1e-8 for d, t in zip(r5["decimales"], r5["tasa_pct"])),
             "E5: el redondeo da las tasas del módulo 9", str(r5["tasa_pct"]))
    a.igual(min(d for d, t in zip(r5["decimales"], r5["tasa_pct"]) if t <= e5["objetivo_pct"]),
            r5["decimales_que_cumplen"], "E5: los decimales que cumplen el 1 %")
    a.igual(red9[r5["decimales_que_cumplen"]]["desplaz_med_m"], r5["desplaz_med_3_m"],
            "E5: el desplazamiento medio con esos decimales", tol=1e-9)
    a.cierto("decimales_equivalentes" not in e5, "E5: sin el campo muerto de los decimales equivalentes")

    # --- Los seis ejercicios nuevos (R5 · T5.2) -------------------------
    a.cierto(sorted(k for k in S if k.startswith("e")) == sorted(f"e{k}" for k in range(1, 12)),
             "las soluciones son e1 a e11")
    a.cierto(all(isinstance(S[f"e{k}"].get("pista"), str) and S[f"e{k}"]["pista"].strip()
                 and S[f"e{k}"].get("modulos")
                 for k in range(1, 12)), "cada ejercicio trae pista y módulos")
    cubre = {m for k in range(1, 12) for m in np.atleast_1d(S[f"e{k}"]["modulos"]).tolist()}
    a.cierto(cubre == set(range(1, 12)), "entre todos cubren los módulos 1 a 11", str(sorted(cubre)))
    # E6: el datum. pyproj elige su operación; se exige la misma cifra que R.
    e6 = S["e6"]["solucion"]
    lo6, la6 = xy3[:, 0], xy3[:, 1]
    mal6 = lambda dest: pyproj.Transformer.from_crs(4326, dest, always_xy=True).transform(lo6, la6)
    x6, y6 = mal6(4218)
    d6 = np.array(GEOD.inv(lo6, la6, x6, y6)[2])
    a.cierto(abs(d6.mean() - e6["d4218_m"]["media"]) < 1e-3 and abs(d6.min() - e6["d4218_m"]["min"]) < 1e-3
             and abs(d6.max() - e6["d4218_m"]["max"]) < 1e-3
             and est3["estacion"].iloc[d6.argmin()] == e6["d4218_m"]["estacion_min"]
             and est3["estacion"].iloc[d6.argmax()] == e6["d4218_m"]["estacion_max"],
             "E6: lo que mueve leer Bogotá 1975 como WGS84 (m)", f"{d6.mean():.3f} · {d6.min():.3f} · {d6.max():.3f}")
    a.cierto(float(np.max(GEOD.inv(lo6, la6, *mal6(4686))[2])) < 1e-6 and e6["d4686_max_m"] < 1e-6,
             "E6: con 4686 no se mueve nada")

    def dpto6(x, y):
        ip, iq = dpt3.sindex.query(gpd.GeoSeries(gpd.points_from_xy(x, y), crs=4326), predicate="intersects")
        prim = pd.Series(iq, index=ip).groupby(level=0).min()
        out = np.full(len(x), None, dtype=object)
        out[prim.index] = dpt3["shapeName"].values[prim.values]
        return out

    a6, b6 = dpto6(lo6, la6), dpto6(x6, y6)
    ch6 = np.array([u != v for u, v in zip(a6, b6)])
    a.cierto(int(ch6.sum()) == e6["cambian"]["n"] and sum(u is None for u in a6) == e6["fuera_antes"]
             and sum(c and v is None for c, v in zip(ch6, b6)) == e6["cambian"]["fuera"]
             and sorted(est3["estacion"][ch6]) == sorted(e6["cambian"]["estacion"]),
             "E6: estaciones que cambian de departamento por el error", f"{int(ch6.sum())}")
    # E7: el vecino de las sedes con cuatro medidas.
    e7 = S["e7"]["solucion"]
    sed7 = gpd_ext("sedes")
    ll7 = sed7.to_crs(4326).geometry
    lo7, la7 = ll7.x.values, ll7.y.values
    x7, y7 = sed7.geometry.x.values, sed7.geometry.y.values
    n7 = len(lo7)
    i7, j7 = np.triu_indices(n7, k=1)
    R_S2 = D["medir"]["esfera_local"]["radio_s2_m"]

    def hav(l1, p1, l2, p2):
        l1, p1, l2, p2 = map(np.radians, (l1, p1, l2, p2))
        h = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin((l2 - l1) / 2) ** 2
        return 2 * R_S2 * np.arcsin(np.sqrt(h))

    d7 = {"elipsoide": np.array(GEOD.inv(lo7[i7], la7[i7], lo7[j7], la7[j7])[2]),
          "esfera": hav(lo7[i7], la7[i7], lo7[j7], la7[j7]),
          "epsg9377": np.hypot(x7[i7] - x7[j7], y7[i7] - y7[j7]),
          "grados": np.hypot(lo7[i7] - lo7[j7], la7[i7] - la7[j7])}
    v7, m7 = {}, {}
    for k7, dv in d7.items():
        M = np.full((n7, n7), np.inf); M[i7, j7] = dv; M[j7, i7] = dv
        v7[k7] = M.argmin(axis=1); m7[k7] = float(M[np.arange(n7), v7[k7]].mean())
        if k7 == "elipsoide":
            M7e = M
        del M
    m7["grados"] *= 111320
    a.cierto({k: int((v7[k] != v7["elipsoide"]).sum()) for k in ("esfera", "epsg9377", "grados")} == e7["cambian"],
             "E7: vecinos cambiados por la esfera, 9377 y los grados", str(e7["cambian"]))
    a.cierto(all(abs(m7[k] - e7["d_vecino_media_m"][k]) < 1e-4 for k in m7),
             "E7: la distancia media al vecino con cada medida (m)", f"{m7['elipsoide']:.3f}")
    a.igual(int((M7e[np.arange(n7), v7["elipsoide"]] == 0).sum()), e7["n_en_cero"], "E7: sedes con otra en el mismo punto")
    del M7e
    c7 = (lo7.mean(), la7.mean())
    t9377 = pyproj.Transformer.from_crs(4326, 9377, always_xy=True)

    def plano7(l1, p1, l2, p2):
        (xa, xb), (ya, yb) = t9377.transform([l1, l2], [p1, p2])
        return math.hypot(xb - xa, yb - ya)

    eo7 = lambda f: f(c7[0], c7[1], c7[0] + .01, c7[1]) / f(c7[0], c7[1], c7[0], c7[1] + .01)
    el7 = eo7(lambda *p: GEOD.inv(*p)[2])
    an7 = {"esfera": eo7(hav) / el7, "epsg9377": eo7(plano7) / el7,
           "grados": eo7(lambda l1, p1, l2, p2: math.hypot(l2 - l1, p2 - p1)) / el7}
    a.cierto(all(abs(an7[k] - e7["anisotropia"][k]) < 1e-6 for k in an7),
             "E7: la anisotropía de cada medida frente al elipsoide", str({k: round(v, 5) for k, v in an7.items()}))
    a.cierto(e7["cambian"]["epsg9377"] == 0 and abs(an7["epsg9377"] - 1) < 1e-4
             and e7["hueco_max_pct"] / 100 < max(abs(v - 1) for v in an7.values()),
             "E7: la conforme no cambia vecinos; el resto, casi empates")
    # E8: la razón proyectada/geodésica por departamento.
    e8 = S["e8"]["solucion"]
    raz8 = pd.DataFrame({c: ll1.to_crs(c).area.groupby(dp1).sum() / ver1 for c in e8["crs"]})
    a.cierto(np.allclose(raz8.median().values, e8["razon_mediana"], atol=1e-6, rtol=0)
             and np.allclose((raz8.max() / raz8.min()).values, e8["mayor_entre_menor"], atol=1e-6, rtol=0),
             "E8: medianas y separación de las cinco proyecciones",
             " · ".join(f"{v:.5f}" for v in (raz8.max() / raz8.min()).values))
    ee8 = raz8["EPSG:8857"]
    a.cierto(abs(ee8.min() - e8["equal_earth"]["min"]) < 1e-6 and abs(ee8.max() - e8["equal_earth"]["max"]) < 1e-6
             and ee8.idxmin() == e8["equal_earth"]["dpto_min"] and ee8.idxmax() == e8["equal_earth"]["dpto_max"]
             and raz8["EPSG:3857"].idxmax() == e8["mercator"]["mas_inflado"]
             and raz8["EPSG:3857"].idxmin() == e8["mercator"]["menos_inflado"],
             "E8: los extremos de Equal Earth y de Web Mercator")
    a.cierto(e8["elegida"] == e8["proyeccion"][int(np.argmin(e8["mayor_entre_menor"]))] == "Equal Earth",
             "E8: la elegida es la que menos separa")
    # H4 y H5: lo que queda de Equal Earth es de los bordes; Colombia, cerca del ecuador.
    sep_ee = e8["mayor_entre_menor"][e8["proyeccion"].index("Equal Earth")]
    a.cierto(0 <= e8["equal_earth"]["exceso_densificado"] < (sep_ee - 1) / 100
             and f"baja a {1 + e8['equal_earth']['exceso_densificado']:.5f}." in S["e8"]["lectura"],
             "E8: densificada, Equal Earth casi no separa", f"{e8['equal_earth']['exceso_densificado']:.2e}")
    # Reverificación (O8): el exceso densificado, rehecho. Cada lado se parte en geodésicas de
    # 2 km como mucho (`Geod.npts`, el equivalente de st_segmentize sobre lon/lat sin s2).
    import math as _m8
    from shapely.geometry import Polygon as _P8, MultiPolygon as _MP8
    from shapely.ops import transform as _tf8
    _tr8 = pyproj.Transformer.from_crs(4326, 8857, always_xy=True)

    def _anillo8(c):
        c = np.asarray(c); out = []
        for (x0, y0), (x1, y1) in zip(c[:-1], c[1:]):
            out.append((x0, y0))
            k8 = _m8.ceil(GEOD.inv(x0, y0, x1, y1)[2] / 2000)
            if k8 > 1:
                out += GEOD.npts(x0, y0, x1, y1, k8 - 1)
        return out + [tuple(c[-1])]

    def _dens8(g):
        ps = g.geoms if isinstance(g, _MP8) else [g]
        return _MP8([_P8(_anillo8(q.exterior.coords), [_anillo8(i.coords) for i in q.interiors]) for q in ps])

    dd8 = [_dens8(g) for g in ll1.geometry]
    rd8 = (pd.Series([_tf8(_tr8.transform, g).area for g in dd8]).groupby(np.asarray(dp1)).sum()
           / pd.Series([area_geod(g) for g in dd8]).groupby(np.asarray(dp1)).sum())
    exc8 = float(rd8.max() / rd8.min() - 1)
    a.cierto(abs(exc8 - e8["equal_earth"]["exceso_densificado"]) < 0.01 * e8["equal_earth"]["exceso_densificado"],
             "E8: el exceso densificado de Equal Earth, rehecho", f"{exc8:.4e}")
    a.igual(float(np.abs(ll1.total_bounds[[1, 3]]).max()), e8["lat_max_abs"],
            "E8: la latitud más lejana del ecuador (°)", tol=1e-6)
    # E9: los escritores no se rehacen aquí (son de R); se contrastan con el archivo leído.
    e9 = S["e9"]["solucion"]
    _cabe_latin1 = lambda t: all(ord(ch) < 256 for ch in t)
    cols9 = [c for c in sed7.columns if c != sed7.geometry.name]
    rotos9 = [s for s in sed7["nombre"] if isinstance(s, str) and not _cabe_latin1(s)]
    F9 = e9["formatos"]
    a.cierto(len(cols9) == e9["n_columnas"] and sum(len(c) > 10 for c in cols9) == F9["gdal"]["cambiados"]
             and F9["shp"]["cambiados"] > F9["gdal"]["cambiados"] and e9["cortos_cambiados_sf"] > 0,
             "E9: GDAL corta los nombres de más de 10; sf abrevia más", f"{F9['shp']['cambiados']} · {F9['gdal']['cambiados']}")
    a.cierto(sorted(rotos9) == sorted(e9["rotos_sedes"]) and F9["shp"]["valores_rotos"] == len(rotos9) > 0
             and F9["gdal"]["valores_rotos"] == F9["gpkg"]["valores_rotos"] == F9["geojson"]["valores_rotos"] == 0,
             "E9: los nombres rotos son los que no caben en Latin-1", str(len(rotos9)))
    a.cierto(all(F9[f]["na_estrato"] == int(sed7["estrato"].isna().sum()) == e9["na_estrato"] for f in F9),
             "E9: los NA de estrato sobreviven en todos", str(e9["na_estrato"]))
    a.cierto(e9["bytes"]["shp"] > max(e9["bytes"]["gpkg"], e9["bytes"]["geojson"]) and e9["shp_el_mas_pesado"] is True
             and e9["bytes_dbf"] < e9["bytes"]["shp"],
             "E9: el shapefile es el más pesado de los tres", str(e9["bytes"]))
    # E10: la DE-9IM de las localidades, con shapely.
    e10 = S["e10"]["solucion"]
    import itertools as _it, collections as _co
    g10 = list(gpd_ext("localidades").geometry)
    nl10 = list(gpd_ext("localidades")["localidad"])
    p10 = list(_it.combinations(range(len(g10)), 2))
    mt10 = _co.Counter(g10[i].relate(g10[j]) for i, j in p10)
    a.cierto(dict(mt10) == e10["matrices"] and len(p10) == e10["n_pares"]
             and list(e10["matrices"]) == [m for m, _ in sorted(mt10.items(), key=lambda t: (-t[1], t[0]))],
             "E10: las matrices DE-9IM de los pares, y su orden", str(dict(mt10)))
    rod10 = [(nl10[i], nl10[j]) for i, j in p10 if g10[i].relate(g10[j]) == "FF2F1F212"]
    a.cierto(len(rod10) == 1 and f"es la de {rod10[0][0]} y {rod10[0][1]}" in S["e10"]["lectura"],
             "E10: la pareja rodeada que nombra la lectura", str(rod10))
    cnt = lambda f: sum(bool(f(g10[i], g10[j])) for i, j in p10)
    a.cierto([cnt(lambda u, v: u.relate_pattern(v, "F***1****")), cnt(lambda u, v: u.touches(v)),
              cnt(lambda u, v: u.intersects(v))] == [e10["tocan_linea"], e10["touches"], e10["intersects"]],
             "E10: F***1****, touches e intersects", f"{e10['tocan_linea']} · {e10['touches']} · {e10['intersects']}")
    sol10 = [(i, j) for i, j in p10 if g10[i].overlaps(g10[j])]
    a.cierto([[nl10[i], nl10[j]] for i, j in sol10] == e10["solapan"]["pares"]
             and np.allclose([1e6 * g10[i].intersection(g10[j]).area for i, j in sol10], e10["solapan"]["area_mm2"],
                             rtol=1e-4, atol=0),
             "E10: los pares que se solapan y lo que comparten (mm²)", str(e10["solapan"]["area_mm2"]))
    a.cierto(e10["touches"] + e10["solapan"]["n"] == e10["intersects"] and len(e10["huecos_mm2"]) > 0,
             "E10: intersects = touches + los solapados")
    # E11: el filtro de cajas, con el STRtree de shapely.
    e11 = S["e11"]["solucion"]
    for u in e11["uniones"]:
        pq, qq = gpd_ext(u["puntos"]).geometry.values, gpd_ext(u["poligonos"]).geometry.values
        arbol = shapely.STRtree(qq)
        cand = arbol.query(pq).shape[1]
        exac = arbol.query(pq, predicate="intersects").shape[1]
        a.cierto([len(pq) * len(qq), cand, exac] == [u["posibles"], u["candidatos"], u["pertenencias"]]
                 and abs(len(pq) * len(qq) / cand - u["reduccion"]) < 1e-8,
                 f"E11: {u['puntos']} × {u['poligonos']}", f"{cand} candidatos")
    a.cierto(all(np.diff([u["reduccion"] for u in sorted(e11["uniones"], key=lambda u: u["m"])]) > 0),
             "E11: la reducción crece con el número de polígonos")

    return a.cierre()


if __name__ == "__main__":
    sys.exit(main())
