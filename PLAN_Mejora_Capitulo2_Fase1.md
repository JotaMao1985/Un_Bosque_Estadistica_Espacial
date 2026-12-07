---
tipo: plan
curso: "[[20929 Estadística Espacial]]"
capitulo: "[[20929-02 CRS y georreferenciación]]"
fecha: 2026-12-03
estado: aprobado por Javier el 2026-12-03 (D1–D11 como se recomiendan; D3 según medida: polígonos simplificados si pesan < ~5 MB y no mueven las cifras, si no departamentos)
---

# Plan — Mejora del capítulo 2 · CRS y georreferenciación (Fase 1)

**Objetivo:** dejar el capítulo 2 correcto, con sus fuentes contrastadas, con un hilo que diga qué sistema
de referencia usa el curso desde aquí, con figuras que muestren lo que la prosa promete y con código y
ejercicios que el estudiante pueda ejecutar. Es el segundo capítulo con el método del capítulo 1
(`PLAN_Mejora_Capitulo1_Fase1.md`, publicado del PR #50 al #59).

## 1. El hueco — diagnóstico del 2026-12-03

Cinco lecturas independientes, cada una con su lente y sin conocer las otras. El detalle, con línea y
evidencia, está en `diagnostico_cap2/` (fuera de git; capturas en `diagnostico_cap2/capturas/`).

| # | Lente (modelo) | Qué se encontró | Detalle |
|---|---|---|---|
| C1 | Corrección y deducciones (Opus) | **43 hallazgos: 15 errores** (9 altos), 7 lagunas, 14 imprecisiones, 4 de código | `par_academico.md` |
| C2 | Fuentes (Sonnet) | **96 afirmaciones** (31 alta): 22 respaldadas, 29 que el corpus **matiza**, **7 que contradice**, 23 sin pasaje, 15 propias. 29 hallazgos (13 altos). El capítulo no tiene ni una cita | `fuentes.md`, `fuentes_inventario.tsv` |
| C3 | Hilo (Opus) | 32 hallazgos (10 altos). Buenas transiciones; **el capítulo no fija el CRS de trabajo** que el cap. 4 da por fijado; código no ejecutable desde fuera; crónica de producción en la prosa; «georreferenciación» no sale en la prosa; ~115 min sin duración declarada | `lector_estudiante.md` |
| C4 | Gráficas (Opus) | 10 simuladores y 7 mapas: todo dibuja y responde, pero **31 hallazgos** (10 altos): figuras que dicen otra cosa que su prosa, y un fallo de la **plantilla** en los mapas con vistas | `graficas.md`, `capturas/` |
| C5 | Práctica (Opus) | 25 hallazgos (7 altos). E2 no se puede hacer como está escrito; **la correcta es la opción más larga** en las 8 de una respuesta; la b) nunca es correcta; el M8 sin pregunta y la DE-9IM sin práctica | `ejercicios.md` |

**Lo que encontraron varias lecturas por separado** (la mejor señal de que es real):

- **«4326 y 9377 comparten el elipsoide GRS80»** (quiz de trampas, pie del simulador del M6): falso,
  4326 usa WGS 84 (1/f = 298,257223563) y 9377 GRS 1980 (298,257222101). Cuatro de cinco lecturas.
- **E2 no se puede hacer:** pide `st_buffer(x, (r/1000)/111.32)` en lon/lat sin apagar s2; con s2 (el
  defecto de sf) la distancia se toma en metros y sale un buffer de milímetros. La solución usa
  `sf_use_s2(FALSE)` y el enunciado no lo dice. Además, la causa del error que explica (el coseno) no es la
  que actúa: es la constante 111,32 km. Tres lecturas.
- **«Una geometría inválida devuelve área 0»** (M10 y su pregunta del quiz): solo vale para el lazo
  simétrico del ejemplo; uno asimétrico da 3 o 4 frente a 6,67 reparado. Y «dos vértices consecutivos
  repetidos invalidan el polígono» es falso (`st_is_valid` da TRUE). Tres lecturas.
- **«GDAL les quita las vocales a los nombres de campo»** (M7, quiz y auditor): lo hace `sf::st_write`
  con `abbreviate(minlength = 7)`, avisando; GDAL trunca y numera. **Es la causa del rojo del bloque #74**:
  anuncia `"dprtmnt"` (de una columna que el bloque no crea) e imprime `"d__2024"`, y el
  `suppressWarnings` del bloque oculta el aviso. Tres lecturas.
