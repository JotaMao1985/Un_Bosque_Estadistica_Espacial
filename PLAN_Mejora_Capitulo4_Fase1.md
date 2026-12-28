---
tipo: plan
curso: "[[20929 Estadística Espacial]]"
capitulo: "[[20929-04 Patrones puntuales]]"
fecha: 2026-12-27
estado: aprobado por Javier el 2026-12-27 (D1–D12, tal como se recomiendan)
---

# Plan — Mejora del capítulo 4 · Patrones puntuales (Fase 1)

**Objetivo:** que el capítulo 4 deje de enseñar los errores que ya se conocían y los que han aparecido ahora; que defina lo que
usa; que sus figuras muestren lo que la prosa promete; que tenga fuentes contrastadas; y que su código y sus ejercicios corran con
los datos publicados.

Es el cuarto capítulo con el método de los anteriores (`PLAN_Mejora_Capitulo1_Fase1.md`, `…2…` y `…3…`).

## 1. El hueco: diagnóstico del 2026-12-27

### Lo primero: los siete errores graves de octubre siguen publicados

La auditoría de octubre encontró siete errores graves (V01–V07). Se corrigieron el 27 de octubre en dos commits (11aac54 y
2bba99d), pero **ese trabajo se quedó en el PR #31, que nunca se fusionó**. Hoy está en conflicto con `main`. Los estudiantes
siguen leyendo la versión con los errores. Lo mismo pasa con las diapositivas: sus arreglos están en los PR #33 y #35, también
abiertos y en conflicto.

El rescate es barato. Una fusión de prueba da nueve conflictos en el código, casi todos de texto que se añadió en el mismo sitio
desde los dos lados; el resto son archivos generados, que se rehacen.

### Las cinco lecturas

Cada una con su lente y sin conocer las otras. El detalle, con línea y evidencia, está en `diagnostico_cap4/`, fuera de git.

| # | Lente (modelo) | Qué se encontró | Detalle |
|---|---|---|---|
| C1 | Corrección y deducciones (Opus) | 26 hallazgos, 8 altos: 13 errores, 9 imprecisiones, 4 lagunas | `par_academico.md` |
| C2 | Fuentes (Sonnet) | 96 afirmaciones: 52 respaldadas, 15 que el corpus matiza, **8 que contradice**, 10 sin pasaje y 11 propias. 16 hallazgos, 5 altos. El capítulo no tiene ni una cita | `fuentes.md`, `fuentes_inventario.tsv` |
| C3 | Hilo (Opus) | 23 hallazgos, 3 altos. **Ninguno de los 22 bloques corre copiado tal cual** | `lector_estudiante.md` |
| C4 | Gráficas (Opus) | 23 hallazgos, 6 altos. Todo dibuja y responde, pero cuatro figuras llevan una referencia o un rótulo falso | `graficas.md`, `capturas/` |
| C5 | Práctica (Opus) | 24 hallazgos, 10 altos. 12 preguntas y 5 ejercicios, sin pistas, datos ni código | `ejercicios.md` |

### Lo más grave

Los marcados con ✔ los recalculé aparte, con guiones propios.

