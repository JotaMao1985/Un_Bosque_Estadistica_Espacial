#!/bin/sh
# =====================================================================
# audita_todo.sh — pasa el arnés entero de una vez
#
# Material de Estadística Espacial 2026-II (20929). T0.5.
#
# Existe por una razón práctica: una herramienta que hay que recordar
# invocar con cuatro órdenes distintas se deja de invocar. Esto es lo que
# se ejecuta antes de dar por cerrado cualquier capítulo.
#
#   1. audita_capN.py       — el PRECÁLCULO, recalculado en Python
#   2. prueba_auditor_capN  — le inyecta defectos a ese auditor
#   3. prueba_ensambla_capN — le inyecta defectos a las guardas del ENSAMBLADOR
#   4. verifica_bloques.py  — ejecuta los bloques y contrasta sus `#>`
#   5. campos_vivos.py      — ningún campo de courseData se declara sin leerse
#   6. audita_texto_*.py    — las cifras de la prosa, incluidas las de KaTeX
#   7. prueba_texto.py      — le inyecta defectos al auditor de prosa
#   8. cuenta_sitio.py      — los totales, contados y no recordados (y los de la portada)
#   9. calendario_portada.py — el calendario del proyecto en la portada, desde datos.py
#   (y, desde el 2026-10-01, la matemática de las animaciones contra R)
#
# Los TALLERES corren por un bucle propio (C8 del Taller 1): no son
# capítulos —sin quiz, sin ejercicios guiados, y con una familia de
# comprobación que los capítulos no tienen— y meterlos en el bucle de
# `capN` habría exigido que fingieran serlo.
#
# Los PREPARCIALES, por un tercer bucle, y por la misma razón elevada al
# cuadrado: no enseñan contenido nuevo (no son capítulos) y no se
# califican ni se individualizan (no son talleres). Además traen dos
# comprobaciones que no existen en ningún otro sitio: un ALCANCE
# verificable —qué módulos entran y cuáles no, leído del HTML publicado— y
# una familia de SINCRONÍA, que compara cada cifra reutilizada contra la
# ruta del capítulo de la que salió. Esa segunda es la razón de fondo de
# que esto exista: el día que se regenere un capítulo y una cifra se mueva,
# el preparcial queda mintiendo sin que nada más lo diga, porque su propio
# JSON sigue siendo internamente coherente (§12.4 del plan).
#
# El paso 3 es de T1.3.n y cubre un hueco que llevaba abierto desde T1.2: las
# guardas de compilación miran **el hueco entre archivos** —entre el dato y el
# cableado que lo dibuja—, que es donde los auditores no llegan y donde han
# salido los últimos defectos. Corre incluso con `--rapido` porque cuesta 2 s.
#
# El orden importa dos veces: el precálculo va antes que la prosa porque
# la prosa se compara CONTRA el precálculo —auditar un texto contra un
# JSON equivocado es auditar nada—, y cada arnés de inyección va justo
# detrás de su auditor, porque si el arnés falla el verde del auditor no
# significa nada.
#
# Los pasos 1 y 2 solo corren si el capítulo ya tiene precálculo; así
# esto sirve igual mientras se van añadiendo capítulos.
#
# Uso, desde la carpeta `Estadistica espacial/`:
#     precalculo/audita_todo.sh
#     precalculo/audita_todo.sh --rapido    (se salta los arneses de inyección)
# Devuelve distinto de cero si algo falla.
# =====================================================================
set -u

cd "$(dirname "$0")/.." || exit 1
FALLOS=0
RAPIDO=0
[ "${1:-}" = "--rapido" ] && RAPIDO=1

# El auditor del precálculo necesita geopandas, libpysal y esda: es el de
# geo_env, no `python3` a secas. La ruta la congeló T0.1.
PY_GEO="$(python3 -c 'import json;print(json.load(open("precalculo/versiones_py.json"))["ejecutable"])' 2>/dev/null)"
[ -x "${PY_GEO:-}" ] || PY_GEO=python3

paso() {
  echo ""
  echo "================================================================"
  echo "  $1"
  echo "================================================================"
  shift
  if "$@"; then
    echo "  --> OK"
  else
    echo "  --> FALLA"
    FALLOS=$((FALLOS + 1))
  fi
}

