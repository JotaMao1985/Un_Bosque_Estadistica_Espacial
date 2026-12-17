#!/usr/bin/env python3
"""
audita_texto_cap3.py — auditor de prosa del capítulo 3

Material de Estadística Espacial 2026-II (20929). T2.6.

Copiado de `audita_texto_cap1.py`, que es el molde. Toda la maquinaria vive
en `audita_texto_base.py` y aquí solo se declara **qué** comprobar, no
**cómo**.

Qué comprueba, por encima:

  · que **toda cifra de la prosa** esté en `cap3_datos.json` o en
    `cap3_soluciones.json`;
  · que el capítulo cubra los temas que el §6 del plan le asigna;
  · que cite sus fuentes y sostenga las afirmaciones que tiene que hacer;
  · accesibilidad del marcado, los `.geomapa` y su presupuesto;
  · que la codificación no se haya roto (las tildes son el canario);
  · que los enlaces relativos existan.

EL PRESUPUESTO DE ESTE CAPÍTULO ES 200 KB DE GEOMETRÍA, NO 120, y es una
desviación declarada (A.14 del plan): 1 122 municipios no bajan de 12 547
vértices con ninguna tolerancia, porque el suelo de `ms_simplify` con
`keep_shapes = TRUE` es estructural. Los capítulos 1 y 2 nunca lo tocaron
porque usan la capa departamental, de 33 rasgos.

EL TOPE DE PESO ES 720 KB, no los 700 de la casa, y la cuenta va escrita
porque no es una marca de agua levantada bajo presión. Fue 700 hasta que el
tablero del gerrymandering (módulo 9) se fusionó con la plantilla de los PR
#13 y #14 (2026-10-07):

  · el documento pesa **703 KB**: 680 tenía el 2026-09-30; reensamblarlo
    con la plantilla de los PR #13 y #14 le añadió 14 (el componente del
    simulacro y los bloques de colores forzados y papel), y el tablero, con
    su prosa y la tabla de distritos, 9 más. Con 700 el capítulo no cabía;
  · la cota que ata esta comprobación a su arnés es **por encima del
    tamaño del documento y por debajo de ese tamaño + 312 KB**, porque
    `prueba_texto.py` la tumba inyectando 320 000 bytes de comentario:
    703 < 720 < 1015;
  · 720 deja **17 KB de margen**, el tope del capítulo 6: sitio para una
    corrección y muy poco para un ensamblado desbocado.

SUBIÓ A 770 KB el 2026-10-27, cuando los simuladores empezaron a dibujar lo
que sus pies prometían (los nueve desajustes de pies y mandos de la tercera
revisión del capítulo 5, llevados a los caps. 2, 3, 4 y 6):

  · el documento pesa **750 KB**: 717 tenía con los lienzos descritos (PR #37);
    **18 de la nube municipal y la departamental** del módulo 10 (1 114 + 33
    puntos con su nivel, su puntaje y su n: la falacia ecológica se ve, no se
    lee en una r), 2 de las 35 configuraciones del módulo 1 (el deslizador de
    k que el pie prometía) y 13 de JS, prosa y descripciones;
  · la cota con el arnés sigue siendo la misma: 750 < 770 < 1062;
  · 770 deja **20 KB de margen**, el mismo orden que antes. El criterio de la
    casa es que el peso nunca es razón para recortar explicación: lo que ha
    crecido es lo que el capítulo enseña.

SUBIÓ A 800 KB el 2026-11-02, cuando cada mapa ganó «Describir el mapa» —lo
que se ve en él, para quien no lo ve: dónde cae la clase más oscura de cada
esquema, qué departamentos encoge cada cartograma—:

  · el documento pesa **766 KB**: 750 tenía; **3.4 del motor** del `.geomapa`
    en la plantilla (la descripción en dos nodos), **5.9 de los hechos que R
    publica** en `visto` para sostener las frases (viajan dentro de
    `DATOS_CAP3`, como todo el JSON de cifras) y **7 de las veinte
    descripciones**: cinco esquemas en Carolina del Norte, cinco en la
    deserción, dos capas, tres superposiciones y cinco mapas fijos;
  · la cota con el arnés: 766 < 800 < 1078;
  · 800 deja **34 KB de margen**. Es explicación, y el peso vuelve a ceder.

SUBIÓ A 900 KB el 2026-11-17, con las reglas compartidas de las gráficas en la plantilla
(R2, T2.1: la fusión profunda de `crearGraficoLinea`, la leyenda al pie y la letra de la casa en
todos los gráficos, el suelo de la letra de los rótulos y el color de las marcas del `.geomapa`).
El documento no cambió una palabra y se pasaba del tope de 800:

  · pesa **803 KB**: 766 de antes y **37 de la plantilla**, casi todo comentario
    —por qué cada regla, que es lo que evita que se deshaga—;
  · la cota con el arnés: 803 < 900 < 1115;
  · 900 deja **97 KB de margen**, y es a propósito más que otras veces. El criterio lo
    fijó Javier: el peso nunca recorta explicación, y el tope se sube de una vez hasta donde el
    arnés sigue mordiendo, no de 20 en 20. Quedan rondas de mejora sobre esta misma plantilla.

SUBIÓ A 1 300 KB el 2026-12-17, con la ronda 2 de las gráficas del capítulo (R2, T2.1–T2.3).
El documento pasó de 891.5 KB (los 900 de entonces ya no lo dejaban respirar: con la primera parte de la
plantilla ya iba en 899.9) a 1 026.2:

  · **14.8 son de la plantilla**, que llega por igual a los doce documentos que la comparten: la leyenda
    numérica con su caja de «sin dato» y los miles, la capa categórica, el fondo neutro, los nombres y la
    leyenda de tamaños de las superposiciones, el conmutador de daltonismo, los recuadros de hallazgo, la
    columna de rótulos fija de las tablas anchas;
  · **120 son de las figuras del capítulo**: el embudo, la matriz de discordancia, las tiras de color, el
    mapa de Carolina del Norte con sus tres capas y la partición de Python, los de las zonificaciones, el
    histograma común y las dos descomposiciones, con la descripción de cada uno y la tabla de respaldo de
    cada capa nueva (los datos que R publica para ellas, dentro de `DATOS_CAP3` y de los mapas, son el resto);
  · la cota con el arnés: 1 026.2 + 312 = 1 338 > 1 300 > 1 026.2. El defecto «el capítulo se pasa de su
    propio tope» sigue mordiendo: un comentario de 320 000 caracteres lo saca de los 1 300;
  · 1 300 deja **274 KB de margen**. Es explicación, y el peso vuelve a ceder: el criterio es el de las
    otras rondas (Javier: el peso nunca recorta explicación, y el tope se sube de una vez hasta donde el
    arnés sigue mordiendo, no de 20 en 20).

Uso:  python3 precalculo/audita_texto_cap3.py
Devuelve 1 si algo falla.
"""
from __future__ import annotations

