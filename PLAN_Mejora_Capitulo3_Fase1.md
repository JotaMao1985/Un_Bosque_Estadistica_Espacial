---
tipo: plan
curso: "[[20929 Estadística Espacial]]"
capitulo: "[[20929-03 Cartografía temática y MAUP]]"
fecha: 2026-12-14
estado: aprobado por Javier el 2026-12-14 (D1–D11, tal como se recomiendan)
---

# Plan — Mejora del capítulo 3 · Cartografía temática y MAUP (Fase 1)

**Objetivo:** que el capítulo 3 quede correcto, que sus figuras muestren lo que la prosa promete, que sus mecanismos (MAUP y
falacia ecológica) se deduzcan de verdad, que tenga fuentes contrastadas, que se apoye en lo que el estudiante trae de los caps.
1 y 2, y que su código y sus ejercicios corran con los datos publicados.

Es el tercer capítulo con el método de los anteriores (`PLAN_Mejora_Capitulo1_Fase1.md` y `PLAN_Mejora_Capitulo2_Fase1.md`).

## 1. El hueco: diagnóstico del 2026-12-14

Se hicieron cinco lecturas independientes, cada una con su lente y sin conocer las otras. El detalle, con línea y evidencia,
está en `diagnostico_cap3/`, fuera de git; las capturas están en `diagnostico_cap3/capturas/`.

| # | Lente (modelo) | Qué se encontró | Detalle |
|---|---|---|---|
| C1 | Corrección y deducciones (Opus) | **34 hallazgos: 15 errores** (9 altos), 10 imprecisiones, 6 lagunas, 1 de código | `par_academico.md` |
| C2 | Fuentes (Sonnet) | **78 afirmaciones**: 29 respaldadas, 19 que el corpus **matiza**, **5 que contradice**, 17 sin pasaje y 8 propias. 23 hallazgos (9 altos). El capítulo no tiene ni una cita | `fuentes.md`, `fuentes_inventario.tsv` |
| C3 | Hilo (Opus) | 32 hallazgos (9 altos). No se apoya en el cap. 1 (que ya enseña el MAUP), 8 de 18 bloques no corren fuera del repo, 19 primeras personas del plural, ninguna duración declarada | `lector_estudiante.md` |
| C4 | Gráficas (Opus) | 34 hallazgos (9 altos). Todo dibuja y responde, y la animación del gerrymandering está bien. Pero el Olson no se ve, el dot density se lee al revés, el módulo de color no pinta ningún color y la curva del M8 oculta la dispersión | `graficas.md`, `capturas/` |
| C5 | Práctica (Opus) | 23 hallazgos (11 altos). La práctica son 8 preguntas y 4 ejercicios, sin pistas ni código. La forma delata la correcta en 5 de 6. Hay dos claves con un mecanismo falso, y los ejercicios no corren desde fuera y repiten la prosa | `ejercicios.md` |

**Lo que encontraron varias lecturas por separado** (la mejor señal de que es real). Los cuatro primeros los recomprobé contra el
JSON y los datos:

- **Head/tails tiene 2 clases, y el M4 lo cuenta como si tuviera 5.** «De dos municipios en alerta a 225, o a ninguno»: el
  «ninguno» sale de `sum(v == 5)` (`gen:441`), y la clase alta de Head/tails tiene 498 municipios, que es lo que pinta el mapa de
  al lado.
  - La matriz de discordancia compara números de clase entre esquemas con distinto número de clases. Su par más concordante
    (3,66 %) y el más discordante (80 %) son, los dos, pares con Head/tails.
  - Los 224 «estables» son exactamente el primer quintil.
  - Los 291 «camaleones» del E1 bajan a 167 sin Head/tails.
  - El preparcial 1 hereda estas cifras.
  - Cuatro lecturas.
- **La «prueba» del ponderador en el M9 lo desmiente** (M9, recuadro y E3). Al quitar el ponderador, la brecha entre zonas
  arbitrarias y contiguas no se cierra: pasa de 0,1465 a 0,2906. Las dos familias usan el mismo ponderador, así que lo que las
  separa es la contigüidad. Las zonas arbitrarias reproducen la correlación de las piezas que agregan. Tres lecturas.
