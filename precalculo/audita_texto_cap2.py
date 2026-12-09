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

EL TOPE DE PESO ES 1150 KB, no los 700 de la casa, desde la ronda 2 de la mejora del
capítulo (las gráficas, 2026-12-07). La cuenta:

  · el documento pasó de **698 KB** (715 122 bytes, justo bajo el tope de la casa) a
    **858 KB**: la plantilla de la ronda (ancho y techo de los mapas, la leyenda de la
    primera capa, la retícula, las clases enteras) se lleva poco; lo demás son dos
    gráficas nuevas —la nube de los municipios del módulo 4 y el mecanismo Φ(−d/σ) del
    9—, las curvas densas de los módulos 1, 2 y 9, la nube del módulo 6, la séptima vista
    del mundo con su retícula y la malla del redondeo. Los vectores que solo se dibujan
    viajan en `cap2_graficos.json` (`GRAF_CAP2`, unos 40 KB), fuera del índice de cifras;
  · la cota que ata esta comprobación a su arnés es **por encima del tamaño y por
    debajo de tamaño + 312 KB**, porque `prueba_texto.py` la tumba inyectando 320 000
    bytes de comentario: 858 < 1150 < 1170;
  · se sube de una vez hasta cerca de esa cota, como manda el criterio del curso (el
    peso no es razón para recortar explicación), y no a una marca de agua justa.
    Si el documento baja de 838 KB, la inyección deja de tumbarla: bajar el tope.

Uso:  python3 precalculo/audita_texto_cap2.py
Devuelve 1 si algo falla.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

from audita_texto_base import Auditor

# El tope de peso de ESTE capítulo. La aritmética, en el encabezado.
TOPE_CAP2_KB = 1150.0

