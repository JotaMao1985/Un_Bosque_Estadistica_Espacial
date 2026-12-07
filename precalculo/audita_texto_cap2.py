#!/usr/bin/env python3
"""
audita_texto_cap2.py — auditor de prosa del capítulo 2

Material de Estadística Espacial 2026-II (20929). T2.2c.

Copiado de `audita_texto_cap1.py`, que es el molde. Fíjate en lo corto que
es: toda la maquinaria vive en `audita_texto_base.py` y aquí solo se
declara **qué** comprobar, no **cómo**. En Diseño de Experimentos cada
auditor eran entre 370 y 677 líneas con el contenido cableado, y por eso un
fallo del núcleo —retirar las fórmulas de KaTeX antes de extraer los
números— sobrevivió en cinco auditores a la vez informando «limpio».

Qué comprueba, por encima:

  · que **toda cifra de la prosa** —incluidas las de dentro de las
    fórmulas— esté en `cap2_datos.json` o en `cap2_soluciones.json`;
  · que el capítulo cubra los temas que el §6 del plan le asigna;
  · que cite sus fuentes y sostenga las afirmaciones que tiene que hacer;
  · accesibilidad del marcado, los `.geomapa` y su presupuesto;
  · que la codificación no se haya roto (las tildes son el canario);
  · que los enlaces relativos existan.

Uso:  python3 precalculo/audita_texto_cap2.py
Devuelve 1 si algo falla.
"""
from __future__ import annotations

import re
import sys

from audita_texto_base import Auditor

# Cifras que NO son resultados: identificadores, años, códigos, versiones y
# referencias bibliográficas. Se declaran para que el auditor no denuncie
# el «4326» de un CRS como una cifra sin respaldo.
ESTRUCTURALES = {
    "20929",                                  # el código de la asignatura
    "2026", "2025", "2024", "2020", "2018", "2011", "1998", "1987", "1975",
    "1859", "1980",                           # Tissot, el datum viejo, el shapefile
    # Los códigos EPSG que el capítulo nombra. Son identificadores, no
    # medidas: exigirles respaldo numérico sería absurdo.
    "4326", "3857", "3116", "9377", "4686", "4218", "8857", "32119", "32618",
    "9", "10", "12", "1", "2", "3", "4", "5", "6", "7", "8", "11",
    "0.9992", "0.99840064",                   # el factor de escala de 9377 y su cuadrado
    "1.2", "4.4", "0.05", "0.01", "95", "90", "99", "100",
    "1.0.22", "3.5.1", "1.4.2", "2.1.5", "4.2", "0.4.11", "0.2.5",
    "3.8.5", "3.13.0", "9.5.1", "4.4.1",      # GDAL, GEOS, PROJ y R
    "4.0",                                    # CC BY 4.0
    "19125",                                  # la norma ISO de Simple Features
    "20", "24",                               # pp. 20-24 de Snyder
    "73", "74",                               # los meridianos centrales, en grados enteros
    "50", "150", "500", "200", "1000",        # los sigma y radios nominales del enunciado
    "25", "1854",
    # Los años de la bibliografía que la plantilla trae de serie. No son
    # resultados de nada: son referencias, y exigirles respaldo numérico
    # denunciaría un capítulo correcto.
    "2013", "2015", "2019", "2023", "2022", "2021", "2016", "2010",
}

# El temario que el §6 del plan le asigna al capítulo 2. Los tokens son
# largos a propósito: buscar «crs» daría OK dentro de cualquier cosa.
DEBE_CUBRIR = [
    # El temario del syllabus abre con la sigla, y el capítulo la daba por
    # sabida: hasta el 2026-08-14 «SIG» solo aparecía en el título. Estas
    # cuatro entradas existen para que no se pueda volver a caer.
    ("qué es un SIG", "sistema de información geográfica"),
    ("el estándar Simple Features", "simple features"),
    ("el modelo vectorial frente al ráster", "ráster"),
    ("por qué el SIG del curso se escribe y no se pulsa", "qgis"),
    ("el geoide y el elipsoide", "elipsoide"),
    ("el datum y su desplazamiento", "datum"),
    ("MAGNA-SIRGAS", "magna-sirgas"),
    ("cuánto mide un grado de longitud", "grado de longitud"),
    ("que los grados no son metros", "no son metros"),
    ("las tres familias de proyección", "equidistante"),
    ("la indicatriz de Tissot", "indicatriz"),
    ("la deformación angular", "deformación angular"),
    ("la escala de área", "escala de área"),
    ("Web Mercator y sus pecados", "web mercator"),
    ("el factor de escala de una transversa de Mercator", "factor de escala"),
    ("st_transform frente a st_set_crs", "st_set_crs"),
    ("el archipiélago de San Andrés", "san andrés"),
    ("s2 frente al elipsoide", "s2"),
    ("las limitaciones del shapefile", "shapefile"),
    ("el GeoPackage", "geopackage"),
    ("la trampa del orden lon/lat", "invert"),
    ("la coma decimal", "coma decimal"),
    ("el error posicional", "error posicional"),
    ("el sesgo de la geocodificación", "geocodific"),
    ("la validación topológica", "st_is_valid"),
    ("los predicados DE-9IM", "de-9im"),
    ("el buffer y el CRS", "buffer"),
    ("los índices espaciales", "índice espacial"),
    ("la unión espacial", "st_join"),
    ("el geohash", "geohash"),
]