- **El mecanismo del efecto escala del M8 es falso, y la pregunta 6 lo da por bueno.**
  - Repartir a los estudiantes al azar en grupos del tamaño de los municipios deja r en 0,361 (la individual es 0,363).
  - r sube porque la parte de la covarianza que hay entre municipios (21,4 %) supera la de las varianzas (8,9 % y 14,9 %).
  - La propia escalera baja en el peldaño municipal (0,303), y no dice que no pondera.
  - Tres lecturas.
- **«Los extremos del mapa de tasas los ocupan municipios con muy pocos datos»** (M2 y E2) es falso en el extremo alto. Los 20 de
  mayor puntaje tienen una mediana de 924 estudiantes, frente a 262 en el país, y solo uno tiene menos de 50. En el extremo bajo,
  5 de 20 tienen menos de 50. Además, el M2 compara un número de estudiantes con un puntaje medio, no un conteo con su tasa.
  Tres lecturas.
- **El código no corre desde fuera.** Ocho de los dieciocho bloques y los E2–E4 leen `datos/procesado/`, `precalculo/cache/`,
  `precalculo/salidas/` o el propio auditor `audita_cap3`. El E4 pide un CSV que no está en git, y el capítulo no enlaza nada de
  `entrega/datos/`. Ya están ahí `cap1_municipios.gpkg` (con `desercion`) y `cap1_nc.gpkg` (con `SID74`), que reproducen el M1 y
  el M3. Tres lecturas.
- **«tmap, ggplot2 y GeoPandas obligan a declarar el esquema»** (M6) es falso: tmap 4.2 usa `pretty` con 5 clases,
  `scale_fill_fermenter` corta solo y GeoPandas pinta sin clases. «Los tutoriales de tmap 3 no corren aquí» también es falso:
  corren con avisos de migración. El bloque de ggplot2 que se anuncia no existe. Tres lecturas.
- **Los cartogramas.**
  - «Bogotá es el país entero» no se cumple en ninguno de los tres: ocupa el 14,3 % en Olson y Dorling y el 3,4 % en el contiguo.
  - «El contiguo no puede ser exacto» tampoco: con `prepare = "none"` llega a 0,999. Se estanca en 0,82 por el `prepare =
    "adjust"` por defecto.
  - El Olson ocupa ~1 % del lienzo.
  - El bloque de Python del M7 asigna los estudiantes a los departamentos por posición (32 de 33 mal), e imprime `1.0` porque
    Olson es proporcional con cualquier vector (recomprobado).
  - Tres lecturas.
- **La falacia ecológica y la P7.** La retroalimentación de la P7 dice que la variación por zonificación supera «cualquier error
  de muestreo». Su sd (0,098) es menor que el error de r con 33 unidades (≈ 0,13). Dos lecturas.
- **El capítulo no se apoya en lo que el estudiante trae.**
  - El cap. 1 ya enseña el MAUP con sus dos efectos, y SID74 como conteo extensivo. El M8 presenta el MAUP como nuevo, con otro
    mecanismo, y el M3 mapea SID74 en crudo justo después de «Normalizar o mentir».
  - El M2 promete que el cap. 7 separará un punto caliente de un municipio con pocos datos, y el cap. 7 dice que no puede.
  - Dos lecturas.

**Otros altos, de una sola lectura** (cada uno verificado por quien lo cuenta):

- «Solo las secuenciales sobreviven a todo»: bajo protanopía, Blues conserva 11,20 ΔE, menos que Set1, RdYlGn y Dark2.
- R contra Python no es solo el lado cerrado de los cuantiles: en desviación estándar y Head/tails, mapclassify usa otro
  algoritmo (Head/tails da 8 clases en Python y 2 en R).