import re
import sys

from audita_texto_base import Auditor

# El tope de peso de ESTE capítulo. La aritmética, en el encabezado.
TOPE_CAP3_KB = 1300.0

# Cifras que NO son resultados: identificadores, años, códigos y versiones.
ESTRUCTURALES = {
    "20929",                                   # el código de la asignatura
    "2026", "2025", "2024", "2023", "2022", "2021", "2020", "2019", "2018",
    "2016", "2015", "2013", "2011", "2010",
    "1996", "1985", "1976", "1974", "1978", "1950", "1940", "1935",
    # Códigos EPSG y versiones de paquete que el capítulo nombra
    "4326", "3116", "9377", "32119",
    "4.2", "4.0.2", "1.0.22", "0.4.11", "0.3.0", "2.1.2", "1.4.2",
    # Números pequeños de estructura (módulos, k, número de familias…)
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12",
    "13", "20", "25", "30", "33", "50", "60", "100", "120", "200",
    "300", "400", "700", "1000",
    "8", "5",                                  # el 8 % de daltonismo, k = 5
    "4.0",                                     # CC BY 4.0
    # El DOI y el volumen de la referencia de Lum & Isaac
    "1740", "9713", "00960", "13",
    "2009", "1993",   # Machado et al. y ColorBrewer
}

# El temario que el §6 del plan le asigna al capítulo 3. Tokens largos a
# propósito: buscar «color» daría OK dentro de cualquier cosa.
DEBE_CUBRIR = [
    ("las decisiones que hay dentro de un coropleto", "coropleto"),
    ("conteos frente a tasas", "conteo"),
    ("que el mapa de conteos es el de la población", "dónde hay gente"),
    ("los intervalos iguales", "intervalos iguales"),
    ("los cuantiles", "cuantiles"),
    ("Fisher-Jenks", "fisher-jenks"),
    ("la desviación estándar como esquema", "desviación estándar"),
    ("head/tails", "head/tails"),
    ("la discrepancia de clasificación entre R y Python", "mapclassify"),
    ("el lado cerrado del intervalo", "lado cerrado"),
    ("cuántas unidades cambian de clase", "cambian de clase"),
    ("las paletas secuenciales", "secuencial"),
    ("las divergentes", "divergente"),
    ("las cualitativas", "cualitativ"),
    ("el daltonismo", "daltonismo"),
    ("la luminosidad como salvavidas", "luminosidad"),
    ("la gramática de tmap", "tmap"),
    ("los símbolos proporcionales", "símbolos proporcionales"),
    ("el dot density", "dot density"),
    ("el hexbin", "hexbin"),
    ("los cartogramas", "cartograma"),
    ("el MAUP", "maup"),
    ("el efecto escala", "efecto escala"),
    ("el efecto zonificación", "zonificación"),
    ("el gerrymandering", "gerrymandering"),
    ("la falacia ecológica", "falacia ecológica"),
    ("Robinson", "robinson"),
    ("la estratificación socioeconómica", "estratificación"),
    ("el redlining", "redlining"),
    ("la vigilancia predictiva", "predictiva"),
]

# Tokens largos: «men» daría OK dentro de «momento».
FUENTES = [
    "robinson", "olson", "dorling", "dougenik", "machado",
    "icfes", "saber 11", "holc", "lum", "brewer",
]

