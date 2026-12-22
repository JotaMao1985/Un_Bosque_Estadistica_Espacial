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

import html as html_mod
import json
import pathlib
import re
import sys

from audita_texto_base import RAIZ, SALIDAS, Auditor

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
    "olson", "dorling", "dougenik",
    "icfes", "saber 11", "holc", "lum", "brewer",
]

# R4 · T4.2 (2026-12-21). Robinson y Machado se nombraban a mano en la prosa y `fuentes()` los buscaba ahí. Desde la
# ronda 4 sus nombres los escribe genera_referencias.py dentro de <cite class="cita">, que la prosa del auditor retira
# a propósito. La guarda no se afloja: ahora exige más, una <cite> de la obra con su texto generado y, donde la cita
# lleva localizador, el localizador en su marca. (clave, apellido, localizador o None)
CITAS_GENERADAS = [
    ("robinson1950ecological", "Robinson", None),
    ("machado2009physiologically", "Machado", "§4.2; §4.3"),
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
    ("pide la tasa o la media con algo que controle el tamaño",
     "la tasa o la media con algo que controle el tamaño"),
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
    # ---------------------------------------------------------------------------------------------------
    # R3 (2026-12-17) · T3.1–T3.4. Una por frase nueva que sostiene el hilo, el vocabulario o la procedencia.
    ("llama extensiva a la variable que crece con la unidad (el vocabulario del capítulo 1)",
     "un conteo es una variable extensiva"),
    ("llama intensiva a la variable cuyos valores no son proporcionales al soporte (Pebesma §5.3)",
     "una variable intensiva no tiene valores proporcionales al soporte"),
    ("pone el promedio entre las variables intensivas: no crece con el número de estudiantes",
     "un promedio es de esa familia: no crece con el número de estudiantes"),
    ("dice que el puntaje medio no es una tasa",
     "el puntaje medio no es una tasa"),
    ("reserva «tasa» para un cociente de verdad",
     "«tasa» se reserva para un cociente de verdad"),
    ("dice en el módulo 1 en qué sistema de referencia se miden áreas y distancias (EPSG:9377)",
     "el curso trabaja desde ahí en epsg:9377"),
    ("dice en el módulo 7 que las áreas y las distancias se miden en EPSG:9377",
     "se miden en epsg:9377"),
    ("el módulo 1 trae el recuadro de lo que el capítulo añade al entorno",
     "lo que este capítulo añade al entorno"),
    ("dice que el entorno es el del capítulo 1",
     "el entorno es el del capítulo 1"),
    # R3 · V-03 (verificación): ya no se dice que «cada fila es la anterior menos lo que le falta». Se dice, en dos
    # tramos, de dónde sale cada fila, y por qué categorías pierden las filas 5 y 8.
    ("dice que en el segundo tramo de la tabla las diferencias no son pocas",
     "las diferencias no son pocas"),
    ("dice que las categorías de quien no contestó suman exactamente lo que falta frente a la cohorte",
     "suman exactamente lo que falta"),
    ("dice que el capítulo no mide si los que quedaron fuera puntúan como los que se quedaron",
     "no mide si los que quedaron fuera puntúan como los que se quedaron"),
    ("advierte del cero inicial del código del municipio, sin error ni aviso",
     "sin error ni aviso"),
    ("dice que el código del municipio es un texto de cinco dígitos",
     "texto de cinco dígitos"),
    ("dice qué módulos evalúa el parcial del Corte I",
     "el parcial del corte i evalúa los módulos"),
    ("el módulo 8 dice que tratar un ordinal como si fuera de intervalo es una decisión de modelado",
     "tratar un ordinal como si fuera de intervalo es otra decisión de modelado"),
    ("el módulo 10 cuenta un caso donde la escala cambia el signo de la correlación (el estrato)",
     "un caso donde el signo cambia"),
    ("el módulo 11 nombra a Mapiripana como el «sin clasificar», con su código",
     "mapiripana, que el icfes registra con el código 94663"),
    ("el módulo 6 enseña a leer el mapa de otra persona con la misma tabla de decisiones",
     "la misma tabla sirve para leer el mapa de otra persona"),
    ("el módulo 12 dice que con él se cierra el Corte I",
     "con esto se cierra el corte i"),
    ("el módulo 12 dice dónde se evalúa el capítulo",
     "dónde se evalúa este capítulo"),
    ("el módulo 12 dice que el simulacro no son las preguntas del quiz",
     "no son las del quiz"),
    ("el módulo 12 dice de dónde sale cada dato del capítulo",
     "de dónde sale cada dato de este capítulo"),
    ("el módulo 12 remite a la hoja larga de la procedencia, con su huella y su fecha de descarga",
     "huella sha-256 y fecha de descarga"),
    ("el módulo 12 dice con qué licencia se redistribuyen los límites: la de geoBoundaries, no una que se le atribuya al DANE",
     "con la licencia con que los redistribuye geoboundaries"),
    ("el módulo 12 se abstiene de decir qué permite la licencia del paquete sf sobre los datos de Carolina del Norte",
     "el capítulo no afirma qué permite sobre los datos"),
    ("el título del mapa del módulo 2 dice cuántos municipios tienen estudiantes con puntaje, no solo cuántos hay (lec:C3-29)",
     "los 1 122 municipios y áreas del mapa, 1 113 con estudiantes con puntaje"),
    ("el módulo 7 dice por qué se pinta un conteo: las alternativas dibujan cantidades, que son extensivas",
     "una cantidad es una variable extensiva"),
    ("el módulo 7 dice que el coropleto de conteos queda como referencia de lo que el módulo 2 desaconsejó",
     "referencia de lo que el módulo 2 desaconsejó"),
    ("el módulo 7 dice que el reparto del hexbin supone densidad uniforme dentro de cada departamento",
     "los estudiantes se distribuyen de manera uniforme sobre el área"),
    ("el módulo 8 dice que con pocas zonas mover una frontera cambia mucho la correlación (sin repartirla entre aritmética y zonificación)",
     "mover una frontera la cambia mucho"),
    ("el módulo 12 cierra la cadena de decisiones con quién falta del mapa",
     "decir quién falta del mapa"),
    # R4 · T4.2 (2026-12-21): lo que la lectura de las fuentes obliga a decir.
    ("el módulo 1 dice que la ficha del archivo trae los datos «sin atípicos» sin decir con qué criterio",
     "no dice con qué criterio se descartaron"),
    ("el módulo 3 dice que la propiedad de Fisher-Jenks la comprueba el capítulo, no la cita",
     "el capítulo la comprueba, no la cita"),
    ("el módulo 5 dice que el artículo de Machado no está pensado para la tritanopía",
     "no está pensado para la tritanopía"),
    ("el módulo 5 da la proporción de hombres con deficiencia como la da el NEI: 1 de cada 12",
     "1 de cada 12 hombres tiene alguna deficiencia de la visión del color"),
    ("el módulo 2 cuenta, medido, cuántos de la cohorte son de calendario A y cuántos no",
     "en calendario B,"),
    ("el módulo 6 dice que el código de tmap 3 «debería seguir funcionando» según las notas de la versión",
     "debería seguir funcionando"),
    ("el módulo 7 dice que su cartograma de Dorling solo repele",
     "conserva la repulsión y no usa la atracción"),
    ("el módulo 8 recoge el antecedente de Gehlke y Biehl: la correlación puede volver a bajar al agrupar más",
     "puede volver a bajar"),
    ("el módulo 11 dice que la estratificación no determina el valor de las tarifas",
     "no determina el valor de las tarifas"),
    ("el módulo 11 no afirma en qué unidad del DIVIPOLA vigente está el territorio de Mapiripana",
     "no averigua en qué unidad del divipola vigente está ese territorio"),
    # R4 · fase 3 (2026-12-21): lo que pidieron los verificadores.
    ("el módulo 1 da las dos razones por las que Desviación estándar y Head/tails no respetan k, cada una con su ayuda",
     "en desviación estándar, el número de clases puede ser distinto del pedido"),
    ("el módulo 2 matiza la tasa: su soporte sigue ligado al total de población (Pebesma §10.2)",
     "su soporte sigue ligado al total de población"),
    ("el módulo 3 dice que Head/tails mide la cabeza contra lo que se acaba de partir, con el umbral de classInt",
     "pasa del 40 % de lo que se acaba de partir"),
    ("el módulo 3 dice que Fisher-Jenks es la partición óptima, comprobada contra el óptimo exacto",
     "es la de la partición óptima"),
    ("el módulo 10 separa la definición de Moraga del error de inferencia, que es del capítulo",
     "la explicación es del capítulo, no de esa fuente"),
    ("el módulo 10 dice que la r municipal sin ponderar cambia de signo, aunque su intervalo contiene el cero",
     "cambia de signo, aunque su intervalo contiene el cero"),
    ("el módulo 11 dice que la sentencia es de 2007 y que el capítulo no reconstruye lo ocurrido después",
     "este capítulo no reconstruye lo que ocurrió entre una cosa y otra"),
    ("el módulo 11 limita la georreferenciación por manzana a las áreas urbanas, y da el predio con vivienda para las rurales",
     "en las rurales, por predio con vivienda"),
    ("el módulo 12 glosa a Robinson por lo que Moraga le atribuye: los estudios ecológicos",
     "sobre los estudios ecológicos, que se basan en datos agregados"),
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
    # ---------------------------------------------------------------------------------------------------
    # R3 (2026-12-17) · T3.2 y T3.4. Una por frase que la ronda quitó, acotada a lo que decía.
    ("R3 · la crónica de producción en la prosa: «el capítulo no publica impresiones»",
     r"no\s+publica\s+impresiones"),
    ("R3 · la crónica de producción: «verificados contra el paquete instalado»",
     r"verificad[oa]s?\s+contra\s+el\s+paquete\s+instalado"),
    ("R3 · la crónica de producción: «calculados en R por …»",
     r"calculad[oa]s?\s+en\s+r\s+por"),
    ("R3 · «un caso de aviso» era una etiqueta del taller, no una idea del estudiante",
     r"un\s+caso\s+de\s+aviso|es\s+el\s+aviso,\s+no\s+el\s+ejemplo"),
    ("R3 · «con esas palabras» no se entiende sin la conversación de la que venía",
     r"con\s+esas\s+palabras"),
    ("R3 · «conteos contra tasas»: el puntaje medio no es una tasa (C3-04)",
     r"conteos\s+contra\s+tasas"),
    ("R3 · el coropleto se escribe de una sola manera: «coropleto», no «coroplético» (C3-26)",
     r"coropl[ée]tic[oa]"),
    ("R3 · primera persona del plural en la prosa expositiva («lo medimos», «los aplicamos», «hemos», «podemos»…): la voz es impersonal",
     r"\b(?:medimos|aplicamos|calculamos|obtenemos|vemos|veremos|hemos|tenemos|podemos|usamos|llamamos|dibujamos|comparamos|restamos|sumamos|contamos|pintamos|partimos|decimos|queremos|buscamos|miramos|elegimos|ponemos|sabemos|necesitamos|seguimos|hacemos|damos|dejamos|empezamos|pasamos|volvemos|resumimos|simulamos|repetimos|recalculamos|cargamos|leemos|escribimos|dividimos|ajustamos|preguntamos)\b"),
    ("R3 · un bloque de código que lee `datos/procesado/…`, que no viaja a Pages (C3-08)",
     r"datos/procesado"),
    ("R3 · un bloque que hace `source(\"precalculo/…\")`, que tampoco viaja (C3-09)",
     r"source\(\s*[\"']precalculo"),
    ("R3 · un bloque que llama a `carga_municipios()`, que solo existe en el repositorio (C3-09)",
     r"carga_municipios\("),
    ("R3 · el archivo del conteo y el puntaje se llamaba «conteo_tasa»: el puntaje medio no es una tasa",
     r"municipios_conteo_tasa"),
    ("R3 · «los aplicamos al dato canónico de la literatura»: ninguna fuente leída lo respalda",
     r"dato\s+can[óo]nico\s+de\s+la\s+literatura|dato\s+can[óo]nico\s+de\s+estos\s+programas|mismo\s+dato\s+can[óo]nico"),
    ("R3 · los límites no van «con la licencia del DANE»: la que dice la tabla es la de geoBoundaries, según procedencia.json, y no se le atribuye al DANE",
     r"licencia\s+del\s+dane"),
    ("R3 · «que el estudiante no ve en el cuestionario»: no se leyó en ninguna fuente",
     r"que\s+el\s+estudiante\s+no\s+ve\s+en\s+el\s+cuestionario"),
    ("R3 · las cuatro cadenas sin tilde de la lista de los otros módulos («implementacion propia», «clasificacion por zonas», «aprende donde se ha patrullado»)",
     r"implementacion\s+propia|clasificacion\s+por\s+zonas|aprende\s+donde\s+se\s+ha\s+patrullado"),
    # ---- R3 · la verificación de la ronda 3 (V-01 a V-18, 2026-12-17) ----
    ("V-03 · ya no se dice que cada fila sea «la anterior menos lo que le falta» ni que las diferencias sean pocas sin más",
     r"cada\s+fila\s+es\s+la\s+anterior\s+menos|y\s+las\s+diferencias\s+son\s+pocas:"),
    ("V-04 · «el quiz del corte» (el quiz no es del Corte I: lo dice el módulo 13 del capítulo 4)",
     r"el\s+quiz\s+del\s+corte"),
    ("V-06 · la oscilación no se reparte entre «aritmética» y «efecto de la zonificación»: nadie lo midió",
     r"parte\s+de\s+esa\s+oscilaci[óo]n\s+es\s+aritm[ée]tica|aritm[ée]tica\s+de\s+un\s+n\s+peque[ñn]o"),
    ("V-07 · el módulo 10 correlaciona el estrato entre estudiantes y municipios, no «a tres escalas»",
     r"puntaje\s+de\s+saber\s+11\s+a\s+tres\s+escalas"),
    ("V-08 · el 14.32 % de Bogotá es del DIBUJO del cartograma de Olson, no «del área del país»",
     r"\d+[.,]\d+\s*%\s+en\s+el\s+cartograma\s+de\s+olson"),
    ("V-09 · «valor por unidad de área» se lee como densidad; el dato es un conteo por unidad",
     r"valor\s+por\s+unidad\s+de\s+[áa]rea"),
    ("V-10 · los estudiantes del módulo 8 que no están en el mapa son una PARTE de los sin polígono, no «los mismos»",
     r"del\s+módulo\s+8\s+son\s+los\s+mismos\s+estudiantes"),
    ("V-11 · la escalera del módulo 8 usa los de la fila 5, no «todos los estudiantes con código de municipio»",
     r"la\s+escalera\s+de\s+arriba\s+usa\s+todos\s+los\s+estudiantes\s+con\s+código"),
    ("V-12 · las filas de «Quién entra» se rotulan con números: ninguna «fila E» ni «de E a G»",
     r"\bfilas?\s+[a-h]\b|\(de\s+[a-h]\s+a\s+[a-h]\)"),
    ("V-13 · no hay un coropleto «de abajo» escrito a la manera antigua, ni el problema empieza «muchas veces»",
     r"el\s+coropleto\s+de\s+abajo,\s+escrito\s+a\s+la\s+manera\s+antigua|empieza\s+muchas\s+veces"),
    ("V-16 · la historia de Snow no se repite sin cita: se remite al capítulo 1",
     r"documentaba\s+una\s+hip[óo]tesis\s+que\s+snow|el\s+mismo\s+l[íi]mite\s+que\s+el\s+cap[íi]tulo\s+1\s+señal[óo]"),
    ("V-17 · el ejercicio 3 no deja a medias qué se pondera: medias de zona ponderadas, correlación simple entre ellas",
     r"puntaje\s+medio\s+de\s+la\s+zona,\s+ponderando"),
    ("V-05 (iii) · en este capítulo `k` son las clases y G las zonas: ninguna «k zonas»",
     r"\bk\s+zonas?\b|\bzonas?\s+k\b"),
    ("V-05 (iii) · el puntaje medio no es una tasa: ninguna «tasa de puntaje»",
     r"\btasa\s+de(?:l)?\s+puntaje|\btasa\s+(?:media\s+)?de\s+puntajes"),
    # --- R4, T4.2 (2026-12-21): lo que ninguna fuente leída respalda, o que la fuente leída desmiente. ---
    # R4 · fase 3 (B13, B14): cada guarda se ancla al defecto (el ejemplo del módulo 2, no cualquier «número de delitos»,
    # que el módulo 11 puede decir de la vigilancia policial) y cubre las paráfrasis razonables de lo retirado.
    ("R4 · A-004 · el conteo de estudiantes no es un «número de delitos», ni de la variación se midió «muy poca»",
     r"n[uú]mero\s+de\s+delitos[»\"]?\s+o\s+[«\"]?n[uú]mero\s+de\s+estudiantes"
     r"|(?:conteo|mapa)\s+(?:de|del)\s+(?:n[uú]mero\s+de\s+)?delitos|con\s+muy\s+poca\s+variaci[oó]n"),
    ("R4 · A-006 · «la aplicación de calendario A» no se le atribuye al ICFES: el conteo por calendario lo mide R",
     r"la\s+aplicaci[oó]n\s+de\s+calendario\s+a|\(calendario\s+a\)|calendario\s+a\s+de\s+\d{4}"
     r"|archivo\s+(?:del\s+cap[ií]tulo\s+)?es\s+(?:el\s+)?(?:de\s+)?calendario\s+a\b"),
    ("R4 · A-085 · Head/tails sigue mientras la cabeza no pase del umbral (40 %), no «mientras sea una minoría»",
     r"(?:sea|siga\s+siendo)\s+(?:una\s+minor[ií]a|minoritari[ao])"),
    ("R4 · A-023 · «catálogo estándar»: ninguna fuente leída lo dice",
     r"cat[aá]logo\s+(?:est[aá]ndar|de\s+referencia)"),
    ("R4 · A-027/A-028 · «8 % de los hombres»: el NEI dice 1 de cada 12",
     r"\b8\s*(?:%|por\s+ciento)\s+de\s+los\s+(?:hombres|varones)"
     r"|alrededor\s+del\s+8\s*(?:%|por\s+ciento)[^.]{0,60}(?:hombres|varones)"
     r"|(?:hombres|varones)[^.]{0,60}alrededor\s+del\s+8\s*(?:%|por\s+ciento)"),
    ("R4 · A-089 · «ningún daltonismo quita el claro-oscuro»: sobre la tritanopía el artículo no afirma nada",
     r"ning[uú]n\s+(?:tipo\s+de\s+)?daltonismo\s+(?:quita|elimina|borra|anula|suprime)"),
    ("R4 · A-035 · «tmap es a los mapas lo que ggplot2 a los gráficos»: Pebesma y Bivand dicen otra cosa (§8.5)",
     r"es\s+a\s+los\s+mapas\s+lo\s+que"),
    ("R4 · A-043 · «confundirlos es el error clásico»: no hay fuente de que lo sea",
     r"confundirlos\s+es\s+(?:el|un)\s+error\s+cl[aá]sico"),
    ("R4 · A-096 · el mapa no «siempre exagera lo rural»: da más peso a las unidades grandes, tengan el valor que tengan",
     r"siempre\s+(?:exagera|sobre-?representa|sobrerrepresenta)"),
    ("R4 · A-099 · «la explicación habitual»: sin fuente leída que diga que lo sea",
     r"explicaci[oó]n\s+(?:habitual|com[uú]n|usual|m[aá]s\s+(?:com[uú]n|habitual|frecuente))"),
    ("R4 · A-061 · «la lección que Robinson publicó»: Robinson no tiene ejemplar; la definición va por Moraga",
     r"lecci[oó]n\s+(?:que\s+robinson|de\s+robinson)"),
    ("R4 · A-062 · «en el caso de Robinson llegaba a invertir el signo»: no se leyó en ninguna fuente",
     r"caso\s+de\s+robinson|robinson\s+(?:llegaba|invert)|como\s+robinson\s+(?:mostr[oó]|demostr[oó]|vio)"),
    ("R4 · A-063 · una correlación entre agregados «no dice nada directamente»: no se deduce, sin más",
     r"(?:correlaci[oó]n|asociaci[oó]n|relaci[oó]n)\s+(?:ecol[oó]gica\s+|entre\s+agregados\s+)no\s+dice\s+nada\s+directamente"),
    ("R4 · A-067 · «a cada manzana le corresponde un estrato»: la unidad es el inmueble residencial (DANE)",
     r"a\s+cada\s+manzana\s+le\s+corresponde"),
    ("R4 · A-068 · «tres entidades del Estado»: lo que hay son tres registros",
     r"tres\s+(?:entidades|instituciones|organismos|autoridades)\s+(?:del\s+estado|p[uú]blicas|estatales)"),
    ("R4 · A-101 · «un territorio que no está erigido en municipio»: el DIVIPOLA define el área no municipalizada de otra manera",
     r"erigid[oa]s?\s+(?:en|como)\s+municipio"),
    ("R4 · A-102 · Mapiripana: ninguna fuente leída dice que el código se «retiró» ni que el territorio «quedó dentro de Barrancominas»",
     r"vigente\s+(?:ya\s+)?retir[oó]|retir[oó]\s+el\s+c[oó]digo"
     r"|(?:qued[oó]|est[aá]|pas[oó]|incorpor[oó])\s+(?:dentro\s+de\s+|a\s+|en\s+)?barranco\s?minas|dentro\s+de\s+barranco\s?minas"),
    ("R4 · fase 3 · B8 · el capítulo no sabe que el territorio «pasó» a otra unidad: no averigua en cuál está",
     r"a\s+qu[eé]\s+(?:unidad|municipio)\s+pas[oó]|pas[oó]\s+a\s+(?:otro|otra)\s+(?:municipio|unidad)"),
    ("R4 · fase 3 · A3 · Robinson no es «el origen» de la falacia ecológica: ninguna fuente leída lo dice",
     r"(?:origen|or[ií]genes)\s+de\s+la\s+falacia\s+ecol[oó]gica|falacia\s+ecol[oó]gica[^.]{0,40}(?:origen|se\s+origin)"),
    ("R4 · fase 3 · A1 · Head/tails mide la cabeza contra lo que se parte en ese paso, no «contra los datos enteros»",
     r"la\s+cabeza\s+no\s+pas[ae]\s+del\s+\d+\s*%\s+de\s+los\s+datos"),
]