for N in 1 2 3 4 5 6 7 8 9 10; do
  [ -f "precalculo/salidas/cap${N}_datos.json" ] || continue
  [ -f "precalculo/audita_cap${N}.py" ] || continue
  paso "precálculo del capítulo ${N} · audita_cap${N}.py (Python, independiente)" \
       "$PY_GEO" "precalculo/audita_cap${N}.py"
  if [ "$RAPIDO" -eq 0 ] && [ -f "precalculo/prueba_auditor_cap${N}.py" ]; then
    paso "precálculo del capítulo ${N} · prueba_auditor_cap${N}.py (inyección)" \
         python3 "precalculo/prueba_auditor_cap${N}.py"
  fi
  # El arnés del ENSAMBLADOR sí corre con --rapido, y a propósito: cuesta
  # 2 s, no 10 min. El ensamblador tarda 0,05 s, así que inyectarle 40
  # defectos y trazarlo entero sigue siendo más barato que UNA pasada del
  # auditor del precálculo. Gatearlo solo serviría para no correrlo nunca, y
  # sus guardas son las que vigilan el hueco entre el dato y el cableado que
  # lo dibuja — donde han aparecido los tres últimos defectos del capítulo 1.
  if [ -f "precalculo/prueba_ensambla_cap${N}.py" ]; then
    paso "compilación del capítulo ${N} · prueba_ensambla_cap${N}.py (inyección)" \
         python3 "precalculo/prueba_ensambla_cap${N}.py"
  fi
done

# Los TALLERES, que no son capítulos y por eso no caben en el bucle de
# arriba: no tienen ejercicios guiados ni autoevaluación, su HTML no se
# llama `capitulo-*`, y su auditor comprueba una familia entera que los
# capítulos no tienen —que el enunciado no filtre la respuesta—.
#
# El bucle es propio y descubre igual que el otro: el día que haya un
# taller 2, lo hereda sin tocar nada. Sin esto, el Taller 1 habría nacido
# fuera del arnés, que es justo lo que C8 existe para impedir.
for N in 1 2 3 4; do
  [ -f "precalculo/salidas/taller${N}_datos.json" ] || continue
  [ -f "precalculo/audita_taller${N}.py" ] || continue
  paso "precálculo del taller ${N} · audita_taller${N}.py (Python, independiente)" \
       "$PY_GEO" "precalculo/audita_taller${N}.py"
  if [ "$RAPIDO" -eq 0 ] && [ -f "precalculo/prueba_auditor_taller${N}.py" ]; then
    paso "precálculo del taller ${N} · prueba_auditor_taller${N}.py (inyección)" \
         python3 "precalculo/prueba_auditor_taller${N}.py"
  fi
done

# Los PREPARCIALES. El bucle descubre igual que los otros dos: el día que
# haya un preparcial del Corte II, lo hereda sin tocar una línea.
for N in 1 2 3 4; do
  [ -f "precalculo/salidas/preparcial${N}_datos.json" ] || continue
  [ -f "precalculo/audita_preparcial${N}.py" ] || continue
  paso "precálculo del preparcial ${N} · audita_preparcial${N}.py (Python, independiente)" \
       "$PY_GEO" "precalculo/audita_preparcial${N}.py"
  # El arnés del ALCANCE corre siempre, también con --rapido, por la misma
  # razón que `prueba_ensambla_capN`: cuesta 0,06 s. Y vigila algo que
  # ningún otro paso mira — que la frontera del temario siga donde el plan
  # la puso (D1). Si un capítulo publica un módulo más, el alcance del
  # preparcial cambia en silencio y sus 30 módulos dejan de ser 30.
  if [ -f "precalculo/prueba_alcance_preparcial${N}.py" ]; then
    paso "alcance del preparcial ${N} · prueba_alcance_preparcial${N}.py (inyección)" \
         python3 "precalculo/prueba_alcance_preparcial${N}.py"
  fi
  if [ "$RAPIDO" -eq 0 ] && [ -f "precalculo/prueba_auditor_preparcial${N}.py" ]; then
    paso "precálculo del preparcial ${N} · prueba_auditor_preparcial${N}.py (inyección)" \
         python3 "precalculo/prueba_auditor_preparcial${N}.py"
  fi
