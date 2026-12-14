#!/usr/bin/env python3
"""
prueba_auditor_cap2.py — le rompe el precálculo al auditor y exige que lo cace

Material de Estadística Espacial 2026-II (20929). T2.1d.

POR QUÉ EXISTE. `audita_cap2.py` informó **426 comprobaciones, 0 fallos**
la primera vez que corrió limpio. Ese número no significa nada por sí solo:
un auditor cuyo silencio no se ha interrogado no es un auditor verificado.

La maquinaria vive en `prueba_auditor_base.py` desde T2.1d. Aquí solo se
declara QUÉ romper, que es lo único propio del capítulo.

LAS FAMILIAS DE DEFECTO. Cada una imita un fallo que ya ocurrió de verdad
en este proyecto o que este capítulo puede sufrir:

   1. cifra publicada que deja de cuadrar con la fuente primaria
   2. cifra derivada que deja de cuadrar con las que la generan
   3. relación cualitativa que se rompe (monotonías, órdenes, signos)
   4. BANDERA que deja de coincidir con el hecho que afirma   ← T1.1, regla 4
   5. propiedad TEÓRICA exacta que se viola (k², sec phi, a·b = s)
   6. discrepancia declarada que pierde su explicación         ← A.2
   7. indicatriz de Tissot alterada                            ← T2.1a
   8. cortes, caja o presupuesto del .geomapa                  ← T0.3
   9. tilde convertida en bytes crudos <c3><b3>                ← T0.5
  10. flotante con más decimales de los declarados             ← T0.5
  11. solución de un ejercicio guiado alterada
  12. coherencia entre módulos rota
  13. ancla externa (la fuente descartada del MEN) desactivada
  14. lo que se ve en un mapa: la rejilla en grados, un extremo con otro
      nombre o en otra zona, una tasa o un conteo que no es el del mapa
      (2026-11-02, «Describir el mapa»)
  15. los comportamientos de sf, s2, GEOS, GDAL y PROJ y las frases que la
      ronda 1 de la mejora del capítulo corrigió (2026-12-03)
  16. lo que destapó la verificación de esa ronda: el aviso de la caja, las
      dos de tres parámetros, la página de códigos, la capa vacía y el
      archivo mezclado, el lazo sin s2, el buffer de s2 que no es un círculo
  17. las gráficas y los mapas de la ronda 2 (2026-12-07): las curvas densas,
      las nubes de municipios, el mecanismo Φ(−d/σ), el encuadre sin
      Sumapaz y su malla, las clases enteras del geohash, la sexta relación
      DE-9IM, las barras del buffer y la vista plana del mundo
  18. la segunda pasada de la ronda 2
  19. la ronda 3 (2026-12-08): los paneles de la transversa de Mercator y de
      la matriz DE-9IM, el ejemplo Φ(−d/σ), el arco de paralelo, el CRS de los
      dos archivos del país y el extracto de entrega/datos

Uso:  python3 precalculo/prueba_auditor_cap2.py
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
AUDITOR = PRECALCULO / "audita_cap2.py"

ARCHIVOS = {
    "datos": ("CAP2_DATOS", "cap2_datos.json"),
    "mapas": ("CAP2_MAPAS", "cap2_mapas.json"),
    "soluciones": ("CAP2_SOLUCIONES", "cap2_soluciones.json"),
    # R2 (2026-12-07): los vectores que solo se dibujan
    "graficos": ("CAP2_GRAFICOS", "cap2_graficos.json"),
}

PY = json.loads((PRECALCULO / "versiones_py.json").read_text(
    encoding="utf-8"))["ejecutable"]


def defectos():
    """(nombre, archivo, tipo, acción). tipo ∈ {'obj', 'txt'}."""
    D = []

    def add(nombre, archivo, f):
        D.append((nombre, archivo, "obj", f))

    def addt(nombre, archivo, busca, pone):
        D.append((nombre, archivo, "txt", (busca, pone)))

    # --- 1. Cifra publicada contra la fuente primaria -------------------
    add("el semieje mayor del WGS84 deja de ser 6 378 137", "datos",
        lambda o: o["elipsoide"].__setitem__("a", 6378130.0))
    add("el aplanamiento inverso cambia de decimal", "datos",
        lambda o: o["elipsoide"].__setitem__("aplanamiento_inv", 298.2572241))
    add("un grado de longitud en el ecuador se acorta", "datos",
        lambda o: o["grados"]["lon_m_elipsoide"].__setitem__(0, 111219.4907))
    add("un grado de latitud en el ecuador se alarga", "datos",
        lambda o: o["grados"]["lat_m_elipsoide"].__setitem__(0, 110674.3886))
    add("la distancia Bogotá-Oslo elipsoidal cambia", "datos",
        lambda o: o["elipsoide"]["esfera_vs_elipsoide"].__setitem__(
            "d_elipsoide_m", 9276484.07))
    add("el radio de la esfera de s2 que nombra el módulo 1 cambia (R4)", "datos",
        lambda o: o["elipsoide"]["esfera_vs_elipsoide"].__setitem__("radio_s2_km", 6378.137))
    add("el desplazamiento de datum de Bogotá cambia", "datos",
        lambda o: o["elipsoide"]["datum"]["desplazamiento_m"].__setitem__(0, 391.86))
    add("el área de Colombia sobre el elipsoide cambia", "datos",
        lambda o: o["medir"]["colombia"].__setitem__("area_elipsoide_km2", 1148265.64))
    add("los municipios dejan de ser 1 122", "datos",
        lambda o: o["epsg"].__setitem__("n_municipios", 1121))
    add("las estaciones dejan de ser 361", "datos",
        lambda o: o["csv_sf"].__setitem__("n", 359))
    add("las sedes de Bogotá dejan de ser 2 209", "datos",
        lambda o: o["posicional"].__setitem__("n_sedes", 2207))
    add("la razón mediana de 3857 sobre los municipios cambia", "datos",
        lambda o: o["epsg"]["filas"][2].__setitem__("razon_med", 1.026079))
    add("el peso del GeoJSON nacional en disco cambia", "datos",
        lambda o: o["formatos"]["pais"].__setitem__("geojson_mb", 190.42731))

    # --- 2. Cifra derivada que deja de cuadrar con su origen ------------
    add("el % del exceso de la esfera no sale de sus dos áreas", "datos",
        lambda o: o["medir"]["colombia"].__setitem__("dif_esfera_pct", 0.61237))
    add("el estiramiento de 9377 no sale de su máximo y su mínimo", "datos",
        lambda o: o["epsg"]["filas"][1].__setitem__("estiramiento", 1.04117))
    add("las sedes por posición no salen del conteo", "datos",
        lambda o: o["posicional"].__setitem__("sedes_por_posicion_2dec", 4.7139))
    add("la reducción del índice no sale de sus dos conteos", "datos",
        lambda o: o["ingenieria"]["join"].__setitem__("reduccion", 19.4137))
    add("la media del desplazamiento de datum no es la de sus cinco", "datos",
        lambda o: o["elipsoide"]["datum"].__setitem__("desp_medio_m", 612.4173))
    add("la razón geojson/gpkg no sale de los dos pesos", "datos",
        lambda o: o["formatos"]["pais"].__setitem__("razon", 3.9174))
    add("la tasa máxima del sesgo no es el máximo de su cuadro", "datos",
        lambda o: o["posicional"]["sesgo"].__setitem__("tasa_max_pct", 19.41732))
    add("la correlación del sesgo no es la de sus dos vectores", "datos",
        lambda o: o["posicional"]["sesgo"].__setitem__("corr_pearson", 0.91473))

    # --- 3. Relación cualitativa rota ----------------------------------
    add("el grado de longitud deja de decrecer con la latitud", "datos",
        lambda o: o["grados"]["lon_m_elipsoide"].__setitem__(5, 141319.0))
    add("el grado de latitud deja de crecer (el elipsoide del revés)", "datos",
        lambda o: o["grados"]["lat_m_elipsoide"].__setitem__(9, 100574.0))
    add("más ruido deja de dar más reasignaciones", "datos",
        lambda o: o["posicional"]["ruidos"][2].__setitem__("pct_cambian", 0.4137))
    add("el cuadro del sesgo se desordena", "datos",
        lambda o: o["posicional"]["sesgo"]["tasa_pct"].reverse())
    add("la celda del geohash deja de encoger al alargarlo", "datos",
        lambda o: o["ingenieria"]["geohash"]["niveles"][2].__setitem__(
            "celda_ancho_km", 91.4173))
    add("las discrepancias del geohash dejan de crecer con la finura", "datos",
        lambda o: o["ingenieria"]["geohash"]["frontera"][0].__setitem__(
            "pct_distinto", 94.1732))
    add("el archipiélago deja de ser el peor caso de 3116", "datos",
        lambda o: o["epsg"]["archipielago"].__setitem__("max_3116_pct", 0.0041))
    # Los cuatro de las bandas (la «banda del cruce») se adaptan a las cuentas por
    # lado que la sustituyen (verificación de R2, V-01): el mismo defecto —quién gana
    # lejos del meridiano, dónde está la franja, la cifra que sale de otras— sobre
    # el campo que la prosa cita ahora.
    add("9377 deja de ganar un municipio del este lejos del meridiano", "datos",
        lambda o: o["epsg"]["lados"]["este"]["gana_9377"].__setitem__(5, 5))
    add("la franja occidental de 9377 se declara una banda tarde", "datos",
        lambda o: o["epsg"]["lados"]["franja_oeste"].__setitem__("banda", "2-3°"))
    add("9377 vuelve a ganar al oeste lejos del meridiano", "datos",
        lambda o: o["epsg"]["lados"]["oeste"]["gana_9377"].__setitem__(3, 1))
    add("la línea de escala 1 de 9377 se corre medio grado", "datos",
        lambda o: o["epsg"]["lados"]["escala1_9377"]["lon"].__setitem__(0, -74.8131313))
    add("los municipios lejanos del este no suman sus bandas", "datos",
        lambda o: o["epsg"]["lados"]["lejos"].__setitem__("este_n", 45))
    add("los del oeste a menos de un grado que gana 9377 cambian", "datos",
        lambda o: o["epsg"]["lados"]["cerca"].__setitem__("oeste_primera_gana_9377", 0))
    add("la distancia de la línea de escala 1 a su meridiano cambia", "datos",
        lambda o: o["epsg"]["lados"]["escala1_9377"]["dist_9377_grados"].__setitem__(1, 1.9131313))
    add("el meridiano de 3116 de las cuentas por lado se corre", "datos",
        lambda o: o["epsg"]["lados"].__setitem__("meridiano_3116", -74.5))
    add("los municipios cuya área encoge 9377 cambian", "datos",
        lambda o: o["epsg"]["lados"].__setitem__("n_9377_encoge", o["epsg"]["lados"]["n_9377_encoge"] + 7))
    add("un municipio más en la lista de los que 9377 encoge", "graficos",
        lambda o: o["error_municipios"]["encoge_9377"].append(
            next(i for i in range(len(o["error_municipios"]["lon"]))
                 if i not in set(o["error_municipios"]["encoge_9377"]))))

    # --- 4. Una BANDERA que deja de coincidir con su hecho --------------
    add("Web Mercator se declara conforme", "datos",
        lambda o: o["proyecciones"]["tabla"]["conforme"].__setitem__(1, True))
    add("Robinson se declara equivalente", "datos",
        lambda o: o["proyecciones"]["tabla"]["equivalente"].__setitem__(4, True))
    add("Mercator deja de declararse conforme", "datos",
        lambda o: o["proyecciones"]["tabla"]["conforme"].__setitem__(0, False))
    add("«gana 9377 el peor caso continental» se invierte", "datos",
        lambda o: o["epsg"].__setitem__("gana_9377_peor_caso_continental", False))
    add("«gana 3116 la mediana continental» se invierte", "datos",
        lambda o: o["epsg"].__setitem__("gana_3116_mediana_continental", False))
    add("«gana 3116 el país entero» se invierte", "datos",
        lambda o: o["epsg"].__setitem__("gana_3116_pais_entero", False))
    add("el capítulo declara que sí hay una conforme y equivalente", "datos",
        lambda o: o["proyecciones"].__setitem__("ninguna_conforme_y_equivalente", False))
    add("el round-trip del geohash se declara completo sin serlo", "datos",
        lambda o: o["ingenieria"]["geohash"]["round_trip"].__setitem__("n_dentro", 11000))
    add("el sesgo por estrato se declara monótono", "datos",
        lambda o: o["posicional"]["por_estrato"].__setitem__("monotono_en_estrato", True))
    add("st_as_sf pasa a declarar que sí hubo aviso", "datos",
        lambda o: o["csv_sf"].__setitem__("hubo_aviso", True))
    add("el shapefile se declara truncador simple", "datos",
        lambda o: o["formatos"]["shapefile"].__setitem__("truncado_simple", True))
    add("E1 declara el archipiélago dentro del área de uso de su zona", "soluciones",
        lambda o: o["e1"]["solucion"]["isla"].__setitem__("en_area_de_uso", True))
    add("E4 declara que el vecino sí cambia", "soluciones",
        lambda o: o["e4"]["solucion"].__setitem__("vecino_intacto", False))
    add("E2 declara que el buffer en grados cuenta de más", "soluciones",
        lambda o: o["e2"]["solucion"].__setitem__("cuenta_de_menos", False))
    add("E3 declara que las cajas de lon y lat SÍ se solapan", "soluciones",
        lambda o: o["e3"]["solucion"].__setitem__("solapan_las_cajas", True))

    # --- 5. Propiedad TEÓRICA exacta violada ---------------------------
    add("la razón mínima de 9377 deja de ser k²", "datos",
        lambda o: o["epsg"]["filas"][1].__setitem__("razon_min", 0.99741))
    add("la razón mínima de 3116 deja de ser 1", "datos",
        lambda o: o["epsg"]["filas"][0].__setitem__("razon_min", 0.99841))
    add("Mercator deja de cumplir s = k²", "datos",
        lambda o: o["proyecciones"]["mercator"]["area"].__setitem__(2, 2.41732))
    add("la secante declarada de 45° no es sec(45°)", "datos",
        lambda o: o["proyecciones"]["mercator"]["sec_phi"].__setitem__(2, 1.31421))
    add("una indicatriz deja de cumplir a·b = s", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][0]["indicatrices"]["s"].__setitem__(
            3, 9.4173))
    add("un semieje menor supera al mayor", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][2]["indicatrices"]["b"].__setitem__(
            5, 41.732))
    add("una deformación angular sale negativa", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][3]["indicatrices"]["omega"].__setitem__(
            7, -0.4173))
    add("una escala de área sale nula", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][4]["indicatrices"]["s"].__setitem__(
            2, 0.0))

    # --- 6. Discrepancia declarada que pierde su explicación -----------
    add("la discrepancia de s2 se queda sin motivo", "datos",
        lambda o: o["discrepancias"][0].__setitem__("motivo", ""))
    add("la discrepancia de Mollweide se queda sin remedio", "datos",
        lambda o: o["discrepancias"][1].__setitem__("como_recuperar", ""))
    add("desaparecen todas las discrepancias declaradas", "datos",
        lambda o: o.__setitem__("discrepancias", []))

    # --- 7 y 8. Los mapas ----------------------------------------------
    add("la caja de un mapa queda del revés", "mapas",
        lambda o: o["degradado"]["caja"].__setitem__(2, -99.0))
    add("la cuantización de un mapa deja de ser 4096", "mapas",
        lambda o: o["sesgo_localidades"].__setitem__("q", 2048))
    add("un mapa cambia de modo a uno inexistente", "mapas",
        lambda o: o["geohash"].__setitem__("modo", "coropleto"))
    add("el mapa del mundo pierde una vista", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"].pop())
    add("una vista pierde sus indicatrices", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][1].__setitem__("indicatrices", None))
    add("una capa de indicatrices pierde puntos", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][0]["indicatrices"]["x"].pop())
    add("el radio base de las indicatrices se anula", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][5]["indicatrices"].__setitem__("rq", 0.0))

    # --- 9 y 10. Formato -----------------------------------------------
    addt("una tilde se convierte en bytes crudos", "datos", "Bogotá", "Bogot<c3><a1>")
    addt("una tilde se convierte en mojibake latin-1", "soluciones", "área", "Ã¡rea")
    # Sobre un campo PEQUEÑO: en `area_elipsoide_km2`, que ronda el
    # millón, un double no puede llevar once decimales y la inyección no
    # cambiaba nada. El auditor ahora declara ese techo con salta().
    add("un flotante se pasa de decimales declarados", "datos",
        lambda o: o["grados"].__setitem__("bogota_vs_oslo", 1.98812345678901234))
    add("se cuela un NaN en las cifras", "datos",
        lambda o: o["grados"].__setitem__("bogota_vs_oslo", float("nan")))

    # --- 11, 12 y 13. Ejercicios, coherencia y ancla externa -----------
    add("E1: 9377 gana a 3116 en un departamento más", "soluciones",
        lambda o: o["e1"]["solucion"].__setitem__("gana_9377", 17))
    add("E2 pierde la monotonía del radio", "soluciones",
        lambda o: o["e2"]["solucion"]["radios"][0].__setitem__("n_cambian", 941))
    add("E3: la caja desplazada pasa a cazar una fila", "soluciones",
        lambda o: o["e3"]["solucion"]["desplazado"].__setitem__("caja", [1, 0, 42]))
    add("las discrepancias de E4 dejan de crecer con el umbral", "soluciones",
        lambda o: o["e4"]["solucion"]["umbrales"][0].__setitem__("discrepan", 9417))
    add("E5 deja de estar en el cruce del 1 %", "soluciones",
        lambda o: o["e5"]["solucion"].__setitem__("tasa_en_sigma_max_pct", 4.1732))
    add("la pendiente de E5 deja de salir del barrido", "soluciones",
        lambda o: o["e5"]["solucion"].__setitem__("pendiente_pp_por_m", 0.0417))
    add("el error del sigma de E5 deja de ser error entre pendiente", "soluciones",
        lambda o: o["e5"]["solucion"].__setitem__("ee_sigma_m", 4.1732))
    add("la bisección de E5 afina menos que el ruido", "soluciones",
        lambda o: o["e5"]["solucion"].__setitem__("ancho_biseccion_m", 3.1732))
    add("el sigma prudente de E5 pierde su margen", "soluciones",
        lambda o: o["e5"]["solucion"].__setitem__("sigma_prudente_m", 41))
    add("E5 pierde la monotonía de la tasa con sigma", "soluciones",
        lambda o: o["e5"]["solucion"]["tasa_pct"].__setitem__(1, 41.732))
    add("los ejercicios vuelven a ser cinco", "soluciones",
        lambda o: o["meta"].__setitem__("n_ejercicios", 5))
    add("las soluciones cambian de semilla", "soluciones",
        lambda o: o["meta"].__setitem__("semilla", 2027))
    add("el capítulo declarado deja de ser el 2", "datos",
        lambda o: o["meta"].__setitem__("capitulo", 3))
    add("el generador dice haber verificado dos anclas", "datos",
        lambda o: o["meta"].__setitem__("anclas_verificadas", 2))
    add("nuestra degradación deja de reproducir la del MEN", "datos",
        lambda o: o["posicional"]["men_descartada"].__setitem__("n_posiciones", 1900))
    add("el sesgo pasa a medirse con una sola realización", "datos",
        lambda o: o["posicional"]["sesgo"].__setitem__("n_replicas", 1))
    add("el error de Monte Carlo se hincha por encima de la tasa", "datos",
        lambda o: o["posicional"]["sesgo"].__setitem__("emc_global_pct", 2.4173))
    # La curva de `degradar` (2026-10-27): la de antes, una realización por σ, tiene que caer; y
    # un punto corrido 0,4 puntos sin romper la forma solo lo ve el Monte Carlo propio del auditor.
    add("la curva de degradar vuelve a ser la realización única", "datos",
        lambda o: o["posicional"]["curva"].__setitem__(
            "pct_medio", [r["pct_cambian"] for r in o["posicional"]["ruidos"]]))
    add("el punto de 150 m deja de ser la tasa global de la lectura", "datos",
        lambda o: o["posicional"]["curva"]["pct_medio"].__setitem__(1, 3.1417))
    add("la curva de degradar deja de subir", "datos",
        lambda o: o["posicional"]["curva"]["pct_medio"].__setitem__(2, 0.5417))
    add("la curva se promedia sobre otras réplicas que el sesgo", "datos",
        lambda o: o["posicional"]["curva"].__setitem__("n_replicas", 400))
    add("el punto de 500 m se corre 0,4 puntos sin romper la forma", "datos",
        lambda o: o["posicional"]["curva"]["pct_medio"].__setitem__(2, 12.6917))
    add("una estación invertida pasa a caer en Colombia", "datos",
        lambda o: o["csv_sf"].__setitem__("n_en_colombia", 4))
    add("el shapefile pasa a tener .cpg", "datos",
        lambda o: o["formatos"]["shapefile"].__setitem__("tiene_cpg", True))
    add("el shapefile pasa a ser un solo archivo", "datos",
        lambda o: o["formatos"]["shapefile"].__setitem__("n_archivos", 1))
    add("el GeoPackage pasa a perder los nombres", "datos",
        lambda o: o["formatos"]["gpkg"].__setitem__("nombres_intactos", False))
    add("el lazo pasa a tener área antes de repararse", "datos",
        lambda o: o["topologia"]["lazo"].__setitem__("area_antes", 2.0))
    add("una matriz DE-9IM deja de ser la de la OGC", "datos",
        lambda o: o["topologia"]["de9im"]["matriz"].__setitem__(2, "212101211"))
    add("dos relaciones DE-9IM pasan a tener la misma matriz", "datos",
        lambda o: o["topologia"]["de9im"]["matriz"].__setitem__(
            0, o["topologia"]["de9im"]["matriz"][1]))
    add("st_set_crs pasa a mover coordenadas", "datos",
        lambda o: o["etiquetar"].__setitem__("set_crs_max_delta", 0.4173))
    add("reetiquetar 4686 como 4326 pasa a mover medio kilómetro", "datos",
        lambda o: o["etiquetar"]["silencioso"].__setitem__("desplazamiento_m", 491.73))
    add("un vector de indicatrices cambia de longitud", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][2]["indicatrices"]["omega"].pop())
    add("el geohash de San Francisco deja de cuadrar", "datos",
        lambda o: o["ingenieria"]["geohash"]["vectores_canonicos"][1].__setitem__(
            "obtenido", "9q8yyk9y"))
    add("las celdas de un nivel de geohash cambian de conteo", "datos",
        lambda o: o["ingenieria"]["geohash"]["niveles"][3].__setitem__("n_celdas", 1417))
    add("los aciertos exactos superan a los candidatos del índice", "datos",
        lambda o: o["ingenieria"]["join"].__setitem__("aciertos_exactos", 41732))

    # --- 14. Lo que se ve en cada mapa (2026-11-02) ----------------------
    # La descripción larga de cada mapa dice DÓNDE pasa algo; un dato en otro
    # sitio no cambia ninguna cifra de la prosa y pone la frase en falso.
    add("la rejilla del mundo, con la latitud del revés", "datos",
        lambda o: o["visto"]["proyecciones_mundo"]["lat"].reverse())
    add("una distancia al centro de la azimutal, corrida", "datos",
        lambda o: o["visto"]["proyecciones_mundo"]["dist_centro_km"].__setitem__(4, 1546.1096))
    add("la ω mínima de Mollweide pasa a ser la del ecuador", "datos",
        lambda o: o["visto"]["proyecciones_mundo"]["omega_min_grados"].__setitem__(2, 12.4172))
    add("la rejilla de Colombia, con la latitud del revés", "datos",
        lambda o: o["visto"]["proyecciones_colombia"]["lat"].reverse())
    add("la ω de 3857 sobre Colombia, en otra unidad", "datos",
        lambda o: o["visto"]["proyecciones_colombia"]["omega_max_grados"].__setitem__(0, 0.0067087))
    add("el meridiano de 3116 pasa a ser el de Bogotá redondeado", "datos",
        lambda o: o["visto"]["proyecciones_colombia"].__setitem__("meridiano_3116", -74.0))
    add("el departamento con más error cambia de nombre", "datos",
        lambda o: o["visto"]["error_3116"]["mayores"][0].__setitem__("departamento", "Guainía"))
    add("el departamento con menos error cambia de zona", "datos",
        lambda o: o["visto"]["error_3116"]["menores"][0].__setitem__("zona", "oriente"))
    add("el error de un extremo se corre", "datos",
        lambda o: o["visto"]["error_3116"]["mayores"][1].__setitem__("pct", 0.9175))
    add("el error deja de seguir la distancia al meridiano", "datos",
        lambda o: o["visto"]["error_3116"].__setitem__("cor_spearman_distancia_meridiano", 0.6172))
    add("el mapa del error pierde los nombres de los departamentos", "mapas",
        lambda o: o["error_3116"].pop("etiquetas"))
    add("dos departamentos del mapa cambian de nombre entre sí", "mapas",
        lambda o: o["error_3116"]["etiquetas"].__setitem__(
            slice(0, 2), o["error_3116"]["etiquetas"][1::-1]))
    add("la localidad más oscura del sesgo cambia de tasa", "datos",
        lambda o: o["visto"]["sesgo"]["pct"].__setitem__(0, 11.4172))
    add("una localidad del sesgo cambia de número de sedes", "datos",
        lambda o: o["visto"]["sesgo"]["n_sedes"].__setitem__(18, 41))
    add("el sesgo de una localidad se corre sin romper el orden", "datos",
        lambda o: o["visto"]["sesgo"]["pct"].__setitem__(9, 3.3172))
    add("dos localidades del sesgo cambian de sitio", "datos",
        lambda o: o["visto"]["sesgo"]["localidad"].__setitem__(
            slice(0, 2), o["visto"]["sesgo"]["localidad"][1::-1]))
    add("el paso de la cuadrícula del redondeo se corre", "datos",
        lambda o: o["visto"]["degradado"].__setitem__("paso_lat_m", 1111.9493))
    add("el cruce más lleno de la cuadrícula cambia de cuenta", "datos",
        lambda o: o["visto"]["degradado"].__setitem__("max_sedes_posicion", 31))
    add("la celda de geohash más llena cambia de localidad", "datos",
        lambda o: o["visto"]["geohash"]["mayores"][0].__setitem__("localidad", "Antonio Nariño"))
    add("las celdas claras del geohash pasan a ser las de 1 a 3 sedes", "datos",
        lambda o: (o["visto"]["geohash"].__setitem__("n_claras", 22),
                   o["visto"]["geohash"].__setitem__("claras_max", 3)))
    add("las estaciones invertidas vuelven a aterrizar en inglés", "datos",
        lambda o: o["csv_sf"]["destino"]["nombre"].__setitem__(1, "Antarctica"))

    # --- 15. Los comportamientos y las frases que la ronda 1 corrigió (2026-12-03) ---
    # Cada defecto devuelve al JSON lo que el capítulo decía antes de la ronda, o rompe lo que
    # dice ahora: el elipsoide compartido, la terna a mano, los 1 078 municipios, la esfera sin
    # dirección, GDAL quitando vocales, el aviso que no existe, el área cero, el buffer en grados.
    add("4326 pasa a declararse sobre el elipsoide GRS 1980", "datos",
        lambda o: o["registro"]["e4326"].__setitem__("elipsoide", "GRS 1980"))
    add("9377 pasa a tener el aplanamiento del WGS 84", "datos",
        lambda o: o["registro"]["e9377"].__setitem__("aplanamiento_inv", 298.257223563))
    add("WGS 84 y GRS 1980 pasan a diferir 0.1 m en el semieje menor", "datos",
        lambda o: o["registro"].__setitem__("dif_b_wgs84_grs80_mm", 104.82))
    add("la tabla del datum se atribuye a la de tres parámetros", "datos",
        lambda o: o["elipsoide"]["datum"]["operacion"].__setitem__(0, "Bogota 1975 to WGS 84 (1)"))
    add("la terna de tres parámetros cambia de signo en z", "datos",
        lambda o: o["elipsoide"]["datum"]["tres_parametros"]["terna"].__setitem__("dz_m", 318))
    add("PROJ pasa a conocer una sola transformación del datum", "datos",
        lambda o: o["elipsoide"]["datum"].__setitem__("n_transformaciones", 1))
    add("lo que daría la de tres parámetros en Medellín se corre", "datos",
        lambda o: o["elipsoide"]["datum"]["tres_parametros"]["desplazamiento_m"].__setitem__(1, 483.3096))
    add("los municipios que caben vuelven a ser 1 078", "datos",
        lambda o: o["medir"]["municipios"].__setitem__("equivalente_a_municipios", 1078))
    add("los municipios menores que la diferencia pasan a ser 99", "datos",
        lambda o: o["medir"]["municipios"].__setitem__("n_menores_que_la_diferencia", 99))
    add("la esfera pasa a acortar de norte a sur en Bogotá", "datos",
        lambda o: (o["medir"]["esfera_local"]["ns_pct"].__setitem__(1, -0.5546189054),
                   o["medir"]["esfera_local"]["bogota"].__setitem__("ns_pct", -0.5546189054)))
    add("el error de área de la esfera deja de ser el producto", "datos",
        lambda o: o["medir"]["esfera_local"]["area_pct"].__setitem__(4, 0.5552918773))
    add("el error de la esfera en las distancias pasa a ser diez veces menor", "datos",
        lambda o: (o["medir"]["distancias"]["esfera_exceso"].__setitem__("pct_med", 0.0377209217),
                   o["medir"]["distancias"].__setitem__("dif_pct_med", -0.0377209217)))
    add("3116 pasa a cubrir el archipiélago", "datos",
        lambda o: o["epsg"]["zona_3116"].__setitem__("archipielago_dentro", True))
    add("la franja de 3116 se ensancha hasta el Pacífico", "datos",
        lambda o: o["epsg"]["zona_3116"]["franja"]["lon"].__setitem__(0, -79.1))
    add("los municipios dentro de la franja de 3116 cambian de cuenta", "datos",
        lambda o: o["epsg"]["zona_3116"]["municipios"].__setitem__("n_dentro", 1120))
    add("dentro de su franja 3116 pasa a medir peor que 9377", "datos",
        lambda o: o["epsg"]["zona_3116"]["dentro"].__setitem__("med_3116_pct", 0.2187717148))
    add("el archipiélago vuelve a estar a 700 km", "datos",
        lambda o: (o["epsg"]["archipielago"]["dist_continente_km"].__setitem__(0, 700.0),
                   o["epsg"]["archipielago"].__setitem__("dist_continente_min_km", 674.7433214001)))
    add("una sola isla deja de bastar para invertir la respuesta", "datos",
        lambda o: o["epsg"]["archipielago"].__setitem__("cada_uno_invierte", False))
    add("en el área total del país 3116 pasa a ganar", "datos",
        lambda o: o["epsg"]["pais_total"].__setitem__("err_3116_pct", 0.0237137335))
    add("sf deja de avisar al reetiquetar", "datos",
        lambda o: o["etiquetar"]["avisos"].__setitem__("set_crs_avisa", False))
    add("medir lo reetiquetado con s2 deja de dar error", "datos",
        lambda o: o["etiquetar"]["avisos"].__setitem__("area_s2_error", None))
    add("la transformación de 4686 a 4326 deja de ser la nula", "datos",
        lambda o: o["etiquetar"]["silencioso"].__setitem__("operacion_nula", False))
    add("la exactitud de 4686 a 4326 pasa a ser de un centímetro", "datos",
        lambda o: o["etiquetar"]["silencioso"].__setitem__("exactitud_m", 0.01))
    add("GDAL pasa a quitar vocales como sf", "datos",
        lambda o: o["formatos"]["shapefile"].__setitem__(
            "nombres_gdal", list(o["formatos"]["shapefile"]["nombres_sf"])))
    add("sf pasa a cambiar solo los nombres largos", "datos",
        lambda o: o["formatos"]["shapefile"].__setitem__("n_cortos_cambiados_sf", 0))
    add("sf deja de avisar de que abrevia", "datos",
        lambda o: o["formatos"]["shapefile"].__setitem__("aviso_sf", None))
    add("el bloque de código vuelve a anunciar dprtmnt", "datos",
        lambda o: o["formatos"]["shapefile"]["bloque"].__setitem__("tercero", "dprtmnt"))
    add("el .cpg deja de aparecer al pedir la codificación", "datos",
        lambda o: o["formatos"]["shapefile"].__setitem__("tiene_cpg_con_encoding", False))
    add("el lógico pasa a sobrevivir al shapefile", "datos",
        lambda o: o["formatos"]["shapefile"].__setitem__("tipo_logico_despues", "logical"))
    add("EPSG:4326 pasa a declarar la longitud primero", "datos",
        lambda o: o["csv_sf"]["ejes"].__setitem__("e4326", ["east", "north"]))
    add("sf pasa a obedecer al registro", "datos",
        lambda o: o["csv_sf"]["ejes"].__setitem__("sf_obedece_al_registro", True))
    add("Bogotá en 9377 llega con los ejes cambiados", "datos",
        lambda o: o["csv_sf"]["ejes"]["bogota_9377"].reverse())
    add("as.numeric deja de avisar con la coma decimal", "datos",
        lambda o: o["csv_sf"]["coma_decimal"].__setitem__("as_numeric_avisa", False))
    add("tras quitar los NA pasan a quedar todas las filas", "datos",
        lambda o: o["csv_sf"]["coma_decimal"].__setitem__("n_filas_tras_na_omit", 5))
    add("el lazo asimétrico pasa a dar área cero", "datos",
        lambda o: o["topologia"]["lazo_asimetrico"].__setitem__("area", 0))
    add("el hueco fuera pasa a medir lo mismo reparado", "datos",
        lambda o: o["topologia"]["hueco_fuera"].__setitem__("area_reparada", 15))
    add("un vértice repetido pasa a invalidar el polígono", "datos",
        lambda o: o["topologia"]["vertice_repetido"].__setitem__("valido", False))
    add("el lazo en lon/lat con s2 deja de dar error", "datos",
        lambda o: o["topologia"]["lazo"].__setitem__("area_lonlat_s2_error", None))
    add("el radio real del buffer en 9377 vuelve a ser 1 000.00 m", "datos",
        lambda o: o["topologia"]["buffer"]["e9377"].__setitem__("radio_real_m", 1000.0))
    add("el área plana del buffer en 9377 pasa a ser pi", "datos",
        lambda o: o["topologia"]["buffer"].__setitem__("m9377_area_km2", 3.1415926536))
    add("el área real del buffer en 9377 vuelve a ser la plana", "datos",
        lambda o: o["topologia"]["buffer"]["e9377"].__setitem__("area_real_km2", 3.1401573566))
    add("el buffer en 3857 pasa a ser redondo", "datos",
        lambda o: o["topologia"]["buffer"]["e3857"].__setitem__(
            "radio_ns_m", o["topologia"]["buffer"]["e3857"]["radio_eo_m"]))
    add("el buffer en grados sobre 4326 vuelve a medir 8e-10 km²", "datos",
        lambda o: o["topologia"]["buffer"]["lonlat"]["sin_s2"].__setitem__("area_real_km2", 8e-10))
    add("el buffer con s2 pasa a tomar el 0.01 como grados", "datos",
        lambda o: o["topologia"]["buffer"]["lonlat"]["con_s2"].__setitem__("area_m2", 3852532.0618))
    add("el generador deja de ejecutar sus controles de comportamiento", "datos",
        lambda o: o["meta"].__setitem__("controles_de_comportamiento", 0))
    # R5 · T5.2 (2026-12-11): E1 por departamento y E3 con los rangos solapados, y los seis
    # ejercicios nuevos, rehechos por el auditor desde el extracto.
    add("E1: un departamento cambia de zona", "soluciones",
        lambda o: o["e1"]["solucion"]["zona"].__setitem__(1, 3117))
    add("E1: el peor error de su zona pasa a ser el de 9377", "soluciones",
        lambda o: o["e1"]["solucion"]["continente"].__setitem__("peor_zona_pct", 0.5765863243))
    add("E1: el archipiélago en su zona vuelve al 2 %", "soluciones",
        lambda o: o["e1"]["solucion"]["isla"].__setitem__("err_zona_pct", 2.0035827905))
    add("E1: el extracto pasa a cambiar las respuestas", "soluciones",
        lambda o: o["e1"]["solucion"]["extracto"].__setitem__("mismas_respuestas", False))
    add("E3: el desplazamiento pasa a 79°", "soluciones",
        lambda o: o["e3"]["solucion"].__setitem__("desplazamiento_grados", 79))
    add("E3: el departamento deja escapar una fila más", "soluciones",
        lambda o: o["e3"]["solucion"]["desplazado"].__setitem__("departamento", [35, 5, 8]))
    add("E3: otra fila invertida", "soluciones",
        lambda o: o["e3"]["solucion"]["filas_invertidas"].__setitem__(0, 13))
    add("E5: el redondeo a tres decimales cambia de tasa", "soluciones",
        lambda o: o["e5"]["solucion"]["redondeo"]["tasa_pct"].__setitem__(1, 0.5))
    add("E5: vuelve el campo muerto de los decimales", "soluciones",
        lambda o: o["e5"]["solucion"].__setitem__("decimales_equivalentes", 3))
    add("un ejercicio pierde su pista", "soluciones",
        lambda o: o["e8"].__setitem__("pista", ""))
    add("E6: 4218 mueve 500 m de media", "soluciones",
        lambda o: o["e6"]["solucion"]["d4218_m"].__setitem__("media", 500.0))
    add("E6: cambian de departamento cinco estaciones", "soluciones",
        lambda o: o["e6"]["solucion"]["cambian"].__setitem__("n", 5))
    add("E7: 9377 pasa a cambiar un vecino", "soluciones",
        lambda o: o["e7"]["solucion"]["cambian"].__setitem__("epsg9377", 1))
    add("E7: la esfera pasa a la anisotropía del coseno", "soluciones",
        lambda o: o["e7"]["solucion"]["anisotropia"].__setitem__("esfera", 0.99665))
    add("E8: la mediana de Equal Earth se corre", "soluciones",
        lambda o: o["e8"]["solucion"]["razon_mediana"].__setitem__(2, 0.99972))
    add("E8: se elige Robinson", "soluciones",
        lambda o: o["e8"]["solucion"].__setitem__("elegida", "Robinson"))
    add("E9: GDAL pasa a romper dos nombres", "soluciones",
        lambda o: o["e9"]["solucion"]["formatos"]["gdal"].__setitem__("valores_rotos", 2))
    add("E9: el GeoPackage pasa a ser el más pesado", "soluciones",
        lambda o: o["e9"]["solucion"]["bytes"].__setitem__("gpkg", 3000000))
    add("E10: un par disjunto menos", "soluciones",
        lambda o: o["e10"]["solucion"]["matrices"].__setitem__("FF2FF1212", 146))
    add("E10: touches cuenta los que comparten línea", "soluciones",
        lambda o: o["e10"]["solucion"].__setitem__("touches", 39))
    add("E11: un candidato más en sedes × localidades", "soluciones",
        lambda o: o["e11"]["solucion"]["uniones"][0].__setitem__("candidatos", 3979))
    add("E2: el radio norte-sur vuelve a los 499.16 m de la constante", "soluciones",
        lambda o: o["e2"]["solucion"]["alcance_m"].__setitem__("ns_bogota", 499.156))
    add("E2: el grado de latitud pasa a ser el más largo en Bogotá", "soluciones",
        lambda o: o["e2"]["solucion"]["km_por_grado"].__setitem__("latitud_bogota", 111.132))
    add("E2: aparecen sedes con vecinos de más", "soluciones",
        lambda o: o["e2"]["solucion"]["radios"][1]["sentido"].__setitem__(1, 3))
    add("E2: sin apagar s2 pasa a fallar lo mismo que apagándolo", "soluciones",
        lambda o: o["e2"]["solucion"]["radios"][2]["con_s2"].__setitem__(0, 399))
    add("E4: la anisotropía vuelve a ser el coseno de la esfera", "soluciones",
        lambda o: o["e4"]["solucion"].__setitem__("anisotropia", 0.9954761))
    add("E4: aparecen pares de más con el umbral en grados", "soluciones",
        lambda o: o["e4"]["solucion"]["umbrales"][3].__setitem__("sentido", [95, 12]))
    add("E4: algún par pasa de 111.32 km por grado", "soluciones",
        lambda o: o["e4"]["solucion"]["km_por_grado"]["rango"].__setitem__(1, 111.4088785528))
    add("E4: con la razón mediana dejan de bajar las discrepancias", "soluciones",
        lambda o: o["e4"]["solucion"]["umbrales"][3]["variantes"].__setitem__(0, 107))

    # --- 16. Lo que la verificación de la ronda 1 destapó (segunda pasada, 2026-12-03) ---
    add("vuelve a haber una sola transformación de tres parámetros", "datos",
        lambda o: o["elipsoide"]["datum"]["de_tres_parametros"].__setitem__("n", 1))
    add("la otra de tres parámetros pasa a declarar 10 m", "datos",
        lambda o: o["elipsoide"]["datum"]["de_tres_parametros"].__setitem__("otra_exactitud_m", 10))
    add("medir lo reetiquetado deja de avisar de la caja", "datos",
        lambda o: o["etiquetar"]["avisos"].__setitem__("area_avisa_sin_s2", False))
    add("el aviso de la caja se pierde por el camino", "datos",
        lambda o: o["etiquetar"]["avisos"].__setitem__("area_aviso_caja", None))
    add("los dos .dbf dejan de llevar la misma página de códigos", "datos",
        lambda o: o["formatos"]["shapefile"]["codificacion"]["ldid"].__setitem__(1, 0))
    add("ignorar la página de códigos deja de romper las tildes", "datos",
        lambda o: o["formatos"]["shapefile"]["codificacion"].__setitem__("n_rotos_sin_ldid", 0))
    add("con cero filas st_as_sf deja de avisar", "datos",
        lambda o: o["csv_sf"]["coma_decimal"]["vacio"].__setitem__("st_as_sf_avisa", False))
    add("pintar la capa vacía deja de dar error", "datos",
        lambda o: o["csv_sf"]["coma_decimal"]["vacio"].__setitem__("plot_error", None))
    add("el archivo mezclado pasa a avisar", "datos",
        lambda o: o["csv_sf"]["coma_decimal"]["mezcla"].__setitem__("st_as_sf_avisa", True))
    add("del archivo mezclado pasan a quedar todas las filas", "datos",
        lambda o: o["csv_sf"]["coma_decimal"]["mezcla"]["recuento"].__setitem__(2, 5))
    add("el aviso de as.numeric en inglés se pierde", "datos",
        lambda o: o["csv_sf"]["coma_decimal"].__setitem__("as_numeric_aviso_en", None))
    add("el lazo en lon/lat sin s2 pasa a avisar", "datos",
        lambda o: o["topologia"]["lazo"]["lonlat_sin_s2"].__setitem__("avisa", True))
    add("el buffer de s2 de 1 cm pasa a ser un círculo", "datos",
        lambda o: o["topologia"]["buffer"]["lonlat"]["con_s2"]["veces_el_circulo"].__setitem__(0, 1.0))
    add("E2: el grado de longitud en el ecuador deja de ser 111.32", "soluciones",
        lambda o: o["e2"]["solucion"]["km_por_grado"].__setitem__("longitud_ecuador", 110.5744))

    # --- 17. Las gráficas y los mapas de la ronda 2 (2026-12-07) ---
    add("la curva de M se aparta de la fórmula a 15°", "graficos",
        lambda o: o["radios"]["M_km"].__setitem__(3, 6339.8033))
    add("Bogotá se rotula en una latitud que no está en la tabla", "graficos",
        lambda o: o["radios"]["ciudades"]["lat"].__setitem__(0, 4.7))
    add("el grado de latitud de la esfera deja de ser el de s2", "graficos",
        lambda o: o["grados"]["lat_esf_m"].__setitem__(2, 111095.1))
    add("un municipio de la nube del módulo 4 cambia de error", "graficos",
        lambda o: o["error_municipios"]["err_3116_pct"].__setitem__(10, o["error_municipios"]["err_3116_pct"][10] + 0.01))
    add("la nube marca como insular un municipio del continente", "graficos",
        lambda o: o["error_municipios"]["insular"].__setitem__(1, 1103))
    add("el meridiano de 9377 se dibuja en el de 3116", "graficos",
        lambda o: o["error_municipios"]["meridianos"].__setitem__("e9377", -74.077508))
    add("un municipio sale con la esfera por debajo del elipsoide", "graficos",
        lambda o: o["medir_municipios"]["exceso_pct"].__setitem__(0, -0.1))
    add("la predicha de la curva densa se aparta de Φ(−d/σ)", "graficos",
        lambda o: o["degradar"]["pred_pct"].__setitem__(0, 0.25))
    add("el punto de 150 m de la curva densa deja de ser el de la prosa", "graficos",
        lambda o: o["degradar"]["pct_medio"].__setitem__(5, 3.1))
    add("una σ propia de la curva densa sale de otro modelo", "graficos",
        lambda o: o["degradar"]["pct_medio"].__setitem__(3, 1.2))
    add("la predicha de una localidad cambia", "graficos",
        lambda o: o["localidades"]["pred_pct"].__setitem__(2, 9.5))
    add("una localidad de menos de 30 sedes entra en la correlación", "graficos",
        lambda o: o["localidades"]["en_correlacion"].__setitem__(o["localidades"]["en_correlacion"].index(0), 1))
    add("la simulada de una localidad deja de ser la del cuadro", "graficos",
        lambda o: o["localidades"]["tasa_pct"].__setitem__(1, 10.5))
    add("el r del mecanismo por localidad cambia", "datos",
        lambda o: o["posicional"]["mecanismo"].__setitem__("corr_localidades", 0.95))
    add("el r del mecanismo por sede cambia", "datos",
        lambda o: o["posicional"]["mecanismo"].__setitem__("corr_sedes", 0.93))
    add("la distancia mediana al borde cambia", "datos",
        lambda o: o["posicional"]["mecanismo"].__setitem__("d_mediana_m", 900.0))
    add("la tasa global predicha cambia", "datos",
        lambda o: o["posicional"]["mecanismo"].__setitem__("tasa_pred_global_pct", 3.2))
    add("la localidad que más se aparta pasa a ser otra", "datos",
        lambda o: o["posicional"]["mecanismo"].__setitem__("dif_max_localidad", "Santa Fe"))
    add("el r de perímetro/área del mecanismo deja de ser el del cuadro", "datos",
        lambda o: o["posicional"]["mecanismo"].__setitem__("corr_compacidad", 0.7))
    add("perímetro/área pasa a predecir mejor que el mecanismo", "datos",
        lambda o: o["posicional"]["mecanismo"].update(corr_compacidad=0.999, corr_localidades=0.99))
    add("la caja del encuadre deja de ajustarse a la centésima", "datos",
        lambda o: o["posicional"]["encuadre"]["caja"].__setitem__(0, -74.22))
    add("las sedes de fuera del encuadre se cuentan mal", "datos",
        lambda o: o["posicional"]["encuadre"].__setitem__("n_sedes_fuera", 23))
    add("la malla pierde una línea", "datos",
        lambda o: o["posicional"]["encuadre"].__setitem__("n_lineas_malla", 84))
    add("el encuadre deja fuera otra localidad", "datos",
        lambda o: o["posicional"]["encuadre"].__setitem__("localidad_fuera", "Usme"))
    add("el mapa del redondeo pierde una posición de dentro", "mapas",
        lambda o: o["degradado"].__setitem__("n2", 335))
    add("el mapa del redondeo pierde una línea de la malla", "mapas",
        lambda o: o["degradado"]["malla"].pop())
    add("un rombo del redondeo cae fuera de los cruces", "mapas",
        lambda o: o["degradado"]["puntos2"].__setitem__(0, o["degradado"]["puntos2"][0] + 1))
    add("el geohash vuelve a cortes con decimales", "mapas",
        lambda o: o["geohash"].__setitem__("cortes_enteros", False))
    add("un conteo de clase del geohash cambia", "mapas",
        lambda o: o["geohash"]["tam"].__setitem__(0, 16))
    add("la azimutal vuelve a traer el borde del rectángulo", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][6].__setitem__("borde", o["proyecciones_mundo"]["vistas"][1]["borde"]))
    add("el mapa del mundo pierde la vista plana", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"].pop(0))
    add("Sumapaz vuelve al mapa del sesgo", "mapas",
        lambda o: o["sesgo_localidades"]["etiquetas"].__setitem__(0, "Sumapaz"))
    add("«dentro» pasa a tener la matriz de «contiene»", "datos",
        lambda o: o["topologia"]["de9im"]["matriz"].__setitem__(5, "212FF1FF2"))
    add("el predicado de «dentro» pasa a ser st_contains", "datos",
        lambda o: o["topologia"]["de9im"]["predicado"].__setitem__(5, "st_contains"))
    add("la caja de B en «dentro» cambia", "datos",
        lambda o: o["topologia"]["de9im"]["caja_b"].__setitem__(5, [-1, -1, 4, 5]))
    add("la barra del buffer sin s2 cambia de rango", "datos",
        lambda o: o["topologia"]["buffer"]["lonlat"]["sin_s2"]["radio_rango_m"].__setitem__(0, 1100.0))
    add("la barra de s2 a 1 000 m deja de rodear el radio pedido", "datos",
        lambda o: o["topologia"]["buffer"]["lonlat"]["con_s2"].__setitem__("radio_rango_1000_m", [1001.0, 1016.85]))
    add("reproyectar pasa a dejar cifras sin cambiar", "datos",
        lambda o: o["etiquetar"]["sitio"].__setitem__("transform_mismas_cifras", 5))
    add("lo reetiquetado pasa a señalar sitios", "datos",
        lambda o: o["etiquetar"]["sitio"].__setitem__("set_crs_siguen", 3))
    add("la diferencia de 9377 en km² deja de salir de sus áreas", "datos",
        lambda o: o["medir"]["colombia"].__setitem__("dif_9377_km2", 500.0))
    add("el país pasa a estar en shapefile en datos/", "datos",
        lambda o: o["formatos"]["pais"].__setitem__("shapefile_en_datos", True))
    add("la ω máxima de la vista plana cambia", "datos",
        lambda o: o["visto"]["proyecciones_mundo"]["omega_max_grados"].__setitem__(0, 30.0))

    # --- 18. Segunda pasada de la ronda 2 (R2_verificacion.md, 2026-12-07) ---
    # V-01 va arriba, en la familia 3, en lugar de los mutantes de la banda del cruce.
    # V-02: lo que se publica sin depender de la semilla, contra un Monte Carlo propio.
    add("el umbral de r del mecanismo sube por encima de lo que da otra semilla", "datos",
        lambda o: o["posicional"]["mecanismo"]["robusto"].__setitem__("corr_supera", 0.999))
    add("la diferencia máxima pasa a superar treinta veces el error de Monte Carlo", "datos",
        lambda o: o["posicional"]["mecanismo"]["robusto"].__setitem__("z_supera", 30))
    add("el error de Monte Carlo por localidad se publica el doble", "datos",
        lambda o: o["posicional"]["mecanismo"]["robusto"].__setitem__(
            "emc_localidad_pp", [2 * x for x in o["posicional"]["mecanismo"]["robusto"]["emc_localidad_pp"]]))
    # V-11: el círculo del antípoda.
    add("el antípoda de Bogotá se publica 500 km más cerca", "datos",
        lambda o: o["visto"]["proyecciones_mundo"].__setitem__(
            "antipoda_km", o["visto"]["proyecciones_mundo"]["antipoda_km"] - 500))
    add("el anillo del antípoda salta de un lado al otro del disco", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][6]["borde"][0].__setitem__(
            slice(2, 4), [o["proyecciones_mundo"]["vistas"][6]["q"] - o["proyecciones_mundo"]["vistas"][6]["borde"][0][2],
                          o["proyecciones_mundo"]["vistas"][6]["q"] - o["proyecciones_mundo"]["vistas"][6]["borde"][0][3]]))
    add("la azimutal se queda sin el círculo del antípoda", "mapas",
        lambda o: o["proyecciones_mundo"]["vistas"][6].__setitem__("borde", None))
    # V-12: el geohash con el encuadre del redondeo.
    add("el geohash deja fuera una celda menos de las que faltan", "datos",
        lambda o: o["visto"]["geohash"]["fuera"].__setitem__(
            "n_celdas", o["visto"]["geohash"]["fuera"]["n_celdas"] - 1))
    add("las sedes de las celdas de fuera del geohash se cuentan mal", "datos",
        lambda o: o["visto"]["geohash"]["fuera"].__setitem__(
            "n_sedes", o["visto"]["geohash"]["fuera"]["n_sedes"] + 5))
    add("el geohash deja fuera otra localidad que el redondeo", "datos",
        lambda o: o["visto"]["geohash"]["fuera"].__setitem__("localidad_fuera", "Usme"))

    # --- 19. La ronda 3 (2026-12-08): los tres paneles, el ejemplo del mecanismo, el arco de
    # paralelo, el CRS de los dos archivos del país y el extracto de entrega/datos ---
    tm = lambda o: o["epsg"]["panel_tm"]
    add("el panel TM da k₀ = 0,9996 a 3116", "datos",
        lambda o: tm(o)["k0"].__setitem__("e3116", 0.9996))
    add("el panel TM redondea k₀² de 9377 a 0,9984", "datos",
        lambda o: tm(o)["k0"].__setitem__("e9377_al_cuadrado", 0.9984))
    add("el panel TM se calcula a otra latitud", "datos",
        lambda o: tm(o).__setitem__("lat", 4.711))
    add("el panel TM usa el radio medio de la Tierra", "datos",
        lambda o: tm(o).__setitem__("radio_km", 6371.0088))
    add("el panel TM confunde θ con Δλ", "datos",
        lambda o: tm(o)["e3116"]["theta_grados"].__setitem__(1, 2.0))
    add("el panel TM da otra distancia x a 1°", "datos",
        lambda o: tm(o)["e3116"]["x_km"].__setitem__(0, 111.32))
    add("la serie del panel TM se calcula con θ en grados", "datos",
        lambda o: tm(o)["e3116"]["err_aprox_pct"].__setitem__(2, 0.28))
    add("la esfera del panel TM pasa a k₀/cos θ", "datos",
        lambda o: tm(o)["e3116"]["err_esfera_pct"].__setitem__(0, 0.0150911))
    add("PROJ en el panel TM se publica con otra cifra", "datos",
        lambda o: tm(o)["e3116"]["err_proj_pct"].__setitem__(1, 0.1230))
    add("la diferencia serie − PROJ cambia de signo", "datos",
        lambda o: tm(o)["e3116"]["dif_aprox_proj_pp"].__setitem__(2, 0.0023162793))
    add("el error de PROJ deja de crecer con θ", "datos",
        lambda o: tm(o)["e3116"].update(err_proj_pct=[0.0304, 0.0303, 0.2739],
                                        dif_aprox_proj_pp=[-0.0002, 0.0904, -0.0023]))
    add("9377 en su meridiano pasa a error nulo", "datos",
        lambda o: tm(o)["e9377"].__setitem__("err_meridiano_pct", 0.0))
    add("la línea de escala 1 del panel se despeja con k₀ y no k₀²", "datos",
        lambda o: tm(o)["e9377"].__setitem__("linea_theta_grados", 2.2925))
    add("la línea de escala 1 del panel a otra x", "datos",
        lambda o: tm(o)["e9377"].__setitem__("linea_x_km", 260.0))
    add("la Δλ despejada de la serie cambia", "datos",
        lambda o: tm(o)["e9377"].__setitem__("linea_dlon_aprox_grados", 2.31))
    add("la línea medida por PROJ se publica en otro sitio", "datos",
        lambda o: tm(o)["e9377"]["linea_dlon_medida_grados"].__setitem__(0, 2.2))
    add("la distancia serie − medida cambia", "datos",
        lambda o: tm(o)["e9377"]["dif_grados"].__setitem__(1, 0.05))
    dp = lambda o: o["topologia"]["de9im_panel"]
    add("el panel DE-9IM lee la celda central como línea", "datos",
        lambda o: dp(o)["celdas"].__setitem__(4, "1"))
    add("el panel DE-9IM cambia de cadena", "datos",
        lambda o: dp(o).__setitem__("matriz", "212111212"))
    add("el panel DE-9IM da otra área a interior con interior", "datos",
        lambda o: dp(o)["medidas"].__setitem__("area_ii", 5))
    add("el panel DE-9IM da otra longitud a frontera de A fuera", "datos",
        lambda o: dp(o)["medidas"].__setitem__("long_be", 10))
    add("el panel DE-9IM mueve un punto frontera con frontera", "datos",
        lambda o: dp(o)["medidas"]["puntos_bb"].__setitem__(0, [2, 3]))
    add("el panel DE-9IM cuenta tres puntos frontera con frontera", "datos",
        lambda o: dp(o)["medidas"].__setitem__("n_bb", 3))
    add("el patrón F***1**** deja de cumplirse en «tocan»", "datos",
        lambda o: dp(o)["patron_linea"].__setitem__("lado", False))
    add("el patrón F***1**** pasa a cumplirse en la esquina", "datos",
        lambda o: dp(o)["patron_linea"].__setitem__("esquina", True))
    add("el patrón de la línea se escribe con un 2", "datos",
        lambda o: dp(o)["patron_linea"].__setitem__("patron", "F***2****"))
    add("el cuadrado de esquina cambia de caja", "datos",
        lambda o: dp(o)["patron_linea"].__setitem__("caja_esquina", [4, 4, 6, 7]))
    add("la matriz del cuadrado de esquina cambia", "datos",
        lambda o: dp(o)["patron_linea"].__setitem__("matriz_esquina", "FF2F11212"))
    ej = lambda o: o["posicional"]["mecanismo"]["ejemplo"]
    add("el ejemplo da P(d = σ) = 16 %", "datos", lambda o: ej(o).__setitem__("p_d_sigma_pct", 16.0))
    add("el ejemplo da P(d = 2σ) = 2,5 %", "datos", lambda o: ej(o).__setitem__("p_d_2sigma_pct", 2.5))
    add("el ejemplo redondea la distancia del 1 % a 350 m", "datos", lambda o: ej(o).__setitem__("d_1pct_m", 350.0))
    add("el ejemplo cuenta mal las sedes cerca del borde", "datos",
        lambda o: ej(o).__setitem__("pct_sedes_bajo_d_1pct", 20.0))
    add("el ejemplo da otra P a la distancia mediana", "datos", lambda o: ej(o).__setitem__("p_d_mediana", 1e-6))
    add("el arco de paralelo en Oslo cambia", "datos",
        lambda o: o["grados"]["paralelo"]["arco_m"].__setitem__(1, 55945.5))
    add("el arco de paralelo deja de ser geodésica en el ecuador", "datos",
        lambda o: o["grados"]["paralelo"]["dif_m"].__setitem__(0, 0.5))
    add("el GPKG del país pasa a estar en grados", "datos",
        lambda o: o["formatos"]["pais"].__setitem__("crs_gpkg_epsg", 4326))
    add("el GeoJSON del país pasa a estar en metros", "datos",
        lambda o: o["formatos"]["pais"].__setitem__("geojson_lonlat", False))
    ex = lambda o: o["extracto"]
    add("el extracto publica otro tamaño para los municipios", "datos",
        lambda o: ex(o)["municipios"].__setitem__("bytes", 4345000))
    add("el extracto redondea mal los MB de las sedes", "datos",
        lambda o: ex(o)["sedes_csv"].__setitem__("mb", 0.3))
    add("el CSV de sedes del extracto apunta al de estaciones", "datos",
        lambda o: ex(o)["sedes_csv"].update(ruta="entrega/datos/cap2_estaciones.csv"))
    add("el CSV de estaciones del extracto pierde una fila", "datos",
        lambda o: ex(o)["estaciones_csv"].__setitem__("filas", 360))
    add("el CSV de estaciones del extracto cambia de columnas", "datos",
        lambda o: ex(o)["estaciones_csv"].__setitem__("columnas", ["estacion", "lat", "lon"]))
    add("un archivo de taller del extracto cambia de filas", "datos",
        lambda o: ex(o)["localidades"].__setitem__("filas", 19))
    add("el extracto de municipios se declara en 4326", "datos",
        lambda o: ex(o)["municipios"].__setitem__("crs_epsg", 4326))
    add("el extracto de municipios declara otra columna", "datos",
        lambda o: ex(o)["municipios"]["columnas"].append("area_km2"))
    add("el extracto cuenta mal sus vértices", "datos",
        lambda o: ex(o)["simplificacion"].__setitem__("extracto_vertices", 207000))
    add("el completo cuenta mal sus vértices", "datos",
        lambda o: ex(o)["cifras"]["completo"].__setitem__("n_vertices", 5031000))
    add("el porcentaje de vértices que quedan cambia", "datos",
        lambda o: ex(o)["simplificacion"].__setitem__("pct_vertices", 4.0))
    add("el completo pesa otra cosa", "datos",
        lambda o: ex(o)["simplificacion"].__setitem__("completo_mb", 77.9))
    add("los MB nuevos del extracto cambian", "datos", lambda o: ex(o).__setitem__("mb_nuevos", 4.4))
    add("la razón mínima del extracto pasa a la del completo", "datos",
        lambda o: ex(o)["cifras"]["extracto"].__setitem__("razon_min_9377", 0.9984008547))
    add("la suma en 9377 del extracto cambia", "datos",
        lambda o: ex(o)["cifras"]["extracto"].__setitem__("suma_9377_km2", 1138792.34))
    add("el área del extracto sobre el elipsoide cambia", "datos",
        lambda o: ex(o)["cifras"]["extracto"].__setitem__("area_elipsoide_km2", 1138265.64))
    add("la unión plana del extracto cambia", "datos",
        lambda o: ex(o)["cifras"]["extracto"].__setitem__("area_elipsoide_union_plana_km2", 1138300.0))
    add("el área de la esfera del completo cambia", "datos",
        lambda o: ex(o)["cifras"]["completo"].__setitem__("area_esfera_km2", 1143300.0))
    add("esfera − elipsoide del extracto deja de salir de sus áreas", "datos",
        lambda o: ex(o)["cifras"]["extracto"].__setitem__("dif_esfera_km2", 4991.35))
    add("la razón mínima del completo deja de ser la publicada", "datos",
        lambda o: ex(o)["cifras"]["completo"].__setitem__("razon_min_9377", 0.99840070))
    add("el exceso en % del extracto pasa a otro redondeo", "datos",
        lambda o: ex(o)["cifras"].__setitem__("dif_esfera_pct", [0.44, 0.43]))
    add("la razón mínima del completo baja de k₀²", "datos",
        lambda o: ex(o)["cifras"]["completo"].__setitem__("razon_min_9377", 0.9984006))

    # --- 20. Segunda pasada de la ronda 3 (R3_verificacion.md, 2026-12-08) ---
    moll = lambda o: o["proyecciones"]["tabla"]["nombre"].index("Mollweide")
    add("V-01 · la escala de área máxima de Mollweide se aparta de a²/(MN) en el ecuador", "datos",
        lambda o: o["proyecciones"]["tabla"]["s_max"].__setitem__(moll(o), 1.00669))
    add("V-01 · la mínima de Mollweide pasa a la de la esfera autálica", "datos",
        lambda o: o["proyecciones"]["tabla"]["s_min"].__setitem__(moll(o), 0.99670))
    add("V-08 · el GeoPackage del país vuelve a MiB (2²⁰ bytes)", "datos",
        lambda o: o["formatos"]["pais"].update(gpkg_mb=o["formatos"]["pais"]["gpkg_mb"] * 1e6 / 1024 ** 2,
                                               geojson_mb=o["formatos"]["pais"]["geojson_mb"] * 1e6 / 1024 ** 2))
    mc1 = lambda o: o["posicional"]["sesgo"]["mc"]
    add("V-03 · el error de Monte Carlo de r se publica tres veces mayor", "datos",
        lambda o: mc1(o).__setitem__("emc_corr_pearson", 3 * mc1(o)["emc_corr_pearson"]))
    add("V-03 · el error de Monte Carlo de la tasa máxima se publica diez veces menor", "datos",
        lambda o: mc1(o).__setitem__("emc_tasa_max_pct", mc1(o)["emc_tasa_max_pct"] / 10))
    add("V-03 · r se publica con tres decimales que su error no sostiene", "datos",
        lambda o: mc1(o).__setitem__("dec_corr", 3))
    add("V-03 · la tasa máxima con dos decimales", "datos",
        lambda o: mc1(o).__setitem__("dec_tasa_max", 2))
    add("V-03 · el estrato con dos decimales", "datos",
        lambda o: mc1(o).__setitem__("dec_estrato", 2))
    add("V-03 · el rango del factor deja fuera el de R", "datos",
        lambda o: mc1(o).__setitem__("factor_rango", [60.0, 82.0]))
    add("V-03 · el rango de r deja fuera el de R", "datos",
        lambda o: mc1(o).__setitem__("corr_rango", [0.64, 0.70]))
    add("V-03 · el estrato sale monótono en la mitad de las remuestras", "datos",
        lambda o: mc1(o).__setitem__("pct_estrato_monotono", 50.0))
    add("V-03 · la peor localidad cambia en la mitad de las remuestras", "datos",
        lambda o: mc1(o).__setitem__("pct_peor_igual", 50.0))
    add("V-03 · Spearman se aparta de otra semilla", "datos",
        lambda o: o["posicional"]["sesgo"].__setitem__("corr_spearman", 0.78))
    add("V-03 · la tasa del estrato 6 se aparta de otra semilla", "datos",
        lambda o: o["posicional"]["por_estrato"]["pct"].__setitem__(5, 1.0))
    add("V-03 · la tasa mínima se aparta de otra semilla", "datos",
        lambda o: o["posicional"]["sesgo"].__setitem__("tasa_min_pct", 0.5))

    return D


def main() -> int:
    return arnes("prueba_auditor_cap2.py — el arnés de inyección del capítulo 2",
                 PY, AUDITOR, SALIDAS, ARCHIVOS, defectos(),
                 "genera_cap2.R y genera_soluciones.R 2")


if __name__ == "__main__":
    sys.exit(main())