- **«Reetiquetar no da ningún aviso»** (M5) y «la coma decimal hace desaparecer filas sin ruido» (M8):
  en sf, `st_set_crs` avisa, `st_area` sobre lo reetiquetado da error con s2, `as.numeric` avisa y
  `st_as_sf` se detiene. El estudiante que ejecute verá lo contrario de lo que lee. Dos lecturas.
- **El simulador del buffer (M10)** rotula «grados sobre 4326» lo que es un buffer de 1 cm (s2 otra vez)
  y «área real sobre el elipsoide» lo que es el área plana de un polígono de 120 lados; «1000.00 m» escrito
  a mano. Dos lecturas.
- **El CRS de trabajo del curso no se fija**, y el código no corre desde fuera (`source("precalculo/…")`,
  `carga_municipios()`, `datos/procesado/`, estado que deja un módulo para otro). Dos lecturas.

**Otros errores de prioridad alta, de una sola lectura** (verificados con R y pyproj por quien los cuenta):
la diferencia esfera–elipsoide «mayor que la suma de los 1 078 municipios más pequeños» (suman la mitad del
país; caben 99); «una distancia promedia el achatamiento y un área lo acumula» (el propio JSON lo
contradice: −0,377 % frente a +0,4385 %); EPSG:3116 es solo la zona Bogotá y se compara a escala nacional;
el registro EPSG define 4326 con latitud primero y el módulo de la trampa lon/lat no lo dice; el mapa del
error de 3116 con paleta divergente sin centro (su descripción dice lo contrario de lo que se ve); la
figura de `etiquetar` del M5 afirma lo contrario de la tesis del módulo; en la final 5 un distractor
(número de sedes) correlaciona más que la respuesta dada por buena; «Snyder (1987) pp. 20-24» lleva página
sin ejemplar; «por eso el IGAC lo adoptó» atribuye al IGAC un motivo que ninguna fuente da; el syllabus no
dice «el error número uno de los modelos de lenguaje».

## 2. Restricciones verificadas

- **El HTML es artefacto:** `genera_cap2.R` → `cap2_datos.json` → `ensambla_cap2.py`, con `audita_cap2.py`,
  `audita_texto_cap2.py`, `prueba_auditor_cap2.py`, `prueba_ensambla_cap2.py` y `audita_citas.py` en verde
  al cerrar cada ronda. El capítulo pesa 678 KB.
- **El preparcial 1 lee `cap2_datos.json`** (`genera_preparcial1.R:77`): cada ronda que mueva cifras del
  cap. 2 lo regenera y audita, y corrige lo que enseñe mal. **El Taller 1 (caps. 1–2) ya se calificó: no se
  regenera.**
- **Un arreglo de la plantilla** (el ancho de los mapas con vistas, C4) obliga a reensamblar los 13
  documentos y medir sus topes; el PR #47 (idioma de los ejes de Chart.js, abierto desde el 4 nov) toca la
  misma plantilla.
- Este worktree tiene `datos/procesado/`: `genera_cap2.R` corre aquí.
- **Nada se publica sin tu visto bueno.**

## 3. Decisiones propuestas

Cada una lleva mi recomendación; las decides tú.

- **D1 · Las mismas cinco rondas que en el capítulo 1:** R1 errores → R2 gráficas → R3 estructura e hilo →
  R4 fuentes → R5 práctica, cada una con auditores en verde, revisión a 1280 y 375 px, commit y tu visto
  bueno. **Publicar R1 en cuanto esté**: hoy el capítulo enseña media docena de cosas falsas. *Recomendado.*
- **D2 · El CRS de trabajo del curso es EPSG:9377** (MAGNA-SIRGAS / Origen-Nacional), y el capítulo 2 lo
  dice con sus razones; 3116 se presenta como lo que es, la zona Bogotá del sistema anterior, y el peor caso
  de San Andrés se explica por estar fuera de su área de uso. Es lo que ya usan el cap. 5 y lo que el cap. 4
  da por hecho. *Recomendado.*
- **D3 · Código ejecutable desde fuera, como en el cap. 1:** los bloques y ejercicios leen
  `entrega/datos/` (lo que ya hay: `cap1_municipios`, `taller2_localidades`, `taller2_sedes`,
  `taller1_estaciones`), cada bloque se ejecuta solo (sin depender de lo que dejó otro módulo) y fija
  `sf_use_s2()` cuando importa. **El problema son los polígonos municipales** que piden el M4 y el E1: el
  26 nov decidiste no publicarlos (81,7 MB). Opciones: (a) publicar una versión simplificada de los
  polígonos, medida para que las cifras del M4 y del E1 no cambien más de lo declarado; (b) rehacer el M4 y
  el E1 sobre departamentos (33 polígonos, pocos MB); (c) dejar esos dos bloques como demostración no
  reproducible. *Recomiendo (a) si pesa menos de ~5 MB y las cifras aguantan; si no, (b).*