def _normaliza_prohibidas(doc: str) -> str:
    """El mismo arreglo del capítulo 2: un espacio duro y un literal partido esconden una frase."""
    doc = re.sub(r"&nbsp;|&#160;|&#xa0;|\u00a0|\u202f", " ", doc)
    return re.sub(r"(['\"])\s*\+\s*\1", "", doc)


def citas_generadas(a: Auditor) -> None:
    print("\n=== Las obras que el capítulo cita, con su <cite> generada ===")
    for clave, apellido, loc in CITAS_GENERADAS:
        dentro = re.findall(r'<cite class="cita" data-ref="' + re.escape(clave) + r'"([^>]*)>(.*?)</cite>',
                            a.doc, re.S)
        a.exige(any(apellido in txt for _, txt in dentro),
                f"cita a {apellido.lower()} (una <cite> de {clave} con su texto generado)",
                f"{len(dentro)} <cite> de {clave}")
        if loc:
            a.exige(any(f'data-loc="{loc}"' in at for at, _ in dentro),
                    f"{apellido}, {loc}, en el localizador de su cita")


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


def cierra_el_corte_una_vez(a: Auditor) -> None:
    """T3.1: «cierra el Corte I» se dice una sola vez, en el módulo 12; antes lo decían dos recuadros, y el capítulo 4
    abre el Corte II sin que nadie lo hubiera cerrado dos veces."""
    print("\n=== El cierre del Corte I, una sola vez ===================")
    doc = _normaliza_prohibidas(a.doc.lower())
    n = len(re.findall(r"cierra\s+el\s+corte\s+i\b", doc))
    a.exige(n == 1, "«cierra el Corte I» aparece exactamente una vez en el capítulo", f"{n} veces")


