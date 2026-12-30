# =====================================================================
# genera_cap4.R — el precálculo del capítulo 4 (T3.1)
#
#   «Patrones puntuales: descripción, CSR y funciones de resumen»
#   semanas 6-7 · Material de Estadística Espacial 2026-II (20929).
#
# QUÉ PRODUCE
#   precalculo/salidas/cap4_datos.json   las cifras de los 12 módulos
#   precalculo/salidas/cap4_mapas.json   las fuentes de los .geomapa
#   precalculo/salidas/cap4_*.csv        lo que las pestañas de Python leen
#
# LA REGLA QUE MANDA (D10): ninguna cifra del capítulo se escribe a mano.
#
# LAS TRES DECISIONES DE JAVIER (2026-08-21), y por qué gobiernan este
# archivo entero. Las tres salieron de medir, no de suponer:
#
#  1. LAS ENVOLVENTES VAN CON CORRECCIÓN DE TRASLACIÓN, sobre la ventana
#     ÍNTEGRA. El plan declaraba que «las envolventes son caras» y
#     atribuía el coste al número de puntos. Es falso: `lansing` tiene
#     2 251 puntos —más que el patrón colombiano— y su envolvente tarda
#     0,11 s, porque su ventana es un RECTÁNGULO. Lo que se paga es el
#     perímetro contra el que hay que corregir, y la isotrópica de
#     Ripley lo recorre por pareja de puntos: 127 s por estimación
#     contra 0,42 s de la traslación, sobre las 22 piezas, 5 agujeros y
#     13 767 vértices del perímetro urbano de Bogotá. Con la isotrópica,
#     una
#     envolvente de 999 son 35 horas. La isotrópica se calcula UNA vez
#     por patrón —no 999— y el módulo 10 publica la diferencia en la
#     ESTIMACIÓN y el coste. Ver A.17 del plan.
#
#  2. DOCE PREGUNTAS Y CINCO EJERCICIOS, como el capítulo 2 y por el
#     mismo motivo: el capítulo cubre dos semanas de clase.
#
#  3. LOS PUNTOS DUPLICADOS SE QUEDAN Y SON MATERIAL. Varias sedes
#     comparten edificio, así que el patrón real NO es simple, y se le
#     nota en G(0) > 0. El módulo 7 lo mide en vez de afirmarlo.
#     Colapsarlos habría cambiado n y con él la λ que el capítulo 1 ya
#     publicó; `rjitter` habría inventado coordenadas que no están.
#
# Ejecutar SIEMPRE con el envoltorio, nunca con `Rscript` a pelo:
#     precalculo/rscript.sh precalculo/genera_cap4.R
# desde la carpeta `Estadistica espacial/`. Ver utf8.R y rscript.sh.
# =====================================================================

suppressPackageStartupMessages({
  library(sf)
  library(spatstat)
  library(spatstat.data)
  library(jsonlite)
  library(data.table)
})

AQUI <- "precalculo"
source(file.path(AQUI, "utf8.R"))     # PRIMERO: para si el proceso no es UTF-8
source(file.path(AQUI, "geo.R"))
source(file.path(AQUI, "puntual.R"))  # lo puntual, compartido con genera_soluciones.R

SALIDAS <- file.path(AQUI, "salidas")
CACHE   <- file.path(AQUI, "cache")
dir.create(SALIDAS, showWarnings = FALSE, recursive = TRUE)
dir.create(CACHE,   showWarnings = FALSE, recursive = TRUE)

SEMILLA <- 2026L
set.seed(SEMILLA)
options(stringsAsFactors = FALSE)

# Las semillas del capítulo, declaradas aquí y no repartidas por el
# archivo: equivocarse de semilla devuelve un número PARECIDO y correcto
# de aspecto, que es el peor tipo de error (lección de T1.1).
SEM_CSR    <- 4026L   # las realizaciones de CSR del módulo 4
SEM_CIEGO  <- 4027L   # la búsqueda de los dos patrones con el mismo chi2 (m5)
SEM_ENV    <- 4028L   # las envolventes de los módulos 8, 9 y 11
SEM_THOMAS <- 4029L   # el proceso de conglomerado del módulo 3

# El presupuesto de simulaciones, declarado en un solo sitio porque el
# Checkpoint 3 exige que cada envolvente publique el suyo.
NSIM_ENV    <- 999L   # las envolventes que el capítulo publica
NSIM_ESCALA <- c(19L, 39L, 99L, 999L)  # el simulador de nsim del módulo 11
N_R         <- 101L   # nodos de la rejilla de r: el JSON se lee, no se integra

r10 <- function(x) round(as.numeric(x), 10)
# `r6` sube aquí porque el módulo 3 ya la necesita para sus histogramas:
# definida más abajo, el precálculo moría con «no se pudo encontrar la
# función r6» en el primer histograma.
r6 <- function(x) signif(as.numeric(x), 6)

# LOS P-VALORES NO PASAN POR r10(), y esto lo destapó la primera pasada
# del módulo 2: el chi2 de la ventana urbana da p ~ 1e-62 y `round(.,10)`
# lo publica como **0**. Un p-valor de cero no existe, y el capítulo que
# más habla de qué significa un p-valor no puede imprimir uno imposible.
# Se conservan cifras significativas, y aparte el log10, que es lo que se
# lee en voz alta («del orden de 10^-62»).
pval <- function(x) {
  x <- as.numeric(x)
  if (!is.finite(x)) stop("p-valor no finito")
  signif(x, 6)
}
plog <- function(x) if (as.numeric(x) <= 0) NA_real_ else r10(log10(as.numeric(x)))

# ---------------------------------------------------------------------
# ancla() — la transcripción contra la literatura, que PARA si falla
# ---------------------------------------------------------------------
N_ANCLAS <- 0L
ancla <- function(calculado, publicado, que, tol = 1e-6) {
  N_ANCLAS <<- N_ANCLAS + 1L
  d <- abs(as.numeric(calculado) - as.numeric(publicado))
  if (!is.finite(d) || d > tol)
    stop(sprintf("ANCLA ROTA · %s: calculado %.8f, la fuente publica %.8f (dif %.2e)",
                 que, as.numeric(calculado), as.numeric(publicado), d))
  invisible(TRUE)
}

# ---------------------------------------------------------------------
# captura() y exige(): lo que el capítulo dice de un paquete, EJECUTADO
# (molde de genera_cap3.R). El resultado viaja al JSON y `exige()` para el
# guion el día que una versión nueva lo vuelva falso.
# ---------------------------------------------------------------------
captura <- function(expr) {
  avisos <- character(0); error <- NA_character_
  valor <- withCallingHandlers(
    tryCatch(expr, error = function(e) { error <<- conditionMessage(e); NULL }),
    warning = function(w) { avisos <<- c(avisos, conditionMessage(w)); invokeRestart("muffleWarning") },
    message = function(m) invokeRestart("muffleMessage"))
  list(valor = valor, avisos = unique(avisos), error = error)
}
exige <- function(cond, que) {
  if (!isTRUE(cond)) stop("COMPORTAMIENTO QUE YA NO ES EL QUE EL CAPÍTULO CUENTA · ", que)
  invisible(TRUE)
}

D <- list()
MAPAS <- list()

# =====================================================================
# 0. LOS DATOS
# =====================================================================
message("0. datos")

PROC <- "datos/procesado"
cole <- st_read(file.path(PROC, "bogota_colegios.gpkg"), quiet = TRUE)
v_urb <- st_read(file.path(PROC, "bogota_ventana_urbana.gpkg"), quiet = TRUE)
v_dc  <- st_read(file.path(PROC, "bogota_ventana_dc.gpkg"), quiet = TRUE)

ancla(nrow(cole), 2209, "sedes educativas de la SED (T0.4)", tol = 0)
ancla(st_crs(cole)$epsg, 9377, "CRS de trabajo: MAGNA-SIRGAS origen nacional", tol = 0)
for (v in list(v_urb, v_dc))
  if (st_crs(v)$epsg != 9377L) stop("una ventana no está en EPSG:9377")

XY <- st_coordinates(cole)

# LA VENTANA NO ES DECORACIÓN, y este capítulo empieza justo ahí. `ppp()`
# DESCARTA los puntos que caen fuera y lo dice en un aviso, que es el
# lugar donde este proyecto no quiere que vivan las cifras: un aviso no
# lo lee nadie. Se capturan y se publican, porque «102 sedes caen fuera
# del perímetro urbano» es el módulo 1 entero.
ppp_en <- function(ventana) {
  w <- as.owin(st_geometry(st_union(ventana)))
  fuera <- 0L
  p <- withCallingHandlers(
    ppp(XY[, 1], XY[, 2], window = w),
    warning = function(w2) {
      m <- regmatches(conditionMessage(w2),
                      regexpr("^[0-9]+(?= point)", conditionMessage(w2), perl = TRUE))
      if (length(m)) fuera <<- as.integer(m)
      invokeRestart("muffleWarning")
    })
  list(p = p, fuera = fuera)
}
u <- ppp_en(v_urb); p_urb <- u$p; fuera_urb <- u$fuera
d <- ppp_en(v_dc);  p_dc  <- d$p; fuera_dc  <- d$fuera

# `ppp()` dice «1 point was rejected», en singular, y el regex de arriba
# solo captura el número si la frase empieza por él. Que el conteo cuadre
# con la resta es la comprobación de que no se perdió por el camino.
if (fuera_urb != nrow(cole) - npoints(p_urb))
  stop("el aviso de puntos rechazados y el conteo real no cuadran (urbana)")
if (fuera_dc != nrow(cole) - npoints(p_dc))
  stop("el aviso de puntos rechazados y el conteo real no cuadran (D.C.)")

A_URB <- area.owin(p_urb$window); A_DC <- area.owin(p_dc$window)
LAM_URB <- npoints(p_urb) / (A_URB / 1e6)     # por km2
LAM_DC  <- npoints(p_dc)  / (A_DC  / 1e6)

# Las anclas contra T0.4, que es la fuente de estas cifras y las publicó
# el capítulo 1. Si la capa cambiara bajo los pies, esto para aquí y no
# en el navegador.
ancla(A_URB / 1e6,  370.1, "área de la ventana urbana (T0.4)", tol = 0.05)
ancla(A_DC  / 1e6, 1633.1, "área de la ventana D.C. (T0.4)",   tol = 0.05)
ancla(LAM_URB, 5.6932, "lambda urbana por km2 (T0.4)", tol = 1e-4)
ancla(LAM_DC,  1.3520, "lambda D.C. por km2 (T0.4)",   tol = 1e-4)

message(sprintf("  urbana: n=%d (fuera %d)  %.1f km2  lambda=%.4f",
                npoints(p_urb), fuera_urb, A_URB/1e6, LAM_URB))
message(sprintf("  D.C.  : n=%d (fuera %d)  %.1f km2  lambda=%.4f",
                npoints(p_dc), fuera_dc, A_DC/1e6, LAM_DC))

# --- Los patrones canónicos, anclados contra la literatura ------------
data(japanesepines); data(redwood); data(cells)
data(swedishpines); data(bei); data(lansing); data(chorley)
ancla(npoints(japanesepines), 65, "japanesepines (Numata)", tol = 0)
ancla(npoints(redwood),       62, "redwood (Strauss/Ripley)", tol = 0)
ancla(npoints(cells),         42, "cells (Crick-Ripley)", tol = 0)
ancla(npoints(swedishpines),  71, "swedishpines (Strand)", tol = 0)
ancla(npoints(bei),         3604, "bei (Condit, Barro Colorado)", tol = 0)
ancla(npoints(lansing),     2251, "lansing (Gerrard)", tol = 0)
ancla(npoints(chorley),     1036, "chorley (Diggle)", tol = 0)

# `n_anclas` se rellena al final, cuando ya están todas contadas: aquí
# valdría 14 y el auditor comprobaría un número que no significa nada.
D$meta <- list(
  capitulo = 4L, semanas = "6-7", generado = format(Sys.Date()), semilla = SEMILLA,
  semillas = list(csr = SEM_CSR, ciego = SEM_CIEGO, envolventes = SEM_ENV,
                  thomas = SEM_THOMAS),
  nsim_envolventes = NSIM_ENV, nsim_escala = NSIM_ESCALA,
  # La corrección de borde de las envolventes viaja EN EL DATO, no en la
  # prosa del ensamblador: el Checkpoint 3 exige que el material la diga
  # al lado de la envolvente, y así no puede quedarse desincronizada.
  correccion_envolventes = "translate",
  paquetes = list(
    spatstat = as.character(packageVersion("spatstat")),
    spatstat.explore = as.character(packageVersion("spatstat.explore")),
    spatstat.geom = as.character(packageVersion("spatstat.geom")),
    sf = as.character(packageVersion("sf"))))

# =====================================================================
# MÓDULO 1 · Qué es un proceso puntual: el objeto ppp y la VENTANA
# =====================================================================
message("1. el objeto ppp y la ventana")

# La ventana como objeto medible: partes y vértices. No es una curiosidad
# geométrica —es la variable que decide el coste de todo el capítulo, y
# el módulo 10 vuelve sobre ella con el cronómetro en la mano.
# `length(owin$bdry)` NO CUENTA PIEZAS: cuenta COMPONENTES DE FRONTERA, y
# un polígono con un agujero aporta dos —su contorno exterior y el del
# agujero—. La ventana urbana son 22 piezas disjuntas y 5 agujeros, que
# suman 27; llamar «27 partes» a eso publica una cifra que no significa
# lo que su nombre dice, y así se escribió hasta que el auditor en
# Python, que cuenta las piezas con shapely, no coincidió. Se publican
# las tres, porque las tres se usan: las piezas describen la ciudad, los
# agujeros explican parte del perímetro, y las componentes son lo que
# recorre la corrección isotrópica.
#
# CONTAR PIEZAS Y AGUJEROS NO ES CONTAR COMPONENTES DE FRONTERA.
# `length(owin$bdry)` da 27 para la ventana urbana, y eso NO son 27
# piezas: son 22 piezas disjuntas más 5 agujeros. Publicarlo como
# «27 partes» —que es como se escribió primero, hasta en el plan— es
# publicar una cifra que no significa lo que su nombre dice, y lo cazó el
# auditor en Python al contar las piezas con shapely.
#
# El segundo intento fue clasificar cada componente por el signo de su
# área, porque spatstat recorre los agujeros al revés. TAMPOCO: sale
# 23 + 3 = 26, uno menos que las componentes, porque hay anillos
# degenerados de área prácticamente nula donde el signo no decide nada.
# Clasificar por el signo era adivinar con aspecto de medir.
#
# Se cuentan donde la estructura está EXPLÍCITA: en el polígono de sf, un
# MULTIPOLYGON es una lista de piezas y cada pieza una lista de anillos,
# el primero exterior y los demás agujeros. Y se comprueba que la suma
# cuadre con las componentes de spatstat, que es una comprobación que
# puede fallar.
piezas_y_agujeros <- function(ventana_sf) {
  g <- sf::st_geometry(sf::st_union(ventana_sf))[[1]]
  if (inherits(g, "MULTIPOLYGON")) {
    list(piezas = length(g),
         agujeros = sum(vapply(g, function(pieza) length(pieza) - 1L, 0L)))
  } else {
    list(piezas = 1L, agujeros = length(g) - 1L)
  }
}

resumen_ventana <- function(p, ventana_sf, fuera, nombre, descripcion) {
  a <- area.owin(p$window)
  pa <- piezas_y_agujeros(ventana_sf)
  if (pa$piezas + pa$agujeros != length(p$window$bdry))
    stop(sprintf("%s: %d piezas y %d agujeros no suman las %d componentes de frontera de spatstat",
                 nombre, pa$piezas, pa$agujeros, length(p$window$bdry)))
  list(nombre = nombre, descripcion = descripcion,
       n = npoints(p), fuera = fuera,
       area_km2 = r10(a / 1e6), perimetro_km = r10(perimeter(p$window) / 1000),
       lambda_km2 = r10(npoints(p) / (a / 1e6)),
       piezas = pa$piezas, agujeros = pa$agujeros,
       componentes_frontera = length(p$window$bdry),
       vertices = ppp_vertices(p$window))
}
D$m1 <- list(
  sedes_total = nrow(cole),
  urbana = resumen_ventana(p_urb, v_urb, fuera_urb, "Perímetro urbano",
                           "El suelo urbano de Bogotá, sin los cerros ni la ruralidad del D.C."),
  dc = resumen_ventana(p_dc, v_dc, fuera_dc, "Distrito Capital",
                       "El D.C. completo, incluida Sumapaz y los cerros orientales"),
  # El cociente es LA cifra del módulo: el mismo dato, la misma ciudad y
  # dos intensidades que se llevan un factor de más de cuatro. La ventana
  # no acompaña al estimador: forma parte de él.
  factor_lambda = r10(LAM_URB / LAM_DC),
  # Y el reverso, que es el que sorprende: la ventana grande no tiene
  # cuatro veces más sedes, tiene cuatro veces más SUELO. Al pasar del
  # perímetro urbano al D.C. entero, el numerador sube un 4,8 % y el
  # denominador se multiplica por 4,41. Toda la diferencia de lambda la
  # pone la ventana, y ninguna, el dato.
  diferencia_n = npoints(p_dc) - npoints(p_urb),
  aumento_n_pct = r10(100 * (npoints(p_dc) - npoints(p_urb)) / npoints(p_urb)),
  cociente_area = r10(A_DC / A_URB))
ancla(D$m1$factor_lambda, 4.2110, "el factor de lambda entre las dos ventanas", tol = 1e-3)

message(sprintf("  factor lambda = %.4f  ·  n difiere en %d  ·  el area, x%.2f",
                D$m1$factor_lambda, D$m1$diferencia_n, D$m1$cociente_area))
# =====================================================================
# MÓDULO 2 · La intensidad lambda: homogénea contra inhomogénea
# =====================================================================
message("2. intensidad por conteo")

# El estimador por conteo de toda la vida: n / |W|. Lo que el módulo
# enseña es que ese número solo describe el patrón si lambda es
# CONSTANTE, y que basta partir la ventana para verlo.
#
# `quadratcount` reparte una rejilla nx x ny sobre el rectángulo
# envolvente y recorta cada celda contra la ventana. En una ventana de 27
# partes eso deja celdas con área minúscula, y ahí el chi2 deja de valer:
# se publica cuántas celdas tienen esperanza < 5, que es el supuesto que
# el módulo 5 va a poner en duda. No se esconde en un aviso.
cuadrantes <- function(p, nx, ny = nx) {
  qc <- quadratcount(p, nx = nx, ny = ny)
  te <- quadrat.test(p, nx = nx, ny = ny)   # avisa si alguna esperanza < 5
  obs <- as.vector(qc); esp <- as.vector(te$expected)
  list(nx = nx, ny = ny, celdas = length(obs),
       n_obs = sum(obs), media = r10(mean(obs)), var = r10(var(obs)),
       # El índice de dispersión: var/media. Se publica aparte porque el
       # módulo 6 lo hace variar con el tamaño de celda y necesita la serie.
       dispersion = r10(var(obs) / mean(obs)),
       # Y LA NULA CONTRA LA QUE SE COMPARA, que NO siempre es 1. Este
       # campo nace de la revisión de contenido del 2026-09-08: el módulo 2
       # publicaba «vale 25,91; bajo Poisson valdría 1» sobre una rejilla
       # recortada contra una ventana de 22 piezas y 5 agujeros, donde las
       # 65 celdas vivas tienen esperanzas de 0,10 a 53,4. Ahí, bajo un
       # Poisson HOMOGÉNEO, el índice no vale 1: vale 15,2.
       #
       # La fórmula es exacta y se deriva en dos líneas. Con N_j ~ Poisson
       # independientes de media E_j, sobre m celdas:
       #     E[media] = Ē           E[var] = Ē + S²(E)
       # luego el cociente esperado es 1 + S²(E)/Ē. Cuando todas las
       # celdas miden lo mismo S²(E) = 0 y se recupera el 1 de los libros;
       # el exceso sobre 1 es exactamente la variación de las ÁREAS, que
       # no es una propiedad del patrón sino de la rejilla.
       #
       # El chi2 del test no está tocado por esto: usa E_j = lambda|A_j| y
       # por tanto ya corrige las áreas. Lo que estaba mal era la cifra de
       # al lado, puesta como si dijera lo mismo.
       dispersion_nula = r10(1 + var(esp) / mean(esp)),
       vacios = sum(obs == 0), maximo = max(obs),
       chi2 = r10(te$statistic), gl = as.integer(te$parameter["df"]),
       p_valor = pval(te$p.value), p_log10 = plog(te$p.value),
       esperanza_min = r10(min(esp)), esperanza_max = r10(max(esp)),
       celdas_esperanza_baja = sum(esp < 5))
}
q_urb <- suppressWarnings(cuadrantes(p_urb, 10))
q_jap <- cuadrantes(japanesepines, 5)
q_bei <- cuadrantes(bei, 10, 5)