- **D4 · Descargar Snyder (1987),** *Map projections: A working manual* (USGS Professional Paper 1395,
  DOI 10.3133/pp1395, ya en el catálogo), del PDF abierto del USGS que localizó la lectura de fuentes, como
  ejemplar: destraba el teorema de Tissot, el 1859 y el «pp. 20-24», cinco hallazgos.
  *Recomendado; necesita tu visto bueno para la descarga.*
- **D5 · Instantáneas web oficiales** para lo que no está en ningún libro: fichas EPSG (vía `proj.db` y la
  base de PROJ, porque epsg.org bloquea), IGAC (Res. 471/2020 de 9377), RFC 7946 (GeoJSON), la
  especificación de GeoPackage, la documentación de GDAL (shapefile), la ayuda de sf y s2. *Recomendado.*
- **D6 · Lo que el capítulo dice de sf, s2 y GDAL se comprueba ejecutando**, no leyendo: cada afirmación
  sobre un aviso, un error o un comportamiento lleva su bloque o su control en `genera_cap2.R`, para que
  la próxima versión de sf no lo vuelva falso en silencio. *Recomendado.*
- **D7 · El fallo de la plantilla en los mapas con vistas** (el lienzo solo puede estrechar) se arregla en
  la plantilla, en R2, y se reensamblan los 13 documentos. Antes conviene decidir el **PR #47** (idioma de
  los ejes): fusionarlo primero evita rehacer el reensamblado. *Recomiendo fusionar el #47 antes de R2.*
- **D8 · Fuera la crónica de producción** («Fase 0 de este curso», «el generador», «el plan del curso
  permite…», «calculados por genera_soluciones.R») y la atribución falsa al syllabus. *Recomendado.*
- **D9 · No renumerar módulos.** El M1 gana un puente desde el cap. 1 y la definición de
  «georreferenciación»; el cierre vuelve a la tesis con las cifras; se declaran duraciones medidas.
  *Recomendado.*
- **D10 · Quiz:** se adopta la baraja con búsqueda de semilla del cap. 1 (la letra de la correcta repartida,
  ninguna letra correcta en todas las de varias respuestas), se igualan longitudes y se reescribe la final 5
  sobre el mecanismo que de verdad explica la reasignación (la distancia de cada sede a su borde,
  P = Φ(−d/σ), correlación 0,997 según la lectura C1), con su panel de deducción en el M9. *Recomendado.*
- **D11 · Quién hace qué:** como en el cap. 1 — una sola sesión escribe el capítulo; un redactor por ronda y
  un verificador de contexto limpio que no redactó (Opus); fuentes verificadas por Sonnet, con Opus en lo
  dudoso; R recalcula y la sesión maestra recomprueba.

## 4. Tareas