def tablero_con_color(a: Auditor) -> None:
    """Las casillas del tablero electoral (M9) conservan el color del partido también en la primera columna. En el teléfono
    la plantilla da fondo blanco a la primera columna de toda tabla ancha (la de rótulos), y aquí es de casillas."""
    print("\n=== El tablero del módulo 9, con su color en las cinco columnas ===")
    for clase, partido in (("gerry-a", "A"), ("gerry-b", "B")):
        m = re.search(r"\.gerry-tablero td\." + clase + r",[^{}]*\{\s*background:\s*#[0-9a-f]{6}\s*!important;", a.doc)
        a.exige(m is not None, f"el fondo de las casillas de {partido} gana al blanco de la columna de rótulos",
                "" if m else f"la regla de `.{clase}` perdió su `!important`")


# =====================================================================
# R3 · LA VERIFICACIÓN DE LA RONDA 3 (V-05): CINCO GUARDAS BARATAS Y GENERALES
#
# El verificador inventó 20 errores plausibles de un redactor sobre una copia del árbol y 16 pasaron todos los
# controles. Los cinco ejes de lo que se le escapó, cada uno con su guarda y sus mutantes en `prueba_texto.py`:
#   (i)   las remisiones («módulo N», «capítulo N», «fila N») llevan a algo que existe y que es lo que la frase dice;
#   (ii)  la voz expositiva (ni primera persona del plural ni tuteo), por patrón con lista blanca y no por lista cerrada;
#   (iii) dos confusiones de vocabulario del capítulo (`k` con zonas, «tasa» con puntaje), en PROHIBIDAS;
#   (iv)  las licencias y «contiene el cero», atadas a los datos que las sostienen;
#   (v)   «Apellido (año)» en la prosa sin entrada en `bibliografia/`.
# =====================================================================
HTMLS = RAIZ / "Htmls_Espacial"