D$m2 <- list(
  lambda_urbana_km2 = r10(LAM_URB),
  lambda_urbana_m2  = r10(npoints(p_urb) / A_URB),
  # La misma intensidad en tres unidades. No es relleno: el estudiante
  # que la calcule en m2 va a leer 5,7e-06 y tiene que reconocerla.
  lambda_urbana_ha  = r10(npoints(p_urb) / (A_URB / 1e4)),
  urbana = q_urb, japanesepines = q_jap, bei = q_bei,
  # EL REPARTO OBSERVADO, AGRUPADO, Y SU REFERENCIA DE POISSON.
  #
  # Se publican agrupados y no celda a celda por dos motivos, y el primero
  # lo destapó mirar el simulador funcionando: una celda de la ventana
  # urbana tiene 96 sedes, así que un histograma con una barra por valor
  # posible salían 97 barras, casi todas a cero. Ilegible.
  #
  # El segundo es la regla D10: la curva de referencia la calcula R con
  # `ppois` sobre los mismos bordes, no el navegador. Antes el simulador
  # evaluaba la Poisson en JavaScript, que es una cifra naciendo fuera de
  # R aunque sea una curva de modelo.
  #
  # LA REFERENCIA ES LA DE UN POISSON HOMOGÉNEO DE VERDAD, celda a celda
  # (auditoría R2 del 2026-10-26, V02). Y se dice «Poisson homogéneo», no
  # «λ constante»: una λ constante con puntos que se agrupan da una cola
  # como la de Bogotá, así que esta línea son las dos propiedades juntas. Hasta entonces era UNA Poisson de media común
  # para las 65 celdas, y se presentaba como «lo que daría una intensidad
  # constante»: es justo la referencia que el recuadro del mismo módulo
  # descarta, porque el perímetro recorta las celdas y no miden igual. Con
  # ella la «joroba» hacia 30 sedes que el estudiante veía separarse era
  # casi entera la rejilla: dibujaba 21,8 celdas en 30-35 donde λ
  # constante espera 2,7, y 0 celdas en 0-5 donde espera 13,1.
  #
  # La de ahora es la mezcla: bajo el Poisson homogéneo la celda j cuenta una
  # Poisson de media E_j = λ|A_j|, su área ya recortada, y el número
  # esperado de celdas en una clase es la suma, celda a celda, de la
  # probabilidad de que su conteo caiga en ella. Las clases son las de
  # `hist()`: la primera cerrada por la izquierda, así que incluye el 0
  # (el `diff(ppois(bordes))` de antes lo dejaba fuera).
  #
  # La de media común se conserva como SEGUNDA línea, rotulada como lo
  # que es: el 1 de los libros, que aquí no vale. Enseña el error que el
  # recuadro describe.
  urbana_hist = local({
    v <- as.vector(quadratcount(p_urb, nx = 10, ny = 10))
    E <- as.vector(suppressWarnings(quadrat.test(p_urb, nx = 10, ny = 10))$expected)
    h <- hist(v, breaks = 18, plot = FALSE)
    b <- h$breaks
    en_clase <- function(mu) {
      pr <- diff(ppois(b, mu)); pr[1] <- pr[1] + dpois(0, mu); pr
    }
    mezcla <- rowSums(vapply(E, en_clase, numeric(length(b) - 1L)))
    comun  <- en_clase(mean(v)) * length(v)
    # LA COLA DERECHA, que es lo que la prosa manda mirar: desde qué clase
    # la mezcla ya no espera, entre todas las que quedan, ni una vigésima
    # de celda, y cuántas celdas observadas caen ahí.
    resto <- rev(cumsum(rev(mezcla)))
    k <- which(resto < 0.05)[1]
    en_cola <- v[v > b[k]]
    list(centros = r6(h$mids), bordes = r6(b),
         conteo = as.integer(h$counts),
         teorico = r6(mezcla),
         teorico_media_comun = r6(comun),
         cola = list(desde = r6(b[k]), esperadas = r6(resto[k]),
                     celdas = length(en_cola), minimo = min(en_cola), maximo = max(en_cola)))
  }),
  # bei es el contraste canónico: 3 604 árboles cuya intensidad varía
  # con la elevación del terreno, y por eso su chi2 es enorme. El
  # capítulo 5 lo modela; aquí solo se constata que lambda no es una
  # constante y que un solo número la describía mal.
  bei_veces_chi2 = r10(q_bei$chi2 / q_jap$chi2))

# Lo que la línea y la prosa del módulo 2 afirman de la referencia nueva.
# La mezcla reparte las 65 celdas entre las clases, como las barras; y
# las celdas de la cola superan TODAS la esperanza de la celda más grande,
# que es lo que la frase «ni la celda entera más grande esperaría más»
# da por hecho.
local({
  hu <- D$m2$urbana_hist
  ancla(sum(hu$teorico), q_urb$celdas, "la mezcla reparte todas las celdas vivas", tol = 1e-4)
  ancla(sum(hu$teorico_media_comun), q_urb$celdas,
        "la de media común reparte todas las celdas vivas", tol = 1e-4)
  if (!(hu$cola$celdas > 0 && hu$cola$minimo > q_urb$esperanza_max))
    stop("las celdas de la cola ya no superan la esperanza de la celda más grande: ",
         "el módulo 2 lo afirma")
})

# El ancla de este módulo es una identidad, no una cita: el chi2 del test
# de cuadrantes ES el índice de dispersión multiplicado por los grados de
# libertad, cuando las celdas tienen la misma área. `japanesepines` vive
# en el cuadrado unidad, así que ahí tiene que cuadrar exacto.
ancla(q_jap$chi2, q_jap$dispersion * q_jap$gl,
      "chi2 = indice de dispersion x gl, en celdas de igual area", tol = 1e-6)

# LA OTRA CARA DE ESA MISMA ANCLA, que faltaba y es la que se pagó. Si en
# celdas de igual área el chi2 ES el índice de dispersión por los grados
# de libertad, entonces en celdas DESIGUALES el índice mide otra cosa, y
# hay que saber cuánto. Dos comprobaciones:
#
#  1. donde las celdas son iguales —japanesepines en un cuadrado— la nula
#     tiene que ser 1, o la fórmula está mal escrita;
#  2. donde no lo son —la ventana urbana— la fórmula se contrasta contra
#     una simulación de Poisson homogéneo sobre esas MISMAS áreas.
ancla(q_jap$dispersion_nula, 1, "la nula del índice de dispersión en celdas iguales",
      tol = 1e-9)
local({
  set.seed(SEM_CSR + 200L)
  esp <- as.vector(suppressWarnings(quadrat.test(p_urb, nx = 10, ny = 10))$expected)
  sim <- replicate(4000, { N <- rpois(length(esp), esp); var(N) / mean(N) })
  ancla(mean(sim), q_urb$dispersion_nula,
        "la nula del índice de dispersión, simulada sobre las áreas recortadas",
        tol = 0.15)
})

message(sprintf("  urbana 10x10: chi2=%.1f (gl=%d, p=10^%.1f) · %d celdas con esperanza < 5",
                q_urb$chi2, q_urb$gl, q_urb$p_log10, q_urb$celdas_esperanza_baja))

# =====================================================================
# MÓDULO 3 · Los tres regímenes
# =====================================================================
message("3. los tres regimenes")

# Las mismas cifras que el capítulo 1 publica para los tres canónicos,
# recalculadas aquí a propósito: si el capítulo 4 leyera las del 1,
# una divergencia entre los dos pasaría inadvertida. El auditor las
# contrasta entre capítulos.
regimen <- function(p, nombre, fuente, regimen) {
  a <- area.owin(p$window); n <- npoints(p); nn <- nndist(p)
  esperada <- 0.5 / sqrt(n / a)
  list(nombre = nombre, fuente = fuente, regimen = regimen,
       n = n, area = r10(a), lambda = r10(n / a),
       # La ventana viaja CON el patrón. Sin ella, el auditor en Python
       # tendría que transcribir a mano que `redwood` vive en
       # [0,1]x[-1,0] y `swedishpines` en [0,96]x[0,100], y una
       # transcripción a mano en el control es exactamente lo que el
       # control existe para no tener que creerse.
       ventana = r10(c(p$window$xrange[1], p$window$yrange[1],
                       p$window$xrange[2], p$window$yrange[2])),
       ventana_rectangular = as.integer(is.rectangle(p$window)),
       perimetro = r10(perimeter(p$window)),
       nn_media = r10(mean(nn)), nn_sd = r10(sd(nn)),
       nn_min = r10(min(nn)), nn_max = r10(max(nn)),
       nn_esperada = r10(esperada),
       clark_evans = r10(mean(nn) / esperada),
       # Donnelly corrige el borde subiendo el denominador con el
       # perímetro. La fórmula se escribe en vez de heredarla, y se ancla
       # contra `clarkevans()` más abajo: el convenio queda a la vista Y
       # verificado. El 0.0412 es el de spatstat, no el 0.041 que se cita.
       clark_evans_donnelly = r10(
         mean(nn) / (0.5 * sqrt(a / n) +
                     (0.0514 + 0.0412 / sqrt(n)) * perimeter(p$window) / n)))
}
# La DISTRIBUCIÓN de la distancia al vecino, no solo su media: el
# simulador del módulo 3 la pinta, y con la media sola habría que
# inventarse la forma en el navegador. Veinte cajas por patrón.
histo_nn <- function(p, cajas = 20L) {
  nn <- nndist(p)
  br <- seq(0, max(nn), length.out = cajas + 1L)
  h <- hist(nn, breaks = br, plot = FALSE)
  list(centros = r6(h$mids), conteo = as.integer(h$counts), max = r6(max(nn)))
}

D$m3 <- list(
  cells = regimen(cells, "Células biológicas", "Crick y Ripley, vía spatstat.data", "regular"),
  japanesepines = regimen(japanesepines, "Pinos japoneses", "Numata (1961)", "aleatorio"),
  redwood = regimen(redwood, "Plántulas de secuoya", "Strauss (1975) / Ripley (1977)", "agregado"),
  swedishpines = regimen(swedishpines, "Pinos suecos", "Strand (1972)", "regular"),
  bogota = regimen(p_urb, "Sedes educativas de Bogotá",
                   "SED Bogotá 12.25, ventana urbana", "hacia agregado"))

# Las anclas contra la implementación de referencia. `clarkevans()`
# devuelve el ingenuo y el de Donnelly; si spatstat cambiara de convenio,
# esto para el precálculo en vez de publicar otra cifra.
for (nm in c("cells", "japanesepines", "redwood", "swedishpines")) {
  pp <- get(nm)
  ce <- clarkevans(pp)
  ancla(D$m3[[nm]]$clark_evans, ce[["naive"]],
        sprintf("R ingenuo de %s contra clarkevans()", nm), tol = 1e-8)
  if ("Donnelly" %in% names(ce))
    ancla(D$m3[[nm]]$clark_evans_donnelly, ce[["Donnelly"]],
          sprintf("R de Donnelly de %s contra clarkevans()", nm), tol = 1e-8)
}
# Y el orden de los tres regímenes, que es la afirmación del módulo: si
# alguna vez dejara de cumplirse, el módulo estaría enseñando algo falso.
if (!(D$m3$cells$clark_evans > 1 &&
      D$m3$redwood$clark_evans < 1 &&
      abs(D$m3$japanesepines$clark_evans - 1) < 0.15))
  stop("los tres regímenes ya no se ordenan como el módulo 3 afirma")

for (nm in c("cells", "japanesepines", "redwood", "swedishpines"))
  D$m3[[nm]]$histograma_nn <- histo_nn(get(nm))
D$m3$bogota$histograma_nn <- histo_nn(p_urb)

message(sprintf("  R: cells=%.4f  japanesepines=%.4f  redwood=%.4f  bogota=%.4f",
                D$m3$cells$clark_evans, D$m3$japanesepines$clark_evans,
                D$m3$redwood$clark_evans, D$m3$bogota$clark_evans))

# =====================================================================
# MÓDULO 4 · CSR: el proceso de Poisson homogéneo y sus dos propiedades
# =====================================================================
message("4. CSR y sus dos propiedades")

# CSR se define por DOS cosas, y el módulo las separa porque el estudiante
# suele quedarse con la segunda:
#   (1) el NÚMERO de puntos en una región A es Poisson de media lambda|A|
#   (2) DADO ese número, las posiciones son uniformes e independientes
# La primera es la que se olvida, y es la que explica por qué dos
# realizaciones del mismo proceso no tienen el mismo n.
set.seed(SEM_CSR)
N_REAL <- 2000L
LAM_DEMO <- 65                       # la lambda de japanesepines, por comparar
conteos <- replicate(N_REAL, npoints(rpoispp(LAM_DEMO, win = owin())))

# La comprobación de la propiedad (1): media y varianza del conteo tienen
# que valer lambda|W| las dos. Que coincidan ENTRE SÍ es la firma de
# Poisson, y es lo que el simulador enseña.
D$m4 <- list(
  n_realizaciones = N_REAL, lambda = LAM_DEMO,
  conteo_media = r10(mean(conteos)), conteo_var = r10(var(conteos)),
  conteo_min = min(conteos), conteo_max = max(conteos),
  conteo_esperado = LAM_DEMO,
  # El histograma que el simulador pinta, contra la Poisson teórica. Se
  # publican los dos: la ley y la muestra, para que se vea que el ajuste
  # es bueno y no perfecto, que es justamente el punto.
  hist_k = seq(min(conteos), max(conteos)),
  hist_obs = as.integer(table(factor(conteos, levels = seq(min(conteos), max(conteos))))),
  hist_teorico = r10(dpois(seq(min(conteos), max(conteos)), LAM_DEMO) * N_REAL))

ancla(D$m4$conteo_media, LAM_DEMO, "media del conteo bajo CSR = lambda|W|", tol = 0.6)
ancla(D$m4$conteo_var,   LAM_DEMO, "varianza del conteo bajo CSR = lambda|W|", tol = 3.5)

# LA SEGUNDA MITAD DEL MÓDULO, y la que engancha con el 11: el azar NO se
# ve uniforme. Se miden 2 000 realizaciones de CSR y se publica el
# recorrido de su R de Clark-Evans. Que el azar puro llegue a R = 0,87 y
# a R = 1,13 es lo que hace inútil comparar una R contra 1 a ojo, y es el
# argumento de las envolventes tres módulos más adelante.
set.seed(SEM_CSR + 1L)
Rs <- replicate(N_REAL, {
  z <- rpoispp(LAM_DEMO, win = owin())
  if (npoints(z) < 3) return(NA_real_)
  mean(nndist(z)) / (0.5 / sqrt(npoints(z) / area.owin(z$window)))
})
Rs <- Rs[is.finite(Rs)]
D$m4$R_csr <- list(
  n = length(Rs), media = r10(mean(Rs)), sd = r10(sd(Rs)),
  min = r10(min(Rs)), max = r10(max(Rs)),
  q025 = r10(unname(quantile(Rs, 0.025))), q975 = r10(unname(quantile(Rs, 0.975))),
  # Cuántas de las 2 000 realizaciones de azar puro darían, leídas a ojo,
  # un veredicto equivocado si el umbral fuera «R < 1 es agregado».
  bajo_1 = sum(Rs < 1), sobre_1 = sum(Rs > 1),
  # El histograma de las 2 000 R del azar puro. Es la imagen que hace
  # entendible el módulo 11 seis módulos antes de llegar a él.
  hist_centros = r6(hist(Rs, breaks = 30, plot = FALSE)$mids),
  hist_conteo = as.integer(hist(Rs, breaks = 30, plot = FALSE)$counts))
message(sprintf("  R bajo CSR: media=%.4f  recorrido [%.4f, %.4f]  IC95 [%.4f, %.4f]",
                D$m4$R_csr$media, D$m4$R_csr$min, D$m4$R_csr$max,
                D$m4$R_csr$q025, D$m4$R_csr$q975))

# Tres realizaciones para el simulador, con su n distinto a la vista.
set.seed(SEM_CSR + 2L)
D$m4$realizaciones <- lapply(1:3, function(i) {
  z <- rpoispp(LAM_DEMO, win = owin())
  list(n = npoints(z), x = r10(z$x), y = r10(z$y),
       clark_evans = r10(mean(nndist(z)) /
                         (0.5 / sqrt(npoints(z) / area.owin(z$window)))))
})

# =====================================================================
# MÓDULO 5 · El test de cuadrantes y SU CEGUERA
# =====================================================================
message("5. la ceguera del test de cuadrantes")

# La demostración no es «dos patrones con un chi2 PARECIDO»: es dos
# patrones con el chi2 IDÉNTICO, por construcción, y estructuras
# opuestas. Se toma `redwood` —agregado— y se rehace punto por punto
# conservando EXACTAMENTE cuántos caen en cada celda, pero repartiéndolos
# uniformemente dentro de la suya. Los conteos son los mismos, luego el
# chi2 es el mismo hasta el último decimal; y sin embargo uno tiene
# grumos de dos metros y el otro no tiene ninguno.
#
# Que sea EXACTO y no aproximado importa: un chi2 «parecido» invita a
# discutir si la diferencia es del azar. Con el mismo número no hay
# discusión posible, y lo que queda es la pregunta del módulo: entonces,
# ¿qué es lo que el chi2 no mira?
NX5 <- 5L

# `ppp_rebaraja()` vive en puntual.R, con la convención de celda que
# costó dos intentos y la comprobación de conteos dentro. La comparte con
# el ejercicio E2 del capítulo, en genera_soluciones.R: copiarla aquí es
# como las dos dejarían de comprobar lo mismo.
red_reb <- ppp_rebaraja(redwood, NX5, NX5, SEM_CIEGO)

q_red <- cuadrantes(redwood, NX5)
q_reb <- cuadrantes(red_reb, NX5)

# LOS 25 CONTEOS, CELDA A CELDA.
#
# El módulo afirma que la rebaraja conserva el conteo de cada celda «uno a
# uno» y pide mirarlo en los dos mapas. Quien no ve los mapas no tiene
# dónde mirarlo: el chi2 idéntico es la CONSECUENCIA de esa igualdad, no
# la igualdad misma —dos repartos distintos pueden dar chi2 parecidos, y
# por eso el auditor compara los conteos y no el estadístico—. Se publican
# para que la tabla de respaldo del `.geomapa` pueda decirlo, que es la
# vía al dato de quien no ve el lienzo (T3.3).
#
# ORDEN DECLARADO: filas de ARRIBA ABAJO y columnas de izquierda a
# derecha, que es como `quadratcount()` las imprime y como se ven en el
# mapa. Los rótulos son los intervalos de `cut()` tal cual, con su
# corchete: enseñan de paso por qué lado está cerrada cada celda, que es
# el convenio que el auditor reproduce a mano.
qc_red <- quadratcount(redwood, nx = NX5, ny = NX5)
qc_reb <- quadratcount(red_reb, nx = NX5, ny = NX5)
por_filas <- function(qc) {
  m <- as.matrix(qc)
  lapply(seq_len(nrow(m)), function(i) as.integer(m[i, ]))
}
celdas_m5 <- list(
  nx = NX5, ny = NX5,
  filas_y = dimnames(qc_red)$y, columnas_x = dimnames(qc_red)$x,
  original = por_filas(qc_red), rebarajado = por_filas(qc_reb))
# El ancla sobre lo que la tabla va a publicar: no basta con que el chi2
# coincida, tienen que coincidir las 25 celdas.
ancla(sum(unlist(celdas_m5$original) != unlist(celdas_m5$rebarajado)), 0,
      "las 25 celdas del modulo 5 tienen el mismo conteo en los dos patrones")
ancla(sum(unlist(celdas_m5$original)), npoints(redwood),
      "los 25 conteos del modulo 5 suman los puntos del patron")
# La comprobación de que los conteos se conservan vive DENTRO de
# `ppp_rebaraja()`: es de la función, no de quien la llama. Aquí queda el
# ancla sobre lo que el módulo publica, que es el chi2 idéntico.
ancla(q_reb$chi2, q_red$chi2, "el chi2 de los dos patrones del módulo 5 es el mismo", tol = 1e-9)

# Y lo que SÍ los separa, adelantado aquí y desarrollado en los módulos
# 7 a 9: la distancia media al vecino más próximo, que cae un tercio.
D$m5 <- list(
  nx = NX5, n = npoints(redwood),
  original = c(q_red, list(nombre = "redwood original", regimen = "agregado")),
  rebarajado = c(q_reb, list(nombre = "redwood rebarajado por celda",
                             regimen = "uniforme dentro de cada celda")),
  nn_original = r10(mean(nndist(redwood))),
  nn_rebarajado = r10(mean(nndist(red_reb))),
  nn_cociente = r10(mean(nndist(red_reb)) / mean(nndist(redwood))),
  ce_original = r10(clarkevans(redwood)[["naive"]]),
  ce_rebarajado = r10(clarkevans(red_reb)[["naive"]]),
  celdas = celdas_m5,
  # Las coordenadas de los dos, para pintarlos lado a lado. 62 puntos por
  # patrón: 0,5 KB del presupuesto y son el módulo entero.
  x1 = r10(redwood$x), y1 = r10(redwood$y),
  x2 = r10(red_reb$x), y2 = r10(red_reb$y))
message(sprintf("  chi2 identico = %.6f  ·  d_nn media: %.4f -> %.4f (x%.2f)",
                q_red$chi2, D$m5$nn_original, D$m5$nn_rebarajado, D$m5$nn_cociente))

# =====================================================================
# MÓDULO 6 · El tamaño del cuadrante: esto es el MAUP otra vez
# =====================================================================
message("6. el tamano del cuadrante")

# El mismo patrón, la misma pregunta, y el veredicto cambia con el tamaño
# de la celda. Es literalmente el efecto de escala del capítulo 3, ahora
# sobre un patrón puntual, y por eso el módulo se llama así.
barrido <- function(p, nombre, nxs) {
  filas <- lapply(nxs, function(k) {
    q <- suppressWarnings(cuadrantes(p, k))
    data.table(patron = nombre, nx = k, celdas = q$celdas,
               media = q$media, dispersion = q$dispersion,
               chi2 = q$chi2, gl = q$gl, p_valor = q$p_valor,
               esperanza_min = q$esperanza_min,
               celdas_esperanza_baja = q$celdas_esperanza_baja,
               rechaza = as.integer(q$p_valor < 0.05))
  })
  rbindlist(filas)
}
NXS <- c(2L, 3L, 4L, 5L, 6L, 8L, 10L, 12L, 15L, 20L)
b_red <- barrido(redwood, "redwood", NXS)
b_jap <- barrido(japanesepines, "japanesepines", NXS)
b_urb <- barrido(p_urb, "bogota_urbana", NXS)

D$m6 <- list(
  nxs = NXS,
  redwood = as.list(b_red), japanesepines = as.list(b_jap), bogota = as.list(b_urb),
  # LA CIFRA DEL MÓDULO: con qué tamaño de celda el veredicto cambia de
  # signo sobre el MISMO patrón. Si algún día dejara de haber cambio, el
  # módulo tendría que decir otra cosa, así que se comprueba abajo.
  japanesepines_rechazos = sum(b_jap$rechaza),
  japanesepines_celdas_rechazo = b_jap$nx[b_jap$rechaza == 1],
  redwood_rechazos = sum(b_red$rechaza),
  # Y el aviso que el módulo tiene que dar: a partir de cierto nx, la
  # esperanza por celda baja de 5 y el chi2 deja de valer. La escala que
  # más resuelve es la que rompe el supuesto.
  redwood_nx_esperanza_baja = b_red$nx[b_red$celdas_esperanza_baja > 0][1])

