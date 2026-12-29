#!/usr/bin/env python3
"""
audita_texto_cap4.py — auditor de prosa del capítulo 4

Material de Estadística Espacial 2026-II (20929). T3.3.

Copiado de `audita_texto_cap3.py`, que a su vez copia el molde del
capítulo 1. Toda la maquinaria vive en `audita_texto_base.py` y aquí solo
se declara **qué** comprobar, no **cómo**.

Qué comprueba, por encima:

  · que **toda cifra de la prosa** esté en `cap4_datos.json` o en
    `cap4_soluciones.json`;
  · que cada celda de las cinco tablas de solución diga lo que su JSON dice;
  · que el capítulo cubra los doce módulos que el §6 del plan le asigna;
  · que cite sus fuentes y sostenga las afirmaciones que tiene que hacer;
  · accesibilidad del marcado, los `.geomapa` y su presupuesto;
  · que la codificación no se haya roto (las tildes son el canario);
  · que los enlaces relativos existan.

EL PRESUPUESTO DE ESTE CAPÍTULO ES 150 KB DE GEOMETRÍA, NO 120, y es una
desviación declarada en T3.1 con una razón distinta de la del capítulo 3.
Allí eran 1 122 municipios de geometría de fondo que ninguna tolerancia
bajaba de 12 547 vértices. Aquí los 2 107 + 2 208 puntos **son el dato**:
un patrón puntual no se puede simplificar sin dejar de ser el patrón que
el capítulo 1 publicó. El archivo real usa 60,2 KB, el 40 % de lo
declarado — el presupuesto sobra, y aun así se comprueba, porque lo que
vigila no es el gasto de hoy sino el del día que alguien añada un mapa.

POR QUÉ ESTE CAPÍTULO SÍ LLAMA A `soluciones()` Y EL DEL 3 NO.
El capítulo 3 no la llama, y no es una decisión: es un olvido de T2.6 que
se ve desde aquí. Sus cuatro ejercicios publican tablas de paso con el
mismo marcado que las de los capítulos 1, 2 y 4, así que la comprobación
tiene sujeto y debería estar corriendo sobre ellas. Queda anotado en el
plan; arreglarlo es tocar el capítulo 3, que está cerrado y verificado, y
eso no cabe en T3.3.

EL TOPE DE PESO ES 960 KB, y no el de la casa (700), con la cuenta delante. En main fue
760 desde el 2026-10-02 sin que cambiara el contenido: al reensamblar para recoger la regla
del botón puesto con colores forzados y en papel (2.9 KB, PR #13) entraron también los
6.8 KB del simulacro del Quiz 2 que el capítulo no había recogido (de 693.5 a 703.2 KB).
Subió a 820 cuando la animación de K y g de los módulos 8 y 9 se fusionó con esa plantilla
(2026-10-07):

  · el documento pesa **801 KB**: 693 de antes; 7 del simulacro y 7 de los bloques de
    colores forzados y papel de los PR #13 y #14, que llegan al reensamblar; **86 de los
    dos motores en línea** (`anim2d.js`, 42 KB, y `kanillo2d.js`, 44, con la densidad de
    comentarios del repo; no se minifican); 3 de las coordenadas crudas de los tres
    canónicos, y 5 de prosa y montaje. La auditoría de las cinco animaciones (2026-10-02)
    sumó 8 de esos KB: la región viva, los anuncios y el texto sin veredictos;
  · la cota que ata esta comprobación a su arnés es **por encima del tamaño y por debajo
    de ese tamaño + 312 KB**, porque `prueba_texto.py` la tumba inyectando 320 000 bytes:
    801 < 820 < 1113;
  · 820 deja **19 KB de margen**, el mismo orden que los capítulos 3 y 6: sitio para una
    corrección y poco para un ensamblado desbocado. El motor es lo que pesa, y un motor
    más grande es una decisión que se verá aquí, no un descuido.

SUBIÓ A 850 KB el 2026-11-02, cuando cada mapa ganó «Describir el mapa» —lo que se ve en él,
para quien no lo ve: dónde se apiñan las sedes, cuánto se separan las células, dónde están
los grumos—. Estaba a 0.9 KB del tope desde los lienzos descritos (PR #37):

  · el documento pesa **826 KB**: 819 de antes; **3.4 del motor** del `.geomapa` en la
    plantilla (la descripción en dos nodos), **1.2 de los hechos que R publica** en `visto`
    (la densidad por zona de los dos mapas de sedes y sus claros, el círculo vacío más grande)
    y **1.9 de las siete descripciones**;
  · la cota con el arnés: 826 < 850 < 1138;
  · 850 deja **24 KB de margen**. Es explicación, y el peso vuelve a ceder ante ella.


SUBIÓ A 960 KB el 2026-11-17, con las reglas compartidas de las gráficas en la plantilla
(R2, T2.1: la fusión profunda de `crearGraficoLinea`, la leyenda al pie y la letra de la casa en
todos los gráficos, el suelo de la letra de los rótulos y el color de las marcas del `.geomapa`).
El documento no cambió una palabra y se pasaba del tope de 850:

  · pesa **863 KB**: 826 de antes y **37 de la plantilla**, casi todo comentario
    —por qué cada regla, que es lo que evita que se deshaga—;
  · la cota con el arnés: 863 < 960 < 1175;
  · 960 deja **97 KB de margen**, y es a propósito más que otras veces. El criterio lo
    fijó Javier: el peso nunca recorta explicación, y el tope se sube de una vez hasta donde el
    arnés sigue mordiendo, no de 20 en 20. Quedan rondas de mejora sobre esta misma plantilla.

El 2026-12-07 entró el formato de los números de los gráficos (el bloque `numeroGrafico()` de
la plantilla, PR #47): de 903.0 a **905.6 KB**; la cota con el arnés, 905.6 < 960 < 1217.6, y
quedan 54 KB de margen. El tope no se mueve.

El 2026-12-27 entraron por fin los siete rojos de la auditoría R2 de octubre (la rama del PR #31,
que se había quedado sin fusionar): la banda del 95 % de `cap4-envolvente` en los tres patrones
(V01), que es casi todo el peso, la segunda línea de `cap4-cuadrantes` (V02), las parejas y el p de
Monte Carlo del módulo 6 (V05) y la prosa. El mínimo y el máximo siguen en el JSON porque los lee el
abanico del módulo 8. De 926.5 a **939.8 KB**; el tope no se mueve.

SUBIÓ A 1 260 KB el 2026-12-28, con la ronda de gráficas (R2, T2.1 y T2.2): las figuras nuevas
—las realizaciones de CSR, la rejilla sobre Bogotá, las distancias de G y F, los pesos de una
pareja y la envolvente formándose— y sus datos, que salen de R y viajan en el JSON. El documento
pesa **1105 KB**. Es explicación mostrada, y el peso cede ante ella; el tope se sube de una vez.

SUBIÓ A 1 650 KB el 2026-12-29 (R5 · T5.2): once ejercicios, uno por módulo, cada uno con su
pista, su tabla y el código en R y en Python que da las cifras. El documento pesa **1339 KB** y la
cota con el arnés es 1339 + 312 = 1651. El mismo criterio: la explicación no se recorta.

Uso:  python3 precalculo/audita_texto_cap4.py
Devuelve 1 si algo falla.
"""
from __future__ import annotations