# Tokens largos: «men» daría OK dentro de «momento».
FUENTES = [
    "tissot", "snyder", "igac", "ideam", "ogc",
    "secretaría de educación del distrito", "ministerio de educación nacional",
    "epsg", "proj", "gdal",
]

# Las afirmaciones que este capítulo TIENE que hacer. Si una desaparece en
# una reescritura, el capítulo deja de decir lo que el plan le encarga y
# nadie se entera: el HTML seguiría siendo válido y la consola limpia.
AFIRMACIONES = [
    # Los pies que se pusieron de acuerdo con su gráfico el 2026-10-27: la curva de `degradar` era una
    # sola realización y su pie decía «promedio sobre réplicas».
    ("dice que cada punto de la curva de degradar es una media de réplicas",
     "cada punto es la media de 200 realizaciones del ruido"),
    ("dice que el punto de 150 m es la tasa global de la lectura",
     "el de 150 m es la tasa global de la lectura"),
    ("declara que la posición es un atributo de primera clase",
     "atributo de primera"),
    ("dice que una capa sin CRS declarado no es una capa",
     "no es una capa"),
    ("dice que un CRS mal puesto no da error",
     "no da error"),
    ("advierte de que el achatamiento cambia el tamaño de las cosas",
     "achatamiento"),
    ("dice que la constancia del grado de latitud sobre la esfera es el artefacto",
     "es el artefacto"),
    ("declara que ninguna proyección es conforme y equivalente a la vez",
     "conforme y equivalente"),
    ("explica que es un teorema y no una limitación tecnológica",
     "no es una casualidad"),
    ("dice que la razón de área mínima de una TM es k al cuadrado",
     "exactamente"),
    ("declara que el archipiélago da la vuelta a la recomendación",
     "da la vuelta"),
    ("dice que la pregunta del CRS no tiene respuesta sin decir para qué",
     "no tiene respuesta sin decir"),
    ("distingue reetiquetar de reproyectar",
     "conserva los números y cambia el sitio"),
    ("advierte de que no toda etiqueta equivocada hace daño",
     "no toda etiqueta equivocada"),
    ("declara sobre qué superficie mide cada camino",
     "sobre qué superficie"),
    ("dice que el shapefile desfigura los nombres, no los trunca",
     "no los trunca"),
    ("declara que ninguna estación invertida cae en Colombia",
     "ninguna cae en colombia"),
    ("dice que el sesgo posicional es geométrico y no socioeconómico",
     "no hay patrón monótono"),
    ("nombra el modo de fallo dominante del curso",
     "valor plausible en vez de fallar"),
    ("dice que la proximidad en geohash no es la del espacio",
     "no es la proximidad en el"),
    ("remite el MAUP al capítulo 3",
     "es el maup otra vez"),
    # --- Ronda 1 de la mejora del capítulo (2026-12-03): lo que cada arreglo dice ahora. Si una
    # reescritura lo quita, el capítulo vuelve a callar lo que la ronda corrigió.
    ("T1.1 · dice que el error de la esfera tiene dirección",
     "la esfera tiene un error con dirección"),
    ("T1.1 · dice que la esfera alarga de norte a sur y acorta de este a oeste",
     "alarga las distancias de norte a sur"),
    ("T1.1 · dice que la transformación de 4686 a 4326 es la operación nula",
     "es la operación nula"),
    ("T1.1 · dice que el registro trae varias transformaciones del datum viejo",
     "no trae una transformación sino"),
    ("T1.2 · cita el aviso de st_set_crs",
     "replacing crs does not reproject data"),
    ("T1.2 · dice que sf abrevia los nombres y no los trunca",
     "no los trunca: los desfigura"),
    ("T1.2 · dice que GDAL corta en el décimo carácter",
     "corta en el décimo carácter"),
    ("T1.2 · dice que EPSG:4326 pone la latitud primero",
     "la latitud primero"),
    ("T1.2 · dice que pyproj espera (latitud, longitud) salvo que se le diga otra cosa",
     "espera (latitud, longitud) salvo que se le"),
    ("T1.2 · nombra OGC:CRS84",
     "ogc:crs84"),
    ("T1.2 · dice que as.numeric avisa y que el peligro es quitar las filas con NA",
     "quitar las filas con"),
    ("T1.3 · dice que el cero es del lazo simétrico",
     "es de este lazo y no de las geometrías inválidas"),
    ("T1.3 · dice que un vértice repetido no invalida",
     "no la invalida"),
    ("T1.3 · dice que el silencio es de GEOS y de lwgeom, no del plano",
     "es de geos y de lwgeom"),
    # --- Segunda pasada (verificación de la ronda 1)
    ("V-01 · cita el aviso de la caja al medir lo reetiquetado",
     "invalid value range for longlat data"),
    ("V-02 · dice que con cero filas tampoco hay silencio",
     "tampoco eso pasa en silencio"),
    ("V-02 · dice que el silencio llega con el archivo mezclado",
     "el silencio llega con el archivo mezclado"),
    ("V-03 · dice que son dos las transformaciones de tres parámetros",
     "dos son de tres parámetros"),
    ("V-04 · dice que el .dbf lleva una página de códigos y el texto va en Latin-1",
     "página de códigos"),
    ("V-11 · dice que s2 arma el buffer con celdas",
     "s2 arma el buffer con celdas"),
    ("(a) · da el aviso de as.numeric en inglés",
     "nas introduced by coercion"),
    ("T1.4 · dice que con s2 st_buffer toma la distancia como metros",
     "como metros"),
    ("T1.4 · el buffer en 9377 es un polígono y no llega a pi",
     "porque es un polígono y no un círculo"),
    ("T1.5 · presenta EPSG:3116 como una zona",
     "epsg:3116 es una zona"),
    ("T1.5 · fija el sistema de trabajo del curso",
     "el sistema de trabajo del curso: epsg:9377"),
    ("T1.5 · dice que cualquiera de los dos municipios bastaría",
     "cualquiera de los dos bastaría él solo"),
]