# POR QUÉ EMPEORA EL p DE LA REJILLA MÁS FINA (auditoría R2 del
# 2026-10-26, V05). El módulo decía que el p de 20×20 empeora porque, con
# esperanzas minúsculas, el χ² deja de seguir su distribución: «la huella
# del supuesto roto». Va al revés. Simulando la nula, el p de 20×20 sale
# MAYOR que el asintótico de la tabla: la aproximación rota lo hacía
# parecer mejor, no peor. Y el empeoramiento es real: con celdas iguales,
# X² = (m/n)·ΣO² − n, así que el χ² solo depende de cuántas PAREJAS de
# puntos comparten celda, y con celdas más pequeñas que los grumos quedan
# pocas. Se publican las dos cosas: las parejas, contra las C(n,2)/m que
# daría el azar, y el p de Monte Carlo de `quadrat.test`, que es la orden
# que la prosa nombra. Ojo con esa orden: rompe los empates del
# estadístico con `jitter()`, y con un χ² tan discreto eso la acerca a un
# p medio; la cifra es la de la orden, con su semilla y su nsim, no la
# del p exacto.
NSIM_QMC <- 99999L
qmc <- local({
  f <- file.path(CACHE, sprintf("cap4_quadrat_mc_redwood_%d.rds", NSIM_QMC))
  if (file.exists(f)) readRDS(f) else {
    # Sin tocar el generador de lo que viene detrás: con caché o sin ella,
    # el resto del precálculo tiene que ver el mismo estado aleatorio.
    estado <- if (exists(".Random.seed", envir = globalenv())) get(".Random.seed", envir = globalenv())
    v <- lapply(c(10L, 20L), function(k) {
      set.seed(SEM_CIEGO + k)
      quadrat.test(redwood, nx = k, ny = k, method = "MonteCarlo", nsim = NSIM_QMC)$p.value
    })
    if (!is.null(estado)) assign(".Random.seed", estado, envir = globalenv())
    names(v) <- c("nx10", "nx20"); saveRDS(v, f); v
  }
})
D$m6$redwood_fina <- local({
  k <- length(NXS)
  O <- as.vector(quadratcount(redwood, nx = NXS[k], ny = NXS[k]))
  n <- sum(O); m <- length(O)
  list(nx = NXS[k], parejas = as.integer(sum(choose(O, 2))),
       parejas_azar = r10(choose(n, 2) / m),
       nsim_mc = NSIM_QMC,
       p_mc = r10(qmc$nx20), p_mc_10 = r10(qmc$nx10),
       veces_mc = r10(qmc$nx20 / b_red$p_valor[k]))
})
local({
  rf <- D$m6$redwood_fina; k <- length(NXS)
  ancla(rf$parejas, (sum(as.vector(quadratcount(redwood, nx = rf$nx))^2) - npoints(redwood)) / 2,
        "parejas que comparten celda = (ΣO² − n)/2", tol = 0)
  # Las dos afirmaciones del párrafo, comprobadas: el p de la rejilla fina
  # empeora también simulando la nula (no es un artefacto), y la
  # aproximación lo daba MÁS pequeño (tira hacia el otro lado).
  if (!(rf$p_mc > rf$p_mc_10))
    stop("simulando la nula, el p de 20×20 ya no es peor que el de 10×10: el módulo 6 lo afirma")
  if (!(rf$p_mc > b_red$p_valor[k]))
    stop("el p de Monte Carlo de 20×20 ya no supera al asintótico: el módulo 6 lo afirma")
  if (!(rf$parejas > rf$parejas_azar))
    stop("en 20×20 ya no comparten celda más parejas que con el azar: el módulo 6 lo afirma")
})
# POR QUÉ NO RECHAZA LA REJILLA MÁS GRUESA (verificación de los rojos R2,
# 2026-10-27). El módulo decía «con cuatro celdas no hay resolución para
# ver los grumos», que choca con el módulo 5 arreglado (V06): los grumos
# pequeños SÍ le llegan al χ² por los conteos. Y le llegan aquí: con 2×2 el
# índice de dispersión ya pasa del doble del 1 que tocaría en un cuadrado.
# Lo que falta es potencia: con tres grados de libertad el azar da un χ²
# así de grande una vez de cada pocas. Es lo que se publica.
D$m6$redwood_gruesa <- local({
  k <- 1L
  p_arriba <- pchisq(b_red$chi2[k], b_red$gl[k], lower.tail = FALSE)
  list(nx = NXS[k], dispersion = b_red$dispersion[k], gl = b_red$gl[k],
       p_arriba = r10(p_arriba), una_de_cada = as.integer(round(1 / p_arriba)))
})
local({
  rg <- D$m6$redwood_gruesa
  if (!(rg$dispersion > 2 && rg$p_arriba > 0.05 && b_red$rechaza[1] == 0L))
    stop("la 2×2 de las secuoyas ya no es «más del doble de dispersa y aun así no rechaza»: ",
         "el módulo 6 lo afirma")
})
message(sprintf("  redwood 20x20: %d parejas en la misma celda (azar %.2f) · p MC %.5f, x%.1f el asintótico",
                D$m6$redwood_fina$parejas, D$m6$redwood_fina$parejas_azar,
                D$m6$redwood_fina$p_mc, D$m6$redwood_fina$veces_mc))
if (D$m6$japanesepines_rechazos == 0L && D$m6$redwood_rechazos == length(NXS))
  message("  (sin cambio de veredicto en japanesepines: el módulo 6 lo dice así)")
message(sprintf("  redwood rechaza en %d de %d tamaños · esperanza < 5 desde nx=%s",
                D$m6$redwood_rechazos, length(NXS),
                as.character(D$m6$redwood_nx_esperanza_baja)))

# =====================================================================
# Las funciones de resumen: la maquinaria común de los módulos 7 a 11
# =====================================================================

# LAS CURVAS SE CALCULAN EN LA REJILLA FINA DE SPATSTAT Y SE PUBLICAN EN
# UNA DE 101 NODOS. No al revés, y la diferencia no es de peso sino de
# corrección: pasarle a `Kest` una r gruesa cambia la estimación —el
# estimador de bordes trabaja sobre los intervalos que se le den— y `pcf`
# directamente necesita rejilla fina para el suavizado. Se calcula con lo
# que spatstat elija y se INTERPOLA para publicar.
rejilla_r <- function(fv, n = N_R) ppp_rejilla_r(fv, n)
curva <- function(fv, col, rg) r6(ppp_curva(fv, col, rg))

# =====================================================================
# MÓDULO 7 · Distancias al vecino más próximo: G y F
# =====================================================================
message("7. las funciones G y F")

# G mira desde los PUNTOS: la distribución de la distancia de cada punto
# a su vecino más próximo. F mira desde el ESPACIO VACÍO: desde una
# rejilla de sitios cualesquiera, la distancia al punto más cercano. La
# pareja separa los regímenes en direcciones opuestas —un patrón agregado
# deja mucho hueco, así que su G sube pronto y su F tarde— y por eso el
# módulo las enseña juntas y no una detrás de otra.
# LA G VA CON DOS CURVAS Y NO CON UNA, y el motivo lo destapó la primera
# pasada. El estimador de Kaplan-Meier —el que corrige el borde— vale
# CERO en r = 0 por convenio, así que el atomo que los puntos duplicados
# ponen justo ahí no se ve: G(0) salía 0,0000 con 79 sedes coincidentes
# encima de la mesa. La G empírica (`raw`, sin corregir) sí lo enseña, y
# vale 0,037494, que es exactamente la fracción de sedes con un vecino a
# distancia cero. No es un error de spatstat ni un detalle: es que la
# corrección de borde y el atomo viven en el mismo punto de la curva, y
# el módulo lo enseña poniendo las dos una encima de otra.
# LA F NO SALE DE `Fest`, Y ESO VA DECLARADO. La revisión de contenido
# del 2026-09-08 encontró que la F publicada era falsa —F(0,003) = 0,379
# sobre `cells`, donde 42 discos de ese radio cubren el 0,12 % del
# cuadrado— y aisló la causa: `Fest` se apoya en `distmap()`, la
# transformada de distancia compilada, que en esta instalación devuelve
# 0,492 donde la distancia exacta es 0,7071. `nncross`, `bdist.points`,
# `crossdist` y `pairdist` sí son exactas, y sobre ellas se escribe
# `ppp_F_borde()` en `puntual.R`. G no está tocada: se apoya en `nndist`,
# que es exacta, y el arnés ya la recalculaba.
#
# El r y la lambda siguen saliendo de `Fest`: `r` es aritmética sobre el
# tamaño de la ventana y `theo` = 1 - exp(-lambda pi r^2) coincide con el
# cálculo por fuerza bruta hasta la quinta cifra. Lo único que se
# reemplaza es la columna EMPÍRICA, que es la que estaba rota.
#
# Y LA F DE BOGOTÁ ESTUVO MAL HASTA EL 2026-09-17, por otra razón: los
# sitios de la rejilla que caían FUERA de la ventana urbana se contaban
# como espacio vacío —160 000 en vez de 62 762—, y la curva no pasaba de
# 0,363. El arreglo y su historia están en `ppp_F_borde()`. Los tres
# canónicos no cambiaron ni en un decimal, porque su caja es su ventana, y
# el Taller 2 tampoco (comprobado sobre sus 60 patrones). Desde entonces se
# publica cuántos sitios caen dentro, y un ancla más abajo lo vigila.
#
# LA J DE VAN LIESHOUT Y BADDELEY (1996) entra el mismo día, a petición de
# Javier: J(r) = (1 - G(r)) / (1 - F(r)). Tres decisiones:
#   · G y F se estiman IGUAL, por muestra reducida y con el mismo umbral
#     (`ppp_G_borde` y `ppp_F_borde`). `Jest()` no sirve: llama a `Fest()`.
#   · Se publica solo donde F <= 0,9. No es un corte de este capítulo: es
#     el rango de lectura que el propio `Jest()` fija en su atributo
#     `alim`. Más allá el denominador es un resto pequeño y J es ruido.
#   · Se publica en la rejilla de F, que es donde F es exacta. La G de
#     muestra reducida se calcula ahí mismo, sin interpolar.
# El umbral se publica: la prosa lo cita y el auditor comprueba que sea el
# de `Jest`, no uno elegido a ojo.
J_UMBRAL_F <- 0.9
gf <- function(p, nombre) {
  g <- Gest(p, correction = c("km", "none"))   # `none` da la columna `raw`
  f <- Fest(p, correction = "km")              # solo por su `r` y su `theo`
  rg_g <- rejilla_r(g); rg_f <- rejilla_r(f)
  nn <- nndist(p)
  fb <- ppp_F_borde(p, rg_f)
  # La teórica se escribe, no se hereda: así el arnés compara dos
  # implementaciones y no una consigo misma. Y se compara EN LA REJILLA
  # NATIVA de spatstat, no en la de publicación: interpolar una curva
  # convexa a 101 nodos mete un error de 1,25e-4 que no es desacuerdo de
  # fórmula sino de rejilla, y auditar contra él escondería la señal
  # detrás del ruido del propio arnés. En su rejilla la diferencia es
  # exactamente cero.
  ancla(max(abs(ppp_F_teorica(intensity(p), f$r) - as.numeric(f$theo))), 0,
        sprintf("la F teórica escrita a mano contra la de spatstat en %s", nombre),
        tol = 1e-12)
  # Se publica la escrita a mano, evaluada en los nodos de publicación:
  # es la exacta, sin el error de interpolar.
  f_teo <- ppp_F_teorica(intensity(p), rg_f)

  # LA J, en el tramo en que F <= 0,9 (el `alim` de `Jest`). `hasta` es un
  # prefijo de la rejilla: F no decrece, y el auditor lo comprueba.
  g_rs <- ppp_G_borde(p, rg_f)
  hasta <- max(which(fb$f <= J_UMBRAL_F))
  j <- (1 - g_rs[seq_len(hasta)]) / (1 - fb$f[seq_len(hasta)])
  k <- 2:hasta                      # r > 0: en r = 0 J vale 1 por definición…
  # …salvo si hay duplicados, y por eso `j_en_cero` se publica aparte.

  # LAS TRES MEDIANAS, que ordenan los regímenes en una línea: la distancia
  # a la que G llega a 1/2 (ya estaba), la r a la que F llega a 1/2 —
  # interpolada entre los dos nodos que la encierran— y la que tendrían
  # las dos bajo CSR, que es la misma: 1 - exp(-lambda pi r^2) = 1/2.
  i5 <- which(fb$f >= 0.5)[1]
  f_mediana <- rg_f[i5 - 1] + (0.5 - fb$f[i5 - 1]) *
    (rg_f[i5] - rg_f[i5 - 1]) / (fb$f[i5] - fb$f[i5 - 1])

  list(nombre = nombre, n = npoints(p),
       # G(0) > 0 SOLO puede pasar con puntos duplicados, y es la cifra
       # que la decisión 3 de Javier convierte en material.
       coincidentes = sum(nn == 0),
       coincidentes_pct = r10(100 * sum(nn == 0) / npoints(p)),
       r_g = r6(rg_g), g_obs = curva(g, "km", rg_g), g_teo = curva(g, "theo", rg_g),
       g_emp = curva(g, "raw", rg_g), g_emp_en_cero = r6(g[["raw"]][1]),
       r_f = r6(rg_f), f_obs = r6(fb$f), f_teo = r6(f_teo),
       f_rejilla = fb$n_rejilla,
       f_sitios = fb$n_sitios, f_sitios_efectivos = fb$n_efectivos,
       # La distancia a la que G alcanza la mitad de los puntos: una sola
       # cifra que resume la curva y se puede comparar entre patrones.
       g_mediana = r6(unname(quantile(nn, 0.5))),
       f_mediana = r6(f_mediana),
       csr_mediana = r6(sqrt(log(2) / (intensity(p) * pi))),
       r_j = r6(rg_f[seq_len(hasta)]), j_obs = r6(j),
       j_r_lim = r6(rg_f[hasta]),
       j_en_cero = r6(j[1]),
       j_min = r6(min(j[k])), r_j_min = r6(rg_f[k][which.min(j[k])]),
       j_max = r6(max(j[k])), r_j_max = r6(rg_f[k][which.max(j[k])]),
       j_bajo_1 = sum(j[k] < 1), j_nodos = length(k))
}
D$m7 <- list(
  cells = gf(cells, "Células biológicas"),
  japanesepines = gf(japanesepines, "Pinos japoneses"),
  redwood = gf(redwood, "Plántulas de secuoya"),
  bogota = gf(p_urb, "Sedes educativas, ventana urbana"))
D$m7$j_umbral_f <- J_UMBRAL_F

# EL ANCLA QUE HABRÍA CAZADO LA F ROTA EN EL PRIMER INTENTO, y que no
# existía. Bajo CSR la F empírica TIENE que seguir a la teórica: es la
# definición del proceso, no una propiedad que haya que estimar. Promediar
# sobre réplicas separa el sesgo del estimador —que es lo que se audita—
# del ruido de muestreo de una realización suelta. Con lambda = 400 y 20
# réplicas el error del estimador de muestra reducida es de 0,002; la
# `Fest` averiada erraba por más de 0,5, así que esto la para en seco.
local({
  set.seed(SEM_CSR + 100L)
  lam <- 400; M <- 20L
  rg  <- seq(0, 2 / sqrt(lam), length.out = 40)
  acc <- matrix(NA_real_, M, length(rg))
  for (k in seq_len(M)) acc[k, ] <- ppp_F_borde(rpoispp(lam, win = owin()), rg)$f
  ancla(max(abs(colMeans(acc) - ppp_F_teorica(lam, rg))), 0,
        "la F empírica sigue a la teórica bajo CSR (20 réplicas)", tol = 0.01)
})

# Y LA AFIRMACIÓN DEL MÓDULO, convertida en ancla: la pareja G/F separa
# los regímenes en direcciones OPUESTAS. Si algún día deja de cumplirse,
# el módulo 7 estaría enseñando algo que su propia figura desmiente —que
# es exactamente lo que pasó mientras la F estuvo rota.
local({
  mitad <- function(r, y) r[which.min(abs(y - 0.5))]
  for (nm in c("cells", "redwood")) {
    d <- D$m7[[nm]]
    rf <- mitad(d$r_f, d$f_obs)
    rg <- mitad(d$r_g, d$g_obs)
    antes_G <- rg < rf
    esperado <- (nm == "redwood")   # agregado: G sube antes; regular: al revés
    if (antes_G != esperado)
      stop(sprintf("ANCLA ROTA · en %s, G alcanza 0,5 en r=%.4f y F en r=%.4f: %s",
                   nm, rg, rf,
                   "el módulo 7 afirma lo contrario para este régimen"))
    N_ANCLAS <<- N_ANCLAS + 1L
  }
})

# EL ANCLA QUE HABRÍA PARADO LA F DE BOGOTÁ, que tampoco existía: la
# fracción de la rejilla que cae dentro de la ventana TIENE que ser la
# fracción de la caja que ocupa la ventana. Con los sitios de fuera dentro,
# la primera valía 1 y la segunda 0,394. La tolerancia es de rejilla: 400
# sitios por lado sobre un contorno de 13 767 vértices.
for (nm in c("cells", "japanesepines", "redwood", "bogota")) {
  d <- D$m7[[nm]]
  w <- if (nm == "bogota") Window(p_urb) else Window(get(nm))
  ancla(d$f_sitios / d$f_rejilla, area(w) / area(as.rectangle(w)),
        sprintf("los sitios de F de %s son los de la ventana, no los de su caja", nm),
        tol = 0.02)
}

# LO QUE EL MÓDULO AFIRMA DE J, convertido en anclas. Si una regeneración
# lo cambia, el texto miente y esto para.
local({
  J <- D$m7
  if (!(J$cells$j_min > 1))
    stop(sprintf("ANCLA ROTA · la J de las células baja de 1 (%.4f): el módulo 7 dice que no", J$cells$j_min))
  if (!(J$bogota$j_max < 1))
    stop(sprintf("ANCLA ROTA · la J de las sedes sube a %.4f: el módulo 7 dice que no pasa de 1", J$bogota$j_max))
  if (!(J$redwood$j_bajo_1 > J$redwood$j_nodos / 2))
    stop("ANCLA ROTA · la J de las secuoyas no queda por debajo de 1 en la mayoría de su rango")
  # Los pinos aleatorios: la J recorre a los dos lados de 1. Es la lección.
  if (!(J$japanesepines$j_min < 1 && J$japanesepines$j_max > 1))
    stop("ANCLA ROTA · la J de los pinos japoneses ya no cruza 1: el módulo 7 dice que sí")
  N_ANCLAS <<- N_ANCLAS + 4L
  # Las tres medianas ordenan los regímenes, y en el aleatorio casi coinciden.
  m <- function(nm) c(G = J[[nm]]$g_mediana, CSR = J[[nm]]$csr_mediana, F = J[[nm]]$f_mediana)
  if (!all(diff(m("cells")) < 0))
    stop("ANCLA ROTA · en las células las medianas no van G > CSR > F")
  if (!all(diff(m("redwood")) > 0))
    stop("ANCLA ROTA · en las secuoyas las medianas no van G < CSR < F")
  if (!(max(m("japanesepines")) / min(m("japanesepines")) < 1.15))
    stop("ANCLA ROTA · en los pinos aleatorios las tres medianas se separan más de un 15 %")
  # Y Bogotá se lee como agregado con las mismas tres cifras.
  if (!all(diff(m("bogota")) > 0))
    stop("ANCLA ROTA · en las sedes las medianas no van G < CSR < F")
  N_ANCLAS <<- N_ANCLAS + 4L
  # Tres frases del módulo que dependen de un nodo concreto:
  #   · «todas las plántulas que cuentan tienen ya su vecina»: J = 0 exacto
  if (J$redwood$j_min != 0)
    stop("ANCLA ROTA · la J de las secuoyas ya no llega a 0: el módulo dice que sí")
  #   · «el mínimo de los pinos está justo en el último nodo dibujado»
  if (J$japanesepines$r_j_min != J$japanesepines$j_r_lim)
    stop("ANCLA ROTA · el mínimo de J de los pinos ya no cae en el último nodo")
  #   · la G regular «arranca tarde y acaba por encima de la de CSR»
  dg <- J$cells$g_obs - J$cells$g_teo
  if (!(any(dg < 0) && tail(dg[dg != 0], 1) > 0))
    stop("ANCLA ROTA · la G de las células no arranca debajo de CSR y acaba encima")
  N_ANCLAS <<- N_ANCLAS + 3L
})

# LOS DUPLICADOS, MEDIDOS. Que el patrón real no sea simple no es un
# defecto del dato: son sedes distintas (cada una con su código DANE)
# registradas en la misma coordenada. Pero rompen
# el supuesto de todos los estimadores del capítulo, así que se publica
# cuántas son y qué le hace a G.
xy_urb <- cbind(p_urb$x, p_urb$y)
dup_urb <- sum(duplicated(xy_urb))
D$m7$duplicados <- list(
  n = npoints(p_urb), distintos = npoints(p_urb) - dup_urb, repetidos = dup_urb,
  # `duplicated` cuenta las repeticiones; los PUNTOS implicados son más,
  # porque el primero de cada coincidencia no está duplicado todavía.
  implicados = sum(nndist(p_urb) == 0),
  maximo_por_sitio = max(table(paste(xy_urb[, 1], xy_urb[, 2]))),
  # SITIOS con dos o más sedes: no es `repetidos`, que cuenta las
  # repeticiones (con un sitio de tres sedes, una más que sitios).
  sitios = sum(table(paste(xy_urb[, 1], xy_urb[, 2])) > 1L),
  # Las dos lecturas de G en r = 0, y la diferencia entre ellas es el
  # módulo: la empírica ve el atomo, la corregida lo pone a cero.
  g_empirica_en_cero = D$m7$bogota$g_emp_en_cero,
  g_km_en_cero = r6(D$m7$bogota$g_obs[1]))