done

# Los APÉNDICES (el A nace el 2026-10-02). Un apéndice tiene precálculo
# propio y auditor independiente como un capítulo, y además un motor de
# JavaScript que dibuja en vivo (`densidad1d.js`), con su prueba contra R.
# La prueba del motor corre siempre: cuesta segundos y sus mutaciones son
# las que dicen que sabe fallar.
for L in a b c; do
  [ -f "precalculo/salidas/apendice${L}_datos.json" ] || continue
  [ -f "precalculo/audita_apendice${L}.py" ] || continue
  paso "precálculo del apéndice ${L} · audita_apendice${L}.py (Python, independiente)" \
       "$PY_GEO" "precalculo/audita_apendice${L}.py"
  if [ "$RAPIDO" -eq 0 ] && [ -f "precalculo/prueba_auditor_apendice${L}.py" ]; then
    paso "precálculo del apéndice ${L} · prueba_auditor_apendice${L}.py (inyección)" \
         python3 "precalculo/prueba_auditor_apendice${L}.py"
  fi
done
if [ -f "precalculo/prueba_densidad1d.py" ]; then
  paso "motor de los simuladores del apéndice A · prueba_densidad1d.py (contra R, con mutaciones)" \
       python3 precalculo/prueba_densidad1d.py
fi
# Las tres animaciones (2026-10-03): sus fotogramas contra lo que R publicó,
# con trece mutaciones. Unos segundos: corre siempre, como la del motor.
if [ -f "precalculo/prueba_anim1d.py" ]; then
  paso "fotogramas de las animaciones del apéndice A · prueba_anim1d.py (contra R, con mutaciones)" \
       python3 precalculo/prueba_anim1d.py
fi

# La GUÍA DEL PROYECTO INTEGRADOR (2026-10-21), por un bloque propio: no tiene
# precálculo en R ni JSON incrustado —sus cifras salen de `proyecto/datos.py`—, así
# que no cabe en ningún bucle de arriba. El ensamblador se revisa sin escribir, el
# auditor corre su frente E (los bloques de R y la plantilla .Rmd) y el arnés
# inyecta sus defectos, este último fuera de --rapido.
if [ -f "precalculo/ensambla_proyecto.py" ]; then
  paso "guía del proyecto integrador · ensambla_proyecto.py --revisar (al día con su fuente)" \
       python3 precalculo/ensambla_proyecto.py --revisar
  paso "guía del proyecto integrador · audita_proyecto.py (ocho frentes, sobre el artefacto)" \
       python3 precalculo/audita_proyecto.py
  if [ "$RAPIDO" -eq 0 ] && [ -f "precalculo/prueba_auditor_proyecto.py" ]; then
    paso "guía del proyecto integrador · prueba_auditor_proyecto.py (inyección)" \
         python3 precalculo/prueba_auditor_proyecto.py
  fi
fi

# Va ANTES de los auditores de prosa y con su autoprueba dentro: cuesta
# 0,1 s y mira la causa del defecto que aquéllos vigilan por el resultado.
# El 61.7 del capítulo 1 pasó meses con los dos auditores en verde porque
# el índice de comparaciones absorbe una cifra de un decimal; esto no tiene
# índice ni tolerancia. Descubre los ensambladores solo, así que el capítulo
# 4 lo hereda sin tocar nada. Nació en T2.2.
paso "sin_aritmetica.py — ninguna cifra de la prosa se calcula fuera de R" \
     python3 precalculo/sin_aritmetica.py --prueba

# Del 2026-11-02: la guarda que para un ensamblado si un mapa se queda sin
# «Describir el mapa» vive en un solo sitio para los siete ensambladores, y
# aquí se rompe a sí misma. Cuesta milésimas.
paso "describe_mapa.py — la guarda de la descripción larga de los mapas" \
     python3 precalculo/describe_mapa.py --prueba