- El dot density se lee al revés sobre el coropleto.
- El módulo de color compara siete paletas sin dibujar ninguna, y el conmutador de daltonismo queda activo sin aviso.
- Los módulos del MAUP no dibujan ninguna zonificación de Colombia.
- El M11 atribuye «2011-2020» a Lum e Isaac (2016), y la lección del HOLC está discutida (Fishback et al.); los dos casos pasaron
  porque la guarda solo exige `fuente` y `url` no vacías.
- No hay procedencia ni licencias de los datos (MEN, ICFES, DANE y geoBoundaries); los caps. 1 y 2 sí las tienen.
- La forma del quiz delata la correcta: la c) es correcta en 3 de 6 y la b) nunca; la de varias respuestas tiene una sola falsa,
  que es la más larga.
- La retroalimentación de la P3 d) es falsa: redondear sí cambia el mapa, con 55 municipios a un decimal y 240 a enteros.

**Bien y comprobado:** las 4 006 particiones del gerrymandering y su reparto (134, 2 944 y 928), por enumeración propia; la
discrepancia de cuantiles por el lado cerrado; la consola limpia en los 12 módulos; ningún desborde a 375 px; las descripciones
de los mapas.

## 2. Restricciones verificadas

- **El HTML es un artefacto.** La cadena es `genera_cap3.R` → `cap3_datos.json` y `cap3_mapas.json` → `ensambla_cap3.py`, y las
  soluciones salen de `solucion_cap3` (`genera_soluciones.R`). Al cerrar cada ronda tienen que estar en verde `audita_cap3.py`,
  `audita_texto_cap3.py`, `prueba_auditor_cap3.py`, `prueba_ensambla_cap3.py` y `audita_citas.py`.
- **El capítulo pesa 870 KB, con un tope de 900.** El tope se sube una sola vez, hasta tamaño + 312 KB, como en los anteriores.
- **El preparcial 1 lee `cap3_datos.json`** (los m1 y m2 del cap. 3). Cada ronda que mueva cifras lo regenera y lo audita.
- **El Quiz 1 (caps. 3 y 4.1–4.5) y el Taller 3 ya se repartieron: no se regeneran.**
- **El cap. 7 llama «el problema de los números pequeños del capítulo 3»** a algo que el 3 no nombra. Arreglar el M2 obliga a
  ajustar esa frase del cap. 7, con su auditor.
- **Un arreglo de la plantilla** (la leyenda sin la caja «sin dato» y sin agrupar miles) obliga a reensamblar los 13 documentos
  y a medir sus topes.
- Los microdatos Saber 11 del ICFES son CC BY-SA 4.0 (`precalculo/FUENTES.md`, ficha del portal): se pueden publicar, con
  atribución.
- **Nada se publica sin tu visto bueno.**

## 3. Decisiones propuestas

Cada una lleva mi recomendación; las decides tú.

- **D1 · Las mismas cinco rondas.** R1 errores → R2 gráficas → R3 estructura e hilo → R4 fuentes → R5 práctica. Cada una con
  verificador de contexto limpio, auditores en verde, revisión a 1280 y 375 px, commit y tu visto bueno. **Publicar R1 en cuanto
  esté.** *Recomendado.*
- **D2 · Head/tails sale de las comparaciones con k = 5.** La matriz de discordancia, los estables, el municipio volátil, la clase
  alta y el E1 se calculan sobre los cuatro esquemas que entregan las k clases pedidas. Head/tails se enseña aparte, como el
  esquema que no deja elegir k (y en el que R y Python ni siquiera coinciden en cuántas clases da). Una guarda en R detiene el
  guion si un esquema no entrega k. La alternativa, comparar por clase relativa, pierde la lectura directa de «clase 1 frente a
  clase 5». *Recomendado.*