def _prosa_visible(a: Auditor) -> str:
    """La prosa sin código, sin citas formales, sin listas de fuentes ni pie de referencias: con las etiquetas quitadas."""
    t = re.sub(r"<pre>.*?</pre>", " ", a.cuerpo, flags=re.S)
    t = re.sub(r"<code[^>]*>.*?</code>", " ", t, flags=re.S)
    t = re.sub(r'<cite class="cita".*?</cite>', " ", t, flags=re.S)
    t = re.sub(r'<ul class="lista-fuentes">.*?</ul>', " ", t, flags=re.S)
    t = re.sub(r'<ul class="pie-referencias[^"]*">.*?</ul>', " ", t, flags=re.S)
    t = html_mod.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t.replace(" ", " ").replace("\xa0", " "))


def _modulos_del_capitulo(n: int) -> dict[int, str] | None:
    """Los módulos (número → título) de `courseData` del capítulo `n` PUBLICADO, o None si no hay tal capítulo."""
    f = sorted(HTMLS.glob(f"capitulo-{n}-*.html"))
    if not f:
        return None
    t = f[0].read_text(encoding="utf-8")
    i = t.find("const courseData")
    return {int(m.group(1)): m.group(2) for m in re.finditer(r'\{ id: (\d+), title: "([^"]+)"', t[i:i + 12000])}