# Las afirmaciones que este capítulo TIENE que hacer. Si una desaparece en
# una reescritura, el capítulo deja de decir lo que el plan le encarga y
# nadie se entera: el HTML seguiría siendo válido y la consola limpia.
AFIRMACIONES = [
    ("dice que elegir el mapa es una decisión de modelado",
     "decisión de modelado"),
    # Hasta el 2026-10-27 se exigía que «una clase puede quedarse vacía sin avisar», que era falso:
    # las siete configuraciones de Head/tails no tienen ninguna clase vacía, salen con dos. Lo que
    # se exige ahora es lo que pasa de verdad, y que se niegue lo otro.
    ("advierte de que el esquema no siempre da las k clases pedidas",
     "el mapa no sale con las k clases que se pidieron"),
    ("dice que ninguna configuración deja una clase vacía",
     "clases vacías, en cambio, no deja ninguna"),
    ("advierte de que pedir k = 5 sobre SID74 no da cinco clases",
     "pedir 5 clases no las garantiza"),
    ("dice que el simulador de la falacia dibuja las tres escalas",
     "los mismos estudiantes a tres escalas y sobre los mismos ejes"),
    ("dice que el simulador de la zonificación marca el trazado real",
     "con el trazado departamental real marcado"),
    ("dice que el mapa de conteos es el de la población",
     "dónde hay gente"),
    # R1 (2026-12-14): se exigía «su propio problema», y la frase que lo contaba decía que los extremos
    # «los ocupan unidades con muy pocos datos», que arriba es falso.
    ("nombra el problema de los números pequeños",
     "el de los números pequeños"),
    ("dice que a los municipios de puntaje más bajo tampoco los pone ahí el ruido",
     "pero tampoco ahí los pone el ruido"),
    ("pide la tasa con algo que controle el tamaño",
     "la tasa con algo que controle el tamaño"),
    ("dice que la rho entre tamaño y puntaje no se distingue de cero",
     "no se distingue de cero"),
    ("dice que la deserción viene sin el denominador, y que el capítulo 7 vuelve a ello",
     "qué deja de poder afirmarse por esa falta"),
    ("atribuye las particiones repetidas a los dos esquemas que no respetan k",
     "las repeticiones tienen dueño"),
    ("dice que el lado cerrado es cosa del paquete y no del lenguaje",
     "es cosa del paquete y no del lenguaje"),
    ("dice que head/tails y desviación estándar son otro algoritmo en cada paquete",
     "no basta con cambiar el lado: son otro algoritmo"),
    ("deja a head/tails fuera de la matriz, y dice por qué",
     "head/tails queda fuera de la cuenta"),
    ("dice que el contiguo se estanca por una opción del paquete",
     "es una opción del paquete"),
    ("dice que una correlación de casi 1 no es proporcionalidad",
     "todavía no es proporcionalidad"),
    ("dice que tmap, ggplot2 y GeoPandas no obligan a declarar el esquema",
     "ninguno de los tres obliga a declarar el esquema"),
    ("distingue caer más de quedar más abajo",
     "caer más no es quedar más abajo"),
    ("da las dos escaleras, con pesos y sin ellos",
     "dos escaleras con los mismos datos"),
    ("dice que el ponderador no es lo que separa a las dos familias",
     "el ponderador no es lo que separa a las dos familias"),
    ("compara los extremos del recorrido con el número de sorteos",
     "los dos extremos crecen con el número de sorteos"),
    ("nombra la causa de la discrepancia R/Python",
     "lado cerrado del intervalo"),
    ("dice que Fisher-Jenks sí coincide",
     "coincide exactamente"),
    ("declara que el esquema y el k son parte del resultado",
     "parte del resultado"),
    # Hasta el 2026-09-24 era «recorrido de luminosidad», y la tabla lo
    # desmentía: RdYlGn recorre tanta L* como una secuencial y se hunde. Lo
    # que salva es recorrerla en un solo sentido.
    ("dice qué salva a una paleta bajo daltonismo",
     "en un único sentido"),
    ("dice que la medida compara todas las clases, no solo las vecinas",
     "no solo las vecinas"),
    ("explica por qué se hunde una divergente rojo-verde",
     "solo se distinguen por el matiz"),
    # R1: se exigía «no corren», y el código de tmap 3 corre en tmap 4.2 con avisos.
    ("dice que el código de tmap 3 todavía se ejecuta, con avisos",
     "todavía se ejecuta"),
    ("dice que el área del símbolo, no el radio, es proporcional al valor",
     "no el radio"),
    ("declara que el dot density depende de la semilla",
     "depende de la semilla"),
    ("dice que destruir la variación de dentro no basta para subir r",
     "es verdad, y no basta"),
    ("explica el efecto escala por cómo está repartida la covarianza",
     "la covarianza está más concentrada entre municipios"),
    # Con 30 particiones el capítulo leyó en ruido una cima y un bache.
    ("distingue el error de la media de la dispersión entre particiones",
     "no baja por repetir más"),
    ("dice que el bache de la curva corta es ruido",
     "se traga el bache entero"),
    ("dice que con pocas zonas decide el trazado, no el número",
     "hasta el signo depende de por dónde pasen las fronteras"),
    ("dice que la partición real es una más de las contiguas",
     "es una más"),
    # 2026-10-02 (auditoría de las cinco animaciones): el percentil de Colombia sale de un muestreador de crecimiento,
    # el mismo que el final del módulo enseña a no tomar por «todos los trazados». La advertencia tiene que estar.
    ("dice que el percentil de Colombia es respecto de un muestreador, no de todos los trazados",
     "ese percentil es respecto de un muestreador"),
    # Las zonas de Colombia se construyen con contigüidad de reina (`poly2nb(queen = TRUE)`: 87 pares de municipios
    # solo se tocan en una esquina) y la única definición del módulo era la de la rejilla, que es de torre.
    ("define la contigüidad de las zonas de Colombia: de reina, basta un punto de frontera",
     "comparten aunque sea un punto de frontera"),
    ("dice que la rejilla usa la contigüidad de torre y los municipios la de reina",
     "la contigüidad de torre del capítulo 6"),
    # Verificación de la R1 (2026-12-15): aquí se exigía «porque no tocan la relación que ya había», que es falsa
    # para las cifras que el módulo publica. Lo que se exige ahora es la comparación y sus tres cuentas.
    ("compara las dos familias por la covarianza que queda en proporción a las varianzas",
     "menos covarianza, en proporción a las dos varianzas"),
    ("dice que la tabla de partes describe la diferencia y no demuestra su causa",
     "no demuestra su causa"),
    ("separa las tres cuentas: cada zona una vez, por estudiantes y por municipios",
     "tres cuentas que no son la misma"),
    ("dice que con pesos la media al azar depende de cuántas zonas se hagan",
     "depende de cuántas zonas se hagan"),
    ("explica por qué al azar las tres partes son iguales con estudiantes y no con municipios ponderados",
     "porque se repartían estudiantes, que cuentan todos igual"),
    ("declara que el ponderador es parte del trazado",
     "parte del trazado"),
    # 2026-10-01: el módulo publicaba las frecuencias de un muestreador (15 409 trazados válidos de 200 000
    # intentos, 1.82 / 65.97 / 32.21 %) como si fueran las del problema. Ahora se enumeran los 4 006 y se dice.
    ("declara que los trazados del gerrymandering se enumeran todos y no se sortean",
     "se enumeran, no se sortean"),
    ("dice que los porcentajes del gerrymandering cuentan trazados y no son probabilidades",
     "no probabilidades"),
    # Los 4 006 valen solo si dos casillas son vecinas cuando COMPARTEN UN LADO: con la esquina como vecindad son
    # muchas más y A llega a sacar 5 escaños. La definición tiene que estar escrita.
    ("define «contiguo» en la rejilla del gerrymandering: casillas que comparten un lado",
     "comparten un lado"),
    # Y los 4 006 son trazados SIN etiquetas: numerando los distritos serían 4 006 × 120 = 480 720.
    ("dice que renumerar los distritos no da otro trazado",
     "numerados de otra forma es el mismo trazado"),
    ("dice que una correlación ecológica no habla de personas",
     "no como afirmación sobre personas"),
    ("declara cuántos municipios hay que quitar para que el estrato correlacione",
     "para pasar de una a otra hay que dejar fuera"),
    ("dice quién falta del mapa",
     "no salen en el mapa"),
    ("nombra la obligación de declarar la unidad y el esquema",
     "decir quién falta"),
    ("remite el MAUP al capítulo 4",
     "tamaño del cuadrante"),
    # R2 (2026-12-17): lo que las figuras nuevas obligan a decir.
    ("dice cuántos municipios caen fuera de la banda del embudo, por los dos lados",
     "caen fuera de la banda"),
    ("explica qué forma tendría el embudo si el tamaño solo sumara ruido",
     "formarían un embudo alrededor de la media"),
    ("dice que con la tasa no hay empates en los cortes y R y Python coinciden",
     "ningún condado empata en un corte"),
    ("dice que 39 de 100 condados cambian de clase entre R y Python con dos mapas rotulados igual",
     "los dos mapas se rotulan igual"),
    ("dice que el conteo de muertes súbitas es otra vez un mapa de dónde nacen niños",
     "es otra vez un mapa de dónde nacen niños"),
    ("dice que el código de tmap, ggplot2 y GeoPandas dibuja casi el mismo coropleto, no el mismo",
     "casi el mismo coropleto"),
    ("dice que la divergente inventa un centro y se hunde bajo la deuteranopía",
     "la divergente inventa uno"),
    ("dice que el Olson se pinta en un encuadre propio, algo más ceñido, y su área absoluta no se compara con la de los otros mapas",
     "se pinta en un encuadre propio, algo más ceñido"),
    ("dice que el Olson multiplica todos los lados por un mismo factor",
     "todos los lados multiplicados por un mismo factor"),
    ("dice que los cuatro mapas restantes del módulo 7 comparten la caja de referencia",
     "Cuatro de los mapas comparten la caja de referencia"),
    ("dice que una partición no es la curva",
     "Una partición no es la curva"),
    ("dice qué es el factor c/√(ab)",
     "es el que multiplica a la correlación entre estudiantes"),
    ("dice que si las tres fracciones son iguales la correlación no cambia",
     "Si las tres fracciones son iguales"),
    ("presenta la presencia como una variable de dos valores, no una rampa",
     "se pinta con dos colores sin orden"),
    ("dice cuál es el condado con más muertes súbitas y que también es el de más nacimientos",
     "es también el de más nacimientos"),
    # La verificación de la R2 (2026-12-17): lo que la prosa corregida tiene que seguir diciendo.
    ("V-02 · dice que el Olson solapa a Bogotá y Cundinamarca ya sin ampliar nada",
     "salvo bogotá y cundinamarca"),
    ("V-04 · dice qué es una mancha de color en las zonificaciones: una zona, y que el color se repite",
     "en las tres contiguas, cada mancha de un mismo color es una zona"),
    ("V-10 · dice que la banda ancha resume la nube y cuánto deja dentro",
     "esa banda deja dentro entre el"),
    ("V-11 · distingue la correlación de los municipios con mapa de la de todos los estudiantes, con cuatro decimales",
     "entre los estudiantes de los municipios que tienen mapa"),
    ("V-13 · dice que los que cambian de clase entre tmap y GeoPandas son los que valen justo un corte, y que otros no cambian",
     "valen casi un corte y no cambian"),
    ("V-33 · dice cómo se ve la partición arbitraria: una mezcla sin manchas",
     "una mezcla sin manchas"),
]