# Cifras que NO son resultados: identificadores, años, códigos, versiones y
# referencias bibliográficas. Se declaran para que el auditor no denuncie
# el «4326» de un CRS como una cifra sin respaldo.
ESTRUCTURALES = {
    "20929",                                  # el código de la asignatura
    "2026", "2025", "2024", "2020", "2018", "2011", "1998", "1987", "1975",
    "1859", "1980",                           # Tissot, el datum viejo, el shapefile
    "1881",                                   # R4: el segundo trabajo de Tissot (Snyder, p. 20)
    # Los códigos EPSG que el capítulo nombra. Son identificadores, no
    # medidas: exigirles respaldo numérico sería absurdo.
    "4326", "3857", "3116", "9377", "4686", "4218", "8857", "32119", "32618",
    "9", "10", "12", "1", "2", "3", "4", "5", "6", "7", "8", "11",
    "0.9992", "0.99840064",                   # el factor de escala de 9377 y su cuadrado
    "1.2", "4.4", "0.05", "0.01", "95", "90", "99", "100",
    "1.0.22", "3.5.1", "1.4.2", "2.1.5", "4.2", "0.4.11", "0.2.5",
    "3.8.5", "3.13.0", "9.5.1", "4.4.1",      # GDAL, GEOS, PROJ y R
    "4.0",                                    # CC BY 4.0
    # R4, fase 3: «19125» salió de aquí. Era el número de la norma ISO de Simple Features, que
    # ninguna fuente leída da (Pebesma §3.1 cita «ISO 2004»); ahora es una PROHIBIDA.
    # Los códigos de las fichas del registro que la prosa nombra para que el estudiante llegue a
    # ellas: el datum Bogotá 1975 y las conversiones de 3116 y 9377 (los escribe R, desde proj.db).
    "6218", "18057", "9376",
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
    "tissot", "igac", "ideam", "ogc",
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
    # R4 (2026-12-09): la frase se alarga. Desde que la cabecera del módulo 3 dice «comprobar que
    # ninguna es conforme y equivalente a la vez», el trozo corto se cumplía ahí aunque el
    # teorema desapareciera del cuerpo (la inyección «desaparece el teorema de Tissot» pasaba).
    ("declara que ninguna proyección es conforme y equivalente a la vez",
     "ninguna de las seis es conforme y equivalente a la vez"),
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
    # Reescrita en R3 (T3.1): el módulo 11 decía «Es el MAUP otra vez» y ahora dice que el geohash
    # «es pariente del MAUP», con la remisión al capítulo 1 (que lo presentó) y al 3 (que lo
    # desarrolla). Lo que se exige sigue siendo que remita el MAUP al capítulo 3.
    ("remite el MAUP al capítulo 3",
     "el capítulo 3 desarrolla: una partición arbitraria"),
    ("R3 · T3.1 · dice que el geohash es pariente del MAUP",
     "es pariente del maup"),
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
    # --- Ronda 2 de la mejora del capítulo (las gráficas, 2026-12-07): lo que cada figura nueva
    # o rehecha dice ahora, con el hallazgo de `diagnostico_cap2/graficas.md` que la pidió.
    ("R2 · C2-08 · dice cómo enseña el simulador las dos cosas del grado",
     "el simulador enseña las dos: la primera en su vista inicial"),
    ("R2 · C2-05 · dice que el botón de los municipios enseña el exceso de cada uno",
     "el botón de los municipios enseña el exceso de la esfera en cada uno"),
    ("R2 · C2-21 · presenta la nube de los municipios del módulo 4",
     "la misma comparación sin bandas, municipio a municipio"),
    ("R2 · C2-09 · dice que el mapa encuadra la ciudad sin Sumapaz",
     "el encuadre es la ciudad sin sumapaz"),
    ("R2 · C2-09 · dice que las posiciones redondeadas caen en la malla dibujada",
     "caen en los cruces de la malla de 0.01°"),
    ("R2 · C2-11 · dice que el mecanismo es la distancia de cada sede a su borde",
     "y eso depende de lo cerca que esté de su borde"),
    ("R2 · C2-11 · dice que la predicción por Φ(−d/σ) no necesita simular",
     "se predice su tasa sin simular nada"),
    # Adaptada en la segunda pasada (V-02): la frase decía que TODO el resto era el borde no
    # recto, y parte es ruido de Monte Carlo. Lo que se sigue exigiendo es que lo diga del resto
    # que pasa de ese ruido.
    ("R2 · C2-11 · dice que el resto que pasa del ruido es suponer el borde recto",
     "ese resto es lo que deja fuera suponer el borde recto"),
    ("R2 · C2-14 · dice que «dentro» es la traspuesta de «contiene»",
     "su matriz es la traspuesta de la de «contiene»"),
    ("R2 · C2-14 · dice que la DE-9IM no es simétrica",
     "porque la de-9im no es simétrica"),
    ("R2 · C2-14 · dice de quién son las filas y las columnas",
     "las filas son de a y las columnas de b"),
    ("R2 · C2-06 · dice cómo se miden los radios del buffer",
     "cada radio se mide igual: sobre el elipsoide, del centro a cada vértice"),
    # --- Segunda pasada de la ronda 2 (R2_verificacion.md, 2026-12-07)
    ("R2 · V-01 · dice que quien gana depende del lado y no de la distancia",
     "quien gana depende del lado, no de la distancia"),
    ("R2 · V-01 · dice que no hay una distancia a partir de la cual convenga 9377",
     "no hay una distancia a partir de la cual convenga 9377"),
    ("R2 · V-01 · nombra la franja occidental donde la escala de 9377 vale 1",
     "la escala de área de 9377 vale exactamente 1"),
    ("R2 · V-02 · da el error de Monte Carlo de cada tasa simulada",
     "cada tasa simulada lleva un error de monte carlo"),
    ("R2 · V-02 · dice por qué no se nombra la localidad que más se aparta",
     "depende de la semilla de la simulación, y por eso no se nombra"),
    ("R2 · V-03 · dice que no hay mapa plano sin proyección",
     "no hay mapa plano sin proyección"),
    ("R2 · V-03 · nombra la equirrectangular",
     "equirrectangular"),
    ("R2 · V-11 · explica el círculo exterior de la azimutal",
     "el círculo exterior es el antípoda de bogotá"),
    ("R2 · V-12 · dice qué deja fuera el mapa del geohash",
     "no se dibujan"),
    # --- Ronda 3 de la mejora del capítulo (el arco, la notación y los paneles, el código que viaja;
    # 2026-12-08). Lo que cada arreglo dice ahora, con su tarea de `R3_encargo.md`.
    ("R3 · T3.1 · el módulo 1 hace de puente desde el capítulo 1",
     "es el paso que el capítulo 1 daba por hecho"),
    ("R3 · T3.1 · el módulo 1 define CRS, EPSG y georreferenciar",
     "las dos palabras del título"),
    ("R3 · T3.1 · el módulo 1 va en dos partes (D9: subtítulos, no renumerar)",
     "primera parte · qué es un sig"),
    ("R3 · T3.1 · la segunda parte del módulo 1",
     "segunda parte · sobre qué superficie se mide"),
    ("R3 · T3.1 · el módulo 9 da primero la forma de la localidad",
     "primer paso: la forma de la localidad explica una parte"),
    ("R3 · T3.1 · el módulo 9 baja después a la sede",
     "el segundo paso baja de la localidad a la sede"),
    ("R3 · T3.1 · el módulo 9 nombra las localidades que quedan fuera de las correlaciones",
     "quedan fuera por tener menos"),
    ("R3 · T3.1 · el módulo 10 va en tres partes (D9)",
     "segunda parte · cómo se relacionan dos geometrías"),
    ("R3 · T3.1 · el buffer tiene su parte y su párrafo antes del simulador",
     "tercera parte · el buffer"),
    ("R3 · T3.1 · el módulo 11 abre con una pregunta",
     "¿cómo se hace sin comparar todo con todo?"),
    ("R3 · T3.1 · el cierre vuelve a la tesis con la cifra de cada módulo",
     "lo que costó cada equivocación"),
    ("R3 · T3.1 · el cierre retoma EPSG:9377",
     "que sobre el área de colombia se queda a"),
    ("R3 · T3.2 · la razón de área exacta no puede bajar de k₀² (2.ª pasada, V-05: «exacta»)",
     "la razón exacta de una región no puede bajar de"),
    ("R3 · T3.2 · el panel de la transversa de Mercator mide su aproximación",
     "la aproximación se mide antes de usarla"),
    ("R3 · T3.2 · el panel de Φ(−d/σ) parte del ruido isótropo de la simulación",
     "ese error no prefiere ninguna dirección"),
    ("R3 · T3.2 · el panel DE-9IM lee la matriz por filas",
     "la cadena de nueve caracteres se lee por filas"),
    ("R3 · T3.2 · el panel DE-9IM separa el lado de la esquina",
     "separa uno de otro"),
    ("R3 · T3.2 · glosa el buffer",
     "zona de influencia"),
    ("R3 · T3.2 · dice por qué el buffer de 3857 sale pequeño y achatado (par:C2-36)",
     "un metro del mapa es menos de un metro del terreno"),
    ("R3 · T3.2 · dice que la razón GeoJSON/GeoPackage mezcla formato y CRS (par:C2-42)",
     "esa razón no mide solo el formato"),
    ("R3 · T3.3 · pyproj llega con geopandas (medido en un venv nuevo)",
     "que lo instala como dependencia, así que la orden de abajo suele responder que ya está"),
    ("R3 · T3.2 · sobre coordenadas proyectadas no interviene ni s2 ni lwgeom",
     "no interviene ninguna de las dos"),
    ("R3 · T3.3 · remite al entorno del capítulo 1 y añade lo suyo",
     "lo que este capítulo añade al entorno"),
    ("R3 · T3.3 · las notas de descarga llevan la frase de atribución del material",
     "son datos de terceros que se redistribuyen con atribución"),
    # --- Ronda 3, segunda pasada (verificación, `R3_verificacion.md`): lo que cada V-NN dice ahora.
    ("R3 · V-01 · Mollweide va sobre la esfera del radio del ecuador, la de Web Mercator",
     "sobre una esfera del radio del ecuador, la misma de web mercator"),
    ("R3 · V-01 · su escala de área contra el elipsoide es a²/(MN)",
     "su escala de área es la razón entre las dos superficies"),
    ("R3 · V-02 · el coste no detiene nada: a veces sin mensaje, a veces con un aviso que deja seguir",
     "con un aviso que deja seguir"),
    ("R3 · V-02 · el cierre separa las que avisan de las que no",
     "ninguna de esas equivocaciones detiene el guion. tres avisan"),
    ("R3 · V-02 · la fila de la coma da el coste silencioso",
     "filas perdidas al quitar los"),
    ("R3 · V-03 · las tasas extremas van redondeadas a su error de Monte Carlo",
     "redondeadas a lo que sostiene su error de monte carlo"),
    ("R3 · V-03 · el factor máx/mín va como rango de remuestreo",
     "remuestreando las réplicas, queda entre"),
    ("R3 · V-03 · las correlaciones declaran su error de Monte Carlo",
     "(spearman), con un error de monte carlo de"),
    ("R3 · V-03 · el estrato no sale monótono en ninguna remuestra",
     "remuestras sale monótono"),
    ("R3 · V-04 · el panel DE-9IM va celda a celda, en el orden de la cadena",
     "celda a celda y en el orden en que se lee la cadena"),
    ("R3 · V-05 · lo medido es un polígono de lados rectos, y se nota en la séptima cifra",
     "lo que se mide no es la región exacta sino un polígono de lados rectos"),
    ("R3 · V-06 · la regla del radio del buffer, con su excepción",
     "salvo en un crs geográfico con s2 encendido, donde sf lo toma en metros"),
    ("R3 · V-07 · la columna estacion es un número de orden",
     "no el código del ideam"),
    ("R3 · V-09 · la rejilla de hexágonos lo suaviza, sin citar a nadie",
     "una rejilla de hexágonos lo suaviza en parte"),
    ("R3 · V-10 · voz impersonal tras el quiz de trampas",
     "si alguna no ha salido"),
    ("R3 · V-11 · Φ(−d/σ) da la tasa esperada",
     "la tasa esperada de una localidad es la media"),
    ("R3 · V-12 · el grado de latitud sobre la esfera no varía",
     "no varía: mide lo mismo a cualquier latitud"),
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
    # --- Ronda 2 (las gráficas, 2026-12-07): las frases que prometían lo que la figura no
    # enseñaba, con su hallazgo de `graficas.md`.
    ("R2 · el simulador no enseñaba «las dos cosas a la vez» (gra:C2-08)",
     r"cosas\s+se\s+ven\s+a\s+la\s+vez\s+en\s+el\s+simulador"),
    ("R2 · no «recorría las tres medidas sobre los municipios» (gra:C2-05)", r"recorrer\s+las\s+tres\s+medidas"),
    ("R2 · los puntos no son las posiciones que quedan (gra:C2-09)",
     r"los\s+puntos\s+son\s+las\s+posiciones\s+que\s+quedan"),
    ("R2 · el simulador ya no recorre solo cinco relaciones (gra:C2-14)",
     r"recorre\s+las\s+cinco\s+relaciones\s+canónicas\s*\.|cinco\s+relaciones\s+canónicas\s+y\s+su\s+matriz"),
    ("R2 · el buffer no se pide «en tres sistemas» (gra:C2-06)", r"pedido\s+en\s+tres\s+sistemas"),
    ("R2 · el simulador no mide «las tres áreas» (gra:C2-06)", r"tres\s+áreas\s+se\s+miden\s+igual"),
    # --- Segunda pasada de la ronda 2 (R2_verificacion.md, 2026-12-07)
    ("R2 · V-01 · no hay un cruce «una banda antes» de donde acaba la tabla",
     r"el\s+cruce\s+no\s+está\s+donde\s+acaba|una\s+banda\s+antes"),
    ("R2 · V-01 · no hay una banda donde «está el cruce»", r"el\s+cruce\s+está\s+en\s+la\s+banda"),
    ("R2 · V-02 · la localidad que más se aparta depende de la semilla",
     r"la\s+que\s+más\s+se\s+aparta\s+es"),
    ("R2 · V-02 · r no lleva cuatro decimales que la simulación no tiene", r"sube\s+a\s+0\.99\d\d"),
    ("R2 · V-03 · el mundo en lon/lat no está «sin proyectar»",
     r"(?:el\s+mundo|mundo)\s+sin\s+proyectar|sin\s+proyectar,\s+la\s+longitud"),
    ("R2 · V-08 · Sumapaz no «ocupaba» el lienzo: no hubo versión anterior para el estudiante",
     r"ocupaba\s+casi\s+todo\s+el\s+lienzo"),
    ("R2 · V-09 · la frontera no se escribe B(B)", r"b\(b\)|b\(a\)"),
    # --- Ronda 3 (2026-12-08): la crónica de producción que el estudiante leía (T3.4) y lo que la
    # notación y el arco retiraron (T3.1, T3.2). Una entrada por frase retirada.
    ("R3 · T3.4 · «la Fase 0 de este curso»", r"fase\s+0"),
    ("R3 · T3.4 · «el generador» de la prosa del módulo 3", r"el\s+generador\s+lo\s+exige|lo\s+comprueba\s+el\s+generador"),
    ("R3 · T3.4 · «el plan del curso permite uno por capítulo»", r"plan\s+del\s+curso\s+permite"),
    ("R3 · T3.4 · «calculados en R por precalculo/genera_soluciones.R»", r"calculados\s+en\s+r\s+por"),
    ("R3 · T3.4 · «entre 0.38 y 0.72»", r"0\.38\s+y\s+0\.72"),
    ("R3 · T3.4 · el syllabus y «el error número uno de los modelos de lenguaje»",
     r"el\s+syllabus\s+del\s+curso|error\s+número\s+uno\s+que\s+cometen"),
    ("R3 · T3.4 · «en cada respuesta de un modelo de lenguaje»", r"respuesta\s+de\s+un\s+modelo\s+de\s+lenguaje"),
    ("R3 · T3.4 · «es la que descubrió que la referencia de área…»", r"descubrió\s+que\s+la\s+referencia"),
    ("R3 · T3.4 · «nuestro dato bueno»", r"nuestro\s+dato"),
    ("R3 · T3.4 · «la fuente del MEN que el curso descartó»", r"que\s+el\s+curso\s+descartó"),
    ("R3 · T3.4 · «son cinco y no cuatro porque…»", r"son\s+cinco\s+y\s+no\s+cuatro"),
    ("R3 · T3.4 · «lo que confirma de paso que la referencia de área es la correcta»",
     r"confirma\s+de\s+paso"),
    ("R3 · T3.1 · «cincuenta veces más» estaba escrito a mano (la razón es la del JSON)", r"cincuenta\s+veces"),
    ("R3 · T3.1 · «podríamos cerrar el módulo… y quedarnos tranquilos» (voz impersonal)", r"quedarnos\s+tranquilos"),
    ("R3 · T3.1 · tuteo retirado del módulo 7", r"seguirás\s+recibiéndolos|en\s+tu\s+proyecto"),
    ("R3 · T3.1 · tuteo retirado del cierre", r"ya\s+sabes\s+poner|que\s+ya\s+tienes\s+en\s+el\s+curso"),
    ("R3 · T3.1 · tuteo retirado de la lectura del ejercicio 1", r"fíjate\s+en\s+3857"),
    ("R3 · T3.2 · k sin subíndice para el factor de escala de 9377", r"\\\(k\s*=\s*0\{\.\}9992|escala\s+k\s*=\s*0\.9992|con\s+k\s*=\s*0\.9992"),
    ("R3 · T3.2 · «s = a²» con a como escala lineal (a es el semieje)", r"s\s*=\s*a²|meridiano\s+central\s+a\s*=\s*k"),
    ("R3 · T3.3 · ningún bloque lee lo que no viaja", r"datos/procesado/|precalculo/salidas/|carga_municipios\(\)\["),
    # --- Ronda 3, segunda pasada (verificación): una entrada por frase retirada.
    ("R3 · V-01 · Mollweide no es «la diferencia entre la esfera y el elipsoide del módulo 6»",
     r"esfera\s+y\s+el\s+elipsoide\s+del\s+módulo\s+6|proj\s+la\s+calcula\s+sobre\s+una\s+esfera,"),
    ("R3 · V-02 · «ese coste casi nunca llega con un mensaje»", r"casi\s+nunca\s+llega\s+con\s+un\s+mensaje"),
    ("R3 · V-02 · la fila de la coma daba el coste ruidoso", r"<code>na</code>\s+en\s+\d+\s+longitudes"),
    ("R3 · V-03 · las correlaciones del primer paso sin redondear a su error",
     r"correlaciona\s+<strong>0\.\d{2,}|primer\s+paso\s+daba\s+0\.\d{2,}"),
    ("R3 · V-03 · el factor máx/mín de las localidades con decimales",
     r"un\s+factor\s+de\s+(?:<strong>)?\d+\.\d+(?:</strong>)?\.\s+<strong>el\s+mismo\s+error"),
    ("R3 · V-03 · las tasas extremas sin redondear en la tabla de costes", r"hasta\s+\d+\.\d{2}\s+%\s+en"),
    ("R3 · V-03 · el JavaScript publica r y las tasas extremas sin sus decimales de Monte Carlo",
     r"n5\((?:datos_cap2\.posicional|p)\.sesgo\.(?:corr_pearson|tasa_min_pct|tasa_max_pct)\)"),
    ("R3 · V-05 · «ninguna razón de área puede bajar de k₀²»", r"ninguna\s+razón\s+de\s+área\s+puede"),
    ("R3 · V-06 · el radio del buffer como regla sin excepción",
     r"unidades\s+del\s+crs\s+de\s+la\s+geometría\.\s+ahí"),
    ("R3 · V-07 · la columna estacion no es «el código»", r"el\s+código,\s+la\s+longitud"),
    ("R3 · V-08 · los tamaños en una sola unidad, MB decimal", r"bytes\s*/\s*1024"),
    ("R3 · V-09 · H3 «anidadas por niveles», sin fuente", r"anidadas\s+por\s+niveles|existen\s+para\s+mitigar"),
    ("R3 · V-10 · tuteo tras el quiz de trampas", r"se\s+te\s+ha\s+resistido"),
    ("R3 · V-11 · Φ(−d/σ) no da «la tasa» sino la esperada", r"la\s+tasa\s+de\s+una\s+localidad\s+es\s+la\s+media"),
    ("R3 · V-12 · «varía 0.00000000 m»", r"varía\s+0\.0000"),
    # --- R4 · T4.2, las fuentes (2026-12-09). Lo que la lectura del corpus tumbó: frases que
    # ninguna fuente leída sostiene, o que la fuente dice de otra manera. Cada una con su
    # inyección en prueba_texto.py; la redacción nueva está en R4_fase2_estado.md.
    ("R4 · A-001 · «la definición de manual», sin manual leído", r"definición\s+de\s+manual"),
    # R4, fase 3: anclada a la frase retirada; «sin traducción» a secas cazaba usos legítimos.
    ("R4 · A-006 · la capa no se abre «sin traducción»: comparten GDAL", r"se\s+abre\s+sin\s+traducción"),
    ("R4 · A-008 · «los mismos motores que usa QGIS», sin pasaje", r"mismos\s+motores\s+que\s+usa\s+qgis"),
    ("R4 · A-015 · la geodesia esférica no «lo pide todo el rato»", r"lo\s+pide\s+todo\s+el\s+rato"),
    ("R4 · A-017 · Bogotá 1975 «durante décadas», sin fecha leída", r"usó\s+durante\s+décadas"),
    ("R4 · A-026 · «el teorema de Tissot»: Tissot no enunció esa imposibilidad", r"teorema\s+de\s+tissot"),
    # R4, fase 3. La etiqueta anterior decía que el meridiano de 3116 «no es el del observatorio», y
    # es falso: el origen de 3116 es el observatorio de Bogotá expresado en MAGNA-SIRGAS (lo midió la
    # verificación general de la ronda 4). La guarda se queda por otra razón, que es la verdadera:
    # ninguna fuente leída lo dice (el registro nombra la zona, no el observatorio) y ninguna
    # cuenta de R lo respalda. Si un día R lo mide, la guarda se retira con la frase nueva.
    ("R4 · A-031 · «3116 lo pone en el observatorio»: ninguna fuente leída lo dice ni R lo mide",
     r"lo\s+pone\s+en\s+el\s+observatorio"),
    ("R4 · A-048 · el shapefile «desde 1998», fecha de un libro blanco sin ejemplar", r"desde\s+1998"),
    ("R4 · A-048 · las listas de limitaciones «de memoria», sin pasaje",
     r"repiten\s+de\s+memoria|lista\s+de\s+memoria"),
    # R4, fase 3: «la otra media», a secas, cazaba la media estadística de un curso de estadística.
    ("R4 · A-057 · «media informática» y «la otra media», sin pasaje",
     r"media\s+informática|la\s+otra\s+media\s+(?:la|las)\s+escribe"),
    ("R4 · A-061 · «casi ningún dato espacial nace con coordenadas»", r"casi\s+ningún\s+dato\s+espacial"),
    ("R4 · A-062 · el ruido gaussiano no es «como se comporta de verdad» un geocodificador",
     r"se\s+comporta\s+de\s+verdad"),
    ("R4 · A-117 · «muchas fuentes» redondean: el capítulo documenta una", r"muchas\s+fuentes\s+al\s+publicar"),
    ("R4 · A-118 · lo que «cualquier geocodificador anunciaría»", r"cualquier\s+geocodificador\s+anunciaría"),
    ("R4 · A-066 · «casi todas las ciudades», medido solo en Bogotá",
     r"casi\s+todas\s+las\s+ciudades|casi\s+toda\s+ciudad"),
    ("R4 · A-070 · la DE-9IM no es «el estándar de la OGC» según la fuente leída",
     # R4, fase 3: también sin «de la» («el estándar OGC responde»)
     r"estándar\s+(?:de\s+la\s+)?(?:<strong>)?ogc(?:</strong>)?\s+responde"
     r"|la\s+del\s+estándar\s+(?:de\s+la\s+)?(?:<strong>)?ogc"),
    ("R4 · A-078 · el precio del geohash no es «la razón de que existan» otros esquemas",
     r"la\s+razón\s+de\s+que\s+existan"),
    ("R4 · A-094 · «muy raramente», una frecuencia sin medir", r"muy\s+raramente"),
    # --- R4, fase 3 (verificación de citas): lo que ninguna fuente leída da.
    ("R4 · c2-m1-02 · «ISO 19125»: número de norma no leído en ninguna fuente (Pebesma §3.1 cita «ISO 2004»)",
     r"iso\W{0,12}19125"),
]