# Las remisiones a OTRO capítulo que el capítulo 3 hace, con el título que el módulo al que apuntan tiene que llevar.
# Declararlas es deliberado: una remisión nueva, o una cambiada de número, tiene que pasar por aquí y decir a qué apunta.
REMISIONES_CRUZADAS = {
    (1, 1): "El mapa que cambió la epidemiología",
    (7, 1): "Escala, soporte y agregación",
    (8, 1): "El ecosistema de R espacial",
    (13, 4): "Simulacro del quiz",
}
N_MODULOS_PROPIOS = 12


def remisiones(a: Auditor) -> None:
    """(i) Cada «módulo N», «capítulo N» y «fila N» de la prosa lleva a algo que existe, y a lo que la frase dice."""
    print("\n=== Las remisiones llevan a algo que existe =============")
    t = _prosa_visible(a)
    # --- módulos: los propios (1..12) y los de otro capítulo (declarados, con el título que el capítulo publicado trae)
    malas = []
    vistas = set()
    lista = r"(\d+)((?:\s*(?:,|y|a|al|o)\s*\d+)*)"
    for m in re.finditer(r"\bm[óo]dulos?\s+" + lista + r"(?:\s+del\s+cap[íi]tulo\s+(\d+))?", t, re.I):
        nums = [int(m.group(1))] + [int(x) for x in re.findall(r"\d+", m.group(2))]
        cap = int(m.group(3)) if m.group(3) else None
        for k in nums:
            if cap is None:
                if not 1 <= k <= N_MODULOS_PROPIOS:
                    malas.append(f"«módulo {k}» no existe en este capítulo ({t[max(0, m.start() - 30):m.end() + 20]})")
            else:
                vistas.add((k, cap))
                if (k, cap) not in REMISIONES_CRUZADAS:
                    malas.append(f"«módulo {k} del capítulo {cap}» no está declarada en REMISIONES_CRUZADAS")
    for (k, cap), titulo in REMISIONES_CRUZADAS.items():
        mods = _modulos_del_capitulo(cap)
        a.exige(mods is not None and mods.get(k) == titulo,
                f"el módulo {k} del capítulo {cap} publicado se titula «{titulo}»",
                f"trae «{(mods or {}).get(k)}»")
    a.exige(not malas, "cada «módulo N» de la prosa existe, y los de otro capítulo están declarados", "; ".join(malas[:4]))
    a.exige(vistas == set(REMISIONES_CRUZADAS),
            "las remisiones a otros capítulos que declara el auditor son exactamente las que la prosa hace",
            f"sobran o faltan: {sorted(vistas ^ set(REMISIONES_CRUZADAS))}")
    # --- capítulos: el archivo existe
    caps = set()
    for m in re.finditer(r"\bcap[íi]tulos?\s+(\d+)((?:\s*(?:,|y|al?)\s*\d+)*)", t, re.I):
        caps |= {int(m.group(1))} | {int(x) for x in re.findall(r"\d+", m.group(2))}
    sin = sorted(c for c in caps if not list(HTMLS.glob(f"capitulo-{c}-*.html")))
    a.exige(not sin, "cada «capítulo N» de la prosa es un capítulo publicado", f"no existen: {sin}")
    # --- filas de «Quién entra»: rótulo de la tabla = número de la marca de cada remisión
    poblaciones = list(a.datos["cap3_datos.json"]["fuente"]["poblaciones"])
    rotulos = re.findall(r'<th scope="row"[^>]*>\s*<span[^>]*>\s*(\d)\s·\s', a.cuerpo)
    a.exige(rotulos == [str(i) for i in range(1, len(poblaciones) + 1)],
            "la tabla «Quién entra» rotula sus filas 1, 2, … en el orden de `fuente.poblaciones`", f"rótulos: {rotulos}")
    marcas = re.findall(r'<span data-fila="([a-z_]+)">(\d+)</span>', a.cuerpo)
    mal_marca = [f"{k} dice {num}" for k, num in marcas
                 if k not in poblaciones or str(poblaciones.index(k) + 1) != num]
    a.exige(marcas and not mal_marca, "cada remisión «fila N» lleva el número que la tabla le da a la fila que nombra",
            "; ".join(mal_marca[:4]))
    cuerpo = re.sub(r"<pre>.*?</pre>", " ", a.cuerpo, flags=re.S)
    sueltas = re.findall(r"\bfilas?\s+(?!<span data-fila=)(?:\d|[A-H]\b)", cuerpo)
    a.exige(not sueltas, "ninguna «fila N» de la prosa va sin su marca (un número tecleado a mano)", f"{len(sueltas)} sueltas")