- **D3 · Los mecanismos del M8 y del M9 se reescriben sobre lo que miden los datos.**
  - **M8:** la descomposición de la covarianza y las varianzas en «entre» y «dentro», con el contraste de los grupos al azar
    (r = 0,361), en un panel de deducción. La escalera, ponderada y sin ponderar, y dicho.
  - **M9:** la contigüidad como lo que separa las dos familias, y la «prueba» del ponderador fuera.
  - La P6, la P7 y el E3 se rehacen en consecuencia.

  *Recomendado.* Es el corazón del capítulo y hoy enseña dos mecanismos falsos.
- **D4 · El problema de los números pequeños (M2), con el dato.**
  - El M2 dice lo que el dato muestra: un embudo de puntaje medio frente a n, con la dispersión por tamaño. El extremo bajo tiene
    algo de eso; el alto, no.
  - Le pone nombre a la tasa «con algo que controle el tamaño».
  - Se distingue «conteo» de «puntaje medio».
  - La promesa al cap. 7 se reescribe sobre lo que el 7 sí hace, y se ajusta la frase del 7.

  *Recomendado.*
- **D5 · Código ejecutable desde fuera, como en los caps. 1 y 2.**
  - Los bloques y los ejercicios leen solo `entrega/datos/`: `cap1_municipios.gpkg` y `cap1_nc.gpkg`, que ya están, y un extracto
    nuevo `cap3_*`.
  - El extracto lleva los municipios con conteo y puntaje, la educación de la madre, los departamentos y la submuestra de Saber
    11 que pide el E4 (CC BY-SA, con atribución).
  - Cada bloque corre solo, y el de Python del M7 empareja por código y no por posición.

  *Recomendado; si prefieres no publicar microdatos, el E4 se rehace sobre los agregados.*
- **D6 · Fuentes.**
  - El núcleo (MAUP, sus dos efectos, «no es monótono», falacia ecológica) se ancla en lo que **ya está en el corpus**: Moraga §5.5,
    Cressie p. 285 y Gehlke y Biehl pp. 169-170.
  - Se buscan ejemplares legítimos (DOI o ISBN en página oficial; descarga solo si es abierta) de Robinson 1950, Openshaw 1984,
    Jenks 1967, Brewer et al. (ColorBrewer), Olson 1976, Dorling 1996, Dougenik et al. 1985, Machado et al. 2009, Lum e Isaac
    2016 y Fishback et al.
  - Lo que no tenga ejemplar queda como lectura recomendada o `data-via`, nunca con localizador.
  - Los casos del M11 se reescriben a lo que se pueda contrastar.
  - Se añade el bloque de procedencia y licencias de los datos.

  *Recomendado; cada descarga, con tu visto bueno.*
- **D7 · Lo que el capítulo dice de tmap, ggplot2, classInt, mapclassify y cartogram se comprueba ejecutando**, con un control
  en `genera_cap3.R`, como el `captura()`/`exige()` del cap. 2. Así una versión nueva no vuelve falso el texto en silencio. Esto
  incluye las clases que da cada esquema, el lado cerrado, `pretty` por defecto, la compatibilidad de tmap 3 y el `prepare` de
  `cartogram_cont`. *Recomendado.*
- **D8 · Gráficas.**
  - Que se vean los cartogramas (encuadre propio).
  - Dot density legible: puntos claros con borde, o sobre un fondo neutro.
  - El M5 dibuja las paletas y simula el daltonismo en un mapa del propio módulo, con aviso cuando la simulación sigue activa.
  - El M8 dibuja la dispersión real de r por número de zonas, no solo la banda de la media.
  - Los M8–M9 muestran una zonificación de Colombia.
  - El M3, los dos mapas de R y Python lado a lado, sobre la tasa.
  - Los mapas, con `lectura` y `altoMax`, como en el cap. 2.
  - En la plantilla, la caja «sin dato» y el agrupado de miles en la leyenda, con los 13 documentos reensamblados.

  *Recomendado.*
- **D9 · Estructura.**
  - No se renumeran los módulos.
  - El M1 gana un puente desde el cap. 1 (MAUP y SID74) y el cap. 2 (9377).
  - El M8 retoma el MAUP del cap. 1 en vez de presentarlo como nuevo.
  - El cierre vuelve a la tesis con las cifras.
  - Voz impersonal (fuera las 19 primeras personas del plural).
  - Fuera los restos de producción («anexo del módulo 3», «el plan»).
  - Se declaran duraciones medidas.
  - Se refuerzan el M6 y el M10, que son los más delgados.

  *Recomendado.*