import re
import sys

from audita_texto_base import Auditor

# El tope de peso de ESTE capítulo. La aritmética, en el encabezado.
TOPE_CAP4_KB = 1650.0

# Cifras que NO son resultados: identificadores, años, códigos y versiones.
ESTRUCTURALES = {
    "20929",                                   # el código de la asignatura
    # Los años de la bibliografía y de las citas del texto
    "2026", "2025", "2024", "2023", "2022", "2021", "2019", "2015", "2014",
    "2013", "2011", "1993",
    # Los dos artículos de la J que cita el módulo 7 (2026-09-17)
    "1996", "1997",
    # El contraejemplo de Baddeley y Silverman que cita el módulo 8
    # (2026-09-23): sin declararlo, el año pasaba solo porque algún valor
    # del JSON redondea a 1984, que es la clase de acierto que no se quiere.
    "1984",
    "4.0",                                     # CC BY-NC-ND 4.0
    "2.ª",                                     # la edición de Bivand et al.
    # La máquina del precálculo, que el módulo 10 declara al publicar tiempos
    "4.4.1", "20",                             # R 4.4.1 · aarch64-apple-darwin20
    # Números pequeños de estructura (módulos, capítulos, semanas, k)
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12",
}

# El temario que el §6 del plan le asigna al capítulo 4, módulo a módulo.
# Tokens largos a propósito: buscar «k» daría OK dentro de cualquier cosa.
#
# OJO CON `japanesepines`: el §6 nombra los tres canónicos por su nombre de
# `spatstat.data`, pero la PROSA de este capítulo los llama «pinos
# japoneses» y el identificador solo aparece dentro de los bloques `<pre>`,
# que el auditor retira antes de buscar. Exigir el identificador daría MAL
# sobre un capítulo que sí cubre el tema. Se busca lo que el capítulo dice.
DEBE_CUBRIR = [
    # Módulo 1 — qué es un proceso puntual
    ("qué es un proceso puntual", "proceso puntual"),
    ("el objeto ppp", "ppp"),
    ("la ventana de observación", "ventana de observación"),
    ("las dos ventanas del patrón colombiano", "perímetro urbano"),
    ("el descarte silencioso de puntos fuera de la ventana", "quedan"),
    # Módulo 2 — la intensidad
    ("la intensidad λ", "intensidad"),
    ("el estimador por conteo", "n entre el área"),
    # Y que los conteos no deciden si lo es (auditoría R2, V03): el marcador
    # era «no tiene una sola», la conclusión que el módulo 5 dice que el χ²
    # no puede sacar y que la trampa 3 marca incorrecta.
    ("que λ puede no ser constante, y los conteos no lo deciden", "los conteos no lo dicen"),
    # Módulo 3 — los tres regímenes
    ("el régimen aleatorio", "aleatorio"),
    ("el régimen regular", "regular"),
    ("el régimen agregado", "agregado"),
    ("los pinos japoneses", "pinos japoneses"),
    ("las células de cells", "cells"),
    ("las secuoyas de redwood", "redwood"),
    ("el índice de Clark-Evans", "clark-evans"),
    # Módulo 4 — CSR
    ("CSR y su nombre completo", "complete spatial randomness"),
    ("el proceso de Poisson homogéneo", "poisson homogéneo"),
    ("las dos propiedades definitorias", "dos propiedades"),
    ("que n cambia entre realizaciones", "no tienen por qué tener el mismo n"),
    # Módulo 5 — el test de cuadrantes
    ("el test de cuadrantes", "test de cuadrantes"),
    ("el estadístico χ² y sus grados de libertad", "grados de libertad"),
    ("su supuesto de esperanza por celda", "esperanza menor que 5"),
    ("los dos patrones con el mismo χ²", "el mismo reparto por celda"),
    # Módulo 6 — el tamaño del cuadrante
    ("el índice de dispersión", "índice de dispersión"),
    ("que esto es el MAUP otra vez", "maup"),
    ("el efecto de escala del capítulo 3", "efecto de escala"),
    # Módulo 7 — G y F
    ("la función G", "g(r)"),
    ("la función F del espacio vacío", "espacio vacío"),
    ("la distancia al vecino más próximo", "vecino más próximo"),
    ("los puntos coincidentes del patrón colombiano", "puntos coincidentes"),
    ("el convenio de Kaplan-Meier en r = 0", "kaplan-meier"),
    # Lo que entró el 2026-09-17
    ("la curva común de G y F bajo CSR", "es la misma"),
    ("de dónde salen los sitios de F", "rejilla"),
    ("la función J de van Lieshout y Baddeley", "función j"),
    ("la G y la F por muestra reducida", "muestra reducida"),
    # Módulo 8 — la K de Ripley
    ("la función K de Ripley", "ripley"),
    ("la transformación L de Besag", "besag"),
    ("que bajo CSR K vale πr²", "parábola"),
    # Lo que entró el 2026-09-23, a petición de Javier
    ("la definición de K como vecinos esperados entre λ", "punto típico"),
    ("las piezas del estimador de K", "las piezas del estimador"),
    ("por qué el estimador lleva n(n − 1)", "los otros"),
    ("la cuenta de K a mano a 1 km", "la cuenta a 1 km"),
    ("las ventajas y desventajas de K", "ventajas y desventajas de k"),
    ("que K supone estacionariedad, y no isotropía", "isotropía"),
    ("el alcance de r que elige spatstat", "un cuarto del lado corto"),
    # Módulo 9 — la correlación de pares
    ("la correlación de pares g(r)", "correlación de pares"),
    ("que K es acumulativa y arrastra", "acumulativa"),
    ("que g mira el anillo y no el disco", "anillo"),
    # Lo que entró con la animación de K y g (2026-10-02)
    ("el disco de un punto, en el mapa", "el disco, punto a punto"),
    ("por qué K arrastra, en el mapa", "por qué k arrastra se ve en el mapa"),
    # Lo que entró el 2026-09-24, a petición de Javier
    ("los ocho resúmenes del capítulo lado a lado", "los ocho resúmenes"),
    # «qué cuenta» a secas ya lo da el título «Qué cuenta K» del módulo 8.
    ("qué cuenta cada resumen, antes de su dirección", "dice qué cuenta cada uno"),
    ("el punto ciego de cada resumen", "lo que no ve"),
    # Módulo 10 — efectos de borde
    ("los efectos de borde", "efectos de borde"),
    ("la corrección de borde", "corrección de borde"),
    ("la corrección de traslación", "traslación"),
    ("la corrección isotrópica de Ripley", "isotrópica"),
    ("qué pasa si el borde se ignora", "sin corregir"),
    ("el coste medido de cada corrección", "segundos"),
    # Módulo 11 — envolventes
    ("las envolventes de simulación", "envolvente"),
    ("el número de simulaciones", "nsim"),
    ("qué NO es el p-valor de una envolvente", "banda puntual"),
    ("el test de desviación global", "desviación global"),
    ("el test dclf y el MAD", "dclf"),
    ("el p-valor mínimo 1/(nsim+1)", "1/(nsim+1)"),
    ("el nivel de la banda por defecto, 2/(nsim+1)", "2/(nsim+1)"),
    # R4 · T4.1 — lo que las fuentes obligaron a corregir
    ("que la nula de la envolvente es compuesta", "se llama compuesta"),
    ("que con n libre el contraste suele ser conservador", "conservador"),
    ("el remedio de fijar el número de puntos", "con el mismo número de puntos que el dato"),
    ("que la banda es de aceptación y no un intervalo de confianza", "no es un intervalo de confianza"),
    ("que con n libre se rechaza menos de lo anunciado", "rechaza csr menos veces de lo que dice"),
    ("que el contraste condicionado a n es exacto", "el contraste condicionado a n sí es exacto"),
    ("la medición del nivel, con su orden", "con n libre rechaza csr el"),
    ("que dado n las posiciones no dependen de λ", "las posiciones no dependen"),
    ("que el p publicado con n libre peca por alto", "algo mayor que el verdadero"),
    ("que los contrastes del capítulo simulan con n libre", "simulan con n libre"),
    ("que h no es lo que se suaviza a cada lado de r", "ese h no es lo que se suaviza"),
    ("que los duplicados pesan también lejos de r = 0", "pesan también más lejos"),
    ("que los duplicados no cambian F", "la f no cambia"),
    ("que el segundo tope de r no viene del borde", "que no viene del borde"),
    ("la regla tradicional, más de 5 puntos esperados", "más de 5 puntos esperados"),
    ("que los pinos japoneses son compatibles con CSR", "compatibles con csr"),
    # Módulo 12 — cierre
    ("la envolvente convexa como ventana del ejercicio 1", "envolvente convexa"),
    ("la corrección de Donnelly que el dato real no admite", "donnelly"),
    ("el enlace hacia el suavizado del capítulo 5", "suavizado"),
]