# R4 · T4.2 (2026-12-09). Snyder se nombraba a mano en el recuadro de fuentes del módulo 12
# («Snyder (1987), pp. 20-24»), y `fuentes()` lo buscaba en la prosa. Desde la ronda 4 las
# citas las escribe genera_referencias.py dentro de <cite class="cita">, que la prosa del
# auditor retira a propósito. La guarda no se afloja: ahora exige más, una <cite> de la obra
# con su texto generado, y en el recuadro del módulo 12 la narrativa con sus páginas.
CITAS_GENERADAS = [
    ("snyder1987map", "Snyder", "pp. 20–24"),
]


def citas_generadas(a: Auditor) -> None:
    print("\n=== Las obras que el capítulo cita, con su <cite> generada ===")
    for clave, apellido, loc in CITAS_GENERADAS:
        dentro = re.findall(r'<cite class="cita" data-ref="' + re.escape(clave) + r'"([^>]*)>(.*?)</cite>',
                            a.doc, re.S)
        a.exige(any(apellido in txt for _, txt in dentro),
                f"cita a {apellido.lower()} (una <cite> de {clave} con su texto generado)",
                f"{len(dentro)} <cite> de {clave}")
        a.exige(any(f'data-loc="{loc}"' in at and 'data-modo="narrativa"' in at for at, _ in dentro),
                f"{apellido}, {loc}, como narrativa en las fuentes del módulo 12")