# Del 2026-08-14, y por la misma razón que el de arriba: mira el CONTRATO
# entre el dato y quien lo pinta, que es donde no llega ninguna comprobación
# de comportamiento. `courseData` declaraba tres campos que la barra lateral
# no leía, y por eso su esquema pudo partirse en dos —capítulo 1 con
# `shortTitle`, capítulos 2 y 3 con `subtitle`— sin que nada lo dijera.
# Descubre los documentos solo, bancos y talleres incluidos: fue justo el
# banco hecho a mano en T0.3 el que quedó atrás cuando se arregló.
paso "campos_vivos.py — ningún campo de courseData se declara y no se lee" \
     python3 precalculo/campos_vivos.py --prueba

# Del 2026-08-18, y de la misma familia que los dos de arriba: mira el CSS que
# el navegador llega a LEER, no el que está escrito. El injerto de T0.2 dejó dos
# `*/` huérfanos en la plantilla, y un `*/` huérfano no se descarta: se lleva por
# delante la regla siguiente. `.glosario-notacion` y `.rubrica` llevaban desde
# entonces sin existir en las seis páginas, con el contenedor de la rúbrica del
# Taller 1 pintándose sin caja. Ninguna comprobación de comportamiento podía
# verlo —el componente aparece y funciona— y el navegador tampoco avisa.
paso "comentarios_cerrados.py — ningún \`*/\` suelto se lleva una regla por delante" \
     python3 precalculo/comentarios_cerrados.py --prueba

# Del 2026-10-01: las ANIMACIONES. `prueba_nucleo3d.py` (la matemática del motor 3D contra
# `density()` de R) y `construye_nucleo3d.py --comprueba` (la página de las diapositivas al día
# con el motor) existían desde el 2026-09-30 y NINGÚN paso del arnés los corría: un cambio al
# motor podía dejar el capítulo en verde y la matemática mintiendo. Cuestan 12 s, así que corren
# también con `--rapido`. Los defectos inyectados (`prueba_mutaciones.py`, ~4 min) no.
paso "prueba_nucleo3d.py — la matemática de la animación 3D, contra R" \
     python3 precalculo/prueba_nucleo3d.py
paso "construye_nucleo3d.py --comprueba — la página de las diapositivas, al día con el motor" \
     python3 precalculo/construye_nucleo3d.py --comprueba
if [ "$RAPIDO" -eq 0 ]; then
  paso "prueba_mutaciones.py — la prueba de la animación SABE fallar" \
       python3 precalculo/prueba_mutaciones.py
fi

paso "verifica_bloques.py — los bloques de código y sus #>" \
     python3 precalculo/verifica_bloques.py --todos

# Del 2026-11-23 (R3 · T3.5 del capítulo 1, decisión D9): los bloques del capítulo 1 se ejecutan
# además DESDE FUERA, cada uno solo, en un temporal que solo tiene `entrega/datos/`: sin `datos/`,
# sin `precalculo/` y sin la precarga de paquetes. Un bloque que vuelva a leer lo que no viaja al
# sitio, o que dependa de otro bloque, se cae aquí aunque sus cifras sean buenas. Solo el capítulo
# 1 al principio; el 2, el 3 y el 4 se añadieron después, y los demás todavía leen `datos/procesado/`. Cuesta
# ~45 s cada uno: corre también con `--rapido`.
paso "verifica_bloques.py --fuera — los bloques del capítulo 1 corren solo con entrega/datos/" \
     python3 precalculo/verifica_bloques.py --html Htmls_Espacial/capitulo-1-datos-espaciales.html --fuera
# Y el capítulo 2 desde el 2026-12-08 (R3 · T3.3 de su mejora): sus bloques leen el extracto
# `cap2_*` y los archivos de los talleres de `entrega/datos/`, y la misma prueba los ejecuta solos.
paso "verifica_bloques.py --fuera — los bloques del capítulo 2 corren solo con entrega/datos/" \
     python3 precalculo/verifica_bloques.py --html Htmls_Espacial/capitulo-2-crs-georreferenciacion.html --fuera