# LO QUE EL CAPÍTULO NO PUEDE VOLVER A DECIR (ronda 1, 2026-12-03). Cada entrada es una frase
# que el capítulo publicaba y que era falsa, con el hallazgo del diagnóstico que la tumbó. Se
# buscan sobre el documento ENTERO en minúsculas —la prosa, el JavaScript del quiz y de los
# simuladores y los dos JSON incrustados, que es donde viven las lecturas de los ejercicios—,
# así que una frase retirada no puede volver por ninguna de esas puertas.
PROHIBIDAS = [
    ("T1.1 · 4326 y 9377 no comparten elipsoide (par:C2-16)", r"comparten\s+el\s+elipsoide"),
    ("T1.1 · la referencia de área no es «el elipsoide GRS80» (par:C2-26)", r"elipsoide\s+grs80"),
    ("T1.1 · no es «la suma de los 1 078 municipios» (par:C2-02)", r"suma\s+de\s+los\s+(?:<[^>]+>)?1[\s\u202f]?078"),
    ("T1.1 · una distancia no «promedia el achatamiento» (par:C2-03)", r"promedia\s+el\s+achatamiento"),
    ("T1.1 · un área no «acumula» (par:C2-03)", r"no\s+promedia\s+nada"),
    ("T1.1 · en las distancias el efecto no es «mucho menor» (par:C2-03)", r"efecto\s+es\s+mucho\s+menor"),
    ("T1.1 · 1.98 no es «más del doble» (par:C2-01)", r"más\s+del\s+doble\s+de\s+terreno"),
    ("T1.1 · MAGNA y WGS84 no «coinciden a nivel de centímetros» (par:C2-15)", r"nivel\s+de\s+centímetros"),
    ("T1.1 · no son «tres órdenes de magnitud» (par:C2-15)", r"tres\s+órdenes\s+de\s+magnitud"),
    ("T1.1 · el desplazamiento no «está publicado como» una terna (par:C2-14)", r"está\s+publicado\s+como"),
    ("T1.1 · un mapa de 1980 «sin reproyectar» no es el caso medido (par:C2-38)", r"mapa\s+cartográfico"),
    ("T1.2 · reetiquetar sí da un aviso (par:C2-05)", r"ni\s+mensaje\s+de\s+aviso"),
    ("T1.2 · la longitud absurda no es «el único delator» (par:C2-05)", r"único\s+delator"),
    ("T1.2 · la coma decimal no desaparece «sin ruido» por sí sola (par:C2-06)", r"desaparece\s+del\s+mapa\s+sin\s+ruido"),
    ("T1.2 · no es GDAL quien quita las vocales (par:C2-07)", r"gdal\s+(?:les\s+quita|sacrifica)|quitándoles\s+(?:las\s+)?vocales"),
    ("T1.2 · «ahí mueren las tildes» no está medido (par:C2-23)", r"mueren\s+las\s+tildes"),
    ("T1.2 · «los tipos también se pierden»: solo el lógico (par:C2-23)", r"los\s+tipos\s+también\s+se\s+pierden"),
    ("T1.2 · el orden lon/lat no son solo dos convenciones válidas (par:C2-08)", r"ninguna\s+de\s+las\s+dos\s+convenciones"),
    ("T1.3 · el área de una inválida no es cero en general (par:C2-04)",
     r"área\s+de\s+una\s+geometría\s+inválida\s+es\s+cero|inválida\s+devuelve\s+área\s+0"),
    ("T1.3 · dos vértices consecutivos iguales no invalidan (par:C2-04)", r"dos\s+vértices\s+consecutivos\s+son"),
    ("T1.3 · «un área en grados cuadrados sale absurda» (par:C2-39)", r"grados\s+cuadrados\s+sale\s+absurda"),
    ("T1.4 · la barra del buffer no son «grados sobre 4326» (gra:C2-06)", r"grados\s+sobre\s+(?:epsg:)?4326"),
    ("T1.4 · el radio de 9377 no es un «1000.00 m» escrito a mano (gra:C2-06)", r"1000\.00\s+m"),
    ("T1.4 · 3.14016 no es «π como debe ser» (par:C2-10)", r"como\s+debe\s+ser"),
    ("T1.4 · E2: la causa no es que el grado «encoge con el coseno» (eje:C2-02)", r"más\s+achatada\s+cuanto\s+más\s+lejos"),
    ("T1.4 · E4: no son «cientos de pares» (par:C2-19)", r"cientos\s+de\s+pares"),
    ("T1.4 · E4: «99.67 %» estaba escrito a mano (par:C2-19)", r"99\.67"),
    ("T1.4 · E5: su error de Monte Carlo no es «el mismo del módulo 9» (eje:C2-16)", r"el\s+mismo\s+del\s+módulo\s+9"),
    ("T1.4 · E5: «muchos geocodificadores por dirección» no tiene fuente (eje:C2-16)", r"geocodificadores\s+por\s+dirección"),
    ("T1.5 · 3116 y 9377 no son «los dos sistemas oficiales» (par:C2-09)", r"dos\s+(?:sistemas\s+)?oficiales"),
    ("T1.5 · el archipiélago no está «setecientos kilómetros» mar adentro (par:C2-27)",
     r"setecientos\s+kilómetros|700\s+km\s+mar\s+adentro"),
    ("T1.5 · «un solo municipio» contra «dos municipios» (lec:C2-22)", r"un\s+solo\s+municipio\s+de"),
    # --- Segunda pasada: lo que la primera redacción de la ronda dejó falso (R1_verificacion.md)
    ("V-01 · el número absurdo no es «lo único que lo delata»", r"lo\s+único\s+que\s+lo\s+delata"),
    ("V-01 · «ninguna de las dos salidas dice…»: st_area avisa de la caja", r"ninguna\s+de\s+las\s+dos\s+salidas"),
    ("V-02 · «quedan 0 de 5, y el mapa sale»: con cero filas no sale", r"aquí\s+quedan"),
    ("V-03 · no hay «una» de tres parámetros", r"una\s+es\s+de\s+tres\s+parámetros|la\s+de\s+tres\s+parámetros\s+saldría"),
    ("V-04 · las tildes no dependen de cómo «decida leerlas» el programa", r"cómo\s+decida\s+leerlas"),
    ("V-05 · el silencio no es «del plano»", r"es\s+del\s+plano"),
    ("V-06 · «ningún programa se detiene»: st_area y st_as_sf se detienen", r"ningún\s+programa\s+se\s+detiene"),
    ("V-07 · E2: la causa este-oeste sí es el coseno", r"no\s+es\s+el\s+coseno"),
    ("V-08 · «un área no tiene esa salida», sin acotar a Colombia", r"del\s+todo\.\s+un\s+área\s+no\s+tiene"),
    ("V-09 · los tres nombres cortos no cabían «de sobra»", r"cabían\s+de\s+sobra"),
    ("V-10 · 17 no es un área que «había»", r"donde\s+había\s+17"),
    ("V-12 · «las capas del curso cubren el país entero»", r"capas\s+del\s+curso\s+cubren\s+el\s+país"),
    ("V-13 · «no porque alguien haya medido que coinciden»", r"alguien\s+haya\s+medido"),
    ("V-14 · E4: dnearneigh no divide por 111.32", r"que\s+es\s+lo\s+que\s+hace\s*(?:<code>)?`?spdep"),
    ("T1.5 · el motivo del IGAC no está en ninguna fuente leída (fue:C2-06)", r"el\s+igac\s+lo\s+adoptó|que\s+el\s+igac\s+adoptó"),
]