# La identidad que hace exacta la afirmación: la G empírica en r = 0 ES
# la fracción de puntos con un vecino a distancia cero.
ancla(D$m7$duplicados$g_empirica_en_cero,
      D$m7$bogota$coincidentes / npoints(p_urb),
      "G empírica en r=0 = fracción de puntos coincidentes", tol = 1e-6)
# Y LA J LO HEREDA: su G es un recuento sin convenio, así que en r = 0 vale
# esa misma fracción, F vale 0 y J sale 1 menos ella. El módulo lo dice.
ancla(D$m7$bogota$j_en_cero, 1 - D$m7$bogota$coincidentes / npoints(p_urb),
      "J en r=0 = 1 - fracción de sedes coincidentes", tol = 1e-6)
if (D$m7$bogota$coincidentes == 0)
  stop("el patrón colombiano ya no tiene duplicados: el módulo 7 afirma que sí")
# EL ERROR QUE NOMBRA LA RETRO DEL CUESTIONARIO (2026-09-23): multiplicar
# esa fracción por TODAS las sedes georreferenciadas y no por las de la
# ventana. La retro lo escribía a mano, «83», igual que la fracción del
# enunciado; ahora sale de aquí, con la fracción publicada, que es la que
# el estudiante tiene delante. Si diera lo mismo que la respuesta buena,
# la retro no tendría error que nombrar.
D$m7$duplicados$con_todas_las_sedes <-
  round(D$m7$duplicados$g_empirica_en_cero * D$m1$sedes_total)
if (D$m7$duplicados$con_todas_las_sedes == D$m7$bogota$coincidentes)
  stop("la fracción de coincidentes por todas las sedes da las mismas coincidentes: ",
       "la retro del cuestionario del módulo 7 ya no nombra ningún error")
message(sprintf("  bogota: %d sedes coincidentes (%.2f %%) · G empírica(0)=%.6f, G km(0)=%.6f · máximo %d en un sitio",
                D$m7$bogota$coincidentes, D$m7$bogota$coincidentes_pct,
                D$m7$duplicados$g_empirica_en_cero, D$m7$duplicados$g_km_en_cero,
                D$m7$duplicados$maximo_por_sitio))

# =====================================================================
# MÓDULO 8 · La función K de Ripley, y su transformación L
# =====================================================================
message("8. K de Ripley y L")

# K(r) es el número esperado de vecinos a distancia <= r de un punto
# cualquiera, dividido por lambda. Bajo CSR vale pi r^2, que es una
# parábola: comparar una curva contra una parábola a ojo es incómodo, y
# de ahí L(r) = sqrt(K/pi), que bajo CSR es la recta L = r.
#
# LA CORRECCIÓN ES `translate` EN TODO EL CAPÍTULO SALVO EL MÓDULO 10,
# por la decisión 1 de Javier. No es un detalle de implementación: va
# escrito en el material al lado de cada curva.
#
# Los dos nombres —el del argumento y el de la columna— vienen de
# puntual.R, que explica por qué no coinciden.
CORR     <- PPP_CORR       # "translate", lo que se le pide a spatstat
CORR_COL <- PPP_CORR_COL   # "trans", como se llama la columna que devuelve
kl <- function(p, nombre) {
  k <- Kest(p, correction = CORR)
  rg <- rejilla_r(k)
  kobs <- curva(k, CORR_COL, rg); kteo <- curva(k, "theo", rg)
  list(nombre = nombre, n = npoints(p), correccion = CORR,
       r = r6(rg), k_obs = kobs, k_teo = kteo,
       # L se calcula aquí y no en el navegador: sqrt() de una cifra
       # publicada es aritmética en el ensamblador, que D10 prohíbe.
       l_obs = r6(sqrt(kobs / pi)), l_teo = r6(sqrt(kteo / pi)),
       l_menos_r = r6(sqrt(kobs / pi) - rg),
       # El máximo de |L(r) - r| resume la desviación en una cifra, y es
       # la que el test de desviación del módulo 11 formaliza.
       max_desvio = r6(max(abs(sqrt(kobs / pi) - rg))),
       # Y EL MISMO VALOR CON SU SIGNO, que es lo que de verdad dice el
       # régimen. Nace de la revisión del 2026-09-08: el módulo 8 publicaba
       # los tres valores ABSOLUTOS bajo la frase «con el signo de cada uno
       # marcando su régimen». El lector veía +0,085 en las células
       # (regulares) y +0,056 en las secuoyas (agregadas) y, con la regla
       # del párrafo anterior —por encima hay agregación—, concluía que las
       # células están MÁS agregadas que las secuoyas. La lectura
       # exactamente invertida, provocada por la frase que prometía el
       # signo sobre unas cifras que no lo llevaban.
       desvio_con_signo = r6((sqrt(kobs / pi) - rg)[which.max(abs(sqrt(kobs / pi) - rg))]),
       r_max_desvio = r6(rg[which.max(abs(sqrt(kobs / pi) - rg))]),
       # LAS DOS DISTANCIAS DE LAS VENTAJAS Y DESVENTAJAS (2026-09-23).
       # `lado_corto` es el del rectángulo que encierra la ventana: la r
       # máxima que spatstat elige por defecto es su cuarta parte —la regla
       # de `rmax.rule("K")`, que en estos cuatro patrones manda sobre la
       # otra cota, la de los mil vecinos—, y el ancla de abajo lo comprueba
       # contra la última r publicada. `vecino_max` es la mayor distancia al
       # vecino más próximo: pasada ella, G vale 1 y no tiene nada más que
       # contar, que es la primera ventaja de K.
       lado_corto = r6(shortside(Frame(Window(p)))),
       vecino_max = r6(max(nndist(p))))
}
D$m8 <- list(
  cells = kl(cells, "Células biológicas"),
  japanesepines = kl(japanesepines, "Pinos japoneses"),
  redwood = kl(redwood, "Plántulas de secuoya"),
  bogota = kl(p_urb, "Sedes educativas, ventana urbana"))

# El ancla del módulo: bajo CSR, K teórica ES pi r^2. Si spatstat cambiara
# de convenio en la columna `theo`, esto para el precálculo.
rg_j <- D$m8$japanesepines$r
ancla(max(abs(D$m8$japanesepines$k_teo - pi * rg_j^2)), 0,
      "K teórica = pi r^2", tol = 1e-6)
# Y el orden de los regímenes en L: regular por debajo de la recta,
# agregado por encima. Es la lectura que el módulo enseña.
if (!(D$m8$cells$l_menos_r[50] < 0 && D$m8$redwood$l_menos_r[50] > 0))
  stop("L - r ya no ordena los regímenes como el módulo 8 afirma")
# Y EL SIGNO DEL DESVÍO PUBLICADO, que es lo que la prosa lee. Sin esto,
# publicar el valor absoluto bajo una frase que promete el signo vuelve a
# ser posible y nada lo dice.
for (nm in c("cells", "japanesepines", "redwood")) {
  esperado <- if (nm == "redwood") 1 else -1
  if (sign(D$m8[[nm]]$desvio_con_signo) != esperado)
    stop(sprintf("ANCLA ROTA · el desvio de L-r en %s tiene signo %+d y el módulo 8 lee %+d",
                 nm, sign(D$m8[[nm]]$desvio_con_signo), esperado))
  ancla(abs(D$m8[[nm]]$desvio_con_signo), D$m8[[nm]]$max_desvio,
        sprintf("el desvio con signo de %s coincide en magnitud con el absoluto", nm),
        tol = 1e-9)
}
for (nm in names(D$m8)) {
  ancla(max(D$m8[[nm]]$r), D$m8[[nm]]$lado_corto / 4,
        sprintf("la r máxima de %s es un cuarto del lado corto del marco", nm),
        tol = 1e-5 * D$m8[[nm]]$lado_corto)      # las dos van a seis cifras
  if (D$m8[[nm]]$vecino_max >= max(D$m8[[nm]]$r))
    stop(sprintf("en %s la mayor distancia al vecino ya no queda por debajo de la r máxima: ",
                 nm), "la primera ventaja del módulo 8 dice que K sigue midiendo donde G ya no")
}
# Las CÉLULAS, LOS PINOS Y LAS SECUOYAS COMPARTEN LA CURVA TEÓRICA, y el
# módulo lo usa como prueba de que πr² no depende de λ: tres patrones con
# 42, 65 y 62 puntos y una sola referencia.
for (nm in c("japanesepines", "redwood"))
  ancla(max(abs(D$m8[[nm]]$k_teo - D$m8$cells$k_teo)), 0,
        sprintf("la K teórica de %s es la de las células", nm), tol = 1e-12)

# ---------------------------------------------------------------------
# LAS PIEZAS DEL ESTIMADOR, A MANO Y A r = 1 km (2026-09-23)
# ---------------------------------------------------------------------
# Javier señaló que no se entendía cuáles eran los componentes de K. La
# fórmula se publicaba con λ̂² delante y sin decir que spatstat usa
# n(n − 1)/|W|² —la documentación de `Kest` lo escribe así, y los dos
# bloques de Python del capítulo también—. Aquí se rehace sobre las sedes
# la suma de la fórmula pieza a pieza, a una distancia redonda, para que
# cada componente tenga una cifra: cuántas parejas ORDENADAS entran —cada
# pareja cuenta dos veces, una desde cada punto—, cuánto pesan con la
# corrección de traslación y qué sale al multiplicar por |W|/(n(n − 1)).
#
# OJO CON LOS PESOS: con una ventana poligonal, `edge.Trans` NO mide el
# solape exacto del polígono con su copia desplazada; convierte la ventana
# en máscara y lee la covarianza de la ventana (`setcov`) en una imagen. Es
# lo que hace `Kest` por dentro —el ancla de abajo lo exige hasta el último
# decimal—, y contra el solape exacto de shapely se aparta, pareja a
# pareja, hasta un 2 % a 1 km y un 6 % a doce kilómetros, aunque la media
# apenas se mueve. El auditor compara con esa tolerancia.
R_PIEZAS <- 1000
n_u <- npoints(p_urb); A_u <- area(Window(p_urb))
cp_u <- closepairs(p_urb, 2 * max(D$m8$bogota$r), what = "ijd")
pesos_de <- function(k) edge.Trans(p_urb[cp_u$i[k]], p_urb[cp_u$j[k]], paired = TRUE)
k1 <- which(cp_u$d <= R_PIEZAS)
w1 <- pesos_de(k1)
K1 <- A_u / (n_u * (n_u - 1)) * sum(w1)
K1_kest <- tail(Kest(p_urb, correction = CORR,
                     r = seq(0, R_PIEZAS, length.out = 513))[[CORR_COL]], 1)
ancla(K1, K1_kest, "la suma de la fórmula a mano es la K de Kest a 1 km", tol = 1e-6 * K1)
D$m8$piezas <- list(
  r = R_PIEZAS, n = n_u, area_km2 = r6(A_u / 1e6),
  parejas = n_u * (n_u - 1),
  # La intensidad de los OTROS n − 1 puntos, que es la que divide: por eso
  # el estimador lleva n(n − 1) y no n².
  lambda_otros_km2 = r6((n_u - 1) / A_u * 1e6),
  parejas_r = length(w1), suma_pesos = r6(sum(w1)),
  peso_medio = r6(mean(w1)), peso_max = r6(max(w1)),
  vecinas_crudas = r6(length(w1) / n_u), vecinas = r6(sum(w1) / n_u),
  vecinas_csr = r6((n_u - 1) / A_u * pi * R_PIEZAS^2),
  k_km2 = r6(K1 / 1e6), pir2_km2 = r6(pi * R_PIEZAS^2 / 1e6),
  cociente = r6(K1 / (pi * R_PIEZAS^2)))
if (!(D$m8$piezas$vecinas > D$m8$piezas$vecinas_crudas &&
      D$m8$piezas$vecinas > D$m8$piezas$vecinas_csr))
  stop("a 1 km las sedes ya no tienen más vecinas corregidas que crudas y que bajo CSR: ",
       "el módulo 8 lo lee así")

# Y EL PESO SEGÚN LA DISTANCIA, que es la razón de no mirar lejos: en la
# última décima antes de la r máxima, y en la misma décima al doble. Más
# allá de la r que spatstat elige, la corrección pasaría a contar cada
# pareja por varias.
banda_pesos <- function(desde, hasta) {
  k <- which(cp_u$d > desde & cp_u$d <= hasta); w <- pesos_de(k)
  list(desde = r6(desde), hasta = r6(hasta), parejas = length(w),
       peso_medio = r6(mean(w)), peso_max = r6(max(w)))
}
r_mx <- max(D$m8$bogota$r)
D$m8$pesos_borde <- list(
  hasta_rmax = banda_pesos(0.9 * r_mx, r_mx),
  al_doble = banda_pesos(1.8 * r_mx, 2 * r_mx))
if (!(D$m8$piezas$peso_medio < D$m8$pesos_borde$hasta_rmax$peso_medio &&
      D$m8$pesos_borde$hasta_rmax$peso_medio < D$m8$pesos_borde$al_doble$peso_medio))
  stop("el peso medio de traslación ya no crece con la distancia: el módulo 8 afirma que sí")
message(sprintf("  a 1 km: %d parejas, pesan %.4f en promedio · K = %.4f km² frente a %.4f · %.3f vecinas (CSR %.3f)",
                D$m8$piezas$parejas_r, D$m8$piezas$peso_medio, D$m8$piezas$k_km2,
                D$m8$piezas$pir2_km2, D$m8$piezas$vecinas, D$m8$piezas$vecinas_csr))
message(sprintf("  peso medio: %.3f cerca de la r máxima, %.3f al doble",
                D$m8$pesos_borde$hasta_rmax$peso_medio, D$m8$pesos_borde$al_doble$peso_medio))

message(sprintf("  max|L-r|: cells=%.4f  japanesepines=%.4f  redwood=%.4f  bogota=%.1f m",
                D$m8$cells$max_desvio, D$m8$japanesepines$max_desvio,
                D$m8$redwood$max_desvio, D$m8$bogota$max_desvio))

# =====================================================================
# MÓDULO 9 · La correlación de pares g(r)
# =====================================================================
message("9. la correlacion de pares")

# K es ACUMULATIVA y arrastra: si hay agregación a 20 m, K sigue por
# encima de la teórica a 500 m aunque a 500 m no pase nada, porque los
# vecinos de 20 m siguen contados dentro. g(r) es su derivada
# normalizada y mira solo la distancia r, así que dice DÓNDE está la
# estructura. El módulo pone las dos sobre el mismo patrón para que se
# vea el arrastre.
gr <- function(p, nombre) {
  g <- pcf(p, correction = CORR)
  rg <- rejilla_r(g)
  gobs <- curva(g, CORR_COL, rg)
  # g se dispara cerca de r = 0 (el suavizado no tiene datos ahí) y ese
  # tramo no se publica: se recorta al primer nodo con estimación finita
  # y estable, declarado en el propio dato para que el capítulo lo diga.
  list(nombre = nombre, n = npoints(p), correccion = CORR,
       r = r6(rg), g_obs = gobs, g_teo = rep(1, length(rg)),
       g_max = r6(max(gobs[-1])), r_g_max = r6(rg[which.max(replace(gobs, 1, -Inf))]),
       # La distancia a la que g cruza el 1 por última vez: el alcance de
       # la estructura, que K no sabe decir.
       #
       # OJO A LO QUE MIDE, porque la revisión del 2026-09-08 lo usó mal y
       # hubo que separarlo en dos. `r_ultimo_cruce` es el último r en que g
       # se APARTA de 1, en cualquier dirección; sobre `redwood` eso cae en
       # el último nodo del barrido, pero porque a r grande g baja POR
       # DEBAJO de 1, no porque el exceso siga ahí. Para «hasta dónde llega
       # la agregación» hace falta la otra cifra.
       r_ultimo_cruce = r6(rg[max(which(abs(gobs - 1) > 0.05))]),
       # El primer r DESPUÉS del máximo en que g regresa a 1: el alcance
       # del exceso de parejas, que es lo que el módulo 9 llama el tamaño
       # de los grumos. NA cuando g no vuelve dentro del rango medido —el
       # caso de Bogotá, y decirlo es más informativo que una cifra.
       r_vuelve_a_1 = local({
         i0 <- which.max(gobs)
         j <- which(gobs[i0:length(gobs)] <= 1)
         if (!length(j)) NA_real_ else r6(rg[i0 + j[1] - 1L])
       }))
}
D$m9 <- list(
  cells = gr(cells, "Células biológicas"),
  japanesepines = gr(japanesepines, "Pinos japoneses"),
  redwood = gr(redwood, "Plántulas de secuoya"),
  bogota = gr(p_urb, "Sedes educativas, ventana urbana"))
message(sprintf("  g maxima: redwood=%.2f en r=%.3f  ·  bogota=%.2f en r=%.0f m",
                D$m9$redwood$g_max, D$m9$redwood$r_g_max,
                D$m9$bogota$g_max, D$m9$bogota$r_g_max))

# =====================================================================
# La caché de lo caro, y el cronómetro
# =====================================================================

# Se cachea lo que tarda minutos, con los parámetros EN EL NOMBRE del
# archivo: una caché que no declara con qué se hizo es una caché que
# devuelve el resultado de otra pregunta. La lección es de T2.4, donde el
# grafo de contiguidad lleva el número de rasgos en el nombre.
cacheado <- function(nombre, expr) {
  f <- file.path(CACHE, paste0("cap4_", nombre, ".rds"))
  if (file.exists(f)) { message(sprintf("    %s: de la cache", nombre)); return(readRDS(f)) }
  v <- force(expr)
  saveRDS(v, f)
  v
}
# El cronómetro devuelve el valor Y el tiempo, porque el módulo 10
# publica los dos y separarlos invitaría a medir una cosa y publicar otra.
con_reloj <- function(expr) {
  t0 <- proc.time()[["elapsed"]]
  v <- force(expr)
  list(valor = v, segundos = as.numeric(proc.time()[["elapsed"]] - t0))
}

# =====================================================================
# MÓDULO 10 · Efectos de borde: las tres correcciones, y qué cuestan
# =====================================================================
message("10. efectos de borde (lo caro: la isotrópica va una vez)")

# UN PUNTO PEGADO AL BORDE TIENE VECINOS FUERA DE LA VENTANA, y nadie los
# ha observado. Sin corregir, K cuenta menos vecinos de los que hay y el
# patrón parece MÁS regular de lo que es. Las tres correcciones reparan
# eso de tres maneras, y este módulo hace algo que ningún libro hace:
# medir también lo que cuestan, sobre una ventana de verdad.
#
# Aquí, y solo aquí, se calcula la isotrópica: UNA vez, no 999. Es la
# decisión 1 de Javier, y la cifra que la justifica se publica en este
# mismo módulo.
CORRECCIONES <- c("none", "border", "translate", "isotropic")
COL_DE <- c(none = "un", border = "border", translate = "trans", isotropic = "iso")

bordes <- cacheado("bordes_urbana", {
  lapply(CORRECCIONES, function(cr) {
    message(sprintf("    Kest %s ...", cr))
    r <- con_reloj(Kest(p_urb, correction = cr))
    list(correccion = cr, segundos = r$segundos, fv = r$valor)
  })
})
names(bordes) <- CORRECCIONES

rg_b <- rejilla_r(bordes$translate$fv)
curvas_b <- lapply(CORRECCIONES, function(cr)
  curva(bordes[[cr]]$fv, COL_DE[[cr]], rg_b))
names(curvas_b) <- CORRECCIONES
# LA DE BORDE SE ACABA ANTES: a r mayor que la distancia al borde de la
# sede más interior no queda ningún centro, y `approx(rule = 2)` repetía
# el último valor. Ahí la curva va vacía.
b_max <- max(bdist.points(p_urb))
curvas_b$border[rg_b >= b_max] <- NA_real_
k_teo_b <- curva(bordes$translate$fv, "theo", rg_b)
dif_b <- local({
  tr <- ppp_curva(bordes$translate$fv, COL_DE[["translate"]], rg_b)
  un <- ppp_curva(bordes$none$fv, COL_DE[["none"]], rg_b)
  (tr - un) / pmax(tr, 1e-9)
})

D$m10 <- list(
  ventana = list(piezas = D$m1$urbana$piezas, agujeros = D$m1$urbana$agujeros,
                 componentes_frontera = D$m1$urbana$componentes_frontera,
                 vertices = ppp_vertices(p_urb$window),
                 perimetro_km = r10(perimeter(p_urb$window) / 1000)),
  r = r6(rg_b), k_teo = k_teo_b,
  correcciones = lapply(CORRECCIONES, function(cr) list(
    correccion = cr, segundos = r6(bordes[[cr]]$segundos),
    k = curvas_b[[cr]],
    l_menos_r = r6(sqrt(curvas_b[[cr]] / pi) - rg_b))),
  # EL ÁTOMO DE LOS DUPLICADOS APARECE TAMBIÉN AQUÍ, y lo destapó el
  # auditor. En r = 0 la K SIN corregir no vale cero: vale lo que aportan
  # las parejas a distancia exactamente cero, que son las 79 sedes
  # coincidentes del módulo 7. Es el mismo átomo que allí se ve en G,
  # ahora en K, y por eso la afirmación «sin corregir siempre queda por
  # debajo» vale PARA r > 0 y no en el origen. Se publica en vez de
  # recortar la curva: los duplicados no son una anécdota del dato, se
  # cuelan en todos los estimadores, y eso enlaza los módulos 7 y 10.
  k_cero_sin_corregir = curvas_b$none[1],
  k_cero_traslacion = curvas_b$translate[1],
  # QUÉ PASA SI SE IGNORA, en una cifra: cuánto se pierde de K en el
  # tramo largo por no corregir. Es una subestimación, siempre, y por eso
  # el patrón parece más regular de lo que es.
  # Desde las curvas SIN redondear: dividiendo las ya redondeadas salía
  # 29.60530 donde el ejercicio 5 publica 29.60510, la misma cantidad.
  sesgo_max_pct = r10(100 * max(dif_b)),
  r_sesgo_max = r6(rg_b[which.max(dif_b)]),
  # Y LO QUE CUESTA CADA UNA, que es la mitad del módulo. Estas cifras
  # son de ESTA máquina: el auditor no puede reproducirlas y las declara
  # saltadas. Lo que sí es reproducible —y es lo que el capítulo afirma—
  # es el ORDEN de magnitud entre ellas.
  coste = list(
    medido_en = sprintf("R %s.%s, %s",
                        R.version$major, R.version$minor, R.version$platform),
    nucleos = as.integer(parallel::detectCores()),
    veces_isotropica_sobre_traslacion =
      r6(bordes$isotropic$segundos / bordes$translate$segundos),
    horas_envolvente_isotropica = r6(bordes$isotropic$segundos * NSIM_ENV / 3600),
    minutos_envolvente_traslacion = r6(bordes$translate$segundos * NSIM_ENV / 60)))