# Tokens largos: «ford» solo daría OK dentro de «Oxford», pero aquí no hay
# ninguna; «mad» sí es peligroso —cabe en «madre»— y por eso no está.
FUENTES = [
    "ripley", "besag", "clark-evans", "diggle", "loosmore", "ford",
    "kaplan-meier", "donnelly",
    "baddeley", "cressie", "pebesma", "bivand", "moraga", "giraldo",
    "spatstat",
]

# R4 · T4.1: las obras que el capítulo nombra a través de una <cite> generada. El texto de la cita no es
# prosa para el auditor, así que se comprueba la <cite> misma, con su localizador.
CITAS_GENERADAS = [
    ("vanlieshout1996nonparametric", "Lieshout", "p. 275"),
    ("bedford1997remark", "Bedford", "p. 276"),
    ("baddeley1984cautionary", "Silverman", "p. 211"),
    ("baddeley2015spatial", "Baddeley", "p. 388"),
    ("baddeley2015spatial", "Baddeley", "p. 390"),
    ("baddeley2015spatial", "Baddeley", "p. 208"),
    ("cressie1993statistics", "Cressie", "p. 432"),
]


def citas_generadas(a) -> None:
    print("\n=== Las obras que el capítulo cita, con su <cite> generada ===")
    for clave, apellido, loc in CITAS_GENERADAS:
        dentro = re.findall(r'<cite class="cita" data-ref="' + re.escape(clave) + r'"([^>]*)>(.*?)</cite>',
                            a.doc, re.S)
        a.exige(any(apellido in txt and f'data-loc="{loc}"' in at for at, txt in dentro),
                f"cita a {apellido.lower()}, {loc} (una <cite> de {clave} con su texto generado)",
                f"{len(dentro)} <cite> de {clave}")