def _normaliza_prohibidas(doc: str) -> str:
    """R4, fase 3. Las PROHIBIDAS leen el HTML crudo, y dos disfraces se les escapaban: un espacio
    duro (`&nbsp;`, `&#160;` o el carácter U+00A0) entre dos palabras, que `\\s` no casa como
    entidad, y una frase partida en dos literales del JavaScript del quiz ('Muy ' + 'raramente').
    Se quitan los dos antes de buscar; el resto del auditor sigue leyendo el documento tal cual."""
    doc = re.sub(r"&nbsp;|&#160;|&#xa0;|\u00a0", " ", doc)
    return re.sub(r"(['\"])\s*\+\s*\1", "", doc)


def prohibidas(a: Auditor) -> None:
    print("\n=== Lo que el capítulo no puede volver a decir ============")
    doc = _normaliza_prohibidas(a.doc.lower())
    for que, patron in PROHIBIDAS:
        m = re.search(patron, doc)
        a.exige(m is None, que,
                "" if m is None else "aparece: «"
                + doc[max(0, m.start() - 30):m.end() + 20].replace("\n", " ") + "»")

def primer_paso(a: Auditor) -> None:
    """R3, segunda pasada (V-03): las cifras del primer paso del módulo 9 van redondeadas a lo que
    sostiene su error de Monte Carlo, y con tan pocos decimales el índice de cifras ya no distingue
    un 12 de un 11 (cualquier otra cifra del JSON redondea a uno de los dos). Por eso aquí se
    rehacen desde el JSON, con los decimales que publica `sesgo.mc`, y se exigen en su frase."""
    print("\n=== El primer paso del módulo 9, con su error de Monte Carlo ===")
    D = json.loads((pathlib.Path(__file__).resolve().parent / "salidas" / "cap2_datos.json")
                   .read_text(encoding="utf-8"))
    sg, pe = D["posicional"]["sesgo"], D["posicional"]["por_estrato"]
    mc = sg["mc"]
    f = lambda x, d: f"{float(x):.{d}f}"
    et = [f(x, mc["dec_estrato"]) + " %" for x in pe["pct"]]
    frases = [
        ("las tasas extremas, con sus decimales de Monte Carlo",
         f"va de {f(sg['tasa_min_pct'], mc['dec_tasa_min'])} % en {sg['mejor']} a "
         f"{f(sg['tasa_max_pct'], mc['dec_tasa_max'])} % en {sg['peor']}, redondeadas"),
        ("el rango del factor máx/mín",
         f"queda entre {f(mc['factor_rango'][0], 0)} y {f(mc['factor_rango'][1], 0)} en el 95 %"),
        ("las dos correlaciones y su error de Monte Carlo",
         f"correlaciona {f(sg['corr_pearson'], mc['dec_corr'])} (pearson) y "
         f"{f(sg['corr_spearman'], mc['dec_corr'])} (spearman), con un error de monte carlo de "
         f"{f(mc['emc_corr_pearson'], 3)} y {f(mc['emc_corr_spearman'], 3)}"),
        ("las tasas del estrato, del 1 al 6",
         "las tasas son " + ", ".join(et[:-1]) + " y " + et[-1] + f", y en ninguna de las {mc['n_remuestras']}"),
        ("la tasa máxima en la tabla de costes del módulo 12",
         f"hasta {f(sg['tasa_max_pct'], mc['dec_tasa_max'])} % en {sg['peor']}"),
        ("el primer paso, en el panel de Φ(−d/σ)",
         f"el primer paso daba {f(sg['corr_pearson'], mc['dec_corr'])} y este pasa de"),
    ]
    for que, frase in frases:
        a.exige(frase.lower() in a.texto_plano, "primer paso: " + que, frase)
    a.exige(mc["pct_estrato_monotono"] == 0, "primer paso: «en ninguna remuestra sale monótono» es cierto",
            f"{mc['pct_estrato_monotono']} %")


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
        # R2 de la mejora (2026-12-07): la retícula, el borde y la séptima vista
        # del mundo y la malla del redondeo la llevan a 199.1 KB; el techo sube a
        # 205, otra vez el mismo que `audita_cap2.py`.
        # QUÉ MIDE (V-13): `json.dumps` de cada mapa incrustado, con los espacios de Python,
        # como `audita_cap2.py`, y no el archivo compacto que mide R (PRESUPUESTO_MAPAS_KB). Tras
        # la segunda pasada da 200.3 KB: 205 queda a +2.3 %, y no se sube.
        presupuesto_geomapa_kb=205.0,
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
    citas_generadas(a)
    a.afirmaciones(AFIRMACIONES)
    prohibidas(a)
    primer_paso(a)
    a.accesibilidad()
    a.geomapas()
    a.decimales_con_punto(DECIMALES_CON_COMA)
    a.formulas_escapadas()
    a.codificacion()
    a.enlaces()
    a.coherencia(CADENAS, ORDENES)
    a.peso(TOPE_CAP2_KB)
    return a.cierre()


if __name__ == "__main__":
    sys.exit(main())