# Las dos afirmaciones del módulo, comprobadas y no supuestas.
if (D$m10$sesgo_max_pct <= 0)
  stop("sin corregir, K ya no queda por debajo: el módulo 10 afirma que sí")
if (any(curvas_b$none[-1] > curvas_b$translate[-1] + 1e-9))
  stop("sin corregir, K supera a la corregida en algún r > 0: el módulo 10 afirma que no")
if (bordes$isotropic$segundos <= bordes$translate$segundos)
  stop("la isotrópica ya no es la cara: la decisión 1 se apoyaba en que lo fuera")
message(sprintf("  coste: iso=%.1fs  trans=%.2fs  border=%.2fs  none=%.2fs  (x%.0f)",
                bordes$isotropic$segundos, bordes$translate$segundos,
                bordes$border$segundos, bordes$none$segundos,
                D$m10$coste$veces_isotropica_sobre_traslacion))
message(sprintf("  sin corregir, K se queda hasta un %.1f %% por debajo (en r=%.0f m)",
                D$m10$sesgo_max_pct, D$m10$r_sesgo_max))

# =====================================================================
# MÓDULO 11 · Envolventes: qué NO es un p-valor de envolvente
# =====================================================================
message("11. envolventes (nsim=999, traslación)")

# La envolvente puntual se lee mal casi siempre. Es un intervalo al 95 %
# PARA CADA r POR SEPARADO; mirar la curva entera y decir «sale, luego
# p < 0,05» es hacer 101 contrastes y quedarse con el peor. Este módulo
# lo MIDE: con las 999 simulaciones ya guardadas se cuenta cuántas de
# ellas —todas de CSR puro, todas «nulas» por construcción— se salen de
# la banda en algún r. Ese número es el error simultáneo real, y no se
# parece al 5 % que la banda promete punto a punto.
envolvente <- function(p, nombre, fun, nsim, semilla) {
  cacheado(sprintf("env_%s_%s_%d_%s", nombre, deparse(substitute(fun)), nsim, CORR), {
    message(sprintf("    envolvente %s · %s · nsim=%d ...", nombre, "K", nsim))
    set.seed(semilla)
    envelope(p, Kest, nsim = nsim, correction = CORR,
             savefuns = TRUE, verbose = FALSE)
  })
}
env_bog <- envolvente(p_urb, "bogota", Kest, NSIM_ENV, SEM_ENV)
env_red <- envolvente(redwood, "redwood", Kest, NSIM_ENV, SEM_ENV + 1L)
env_jap <- envolvente(japanesepines, "japanesepines", Kest, NSIM_ENV, SEM_ENV + 2L)

# LA BANDA PUNTUAL AL 95 %, la que se DIBUJA y la que se MIDE, que son
# una sola desde la auditoría R2 del 2026-10-26 (V01). Hasta entonces el
# simulador dibujaba la banda por defecto de `envelope()` —el mínimo y el
# máximo de las 999, un contraste puntual al 2/1000 = 0,2 %— y la
# llamaba «intervalo al 95 %», mientras el 52 % de salidas se medía
# contra ESTA, la de cuantiles, que no se dibujaba en ningún sitio. De la
# dibujada no se salía ninguna simulación, por construcción. Y la frase
# de los pinos («la observada no se sale en ningún r») era falsa con las
# dos: contra la del 95 % se sale en un tramo corto.
#
# No vale cambiarla por la de rango 25 (`nrank = 25`, también al 5 % con
# 999): no es la misma banda, y contra ella se salen 507 simulaciones de
# Bogotá, no 522. Se dibuja exactamente la que se mide.
banda95 <- function(env, nivel = 0.95) {
  simf <- attr(env, "simfuns")
  M <- as.matrix(as.data.frame(simf)[, -1])       # filas = r, columnas = sims
  ok <- apply(M, 1, function(z) all(is.finite(z)))
  M <- M[ok, , drop = FALSE]
  a <- (1 - nivel) / 2
  list(r = env$r[ok], obs = as.numeric(env$obs)[ok], M = M, nivel = nivel,
       lo = apply(M, 1, quantile, probs = a),
       hi = apply(M, 1, quantile, probs = 1 - a))
}
# LA TASA DE SALIDA, calculada sobre las simulaciones ya guardadas: no
# cuesta ni una simulación más, y es la cifra que da sentido al módulo.
tasa_salida <- function(env, nivel = 0.95) {
  b <- banda95(env, nivel)
  fuera <- apply(b$M, 2, function(col) any(col < b$lo | col > b$hi))
  list(nsim = ncol(b$M), nodos_r = nrow(b$M),
       fuera = sum(fuera), pct = r6(100 * mean(fuera)), nivel = nivel)
}
ts_bog <- tasa_salida(env_bog); ts_red <- tasa_salida(env_red)

rg_e <- rejilla_r(env_bog)
serie_env <- function(env, nombre) {
  rg <- rejilla_r(env)
  # LA TASA DE SALIDA VIAJA CON SU PATRÓN, y eso nace de la revisión del
  # 2026-09-08: el simulador leía `tasa_salida_bogota` cableada dentro de
  # `pinta()`, así que con «Pinos japoneses» seleccionado la tabla decía
  # «patrón: Pinos japoneses» en la primera fila y el 52,3 % de Bogotá en
  # la última. El dato ya se calculaba para dos de los tres; ahora para
  # los tres, y dentro del patrón al que pertenece.
  b <- banda95(env)
  en_rg <- function(y) r6(approx(b$r, y, xout = rg, rule = 2)$y)
  obs <- curva(env, "obs", rg); lo95 <- en_rg(b$lo); hi95 <- en_rg(b$hi)
  fuera <- obs > hi95 | obs < lo95
  # Dónde se sale, medido en la rejilla fina en que se calculó y no en la
  # de publicación: en los pinos el tramo es tan corto que en la de 101
  # nodos ocupa uno solo.
  r_f <- b$r[which(b$obs > b$hi | b$obs < b$lo)]
  list(nombre = nombre, nsim = NSIM_ENV, correccion = CORR,
       tasa_salida = tasa_salida(env),
       r = r6(rg), obs = obs, teo = curva(env, "theo", rg),
       # La banda que se DIBUJA: la del 95 %, la misma que mide la tasa.
       lo95 = lo95, hi95 = hi95,
       # El mínimo y el máximo de las 999, que NO se dibujan: los lee el
       # abanico del módulo 8 («la más baja y la más alta de las 999»).
       lo = curva(env, "lo", rg), hi = curva(env, "hi", rg),
       # Si la observada se sale de la banda dibujada, y dónde. La primera
       # r en que se sale es la escala de la estructura, y es lo que se
       # interpreta.
       sale = as.integer(any(fuera)), sale_nodos = sum(fuera),
       sale_r_desde = if (length(r_f)) r6(min(r_f)) else NA,
       sale_r_hasta = if (length(r_f)) r6(max(r_f)) else NA)
}
D$m11 <- list(
  # El nivel puntual de la banda dibujada, el mismo con que se mide la
  # tasa de salida: sale de la función y no de escribirlo aquí.
  nsim = NSIM_ENV, correccion = CORR, nivel_puntual = ts_bog$nivel,
  bogota = serie_env(env_bog, "Sedes educativas, ventana urbana"),
  redwood = serie_env(env_red, "Plántulas de secuoya"),
  japanesepines = serie_env(env_jap, "Pinos japoneses"),
  # EL NÚMERO DEL MÓDULO. Bajo CSR, la banda puntual al 95 % la cruza en
  # algún r una fracción muchísimo mayor que el 5 %.
  tasa_salida_bogota = ts_bog, tasa_salida_redwood = ts_red,
  # El p-valor puntual mínimo alcanzable con nsim simulaciones: 1/(nsim+1).
  # No es una convención: con 999 simulaciones no existe un p menor que
  # 0,001, por bien que se separe la curva.
  p_minimo = r6(1 / (NSIM_ENV + 1)))

# Y los tests que SÍ contrastan la curva entera, reutilizando las mismas
# simulaciones: no hacen falta 999 más.
D$m11$test_global <- list(
  dclf_bogota_p = pval(dclf.test(env_bog)$p.value),
  mad_bogota_p  = pval(mad.test(env_bog)$p.value),
  dclf_japanesepines_p = pval(dclf.test(env_jap)$p.value),
  mad_japanesepines_p  = pval(mad.test(env_jap)$p.value))

# LA FRASE DE LOS PINOS, comprobada: el test global no rechaza y aun así
# la observada se sale de la banda del 95 % en un tramo corto. Es el caso
# que la pregunta 7 del cuestionario describe, y el módulo lo cuenta así.
local({
  jp <- D$m11$japanesepines
  if (!(D$m11$test_global$dclf_japanesepines_p > 0.05 && jp$sale == 1L && jp$sale_nodos <= 3L))
    stop("los pinos ya no son «el test global no rechaza y la observada se sale de la banda ",
         "del 95 % en un tramo corto»: el módulo 11 lo afirma")
  for (nm in c("bogota", "redwood", "japanesepines")) {
    e <- D$m11[[nm]]
    tol <- 1e-5 * pmax(abs(e$hi), 1e-12)
    if (any(e$lo95 < e$lo - tol | e$hi95 > e$hi + tol))
      stop(sprintf("en %s la banda del 95 %% se sale del mínimo-máximo", nm))
  }
})

# EL ABANICO DE LAS SIMULACIONES, A DOS DISTANCIAS (2026-09-23). Es una
# desventaja de K que el módulo 8 enseña con estas mismas 999
# simulaciones: bajo CSR, lo que K̂ se mueve de una realización a otra
# crece con r, así que una misma separación entre curvas no pesa igual a
# 10 m que a 5 km. La raíz de Besag lo contiene, pero no igual en todos
# los patrones. Se mide sobre lo PUBLICADO —la más baja y la más alta de
# las 999 en la rejilla de 101 nodos— a una décima de la r máxima y en la
# r máxima, y L es la raíz de cada extremo entre π, que es monótona: el
# abanico de L es el de K transformado, no otro.
abanico <- function(e, i_a = 11L, i_b = length(e$r)) {
  ak <- function(i) e$hi[i] - e$lo[i]
  al <- function(i) sqrt(e$hi[i] / pi) - sqrt(e$lo[i] / pi)
  list(r_a = e$r[i_a], r_b = e$r[i_b],
       ancho_k_a = r6(ak(i_a)), ancho_k_b = r6(ak(i_b)), veces_k = r6(ak(i_b) / ak(i_a)),
       ancho_l_a = r6(al(i_a)), ancho_l_b = r6(al(i_b)), veces_l = r6(al(i_b) / al(i_a)))
}
D$m8$abanico <- lapply(D$m11[c("bogota", "redwood", "japanesepines")], abanico)
for (nm in names(D$m8$abanico)) {
  a8 <- D$m8$abanico[[nm]]
  ancla(a8$r_a, a8$r_b / 10, sprintf("el abanico de %s se mide a una décima de la r máxima", nm),
        tol = 1e-5 * a8$r_b)
  if (!(a8$veces_k > 5 * a8$veces_l))
    stop(sprintf("en %s el abanico de K ya no crece mucho más que el de L: ", nm),
         "el módulo 8 lo afirma")
}
# LO QUE LA PROSA DICE DE CADA UNO: en los dos patrones pequeños L apenas
# se ensancha; en Bogotá sí, aunque mucho menos que K. Si cambiara, la
# frase dejaría de ser cierta y esto para.
if (!(D$m8$abanico$redwood$veces_l < 2 && D$m8$abanico$japanesepines$veces_l < 2 &&
      D$m8$abanico$bogota$veces_l > 2))
  stop("el abanico de L ya no se queda casi quieto en los de libro y crece en Bogotá: ",
       "el módulo 8 lo afirma")

if (ts_bog$pct < 5)
  stop("la tasa de salida bajo CSR salió por debajo del 5 %: el módulo 11 afirma lo contrario")
message(sprintf("  bajo CSR, %d de %d simulaciones (%.1f %%) se salen de la banda puntual al 95 %%",
                ts_bog$fuera, ts_bog$nsim, ts_bog$pct))
message(sprintf("  p mínimo con nsim=%d: %.4f · dclf(bogota) p=%.4g",
                NSIM_ENV, D$m11$p_minimo, D$m11$test_global$dclf_bogota_p))

# LA ESCALA DE nsim, Y LA TRAMPA QUE ESCONDE. La primera versión de este
# bloque decía «la banda se estrecha y se estabiliza al subir nsim». Es
# FALSO, y la propia ejecución lo enseñó: el ancho medio subió de 0,0227
# con 19 simulaciones a 0,0422 con 999.
#
# El motivo no es el ruido: es que `envelope()` construye la banda por
# defecto con el MÍNIMO Y EL MÁXIMO de las simulaciones (nrank = 1), y
# esa banda tiene nivel puntual 2·nrank/(nsim+1). Con 19 simulaciones es
# un contraste al 10 %; con 999, al 0,2 %. Subir nsim sin tocar nrank no
# afina la misma banda: cambia de contraste, y por eso se ensancha.
#
# El módulo publica las dos lecturas, y van en direcciones OPUESTAS. A
# nrank = 1 el nivel se mueve con nsim y la banda se ensancha un 85 %. A
# nivel fijo del 5 % —que exige subir nrank con nsim— la banda se
# ESTRECHA un 23 % de 39 a 999 simulaciones, porque el cuantil deja de
# estimarse con dos observaciones extremas y empieza a estimarse bien.
# Que las dos series se lean al revés es todo el módulo: la pregunta
# «¿cuántas simulaciones hacen falta?» no tiene respuesta hasta que se
# dice a qué nivel.
#
# Y una cifra cierra el asunto: con 19 simulaciones la banda puntual al
# 5 % NO EXISTE —el nrank que haría falta es 0,5—, así que esa fila queda
# fuera de la comparación a nivel fijo y marcada como inalcanzable. La
# elección de nsim no es de precisión: es de qué contrastes hay.
NIVEL_PUNTUAL <- 0.05
banda <- function(M, nrank) {
  lo <- apply(M, 1, function(z) sort(z)[nrank])
  hi <- apply(M, 1, function(z) sort(z, decreasing = TRUE)[nrank])
  mean(hi - lo)
}
D$m11$escala_nsim <- lapply(NSIM_ESCALA, function(ns) {
  e <- cacheado(sprintf("env_escala_%d_%s_sf", ns, CORR), {
    message(sprintf("    envolvente japanesepines · nsim=%d ...", ns))
    set.seed(SEM_ENV + 10L)
    envelope(japanesepines, Kest, nsim = ns, correction = CORR,
             savefuns = TRUE, verbose = FALSE)
  })
  simf <- attr(e, "simfuns")
  M <- as.matrix(as.data.frame(simf)[, -1])
  M <- M[apply(M, 1, function(z) all(is.finite(z))), , drop = FALSE]
  nr5 <- (ns + 1) * NIVEL_PUNTUAL / 2          # el nrank que daría el 5 %
  nr5_ent <- max(1L, as.integer(round(nr5)))
  rg <- rejilla_r(e)
  list(nsim = ns,
       # A nrank = 1: la banda del mínimo-máximo, y el nivel que implica.
       nrank_defecto = 1L,
       nivel_defecto = r6(2 / (ns + 1)),
       ancho_defecto = r6(banda(M, 1L)),
       # A nivel fijo del 5 %: el nrank que hace falta, y si es alcanzable.
       nrank_para_5pct = r6(nr5),
       nrank_usado = nr5_ent,
       nivel_real = r6(2 * nr5_ent / (ns + 1)),
       alcanza_5pct = as.integer(abs(2 * nr5_ent / (ns + 1) - NIVEL_PUNTUAL) < 0.005),
       ancho_5pct = r6(banda(M, nr5_ent)),
       p_minimo = r6(1 / (ns + 1)),
       r = r6(rg), lo = curva(e, "lo", rg), hi = curva(e, "hi", rg))
})
anchos_def <- vapply(D$m11$escala_nsim, function(z) z$ancho_defecto, 0)
anchos_5   <- vapply(D$m11$escala_nsim, function(z) z$ancho_5pct, 0)
alcanzan   <- vapply(D$m11$escala_nsim, function(z) z$alcanza_5pct, 0L) == 1L
# Las dos afirmaciones del módulo, comprobadas y en direcciones opuestas.
# La segunda solo se mira donde el 5 % es alcanzable: incluir la fila de
# nsim = 19, que en realidad es un contraste al 10 %, compararía dos
# niveles distintos y es justo el error que el módulo enseña a no cometer.
if (!all(diff(anchos_def) > 0))
  stop("la banda por defecto ya no se ensancha con nsim: el módulo 11 afirma que sí")
if (sum(alcanzan) < 2L)
  stop("ningún nsim del barrido alcanza el 5 %: el módulo 11 se queda sin comparación")
# Cuánto se estrecha a nivel fijo depende de la semilla: ya no se exige
# aquí. Lo que el módulo afirma de las varias semillas va al final (R1b).
D$m11$escala_resumen <- list(
  ancho_defecto = r6(anchos_def), ancho_5pct = r6(anchos_5),
  alcanzan_5pct = as.integer(alcanzan),
  veces_defecto = r6(max(anchos_def) / min(anchos_def)),
  # El estrechamiento a nivel fijo, medido SOLO donde el nivel es el
  # mismo: de nsim=39 a nsim=999.
  veces_5pct_alcanzable = r6(max(anchos_5[alcanzan]) / min(anchos_5[alcanzan])))
message(sprintf("  ancho a nrank=1 : %s  (x%.2f)",
                paste(sprintf("%d->%.5f", NSIM_ESCALA, anchos_def), collapse = "  "),
                D$m11$escala_resumen$veces_defecto))
message(sprintf("  ancho al 5 %%    : %s  (x%.2f donde el 5 %% existe)",
                paste(sprintf("%d->%.5f%s", NSIM_ESCALA, anchos_5,
                              ifelse(alcanzan, "", "*")), collapse = "  "),
                D$m11$escala_resumen$veces_5pct_alcanzable))

# =====================================================================
# LOS MAPAS · modo `puntos` del componente .geomapa
# =====================================================================
message("mapas")

# LA VENTANA QUE SE DIBUJA NO ES LA QUE SE ANALIZA, y el capítulo lo
# dice. Analizar con 13 767 vértices es lo correcto —la decisión 1 de
# Javier es no simplificar nada del análisis— pero dibujarlos sería
# meter 110 KB de contorno en un lienzo de 350 px donde no se distingue
# ni uno. Para PINTAR se simplifica; para MEDIR, nunca. Son dos usos del
# mismo objeto y conviene que el material los separe en voz alta.
# Cada parte del contorno viaja como una polilínea. El identificador de
# parte es L2 en un POLYGON y L3 en un MULTIPOLYGON, y la ventana urbana
# es de las segundas: sin mirar las dos columnas, las piezas salen
# empalmadas en una sola línea que cruza la ciudad.
partes_de <- function(ventana, presupuesto) {
  s <- geo_simplifica(ventana, presupuesto = presupuesto, verbose = FALSE)
  cs <- sf::st_coordinates(sf::st_geometry(sf::st_union(s)))
  idx <- if ("L3" %in% colnames(cs)) paste(cs[, "L3"], cs[, "L2"]) else cs[, "L2"]
  lapply(split(seq_len(nrow(cs)), idx), function(i) cs[i, 1:2, drop = FALSE])
}

lineas_urb <- partes_de(v_urb, 900L)
lineas_dc  <- partes_de(v_dc,  600L)
message(sprintf("  contorno urbano: %d partes, %d vértices (el análisis usa %d)",
                length(lineas_urb), sum(vapply(lineas_urb, nrow, 0L)),
                ppp_vertices(p_urb$window)))

MAPAS$patron_urbano <- geo_puntos(
  cbind(p_urb$x, p_urb$y), lineas = lineas_urb,
  titulo = sprintf("%d sedes educativas en el perímetro urbano (%.1f km²)",
                   npoints(p_urb), A_URB / 1e6),
  leyenda = "sede educativa")
MAPAS$patron_dc <- geo_puntos(
  cbind(p_dc$x, p_dc$y), lineas = lineas_dc,
  titulo = sprintf("Las mismas sedes en el D.C. completo (%.1f km²)", A_DC / 1e6),
  leyenda = "sede educativa")

# Los tres regímenes, en su ventana unidad. Son 169 puntos entre los
# tres: el módulo 3 los pone uno al lado del otro y es la imagen que el
# estudiante recuerda del capítulo.
MAPAS$cells <- geo_puntos(cbind(cells$x, cells$y),
  titulo = "Regular: células biológicas (n = 42)", leyenda = "célula")
MAPAS$japanesepines <- geo_puntos(cbind(japanesepines$x, japanesepines$y),
  titulo = "Aleatorio: pinos japoneses (n = 65)", leyenda = "pino")
MAPAS$redwood <- geo_puntos(cbind(redwood$x, redwood$y),
  titulo = "Agregado: plántulas de secuoya (n = 62)", leyenda = "plántula")