# Primera persona del plural: lo que NO es verbo. Se amplía solo con sustantivos y adjetivos, y la lista dice cuáles hay.
PLURAL_NO_VERBAL = {"extremos", "tramos", "últimos", "mínimos", "máximos", "óptimos", "décimos", "ramos", "gramos",
                    "kilogramos", "primos", "ánimos", "átomos", "legítimos", "íntimos", "próximos", "ínfimos",
                    "máximos", "centésimos", "milésimos", "cuadrados", "puntos"}
_PLURAL_1A = re.compile(r"\b\w{2,}(?:emos|amos|[ií]mos|omos)\b|\bnuestr[oa]s?\b", re.I)
_TUTEO = re.compile(r"\b(?:puedes|ves|verás|tienes|quieres|prefieres|sabes|necesitas|notarás|encontrarás|recuerdas|"
                    r"imaginas|supones|fíjate|ya\s+sabes|como\s+ves|ten\s+en\s+cuenta|recuerda\s+que|imagina\s+que|"
                    r"piensa\s+en|si\s+quieres|si\s+prefieres)\b", re.I)


def voz_expositiva(a: Auditor) -> None:
    """(ii) La prosa es impersonal: ni «veamos», «recordemos», «nuestro dato» ni «puedes ver». Por patrón, con lista
    blanca de los sustantivos y adjetivos que acaban igual que un verbo en plural: una lista cerrada de verbos dejaba
    pasar «Veamos», «Recordemos que», «nuestro dato» y «puedes ver»."""
    print("\n=== La voz es impersonal ================================")
    t = _prosa_visible(a)
    plurales = sorted({m.group(0).lower() for m in _PLURAL_1A.finditer(t)} - PLURAL_NO_VERBAL)
    a.exige(not plurales, "ninguna primera persona del plural ni «nuestro/a» en la prosa (lista blanca: PLURAL_NO_VERBAL)",
            f"aparecen: {plurales}")
    tuteo = sorted({m.group(0).lower() for m in _TUTEO.finditer(t)})
    a.exige(not tuteo, "ningún tuteo expositivo («puedes», «ves», «ten en cuenta»…) en la prosa", f"aparecen: {tuteo}")