- **D10 · Práctica, al nivel del cap. 2.**
  - Las preguntas de trampa repartidas por los módulos, el quiz final con `TEMAS_QUIZ`, `guardas_del_quiz` y la baraja de
    `baraja_opciones.py`, y `modulo` en cada pregunta para que «qué repasar» funcione.
  - Los M6, M7 y M11 con pregunta.
  - El M12 de 4 a unos 10 ejercicios con pista, tabla de pasos y código de R y Python, sin repetir la prosa. Las propuestas
    P1–P7 y X1–X6 de C5 son el punto de partida.

  *Recomendado.*
- **D11 · Quién hace qué, como en los caps. 1 y 2.**
  - Una sola sesión escribe el capítulo, con un redactor por ronda (Opus) y un verificador de contexto limpio que no redactó.
  - Las fuentes las verifica Sonnet a ciegas, con Opus en lo dudoso.
  - R recalcula y la sesión maestra recomprueba.

## 4. Tareas

| # | Ronda | Tarea | Tam. | Depende |
|---|---|---|---|---|
| T1.1 | R1 | Clasificación: Head/tails fuera de las comparaciones con k = 5 (M4, matriz, estables, volátil, clase alta), «o a ninguno» y las cifras escritas en letra; R contra Python más allá del lado cerrado (sd y Head/tails); «R usa [a, b)» es de classInt; la guarda que detiene si un esquema no entrega k | M | D2, D7 |
| T1.2 | R1 | Mecanismos: M8 (covarianza entre y dentro, grupos al azar, escalera ponderada y dicho), M9 (contigüidad, la prueba del ponderador fuera), la P7 y su error de muestreo | M | D3 |
| T1.3 | R1 | M2 y números pequeños: lo que el dato muestra, conteo frente a puntaje medio, y la promesa al cap. 7 con su frase en el 7 | S | D4 |
| T1.4 | R1 | M5 y M6: «solo las secuenciales sobreviven», «obligan a declarar», tmap 3 en 4.2, el bloque de ggplot2 que falta | S | D7 |
| T1.5 | R1 | M7: Bogotá «el país entero», «el contiguo no puede ser exacto», el lado de los hexágonos (69,3 km y no 120), los 16,5 km del dot density, y el Python del M7 que empareja por posición | S | D7 |
| T1.6 | R1 | M11: los casos de Lum e Isaac y del HOLC reducidos a lo contrastable, y «el signo lo decide un puñado» | S | D6 |
| T1.7 | R1 | Preparcial 1 regenerado y auditado con las cifras nuevas del M4 | S | T1.1 |
| T2.1 | R2 | Plantilla: la caja «sin dato» y el agrupado de miles en la leyenda numérica, y los títulos de mapa del ensamblador; reensamblar los 13. Añadido en la pasada visual de R1 (2026-12-15): `.key-insight` no tiene estilo y sus 9 recuadros (7 en el cap. 4) salen como texto corriente pegado al párrafo siguiente; y la columna de rótulos fija de `fila_rotulo()` (tablas de solución incluidas) falta en los demás capítulos | M | — |
| T2.2 | R2 | Figuras: cartogramas visibles, dot density legible, el M5 con paletas y mapa de daltonismo, la dispersión real del M8, la zonificación de Colombia en los M8–M9, R y Python lado a lado en el M3, `lectura` y `altoMax`, rótulos en español | L | T2.1, R1 |
| T2.3 | R2 | Figuras nuevas con datos que ya están en el JSON: el embudo del M2 y la descomposición del M8 | M | T1.2, T1.3 |
| T3.1 | R3 | Arco: puentes a los caps. 1 y 2, el M8 retoma el MAUP del cap. 1, el cierre con cifras, y el M6 y el M10 reforzados; duraciones medidas | M | R1 |
| T3.2 | R3 | Términos y notación: «tasa» y «puntaje medio», k de clases y k de zonas, la codificación de la educación de la madre, las siete poblaciones conciliadas | S | R1 |
| T3.3 | R3 | Código ejecutable desde fuera (D5): extracto `cap3_*` en `entrega/datos/`, bloques autónomos y `verifica_bloques --fuera` | L | D5 |
| T3.4 | R3 | Voz impersonal, fuera la crónica de producción, procedencia y licencias de los datos | S | — |
| T4.1 | R4 | Ejemplares (D6) y su alta en Zotero; instantáneas web de lo oficial | M | D6 |
| T4.2 | R4 | Contrastar las 78 afirmaciones: corregir antes de citar las 19 que el corpus matiza y las 5 que contradice; `contraste/cap3.yml`, citas visibles y `data-afirma`; lo que no se pueda contrastar queda `pendiente` o `propia` | L | T4.1, R1–R3 |
| T5.1 | R5 | Quiz: trampas por módulo, finales con cobertura de los 11 módulos, baraja, guardas de forma, `modulo` en cada pregunta, claves comprobadas | M | R3 |
| T5.2 | R5 | Ejercicios: unos 10 con pista, pasos y código de R y Python que leen solo `entrega/datos/`, sin repetir la prosa, con soluciones desde R y su auditor | L | R3, T3.3 |