def prohibidas(a: Auditor) -> None:
    print("\n=== Lo que el capítulo no puede volver a decir ============")
    doc = a.doc.lower()
    for que, patron in PROHIBIDAS:
        m = re.search(patron, doc)
        a.exige(m is None, que,
                "" if m is None else "aparece: «"
                + doc[max(0, m.start() - 30):m.end() + 20].replace("\n", " ") + "»")

# Si la codificación se rompe, las tildes no desaparecen: se convierten en
# otra cosa. Se exigen cadenas CONCRETAS que este capítulo usa de verdad.
CADENAS = [
    # Solo caracteres que el capítulo usa DE VERDAD. La primera versión de
    # esta lista pedía «φ», «π» y «ü», que el capítulo escribe en KaTeX
    # (\varphi, \pi) o no escribe: daban MAL sobre un capítulo intacto.
    # Es exactamente el aviso que dejó escrito el auditor del capítulo 1 —
    # una comprobación que falla siempre acaba enseñando a ignorar el
    # informe— y aun así volví a caer en él.
    "ω", "−", "×", "²", "°", "«", "»", "—", "–", "§",
    "ó", "í", "é", "ñ", "¿",
    "elipsoide", "proyección", "geodésica", "Bogotá", "San Andrés",
    "topológica", "índice", "área",
]