def _apellidos_con_anio() -> set[tuple[str, str]]:
    r = json.loads((RAIZ / "bibliografia" / "referencias.json").read_text(encoding="utf-8"))
    pares = set()
    for x in r:
        fecha = (x.get("issued") or {}).get("date-parts") or [[None]]
        anio = str(fecha[0][0]) if fecha[0] and fecha[0][0] else ""
        for au in x.get("author") or []:
            if au.get("family"):
                pares.add((au["family"], anio))
    return pares


_AP = r"[A-ZÁÉÍÓÚÑ][\wáéíóúñü'’-]+"
_CITA_EN_PROSA = re.compile(
    rf"\b(?P<a>{_AP}(?:(?:,\s+{_AP})*\s+(?:y|e)\s+{_AP}|\s+et\s+al\.?)?),?\s*\(\s*(?P<y>(?:1[5-9]|20)\d\d)[a-z]?\b"
    rf"|\(\s*(?P<b>{_AP}(?:\s+(?:y|e)\s+{_AP}|\s+et\s+al\.?)?),?\s+(?P<z>(?:1[5-9]|20)\d\d)[a-z]?\s*\)")


def citas_con_entrada(a: Auditor) -> None:
    """(v) Una «Apellido (año)» o «(Apellido, año)» en la prosa tiene entrada en `bibliografia/referencias.json`. No
    comprueba que lo atribuido lo diga la obra (eso es `audita_citas.py`, y solo para lo que va en `<cite>`): comprueba
    que la obra existe en la biblioteca, para que un «como mostró Tufte (1983)» escrito de memoria no pase en silencio."""
    print("\n=== Toda «Apellido (año)» de la prosa está en la biblioteca =")
    pares = _apellidos_con_anio()
    t = _prosa_visible(a)
    sin = []
    for m in _CITA_EN_PROSA.finditer(t):
        autores = m.group("a") or m.group("b")
        anio = m.group("y") or m.group("z")
        nombres = [x for x in re.findall(_AP, autores) if x not in ("Et", "Al")]
        if not any((n, anio) in pares for n in nombres):
            sin.append(f"{m.group(0).strip()}")
    a.exige(not sin, "cada «Apellido (año)» de la prosa tiene su entrada en bibliografia/referencias.json",
            f"sin entrada: {sin[:4]}")


_LICENCIA = re.compile(r"\bCC[ -]BY(?:-(?:SA|NC|ND))*(?:\s\d\.\d)?|\bCC0\b|\bMIT\b|\bGPL-?\d?|\bODbL\b|\bApache\b")