**Errores de octubre que siguen vivos** (arreglados en el PR #31):

- **La banda del M11 no es la que se mide** (V01). ✔ Se dibuja el mínimo y el máximo de 999 simulaciones, que es un nivel del
  0.2 %. El texto la llama «intervalo al 95 %» y da un porcentaje de salidas medido contra otra banda que no se ve. De la del
  95 %, los pinos se salen en 4 de 513 distancias; el texto dice que en ninguna. Cuatro lecturas.
- **La línea del histograma del M2 no es «lo que daría una λ constante»** (V02). Trata las 65 celdas como si midieran lo mismo.
  En el tramo de 0 a 5 sedes dibuja 0.0 celdas; con las áreas reales se esperan 13.1 y se observan 17. Dos lecturas, con cálculos
  independientes.
- **«λ no es constante» se da por demostrado** (V03), y el propio quiz marca esa conclusión como incorrecta.
- **La trampa 2 tiene una clave falsa** (V04): el mismo χ² no obliga a que los conteos coincidan. El simulacro del M13 da por
  bueno el contraejemplo.
- **Dos mecanismos falsos del χ²** (V05 y V06).
  - «Es ciego a toda estructura menor que el cuadrante»: con grumos veinte veces menores que la celda rechaza prácticamente
    siempre. ✔ 300 de 300. Tres lecturas.
  - El p empeora al afinar la rejilla «porque se rompe el supuesto»: con Monte Carlo, que no usa ese supuesto, también empeora. ✔
- **`cap4-kg` tiene dos ejes y una sola línea de CSR** (V07). ✔ En las células, esa línea queda a la altura de K/K teórica = 0.60.

**Errores que octubre no vio:**

- **La corrección de borde «le devuelve a cada sede las vecinas que el borde le escondía»** (M8, M10 y E5). ✔ En Bogotá esas vecinas
  se conocen: hay 102 sedes fuera del perímetro. A 5 868 m la corrección añade 426 654 parejas ponderadas y las reales son 12 372.
  Lo que hace es suponer que el proceso sigue igual fuera, y el perímetro urbano no es un marco de muestreo: es donde se acaba la
  ciudad.
- **«La distancia a la que g regresa a 1 es el tamaño de los grumos»** (M9). ✔ En un proceso de Thomas la g teórica se acerca a 1
  sin cruzarlo. Baddeley, Rubak y Turner advierten que «la escala de interacción» no está bien definida en general. Dos lecturas.
- **El test global DCLF se describe contra la media de las simuladas** (M11 y E4). ✔ El que se ejecuta compara con la curva
  teórica. Las cifras no cambian; la explicación sí.
- **El átomo de K en r = 0 se atribuye a la corrección de borde** (M10). ✔ Depende de cómo se llame a `Kest()`: pedida sola, la K sin
  corregir vale 6 839 en r = 0; pedida junto con la de traslación, vale 0.
- **«El dibujo se ve igual» cuando `ppp()` descarta puntos** (M1). `plot()` sí los dibuja, y avisa.
- **«79 sedes repartidas en 40 sitios»** (M7): son 39 sitios. ✔ El 40 cuenta repeticiones. El cap. 5 ya lo dice bien. Dos lecturas.
- **E3: fuera del perímetro «no vive nadie».** Hay 102 sedes, 24 de ellas en Sumapaz.
- **E4 pide «cinco p-valores» y son cuatro**; «las doce opciones» del M6 son dieciséis. Dos lecturas.
- **E2 usa una rejilla que rompe la regla de los M5 y M6** (2.84 árboles esperados por celda en las 25) y no lo dice.
- **Se avisa de que `Fest()` «devuelve distancias falsas» en la máquina del precálculo.** Es un defecto de esa instalación. Dicho así,
  quien lee no sabe si le afecta.

**Lo que falta:**

- **Las definiciones.** El M1 se titula «Qué es un proceso puntual» y solo define el patrón. No se definen el proceso, λ(u), la
  estacionariedad ni la isotropía, y K, G, F, J y g las suponen. Dos lecturas.
- **El apoyo en el cap. 1**, que ya definió el patrón, la ventana y λ. El M1 los presenta como nuevos.
- **Dos figuras centrales.** Nunca se ve una realización de CSR (el azar puro tiene grumos y huecos), ni la rejilla sobre Bogotá, de
  la que hablan los M2 y M6.
- **La fuente y la licencia de los datos.** Las sedes son de la SED (CC BY-SA 4.0) y el perímetro, de la SDP (CC BY 4.0). Las dos
  licencias exigen atribución. Tampoco se dice de dónde salen los patrones de `spatstat`.
- **La práctica de leer curvas.** Ninguna pregunta ni ejercicio pide leer una G, F, J, K, L, g o envolvente. Los M2, M3, M4, M7, M8 y M9
  no tienen ejercicio.
- **Las duraciones.** No se declaran; medidas, 168 minutos.

**De los naranjas y amarillos de octubre**, casi todos siguen vivos. Cada informe trae su lista, con la línea de hoy.

**Bien y comprobado:** las 95 cifras que anuncian los bloques, corridos dentro del repositorio; las definiciones de G, F, J, K, L y g y
las tres correcciones de borde, contra Baddeley, Rubak y Turner; las diez claves del simulacro; las dos animaciones, con teclado; la
consola limpia y ningún desborde de página a 1280 y 375 px.

## 2. Restricciones verificadas

- **El HTML es un artefacto.** La cadena es `genera_cap4.R` y `genera_cap4_kanillo2d.R` → JSON → `ensambla_cap4.py`, y las soluciones
  salen de `solucion_cap4` (`genera_soluciones.R`).
- **`genera_cap5.R` y el preparcial 2 leen `cap4_datos.json`.** Cada ronda que mueva cifras los regenera y los audita.
- **El capítulo pesa 927 KB, con tope de 960.** El PR #31 suma unos 13. El tope se sube una sola vez, dentro de la cota del arnés.
- **Los talleres, los quices y el parcial 2 ya se repartieron:** no se regeneran. El capítulo no resuelve las tareas T2(c) y T3 del
  Taller 2.
- **Las diapositivas repiten los mismos errores** (`capitulo_4.md`, líneas 314, 610 y 691, entre otras).
- **En esta máquina, `Fest()` y `Jest()` dan cifras falsas.** F y J se siguen calculando a mano.
- **Nada se publica sin tu visto bueno.**

## 3. Decisiones propuestas

- **D1 · Las mismas cinco rondas, con la R1 en dos entregas.**
  - R1a rescata el PR #31 y se publica en cuanto esté en verde: son errores que llevan dos meses a la vista.
  - R1b corrige los errores nuevos.
  - Después, R2 gráficas, R3 estructura, R4 fuentes y R5 práctica.

  *Recomendado.*
- **D2 · El PR #31 se fusiona, no se rehace.** Se integra su rama sobre `main`, se resuelven los conflictos y un verificador lee lo que
  queda publicado. Los PR #33 y #35 se integran con él. Los tres se cierran solos al fusionar. *Recomendado.*
- **D3 · Las diapositivas entran en el plan.** Las frases falsas se corrigen en la R1, y las figuras se vuelven a capturar una vez, al
  cerrar la R2. La alternativa es dejarlas para después; entonces la clase proyectaría lo que el capítulo ya desmiente. *Recomendado.*
- **D4 · Qué se concluye sobre Bogotá.** El capítulo dirá: «estos conteos no son los de un Poisson homogéneo; si lo que falla es la λ
  constante o la independencia, no lo dicen». Con un solo patrón y sin covariables las dos no se separan, y así se anuncia el cap. 5.
  *Recomendado.*
- **D5 · El borde de Bogotá se convierte en lección.** El M10 distingue el marco de muestreo (se dejó de mirar) de la frontera real (ahí
  se acaba la ciudad), y enseña las dos cifras: 426 654 parejas supuestas contra 12 372 reales. La alternativa es cambiar de ejemplo,
  y se pierde lo mejor del dato. *Recomendado.*
- **D6 · Definiciones y deducciones.**
  - Un bloque en M1–M2 con proceso, realización, λ(u), estacionariedad e isotropía, enlazado con el cap. 1.
  - Paneles de deducción para lo que hoy solo se afirma: Var = media en Poisson, la independencia entre regiones y el sesgo de borde en
    un rectángulo.
  - No se renumeran los módulos.

  *Recomendado.*
- **D7 · Datos publicados.** En `entrega/datos/` entran `cap4_ventana_urbana.gpkg` (319 KB) y `cap4_ventana_dc.gpkg` (197 KB), de la SDP,
  CC BY 4.0; y `cap4_regimenes.csv` (5 KB), de `spatstat.data`, GPL. Las sedes ya están publicadas en `taller2_sedes.gpkg`, con las mismas
  coordenadas. Antes de publicarlos se comprueba cada licencia en su página oficial. Los bloques y los ejercicios leen solo esa carpeta.
  *Recomendado.*
- **D8 · Gráficas.**
  - Figuras nuevas: realizaciones de CSR (M4), la rejilla sobre Bogotá con conteo y esperanza (M2 y M6), las distancias que miden G y F
    (M7), la envolvente formándose curva a curva (M11) y los tres pesos de borde (M10).
  - Correcciones: el color y el veredicto de `cap4-regimenes`, los niveles reales en `cap4-nsim`, las unidades de los ejes, y L − r o K/πr²
    en los M10 y M11 en vez de K en m².

  *Recomendado.*
- **D9 · Fuentes con lo que ya está en el corpus.** Baddeley, Rubak y Turner, Cressie, y Clark y Evans cubren el núcleo: 52 de 96
  afirmaciones ya tienen pasaje. Lo demás va de segunda mano, declarado, o como lectura recomendada. Si hiciera falta descargar algo
  (Ripley 1977 sería lo primero), se te consulta uno por uno. *Recomendado.*
- **D10 · Práctica, al nivel de los caps. 2 y 3.** Unas 18 preguntas con módulo y pista, varias sobre una figura. Once ejercicios con pista,
  pasos, código en R y Python y una decisión al final. La propuesta de C5 es el punto de partida. *Recomendado.*
- **D11 · El simulacro del M13 se queda, sin clave, y deja de anunciar un quiz que ya pasó.** Se reescribe como práctica con reloj y se
  añade «Dónde se evalúa este capítulo». Las otras opciones son publicar la clave (solo si ese banco no se va a reutilizar) o retirarlo.
  *Recomendado: que se quede sin clave.*
- **D12 · Quién hace qué, como en el cap. 3.** Un redactor por ronda y un verificador que no redactó. Las fuentes se contrastan a ciegas.
  La sesión maestra recalcula lo grave. *Recomendado.*

## 4. Tareas

| # | Ronda | Tarea | Tam. | Depende |
|---|---|---|---|---|
| T1.1 | R1a | Integrar el PR #31: conflictos, `genera_cap4.R`, soluciones, preparcial 2, cap. 5 si cambia, arnés; y un verificador que lea lo publicado | M | D1, D2 |
| T1.2 | R1a | Integrar los PR #33 y #35 (diapositivas) | S | T1.1, D3 |
| T1.3 | R1b | Borde: qué supone la corrección, la frontera real, «siempre hacia más regular» acotado a lo que cuenta vecinos, los «pesos 0 o 1» y el átomo de K en r = 0 | M | D5 |
| T1.4 | R1b | g y envolventes: el «tamaño de los grumos», «el exceso no se acaba», la referencia del DCLF | S | — |
| T1.5 | R1b | M1–M7 y ejercicios: «el dibujo se ve igual», 39 sitios, «no vive nadie», cuatro p-valores, dieciséis opciones, la rejilla del E2, el aviso de `Fest()`, el χ² bilateral, las reglas sacadas de un solo patrón | M | D4 |
| T1.6 | R1b | Las mismas correcciones en las diapositivas y el preparcial 2 | S | T1.3–T1.5 |
| T2.1 | R2 | Corregir las figuras existentes (D8) | M | R1 |
| T2.2 | R2 | Figuras nuevas (D8) | L | R1 |
| T2.3 | R2 | Volver a capturar las figuras de las diapositivas | S | T2.1, T2.2 |
| T3.1 | R3 | Definiciones, paneles de deducción, puente con el cap. 1, plan del capítulo y cierre | M | D6 |
| T3.2 | R3 | El borde explicado una vez (idea en el M7, estimadores en el M10), términos con un solo nombre, voz impersonal, fuera la crónica de producción, duraciones medidas | M | R1 |
| T3.3 | R3 | Extracto `cap4_*`, bloques que corren solos y procedencia de los datos | L | D7 |
| T4.1 | R4 | Contrastar las 96 afirmaciones: primero las 8 contradichas y las 15 matizadas; `contraste/cap4.yml`, citas visibles; corregir `precalculo/FUENTES.md` | L | R1–R3 |
| T5.1 | R5 | Quiz: unas 18 preguntas, con lectura de figuras, guardas de forma y claves comprobadas | M | R3 |
| T5.2 | R5 | Once ejercicios con código en R y Python | L | T3.3 |
| T5.3 | R5 | El M13 y «Dónde se evalúa» | S | D11 |

## 5. Criterios de aceptación

- Ningún hallazgo alto de C1–C5 queda sin cerrar o declarar, y cada uno lleva anotada su ronda.
- Los pendientes de octubre (V08–V32) quedan cerrados o descartados con su razón. **«Corregido» significa en `main`, no en una rama.**
- Los auditores del cap. 4, el cap. 5 y el preparcial 2, `audita_citas.py --cierre` y `verifica_bloques.py --fuera`, en verde.
- Cada bloque de código corre solo, en una carpeta limpia, con los datos publicados.
- Cada ronda: un verificador independiente sobre el diff, y capturas a 1280 y 375 px.

## 6. Riesgos

| Riesgo | Mitigación |
|---|---|
| El rescate del PR #31 pisa trabajo posterior de `main` (mapas y gráficos descritos, coma decimal) | Los conflictos se resuelven conservando los dos lados; el verificador compara contra `main` y contra la rama |
| Un arreglo crea un error nuevo: tres de los siete de octubre nacieron o sobrevivieron a arreglos anteriores | Verificador sobre lo publicado. Los doce arreglos descartados en el §5 de aquella auditoría no se aplican |
| Las cifras nuevas mueven el cap. 5 o el preparcial 2 | Se regeneran y se auditan en la misma ronda |
| El capítulo resuelve sin querer el Taller 2, si se reutiliza | T2(c) y T3 quedan vigiladas en cada ronda |
| Las envolventes tardan en regenerarse | Caché, y el arnés repartido en procesos |

## 7. Decisiones de Javier (2026-12-27)

1. **D1–D12, aprobadas tal como se recomiendan** («Sí, todas»).
2. Cada entrega se publica solo con su visto bueno; cada descarga de una fuente se le consulta antes.

## 8. Enlaces

- Diagnóstico en `diagnostico_cap4/`: `par_academico.md`, `fuentes.md` y su inventario, `lector_estudiante.md`, `graficas.md`,
  `ejercicios.md`, las capturas y el encargo común. La auditoría de octubre está en `PREVIA_auditoria_R2.md`.
- PR pendientes: #31, #33 y #35.