# Y el capítulo 3 desde el 2026-12-17 (R3 · T3.3 de su mejora): sus bloques leen el extracto `cap3_*` y los archivos de
# los capítulos 1 y 2 que ya viajan en `entrega/datos/`, y la misma prueba los ejecuta solos.
paso "verifica_bloques.py --fuera — los bloques del capítulo 3 corren solo con entrega/datos/" \
     python3 precalculo/verifica_bloques.py --html Htmls_Espacial/capitulo-3-cartografia-maup.html --fuera
# Y el capítulo 4 desde el 2026-12-28 (R3 · T3.3 de su mejora): sus bloques leen `cap4_*` y `taller2_sedes.gpkg` de
# `entrega/datos/`, y la misma prueba los ejecuta solos.
paso "verifica_bloques.py --fuera — los bloques del capítulo 4 corren solo con entrega/datos/" \
     python3 precalculo/verifica_bloques.py --html Htmls_Espacial/capitulo-4-patrones-puntuales.html --fuera

# Del 2026-10-02: la animación 2D del rezago (capítulo 6, módulo 10). `prueba_rezago2d.py` compara
# la aritmética de `anim2d/rezago2d.js` con `spdep` y prueba sin DOM la máquina de `anim2d.js` (el
# repo no tiene jsdom); `prueba_mutaciones_anim2d.py` les inyecta 61 defectos a las dos animaciones 2D
# y exige que sus pruebas fallen.
# Cuestan 2 y 35 segundos: corren también con `--rapido`.
paso "prueba_rezago2d.py — la animación 2D del rezago, contra R y por dentro" \
     python3 precalculo/prueba_rezago2d.py
# Y la de K y g (capítulo 4, módulos 8 y 9), sobre la misma cáscara: `prueba_kanillo2d.py` compara las
# cuentas y la K de `anim2d/kanillo2d.js` con R (a mano y con Kest) en menos de un segundo. Las mutaciones
# de arriba ya le inyectan sus 21 defectos y los de la cáscara.
paso "prueba_kanillo2d.py — la animación de K y g, contra R y por dentro" \
     python3 precalculo/prueba_kanillo2d.py
paso "prueba_mutaciones_anim2d.py — las pruebas de las animaciones 2D SABEN fallar" \
     python3 precalculo/prueba_mutaciones_anim2d.py
# Y que el capítulo lleve el motor de HOY: el motor se edita en `precalculo/anim2d/` y viaja en línea; sin esto
# un motor editado y no reensamblado deja el capítulo en verde con la versión vieja.
paso "comprueba_animaciones.py — cada capítulo lleva el motor que hay en su archivo" \
     python3 precalculo/comprueba_animaciones.py

paso "audita_texto_demo.py — las cifras de la prosa del fixture" \
     sh -c 'cd precalculo && python3 audita_texto_demo.py'

# Los auditores de prosa de los capítulos, uno por capítulo escrito. Se
# recorren igual que los del precálculo: así esto sigue sirviendo mientras
# se van añadiendo capítulos, sin tocar el guion cada vez.
for N in 1 2 3 4 5 6 7 8 9 10; do
  [ -f "precalculo/audita_texto_cap${N}.py" ] || continue
  paso "audita_texto_cap${N}.py — las cifras de la prosa del capítulo ${N}" \
       sh -c "cd precalculo && python3 audita_texto_cap${N}.py"
done

# Y los auditores de prosa de los talleres, por el mismo bucle propio.
for N in 1 2 3 4; do
  [ -f "precalculo/audita_texto_taller${N}.py" ] || continue
  paso "audita_texto_taller${N}.py — las cifras de la prosa del taller ${N}" \
       sh -c "cd precalculo && python3 audita_texto_taller${N}.py"
done

# Y los de los preparciales. Hoy este bucle no encuentra nada y se salta
# entero: `audita_texto_preparcial1.py` es P3.1 y no está escrita. Está
# puesto ya a propósito, para que el día que nazca entre al arnés sin que
# nadie tenga que acordarse de volver aquí — que es exactamente el defecto
# que C8 del Taller 1 existe para no repetir.
for N in 1 2 3 4; do
  [ -f "precalculo/audita_texto_preparcial${N}.py" ] || continue
  paso "audita_texto_preparcial${N}.py — las cifras de la prosa del preparcial ${N}" \
       sh -c "cd precalculo && python3 audita_texto_preparcial${N}.py"