# Las afirmaciones que este capítulo TIENE que hacer. Si una desaparece en
# una reescritura, el capítulo deja de decir lo que el plan le encarga y
# nadie se entera: el HTML seguiría siendo válido y la consola limpia.
AFIRMACIONES = [
    ("dice que la ventana forma parte del estimador y no lo acompaña",
     "forma parte de él"),
    ("declara que una λ sin su ventana no es verdadera ni falsa, sino incompleta",
     "ni verdadera ni falsa"),
    ("avisa de que ppp() descarta puntos con un aviso fácil de pasar por alto",
     "fácil de pasar por alto"),
    ("dice que un solo número describe el patrón solo si λ es constante",
     "si λ es constante"),
    ("nombra la firma de Poisson: media y varianza valen lo mismo",
     "firma de poisson"),
    ("declara que una R sola, sin saber cuánto se mueve el azar, no dice nada",
     "no dice nada"),
    ("dice exactamente qué es lo que el χ² no mira",
     "dentro de su celda"),
    # Lo que de la escala menor que la celda le llega al χ² y lo que no
    # (auditoría R2, V06). Exigía «ciego a toda estructura de escala menor
    # que el cuadrante», que es falso para el agrupamiento: unos grumos
    # pequeños vuelven desiguales los conteos y el χ² los detecta.
    ("dice que los grumos pequeños le llegan por los conteos y una regularidad suave no",
     "una regularidad suave a esa escala apenas los mueve"),
    ("dice que pasar el test de cuadrantes no certifica aleatoriedad",
     "no certifica aleatoriedad"),
    ("repite la lección del capítulo 3: la escala es parte del resultado",
     "parte del resultado"),
    ("distingue G, que mira desde los puntos",
     "mira desde los puntos"),
    ("de F, que mira desde el espacio vacío",
     "mira desde el espacio vacío"),
    ("declara que un patrón con duplicados no es un proceso puntual simple",
     "no es un proceso puntual simple"),
    ("dice que Kaplan-Meier vale cero en r = 0 por convenio, no por el dato",
     "por convenio"),
    ("dice que un sitio fuera de la ventana no es hueco",
     "está sin observar"),
    ("lee Bogotá como exceso respecto de CSR y no como atracción",
     "exceso de vecinos cercanos y de huecos"),
    ("avisa de que J = 1 no certifica CSR",
     "no certifica que el patrón sea csr"),
    ("avisa de que la J estimada tiembla, y más como cociente",
     "porque es un cociente"),
    ("dice que K se mide en unidades de área",
     "unidades de área"),
    ("avisa de que la raíz de Besag no detiene el ensanche en Bogotá",
     "la raíz lo contiene, no lo detiene"),
    ("dice que una K pegada a πr² no prueba CSR",
     "es compatible con csr, no la prueba"),
    ("explica que g mira el anillo y no el disco",
     "no el disco"),
    # La sección de los ocho resúmenes (2026-09-24). Las tres primeras son
    # las correcciones al cuadro que Javier trajo de otra fuente; si una
    # reescritura las pierde, la tabla vuelve a leer K como si fuera g.
    ("dice que la agregación no mueve a todos los resúmenes hacia arriba",
     "no mueve a todos hacia arriba"),
    ("dice que las direcciones de la tabla valen a la escala de la estructura",
     "a la escala de la estructura"),
    ("dice que solo la referencia de G y F lleva λ",
     "lleva λ dentro"),
    ("dice que J no necesita λ en ningún sitio",
     "no la necesita en ningún sitio"),
    ("dice que ninguno de los ocho dice por qué se aparta el patrón",
     "ninguna de las ocho dice"),
    ("dice que ignorar el borde no añade ruido sino dirección",
     "no añade ruido"),
    ("da la razón del signo del sesgo",
     "solo puede contar de menos"),
    # R1b
    ("dice que la corrección de borde no recupera vecinas",
     "no recuperan ninguna vecina concreta"),
    ("distingue el marco de muestreo de la frontera real",
     "frontera real"),
    ("dice que en lo que mide huecos el borde empuja hacia el otro lado",
     "no va hacia el mismo lado"),
    ("dice que «g vuelve a 1» no es un diámetro de grumo",
     "no es el diámetro de un grumo"),
    ("dice que el valor de g en el último nodo lo produce también el azar",
     "lo produce también el azar"),
    ("dice que el DCLF compara con la teórica y no con la media simulada",
     "no la media de las simuladas"),
    ("dice que a nivel fijo se gana estabilidad y no estrechez",
     "deja de temblar"),
    ("dice cómo comprobar Fest() en la instalación propia",
     "se comprueba en una línea"),
    ("dice que plot() sí dibuja los puntos descartados",
     "las sigue dibujando"),
    ("declara que el χ² de R es a dos colas",
     "dos colas"),
    ("dice que la regla de las 5 no es una frontera",
     "es una guía, no una frontera"),
    ("dice que con un patrón no se separan intensidad y agrupamiento",
     "pueden ser imposibles de separar si no se añade un supuesto"),
    ("dice hacia dónde empuja ese sesgo",
     "más regular de lo que es"),
    ("declara que lo caro de la isotrópica es el borde y no el número de puntos",
     "lo que se paga es el borde, no n"),
    # R3: antes exigía «no es un atajo silencioso», frase editorial retirada (lec:C4-17); ahora exige lo que
    # la frase decía, sin la justificación.
    # R3 · T3.1 a T3.3 (2026-12-28).
    ('presenta el proceso como mecanismo aleatorio y el patrón como su realización', 'proceso puntual es el mecanismo aleatorio que produce localizaciones'),
    ('dice que del proceso solo se observa un patrón', 'del proceso no se ve nada más que el patrón'),
    ('retoma lo que el capítulo 1 ya presentó', 'el capítulo 1 ya presentó el patrón puntual'),
    ('define la estacionariedad por traslación', 'si trasladarlo no cambia su distribución'),
    ('define la isotropía por giro', 'tampoco cambia al girarlo'),
    ('estacionario implica λ constante', 'de la estacionariedad se sigue que λ es constante'),
    ('y no al revés, con contraejemplo', 'lo contrario no se sigue'),
    ('el contraejemplo agrupado de igual intensidad', 'un proceso agrupado de la misma intensidad'),
    ('el módulo 1 enuncia las cuatro decisiones', 'hay que tomar cuatro decisiones que cambian el resultado'),
    ('el módulo 4 marca la referencia como la segunda', 'la segunda de las cuatro decisiones: la referencia'),
    ('el módulo 6 marca la escala como la tercera', 'la tercera de las cuatro decisiones: la escala'),
    ('el módulo 10 marca el borde como la cuarta', 'la cuarta de las cuatro decisiones: la corrección del borde'),
    ('el módulo 12 cierra las cuatro', 'el módulo 1 anunció cuatro decisiones'),
    ('deduce que la varianza de Poisson es su media', 'la varianza binomial np(1 − p) tiende a np'),
    ('la independencia se deduce de las dos propiedades', 'no es una tercera propiedad de csr, se deduce de las dos'),
    ('el sesgo sin corregir es negativo en el intervalo', 'es negativo para todo r de ese intervalo'),
    ('la media de la k sin corregir no depende de n', 'no depende de n porque se divide'),
    ('G y F suponen estacionariedad', 'las dos se definen para un proceso estacionario'),
    ('K supone estacionariedad', 'la definición supone un proceso estacionario'),
    ('g hereda el supuesto de K', 'hereda de k el supuesto de estacionariedad'),
    ('K no pide isotropía, la esconde', 'k no pide que el proceso sea isotrópico'),
    # La verificación de la R3 sembró 15 errores y 13 pasaban (R3_verificacion.md, V2): desde aquí, uno por uno.
    ('dice que en Bogotá la estacionariedad no se da por hecha', 'en bogotá ese supuesto no se puede dar por hecho'),
    ('y por qué: si cambia λ no es estacionario', 'si lo que cambia es λ, el proceso no es estacionario'),
    ('pero la dependencia sola no lo impide', 'si lo que falla es la independencia entre las sedes, podría serlo'),
    ('D4: los conteos no dicen cuál de las dos falla', 'los conteos no dicen cuál de las dos es'),
    ('el contraejemplo NO es estacionario', 'tiene λ constante en todas partes y no es estacionario'),
    ('G y F se definen bajo estacionariedad', 'para un proceso estacionario, y así la distribución de esas distancias es la misma'),
    ('la varianza binomial es menor que la media', 'su varianza np(1 − p), menor que la media'),
    ('el área de la unión es la suma', 'como |c| = |a| + |b|, la exponencial se parte en dos'),
    ('y su intervalo de validez', 'y para r ≤ 1 la integral sobre el disco'),
    ('la muestra reducida cuenta los de más adentro', 'los puntos, o los sitios, que quedan a más de r del borde'),
    ('Kaplan-Meier usa la cota por debajo', 'su distancia verdadera es mayor que la del borde'),
    ('la isotrópica supone además isotropía', 'pide algo más, que el proceso sea isotrópico (módulo 2)'),
    ('de m² a km² se multiplica por un millón', 'multiplicar por un millón la pasa a sedes por km²'),
    ('la licencia de las sedes es la suya', 'versión 12.25, cc by-sa 4.0)'),
    ('la de las ventanas es la suya', 'de la secretaría distrital de planeación (cc by 4.0)'),
    ('la de los patrones canónicos es la suya', 'canónicos salen del paquete 3.1-9 de r (gpl (>= 2))'),
    ('presenta las correcciones de G y F en el módulo 10', 'las correcciones de g y de f'),
    ('la g cruda tampoco corrige el borde', 'la cruda tampoco corrige el borde'),
    ('la diferencia con pcf no es el borde', 'no la explica el borde'),
    ('declara el tramo largo y una pausa', 'los módulos 7 a 9 son el tramo largo'),
    ('dice que en Python los ejercicios añaden matplotlib', 'y los de sus ejercicios, en python'),
    ('dice que las ventanas van transformadas', 'con cambios: cada capa se unió en un solo polígono'),
    ("declara la corrección elegida en vez de abaratarla en silencio",
     "es una decisión del analista, que se declara"),
    ("dice que la banda de la envolvente es puntual, r por r",
     "para cada r por separado"),
    ("mide cuántas simulaciones nulas se salen de su propia banda",
     "todas eran nulas por construcción"),
    ("dice que el p-valor mínimo es aritmética y no convención",
     "es aritmética"),
    ("declara que subir nsim con la banda por defecto cambia de contraste",
     "cambia de contraste"),
    ("dice que por eso la banda se ensancha en vez de estrecharse",
     "se ensancha"),
    ("declara que el estadístico y el rango de r son decisiones del analista",
     "una decisión del analista"),
    ("avisa de que la envolvente convexa decide y además lo esconde",
     "su contorno lo fijan las sedes más extremas"),
    ("dice que la corrección canónica de Donnelly no existe para esta ventana",
     "no está disponible aquí"),
    # Las de la animación de K y g (2026-10-02). La primera es el mecanismo de la
    # acumulación; la segunda, lo que la animación deja ver con cifras: donde g ya
    # volvió a 1, K sigue por encima. La tercera y la cuarta impiden leer la cuenta del
    # anillo dibujado como si fuera g, y el peso como si adivinara vecinos.
    ("dice por qué K arrastra: un disco grande contiene a los pequeños",
     "un disco grande contiene a todos los pequeños"),
    ("dice que donde g ya volvió a 1, K vale todavía más que πr²",
     "vale allí todavía"),
    ("avisa de que la cuenta del anillo dibujado y g no tienen por qué coincidir",
     "no tienen por qué coincidir"),
    ("dice que sin el peso el borde solo puede esconder vecinos",
     "solo puede esconder vecinos"),
    # La auditoría de las cinco animaciones (2026-10-02): el desacuerdo entre el anillo y g es sobre todo el BORDE (las
    # 28 parejas del anillo en r = 0.145 dan 0.81 sin peso y 0.99 con el de traslación; pcf, 0.997), no solo el núcleo; y
    # la animación pone etiquetas a desviaciones que solo la envolvente del módulo 11 puede juzgar.
    ("dice que pcf corrige el borde con el mismo peso de traslación",
     "corrige el borde con el mismo peso de traslación"),
    ("dice que la animación no juzga si una desviación es ruido: eso es la envolvente",
     "lo dice la envolvente del módulo 11, no la animación"),
    # R2 (gráficas): las lecturas de las figuras nuevas
    ("dice que dibujar la banda en L − r no cambia el veredicto", "el veredicto es exactamente el mismo"),
    ("dice que en G cada punto aporta un escalón", "cada punto aporta un escalón a g"),
    ("dice que el recorte pesa desde la rejilla más gruesa", "el recorte pesa desde la rejilla más gruesa"),
    ("dice que con 19 los cuantiles no llegan al 5 %", "los cuantiles dejan fuera la más alta y la más baja"),
    ("dice que el azar puro tiene grumos y huecos", "el azar puro tiene grumos y huecos"),
    ("dice que las correcciones no dibujan vecinos nuevos", "ninguna de las tres dibuja un vecino nuevo"),
    ("la diferencia de nivel entre n libre y n fijo no es ruido, y es pequeña", "no es ruido"),
    ("distingue el nivel puntual del global en la envolvente", "el global, no lo controla la banda"),
    ("ata los residuos de la rejilla al χ²", "la suma de los residuos al cuadrado"),
    ("dice cuántas sedes no caben en el eje de los regímenes", "no caben en el eje"),
]