# Los dos patrones del módulo 5, con la rejilla de celdas dibujada
# encima: sin ver la rejilla, «el mismo chi2» es una afirmación.
rejilla_lineas <- function(w, nx) {
  bx <- seq(w$xrange[1], w$xrange[2], length.out = nx + 1)
  by <- seq(w$yrange[1], w$yrange[2], length.out = nx + 1)
  c(lapply(bx, function(x) cbind(c(x, x), w$yrange)),
    lapply(by, function(y) cbind(w$xrange, c(y, y))))
}
lin5 <- rejilla_lineas(redwood$window, NX5)
MAPAS$ceguera_original <- geo_puntos(cbind(redwood$x, redwood$y), lineas = lin5,
  titulo = sprintf("Original · χ² = %.4f", D$m5$original$chi2),
  leyenda = "plántula")
MAPAS$ceguera_rebarajado <- geo_puntos(cbind(D$m5$x2, D$m5$y2), lineas = lin5,
  titulo = sprintf("Rebarajado dentro de cada celda · χ² = %.4f", D$m5$rebarajado$chi2),
  leyenda = "punto")

# =====================================================================
# LO QUE SE VE EN CADA MAPA (2026-11-02)
# =====================================================================
# Cada mapa lleva una descripción larga: lo que se VE en él, para quien no
# lo ve. Los tres regímenes y la ceguera de los cuadrantes ya tienen en el
# JSON todo lo que sus frases necesitan (la distancia al vecino, Clark-Evans,
# las celdas vacías). Los dos mapas de sedes no: «más apretadas aquí, más
# ralas allá» pide la densidad de cada zona del dibujo —tercios de la caja—
# medida sobre la parte de la ventana que cae en ella, no el conteo, porque
# las zonas de una ventana irregular no tienen la misma área. Y en el D.C.,
# cuántas sedes caen en cada franja de norte a sur. `audita_cap4.py` lo
# recalcula con shapely.
message("lo que se ve en cada mapa")
zona_de <- function(x, y, caja) {
  fx <- (x - caja[1]) / (caja[3] - caja[1])
  fy <- (y - caja[2]) / (caja[4] - caja[2])
  ns <- c("sur", "", "norte")[findInterval(fy, c(1, 2) / 3) + 1]
  eo <- c("occidente", "", "oriente")[findInterval(fx, c(1, 2) / 3) + 1]
  ifelse(ns == "" & eo == "", "centro",
         ifelse(ns == "", eo, ifelse(eo == "", ns, paste0(c(norte = "nor", sur = "sur")[ns], eo))))
}
densidad_por_zona <- function(x, y, ventana, caja) {
  xs <- seq(caja[1], caja[3], length.out = 4); ys <- seq(caja[2], caja[4], length.out = 4)
  filas <- list()
  for (i in 1:3) for (j in 1:3) {
    celda <- st_sfc(st_polygon(list(rbind(c(xs[i], ys[j]), c(xs[i + 1], ys[j]), c(xs[i + 1], ys[j + 1]),
                                          c(xs[i], ys[j + 1]), c(xs[i], ys[j])))), crs = st_crs(ventana))
    a <- sum(as.numeric(st_area(suppressWarnings(st_intersection(st_geometry(ventana), celda))))) / 1e6
    z <- zona_de((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, caja)
    filas[[length(filas) + 1]] <- data.frame(zona = z, franja = c("sur", "centro", "norte")[j],
                                             n = sum(zona_de(x, y, caja) == z), area_km2 = a)
  }
  d <- do.call(rbind, filas)
  d <- d[d$area_km2 > 0, ]
  d$dens_km2 <- d$n / d$area_km2
  d[order(-d$dens_km2, d$zona), ]
}
dz_urb <- densidad_por_zona(p_urb$x, p_urb$y, v_urb, MAPAS$patron_urbano$caja)
dz_dc  <- densidad_por_zona(p_dc$x, p_dc$y, v_dc, MAPAS$patron_dc$caja)
if (sum(dz_urb$n) != npoints(p_urb) || sum(dz_dc$n) != npoints(p_dc))
  stop("las zonas de los mapas de sedes no reparten todas las sedes")
# LOS CLAROS DEL MAPA URBANO. Lo primero que se ve en él no es la densidad
# sino los huecos: «las sedes llenan el perímetro» es falso a la vista. Se
# mide el círculo vacío más grande con el centro dentro del perímetro —en
# una rejilla de 100 m, la distancia de cada nodo a la sede más próxima— y
# los dos siguientes que no se solapan con él ni entre sí.
PASO_CLAROS <- 100
bb <- st_bbox(v_urb)
nodos <- expand.grid(x = seq(bb[["xmin"]], bb[["xmax"]], by = PASO_CLAROS),
                     y = seq(bb[["ymin"]], bb[["ymax"]], by = PASO_CLAROS))
nodos <- nodos[inside.owin(nodos$x, nodos$y, p_urb$window), ]
d_nodo <- nncross(ppp(nodos$x, nodos$y, window = p_urb$window), p_urb, what = "dist")
claros <- integer(0)
for (i in order(-d_nodo)) {
  if (all(sqrt((nodos$x[i] - nodos$x[claros])^2 + (nodos$y[i] - nodos$y[claros])^2) >
          d_nodo[i] + d_nodo[claros])) claros <- c(claros, i)
  if (length(claros) == 3) break
}
fr_dc <- aggregate(cbind(n, area_km2) ~ franja, dz_dc, sum)
fr_dc <- fr_dc[match(c("norte", "centro", "sur"), fr_dc$franja), ]
de_tabla <- function(d) list(zona = I(d$zona), n = I(d$n), area_km2 = I(r10(d$area_km2)),
                             dens_km2 = I(r10(d$dens_km2)))
D$visto <- list(
  urbano = c(de_tabla(dz_urb), list(
    claros_paso_m = PASO_CLAROS,
    claros_radio_km = I(r10(d_nodo[claros] / 1000)),
    claros_zona = I(zona_de(nodos$x[claros], nodos$y[claros], MAPAS$patron_urbano$caja)),
    claros_x = I(r10(nodos$x[claros])), claros_y = I(r10(nodos$y[claros])))),
  dc = c(de_tabla(dz_dc), list(franja = I(fr_dc$franja), franja_n = I(fr_dc$n),
                               franja_area_km2 = I(r10(fr_dc$area_km2)))))
message(sprintf("  urbano: la zona más densa es %s (%.1f por km²) y la menos, %s (%.1f) · D.C.: %s sedes por franja",
                dz_urb$zona[1], dz_urb$dens_km2[1], dz_urb$zona[nrow(dz_urb)],
                dz_urb$dens_km2[nrow(dz_urb)], paste(fr_dc$franja, fr_dc$n, collapse = ", ")))

MAPAS$meta <- list(capitulo = 4L, generado = D$meta$generado)

# =====================================================================
# R1b (2026-12-27) · LOS ERRORES NUEVOS: lo que la prosa afirma, medido
# =====================================================================
# Va todo aquí, al final y con semillas propias, para no mover el
# generador aleatorio de nada de lo de arriba.
message("R1b: controles de paquete y cifras nuevas")

# --- M1 · plot() sí dibuja los puntos que ppp() descarta --------------
local({
  todo <- captura(ppp(XY[, 1], XY[, 2], window = p_urb$window))
  pdf(NULL); dib <- captura(plot(todo$valor)); invisible(dev.off())
  n_dib <- as.integer(sub(" .*", "", grep("illegal point", dib$avisos, value = TRUE)[1]))
  exige(identical(n_dib, as.integer(fuera_urb)),
        "plot() dibuja los puntos rechazados por ppp() y avisa de cuántos")
  D$m1$plot_rechazados <<- n_dib
})

# --- M7 y M9 · Fest()/Jest(): cómo comprobar la instalación propia ----
local({
  centro <- ppp(0.5, 0.5, window = owin())
  visto <- max(distmap(centro))
  exacto <- sqrt(0.5)             # del centro a una esquina
  exige(abs(visto - exacto) > 0.05,
        "distmap() devuelve distancias falsas en la instalación del precálculo")
  D$m7$control_distmap <<- list(visto = r6(visto), exacto = r6(exacto),
    version = as.character(packageVersion("spatstat.geom")))
})

# --- M2, M5 y M6 · el χ² es bilateral por defecto --------------------
local({
  te <- suppressWarnings(quadrat.test(redwood, nx = 2, ny = 2))
  exige(identical(te$alternative, "two.sided"), "quadrat.test() contrasta a dos colas por defecto")
  # La regla de las 5 esperanzas no es un límite exacto: el p de Monte
  # Carlo no usa la aproximación y se calcula en las diez rejillas.
  p_mc <- vapply(seq_along(D$m6$nxs), function(i) {
    set.seed(SEM_CIEGO + 100L + i)
    k <- D$m6$nxs[[i]]
    suppressWarnings(quadrat.test(redwood, nx = k, ny = k, method = "MonteCarlo",
                                  nsim = 19999L, verbose = FALSE))$p.value
  }, 0)
  D$m6$redwood$p_mc <<- signif(p_mc, 6)
  D$m6$redwood$rechazos_mc <<- as.integer(sum(p_mc < 0.05))
  D$m6$redwood$nsim_mc <<- 19999L
})

# --- M9 · «g vuelve a 1» no es el tamaño de los grumos: un Thomas -----
local({
  kappa <- 20; sigma <- 0.03
  g_th <- spatstatClusterModelInfo("Thomas")$pcf
  r <- sigma * c(1, 2, 4)
  exige(all(g_th(c(kappa, sigma^2), seq(0.001, 0.25, 0.001)) > 1),
        "la g teórica de un Thomas no cruza 1 en ningún r")
  D$m9$thomas <<- list(kappa = kappa, sigma = sigma, r = r10(r),
                       g = r10(g_th(c(kappa, sigma^2), r)))
})

# --- M9 · el pico de g donde no hay ninguna pareja (suavizado) --------
local({
  nn <- D$m3$redwood$nn_min
  g <- D$m9$redwood$g_obs; r <- D$m9$redwood$r
  i <- which(r > 0 & r < nn)
  exige(length(i) > 2L && all(g[i] > 2), "g de las secuoyas es alta donde no hay ninguna pareja")
  D$m9$redwood$sin_parejas <<- list(r_hasta = nn, g_min = min(g[i]), g_max = max(g[i]))
})

# --- M9 · hasta dónde llega el exceso de Bogotá: un TRAMO, no un nodo --
# El último nodo suelto no dice nada: está dentro de lo que hacen las
# simulaciones. Se compara la media de g en el tramo final. El tramo se
# eligió mirando la curva, y la prosa lo dice: no es un contraste formal.
local({
  desde <- 4000; nsim <- 199L
  ob <- pcf(p_urb, correction = "translate")
  tr <- ob$r >= desde
  sim <- cacheado(sprintf("g_tramo_urbana_%d", nsim), {
    set.seed(SEM_CSR + 300L)
    lam <- npoints(p_urb) / area.owin(p_urb$window)
    vapply(seq_len(nsim), function(s) {
      g <- pcf(rpoispp(lam, win = p_urb$window), correction = "translate", r = ob$r)
      c(media = mean(g$trans[tr]), ultimo = g$trans[length(g$trans)])
    }, c(media = 0, ultimo = 0))
  })
  D$m9$bogota$tramo <<- list(desde = desde, hasta = r6(max(ob$r)), nsim = nsim,
    media = r6(mean(ob$trans[tr])), sim_media_max = r6(max(sim["media", ])),
    sim_ultimo_min = r6(min(sim["ultimo", ])), sim_ultimo_max = r6(max(sim["ultimo", ])),
    sim_superan_media = as.integer(sum(sim["media", ] >= mean(ob$trans[tr]))))
  t9 <- D$m9$bogota$tramo
  exige(t9$sim_superan_media == 0L, "la media de g entre 4 km y el final supera a todas las CSR")
  exige(D$m9$bogota$g_obs[length(D$m9$bogota$g_obs)] <= t9$sim_ultimo_max,
        "el último nodo de g, solo, está dentro de lo que hacen las simulaciones")
})

# --- M10 · a quién empuja ignorar el borde ---------------------------
local({
  set.seed(SEM_CSR + 400L)
  r0 <- 0.05; nsim <- 2000L; lam <- D$m4$lambda
  gc <- gridcentres(owin(), 100, 100); s <- ppp(gc$x, gc$y, window = owin())
  m <- vapply(seq_len(nsim), function(i) {
    p <- rpoispp(lam)
    G <- mean(nndist(p) <= r0); Fr <- mean(nncross(s, p, what = "dist") <= r0)
    c(G = G, F = Fr, J = (1 - G) / (1 - Fr))
  }, c(G = 0, F = 0, J = 0))
  med <- rowMeans(m); teo <- 1 - exp(-lam * pi * r0^2)
  exige(med[["G"]] < teo && med[["F"]] < teo, "sin corregir, G y F quedan por debajo de la curva de CSR")
  exige(abs(med[["J"]] - 1) < 0.02, "sin corregir, J casi no se mueve de 1")
  D$m10$sin_corregir_csr <<- list(nsim = nsim, lambda = lam, r = r0, teorica = r6(teo),
    g = r6(med[["G"]]), f = r6(med[["F"]]), j = r6(med[["J"]]))
})

# --- M10 · el estimador de borde tiene su propio denominador ----------
local({
  r0 <- 0.2
  d <- pairdist(redwood); diag(d) <- Inf
  dentro <- bdist.points(redwood) > r0
  n <- npoints(redwood); m <- sum(dentro)
  k_mano <- area.owin(Window(redwood)) * sum(d[dentro, ] <= r0) / (n * m)
  k <- Kest(redwood, correction = "border", r = seq(0, r0, length.out = 513))
  exige(abs(k$border[513] - k_mano) < 1e-10, "Kest(correction = 'border') es la fórmula publicada")
  D$m10$borde_formula <<- list(r = r0, n = n, centros = m, k = r6(k_mano),
                               peso_equivalente = r6((n - 1) / m))
})

# --- M10 · la K en r = 0 depende de cómo se llame a Kest() ------------
local({
  juntas <- Kest(p_urb, correction = c("none", "translate"))
  borde <- bordes$border$fv
  exige(D$m10$k_cero_sin_corregir > 0 && juntas$un[1] == 0 && juntas$trans[1] == 0 &&
        borde$border[1] > 0, "K en r = 0 depende de qué correcciones se piden juntas")
  d <- nndist(p_urb) == 0
  D$m10$k_cero_juntas <<- r6(juntas$un[1])
  D$m10$k_cero_borde <<- r6(borde$border[1])
})

# --- M10 · marco de muestreo contra frontera real ---------------------
# Las parejas se cuentan ORDENADAS y con el centro en una sede de la
# ventana urbana, las dos igual: las que AÑADE la corrección (suma de
# pesos menos parejas contadas) y las REALES entre esa sede y otra que
# está fuera del perímetro.
local({
  dentro <- inside.owin(XY[, 1], XY[, 2], p_urb$window)
  fuera <- ppp(XY[!dentro, 1], XY[!dentro, 2],
               window = owin(range(XY[, 1]), range(XY[, 2])), check = FALSE)
  cuenta <- function(r) {
    cp <- closepairs(p_urb, r)
    w <- edge.Trans(p_urb[cp$i], p_urb[cp$j], paired = TRUE)
    re <- length(crosspairs(p_urb, fuera, r)$i)
    list(r = r6(r), observadas = length(w), ponderadas = r10(sum(w)),
         anadidas = round(sum(w) - length(w)), reales = re,
         anadidas_por_sede = r6((sum(w) - length(w)) / npoints(p_urb)),
         reales_por_sede = r6(re / npoints(p_urb)))
  }
  lim <- st_boundary(st_union(v_dc))
  ub <- st_boundary(st_union(v_urb))
  pct <- 100 * as.numeric(st_length(st_intersection(ub, st_buffer(lim, 10)))) / as.numeric(st_length(ub))
  D$m10$frontera <<- list(sedes_fuera = npoints(fuera), a_1km = cuenta(1000),
    a_rmax = cuenta(max(bordes$translate$fv$r)), pct_perimetro_en_limite = r6(pct),
    tolerancia_m = 10)
  ff <- D$m10$frontera
  exige(ff$a_rmax$anadidas > 10 * ff$a_rmax$reales && ff$a_1km$anadidas > 10 * ff$a_1km$reales,
        "la corrección añade muchas más parejas de las que hay de verdad fuera del perímetro")
  exige(sum(is.na(curvas_b$border)) >= 1L && b_max < max(rg_b),
        "la corrección de borde se queda sin centros antes del final del barrido")
  D$m10$borde_formula$r_sin_centros <<- r6(b_max)
  D$m10$borde_formula$centros_bogota <<- as.integer(sum(bdist.points(p_urb) > 5000))
  exige(ff$sedes_fuera == fuera_urb, "las sedes de fuera son las que ppp() descartó")
})

# --- M11 · el DCLF compara con la curva teórica ----------------------
local({
  txt <- capture.output(print(dclf.test(env_jap)))
  exige(any(grepl("Reference function: theoretical", txt, fixed = TRUE)),
        "dclf.test() sobre CSR compara con la K teórica, no con la media de las simuladas")
  D$m11$test_global$referencia <<- "theoretical"
})

# --- M11 · lo que de la escala de nsim no depende de la semilla -------
local({
  k_sem <- 21L
  ancho <- function(e, nr) {
    M <- as.matrix(as.data.frame(attr(e, "simfuns"))[, -1])
    M <- M[apply(M, 1, function(z) all(is.finite(z))), , drop = FALSE]
    banda(M, nr)
  }
  res <- cacheado(sprintf("env_semillas_%d", k_sem), {
    vapply(seq_len(k_sem), function(i) {
      set.seed(SEM_ENV + 100L + i)
      e <- lapply(c(19L, 39L, 999L), function(ns)
        envelope(japanesepines, Kest, nsim = ns, correction = CORR,
                 savefuns = TRUE, verbose = FALSE))
      c(def19 = ancho(e[[1]], 1L), def999 = ancho(e[[3]], 1L),
        fijo39 = ancho(e[[2]], 1L), fijo999 = ancho(e[[3]], 25L))
    }, c(def19 = 0, def999 = 0, fijo39 = 0, fijo999 = 0))
  })
  vd <- res["def999", ] / res["def19", ]
  D$m11$semillas <<- list(n = k_sem,
    veces_defecto_min = r6(min(vd)), veces_defecto_max = r6(max(vd)),
    fijo39_min = r6(min(res["fijo39", ])), fijo39_max = r6(max(res["fijo39", ])),
    fijo999_min = r6(min(res["fijo999", ])), fijo999_max = r6(max(res["fijo999", ])),
    estrecha = as.integer(sum(res["fijo999", ] < res["fijo39", ])))
  exige(min(vd) > 1, "con la banda por defecto, pasar de 19 a 999 la ensancha en todas las semillas")
  exige(sd(res["fijo999", ]) < sd(res["fijo39", ]) / 3,
        "a nivel fijo, con 999 simulaciones el ancho cambia mucho menos de una semilla a otra")
})


# =====================================================================
# R2 (gráficas) · LOS DATOS DE LAS FIGURAS
# =====================================================================
# Todo lo que las figuras nuevas y corregidas pintan o leen sale de aquí.
# Va al final, con semillas propias, y bajo `D$fig`: nada de lo de arriba
# se mueve.
message("R2: datos de las figuras")
D$fig <- list()
r4 <- function(x) round(as.numeric(x), 4)

# --- M3 · los cinco patrones en un eje común: d / distancia esperada ---
# Bajo CSR, e ignorando el borde, la distancia al vecino más próximo tiene
# F(d) = 1 - exp(-lambda pi d^2). Con u = d / E[d] y E[d] = 1/(2 sqrt(lambda))
# queda F(u) = 1 - exp(-pi u^2 / 4): la misma curva para los cinco.
local({
  br <- seq(0, 3, by = 0.25)
  Fu <- function(u) 1 - exp(-pi * u^2 / 4)
  uno <- function(p) {
    esp <- 0.5 / sqrt(npoints(p) / area.owin(p$window))
    u <- nndist(p) / esp
    k <- as.integer(table(cut(u[u <= max(br)], br, include.lowest = TRUE)))
    list(pct = r6(100 * k / npoints(p)), conteo = k, fuera = sum(u > max(br)),
         u_max = r6(max(u)), d_max = r6(max(nndist(p))))
  }
  us <- seq(0, max(br), by = 0.05)
  D$fig$regimenes <<- list(
    ancho = 0.25, bordes = br,
    csr_pct = r6(100 * diff(Fu(br))), csr_fuera_pct = r6(100 * (1 - Fu(max(br)))),
    curva_u = us, curva_pct = r6(100 * 0.25 * (pi / 2) * us * exp(-pi * us^2 / 4)),
    cells = uno(cells), swedishpines = uno(swedishpines),
    japanesepines = uno(japanesepines), redwood = uno(redwood), bogota = uno(p_urb))
})

# --- M4 · seis realizaciones de CSR, para verlas -----------------------
local({
  set.seed(SEM_CSR + 300L)
  D$fig$csr <<- list(lambda = LAM_DEMO, semilla = SEM_CSR + 300L,
    realizaciones = lapply(1:6, function(i) {
      z <- rpoispp(LAM_DEMO, win = owin())
      list(n = npoints(z), x = r4(z$x), y = r4(z$y),
           clark_evans = r6(mean(nndist(z)) / (0.5 / sqrt(npoints(z) / area.owin(z$window)))))
    }))
})

# --- M2 y M6 · la rejilla sobre Bogotá, celda a celda ------------------
# Las celdas son las de `quadratcount()`: cada tesela es un trozo de la
# ventana; su fila y su columna salen del punto medio de su caja.
local({
  celdas_de <- function(k) {
    qc <- quadratcount(p_urb, nx = k, ny = k)
    te <- suppressWarnings(quadrat.test(p_urb, nx = k, ny = k))
    obs <- as.integer(as.vector(te$observed)); esp <- as.numeric(te$expected)
    exige(sum(obs) == npoints(p_urb) && identical(sort(obs), sort(as.integer(as.vector(qc)))),
          "observed, expected y las teselas de quadrat.test van en el mismo orden")
    tt <- tiles(as.tess(qc))
    w <- p_urb$window
    xb <- seq(w$xrange[1], w$xrange[2], length.out = k + 1)
    yb <- seq(w$yrange[1], w$yrange[2], length.out = k + 1)
    ij <- t(vapply(tt, function(t) c(findInterval(mean(t$xrange), xb, all.inside = TRUE),
                                     findInterval(mean(t$yrange), yb, all.inside = TRUE)), integer(2)))
    res <- (obs - esp) / sqrt(esp)
    q <- cuadrantes(p_urb, k)
    exige(length(obs) == q$celdas && sum(obs) == npoints(p_urb) && !anyDuplicated(paste(ij[, 1], ij[, 2])),
          "las teselas de quadratcount son una por celda viva")
    exige(abs(sum(res^2) - q$chi2) < 1e-6, "la suma de los residuos de Pearson al cuadrado es el chi2")
    area_celda <- diff(xb)[1] * diff(yb)[1]
    # Dónde se escribe la cifra de cada celda: dentro de su trozo, en el
    # centro del mayor círculo que cabe en él (o en el centro de la celda, si
    # allí cabe casi lo mismo), y con ese radio, que dice si la cifra cabe.
    rot <- t(vapply(seq_along(tt), function(m) {
      sfc <- sf::st_as_sfc(as.polygonal(tt[[m]]))
      partes <- suppressWarnings(sf::st_cast(sfc, "POLYGON"))
      partes <- partes[which.max(as.numeric(sf::st_area(partes)))]
      borde <- sf::st_boundary(partes)
      # Con nQuadSegs = 0 devuelve el centro y un punto del borde.
      c1 <- sf::st_sfc(sf::st_point(sf::st_coordinates(sf::st_inscribed_circle(partes, nQuadSegs = 0))[1, 1:2]),
                       crs = sf::st_crs(partes))
      r1 <- as.numeric(sf::st_distance(c1, borde))
      c0 <- sf::st_sfc(sf::st_point(c(mean(xb[ij[m, 1] + 0:1]), mean(yb[ij[m, 2] + 0:1]))), crs = sf::st_crs(partes))
      r0 <- if (lengths(sf::st_intersects(c0, partes)) > 0) as.numeric(sf::st_distance(c0, borde)) else 0
      if (r0 >= 0.85 * r1) c(sf::st_coordinates(c0)[1, 1:2], r0) else c(sf::st_coordinates(c1)[1, 1:2], r1)
    }, numeric(3)))
    list(nx = k, xb = round(xb, 1), yb = round(yb, 1),
         i = as.integer(ij[, 1]), j = as.integer(ij[, 2]),
         obs = obs, esp = r6(esp), res = r6(res),
         rx = round(rot[, 1]), ry = round(rot[, 2]), rr = round(rot[, 3]),
         dentro_pct = round(100 * vapply(tt, area.owin, 0) / area_celda, 1),
         chi2 = q$chi2, celdas = q$celdas)
  }
  D$fig$rejilla <<- list(nxs = NXS, por_nx = lapply(NXS, celdas_de))
})

# --- M6 · el valor crítico de cada rejilla, a dos colas ----------------
local({
  uno <- function(b) {
    lo <- qchisq(0.025, b$gl); hi <- qchisq(0.975, b$gl)
    exige(all((b$chi2 < lo | b$chi2 > hi) == (b$rechaza == 1)),
          "quadrat.test a dos colas rechaza al 5 % fuera de los cuantiles 2.5 y 97.5")
    list(crit_inf = r6(lo), crit_sup = r6(hi))
  }
  D$fig$critico <<- list(redwood = uno(b_red), japanesepines = uno(b_jap), bogota = uno(b_urb))
})

# --- M7 · G y F, segmento a segmento -----------------------------------
# Sin corregir el borde: cada segmento es un escalón de la curva empírica de
# los segmentos dibujados. Los sitios de F son una rejilla de 7 x 7.
local({
  uno <- function(p) {
    W <- Window(p)
    sx <- W$xrange[1] + diff(W$xrange) * ((1:7) - 0.5) / 7
    sy <- W$yrange[1] + diff(W$yrange) * ((1:7) - 0.5) / 7
    g <- expand.grid(x = sx, y = sy)
    S <- ppp(g$x, g$y, window = W)
    vg <- nnwhich(p); dg <- nndist(p)
    f <- nncross(S, p)
    exige(isTRUE(all.equal(dg, sqrt((p$x - p$x[vg])^2 + (p$y - p$y[vg])^2))) &&
          isTRUE(all.equal(f$dist, sqrt((S$x - p$x[f$which])^2 + (S$y - p$y[f$which])^2))),
          "nndist y nncross devuelven la distancia al punto que nombran")
    rmax <- ceiling(max(dg, f$dist) * 200) / 200
    rs <- seq(0, rmax, length.out = 61)
    lam <- intensity(p)
    # Dos puntos que son vecinos el uno del otro comparten un solo trazo.
    recip <- sum(vg[vg] == seq_along(vg)) / 2
    list(n = npoints(p), recip = recip, trazos = npoints(p) - recip,
         ventana = r10(c(W$xrange[1], W$yrange[1], W$xrange[2], W$yrange[2])),
         x = r6(p$x), y = r6(p$y), vecino = as.integer(vg), d_g = r6(dg),
         sx = r6(S$x), sy = r6(S$y), cercano = as.integer(f$which), d_f = r6(f$dist),
         r = r6(rs),
         g_k = vapply(rs, function(r) sum(dg <= r), 0L),
         f_k = vapply(rs, function(r) sum(f$dist <= r), 0L),
         csr = r6(1 - exp(-lam * pi * rs^2)))
  }
  D$fig$gf <<- list(cells = uno(cells), redwood = uno(redwood))
})

# --- M10 y M11 · L - r, y qué le pasa a la banda al transformarla ------
# L(r) - r = sqrt(K/pi) - r es creciente en K: una curva está por debajo de
# otra en K si y solo si lo está en L. La banda que se dibuja en L - r es la
# de K transformada, así que el veredicto en cada r es el mismo. Aquí se
# mide cuánto se apartaría la banda de cuantiles calculada directamente en
# L - r (interpola entre otros valores) y en cuántos r cambiaría algo.
en_l <- function(k, r) sqrt(pmax(k, 0) / pi) - r
local({
  uno <- function(env) {
    b <- banda95(env)
    rg <- rejilla_r(env)
    en_rg <- function(y) approx(b$r, y, xout = rg, rule = 2)$y
    obs <- ppp_curva(env, "obs", rg)
    L <- sqrt(b$M / pi) - b$r
    q <- apply(L, 1, quantile, probs = c(0.025, 0.975))
    lo_t <- en_l(b$lo, b$r); hi_t <- en_l(b$hi, b$r); lo_obs <- en_l(b$obs, b$r)
    fuera_k <- b$obs > b$hi | b$obs < b$lo
    fuera_t <- lo_obs > hi_t | lo_obs < lo_t
    exige(all(fuera_k == fuera_t), "transformar la banda de K a L no cambia el veredicto en ningún r")
    sims_k <- apply(b$M, 2, function(z) any(z < b$lo | z > b$hi))
    sims_l <- apply(L, 2, function(z) any(z < q[1, ] | z > q[2, ]))
    exceso <- pmax(lo_obs - hi_t, lo_t - lo_obs)
    list(obs = r6(en_l(obs, rg)), lo95 = r6(en_l(en_rg(b$lo), rg)), hi95 = r6(en_l(en_rg(b$hi), rg)),
         dif_cuantil_max = r6(max(abs(c(q[1, ] - lo_t, q[2, ] - hi_t)))),
         ancho_medio = r6(mean(hi_t - lo_t)),
         nodos_cambian = sum((lo_obs > q[2, ] | lo_obs < q[1, ]) != fuera_k),
         sims_cambian = sum(sims_k != sims_l),
         exceso_max = r6(max(exceso, 0)))
  }
  D$fig$lmr <<- list(japanesepines = uno(env_jap), redwood = uno(env_red), bogota = uno(env_bog))
})
local({
  j <- which.min(abs(rg_b - D$m10$r_sesgo_max))
  D$fig$borde_l <<- list(r = r6(rg_b[j]),
    sin = D$m10$correcciones[[1]]$l_menos_r[j], traslacion = D$m10$correcciones[[3]]$l_menos_r[j])
})

# --- M11 · la envolvente formándose ------------------------------------
# Las primeras k de las 999 simulaciones de los pinos (las mismas del
# simulador). La banda de cada k es el 95 % central de esas k. Los nodos que
# se publican son uno de cada dieciséis de la rejilla fina, así que la banda
# en ellos es exactamente la de la rejilla fina.
local({
  b <- banda95(env_jap)
  nodos <- seq(1L, length(b$r), by = 16L)
  if (tail(nodos, 1) != length(b$r)) nodos <- c(nodos, length(b$r))
  L <- sqrt(b$M / pi) - b$r
  ks <- c(19L, 39L, 99L, 999L)
  bandas <- lapply(ks, function(k) {
    q <- apply(b$M[, seq_len(k)], 1, quantile, probs = c(0.025, 0.975))
    fuera <- apply(b$M[, seq_len(k)], 2, function(z) any(z < q[1, ] | z > q[2, ]))
    # En un r suelto: cuántas de las k deja fuera la banda, en el r en que más.
    en_un_r <- max(rowSums(b$M[, seq_len(k)] < q[1, ] | b$M[, seq_len(k)] > q[2, ]))
    list(k = k, en_un_r = en_un_r, en_un_r_pct = r6(100 * en_un_r / k), lo = r6(en_l(q[1, ], b$r)[nodos]), hi = r6(en_l(q[2, ], b$r)[nodos]),
         lo_k = q[1, ], hi_k = q[2, ], fuera = sum(fuera), pct = r6(100 * mean(fuera)))
  })
  # La resaltada: de las 19 primeras, la que más se sale en los nodos
  # publicados de las CUATRO bandas (se elige porque se sale, y se dice).
  exceso <- sapply(seq_len(19), function(i) min(vapply(bandas, function(z)
    max((b$M[nodos, i] - z$hi_k[nodos]), (z$lo_k[nodos] - b$M[nodos, i])) , 0)))
  h <- which.max(exceso)
  exige(exceso[h] > 0, "alguna de las 19 primeras simulaciones se sale de las cuatro bandas")
  bh <- bandas[[4]]
  sale_en <- which(b$M[nodos, h] > bh$hi_k[nodos] | b$M[nodos, h] < bh$lo_k[nodos])
  i0 <- sale_en[which.max(pmax(b$M[nodos, h] - bh$hi_k[nodos], bh$lo_k[nodos] - b$M[nodos, h])[sale_en])]
  exige(bandas[[4]]$fuera == D$m11$japanesepines$tasa_salida$fuera,
        "las 999 de la figura son las del simulador de la envolvente")
  D$fig$envolvente <<- list(
    r = r6(b$r[nodos]), obs = r6(en_l(b$obs, b$r)[nodos]),
    sims = lapply(seq_len(99), function(i) r4(L[nodos, i])),
    resaltada = h, r_sale = r6(b$r[nodos][i0]), nodos_resaltada = length(sale_en),
    bandas = lapply(bandas, function(z) z[c("k", "lo", "hi", "fuera", "pct", "en_un_r", "en_un_r_pct")]))
})

# --- M10 · los pesos de una pareja junto al borde ----------------------
# De los pinos japoneses (ventana unidad): la pareja en la que un punto está
# más cerca del borde que de su compañero y el otro no, con d en torno a
# 0.15, que es donde las cuatro correcciones se ven distintas.
local({
  p <- japanesepines; n <- npoints(p); bd <- bdist.points(p); W <- Window(p)
  cp <- closepairs(p, 0.2, what = "ijd")
  ok <- which(cp$d > 0.12 & bd[cp$i] < 0.6 * cp$d & bd[cp$j] > 1.15 * cp$d)
  exige(length(ok) > 0, "hay una pareja con un punto junto al borde y el otro dentro")
  dx <- abs(p$x[cp$j] - p$x[cp$i]); dy <- abs(p$y[cp$j] - p$y[cp$i])
  k <- ok[which.max((1 / ((1 - dx) * (1 - dy)))[ok])]
  i <- cp$i[k]; j <- cp$j[k]; d <- cp$d[k]
  # Traslación: |W| / |W ∩ (W + h)|. A mano y con edge.Trans.
  wt <- 1 / ((1 - dx[k]) * (1 - dy[k]))
  wt_s <- as.numeric(edge.Trans(p[i], p[j], paired = TRUE))
  exige(abs(wt - wt_s) < 1e-8, "edge.Trans da |W| sobre el área del solape en un rectángulo")
  # Isótropa: 1 / fracción de la circunferencia centrada en el primero que
  # queda dentro. A mano (360 000 ángulos) y con edge.Ripley.
  iso <- function(c0) {
    th <- (seq_len(360000) - 0.5) * 2 * pi / 360000
    xx <- p$x[c0] + d * cos(th); yy <- p$y[c0] + d * sin(th)
    frac <- mean(xx >= W$xrange[1] & xx <= W$xrange[2] & yy >= W$yrange[1] & yy <= W$yrange[2])
    w <- as.numeric(edge.Ripley(p[c0], matrix(d, 1, 1)))
    exige(abs(w - 1 / frac) < 1e-4, "edge.Ripley da el inverso de la fracción de circunferencia dentro")
    list(fraccion = r6(frac), peso = r6(w))
  }
  m_r <- sum(bd > d)
  lado <- function(a, b_) list(
    centro = a, b = r6(bd[a]), dentro_de_borde = bd[a] > d,
    peso_borde = if (bd[a] > d) r6((n - 1) / m_r) else 0, iso = iso(a))
  ov <- c(max(0, p$x[j] - p$x[i]), max(0, p$y[j] - p$y[i]),
          min(1, 1 + p$x[j] - p$x[i]), min(1, 1 + p$y[j] - p$y[i]))
  D$fig$pesos <<- list(
    n = n, x = r6(p$x), y = r6(p$y), i = i, j = j, xi = r6(p$x[i]), yi = r6(p$y[i]),
    xj = r6(p$x[j]), yj = r6(p$y[j]), d = r6(d), m_r = m_r,
    peso_traslacion = r6(wt), area_solape = r6((1 - dx[k]) * (1 - dy[k])),
    solape = r6(ov), desde_i = lado(i, j), desde_j = lado(j, i))
})

# --- M1 · los mapas: ventana de los canónicos, escala y contorno -------
local({
  for (nm in c("cells", "japanesepines", "redwood")) {
    p <- get(nm); W <- Window(p)
    v <- c(W$xrange[1], W$yrange[1], W$xrange[2], W$yrange[2])
    MAPAS[[nm]] <<- geo_puntos(cbind(p$x, p$y), ventana = v,
                              titulo = MAPAS[[nm]]$titulo, leyenda = MAPAS[[nm]]$leyenda)
  }
  cuantiza <- function(m, caja) {
    rx <- caja[3] - caja[1]; ry <- caja[4] - caja[2]; r <- max(rx, ry)
    cx <- caja[1] + rx / 2; cy <- caja[2] + ry / 2
    as.integer(rbind(round((m[, 1] - (cx - r / 2)) / r * QMAX),
                     round((m[, 2] - (cy - r / 2)) / r * QMAX)))
  }
  # Barra de 5 km, abajo: a la izquierda en el mapa urbano y a la derecha en el
  # del Distrito, cuya punta sur ocupa la esquina izquierda.
  barra <- function(caja, derecha = FALSE) {
    r <- max(caja[3] - caja[1], caja[4] - caja[2])
    # La pantalla encuadra la CAJA del dato, no el cuadrado cuantizado: la barra va dentro de la caja.
    x0 <- if (derecha) caja[3] - 0.01 * r - 5000 else caja[1] + 0.01 * r; y0 <- caja[2] + 0.02 * r
    t <- 0.012 * r
    lapply(list(rbind(c(x0, y0), c(x0 + 5000, y0)), rbind(c(x0, y0 - t), c(x0, y0 + t)),
                rbind(c(x0 + 5000, y0 - t), c(x0 + 5000, y0 + t))), cuantiza, caja = caja)
  }
  MAPAS$patron_urbano$escala <<- barra(MAPAS$patron_urbano$caja)
  MAPAS$patron_dc$escala <<- barra(MAPAS$patron_dc$caja, derecha = TRUE)
  MAPAS$patron_dc$urbano <<- unname(lapply(lineas_urb, cuantiza, caja = MAPAS$patron_dc$caja))
})

# =====================================================================
# SALIDAS
# =====================================================================
message("salidas")

# EL PRESUPUESTO DE ESTE CAPÍTULO ES 150 KB, y la desviación sobre los
# ~120 del §4 está medida, no supuesta: 2 107 + 2 208 puntos son 8 630
# enteros solo de coordenadas, y son EL DATO del capítulo —no geometría
# de fondo que se pueda simplificar—. Los contornos sí se simplificaron,
# a 900 y 600 vértices.
geo_escribe(MAPAS, file.path(SALIDAS, "cap4_mapas.json"), presupuesto_kb = 150)

# Los CSV que leen las pestañas de Python. El de las sedes lleva las
# marcas que el capítulo 5 va a necesitar (sector, zona, jornada) aunque
# el 4 no las use: leer dos veces el GeoPackage para escribir dos CSV
# distintos del mismo dato es cómo se desincronizan.
en_urb <- inside.owin(XY[, 1], XY[, 2], p_urb$window)
data.table::fwrite(data.table(
  x = XY[en_urb, 1], y = XY[en_urb, 2],
  dane_sede = cole$dane_sede[en_urb], sector = cole$sector[en_urb],
  clase = cole$clase[en_urb], zona = cole$zona[en_urb],
  estrato = cole$estrato[en_urb]),
  file.path(SALIDAS, "cap4_bogota_urbana.csv"))
# LOS CUATRO, no los tres que se dibujan. `swedishpines` no tiene mapa
# —el módulo 3 enseña tres regímenes y con cuatro imágenes se pierde la
# terna— pero SÍ tiene cifras publicadas en el módulo 3 y es el patrón
# sobre el que trabaja el ejercicio E2. Sin sus coordenadas aquí, el
# auditor no puede recalcular ninguna de las dos cosas, y de hecho no
# podía: el arnés de inyección le cambió la R de Donnelly y no se enteró
# nadie. Un dato publicado sin fuente auditable es un dato en el que hay
# que creer.
data.table::fwrite(rbindlist(lapply(
  list(cells = cells, japanesepines = japanesepines, redwood = redwood,
       swedishpines = swedishpines),
  function(z) data.table(x = z$x, y = z$y)), idcol = "patron"),
  file.path(SALIDAS, "cap4_regimenes.csv"))
data.table::fwrite(data.table(
  r = D$m8$bogota$r, K = D$m8$bogota$k_obs, K_teorica = D$m8$bogota$k_teo,
  L_menos_r = D$m8$bogota$l_menos_r),
  file.path(SALIDAS, "cap4_bogota_K.csv"))
data.table::fwrite(as.data.table(D$m6$bogota), file.path(SALIDAS, "cap4_cuadrantes.csv"))

# =====================================================================
# R3 (2026-12-28). Dos cifras nuevas: el sesgo de la K sin corregir, deducido y comprobado, y la g cruda de la
# pestaña de Python con el borde corregido. Van al final y con su propia semilla en local(): no mueven ninguna
# cifra anterior (el capítulo 5 y el preparcial 2 leen este JSON).
# =====================================================================
local({
  # SESGO DE BORDE SIN CORREGIR. Con n puntos uniformes en W, E[K sin corregir] = |W| P(|U - V| <= r) =
  # integral sobre el disco de radio r de |W ∩ (W + h)| / |W| dh. En el cuadrado unidad el solape es
  # (1 - |h1|)(1 - |h2|), y la integral, para r <= 1, da pi r^2 - 8 r^3 / 3 + r^4 / 2.
  # La media no depende de n, porque el estimador divide por n (n - 1) y no por (n / |W|)^2.
  nsim <- 4000L; n <- 100L; rs <- c(0.1, 0.25)
  set.seed(4030)
  s <- t(vapply(seq_len(nsim), function(i) {
    d <- as.vector(dist(cbind(runif(n), runif(n))))
    vapply(rs, function(r) 2 * sum(d <= r) / (n * (n - 1)), numeric(1))
  }, numeric(length(rs))))
  med <- colMeans(s); ee <- apply(s, 2, sd) / sqrt(nsim)
  formula <- pi * rs^2 - 8 * rs^3 / 3 + rs^4 / 2
  # La fórmula contra la integral numérica del solape (regla del punto medio en coordenadas polares).
  integral <- vapply(rs, function(r) {
    m <- 2000L
    rho <- (seq_len(m) - 0.5) * r / m; th <- (seq_len(m) - 0.5) * (pi / 2) / m
    4 * sum(outer(rho, th, function(a, b) a * (1 - a * cos(b)) * (1 - a * sin(b)))) * (r / m) * (pi / 2 / m)
  }, numeric(1))
  exige(all(abs(integral - formula) < 1e-6), "la integral del solape en el cuadrado unidad no da la fórmula cerrada")
  exige(all(abs(med - formula) < 4 * ee), "la simulación de la K sin corregir no da la esperanza deducida")
  exige(all(formula < pi * rs^2) && diff((pi * rs^2 - formula) / (pi * rs^2)) > 0,
        "el sesgo sin corregir ya no es negativo y creciente en r")
  D$m10$sesgo_teorico <<- list(nsim = nsim, n = n, r = rs, teorica = r6(pi * rs^2), esperada = r6(formula),
                               simulada = r6(med), ee = r6(ee), perdida_pct = r6(100 * (1 - formula / (pi * rs^2))))

  # LA g CRUDA DE LA PESTAÑA DE PYTHON (anillos de ancho 0.01 sobre las secuoyas): como la escribe el bloque, y con
  # el borde corregido por traslación y n (n - 1) en vez de n^2.
  x <- redwood$x; y <- redwood$y; n <- npoints(redwood)
  W <- Window(redwood)
  exige(abs(diff(W$xrange) - 1) < 1e-12 && abs(diff(W$yrange) - 1) < 1e-12, "la ventana de redwood ya no es un cuadrado de lado 1")
  fuera <- !diag(n)
  dx <- abs(outer(x, x, "-"))[fuera]; dy <- abs(outer(y, y, "-"))[fuera]
  d <- sqrt(dx^2 + dy^2)
  bordes <- seq(0, 0.25, length.out = 26)
  anillo <- pi * diff(bordes^2)
  caja <- findInterval(d, bordes, rightmost.closed = TRUE)
  suma <- function(w) vapply(seq_len(25), function(k) sum(w[caja == k]), numeric(1))
  cruda <- suma(rep(1, length(d))) / (n * n * anillo)
  corregida <- suma(1 / ((1 - dx) * (1 - dy))) / (n * (n - 1) * anillo)
  exige(max(corregida) > max(cruda), "corregir el borde ya no sube el máximo de la g cruda")
  D$m9$redwood_cruda <<- list(g_max = r6(max(cruda)), g_max_corregida = r6(max(corregida)),
                              r_g_max = r6((bordes[which.max(cruda)] + bordes[which.max(cruda) + 1]) / 2))
})

# =====================================================================
# R4 · T4.1: lo que las fuentes obligan a medir o a comprobar
# =====================================================================
message("R4. nivel del DCLF bajo CSR y comprobaciones de las definiciones")

# --- M11 · el nivel REAL del DCLF al 5 % cuando λ se estima -----------
# envelope() simula CSR con la λ estimada de los datos y con n aleatorio: la
# nula es compuesta y el contraste de Monte Carlo no es exacto. Con n fijo sí.
# Se mide sobre patrones CSR del tamaño de los pinos, con las MISMAS
# realizaciones para los dos esquemas (comparación pareada). La K es la de
# traslación en el cuadrado unidad escrita a mano (el solape es
# (1-|dx|)(1-|dy|)), porque hacen falta R·(1+2·nsim) curvas; se comprueba
# contra Kest() y contra dclf.test(). Cada réplica fija su propia semilla, así
# que el resultado no depende de cuántos núcleos haya.
SEM_NIVEL <- 5000000L
local({
  antes <- if (exists(".Random.seed", globalenv())) get(".Random.seed", globalenv())
  rr <- seq(0, 0.25, length.out = 101L); teo <- pi * rr^2
  K <- function(x, y) {
    n <- length(x)
    i <- sequence(seq_len(n - 1L)); j <- rep(2:n, seq_len(n - 1L))
    dx <- abs(x[i] - x[j]); dy <- abs(y[i] - y[j]); d <- sqrt(dx * dx + dy * dy)
    s <- d <= 0.25
    b <- findInterval(d[s], rr, left.open = TRUE) + 1L
    w <- 2 / ((1 - dx[s]) * (1 - dy[s]))           # cada pareja, en sus dos órdenes
    cs <- cumsum(w[order(b)]); cm <- cumsum(tabulate(b, 101L))
    c(0, cs)[cm + 1L] / (n * (n - 1))
  }
  est <- function(x, y) sum((K(x, y) - teo)^2)
  lam <- as.numeric(npoints(japanesepines))
  m <- 39L; R <- 100000L; alfa <- 0.05

  set.seed(SEM_NIVEL)
  X <- rpoispp(lam)
  exige(max(abs(K(X$x, X$y) - Kest(X, r = rr, correction = "translate")$trans)) < 1e-9,
        "la K escrita a mano para medir el nivel del DCLF coincide con la de Kest()")
  sims <- lapply(seq_len(m), function(i) runifpoint(npoints(X)))
  p_mano <- (1 + sum(vapply(sims, function(z) est(z$x, z$y), 0) >= est(X$x, X$y))) / (m + 1)
  p_dclf <- dclf.test(X, Kest, nsim = m, correction = "translate", r = rr,
                      simulate = sims, use.theory = TRUE, verbose = FALSE)$p.value
  exige(abs(p_mano - p_dclf) < 1e-12, "el estadístico escrito a mano da el p de dclf.test()")

  res <- cacheado(sprintf("dclf_nivel_%d_%d_%d_%d", as.integer(lam), m, R, SEM_NIVEL), {
    una <- function(k) {
      set.seed(SEM_NIVEL + k)
      n <- rpois(1L, lam); x <- runif(n); y <- runif(n); t0 <- est(x, y)
      libre <- sum(vapply(seq_len(m), function(j) { q <- rpois(1L, n); est(runif(q), runif(q)) }, 0) >= t0)
      fijo  <- sum(vapply(seq_len(m), function(j) est(runif(n), runif(n)), 0) >= t0)
      c((1 + libre) / (m + 1), (1 + fijo) / (m + 1)) <= alfa + 1e-9
    }
    nucleos <- if (.Platform$OS.type == "windows") 1L else max(1L, parallel::detectCores() - 1L)
    matrix(unlist(parallel::mclapply(seq_len(R), una, mc.cores = nucleos)), nrow = 2L)
  })
  libre <- mean(res[1, ]); fijo <- mean(res[2, ])
  ee <- function(p) sqrt(p * (1 - p) / R)
  ee_dif <- sd(res[2, ] - res[1, ]) / sqrt(R)
  exige(abs(fijo - alfa) < 3 * ee(fijo), "con n fijo el DCLF rechaza CSR el 5 % de las veces")
  D$m11$nivel <<- list(n = as.integer(lam), nsim = m, replicas = R, nominal_pct = 100 * alfa,
                       libre_pct = r6(100 * libre), fijo_pct = r6(100 * fijo),
                       ee_libre_pct = r6(100 * ee(libre)), ee_fijo_pct = r6(100 * ee(fijo)),
                       ee_dif_pct = r6(100 * ee_dif), dif_en_ee = r6((fijo - libre) / ee_dif))
  message(sprintf("  DCLF al 5 %% con n=%d: n libre %.2f %% · n fijo %.2f %% (ee %.2f)",
                  as.integer(lam), 100 * libre, 100 * fijo, 100 * ee(libre)))
  if (!is.null(antes)) assign(".Random.seed", antes, globalenv())
})

local({
  antes <- if (exists(".Random.seed", globalenv())) get(".Random.seed", globalenv())

  # --- M2 y M6 · «más de 5» (Baddeley p. 165) contra el < 5 que se cuenta -
  for (p in list(redwood, japanesepines, p_urb)) for (k in c(10L, D$m6$nxs)) {
    e <- suppressWarnings(quadrat.test(p, nx = k, ny = k))$expected
    exige(all(abs(e - 5) > 1e-6), "ninguna celda espera exactamente 5: «menos de 5» y «no más de 5» cuentan lo mismo")
  }

  # --- M3 · la unidad de los pinos suecos --------------------------------
  u <- unitname(swedishpines)
  exige(u$singular == "metres" || u$plural == "metres", "la unidad de swedishpines es un múltiplo del metro")
  exige(abs(u$multiplier - 0.1) < 1e-12, "las coordenadas de swedishpines vienen en decímetros")
  D$m3$swedishpines$area_m2 <<- r6(area(Window(swedishpines)) * u$multiplier^2)

  # --- M7 · Jest() dibuja por defecto hasta F = 0.9 ----------------------
  j <- Jest(redwood)
  Fk <- Fest(redwood, r = j$r)$km
  exige(abs(attr(j, "alim")[2] - max(j$r[Fk <= D$m7$j_umbral_f])) < 1e-9,
        "Jest() dibuja por defecto J hasta donde F no pasa de 0.9, el mismo umbral del capítulo")

  # --- M7 · qué les hacen los duplicados a las demás medidas --------------
  sin <- unique(p_urb)
  ce_sin <- clarkevans(sin)[["naive"]]
  exige(npoints(sin) == D$m7$duplicados$distintos && ce_sin > D$m3$bogota$clark_evans + 0.01,
        "sin las sedes repetidas la R de Clark y Evans sube")
  g_con <- mean(nndist(p_urb) <= 150); g_sin <- mean(nndist(sin) <= 150)
  exige(g_con > g_sin, "los duplicados pesan en G lejos de r = 0")
  q <- gridcentres(Window(p_urb), 60, 60)
  exige(max(abs(nncross(ppp(q$x, q$y, Window(p_urb), check = FALSE), p_urb, what = "dist") -
                nncross(ppp(q$x, q$y, Window(p_urb), check = FALSE), sin, what = "dist"))) < 1e-9,
        "las distancias de F no cambian al quitar los duplicados")
  D$m7$duplicados$clark_evans_sin <<- r6(ce_sin)

  # --- M8 · el segundo tope de r de Kest(): el número de puntos ----------
  n_tope <- 10000L
  set.seed(SEM_NIVEL)
  X <- runifpoint(n_tope)
  r_tope <- max(Kest(X, correction = "none")$r)
  exige(r_tope < 0.25 && abs(r_tope - sqrt(1000 / (pi * n_tope))) < 1e-6,
        "con muchos puntos Kest() se queda antes del cuarto del lado, en sqrt(1000 / (pi lambda))")
  D$m8$tope <<- list(puntos = n_tope, r_max = r6(r_tope))

  # --- M8 · el proceso de celdas de rcell(): 0, 1 o 10, media = varianza --
  k <- spatstat.random:::rcellnumber(1e6L, 10)
  exige(identical(sort(unique(k)), c(0, 1, 10)) && abs(mean(k) - 1) < 0.01 && abs(var(k) - 1) < 0.02,
        "rcell() pone 0, 1 o 10 puntos por celda, con la media igual a la varianza")

  # --- M9 · con qué suaviza pcf() ----------------------------------------
  h <- function(p) {
    g <- pcf(p, correction = "translate")
    i <- attr(g, "info")
    exige(identical(i$divisor, "a") && grepl("epanechnikov", i$kernel) &&
          abs(i$h.calc - 0.15 / sqrt(intensity(p))) < 1e-9 * i$h.calc,
          "pcf() usa Epanechnikov, h = 0.15 / sqrt(lambda) y suaviza en la escala del area")
    # h no se aplica sobre r sino sobre el área pi d^2, con semiancho pi * rmax * h: en distancias la
    # ventana va de sqrt(r^2 - rmax h) a sqrt(r^2 + rmax h), y en r = 0 llega a sqrt(rmax h).
    exige(abs(attr(g, "bw") * sqrt(5) / (pi * i$rmax * i$h.calc) - 1) < 1e-9,
          "pcf() suaviza el area con semiancho pi * rmax * h")
    c(h = i$h.calc, cero = sqrt(i$rmax * i$h.calc))
  }
  hr <- h(redwood); hb <- h(p_urb)
  # Lo mismo sin leer el código: una sola pareja a distancia d solo levanta g dentro de esa ventana.
  for (d0 in c(0.02, 0.145, 0.24)) {
    g <- pcf(ppp(c(0.3, 0.3 + d0), c(0.3, 0.3), square(1)), r = seq(0, 0.25, length.out = 513),
             correction = "translate", h = hr[["h"]])
    v <- range(g$r[is.finite(g$trans) & abs(g$trans) > 1e-9])
    t <- sqrt(pmax(0, d0^2 + c(-1, 1) * hr[["cero"]]^2))
    exige(all(abs(v - t) < 0.002), "una pareja a distancia d levanta g solo en la ventana deducida")
  }
  D$m9$ancho <<- list(stoyan = 0.15, redwood = r6(hr[["h"]]), bogota_m = r6(hb[["h"]]),
                      redwood_cero = r6(hr[["cero"]]), bogota_cero_m = r6(hb[["cero"]]),
                      version = as.character(packageVersion("spatstat.explore")))

  # --- M10 · la K de borde del capítulo es la de Kest() ------------------
  r0 <- D$m10$borde_formula$r
  b <- bdist.points(redwood); d <- pairdist(redwood); diag(d) <- Inf
  mano <- area(Window(redwood)) / (npoints(redwood) * sum(b > r0)) * sum(d[b > r0, ] <= r0)
  kb <- Kest(redwood, r = seq(0, 0.25, 0.001), correction = "border")
  exige(abs(mano - kb$border[which.min(abs(kb$r - r0))]) < 1e-9,
        "la fórmula de borde del módulo 10, con n·c(r), es la que calcula Kest()")

  if (!is.null(antes)) assign(".Random.seed", antes, globalenv())
})

# =====================================================================
# R5 · T5.1: lo que las autoevaluaciones preguntan y el módulo no publicaba, y lo que sus claves afirman
# =====================================================================
message("R5. datos de las autoevaluaciones")
SEM_QUIZ <- 6100000L
local({
  antes <- if (exists(".Random.seed", globalenv())) get(".Random.seed", globalenv())
  banda <- c(D$m4$R_csr$q025, D$m4$R_csr$q975)

  # --- M2 · la intensidad de los pinos suecos, con el cambio de unidad ---
  sp <- D$m3$swedishpines
  lam <- list(n = sp$n, area_dm2 = r6(sp$area), area_m2 = r6(sp$area_m2),
              por_m2 = r6(sp$n / sp$area_m2), por_dm2 = r6(sp$n / sp$area),
              entre_diez = r6(sp$n / (sp$area / 10)))
  exige(abs(lam$area_dm2 / 100 - lam$area_m2) < 1e-9, "un metro cuadrado son cien decimetros cuadrados")

  # --- M3 · tres mapas y sus R: solo dos quedan fuera de la banda del azar
  exige(D$m3$cells$clark_evans > banda[2] && D$m3$redwood$clark_evans < banda[1] &&
        D$m3$japanesepines$clark_evans > banda[1] && D$m3$japanesepines$clark_evans < banda[2],
        "de las tres R del cuestionario, la de las celulas queda por encima de la banda, la de las secuoyas por debajo y la de los pinos dentro")

  # --- M4 · una realización de CSR con 65 puntos y R por debajo de 1 -----
  csr <- NULL
  for (k in seq_len(2000L)) {
    set.seed(SEM_QUIZ + k)
    X <- rpoispp(D$m4$lambda)
    if (npoints(X) != D$m4$lambda) next
    rc <- clarkevans(X)[["naive"]]
    if (abs(rc - 0.95) < 0.005) { csr <- list(n = npoints(X), r = r6(rc)); break }
  }
  exige(!is.null(csr) && csr$r < 1 && csr$r > banda[1], "hay una realizacion de CSR con R menor que 1 y dentro de la banda")

  # --- M5 · el chi2 de Bogota 2 x 2 y los tres errores al calcularlo -----
  g <- D$fig$rejilla$por_nx[[1]]
  o <- unlist(g$obs); e <- unlist(g$esp); pct <- unlist(g$dentro_pct)
  e_pct <- sum(o) * pct / sum(pct)
  chi <- list(n = sum(o), chi2 = r6(sum((o - e)^2 / e)), chi2_redondeado = r6(sum((o - e_pct)^2 / e_pct)),
              iguales = r6(sum((o - sum(o) / 4)^2 / (sum(o) / 4))),
              sobre_observado = r6(sum((o - e)^2 / o)))
  exige(g$nx == 2 && g$celdas == 4 && chi$n == D$m2$urbana$n_obs && abs(chi$chi2 - D$m6$bogota$chi2[1]) < 1e-3 &&
        abs(chi$chi2_redondeado - chi$chi2) < 0.3 && abs(chi$iguales - chi$chi2) > 10 &&
        abs(chi$sobre_observado - chi$chi2) > 3,
        "el chi2 de Bogota 2 x 2 sale de los conteos y las fracciones publicadas, y los dos errores dan otra cosa")

  # --- M7 · G y F de las secuoyas -----------------------------------------
  m <- D$m7$redwood
  i <- which.min(abs(unlist(m$r_g) - 0.05)); j <- which.min(abs(unlist(m$r_f) - 0.05))
  exige(m$g_mediana < m$csr_mediana && m$f_mediana > m$csr_mediana && m$g_obs[[i]] > m$g_teo[[i]] &&
        m$f_obs[[j]] < m$f_teo[[j]], "en las secuoyas G va por encima de CSR y F por debajo")

  # --- M8 y M9 · L - r positiva donde g ya volvio a 1 -----------------------
  k8 <- D$m8$redwood; k9 <- D$m9$redwood
  i <- which.min(abs(unlist(k8$r) - 0.2)); j <- which.min(abs(unlist(k9$r) - 0.2))
  lr <- list(r = r6(k8$r[[i]]), l_menos_r = r6(k8$l_menos_r[[i]]), g = r6(k9$g_obs[[j]]))
  exige(lr$l_menos_r > 0.02 && lr$g < 1.05 && k9$r_vuelve_a_1 < lr$r,
        "en r = 0.2 las secuoyas siguen con L - r positiva y g ya no esta por encima de 1")

  # --- M9 · g de las celulas -------------------------------------------------
  c9 <- D$m9$cells
  rr <- unlist(c9$r); gg <- unlist(c9$g_obs)
  r_hueco <- 0.08
  exige(max(gg[rr <= r_hueco]) < 0.1 && c9$g_max > 1.5 && c9$r_g_max > 0.1 && c9$r_g_max < 0.2,
        "la g de las celulas es casi cero hasta 0.08 y hace cima entre 0.1 y 0.2")

  # --- M11 · una simulacion de CSR que se sale de la banda en un tramo ------
  F <- D$fig$envolvente
  b <- F$bandas[[length(F$bandas)]]
  s <- unlist(F$sims[[F$resaltada]]); r <- unlist(F$r)
  sale <- which(s > unlist(b$hi) | s < unlist(b$lo))
  exige(b$k == D$m11$nsim && length(sale) > 0 && length(sale) < length(r) / 3 && min(r[sale]) > 0.15 &&
        max(s[sale] - unlist(b$hi)[sale]) > 0.005,
        "la simulacion resaltada se sale de la banda del 95 % solo en la parte final del recorrido, y se ve")

  # --- M6 · que rejillas de Bogota rompen la regla de las 5 esperadas ------
  nx <- unlist(D$m6$nxs); baja <- unlist(D$m6$bogota$celdas_esperanza_baja)
  exige(all(baja[nx %in% c(3, 4, 6)] > 0) && all(baja[nx == 4] > 0) && baja[nx == 5] == 0 && baja[nx == 2] == 0,
        "sobre Bogota las rejillas 3, 4 y 6 tienen celdas con esperanza menor que 5 y las de 2 y 5 no")

  # --- M2 y M11 · la regla de las esperadas y el nivel de la banda publicada --
  regla <- 5L; banda_pct <- 100 - D$m11$nivel$nominal_pct
  exige(banda_pct == 95 && b$k == NSIM_ENV && min(unlist(D$m8$bogota$l_menos_r)) >= 0,
        "la banda publicada es del 95 % y la L - r de Bogota no baja de cero")

  # --- M5 · conteos distintos con el mismo chi2 (retro de la trampa 2) -------
  chi_iguales <- function(o) sum((o - mean(o))^2 / mean(o))
  empate <- list(a = c(0L, 3L, 3L, 0L), b = c(1L, 1L, 4L, 0L))
  exige(sum(empate$a) == sum(empate$b) && !identical(sort(empate$a), sort(empate$b)) &&
        abs(chi_iguales(empate$a) - chi_iguales(empate$b)) < 1e-12,
        "dos juegos de conteos distintos, en celdas iguales, dan el mismo chi2")
  empate$chi2 <- r6(chi_iguales(empate$a))

  # --- M7 · desde donde G de las secuoyas deja de valer cero -----------------
  g_desde <- min(unlist(m$r_g)[unlist(m$g_obs) > 0])
  i <- which.min(abs(unlist(m$r_g) - g_desde))
  exige(g_desde > 0.01 && m$g_teo[[i]] > 0.02 && m$g_obs[[i]] > m$g_teo[[i]],
        "G de las secuoyas vale cero en las primeras distancias y despues pasa por encima de CSR")

  # --- M1 · los puntos que ppp() rechaza se pueden contar --------------------
  # p_urb se construyo con todas las sedes: el objeto los guarda y print() los anota.
  exige(length(attr(p_urb, "rejects")$x) == D$m1$urbana$fuera &&
        any(grepl("rejects", capture.output(print(p_urb)))),
        "ppp() guarda los puntos rechazados en attr(, \"rejects\") y print() lo anota")

  D$quiz <<- list(regla_esperada = regla, banda_pct = banda_pct,
                  empate = empate, gf = list(g_desde = r6(g_desde)),
                  rejillas = list(baja = 4L, limpia = 5L),
                  lambda = lam, csr = csr, chi = chi, lr = lr,
                  g_cells = list(r_hueco = r_hueco),
                  envolvente = list(sim = F$resaltada, nsim = b$k, desde = r6(min(r[sale])), hasta = r6(max(r[sale])),
                                    nodos = length(sale), total = length(r)))
  if (!is.null(antes)) assign(".Random.seed", antes, globalenv())
})

# R3 · T3.3: lo que los bloques del capítulo necesitan, publicado en entrega/datos/. Va después de los CSV,
# porque comprueba que el de regímenes sea el de precalculo/salidas.
source(file.path(AQUI, "genera_datos_cap4.R"))
D$extracto <- extracto_cap4(salidas = SALIDAS)

# El conteo de anclas se sella AQUÍ, con todas ya comprobadas.
D$meta$n_anclas <- N_ANCLAS

txt_datos <- jsonlite::toJSON(D, auto_unbox = TRUE, digits = 10,
                              null = "null", na = "null")
if (grepl('"NA"', txt_datos, fixed = TRUE))
  stop("cap4_datos.json: hay NA escritos como la cadena \"NA\"")
writeLines(txt_datos, file.path(SALIDAS, "cap4_datos.json"), useBytes = TRUE)
message(sprintf("  cap4_datos.json: %.1f KB",
                file.size(file.path(SALIDAS, "cap4_datos.json")) / 1024))

message(sprintf("\nLISTO. %d anclas comprobadas, ninguna rota.", N_ANCLAS))