# Si la codificación se rompe, las tildes no desaparecen: se convierten en
# otra cosa. Se exigen cadenas CONCRETAS que este capítulo usa de verdad.
CADENAS = [
    # Sin «−» (U+2212): los negativos del capítulo salen del formateador
    # con guion ASCII, así que exigirlo fallaría sobre un capítulo intacto.
    "×", "—", "–", "«", "»", "§", "≥",
    "ó", "í", "é", "ñ", "á", "¿",
    "clasificación", "cartografía", "geográfica", "estratificación",
    "Bogotá", "Antioquia", "Belén de Bajirá", "deserción",
]

# Solo órdenes de KaTeX que el capítulo escribe. Hasta la R1 de diciembre de 2026 no llevaba fórmulas
# y la lista iba vacía a propósito; la identidad del módulo 8 trae las dos primeras.
ORDENES: list[str] = [r"\dfrac", r"\sqrt", r"\text{"]

# Lo que el capítulo dijo y era falso (R1, 2026-12-14). Cada patrón se busca en el HTML en minúsculas,
# con los espacios duros y los literales partidos del quiz ya deshechos, y otra vez sin etiquetas.
PROHIBIDAS = [
    # `\text` sin escapar en el ensamblador es un tabulador y «ext»: KaTeX lo pinta sin dar error.
    ("una orden de KaTeX no llega partida por un tabulador", r"\t(?:ext|imes|heta|au|frac)"),
    ("T1.1 · «todos son defendibles» (par:C3-18)", r"mapas,\s+y\s+todos\s+son\s+defendibles"),
    ("T1.1 · Head/tails no «da siempre» 2 (par:C3-09)", r"head/tails\s+da\s+siempre"),
    ("T1.1 · no hay «anexo del módulo 3» (lec:C3-11)", r"anexo\s+del\s+módulo\s+3"),
    ("T1.1 · «R cierra / usa / clasifica con [a, b)» es de classInt (par:C3-31)",
     r"\br\s+(?:cierra|usa|clasifica\s+con)\s+(?:con\s+)?\[a,\s*b\)"),
    ("T1.1 · «o a ninguno»: Head/tails contado como cinco clases (par:C3-01)", r"doscientos\s+veinticinco|,\s+o\s+a\s+ninguno"),
    ("T1.1 · «la misma clase en los cinco esquemas» (par:C3-02)", r"misma\s+clase\s+(?:en|bajo|con)\s+los\s+cinco"),
    ("T1.1 · las clases altas con el 0 de Head/tails", r"2\s*/\s*225\s*/\s*48\s*/\s*1\s*/\s*0|\[2,\s*225,\s*48,\s*1,\s*0\]"),
    ("T1.1 · «cinco afirmaciones… todas ciertas» (par:C3-02)", r"todas\s+ciertas\s+y\s+ninguna\s+completa"),
    ("T1.1 · los decimales sí mueven clases (eje:C3-03)", r"no\s+caen\s+en\s+decimales"),
    ("T1.1 · las dos etiquetas no son «las dos defendibles» (par:C3-11)", r"son\s+las\s+dos\s+defendibles"),
    ("T1.1 · cuantiles no «pone el mismo número» si hay empates (par:C3-30)", r"pone\s+el\s+mismo\s+número\s+de\s+unidades"),
    ("T1.2 · la causa no es que «solo sobrevive la de entre» (par:C3-03)", r"solo\s+(?:sobrevive\s+la\s+(?:que\s+hay\s+)?(?:de\s+)?entre|queda\s+la\s+de\s+entre)\s+unidades"),
    ("T1.2 · «no es magia estadística, es aritmética» (par:C3-03)", r"magia\s+estadística"),
    ("T1.2 · «una relación más limpia, más fuerte» (par:C3-03)", r"relación\s+más\s+limpia"),
    ("T1.2 · los departamentos no son «más heterogéneos» (par:C3-10)", r"son\s+más\s+heterogéneos\s+entre\s+sí"),
    ("T1.2 · «comparar 33 ciudades grandes» (par:C3-04)", r"33\s+ciudades\s+grandes"),
    ("T1.2 · la causa no es el ponderador (par:C3-04)", r"(?:causa|motivo)\s+es\s+el\s+ponderador"),
    ("T1.2 · «la prueba: al quitar el ponderador» (lec:C3-08)", r"la\s+prueba\s+del\s+mecanismo|la\s+prueba:\s+al\s+quitar"),
    ("T1.2 · «mucho más que cualquier error de muestreo» (eje:C3-06)", r"cualquier\s+error\s+de\s+muestreo"),
    ("T1.2 · «nada de especial» vale solo con pesos (eje:C3-07)", r"nada\s+de\s+especial"),
    ("V-01 · las regiones que puntúan más alto SÍ son las de madres más educadas",
     r"no\s+son\s+las\s+de\s+madres\s+más\s+educadas|no\s+son\s+las\s+mismas\s+regiones"),
    ("V-02 · repartir al azar no «deja la relación donde estaba» en las cifras publicadas",
     r"no\s+tocan\s+la\s+relación\s+que\s+ya\s+había|casi\s+la\s+media\s+de\s+las\s+arbitrarias"),
    ("V-03 · la media de las arbitrarias no se queda cerca de los municipios ponderados «por eso»",
     r"y\s+por\s+eso\s+su\s+media\s+se\s+queda\s+cerca"),
    ("V-05 · a los pequeños de abajo no los pone ahí el ruido",
     r"donde\s+sí\s+asoman\s+los\s+pequeños|los\s+pequeños\s+asoman\s+abajo"),
    ("V-07 · StdMean corta a una y dos desviaciones por defecto, no «siempre»", r"corta\s+siempre\s+a\s+una"),
    ("V-11 · los diez mayores son un % de los municipios con dato", r"de\s+los\s+municipios\s+del\s+país\s+y\s+concentran"),
    ("V-13 · las secuenciales también pierden: YlOrRd, casi la mitad", r"en\s+ninguna\s+vista\s+se\s+desploma"),
    ("V-14 · el error máximo no delata a la que se queda corta", r"delata\s+a\s+la\s+peor\s+unidad"),
    ("V-15 · no distinguirse de cero no es «ninguna relación»", r"de\s+ninguna\s+relación\s+a\s+una\s+fuerte"),
    ("T1.3 · «los ocupan unidades/municipios diminutos» (par:C3-06)", r"extremos\s+(?:del\s+mapa\s+de\s+tasas\s+)?los\s+ocupan"),
    ("T1.3 · rho «negativa» (par:C3-34)", r"0\.03834:\s+negativa"),
    ("T1.3 · «los diez municipios más oscuros» (par:C3-25)", r"diez\s+municipios\s+más\s+oscuros|10\s+municipios\s+más\s+oscuros"),
    ("T1.3 · rho del puntaje para el riesgo de una enfermedad (par:C3-07)", r"casi\s+independientes\s+—\s+aquí\s+su\s+rho"),
    ("T1.3 · el capítulo 7 no «separa un punto caliente real» (lec:C3-07)", r"separa\s+un\s+punto\s+caliente\s+real"),
    ("T1.4 · «las únicas que sobreviven a todo» (par:C3-08)", r"sobreviven?\s+a\s+todo"),
    ("T1.4 · «te obligan a declarar» (par:C3-12)", r"te\s+obligan\s+a\s+declarar"),
    ("T1.4 · el código de tmap 3 sí corre (fue:C3-05)", r"no\s+corren\b"),
    ("T1.4 · «los tres bloques de abajo» (fue:C3-18)", r"los\s+tres\s+bloques\s+de\s+abajo"),
    ("T1.5 · el contiguo «no puede» ser exacto (fue:C3-03)", r"contiguo\s+no\s+puede|restricción\s+compite|y\s+por\s+eso\s+no\s+es\s+exacto"),
    ("T1.5 · Bogotá no «es el país entero» (par:C3-13)", r"es\s+el\s+país\s+entero"),
    ("T1.5 · 120 km no es el lado del hexágono (par:C3-14)", r"120\s+km\s+de\s+lado|hexágonos\s+de\s+120\s+km\s+y"),
    ("T1.5 · los puntos de dos sorteos no «se desplazan» (par:C3-15)", r"cada\s+punto\s+se\s+desplaza"),
    ("T1.5 · n_est por posición (lec:C3-06)", r"\[\"n_est\"\]\.to_numpy\(\)|departamentos\.csv\"\)\$n_est"),
    ("T1.6 · «un puñado de municipios diminutos» (par:C3-17)", r"puñado\s+de\s+municipios\s+diminutos"),
    ("T1.6 · «la misma variable, dos signos» (par:C3-17)", r"misma\s+variable,\s+dos\s+signos"),
    ("T1.6 · lecciones sin fuente leída (fue:C3-01, C3-02)", r"criterio\s+de\s+cr[eé]dito|se\s+ha\s+patrullado|2011-2020"),
    ("T1.6 · el código es del colegio, no de la residencia (par:C3-24)", r"viven\s+en\s+municipios"),
    ("T1.6 · E4 no «puede cambiar el signo» (eje:C3-18)", r"pueden\s+cambiar\s+el\s+signo"),
    # R2 (2026-12-17): lo que las figuras nuevas retiraron. Cada una era cierta de la figura de antes y es falsa o
    # confusa de la de ahora, y entra por un sitio del capítulo que sigue en pie.
    ("R2 · «dibuja el mismo coropleto de tres formas»: tmap y classInt cierran por un lado y ggplot2 y GeoPandas por el otro (C3-16)",
     r"dibuja\s+el\s+mismo\s+coropleto\s+de\s+tres\s+formas"),
    ("R2 · «los cinco mapas comparten la caja»: el Olson va en su propio encuadre (C3-03)",
     r"los\s+cinco\s+mapas\s+comparten\s+la\s+caja"),
    # ACOTADA (R2 · V-33): con el CONTEO, que tiene empates justo en los cortes, R y Python SÍ dan dos mapas visiblemente
    # distintos, y decirlo es cierto. Lo que no se puede decir es lo mismo de la TASA, con la que no empata ningún condado.
    ("R2 · «dos mapas visiblemente distintos» dicho de la TASA: con la tasa no hay discrepancia, solo con el conteo (C3-07)",
     r"tasa[^.]{0,160}dos\s+mapas\s+visiblemente\s+distintos"),
    ("R2 · Bogotá «conserva su tamaño» en el Olson: con un factor común también se reduce (C3-03)",
     r"bogotá,\s+la\s+que\s+más\s+estudiantes\s+tiene\s+por\s+kilómetro\s+cuadrado,\s+conserva"),
    ("R2 · el conteo deja fuera de las clases a los municipios sin estudiantes: el 0 es un dato (C3-14)",
     r"quedan\s+fuera\s+de\s+las\s+clases"),
    ("R2 · los símbolos proporcionales «sobre el coropleto»: van sobre un fondo neutro (C3-24)",
     r"sobre\s+el\s+coropleto,\s+un\s+círculo|símbolos\s+proporcionales\s+sobre\s+el\s+coropleto"),
    ("R2 · la presencia como «1 = con estudiantes, 0 = ninguno»: es una variable categórica (C3-34)",
     r"1\s*=\s*con\s+estudiantes"),
    ("R2 · los municipios sin zona «se dibujan en gris»: van rayados (C3-10)",
     r"sin\s+zona,\s+y\s+se\s+dibujan\s+en\s+gris"),
    # La verificación independiente de la R2 (2026-12-17). Una por frase que la verificación tumbó, acotada a lo que era falso.
    ("V-01 · los puntos del embudo no forman un embudo: es la banda la que se cierra (la frase condicional «formarían un embudo» sí vale)",
     r"los\s+puntos\s+forman\s+un\s+embudo"),
    ("V-02 · el factor del Olson se limita por todos los pares MENOS Bogotá y Cundinamarca, que ya se pisan sin ampliar nada",
     r"el\s+mayor(?:\s+factor)?\s+con\s+el\s+que\s+ningún\s+par\s+de\s+departamentos\s+se\s+solapa|no\s+se\s+solapa\s+ningún\s+par\s+de\s+departamentos(?!,\s+salvo)"),
    ("V-04 · cada mancha de un color es una zona, pero el color se repite: «cada color es una zona» es falso",
     r"cada\s+color\s+es\s+una\s+zona"),
    ("V-05 · con la caja común el Olson no «cabe en una esquina»: lo poco que ocupa es la tinta, no la extensión",
     r"con\s+esa\s+caja\s+el\s+dibujo\s+cabe\s+en\s+una\s+esquina"),
    ("V-06 · los municipios sin estudiantes salen en naranja, no «en café»",
     r"salen\s+en\s+café"),
    ("V-10 · la banda ancha resume la nube de particiones, no la encierra",
     r"nube\s+que\s+la\s+banda\s+ancha\s+encierra"),
    ("V-11 · en las cuatro particiones no todas llevan un color distinto del de sus vecinas: la arbitraria no",
     r"cuatro\s+de\s+esos\s+trazados[^.]{0,80}cada\s+zona\s+de\s+un\s+color\s+distinto"),
    ("V-19 · con 5 000 particiones ya no son «tan pocas»: es un número finito",
     r"lo\s+que\s+falla\s+por\s+sortear\s+tan\s+pocas"),
    ("V-23 · «uno cada uno» no se entiende: cada municipio cuenta igual",
     r"uno\s+cada\s+uno"),
    ("V-27 · el conmutador de daltonismo no pasa a otro documento: vale para los mapas de la página",
     r"o\s+de\s+los\s+capítulos\s+1\s+y\s+2"),
    ("V-28 · los botones del mapa de Carolina del Norte están debajo del párrafo, no «arriba»",
     r"segundo\s+botón\s+de\s+arriba"),
    ("V-29 · la familia de una paleta es «cualitativa», concordando con «familia»",
     r"\['su\s+familia',\s+v\.peor_tipo\]"),
    ("V-33 · «sal y pimienta» no se entiende: una mezcla sin manchas",
     r"sal\s+y\s+pimienta"),
    ("V-03/V-07 · el botón puesto de un mapa se lee del estado que el mapa dibuja (una función), no de un número escrito a mano",
     r"controlesmapa3\((?:(?!controlesmapa3)[^`]){0,800}?,\s*\d+\s*\)\s*;"),
    # La pasada visual del cierre (2026-12-17): la barra de Desviación estándar va en durazno y verdes, como su mapa.
    ("cierre R2 · no todas las barras del módulo 3 van «de verde claro a verde oscuro»: la de Desviación estándar es divergente",
     r"de\s+verde\s+claro\s+a\s+verde\s+oscuro,\s+de\s+la\s+clase\s+más\s+baja\s+a\s+la\s+más\s+alta|de\s+la\s+más\s+baja,\s+en\s+verde\s+muy\s+claro"),
]