# Si la codificación se rompe, las tildes no desaparecen: se convierten en
# otra cosa. Se exigen cadenas CONCRETAS que este capítulo usa de verdad.
#
# El «−» (U+2212) SÍ va aquí, al revés que en el capítulo 3: este publica
# «L(r) − r» en la prosa, así que el signo largo existe en el documento. El
# «≤» NO va: el capítulo lo escribe como `\leq` dentro de KaTeX y nunca
# como carácter suelto, así que exigirlo daría MAL sobre un capítulo
# intacto — la trampa que el auditor del capítulo 2 dejó anotada.
# Frases retiradas por falsas (R1b). Se buscan en el documento ENTERO
# —prosa, cuestionarios y JavaScript—, sin etiquetas y en minúsculas.
PROHIBIDAS = [
    "un solo número solo",
    # R4 · T4.1: lo que ninguna fuente leída sostiene o la fuente desmiente.
    "slivnyak", "al menos 5 puntos esperados", "todos los estimadores de este capítulo lo suponen",
    "que son los aleatorios", "que son aleatorios", "japoneses son aleatorios",
    "es un intervalo al 95", "es el más antiguo", "la que traen los libros", "1 de los libros",
    "desde hace cincuenta años", "en casi todos los libros", "los libros de texto hacen estas cuentas",
    "que está estabilizada en varianza", "spatstat recomienda leer",
    "salen de el ", "sale de el ",
    # R3 (2026-12-28): frases editoriales, de tuteo y de crónica retiradas.
    # Y las de la verificación: la causa falsa de que Bogotá no se dé por estacionaria, y el tuteo que quedaba.
    "ese supuesto no se da por bueno", "pero fíjate en los pinos", "el código no elige por ti",
    "suponiendo lo mismo: que fuera", "son la versión para puntos de lo que",
    'las tres decisiones que este capítulo', 'cuatro piezas —una ventana', 'una sola idea desde el módulo 1', 'esas cuatro cosas', 'guarda ese número', 'guarda esa palabra', 'guarda esta frase', 'anótalo, porque', 'léelo despacio', 'detente en esa media', 'míralos antes', 'recorre los cinco', 'recorre los tres patrones', 'recórrelos antes', 'pon ahora el simulador', 'sigue en las sedes y mira', 'llamaremos', 'llamemos', 'acabamos de comparar', 'ya lo vimos', 'podemos creernos', 'porque no es una nota de estilo', 'está por dos razones', 'por eso se escribe en las dos', 'a propósito: lo que se lee', 'decirlo cuesta menos', 'no es un atajo silencioso', 'sería anunciar una cifra', 'discute en serio', 'sus dos vecinas caen', 'va a costar dinero', 'las preguntas del capítulo la cobra', 'va a cobrarse', 'patrón colombiano', 'máquina del precálculo', 'no es necesariamente tu caso', 'antes de usarlas en la tuya', 'primer nodo del barrido', 'último nodo dibujado', 'primer nodo del simulador', 'que aquí se usa sin demostrar', 'lo primero es la estacionariedad', 'constante y que la dirección no',
    "le devuelve a cada una las vecinas", "le devuelve a cada sede",
    "faltan vecinos, nunca sobran", "faltan siempre, nunca sobran",
    "empuja siempre hacia", "es el tamaño de los grumos",
    "el dibujo se ve igual", "en el mismo edificio", "en 40 sitios",
    "las doce opciones", "mideloo", "el capítulo los recorre",
    "3.3 a 3.10", "un centenar de contrastes", "la media de las simuladas; el mad",
    "que en la máquina del precálculo devuelve", "máquina del precálculo fest", "el exceso no se acaba",
    "se estrecha: de", "no tienen el mismo n.", "no tienen el mismo n:",
    "cuánto se mueve su r", "empuja a las demás", "las plántulas brotan cerca",
    "cada célula ocupa un sitio y empuja", "rompe el supuesto",
    "rechaza con rejilla 5×5", "justo donde empieza el capítulo 5",
    "ponerla a prueba", "pesos de 0 o 1", "nadie los ha observado",
    "vecinos que nadie observó", "cuenta de más cada pareja",
    "donde se acaba la estructura", "no de la corrección de borde",
    "este archivo no trae sedes", "no es una banda más estrecha",
    "en ese r la de borde da",
    # R2 (gráficas): textos que describían las figuras de antes
    "rojo si baja de 0.95", "en gris discontinuo", "naranja discontinua",
    "no hay leyenda: el color lo explica", "en gris punteado su referencia", "la gris, más fina",
    "en rojo los tamaños que rechazan al 5 % y en gris los que no", "el color de las barras",
    "la línea gris del 1", "para qué sirve la curva gris", "a la escala de k no se ve",
    "la barra es su distribución", "y la k de csr en gris", "se separa de la gris",
    "la k teórica de csr en naranja",
    "cada segmento es un escalón", "cerca del 5 % de las curvas", "el recorte casi no pesa",
    "las barras rojas", "las cifras no caben dentro de cada celda", "esa cifra no es del patrón colombiano",
]