## 5. Criterios de aceptación

- Ningún hallazgo de prioridad alta de C1–C5 queda sin cerrar o declarar, y cada uno lleva anotada su ronda.
- Los auditores del capítulo, `audita_citas.py --cierre`, `verifica_bloques.py --fuera` y el auditor del preparcial 1, en verde.
- Cada bloque de código se ejecuta solo, fuera de la página, con los datos publicados.
- Cada comportamiento de paquete que el capítulo afirma lleva su control en R.
- Cada ronda: un verificador independiente sobre el diff, y capturas a 1280 y 375 px sin desbordes.

## 6. Riesgos

| Riesgo | Mitigación |
|---|---|
| Al reescribir los mecanismos del M8 y del M9 se cuela otro mecanismo falso | Que lo deduzca el panel con cifras de R, y que el verificador lo recalcule desde los datos |
| Quitar Head/tails cambia cifras que lee el preparcial 1 | T1.7 lo regenera y lo audita en la misma ronda |
| La plantilla cambia los 13 documentos | Reensamblar y medir los topes en T2.1, antes de las figuras del cap. 3 |
| Sin ejemplares, R4 se queda corta en cartografía | El núcleo de MAUP ya tiene corpus; lo demás queda `pendiente` o como lectura recomendada, nunca rellenado |
| Una versión nueva de tmap, classInt o cartogram vuelve falso el texto | D7: un control en R por cada comportamiento afirmado |
| El arreglo crea un error nuevo | Un verificador que no redactó en cada ronda; en los caps. 1 y 2 encontró errores en lo «corregido» casi siempre |

## 7. Decisiones de Javier (2026-12-14)

1. **D1–D11, aprobadas tal como se recomiendan** («Sí, todas»).
2. D5: la submuestra de Saber 11 se publica en `entrega/datos/` (CC BY-SA 4.0, con atribución), como recomienda D5.
3. D6: se buscan ejemplares legítimos y se dan de alta en Zotero; **cada descarga se le consulta antes** a Javier (R4).

## 8. Enlaces

- Diagnóstico en `diagnostico_cap3/`:
  - `par_academico.md`;
  - `fuentes.md` y su inventario;
  - `lector_estudiante.md`;
  - `graficas.md`;
  - `ejercicios.md`;
  - las capturas, y el encargo común en `ENCARGO_comun.md`.
- Moldes: `PLAN_Mejora_Capitulo1_Fase1.md` y `PLAN_Mejora_Capitulo2_Fase1.md`. Capa de fuentes: `bibliografia/README.md`.