# Mismo criterio: solo órdenes que el capítulo escribe. `\text` no lo usa.
ORDENES = [r"\dfrac", r"\varphi", r"\sin", r"\arcsin", r"\omega"]


# Las comas que el capítulo publica PORQUE son comas. El módulo 8 enseña a
# leer un CSV exportado con configuración regional española, y su ejemplo
# tiene que traer la coma: es justo lo que `read.csv` lee como texto. Se
# declara por el literal exacto, así que otra cifra con coma sigue cayendo.
DECIMALES_CON_COMA = {
    "69,94000": "la longitud del CSV con coma decimal del módulo 8",
}


def main() -> int:
    a = Auditor(
        capitulo="capitulo-2-crs-georreferenciacion.html",
        var_entorno="CAP2_HTML",
        jsons=["cap2_datos.json", "cap2_soluciones.json"],
        estructurales=ESTRUCTURALES,
        # 120 KB hasta el 2026-11-02. Ese día los mapas del error de 3116 y
        # del sesgo ganaron el nombre de cada unidad (33 departamentos y 20
        # localidades): la tabla de respaldo del primero numeraba las filas
        # 1…33, y la descripción larga de los dos necesita los nombres.
        # 120.6 KB, y el techo sube a 125, el mismo que `audita_cap2.py`.
        presupuesto_geomapa_kb=125.0,
        # Los cortes de clase que el HTML incrusta salen de AQUÍ, no del
        # JSON de cifras. Va por su propio parámetro para que sus decenas de
        # miles de coordenadas no entren en el índice de la prosa.
        json_mapas="cap2_mapas.json",
    )
    print(f"\n=== audita_texto_cap2.py · {a.ruta.name} ===")
    a.cifras()
    a.soluciones("cap2_soluciones.json")
    a.temario(DEBE_CUBRIR)
    a.fuentes(FUENTES)
    a.afirmaciones(AFIRMACIONES)
    prohibidas(a)
    a.accesibilidad()
    a.geomapas()
    a.decimales_con_punto(DECIMALES_CON_COMA)
    a.formulas_escapadas()
    a.codificacion()
    a.enlaces()
    a.coherencia(CADENAS, ORDENES)
    a.peso()
    return a.cierre()


if __name__ == "__main__":
    sys.exit(main())