# El texto plano del núcleo no lleva las fórmulas, así que una fórmula cambiada no la veía ninguna afirmación (R3, V2).
FORMULAS = [
    ("la integral del sesgo de borde lleva UN |W|", r"\int_{\|h\|\leq r} \frac{|W \cap (W+h)|}{|W|}\,dh$$"),
    ("los tres términos del sesgo en el cuadrado", r"= \pi r^2 - \frac{8r^3}{3} + \frac{r^4}{2}$$"),
    ("λ(u) es el límite de E[N(du)]/|du|", r"\lambda(u) = \lim_{|du| \to 0} \frac{\mathbb{E}[N(du)]}{|du|}$$"),
    ("E[N(A)] es la integral de λ(u)", r"\mathbb{E}[N(A)] = \int_A \lambda(u)\,du"),
    ("el límite de la binomial es la Poisson de media λ|A|",
     r"P(N(A) = k) \to \frac{(\lambda|A|)^k}{k!}\,e^{-\lambda|A|}$$"),
]


def formulas(a) -> None:
    crudo = " ".join(a.ruta.read_text(encoding="utf-8").split()).replace("&amp;", "&")
    for que, f in FORMULAS:
        a.exige(crudo.count(f) == 1, que, f)


def frases_retiradas(a) -> int:
    crudo = a.ruta.read_text(encoding="utf-8")
    plano = " ".join(re.sub(r"<[^<>]{0,200}>", "", crudo).split()).lower()
    vivas = [f for f in PROHIBIDAS if f in plano]
    for f in vivas:
        print(f"  MAL  frase retirada que sigue en el documento: «{f}»")
    if not vivas:
        print(f"  OK   ninguna de las {len(PROHIBIDAS)} frases retiradas está en el documento")
    return len(vivas)