def _normaliza_prohibidas(doc: str) -> str:
    """El mismo arreglo del capítulo 2: un espacio duro y un literal partido esconden una frase."""
    doc = re.sub(r"&nbsp;|&#160;|&#xa0;|\u00a0|\u202f", " ", doc)
    return re.sub(r"(['\"])\s*\+\s*\1", "", doc)


def prohibidas(a: Auditor) -> None:
    print("\n=== Lo que el capítulo no puede volver a decir ============")
    doc = _normaliza_prohibidas(a.doc.lower())
    # Y sin etiquetas: «El contiguo <strong>no puede</strong> serlo» es la misma frase.
    limpio = re.sub(r"</?(?:strong|em|code|span|b|i)\b[^>]*>", "", doc)
    for que, patron in PROHIBIDAS:
        m, d = re.search(patron, doc), doc
        if m is None:
            m, d = re.search(patron, limpio), limpio
        a.exige(m is None, que,
                "" if m is None else "aparece: «"
                + d[max(0, m.start() - 30):m.end() + 20].replace("\n", " ") + "»")


def tablero_con_color(a: Auditor) -> None:
    """Las casillas del tablero electoral (M9) conservan el color del partido también en la primera columna. En el teléfono
    la plantilla da fondo blanco a la primera columna de toda tabla ancha (la de rótulos), y aquí es de casillas."""
    print("\n=== El tablero del módulo 9, con su color en las cinco columnas ===")
    for clase, partido in (("gerry-a", "A"), ("gerry-b", "B")):
        m = re.search(r"\.gerry-tablero td\." + clase + r",[^{}]*\{\s*background:\s*#[0-9a-f]{6}\s*!important;", a.doc)
        a.exige(m is not None, f"el fondo de las casillas de {partido} gana al blanco de la columna de rótulos",
                "" if m else f"la regla de `.{clase}` perdió su `!important`")