def coherencia_con_datos(a: Auditor) -> None:
    """(iv) Lo que el texto dice de las licencias, de «contiene el cero», del p del estrato y de los módulos que evalúa
    el parcial del Corte I es lo que dicen los datos de los que sale. Ningún literal: se calcula la frase esperada."""
    print("\n=== El texto dice lo que los datos sostienen =============")
    D = a.datos["cap3_datos.json"]
    t = _prosa_visible(a)
    # -- licencias: las que el documento nombra son las de `fuente.procedencia` y la del paquete de `nc`
    prc = D["fuente"]["procedencia"]
    c1 = json.loads((SALIDAS / "cap1_datos.json").read_text(encoding="utf-8"))
    nc = next(l for l in c1["ecosistema"]["licencias_datos"] if l["archivo"] == "cap1_nc.gpkg")
    permitidas = {prc[k]["licencia"] for k in ("men", "saber11", "adm2", "divipola")} | {nc["licencia"]}
    nombradas = {m.group(0).strip() for m in _LICENCIA.finditer(t)}
    ajenas = sorted(x for x in nombradas if not any(x in p for p in permitidas))
    a.exige(not ajenas, "el documento nombra solo licencias que `fuente.procedencia` o el capítulo 1 declaran", f"ajenas: {ajenas}")
    ambos = re.findall(r"del ICFES, ambos ((?:CC BY|CC0|MIT|GPL)[-\w ]*? \d\.\d)\b", t)
    bajo = re.findall(r"se publican bajo la licencia ((?:CC BY|CC0|MIT|GPL)[-\w ]*? \d\.\d)\b", t)
    a.exige(ambos == [prc["men"]["licencia"]] and bajo == [prc["saber11"]["licencia"]],
            "el párrafo de la procedencia dice que el MEN y el ICFES llevan la licencia que `fuente.procedencia` declara, y los cap3_* la misma",
            f"dice {ambos} y {bajo}; los datos {prc['men']['licencia']} y {prc['saber11']['licencia']}")
    fila_nc = next((f for f in re.findall(r"<tr>.*?</tr>", a.cuerpo, flags=re.S)
                    if "Carolina del Norte" in f and "<code>nc</code>" in f), "")
    celdas = re.findall(r"<td[^>]*>(.*?)</td>", fila_nc, flags=re.S)
    ultima = html_mod.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", celdas[-1] if celdas else ""))).strip()
    a.exige(ultima == f"{nc['licencia']}, la del paquete",
            "la licencia de Carolina del Norte es la que el paquete declara, «la del paquete»", f"dice «{ultima}»")
    for clave, fila in (("men", "Deserción"), ("saber11", "Saber 11"), ("adm2", "Límites"), ("divipola", "Tipo de unidad")):
        f = next((f for f in re.findall(r"<tr>.*?</tr>", a.cuerpo, flags=re.S) if re.search(rf">{fila}[ ,<]", f)), "")
        cs = re.findall(r"<td[^>]*>(.*?)</td>", f, flags=re.S)
        u = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", cs[-1] if cs else "")).strip()
        a.exige(u == prc[clave]["licencia"], f"la licencia de «{fila}» en la tabla de procedencia es la de `fuente.procedencia.{clave}`",
                f"dice «{u}», los datos «{prc[clave]['licencia']}»")
    # -- V-14: la fila del DIVIPOLA oficial nombra su recurso, su entidad y su portal tal como los datos los declaran
    f_div = next((f for f in re.findall(r"<tr>.*?</tr>", a.cuerpo, flags=re.S) if re.search(r">Tipo de unidad[ ,<]", f)), "")
    t_div = html_mod.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", f_div)))
    pd_ = prc["divipola"]
    a.exige(pd_["recurso"] in t_div and pd_["fuente"] in t_div and pd_["portal"] in t_div,
            "la fila «Tipo de unidad» de la tabla de procedencia nombra el recurso, la entidad y el portal del DIVIPOLA que declaran los datos",
            f"se esperaba {pd_['recurso']}, {pd_['fuente']} y {pd_['portal']} en «{t_div[:160]}»")
    # -- «contiene el cero» y el p, del barrido del estrato
    b0 = D["m11"]["estrato"]["barrido"][0]
    contiene = b0["lo"] < 0 < b0["hi"]
    dice_contiene = len(re.findall(r"(?<!no )contiene el cero", t)) > 0
    dice_no_contiene = "no contiene el cero" in t
    a.exige(dice_contiene == contiene and dice_no_contiene == (not contiene),
            "el texto dice que el intervalo del estrato sin filtrar «contiene el cero» si y solo si el JSON lo sostiene",
            f"lo={b0['lo']}, hi={b0['hi']}; el texto dice contiene={dice_contiene}, no contiene={dice_no_contiene}")
    esperado = f"p = {b0['p']:.3f}"
    a.exige(t.count(esperado) >= 2, "el p de la r municipal del estrato sin filtrar aparece en los módulos 10 y 11",
            f"se esperaba «{esperado}» dos veces: {t.count(esperado)}")
    # -- los módulos que evalúa el parcial del Corte I: los del preparcial 1
    pre = (HTMLS / "preparcial-corte-1.html").read_text(encoding="utf-8")
    i = pre.find("<h3>Capítulo 3 ·")
    j = pre.find('<div class="warning">', i)
    k = pre.find("</div>", j)
    entra = [int(x) for x in re.findall(r"<li><a [^>]*>Módulo (\d+) ·", pre[i:j])]
    sale = [int(x) for x in re.findall(r"<li><strong>Módulo (\d+) ·", pre[j:k])]
    frase = f"el parcial del corte i evalúa los módulos {entra[0]} a {entra[-1]}"
    a.exige(bool(entra and sale) and frase in t.lower() and f"los módulos {sale[0]} a {sale[-1]} —" in t.lower(),
            "el módulo 12 dice que el parcial del Corte I evalúa los módulos que el preparcial 1 anuncia, y que el resto es del Corte II",
            f"el preparcial dice {entra} y {sale}")
    # -- las pérdidas de las filas 5 y 8 cierran con la fila 1
    P = D["fuente"]["poblaciones"]
    for clave in ("con_educacion_madre", "con_estrato"):
        pr = P[clave]["pierde"]
        partes = sum(v for k, v in pr.items() if k not in ("n", "pct"))
        a.exige(partes == pr["n"] == P["cohorte"]["n"] - P[clave]["n"],
                f"las categorías que dejan fuera a la fila de «{clave}» suman lo que falta frente a la cohorte",
                f"{partes} / {pr['n']} / {P['cohorte']['n'] - P[clave]['n']}")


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
    citas_generadas(a)
    a.afirmaciones(AFIRMACIONES)
    prohibidas(a)
    cierra_el_corte_una_vez(a)
    remisiones(a)
    voz_expositiva(a)
    citas_con_entrada(a)
    coherencia_con_datos(a)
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