CADENAS = [
    "λ", "χ²", "√", "²", "−", "×", "—", "–", "«", "»", "·",
    "ó", "í", "é", "ñ", "á", "¿",
    "aleatoriedad", "isotrópica", "traslación", "envolvente", "función",
    "Bogotá", "Distrito Capital", "Sumapaz", "Clark-Evans", "Kaplan-Meier",
]

# Las órdenes de KaTeX que este capítulo escribe de verdad. Aquí la lista
# NO va vacía —al contrario que en el capítulo 3, que es de decisiones y no
# lleva álgebra—: éste publica cinco fórmulas y son suyas. Si una
# reescritura las convierte en imagen o en texto plano, esto lo dice.
ORDENES = [
    r"\hat{\lambda}", r"\frac", r"\sum", r"\sqrt", r"\pi",
    r"\chi^2", r"\mathbf{1}", r"\leq", r"\bar{d}",
]


def main() -> int:
    a = Auditor(
        capitulo="capitulo-4-patrones-puntuales.html",
        var_entorno="CAP4_HTML",
        # El RESUMEN de la animación (5 cifras), y no su JSON grande: las coordenadas y las
        # cuentas traen cientos de decimales que dejarían colar por azar enteros cortos
        # inyectados (la lección del capítulo 6).
        jsons=["cap4_datos.json", "cap4_soluciones.json", "cap4_kanillo2d_resumen.json"],
        estructurales=ESTRUCTURALES,
        # LA DESVIACIÓN DECLARADA (T3.1): 150 KB, no 120. Los puntos del
        # patrón son el dato, no geometría de fondo simplificable.
        presupuesto_geomapa_kb=150.0,
        # Los cortes de clase que el HTML incrusta salen de AQUÍ, no del
        # JSON de cifras. Va por su propio parámetro para que sus decenas de
        # miles de coordenadas no entren en el índice de la prosa.
        json_mapas="cap4_mapas.json",
        # Las curvas, celdas y puntos de las figuras se dibujan, no se citan.
        clave_dibujo="fig",
    )
    print(f"\n=== audita_texto_cap4.py · {a.ruta.name} ===")
    a.cifras()
    a.soluciones("cap4_soluciones.json")
    a.temario(DEBE_CUBRIR)
    a.fuentes(FUENTES)
    a.afirmaciones(AFIRMACIONES)
    formulas(a)
    citas_generadas(a)
    a.accesibilidad()
    a.geomapas()
    a.decimales_con_punto()
    a.formulas_escapadas()
    a.codificacion()
    a.enlaces()
    a.coherencia(CADENAS, ORDENES)
    a.peso(TOPE_CAP4_KB)
    vivas = frases_retiradas(a)
    codigo = a.cierre()
    return 1 if vivas else codigo


if __name__ == "__main__":
    sys.exit(main())