def main() -> int:
    a = Auditor(
        capitulo="capitulo-3-cartografia-maup.html",
        var_entorno="CAP3_HTML",
        jsons=["cap3_datos.json", "cap3_soluciones.json"],
        estructurales=ESTRUCTURALES,
        # LA DESVIACIÓN DECLARADA (A.14): 200 KB, no 120.
        presupuesto_geomapa_kb=200.0,
        json_mapas="cap3_mapas.json",
    )
    print(f"\n=== audita_texto_cap3.py · {a.ruta.name} ===")
    a.cifras()
    # LA DEUDA DE T2.6, SALDADA EN T3.6. Este auditor no llamaba a
    # `soluciones()`, y no era una decisión: era un olvido que se vio desde
    # el capítulo 4 y quedó anotado en el plan. Los cuatro ejercicios del
    # capítulo 3 publican sus tablas de paso con el mismo marcado que los
    # de los capítulos 1, 2, 4 y 5, así que la comprobación tenía sujeto y
    # debía estar corriendo sobre ellas desde el principio. Añadirla NO
    # toca el capítulo, que sigue cerrado y byte a byte como estaba: lo
    # que cambia es cuánto se le mira.
    a.soluciones("cap3_soluciones.json")
    a.temario(DEBE_CUBRIR)
    a.fuentes(FUENTES)
    a.afirmaciones(AFIRMACIONES)
    prohibidas(a)
    tablero_con_color(a)
    a.accesibilidad()
    a.geomapas()
    a.decimales_con_punto()
    a.formulas_escapadas()
    a.codificacion()
    a.enlaces()
    a.coherencia(CADENAS, ORDENES)
    a.peso(TOPE_CAP3_KB)
    return a.cierre()


if __name__ == "__main__":
    sys.exit(main())