done

# Y los de los apéndices.
for L in a b c; do
  [ -f "precalculo/audita_texto_apendice${L}.py" ] || continue
  paso "audita_texto_apendice${L}.py — las cifras de la prosa del apéndice ${L}" \
       sh -c "cd precalculo && python3 audita_texto_apendice${L}.py"
done

if [ "$RAPIDO" -eq 0 ]; then
  paso "prueba_texto.py — el arnés de inyección de la prosa" \
       python3 precalculo/prueba_texto.py
fi

# El botón «← Índice» de cada página publicada: que estén todas, que lleven uno solo y que el enlace llegue
# a index.html desde su carpeta. Y el propio inyector, con fixtures.
paso "pon_boton_indice.py — el botón al índice, en todas las páginas" \
     python3 precalculo/prueba_boton_indice.py

# Del 2026-11-17 (R2, T2.1): las reglas compartidas de las gráficas, que viven en la plantilla y que
# ningún auditor de texto ve —un gráfico con la letra del sistema y los rótulos girados pasa todos—. Ejecuta
# en Node el JavaScript de la plantilla (la fusión profunda de `crearGraficoLinea`, la leyenda al pie en el
# teléfono, el suelo de la letra de los rótulos, el centro de la paleta divergente, el filo y el radio de
# los puntos) y le inyecta, uno por uno, el defecto que cada regla arregló. Cuesta 2 s, así que corre también con `--rapido`.
paso "prueba_plantilla_graficos.py — las reglas compartidas de las gráficas, con inyección" \
     python3 precalculo/prueba_plantilla_graficos.py

# Desde el 2026-11-03 comprueba también las cifras de la portada, y con
# `--prueba` se las rompe antes a sí misma: cuesta lo mismo que contarlas.
paso "cuenta_sitio.py — los totales, y las cifras de la portada" \
     python3 precalculo/cuenta_sitio.py --prueba

# El calendario de entregas del proyecto en la portada (2026-11-04): lo escribe
# `calendario_portada.py` desde `proyecto/datos.py`, con su .ics. Aquí se regenera
# en memoria y se compara, se comprueba por su cuenta cada día de la semana, y con
# `--prueba` se rompe a sí mismo, incluido el caso de un datos.py que cambia sin
# que nadie regenere la portada.
if [ -f "precalculo/calendario_portada.py" ]; then
  paso "calendario_portada.py --revisar — el calendario de la portada y el .ics, al día con datos.py" \
       python3 precalculo/calendario_portada.py --revisar --prueba
fi

# Del 2026-11-12: la capa de fuentes (norma común de los cursos de El Bosque,
# `Vault/Estandar/Capa de fuentes.md`). El arnés del auditor de citas no toca
# Zotero, los PDF ni la red, y cuesta segundos: corre también con `--rapido`.
# El auditor sobre el material corre en cuanto existe la instantánea de Zotero;
# en una copia sin el corpus (`Trabajo 2026/Fuentes/20929/`) lo que no puede
# leer lo informa con --sin-cache en vez de darlo por bueno.
paso "prueba_audita_citas.py — el auditor de citas caza cada defecto inyectado" \
     python3 precalculo/prueba_audita_citas.py
if [ -f "bibliografia/referencias.json" ]; then
  if [ -d "$HOME/Documents/Trabajo 2026/Fuentes/20929/texto" ]; then
    paso "audita_citas.py — ninguna cita de memoria" \
         python3 precalculo/audita_citas.py
  else
    paso "audita_citas.py --sin-cache — ninguna cita de memoria (sin corpus en esta máquina)" \
         python3 precalculo/audita_citas.py --sin-cache
  fi
  paso "audita_citas.py --uso-comprobar — el contrato con el vault, al día" \
       python3 precalculo/audita_citas.py --uso-comprobar
fi

echo ""
echo "================================================================"
if [ "$FALLOS" -eq 0 ]; then
  echo "  ARNÉS COMPLETO EN VERDE"
else
  echo "  $FALLOS PASO(S) EN ROJO"
fi
echo "================================================================"
exit "$FALLOS"