| # | Ronda | Tarea | Tam. | Depende |
|---|---|---|---|---|
| T1.1 | R1 | Geodesia: GRS80/WGS 84 (quiz y pie del M6); los «1 078 municipios» (`gen:588`); «la distancia promedia y el área acumula»; «más del doble» con 1,98; MAGNA–WGS84 «a nivel de centímetros» (es la transformación nula de PROJ); el desplazamiento (307, 304, −318) escrito a mano | M | D2 |
| T1.2 | R1 | sf y GDAL: los avisos que sí existen (M5, M8); `abbreviate` de sf y no GDAL (M7, quiz, auditor) y el bloque #74; `.cpg` y codificación; 4326 con latitud primero, `always_xy` y `OGC:CRS84` (M8) | M | D6 |
| T1.3 | R1 | Topología: área de una inválida (M10, caja y quiz final 8), vértices repetidos, el distractor de grados cuadrados | S | — |
| T1.4 | R1 | Buffers: E2 (s2, la causa real, el radio falso de 499,16 m), E4 (s2, «cientos de pares», 99,67 % y 0,3 % a mano, `dnearneigh` en km), E5 (0,028 frente a 0,0216) | M | D6 |
| T1.5 | R1 | 3116 como zona Bogotá (M4, E1, San Andrés); el CRS de trabajo del curso; «Dos municipios» frente a «Un solo municipio» | M | D2 |
| T1.6 | R1 | Preparcial 1: lo que lea mal del cap. 2, regenerado y auditado | S | T1.1–T1.5 |
| T2.1 | R2 | Plantilla: ancho de los mapas con vistas (y lo que comparta con otros capítulos); reensamblar los 13 | M | D7 |
| T2.2 | R2 | Figuras del cap. 2: paleta del error de 3116; buffer del M10 (s2, área real, radio de R); `etiquetar` del M5; la «primera vista» del M3; el M6 sin mandos y su eje truncado; el redondeo del M9; DE-9IM con su rejilla 3×3; ejes de latitudes desiguales | L | T2.1 |
| T2.3 | R2 | Figuras nuevas con datos que ya están en el JSON: dispersión del error por municipio frente a la distancia al meridiano (3116 frente a 9377); tasa de reasignación frente al mecanismo del M9 | M | T2.2, D10 |
| T3.1 | R3 | Arco: puente desde el cap. 1, «georreferenciación» y CRS definidos al entrar, el CRS de trabajo fijado, cierre con las cifras; duraciones medidas | M | R1 |
| T3.2 | R3 | Notación (a, b y k con un solo sentido; la tabla del M3 explicada); paneles de deducción: DE-9IM leída celda a celda, el error de la transversa de Mercator y las líneas de distorsión nula de 9377, el mecanismo del M9 | M | R1 |
| T3.3 | R3 | Código ejecutable desde fuera (D3): extracto, bloques autónomos, `lwgeom` en la instalación | L | D3 |
| T3.4 | R3 | Fuera la crónica de producción y la atribución al syllabus (D8) | S | — |
| T4.1 | R4 | Ejemplares: Snyder (D4) e instantáneas oficiales (D5), alta en Zotero | M | D4, D5 |
| T4.2 | R4 | Contrastar las 96 afirmaciones: corregir en la prosa las 29 que el corpus matiza y las 7 que contradice antes de citarlas; registro `contraste/cap2.yml`; citas visibles; lo que no se pueda contrastar, `pendiente` o `propia` | L | T4.1, R1–R3 |
| T5.1 | R5 | Quiz: baraja con semilla repartida, longitudes, final 5 reescrita, preguntas para el M8 y la DE-9IM (propuestas P1–P6 de C5) | M | R3 |
| T5.2 | R5 | Ejercicios: E1 sin la respuesta ya publicada en el M4, E3 que mida lo que el M8 promete, ejercicios para los M3, M5, M6, M7, M10 y M11 (propuestas X1–X6 de C5), todos con datos públicos y soluciones desde R | L | R3, T3.3 |

## 5. Criterios de aceptación

- Ningún hallazgo de prioridad alta de C1–C5 sin cerrar o declarar; cada uno anotado con su ronda.
- Los auditores del capítulo, `audita_citas.py --cierre` y `verifica_bloques.py` en verde (también el
  bloque #74, que hoy es el único rojo del arnés); el preparcial 1 con su auditor en verde.
- Cada bloque de código se ejecuta solo, fuera de la página, con los datos publicados.
- Cada ronda: un verificador independiente sobre el diff; capturas a 1280 y 375 px sin desbordes.

## 6. Riesgos

| Riesgo | Mitigación |
|---|---|
| Una versión nueva de sf cambia un aviso o un defecto y el texto vuelve a mentir | D6: cada comportamiento afirmado lleva su control en R |
| La plantilla cambia los 13 documentos y choca con el PR #47 | D7: decidir el #47 antes de R2 |
| El extracto de polígonos cambia las cifras del M4 y del E1 | D3: medir antes de elegir; si no aguantan, departamentos |
| El arreglo crea un error nuevo | Verificador que no redactó en cada ronda (en el cap. 1 encontró errores en lo «corregido» en casi todas) |
| Sin Snyder, R4 se queda corta en proyecciones | Lo que no se pueda contrastar queda `pendiente` con motivo, nunca rellenado |

## 7. Preguntas abiertas

1. ¿Apruebas D1–D11, o cambias alguna?
2. D3: ¿polígonos municipales simplificados (a), departamentos (b) o demostración (c)?
3. D4: ¿puedo descargar Snyder (1987) del USGS?
4. D7: ¿fusionamos antes el PR #47?

## 8. Enlaces

- Diagnóstico: `diagnostico_cap2/` (par_academico, fuentes y su inventario, lector_estudiante, graficas,
  ejercicios; capturas).
- Molde: `PLAN_Mejora_Capitulo1_Fase1.md`; capa de fuentes: `bibliografia/README.md`.
