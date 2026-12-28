# =====================================================================
# genera_cap3.R — el precálculo del capítulo 3 (T2.4)
#
#   «Cartografía estadística y el MAUP» · semana 4
#   Material de Estadística Espacial 2026-II (20929).
#
# QUÉ PRODUCE
#   precalculo/salidas/cap3_datos.json   todas las cifras de los 12 módulos
#   precalculo/salidas/cap3_mapas.json   las fuentes de los .geomapa
#   precalculo/salidas/cap3_*.csv        lo que las pestañas de Python leen
#
# LA REGLA QUE MANDA (D10): ninguna cifra del capítulo se escribe a mano.
# El JSON se guarda con 10 decimales y la prosa publica 5, para que no
# haya doble redondeo entre el texto y el bloque de código.
#
# EL RIESGO PROPIO DE ESTE CAPÍTULO, que el §6 del plan declara: el
# módulo 11 tiene que ser análisis y no editorial. Aquí eso se traduce en
# una regla dura: **el módulo 11 no publica ni una cifra que no salga de
# este script**, y los dos casos históricos que no se pueden medir desde
# aquí —el redlining y la vigilancia predictiva— entran como CITA con
# fuente, marcados como tales, nunca como medida.
#
# LA DECISIÓN DE JAVIER QUE ORDENA LOS MÓDULOS 8, 9 Y 10 (2026-08-05):
# los tres van sobre UN SOLO dato, los microdatos de Saber 11, con sus
# tres niveles reales (estudiante -> municipio -> departamento). Es el
# único conjunto del proyecto que tiene nivel individual, y sin nivel
# individual la falacia ecológica no se puede medir: se afirma. Que los
# tres módulos compartan dato es lo que permite comparar el efecto de
# escala, el de zonificación y la falacia sobre el MISMO número.
#
# POR QUÉ SE RECALCULA LA ESCALERA EN VEZ DE LEER municipios_saber11.csv:
# ese CSV trae `s11_edu_madre_media` calculada con na.rm sobre un
# denominador DISTINTO de `s11_n`. Promediar medias con el peso
# equivocado es el error nº 4 de T0.4 —la columna que miente por su
# nombre— y aquí haría falta justamente el peso correcto para agregar a
# zonas arbitrarias. Se vuelve al microdato y cada media lleva su n.
#
# Ejecutar SIEMPRE con el envoltorio, nunca con `Rscript` a pelo:
#     precalculo/rscript.sh precalculo/genera_cap3.R
# desde la carpeta `Estadistica espacial/`. Ver utf8.R y rscript.sh.
# =====================================================================

suppressPackageStartupMessages({
  library(sf)
  library(spData)
  library(jsonlite)
  library(classInt)
  library(spdep)
  library(cartogram)
  library(RColorBrewer)
  library(data.table)
})

AQUI <- "precalculo"
source(file.path(AQUI, "utf8.R"))     # PRIMERO: para si el proceso no es UTF-8
source(file.path(AQUI, "fuentes.R"))
source(file.path(AQUI, "geo.R"))

SALIDAS <- file.path(AQUI, "salidas")
CACHE   <- file.path(AQUI, "cache")
dir.create(SALIDAS, showWarnings = FALSE, recursive = TRUE)
dir.create(CACHE,   showWarnings = FALSE, recursive = TRUE)

SEMILLA <- 2026L
set.seed(SEMILLA)
options(stringsAsFactors = FALSE)
N_AZAR        <- 200L    # cuántas veces se reparte al azar

# Las semillas del capítulo, declaradas aquí y no repartidas por el
# archivo: equivocarse de semilla devuelve un número PARECIDO y correcto
# de aspecto, que es el peor tipo de error (lección de T1.1).
SEM_PART_CONT <- 3026L   # las 1 000 particiones CONTIGUAS del módulo 9
SEM_PART_ARB  <- 3027L   # las 1 000 particiones ARBITRARIAS del módulo 9
SEM_PUNTOS    <- 3028L   # el dot density del módulo 7
SEM_ESCALA    <- 3029L   # las 30 particiones por escala del módulo 8 (la curva corta)
SEM_ESCALA_LARGA <- 3030L # las 5 000 por escala del módulo 8 (la curva que se lee)
SEM_AZAR      <- 3031L   # los grupos al azar del módulo 8, del tamaño de los municipios
SEM_AZAR_33   <- 3033L   # los mismos estudiantes, al azar en 33 grupos (pregunta 6)
SEM_ARB_ESCALA <- 3032L  # los municipios al azar en zonas iguales, de varias escalas (módulo 9)

N_PARTICIONES <- 1000L
N_ZONAS       <- 33L     # el número real de departamentos: la comparación
                         # solo es honesta a igual número de zonas

r10 <- function(x) round(as.numeric(x), 10)

# La capa municipal (MGN) trae algunos nombres sin su tilde. Se corrigen
# los que el capítulo NOMBRA (las descripciones de los mapas, el embudo, los
# diez primeros, el rótulo del mapa al señalar), aquí y no en la capa: tocar
# la capa movería los CSV y las cifras de las pestañas de Python. Va antes de
# todo uso (R2 · V-20): hasta el 2026-12-17 estaba más abajo y el embudo y las
# etiquetas de los mapas salían con «Bojaya».
TILDES_MUN <- c("Bojaya" = "Bojayá", "Caruru" = "Carurú")
con_tilde <- function(x) unname(ifelse(x %in% names(TILDES_MUN), TILDES_MUN[x], x))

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
# captura() y exige() — lo que el capítulo dice de un paquete, EJECUTADO
#
# El mecanismo de `genera_cap2.R`. El capítulo decía de memoria que tmap,
# ggplot2 y GeoPandas «obligan a declarar el esquema», que el código de
# tmap 3 «no corre» en tmap 4 y que un cartograma contiguo «no puede ser
# exacto». Las tres son falsas con los paquetes instalados. Desde la ronda
# 1 de la mejora (2026-12-14) todo comportamiento de classInt, tmap,
# ggplot2, cartogram o sf que el capítulo afirme se ejecuta aquí, su
# resultado viaja al JSON y `exige()` para el guion el día que una versión
# nueva lo vuelva falso. Lo de mapclassify y GeoPandas se publica desde
# aquí y lo contrasta `audita_cap3.py` contra los paquetes de Python.
# ---------------------------------------------------------------------
captura <- function(expr) {
  avisos <- character(0); mensajes <- character(0); error <- NA_character_
  valor <- withCallingHandlers(
    tryCatch(expr, error = function(e) { error <<- conditionMessage(e); NULL }),
    warning = function(w) { avisos <<- c(avisos, conditionMessage(w)); invokeRestart("muffleWarning") },
    message = function(m) { mensajes <<- c(mensajes, conditionMessage(m)); invokeRestart("muffleMessage") })
  list(valor = valor, avisos = unique(avisos), mensajes = unique(mensajes), error = error)
}
N_CONTROLES <- 0L
exige <- function(cond, que) {
  N_CONTROLES <<- N_CONTROLES + 1L
  if (!isTRUE(cond)) stop("COMPORTAMIENTO QUE YA NO ES EL QUE EL CAPÍTULO CUENTA · ", que)
  invisible(TRUE)
}

D <- list()
MAPAS <- list()

# =====================================================================
# 0. LOS DATOS, cargados una sola vez
# =====================================================================
message("0. datos")

PROC <- "datos/procesado"
mun <- carga_municipios(proc = PROC)
ancla(nrow(mun), 1122, "municipios de la capa nacional", tol = 0)

# LOS DEPARTAMENTOS SE DERIVAN DISOLVIENDO LOS MUNICIPIOS, no se leen de
# colombia_adm1.gpkg. Dos motivos, y el segundo es del propio capítulo:
#
#  1. La capa adm1 y la municipal NO comparten los nombres —«Bogota
#     Capital District» contra «Bogotá, D.C.», «Quindío» contra
#     «Quindio»— y unir dos fuentes por el nombre es exactamente lo que
#     rompió T0.4a. El código DIVIPOLA de dos dígitos sí determina el
#     departamento uno a uno (33 parejas para 33 departamentos,
#     comprobado abajo), así que la llave es el código.
#
#  2. El capítulo trata de la agregación. Que los 33 departamentos SEAN
#     la agregación de los 1 122 municipios no es un atajo técnico: es
#     la jerarquía que los módulos 8 y 9 recorren, y construirla aquí
#     garantiza que el nivel departamental y el municipal son el mismo
#     territorio y no dos capas que se parecen.
#
# Se contrasta contra la capa oficial por área, que es una comprobación
# que puede fallar.
mun$cod_dep <- substr(mun$divipola, 1, 2)
llave_dep <- unique(data.table(cod_dep = mun$cod_dep, nombre = mun$departamento))
if (nrow(llave_dep) != 33L)
  stop(sprintf("el codigo de departamento no determina el nombre: %d parejas para 33 codigos",
               nrow(llave_dep)))

f_dep <- file.path(CACHE, sprintf("dep_disuelto_%d.rds", nrow(mun)))
if (file.exists(f_dep)) {
  dep <- readRDS(f_dep)
  message("  departamentos disueltos: de la cache")
} else {
  message("  disolviendo municipios en departamentos (~5 s)...")
  dep <- aggregate(mun[, "cod_dep"], by = list(cod_dep = mun$cod_dep), FUN = function(z) z[1])
  dep <- dep[, "cod_dep"]
  saveRDS(dep, f_dep)
}
ancla(nrow(dep), 33, "departamentos derivados de los municipios", tol = 0)
if (any(!st_is_valid(dep))) stop("la disolucion dejo geometrias invalidas")
dep$nombre <- llave_dep$nombre[match(dep$cod_dep, llave_dep$cod_dep)]
if (any(is.na(dep$nombre))) stop("departamento disuelto sin nombre")

# El contraste externo: la capa oficial adm1 tiene que dar la misma área
# nacional salvo astillas de digitalización.
a_oficial <- sum(as.numeric(st_area(st_read(file.path(PROC, "colombia_adm1.gpkg"), quiet = TRUE))))
a_disuelta <- sum(as.numeric(st_area(dep)))
dif_area <- abs(a_disuelta / a_oficial - 1)
if (dif_area > 0.002)
  stop(sprintf("la disolucion se aparta de la capa oficial un %.4f %%", 100 * dif_area))
message(sprintf("  departamentos disueltos: 33, area a %.6f %% de la capa oficial",
                100 * dif_area))

nc <- st_read(system.file("shape/nc.shp", package = "sf"), quiet = TRUE)
ancla(nrow(nc), 100, "condados de sf::nc", tol = 0)

# El grafo de contigüidad tarda ~44 s sobre 1 122 municipios y hace falta
# en dos módulos. Se cachea; la caché lleva el número de rasgos en el
# nombre para que no pueda servirse una caché de otra capa.
f_nb <- file.path(CACHE, sprintf("nb_reina_%d.rds", nrow(mun)))
if (file.exists(f_nb)) {
  nb <- readRDS(f_nb)
  message("  grafo de contiguidad: de la cache")
} else {
  message("  grafo de contiguidad (poly2nb, ~45 s)...")
  nb <- suppressWarnings(poly2nb(mun, queen = TRUE))
  saveRDS(nb, f_nb)
}
if (length(nb) != nrow(mun)) stop("la cache del grafo no corresponde a esta capa")
N_ISLAS <- sum(card(nb) == 0)
ancla(N_ISLAS, 2, "islas del grafo de contiguidad (T0.4a)", tol = 0)

# ---------------------------------------------------------------------
# Los microdatos de Saber 11. Se lee solo lo que hace falta: el archivo
# son 130 MB y leerlo entero cuesta minutos sin necesidad.
# ---------------------------------------------------------------------
message("  microdatos de Saber 11 (130 MB, solo 5 columnas)...")
EDU_MADRE <- c(
  "Ninguno"                              = 0,
  "Primaria incompleta"                  = 1,
  "Primaria completa"                    = 2,
  "Secundaria (Bachillerato) incompleta" = 3,
  "Secundaria (Bachillerato) completa"   = 4,
  "Técnica o tecnológica incompleta"     = 5,
  "Técnica o tecnológica completa"       = 6,
  "Educación profesional incompleta"     = 7,
  "Educación profesional completa"       = 8,
  "Postgrado"                            = 9)

# El periodo del archivo (20224: año 2022) sale del NOMBRE del archivo y viaja al JSON: los títulos de los
# mapas dicen «de 2022» desde `fuente.anio` y no a mano (R2 · V-30). Que sea «calendario A» NO se supone (R4 · A-006): la
# ficha del ICFES no define `periodo`, y la columna `cole_calendario` del archivo dice cuál es el de cada colegio.
PERIODO_S11 <- "20224"
s11 <- data.table::fread(
  sprintf("datos/crudo/saber11_%s.csv", PERIODO_S11), encoding = "UTF-8", showProgress = FALSE,
  select = c("estu_estadoinvestigacion", "cole_cod_mcpio_ubicacion", "cole_calendario",
             "fami_educacionmadre", "fami_estratovivienda", "punt_global"))
s11 <- s11[estu_estadoinvestigacion == "PUBLICAR"]
ancla(nrow(s11), 1065436, "registros publicables de Saber 11 20224 (T0.4)", tol = 0)

# La guarda de codificación de T0.5: si el locale volviera a romperse, las
# cuatro categorías CON TILDE dejarían de emparejar y el 27,7 % de la
# cohorte saldría del cálculo EN SILENCIO. Aquí para.
s11[, edu_madre := unname(EDU_MADRE[fami_educacionmadre])]
cat_con_tilde <- c("Técnica o tecnológica incompleta", "Técnica o tecnológica completa",
                   "Educación profesional incompleta", "Educación profesional completa")
n_tilde <- sum(s11$fami_educacionmadre %chin% cat_con_tilde)
if (n_tilde < 100000L)
  stop(sprintf(paste("CODIFICACION ROTA: solo %d registros emparejan las categorias acentuadas.",
                     "Es el defecto de T0.5 otra vez: el proceso no esta en UTF-8."), n_tilde))
message(sprintf("  categorias acentuadas: %s registros emparejan (la guarda de T0.5)",
                format(n_tilde, big.mark = " ")))

s11[, estrato := suppressWarnings(as.integer(sub("^Estrato ", "", fami_estratovivienda)))]
s11[!fami_estratovivienda %chin% paste("Estrato", 1:6), estrato := NA_integer_]
cod <- suppressWarnings(as.integer(s11$cole_cod_mcpio_ubicacion))
s11[, divipola := ifelse(is.na(cod), NA_character_, sprintf("%05d", cod))]
s11[, punt_global := as.numeric(punt_global)]

# R4 · A-006: cuántos de los publicables estudian en un colegio de calendario A. La prosa del módulo 2 dice «casi
# todos», con este porcentaje, y no «la aplicación de calendario A».
.cal <- table(factor(trimws(ifelse(is.na(s11$cole_calendario), "", s11$cole_calendario)),
                     levels = c("A", "B", "OTRO", "")))
names(.cal) <- c("A", "B", "OTRO", "VACIO")
exige(sum(.cal) == nrow(s11) && .cal[["A"]] > 0.99 * nrow(s11) && .cal[["A"]] < nrow(s11),
      "casi todos los publicables (mas del 99 %) son de colegios de calendario A, y no todos")
D$fuente <- list(
  n_publicable   = nrow(s11),
  calendario     = list(n_A = as.integer(.cal[["A"]]), n_B = as.integer(.cal[["B"]]),
                        n_otro = as.integer(.cal[["OTRO"]]), n_vacio = as.integer(.cal[["VACIO"]]),
                        pct_A = r10(100 * .cal[["A"]] / nrow(s11))),
  n_municipios   = nrow(mun),
  n_departamentos = nrow(dep),
  n_islas_grafo  = N_ISLAS,
  n_acentuados   = n_tilde,
  periodo        = PERIODO_S11, anio = as.integer(substr(PERIODO_S11, 1, 4)))

# R3 · T3.4: la procedencia que el módulo 12 enseña viene de la hoja que escribió quien descargó los datos
# (`datos/procesado/procedencia.json`), y no se vuelve a teclear en el ensamblador. Solo se copian los
# campos que el capítulo usa: quién publica, por qué vía, con qué licencia, el año o el periodo, y el recurso.
.PROC_JSON <- jsonlite::fromJSON(file.path("datos/procesado", "procedencia.json"), simplifyVector = FALSE)
exige(identical(.PROC_JSON$SABER11$periodo, PERIODO_S11) && .PROC_JSON$SABER11$n_registros == nrow(s11),
      "la hoja de procedencia describe el mismo Saber 11 (periodo y registros) que el capitulo usa")
exige(.PROC_JSON$MEN_2024$licencia == "CC BY-SA 4.0" && .PROC_JSON$SABER11$licencia == "CC BY-SA 4.0" &&
        .PROC_JSON$ADM2$licencia == "CC BY 4.0",
      "las licencias de la hoja de procedencia son las que el capitulo declara")
# R3 · V-14 (verificación): el «tipo de unidad» del módulo 11 sale del DIVIPOLA oficial del DANE, y la hoja de procedencia
# JSON no lo trae; la fila 1b de `precalculo/FUENTES.md` sí. Se lee de ahí (regex sobre esa fila) y se comprueba que el guion
# que lo descarga (`llave_divipola.R`) apunta al mismo recurso.
.FUENTES_MD <- readLines("precalculo/FUENTES.md", encoding = "UTF-8", warn = FALSE)
.f1b <- grep("^\\| 1b \\|", .FUENTES_MD, value = TRUE)
exige(length(.f1b) == 1L && grepl("DIVIPOLA oficial", .f1b, fixed = TRUE) && grepl("**DANE**", .f1b, fixed = TRUE) &&
        grepl("`[a-z0-9]{4}-[a-z0-9]{4}`", .f1b) && grepl("CC BY-SA 4.0", .f1b, fixed = TRUE),
      "la fila 1b de FUENTES.md describe el DIVIPOLA oficial del DANE con su recurso y su licencia")
.col_1b <- trimws(strsplit(.f1b, "|", fixed = TRUE)[[1]])
.rec_divipola <- sub("^.*`([a-z0-9]{4}-[a-z0-9]{4})`.*$", "\\1", .col_1b[4])
.lic_divipola <- .col_1b[5]
.ent_divipola <- sub("^\\*\\*([^*]+)\\*\\*.*$", "\\1", .col_1b[4])
exige(any(grepl(.rec_divipola, readLines("precalculo/llave_divipola.R", warn = FALSE), fixed = TRUE)),
      "llave_divipola.R descarga el mismo recurso que FUENTES.md declara para el DIVIPOLA")
D$fuente$procedencia <- list(
  men     = list(anio = .PROC_JSON$MEN_2024$anio, licencia = .PROC_JSON$MEN_2024$licencia,
                 recurso = sub("^.*/d/", "", .PROC_JSON$MEN_2024$fuente_url),
                 redistribuidor = .PROC_JSON$MEN_2024$redistribuidor, n = .PROC_JSON$MEN_2024$n),
  saber11 = list(periodo = .PROC_JSON$SABER11$periodo, licencia = .PROC_JSON$SABER11$licencia,
                 recurso = .PROC_JSON$SABER11$recurso, redistribuidor = .PROC_JSON$SABER11$redistribuidor,
                 n = .PROC_JSON$SABER11$n_registros),
  adm2    = list(licencia = .PROC_JSON$ADM2$licencia, redistribuidor = .PROC_JSON$ADM2$redistribuidor,
                 n = .PROC_JSON$ADM2$n, descargado = .PROC_JSON$ADM2$descargado),
  divipola = list(recurso = .rec_divipola, licencia = .lic_divipola, fuente = .ent_divipola,
                  portal = sub("^.*, ([a-z.]+)\\)$", "\\1", .col_1b[4])))

# =====================================================================
# A. MÓDULO 1 — Del dato al mapa
#
# La idea: un coropleto no es una foto del dato, es el resultado de una
# cadena de decisiones. La pregunta que se contesta con números es
# ¿cuántos mapas DISTINTOS admite el mismo dato?
# =====================================================================
message("A. modulo 1 - del dato al mapa")

ESQUEMAS <- c("equal", "quantile", "fisher", "sd", "headtails")
ESQ_ES <- c(equal = "Intervalos iguales", quantile = "Cuantiles",
            fisher = "Fisher-Jenks", sd = "Desviación estándar",
            headtails = "Head/tails")
# Los que se COMPARAN clase a clase. Comparar «la clase 2» de dos mapas solo
# dice algo si los dos reparten el dato en el mismo número de clases, y
# Head/tails no deja elegirlo: sobre la deserción sale con 2 pida uno las
# que pida. Hasta el 2026-12-14 entraba en la matriz del módulo 4, que por
# eso ponía 0 municipios en su «clase más alta» (contaba la clase 5 de un
# esquema de dos) y sacaba de él los dos pares extremos. Ahora se enseña
# aparte, y `clases_k()` para el guion si un esquema comparado no entrega k.
ESQ_K <- setdiff(ESQUEMAS, "headtails")
clases_k <- function(x, k, e) {
  cl <- geo_cortes(x, k, e)
  if (cl$n_clases != k || length(unique(cl$clase[!is.na(cl$clase)])) != k)
    stop(sprintf("modulo 4: «%s» entra en la comparacion con k = %d y entrega %d clases", e, k, cl$n_clases))
  cl
}

des <- mun$desercion
ok_des <- is.finite(des)
message(sprintf("  desercion: %d municipios con dato de %d", sum(ok_des), length(des)))

# ¿Cuántas particiones DISTINTAS produce el mismo dato? Se cuenta la
# firma de la asignación de clase, no los cortes: dos esquemas que
# imprimen cortes distintos pero clasifican igual dan EL MISMO mapa
# (es exactamente el falso negativo del anexo A.2 con Fisher-Jenks).
KS <- 3:9
firmas <- list(); rejilla <- list()
for (e in ESQUEMAS) for (k in KS) {
  cl <- try(geo_cortes(des[ok_des], n = k, estilo = e), silent = TRUE)
  if (inherits(cl, "try-error")) next
  fir <- paste(cl$clase, collapse = ",")
  firmas[[length(firmas) + 1L]] <- fir
  rejilla[[length(rejilla) + 1L]] <- list(
    esquema = e, k = k, n_clases = cl$n_clases,
    n_clases_usadas = length(unique(cl$clase)), tam = as.integer(cl$tam))
}
n_config  <- length(firmas)
n_mapas_distintos <- length(unique(unlist(firmas)))

# k ES LO QUE SE PIDE, NO LO QUE SALE. Hasta el 2026-10-27 aquí se contaban
# «clases vacías» comparando las clases USADAS con k, y salían 7: las siete
# de Head/tails. Ninguna tenía una clase vacía. Head/tails sale con 2 clases
# pida uno las que pida —se detiene por su propia regla— y `geo_cortes`
# rellenaba con ceros hasta k; el simulador del módulo 1 pintaba esos ceros.
# Lo que de verdad pasa es más incómodo: en dos de los cinco esquemas k no
# se respeta, y nada avisa. Se publican las dos cosas por separado: las
# configuraciones que salen con otro número de clases que el pedido, y las
# que dejan de verdad una clase sin municipios (un cero entre las que salen).
otro_k <- Filter(function(r) r$n_clases != r$k, rejilla)
vacias <- Filter(function(r) any(r$tam == 0L), rejilla)
if (any(vapply(rejilla, function(r) sum(r$tam) != sum(ok_des), logical(1))))
  stop("una configuración del módulo 1 no reparte todos los municipios con dato entre sus clases")
k_no <- lapply(unique(vapply(otro_k, `[[`, "", "esquema")), function(e) {
  rr <- Filter(function(r) r$esquema == e, otro_k)
  # I(): un vector de un solo elemento (Head/tails sale siempre con 2) tiene
  # que seguir siendo un ARRAY en el JSON, no un número suelto.
  list(esquema = e, etiqueta = unname(ESQ_ES[e]),
       ks = I(vapply(rr, `[[`, 0L, "k")), n_clases = I(vapply(rr, `[[`, 0L, "n_clases")),
       salen = I(sort(unique(vapply(Filter(function(r) r$esquema == e, rejilla),
                                    `[[`, 0L, "n_clases")))))
})

# De dónde salen los duplicados: cuántas particiones distintas da cada
# esquema con las siete k. Los que respetan k dan una por k; los otros dos,
# no, y ahí están TODAS las repeticiones.
esq_rej <- vapply(rejilla, `[[`, "", "esquema")
dist_esq <- vapply(ESQUEMAS, function(e) length(unique(unlist(firmas[esq_rej == e]))), 0L)
respetan <- setdiff(ESQUEMAS, vapply(k_no, `[[`, "", "esquema"))
exige(all(dist_esq[respetan] == length(KS)) && sum(dist_esq) == n_mapas_distintos,
      "los esquemas que respetan k dan un mapa distinto por cada k, y nadie mas repite")
# R5 · T5.1 (2026-12-27): una pregunta del quiz dice que Head/tails da el MISMO mapa se pida la k que se pida.
exige(dist_esq[["headtails"]] == 1L, "Head/tails da una sola particion con todas las k que se piden")

D$m1 <- list(
  n_con_dato = sum(ok_des),
  distintos_por_esquema = lapply(ESQUEMAS, function(e)
    list(esquema = e, etiqueta = unname(ESQ_ES[e]), n_distintos = unname(dist_esq[e]))),
  n_distintos_respetan_k = sum(dist_esq[respetan]),
  n_config_respetan_k = length(respetan) * length(KS),
  n_configuraciones = n_config,
  n_mapas_distintos = n_mapas_distintos,
  pct_distintos = r10(100 * n_mapas_distintos / n_config),
  ks = as.integer(range(KS)),
  n_esquemas = length(ESQUEMAS),
  n_k_no_respetado = length(otro_k),
  k_no_respetado = k_no,
  n_con_clase_vacia = length(vacias),
  # Las 35 configuraciones, para que el simulador del módulo 1 deje elegir
  # esquema Y k, como dicen su título y su pie. Cada una con las clases que
  # SALEN y cuántos municipios caen en cada una.
  rejilla = lapply(rejilla, function(r)
    list(esquema = r$esquema, k = r$k, n_clases = r$n_clases, tam = I(r$tam))),
  desercion = list(
    media = r10(mean(des[ok_des])), sd = r10(sd(des[ok_des])),
    min = r10(min(des[ok_des])), max = r10(max(des[ok_des])),
    mediana = r10(median(des[ok_des]))))
message(sprintf("  %d configuraciones -> %d mapas distintos (%.2f %%); %d con otro numero de clases que k; %d con clase vacia",
                n_config, n_mapas_distintos, D$m1$pct_distintos, length(otro_k), length(vacias)))

# =====================================================================
# B. MÓDULO 2 — Normalizar o mentir
#
# El mapa de conteos es el mapa de la población. Se demuestra con el
# número de estudiantes de Saber 11 por municipio (conteo) frente al
# puntaje medio (tasa): dos mapas del mismo dato que ordenan el país de
# formas que casi no se solapan.
# =====================================================================
message("B. modulo 2 - normalizar o mentir")

agr <- s11[!is.na(divipola) & !is.na(punt_global),
           .(n = .N, punt = mean(punt_global)), by = divipola]
mm <- merge(data.table(divipola = mun$divipola, municipio = mun$municipio,
                       depto = mun$departamento),
            agr, by = "divipola", all.x = TRUE)
mm <- mm[!is.na(n)]

r_pearson  <- cor(mm$n, mm$punt)
r_spearman <- cor(mm$n, mm$punt, method = "spearman")

top_n    <- mm[order(-n)][1:20]
top_punt <- mm[order(-punt)][1:20]
solape20 <- length(intersect(top_n$divipola, top_punt$divipola))

# LOS EXTREMOS Y EL TAMAÑO (2026-12-14). El capítulo decía que «los extremos
# del mapa de tasas los ocupan unidades con muy pocos datos». Sobre este
# dato es falso en el extremo alto y solo en parte cierto en el bajo. Se
# mide lo que pasa: quién ocupa los veinte primeros y los veinte últimos,
# cuánto se dispersa el puntaje medio según el tamaño del municipio, y qué
# parte de esa dispersión puede poner el muestreo: la sd de los estudiantes
# dentro de los municipios DE ESE QUINTO entre la raíz de n. Con una sola sd
# para todo el país —la ponen los municipios grandes, que dispersan más— el
# error del quinto pequeño salía inflado (6.5 puntos en vez de 5.5).
POCOS <- 50L
extremo <- function(d) list(n_mediana = r10(median(d$n)), n_pocos = sum(d$n < POCOS),
                            n_min = min(d$n), n_max = max(d$n))
mm[s11[!is.na(divipola) & !is.na(punt_global), .(s = sd(punt_global)), by = divipola],
   sd_in := i.s, on = "divipola"]
mm[, quintil := findInterval(frank(n, ties.method = "first"), 1 + (1:4) * .N / 5) + 1L]
por_quintil <- mm[order(quintil), .(n_municipios = .N, n_min = min(n), n_max = max(n),
                                    n_mediana = as.numeric(median(n)), sd = sd(punt),
                                    sd_dentro = sqrt(sum((n - 1) * sd_in^2, na.rm = TRUE) / sum(n - 1)),
                                    inv_n = mean(1 / n)), by = quintil]
por_quintil[, ee := sd_dentro * sqrt(inv_n)]
# Los veinte de puntaje más bajo tampoco están ahí por el ruido: el error de
# muestreo de cada uno, con su propia sd, es una fracción de lo que les falta.
ult_punt <- mm[order(punt)][1:20]
ult_ee <- ult_punt$sd_in / sqrt(ult_punt$n)
ult_dep <- sort(table(ult_punt$depto), decreasing = TRUE)
bajos_ruido <- list(
  media = r10(mean(ult_punt$punt)), media_municipios = r10(mean(mm$punt)),
  distancia = r10(mean(mm$punt) - mean(ult_punt$punt)),
  distancia_min = r10(mean(mm$punt) - max(ult_punt$punt)),
  ee_max = r10(max(ult_ee)), depto = names(ult_dep)[1], n_depto = as.integer(ult_dep[1]))
exige(!anyNA(ult_ee) && bajos_ruido$distancia_min > 4 * max(ult_ee),
      "a los 20 puntajes mas bajos no los pone ahi el ruido de muestreo")
exige(median(top_punt$n) > 2 * median(mm$n) && sum(top_punt$n < POCOS) <= 2,
      "los 20 puntajes medios mas altos son de municipios grandes, no diminutos")
exige(median(ult_punt$n) < median(mm$n) && sum(ult_punt$n < POCOS) > sum(top_punt$n < POCOS),
      "los 20 mas bajos si tienden a ser pequenos")
exige(max(por_quintil$sd) / min(por_quintil$sd) < 1.15,
      "la dispersion del puntaje medio no crece en los municipios pequenos")
rho_p <- cor.test(mm$n, mm$punt, method = "spearman", exact = FALSE)$p.value
exige(rho_p > 0.05, "el signo de la rho de Spearman no se distingue de cero")

# EL EMBUDO (R2 · T2.3, 2026-12-17). El puntaje medio de cada municipio contra
# el número de sus estudiantes, con la banda que el solo muestreo deja en torno
# a la media de TODOS los estudiantes: centro ± 2 · sd / raíz(n). La sd es la de
# cada quinto de tamaño (`sd_dentro`, la de R1), no una sd única: la pone el
# municipio grande y inflaba el error de los pequeños. Dentro de un quinto la
# banda es continua; entre quintos da un salto, y el pie lo dice. El centro es
# la media de los estudiantes y no la de los municipios: bajo «todos los
# municipios valen igual» es la que el muestreo estrecha hacia sí.
EMBUDO_PUNTOS <- 24L
centro_emb <- sum(mm$n * mm$punt) / sum(mm$n)
banda_emb <- lapply(seq_len(nrow(por_quintil)), function(i) {
  q <- por_quintil[i]
  n_q <- unique(round(exp(seq(log(q$n_min), log(q$n_max), length.out = EMBUDO_PUNTOS))))
  list(quintil = q$quintil, n = as.integer(n_q), sd_dentro = r10(q$sd_dentro),
       lo = r10(centro_emb - 2 * q$sd_dentro / sqrt(n_q)),
       hi = r10(centro_emb + 2 * q$sd_dentro / sqrt(n_q)))
})
mm[por_quintil, sd_q := i.sd_dentro, on = "quintil"]
mm[, z_emb := (punt - centro_emb) / (sd_q / sqrt(n))]
mm[, fuera := fcase(z_emb > 2, "arriba", z_emb < -2, "abajo", default = "dentro")]
embudo <- list(
  centro = r10(centro_emb), n_puntos_banda = EMBUDO_PUNTOS,
  n = as.integer(mm$n), punt = round(mm$punt, 3),
  banda = banda_emb,
  # Los diez puntajes medios más altos y los diez más bajos, nombrados.
  extremos = lapply(c(seq_len(10), -seq_len(10)), function(k) {
    i <- if (k > 0) order(-mm$punt)[k] else order(mm$punt)[-k]
    list(municipio = con_tilde(mm$municipio[i]), depto = mm$depto[i], n = as.integer(mm$n[i]),
         punt = round(mm$punt[i], 3), lado = if (k > 0) "alto" else "bajo")
  }),
  fuera_n = list(arriba = sum(mm$fuera == "arriba"), abajo = sum(mm$fuera == "abajo"),
                 dentro = sum(mm$fuera == "dentro")),
  fuera_total = sum(mm$fuera != "dentro"),
  fuera_pct = r10(100 * mean(mm$fuera != "dentro")),
  fuera_pct_por_quintil = vapply(sort(unique(mm$quintil)), function(q)
    r10(100 * mean(mm$fuera[mm$quintil == q] != "dentro")), 0))
# Lo que el pie va a decir: el muestreo solo no explica la dispersión (mucho más
# del 5 % cae fuera de la banda), y fuera hay municipios por los dos lados.
exige(embudo$fuera_pct > 20 && embudo$fuera_n$arriba > 0 && embudo$fuera_n$abajo > 0,
      "mucho mas del 5 % de los municipios cae fuera de la banda del embudo, por los dos lados")
# Y lo contrario de lo que el embudo da a entender (R2 · V-01, 2026-12-17): LOS PUNTOS NO SE CIERRAN hacia la
# derecha. Lo que se cierra son las dos líneas, porque el error de muestreo baja con la raíz de n; la desviación
# del puntaje medio de cada quinto de tamaño casi no cambia (el quinto de los pequeños y el de los grandes
# difieren menos del 15 %), mientras que el error de muestreo del quinto de los pequeños es más de cuatro veces
# el del de los grandes. Si el dato dejara de ser así, la descripción del gráfico («los puntos no forman un
# embudo») sería falsa y esto para el guion.
exige(max(por_quintil$sd) < 1.15 * min(por_quintil$sd) && por_quintil$ee[1] > 4 * por_quintil$ee[nrow(por_quintil)] &&
        embudo$fuera_pct_por_quintil[1] < embudo$fuera_pct_por_quintil[nrow(por_quintil)],
      "los puntos del embudo no se cierran hacia la derecha: es la banda la que se cierra")
message(sprintf("  embudo: %.1f %% de los municipios fuera de centro +- 2 sd/raiz(n) (%d arriba, %d abajo)",
                embudo$fuera_pct, embudo$fuera_n$arriba, embudo$fuera_n$abajo))

D$m2 <- list(
  n_municipios = nrow(mm),
  embudo = embudo,
  tamano = list(
    pocos = POCOS, n_mediana = r10(median(mm$n)),
    altos = extremo(top_punt), bajos = extremo(ult_punt),
    bajos_ruido = bajos_ruido,
    quintiles = lapply(seq_len(nrow(por_quintil)), function(i) with(por_quintil[i], list(
      n_municipios = n_municipios, n_min = n_min, n_max = n_max, n_mediana = r10(n_mediana),
      sd = r10(sd), sd_dentro = r10(sd_dentro), ee = r10(ee), pct_muestreo = r10(100 * ee^2 / sd^2))))),
  rho_p = r10(rho_p),
  n_estudiantes = sum(mm$n),
  r_conteo_tasa = r10(r_pearson),
  rho_conteo_tasa = r10(r_spearman),
  solape_top20 = solape20,
  top10_conteo = lapply(seq_len(10), function(i)
    list(municipio = con_tilde(top_n$municipio[i]), depto = top_n$depto[i],
         n = top_n$n[i], punt = r10(top_n$punt[i]),
         rango_por_punt = which(order(-mm$punt) == which(mm$divipola == top_n$divipola[i])))),
  top10_tasa = lapply(seq_len(10), function(i)
    list(municipio = con_tilde(top_punt$municipio[i]), depto = top_punt$depto[i],
         n = top_punt$n[i], punt = r10(top_punt$punt[i]))),
  # La cifra que cierra el módulo: qué fracción de los estudiantes vive
  # en los 10 municipios que el mapa de conteos pinta más oscuros.
  pct_estudiantes_top10 = r10(100 * sum(top_n$n[1:10]) / sum(mm$n)),
  pct_municipios_top10  = r10(100 * 10 / nrow(mm)))
message(sprintf("  r(conteo, tasa) = %+.5f  rho = %+.5f  ·  solape del top-20: %d de 20",
                r_pearson, r_spearman, solape20))
message(sprintf("  los 10 municipios mas oscuros del mapa de conteos son el %.5f %% de los municipios y el %.5f %% de los estudiantes",
                D$m2$pct_municipios_top10, D$m2$pct_estudiantes_top10))

# =====================================================================
# C. MÓDULO 3 — Esquemas de clasificación
#
# Las definiciones, sobre el dato canónico donde vive el hallazgo A.2:
# `nc` y su SID74. Aquí se calcula el lado de R; el auditor recalcula el
# de Python con mapclassify y la discrepancia queda DECLARADA.
# =====================================================================
message("C. modulo 3 - esquemas de clasificacion")

sid <- nc$SID74
cl_nc <- lapply(ESQUEMAS, function(e) {
  cl <- geo_cortes(sid, n = 5, estilo = e)
  list(esquema = e, etiqueta = unname(ESQ_ES[e]),
       cortes = r10(cl$cortes), tam = as.integer(cl$tam),
       n_usadas = length(unique(cl$clase)))
})
names(cl_nc) <- ESQUEMAS

# R4 · A-011 (y B1 de la verificación general): «Fisher-Jenks minimiza la varianza dentro de las clases» no está en la
# ayuda de classInt (que solo atribuye el estilo a Fisher, 1958); es la propiedad del algoritmo, y aquí se COMPRUEBA
# contra el óptimo exacto, no contra otros esquemas: programación dinámica sobre los valores ordenados (Fisher, 1958, es
# esa misma idea), sin cortar entre valores iguales, que la clasificación por cortes no puede separar. Si `fisher` se
# sustituyera por el `jenks` voraz de classInt, que no es óptimo, la igualdad con este óptimo fallaría.
ss_dentro <- function(x, cl) sum(tapply(x, cl, function(v) sum((v - mean(v))^2)))
ss_optimo <- function(x, k) {
  x <- sort(x - mean(x)); n <- length(x)
  s1 <- c(0, cumsum(x)); s2 <- c(0, cumsum(x^2))
  coste <- function(i, j) (s2[j + 1L] - s2[i]) - (s1[j + 1L] - s1[i])^2 / (j - i + 1L)   # suma de cuadrados de x[i..j]
  puede <- c(x[-n] < x[-1L], TRUE)                                    # solo se corta entre dos valores distintos
  D <- matrix(Inf, k, n)
  D[1L, puede] <- coste(1L, seq_len(n)[puede])
  for (q in 2:k) for (j in which(puede)) if (j >= q) {
    i <- q:j
    D[q, j] <- min(D[q - 1L, i - 1L] + coste(i, j))
  }
  D[k, n]
}
# Comprobación del propio óptimo: con k = 2 sobre valores sueltos se puede hallar por fuerza bruta.
.bruto <- function(x) { x <- sort(x); n <- length(x)
  min(vapply(which(x[-n] < x[-1L]), function(i) ss_dentro(x, rep(1:2, c(i, n - i))), 0)) }
exige(abs(ss_optimo(sid[1:25], 2L) - .bruto(sid[1:25])) < 1e-9 && abs(ss_optimo(sid[26:100], 2L) - .bruto(sid[26:100])) < 1e-9 &&
        abs(ss_optimo(rep(c(1, 5, 9), each = 4), 2L) - 32) < 1e-9,
      "la programacion dinamica del optimo coincide con la fuerza bruta (k = 2) y respeta los empates")
.cl_fj_sid <- geo_cortes(sid, n = 5, estilo = "fisher")$clase
.ss_opt_sid <- ss_optimo(sid, 5L)
exige(length(unique(.cl_fj_sid)) == 5L && abs(ss_dentro(sid, .cl_fj_sid) - .ss_opt_sid) <= 1e-9 * .ss_opt_sid,
      "sobre SID74, Fisher-Jenks deja la menor suma de cuadrados dentro de las clases que admite ninguna particion en cinco")

# El corazón de A.2: los EMPATES justo en los cortes de cuantiles. Es la
# causa de que R y Python clasifiquen distinto, y se cuenta, no se deduce.
cortes_q <- geo_cortes(sid, n = 5, estilo = "quantile")$cortes
empates <- lapply(cortes_q[-c(1, length(cortes_q))], function(c0)
  list(corte = r10(c0), n_iguales = sum(sid == c0)))
n_empatados <- sum(vapply(empates, function(e) e$n_iguales, integer(1)))

# EL LADO CERRADO, EJECUTADO. `[a, b)` es el valor por defecto de classInt,
# no una propiedad de R: ggplot2, que también es R, cierra por la derecha.
# Se prueba con un valor que cae justo en el corte.
lado <- function(sube) if (sube) "[a, b)" else "(a, b]"
ci_2 <- function(...) classInt::findCols(classInt::classIntervals(
  c(1, 2, 2, 3), n = 2, style = "fixed", fixedBreaks = c(1, 2, 3), ...))[2]
cierra_classint <- lado(ci_2() == 2L)
gg_t <- data.frame(x = 1:3, y = 1, z = 1:3)
gg_b <- ggplot2::ggplot_build(ggplot2::ggplot(gg_t, ggplot2::aes(x, y, fill = z)) + ggplot2::geom_tile() +
                                ggplot2::scale_fill_fermenter(breaks = 2, limits = c(1, 3)))$data[[1]]$fill
exige(gg_b[1] != gg_b[3], "scale_fill_fermenter separa las dos clases de la prueba")
cierra_ggplot2 <- lado(gg_b[2] == gg_b[3])
cierra_tmap <- lado(formals(tmap::tm_scale_intervals)$interval.closure == "left")
exige(cierra_classint == "[a, b)" && cierra_tmap == "[a, b)" && cierra_ggplot2 == "(a, b]",
      "classInt y tmap cierran por la izquierda y ggplot2 por la derecha")
# Con el otro lado, classInt reparte los condados como mapclassify: la
# discrepancia de los cuantiles es SOLO el lado del intervalo.
tam_der <- function(x, e, k = 5) as.integer(table(factor(classInt::findCols(
  classInt::classIntervals(x, n = k, style = e, intervalClosure = "right")), levels = seq_len(k))))

# OTRO ALGORITMO. En desviación estándar y en Head/tails lo que cambia entre
# classInt y mapclassify no es el lado, es la regla. Aquí se escribe la de
# mapclassify (cortes en media -2, -1, +1 y +2 desviaciones; partir por la
# media mientras queden valores distintos) y `audita_cap3.py` la confronta
# con el paquete: si no dieran lo mismo, el auditor cae.
des_v <- des[ok_des]
std_mean <- function(x) as.integer(table(cut(x, c(-Inf, mean(x) + c(-2, -1, 1, 2) * sd(x), Inf))))
ht_entero <- function(x) {
  cortes <- numeric(0); h <- x
  while (length(unique(h)) > 1L) { cortes <- c(cortes, mean(h)); h <- h[h > mean(h)] }
  as.integer(table(cut(x, c(-Inf, cortes, Inf))))
}
ht_ci <- function(x, ...) length(classInt::classIntervals(x, style = "headtails", ...)$brks) - 1L
exige(ht_ci(des_v) == 2L && ht_ci(des_v, thr = 1) == length(ht_entero(des_v)) &&
        ht_ci(sid, thr = 1) == length(ht_entero(sid)),
      "lo que detiene a Head/tails en classInt es su umbral: sin el, da las clases de la regla entera")
# R4 · B2: el umbral de Head/tails NO se teclea. classInt lo fija como valor por omisión DENTRO de `classIntervals`
# (`thr <- ifelse(is.null(dots$thr), 0.4, dots$thr)`; no es un argumento formal), y de ahí se lee. Además se comprueba
# por comportamiento que ese valor cae donde la prosa lo necesita: entre la primera cabeza de SID74 y la de la deserción.
.cuerpo_ci <- paste(deparse(body(classInt::classIntervals)), collapse = "\n")
.m_thr <- regmatches(.cuerpo_ci, regexec("thr <- ifelse\\(is\\.null\\(dots\\$thr\\), ([0-9.]+), dots\\$thr\\)", .cuerpo_ci))[[1]]
exige(length(.m_thr) == 2L, "el umbral por omision de Head/tails se puede leer del cuerpo de classIntervals")
UMBRAL_HT <- as.numeric(.m_thr[2])
.cab_sid <- mean(sid > mean(sid)); .cab_des <- mean(des_v > mean(des_v))
exige(UMBRAL_HT > .cab_sid && UMBRAL_HT < .cab_des &&
        ht_ci(sid, thr = UMBRAL_HT) == ht_ci(sid) && ht_ci(des_v, thr = UMBRAL_HT) == ht_ci(des_v) &&
        ht_ci(sid, thr = .cab_sid - 0.01) != ht_ci(sid) && ht_ci(des_v, thr = .cab_des + 0.01) != ht_ci(des_v),
      "el umbral por omision de Head/tails es el que lee R, y queda entre la primera cabeza de SID74 y la de la desercion")
# Los PASOS de Head/tails, para la prosa del módulo 3: en cada uno se parte por la media y la cabeza se mide contra
# lo que se acaba de partir (`ntot <- length(head)` en classInt), no contra los datos enteros. Se reproduce el bucle de
# classInt y se exige que dé sus mismos cortes.
ht_pasos <- function(x, thr) {
  h <- x; cortes <- min(x); pasos <- list()
  for (i in 1:100) {
    mu <- mean(h); nt <- length(h); h <- h[h > mu]; cortes <- c(cortes, mu)
    pasos[[i]] <- list(corte = r10(mu), parte = nt, cabeza = length(h), pct = r10(100 * length(h) / nt))
    if (!(length(h) / nt <= thr && length(h) > 1L)) break
  }
  list(pasos = pasos, brks = sort(unique(c(cortes, max(x)))))
}
.pa_sid <- ht_pasos(sid, UMBRAL_HT); .pa_des <- ht_pasos(des_v, UMBRAL_HT)
exige(isTRUE(all.equal(.pa_sid$brks, classInt::classIntervals(sid, style = "headtails")$brks, tolerance = 1e-9)) &&
        isTRUE(all.equal(.pa_des$brks, classInt::classIntervals(des_v, style = "headtails")$brks, tolerance = 1e-9)) &&
        length(.pa_des$pasos) == 1L && .pa_sid$pasos[[1]]$parte == length(sid) &&
        all(vapply(.pa_sid$pasos[-length(.pa_sid$pasos)], function(p) p$pct <= 100 * UMBRAL_HT, TRUE)) &&
        .pa_sid$pasos[[length(.pa_sid$pasos)]]$pct > 100 * UMBRAL_HT,
      "los pasos de Head/tails que cuenta la prosa reproducen los cortes de classInt: SID74 se detiene en el ultimo, la desercion en el primero")
# El ancho de las clases de «sd», en desviaciones: lo elige pretty().
ancho_sd <- function(x, k) {
  b <- classInt::classIntervals(x, n = k, style = "sd")$brks
  a <- unique(round(diff((b - mean(x)) / sd(x)), 6)); if (length(a) != 1L) stop("clases de sd de ancho desigual")
  a
}
ancho_des <- vapply(KS, function(k) ancho_sd(des_v, k), 0)
exige(all(ancho_des[KS <= 5] == 2) && all(ancho_des[KS >= 6] == 1) && ancho_sd(sid, 5) == 1,
      "las clases de «sd» miden 2 desviaciones con k hasta 5 y 1 desde 6 (desercion), y 1 sobre SID74")
ht_cl <- geo_cortes(des_v, 5, "headtails"); sd_cl <- geo_cortes(des_v, 5, "sd")
# «La función no avisa» (módulo 1): ni cuando salen 9 clases pidiendo 6 ni
# cuando salen 2 pidiendo 5.
for (par in list(list("sd", 6), list("headtails", 5))) {
  z <- captura(classInt::classIntervals(des_v, n = par[[2]], style = par[[1]]))
  exige(length(z$valor$brks) - 1 != par[[2]] && !length(z$avisos) && !length(z$mensajes),
        sprintf("classInt no avisa de que con %s no salen las k = %d clases pedidas", par[[1]], par[[2]]))
}
exige(identical(ht_cl$clase == 1L, sd_cl$clase == 1L) && sum(des_v > mean(des_v)) == ht_cl$tam[2],
      "la clase alta de Head/tails es «por encima de la media», y su baja, la primera de «sd»")
programas <- list(
  cierre = list(classInt = cierra_classint, tmap = cierra_tmap, ggplot2 = cierra_ggplot2,
                mapclassify = "(a, b]"),
  cuantiles_derecha = list(sid = I(tam_der(sid, "quantile")), desercion = I(tam_der(des_v, "quantile"))),
  desv = list(classint_desercion = I(sd_cl$tam), mapclassify_desercion = I(std_mean(des_v)),
              mapclassify_sid = I(std_mean(sid)),
              ancho_k5 = ancho_sd(des_v, 5), ancho_k6 = ancho_sd(des_v, 6), ancho_sid = ancho_sd(sid, 5)),
  headtails = list(umbral_pct = r10(100 * UMBRAL_HT), pasos_sid = .pa_sid$pasos,
                   cabeza_pct_desercion = r10(100 * mean(des_v > mean(des_v))),
                   cabeza_pct_sid = r10(100 * mean(sid > mean(sid))),
                   classint_desercion = I(ht_cl$tam), mapclassify_desercion = I(ht_entero(des_v)),
                   classint_sid = I(geo_cortes(sid, 5, "headtails")$tam), mapclassify_sid = I(ht_entero(sid))))
exige(programas$headtails$cabeza_pct_desercion > programas$headtails$umbral_pct &&
        programas$headtails$cabeza_pct_sid < programas$headtails$umbral_pct,
      "la cabeza de la desercion pasa del umbral de Head/tails y la de SID74 no")

# LA PARTICIÓN DE PYTHON, DIBUJADA (R2 · C3-06, 2026-12-17). El recuadro del
# módulo dice «dos mapas visiblemente distintos del mismo dato» y hasta ahora
# solo uno se veía. mapclassify cierra por la derecha, y classInt lo hace con
# `intervalClosure = "right"`: la partición de Python sale de R, y `audita_cap3.py`
# la recalcula con mapclassify. Cada condado empatado justo en un corte cambia de
# clase; los demás, no.
clases_q <- function(v, cierre) as.integer(classInt::findCols(classInt::classIntervals(
  v, n = 5, style = "quantile", intervalClosure = cierre)))
cl_q_izq <- clases_q(sid, "left"); cl_q_der <- clases_q(sid, "right")
exige(identical(as.integer(table(factor(cl_q_der, 1:5))), as.integer(programas$cuantiles_derecha$sid)),
      "la particion de Python que se dibuja es la de las cuentas del bloque de codigo")
exige(sum(cl_q_izq != cl_q_der) == n_empatados && all(cl_q_izq[cl_q_izq != cl_q_der] ==
        cl_q_der[cl_q_izq != cl_q_der] + 1L) && all(sid[cl_q_izq != cl_q_der] %in% cortes_q),
      "los condados que cambian entre R y Python son los empatados en un corte, y R los sube una clase")
# EL DATO DEL MAPA (C3-07). Con la tasa por mil nacimientos SID74/BIR74 no hay un
# solo empate en los cortes y las dos convenciones dan la misma partición: el
# recuadro de R contra Python vive de los EMPATES del conteo, así que el conteo
# se queda como dato del módulo y la tasa tiene su propio mapa.
tasa_nc <- nc$SID74 / nc$BIR74 * 1000
cortes_t <- geo_cortes(tasa_nc, n = 5, estilo = "quantile")$cortes
cl_t_izq <- clases_q(tasa_nc, "left"); cl_t_der <- clases_q(tasa_nc, "right")
n_emp_t <- sum(vapply(cortes_t[-c(1, length(cortes_t))], function(c0) sum(tasa_nc == c0), integer(1)))
exige(n_emp_t == 0L && identical(cl_t_izq, cl_t_der),
      "con la tasa SID74/BIR74 ningun condado empata en un corte y R y Python dan la misma particion")
exige(cor(sid, nc$BIR74, method = "spearman") > 0.8,
      "el conteo de SID74 sigue a los nacimientos (rho de Spearman por encima de 0.8)")
mayor_nac <- nc$NAME[which.max(nc$BIR74)]
exige(identical(nc$NAME[which.max(sid)], mayor_nac),
      "el condado con mas muertes subitas es el de mas nacimientos")
tasa_nc_info <- list(
  n_empatados = n_emp_t, cortes = r10(cortes_t), tam = as.integer(table(factor(cl_t_izq, 1:5))),
  n_cambian = sum(cl_t_izq != cl_t_der), min = r10(min(tasa_nc)), max = r10(max(tasa_nc)))

D$m3 <- list(
  programas = programas,
  python = list(
    tam = as.integer(table(factor(cl_q_der, 1:5))), tam_r = as.integer(table(factor(cl_q_izq, 1:5))),
    n_cambian = sum(cl_q_izq != cl_q_der), n_iguales = sum(cl_q_izq == cl_q_der),
    cambian_por_corte = lapply(seq_along(cortes_q[-c(1, length(cortes_q))]), function(j) {
      c0 <- cortes_q[-c(1, length(cortes_q))][j]
      list(corte = r10(c0), n = sum(sid == c0), de_clase_r = j + 1L, a_clase_python = j)
    })),
  tasa = tasa_nc_info,
  condado_mayor = list(nombre = mayor_nac, sid = max(sid), nacimientos = nc$BIR74[which.max(nc$BIR74)],
                       rho_sid_nacimientos = r10(cor(sid, nc$BIR74, method = "spearman"))),
  dato = "sf::nc, SID74 (muertes subitas de lactantes, 1974-78)",
  n = nrow(nc), k = 5L,
  esquemas = unname(cl_nc),
  cortes_cuantiles = r10(cortes_q),
  empates_en_cortes = empates,
  n_empatados = n_empatados,
  # La convención, dicha en voz alta: classInt cierra por la izquierda. La de
  # R se mide arriba; la de Python la mide el auditor contra mapclassify.
  convenio_r = cierra_classint, convenio_python = "(a, b]",
  sid_resumen = list(min = min(sid), max = max(sid), media = r10(mean(sid)),
                     n_ceros = sum(sid == 0)))
message(sprintf("  SID74: %d condados empatados justo en los cortes de cuantiles", n_empatados))
for (e in ESQUEMAS)
  message(sprintf("    %-20s tam = %s", ESQ_ES[e], paste(cl_nc[[e]]$tam, collapse = "/")))

# =====================================================================
# D. MÓDULO 4 — El mismo dato, cinco mapas
#
# El simulador estrella. Sobre la deserción municipal, con k = 5: cuántos
# municipios cambian de clase al cambiar de esquema, para las seis parejas
# de los cuatro esquemas que entregan las cinco clases. Head/tails, aparte.
# =====================================================================
message("D. modulo 4 - el mismo dato, cinco mapas")

clases5 <- sapply(ESQ_K, function(e) clases_k(des[ok_des], 5, e)$clase)
colnames(clases5) <- ESQ_K
# R4 · A-011 y B1, con la deserción: lo mismo que arriba, contra el óptimo exacto de cinco clases.
.ss_opt_des <- ss_optimo(des[ok_des], 5L)
exige(length(unique(clases5[, "fisher"])) == 5L &&
        abs(ss_dentro(des[ok_des], clases5[, "fisher"]) - .ss_opt_des) <= 1e-9 * .ss_opt_des,
      "sobre la desercion, Fisher-Jenks deja la menor suma de cuadrados dentro de las clases que admite ninguna particion en cinco")

pares <- list()
for (i in 1:(length(ESQ_K) - 1)) for (j in (i + 1):length(ESQ_K)) {
  a <- ESQ_K[i]; b <- ESQ_K[j]
  dif <- mean(clases5[, a] != clases5[, b])
  pares[[length(pares) + 1L]] <- list(
    a = a, b = b, etiqueta_a = unname(ESQ_ES[a]), etiqueta_b = unname(ESQ_ES[b]),
    pct_cambian = r10(100 * dif))
}
pct <- vapply(pares, function(p) p$pct_cambian, numeric(1))
par_max <- pares[[which.max(pct)]]; par_min <- pares[[which.min(pct)]]

# El municipio más volátil: el de mayor recorrido y, entre esos, uno que
# reciba una clase DISTINTA con cada esquema.
n_clases_por_mun <- apply(clases5, 1, function(v) length(unique(v)))
rango_por_mun <- apply(clases5, 1, function(v) max(v) - min(v))
cand_vol <- which(rango_por_mun == max(rango_por_mun))
i_volatil <- cand_vol[which.max(n_clases_por_mun[cand_vol])]
mun_ok <- mun[ok_des, ]
estable <- n_clases_por_mun == 1L

# Redondear el dato también mueve municipios de clase (la pregunta 3 del
# quiz decía lo contrario): crea empates justo en los cortes.
DEC <- c(1L, 0L)
redondeo <- lapply(DEC, function(dg) list(
  decimales = dg,
  cambian = lapply(ESQ_K, function(e) list(
    esquema = e, n = sum(clases5[, e] != clases_k(round(des[ok_des], dg), 5, e)$clase)))))
exige(all(vapply(redondeo, function(x) all(vapply(x$cambian, `[[`, 0L, "n") > 0L), NA)),
      "redondear la desercion cambia de clase a algun municipio con los cuatro esquemas")

D$m4 <- list(
  k = 5L, n = sum(ok_des),
  esquemas = I(unname(ESQ_ES[ESQ_K])), n_esquemas = length(ESQ_K),
  pares = pares,
  par_mas_discordante = par_max, par_mas_concordante = par_min,
  pct_max = r10(max(pct)), pct_min = r10(min(pct)),
  # Cuántos municipios reciben la MISMA clase en los cuatro esquemas, y cuál
  n_estables = sum(estable),
  pct_estables = r10(100 * mean(estable)),
  estables_por_clase = I(as.integer(table(factor(clases5[estable, 1], levels = 1:5)))),
  rango_max = as.integer(max(rango_por_mun)),
  n_con_rango_max = sum(rango_por_mun == max(rango_por_mun)),
  n_clases_distintas_max = as.integer(max(n_clases_por_mun)),
  n_con_clases_distintas_max = sum(n_clases_por_mun == max(n_clases_por_mun)),
  municipio_volatil = list(
    municipio = mun_ok$municipio[i_volatil],
    depto = mun_ok$departamento[i_volatil],
    desercion = r10(des[ok_des][i_volatil]),
    clases = as.integer(clases5[i_volatil, ]),
    esquemas = ESQ_K),
  # Tamaño de la clase más alta según el esquema: el mapa "de alarma"
  n_en_clase_alta = as.integer(apply(clases5, 2, function(v) sum(v == 5))),
  # Head/tails, aparte: dos clases, y la alta es «por encima de la media»
  headtails = list(n_clases = ht_cl$n_clases, tam = I(ht_cl$tam), corte = r10(mean(des_v)),
                   pct_alta = r10(100 * ht_cl$tam[ht_cl$n_clases] / sum(ok_des))),
  redondeo = redondeo)
exige(sum(D$m4$estables_por_clase[2:4]) == 0L && D$m4$estables_por_clase[1] > 200L,
      "los estables estan en las dos puntas, y casi todos en la clase mas baja")
message(sprintf("  cambian de clase: de %.5f %% (%s vs %s) a %.5f %% (%s vs %s)",
                min(pct), par_min$a, par_min$b, max(pct), par_max$a, par_max$b))
message(sprintf("  estables en los %d esquemas: %d de %d (%.5f %%); rango maximo %d clases",
                length(ESQ_K), D$m4$n_estables, sum(ok_des), D$m4$pct_estables, D$m4$rango_max))
message(sprintf("  en la clase mas alta: %s municipios segun el esquema; Head/tails, con %d clases, %d",
                paste(D$m4$n_en_clase_alta, collapse = "/"), ht_cl$n_clases, ht_cl$tam[2]))

# =====================================================================
# E. MÓDULO 5 — Color
#
# La medida: la distancia perceptual entre las dos clases MÁS PARECIDAS de
# la paleta, en CIELAB, con visión normal, bajo los tres tipos de
# daltonismo y en gris. Una paleta no se rompe cuando "se ve rara": se
# rompe cuando dos de sus clases dejan de distinguirse.
#
# Hasta el 2026-09-24 eran las dos clases CONTIGUAS más parecidas, y con esa
# medida la tabla desmentía la regla que el módulo sacaba de ella: «las que
# se hunden son las de luminosidad plana —las cualitativas—». Bajo
# deuteranopía la que más caía era YlOrRd, secuencial, y las dos
# cualitativas eran las que MEJOR aguantaban. El fallo estaba en la medida:
# en una cualitativa el orden de la leyenda es arbitrario, así que «las
# vecinas» no significa nada —reordenar Set1 movía la cifra entre 39 y 117—, y
# en una divergente las clases que se confunden son una de cada brazo, que
# nunca son vecinas. Leer un coropleto es buscar cada polígono en la
# leyenda: tienen que distinguirse todas de todas.
# =====================================================================
message("E. modulo 5 - color")

# La autoprueba de geo_cvd contra colorspace PARA si discrepan.
PALETA_PRUEBA <- unique(c(brewer.pal(9, "Set1"), brewer.pal(9, "YlOrRd"),
                          brewer.pal(9, "RdYlGn"), brewer.pal(9, "Blues"),
                          brewer.pal(11, "Spectral"), brewer.pal(8, "Dark2")))
n_cvd_ok <- geo_cvd_autoprueba(PALETA_PRUEBA)

PALETAS <- list(
  list(id = "YlOrRd",   tipo = "secuencial",  k = 5),
  list(id = "Blues",    tipo = "secuencial",  k = 5),
  list(id = "RdYlGn",   tipo = "divergente",  k = 5),
  list(id = "Spectral", tipo = "divergente",  k = 5),
  list(id = "RdBu",     tipo = "divergente",  k = 5),
  list(id = "Set1",     tipo = "cualitativo", k = 5),
  list(id = "Dark2",    tipo = "cualitativo", k = 5))

TIPOS_CVD <- c("deuteranopia", "protanopia", "tritanopia")
# `par` va con I(): son dos índices, y auto_unbox no debe tocarlos.
mide_par <- function(pp, base) list(dpar = r10(pp$d), par = I(c(pp$i, pp$j)),
                                    caida_pct = r10(100 * (1 - pp$d / base)))
pal_med <- lapply(PALETAS, function(p) {
  cc <- brewer.pal(p$k, p$id)
  base <- geo_paleta_par(cc)
  sim <- lapply(TIPOS_CVD, function(tp) {
    cs <- geo_cvd(cc, tp)
    c(list(tipo = tp, colores = cs), mide_par(geo_paleta_par(cs), base$d))
  })
  names(sim) <- TIPOS_CVD
  lum <- methods::as(colorspace::hex2RGB(cc), "LAB")@coords[, 1]
  list(id = p$id, tipo = p$tipo, k = p$k, colores = cc,
       dpar_normal = r10(base$d), par_normal = I(c(base$i, base$j)),
       simulaciones = unname(sim),
       # En gris solo queda la luminosidad: es la cota de lo que ningún
       # daltonismo puede quitar, porque los tres conservan el claro-oscuro.
       # `colores`: la paleta en gris (R2 · C3-12), con la luminosidad L* de cada clase
       # y croma 0, que es lo único que de ella sobrevive.
       gris = c(mide_par(geo_paleta_par(cc, gris = TRUE), base$d),
                list(colores = colorspace::hex(colorspace::polarLUV(L = lum, C = rep(0, length(lum)),
                                                                     H = rep(0, length(lum))), fixup = TRUE))),
       luminosidad = r10(lum),
       rango_luminosidad = r10(diff(range(lum))),
       # El recorrido no basta: una divergente tiene tanto como una
       # secuencial, pero lo recorre dos veces, una por brazo.
       luminosidad_monotona = all(diff(lum) > 0) || all(diff(lum) < 0))
})
names(pal_med) <- vapply(PALETAS, `[[`, "", "id")
tipo_de <- vapply(pal_med, `[[`, "", "tipo")

# ---------------------------------------------------------------------
# Lo que el módulo AFIRMA de la tabla, calculado aquí y con guarda.
#
# La regla vieja pasó años escrita debajo de una tabla que la desmentía,
# porque nada la comprobaba. Cada frase del recuadro nuevo tiene aquí su
# cifra y su stop(): si una regeneración cambia la forma, el capítulo no
# llega a decir algo que sus datos ya no dicen.
# ---------------------------------------------------------------------
VISTAS <- c(TIPOS_CVD, "gris")
medida_en <- function(p, vista)
  if (vista == "gris") p$gris else p$simulaciones[[match(vista, TIPOS_CVD)]]
vistas <- lapply(VISTAS, function(vs) {
  caida <- vapply(pal_med, function(p) medida_en(p, vs)$caida_pct, 0)
  dpar  <- vapply(pal_med, function(p) medida_en(p, vs)$dpar, 0)
  peor <- names(which.max(caida))
  sec <- names(dpar)[tipo_de == "secuencial"]
  sec_min <- sec[which.min(dpar[sec])]
  # 1. «Bajo cualquiera de los tres, y en gris, la que más cae es una cualitativa»
  if (tipo_de[[peor]] != "cualitativo")
    stop(sprintf("modulo 5: en la vista %s la que mas cae es %s (%s), no una cualitativa",
                 vs, peor, tipo_de[[peor]]))
  # Las que NO son secuenciales y aun así conservan más distancia que la
  # secuencial más baja de la vista. Con daltonismo las hay siempre; en gris,
  # ninguna. «Solo las secuenciales sobreviven a todo» lo contaba al revés.
  otras <- names(dpar)[tipo_de != "secuencial"]
  otras <- otras[dpar[otras] > dpar[[sec_min]]]
  otras <- otras[order(dpar[otras])]
  list(vista = vs, peor = peor, peor_tipo = tipo_de[[peor]],
       peor_caida_pct = r10(caida[[peor]]), peor_dpar = r10(dpar[[peor]]),
       secuencial_min = sec_min, secuencial_min_dpar = r10(dpar[[sec_min]]),
       otras_por_encima = lapply(otras, function(id)
         list(id = id, tipo = tipo_de[[id]], dpar = r10(dpar[[id]]))))
})

dpar_de <- function(id, vista) medida_en(pal_med[[id]], vista)$dpar
ids_tipo <- function(t) names(pal_med)[tipo_de == t]
# 2. «Bajo ninguno de los tres daltonismos una secuencial baja de X», y X
#    está por encima de lo que dejan las cualitativas bajo deuteranopía.
suelo <- do.call(rbind, lapply(ids_tipo("secuencial"), function(id)
  do.call(rbind, lapply(TIPOS_CVD, function(tp)
    data.frame(id = id, tipo = tp, dpar = dpar_de(id, tp))))))
suelo <- suelo[which.min(suelo$dpar), ]
cual_deu <- vapply(ids_tipo("cualitativo"), dpar_de, 0, vista = "deuteranopia")
if (!(suelo$dpar > max(cual_deu)))
  stop(sprintf("modulo 5: el suelo de las secuenciales (%.3f) ya no queda por encima de las cualitativas bajo deuteranopia (%.3f)",
               suelo$dpar, max(cual_deu)))
# 3. «En gris solo sobreviven las secuenciales»: la peor de ellas queda por
#    encima de la mejor de todas las demás.
gris_d <- vapply(names(pal_med), dpar_de, 0, vista = "gris")
gris_sec <- gris_d[tipo_de == "secuencial"]; gris_otras <- gris_d[tipo_de != "secuencial"]
if (!(min(gris_sec) > max(gris_otras)))
  stop(sprintf("modulo 5: en gris una no secuencial (%.3f) aguanta tanto como una secuencial (%.3f)",
               max(gris_otras), min(gris_sec)))
# 4. «Solo las secuenciales recorren la luminosidad en un único sentido», y
#    las cualitativas apenas la recorren.
mono <- vapply(pal_med, `[[`, TRUE, "luminosidad_monotona")
if (!identical(unname(mono), unname(tipo_de == "secuencial")))
  stop("modulo 5: la luminosidad monotona ya no separa a las secuenciales de las demas")
rango_l <- vapply(pal_med, `[[`, 0, "rango_luminosidad")
if (!(max(rango_l[tipo_de == "cualitativo"]) < min(rango_l[tipo_de != "cualitativo"])))
  stop("modulo 5: una cualitativa recorre tanta luminosidad como una secuencial o divergente")
# 5. «En gris, el par que una divergente confunde es uno de cada brazo»: i por
#    debajo del centro y j por encima. Y RdYlGn se hunde bajo deuteranopía
#    justo en ESE par: el que la luminosidad no separaba.
brazos <- function(p, par) par[1] < (p$k + 1) / 2 && par[2] > (p$k + 1) / 2
for (id in ids_tipo("divergente"))
  if (!brazos(pal_med[[id]], pal_med[[id]]$gris$par))
    stop(sprintf("modulo 5: en gris, %s confunde dos clases del mismo brazo", id))
rdylgn <- pal_med[["RdYlGn"]]
if (!identical(as.integer(rdylgn$simulaciones[[1]]$par), as.integer(rdylgn$gris$par)))
  stop("modulo 5: el par que RdYlGn pierde bajo deuteranopia ya no es el que el gris no separa")
if (!(rdylgn$simulaciones[[1]]$dpar < suelo$dpar))
  stop("modulo 5: RdYlGn ya no se hunde bajo deuteranopia por debajo de las secuenciales")
# 6. RdBu, divergente como RdYlGn, aguanta la deuteranopía: su matiz va de
#    azul a rojo, un eje que la deuteranopía no aplana.
rdbu_deu <- pal_med[["RdBu"]]$simulaciones[[1]]
if (!(abs(rdbu_deu$caida_pct) < 5))
  stop(sprintf("modulo 5: RdBu pierde el %.2f %% bajo deuteranopia; el texto dice que aguanta",
               rdbu_deu$caida_pct))
# 7. «YlOrRd pierde casi la mitad bajo deuteranopía y se queda en casi lo
#    mismo que Blues con visión normal»: lo que conserva es su rampa.
ylorrd_deu <- pal_med[["YlOrRd"]]$simulaciones[[1]]
blues_n <- pal_med[["Blues"]]$dpar_normal
if (!(abs(ylorrd_deu$dpar / blues_n - 1) < 0.1))
  stop(sprintf("modulo 5: YlOrRd bajo deuteranopia (%.3f) ya no se parece a Blues con vision normal (%.3f)",
               ylorrd_deu$dpar, blues_n))
if (!(ylorrd_deu$caida_pct > 40 && ylorrd_deu$caida_pct < 50))
  stop(sprintf("modulo 5: YlOrRd pierde el %.2f %% bajo deuteranopia; el texto dice casi la mitad",
               ylorrd_deu$caida_pct))

# Por qué no las contiguas: Set1 en sus 120 órdenes posibles. La medida
# contigua del peor orden es, por construcción, la del par más parecido; la
# del mejor orden es lo que la medida vieja podía llegar a publicar.
permuta <- function(v) if (length(v) <= 1) list(v) else
  do.call(c, lapply(seq_along(v), function(i) lapply(permuta(v[-i]), function(r) c(v[i], r))))
set1 <- brewer.pal(5, "Set1")
cont_set1 <- vapply(permuta(seq_along(set1)), function(o) geo_paleta_dmin(set1[o]), 0)
if (abs(min(cont_set1) - pal_med[["Set1"]]$dpar_normal) > 1e-9)
  stop("modulo 5: el peor orden de Set1 no reproduce su par mas parecido")
orden_set1 <- list(n_ordenes = length(cont_set1),
                   contiguas_min = r10(min(cont_set1)), contiguas_max = r10(max(cont_set1)),
                   contiguas_brewer = r10(geo_paleta_dmin(set1)))

# La pareja crítica: rojo y verde a IGUAL luminosidad, que es el caso que
# de verdad se rompe bajo daltonismo.
#
# NO se eligen a ojo. La primera versión usaba el rojo y el verde de la
# paleta de Tableau (#D62728 y #2CA02C) y los presentaba como «a igual
# luminosidad»: **no lo están** —L* 46,85 y 57,90, once puntos— y el
# capítulo habría afirmado algo falso que además le quitaba la fuerza al
# argumento, porque parte de la distancia que sobrevive es luminosidad.
# Lo cazó el auditor, que mide el L* en vez de creérselo.
#
# Se construyen en HCL, donde la luminosidad es un parámetro: mismo L,
# mismo C, dos matices opuestos. Así la igualdad es por CONSTRUCCIÓN, y
# la guarda de abajo comprueba que la construcción hizo lo que dice.
L_RV <- 55; C_RV <- 60
rojo_verde <- colorspace::hex(colorspace::polarLUV(
  L = c(L_RV, L_RV), C = c(C_RV, C_RV), H = c(25, 135)), fixup = TRUE)
lab_rv <- methods::as(colorspace::hex2RGB(rojo_verde), "LAB")@coords
if (abs(diff(lab_rv[, 1])) > 1.5)
  stop(sprintf("la pareja rojo/verde NO esta a igual luminosidad: L* %.2f y %.2f",
               lab_rv[1, 1], lab_rv[2, 1]))
dE <- function(a, b) sqrt(sum((a - b)^2))
d_rv_normal <- dE(lab_rv[1, ], lab_rv[2, ])
rv_deu <- geo_cvd(rojo_verde, "deuteranopia")
lab_rv_deu <- methods::as(colorspace::hex2RGB(rv_deu), "LAB")@coords
d_rv_deu <- dE(lab_rv_deu[1, ], lab_rv_deu[2, ])

D$m5 <- list(
  n_comparaciones_cvd = n_cvd_ok,
  n_colores_probados = length(PALETA_PRUEBA),
  # Sin nombres: el navegador la recorre como lista.
  paletas = unname(pal_med),
  tipos = TIPOS_CVD,
  vistas = vistas,
  suelo_secuenciales = list(id = suelo$id, tipo = suelo$tipo, dpar = r10(suelo$dpar)),
  gris_secuenciales_min = r10(min(gris_sec)),
  gris_otras_min = r10(min(gris_otras)), gris_otras_max = r10(max(gris_otras)),
  orden_set1 = orden_set1,
  # Las anclas que el navegador tiene que reproducir. Sin esto, la
  # implementación en JS no tendría contra qué compararse y podría
  # divergir de la de R sin que nadie lo notara.
  anclas_cvd = lapply(TIPOS_CVD, function(tp)
    list(tipo = tp, entrada = PALETA_PRUEBA, salida = geo_cvd(PALETA_PRUEBA, tp))),
  matriz_deuteranopia = r10(as.numeric(t(geo_cvd_matriz("deuteranopia")))),
  matriz_protanopia   = r10(as.numeric(t(geo_cvd_matriz("protanopia")))),
  matriz_tritanopia   = r10(as.numeric(t(geo_cvd_matriz("tritanopia")))),
  rojo_verde = list(
    colores = rojo_verde, simulado = rv_deu,
    luminosidad = r10(lab_rv[, 1]),
    dE_normal = r10(d_rv_normal), dE_deuteranopia = r10(d_rv_deu),
    caida_pct = r10(100 * (1 - d_rv_deu / d_rv_normal))))
message(sprintf("  geo_cvd: %d comparaciones identicas a colorspace", n_cvd_ok))
for (p in pal_med)
  message(sprintf("    %-9s %-11s par %7.3f -> deuteranopia %7.3f (%+.2f %%)  gris %6.3f  rango L* %6.2f",
                  p$id, p$tipo, p$dpar_normal, p$simulaciones[[1]]$dpar,
                  -p$simulaciones[[1]]$caida_pct, p$gris$dpar, p$rango_luminosidad))
for (v0 in vistas)
  message(sprintf("    %-12s cae mas %-7s (%.2f %%); secuencial mas baja %s (%.3f)",
                  v0$vista, v0$peor, v0$peor_caida_pct, v0$secuencial_min, v0$secuencial_min_dpar))
message(sprintf("  Set1 medida entre contiguas, segun el orden: %.3f a %.3f (%d ordenes)",
                orden_set1$contiguas_min, orden_set1$contiguas_max, orden_set1$n_ordenes))
message(sprintf("  rojo/verde a igual luminosidad: dE %.5f -> %.5f (%.5f %% menos)",
                d_rv_normal, d_rv_deu, D$m5$rojo_verde$caida_pct))

# =====================================================================
# F. MÓDULO 6 — tmap
#
# El módulo es de código, no de cifras: lo que hay que fijar aquí es la
# VERSIÓN y la sintaxis, porque tmap 4 rompió la de tmap 3 y casi todo lo
# que hay escrito por ahí es de la 3.
# =====================================================================
message("F. modulo 6 - tmap")

suppressPackageStartupMessages(library(tmap))
v_tmap <- as.character(packageVersion("tmap"))
if (as.integer(sub("\\..*", "", v_tmap)) < 4L)
  stop("este capitulo documenta la API de tmap 4; la instalada es ", v_tmap)
# Que los verbos que el capítulo va a escribir EXISTEN de verdad en esta
# versión. Escribir de memoria una función que no existe es el defecto
# nº 4 de A.13, y ahí costó un ReferenceError que tumbó el capítulo.
VERBOS <- c("tm_shape", "tm_polygons", "tm_fill", "tm_borders", "tm_bubbles",
            "tm_dots", "tm_facets", "tm_layout", "tm_scale_intervals",
            "tm_scale_continuous", "tm_scale_categorical", "tm_legend")
faltan <- VERBOS[!VERBOS %in% ls("package:tmap")]
if (length(faltan)) stop("verbos de tmap que el capitulo usa y no existen: ",
                         paste(faltan, collapse = ", "))

# QUÉ HACE CADA SISTEMA SI NO SE LE DECLARA NADA, ejecutado (D7). El
# capítulo decía que los tres «obligan a declarar el esquema y el número de
# clases». Ninguno obliga. El dibujo va a un PNG temporal: un mapa de tmap o
# de ggplot2 no se construye hasta que se imprime, y los avisos salen ahí.
dibuja <- function(m) {
  f <- tempfile(fileext = ".png"); grDevices::png(f, 500, 500)
  on.exit({ grDevices::dev.off(); unlink(f) })
  captura({ print(m); TRUE })
}
tm_n <- formals(tm_scale_intervals)$n
tm_estilo <- eval(formals(tm_scale_intervals)$style, list(breaks = NULL))
tm_solo <- dibuja(tm_shape(mun) + tm_polygons(fill = "desercion"))
exige(isTRUE(tm_solo$valor) && is.na(tm_solo$error) && !length(tm_solo$avisos) && !length(tm_solo$mensajes),
      "tmap dibuja sin que se declare esquema ni k, y sin avisar")
exige(tm_n == 5 && tm_estilo == "pretty" && tmap_options()$scales.var$fill$num == "intervals",
      "sin declarar nada, tmap clasifica con «pretty» y n = 5")
cortes_pretty <- classInt::classIntervals(des_v, n = tm_n, style = tm_estilo)$brks

# El código de tmap 3 (col=, style=, palette=, title=) en tmap 4: corre y avisa.
tm_v3 <- dibuja(tm_shape(mun) + tm_polygons(col = "desercion", style = "quantile", n = 5,
                                            palette = "YlOrRd", title = "Desercion (%)"))
exige(isTRUE(tm_v3$valor) && is.na(tm_v3$error), "el codigo de tmap 3 corre en tmap 4")
exige(any(grepl("tmap v3 code detected", tm_v3$mensajes, fixed = TRUE)) &&
        any(grepl("instead of `style = \"quantile\"`", tm_v3$mensajes, fixed = TRUE)),
      "y tmap 4 avisa de que es codigo de la 3 y dice como migrarlo")
# R5 · T5.1 (2026-12-27): dos claves del quiz dependen de lo que tmap DIBUJA, no de lo que avisa: el codigo de la 3
# clasifica por cuantiles (no ignora `style`), y la paleta cambia los colores sin mover a nadie de clase. Se leen los
# rellenos de los poligonos del mapa ya construido y se compara que unidades comparten color.
rellenos_tm <- function(m) {
  f <- tempfile(fileext = ".png"); grDevices::png(f, 500, 500)
  on.exit({ grDevices::dev.off(); unlink(f) })
  g <- suppressMessages(suppressWarnings(tmap::tmap_grob(m)))
  salida <- list()
  baja <- function(x) {
    if (inherits(x, "pathgrob") && length(x$gp$fill) >= nrow(mun)) salida[[length(salida) + 1L]] <<- as.character(x$gp$fill)
    for (h in x$children) baja(h)
    if (inherits(x, "gtable")) for (h in x$grobs) baja(h)
  }
  baja(g)
  if (length(salida) != 1L) stop("no encuentro los rellenos de los poligonos del mapa de tmap")
  salida[[1L]]
}
q_tm4 <- function(paleta) rellenos_tm(tm_shape(mun) + tm_polygons(
  fill = "desercion", fill.scale = tm_scale_intervals(style = "quantile", n = 5, values = paleta)))
r_v3 <- rellenos_tm(tm_shape(mun) + tm_polygons(col = "desercion", style = "quantile", n = 5, palette = "YlOrRd"))
r_v4 <- q_tm4("brewer.yl_or_rd")
exige(identical(r_v3, r_v4) && !identical(r_v3, rellenos_tm(tm_shape(mun) + tm_polygons(
        fill = "desercion", fill.scale = tm_scale_intervals(values = "brewer.yl_or_rd")))),
      "el codigo de tmap 3 pinta los cuantiles que se le piden, y no las clases por omision")
r_otra <- q_tm4("brewer.rd_yl_gn")
exige(!identical(r_v4, r_otra) && identical(match(r_v4, unique(r_v4)), match(r_otra, unique(r_otra))),
      "en tmap, cambiar la paleta cambia los colores y no que unidades comparten clase")

# ggplot2: sin cortes, los elige él; con los cortes de classInt, el mapa es el
# de los cuantiles, cerrados por la derecha.
gg_cortes <- function(g) as.numeric(stats::na.omit(
  ggplot2::ggplot_build(g)$plot$scales$get_scales("fill")$get_breaks()))
gg_base <- ggplot2::ggplot(mun) + ggplot2::geom_sf(ggplot2::aes(fill = desercion))
gg_auto <- gg_cortes(gg_base + ggplot2::scale_fill_fermenter())
cortes_q_des <- classInt::classIntervals(des_v, n = 5, style = "quantile")$brks
gg_q <- gg_base + ggplot2::scale_fill_fermenter(palette = "YlOrRd", direction = 1,
                                                breaks = cortes_q_des[2:5], na.value = "grey85")
gg_fill <- ggplot2::ggplot_build(gg_q)$data[[1]]$fill[ok_des]
gg_tam <- as.integer(table(cut(des_v, cortes_q_des, include.lowest = TRUE, right = TRUE)))
gg_sin <- ggplot2::ggplot_build(gg_base)$plot$scales$get_scales("fill")
exige(inherits(gg_sin, "ScaleContinuous") && !inherits(gg_sin, "ScaleBinned"),
      "ggplot2, sin escala, pinta una rampa continua")
exige(length(gg_auto) >= 1 && !isTRUE(all.equal(gg_auto, cortes_q_des[2:5])),
      "scale_fill_fermenter elige cortes por su cuenta si no se le pasan")
exige(identical(sort(as.integer(table(gg_fill))), sort(gg_tam)) && identical(gg_tam, tam_der(des_v, "quantile")),
      "con los cortes de classInt, ggplot2 pinta las clases cerradas por la derecha")

D$m6 <- list(version_tmap = v_tmap,
             verbos_verificados = VERBOS,
             n_verbos = length(VERBOS),
             version_ggplot2 = as.character(packageVersion("ggplot2")),
             defecto = list(
               tmap = list(estilo = tm_estilo, n = as.integer(tm_n),
                           cortes_desercion = I(r10(cortes_pretty)),
                           n_clases_desercion = length(cortes_pretty) - 1L),
               ggplot2 = list(cortes_desercion = I(r10(gg_auto)), n_clases_desercion = length(gg_auto) + 1L),
               # Lo mide el auditor en el paquete de Python: sin `scheme`,
               # GeoPandas no clasifica, y con `scheme` y sin `k` usa 5.
               geopandas = list(scheme = "None", k = 5L)),
             ggplot2_cuantiles = list(cortes = I(r10(cortes_q_des)), tam = I(gg_tam)),
             codigo_tmap3 = list(corre = TRUE, n_mensajes = length(tm_v3$mensajes),
                                 primer_aviso = "tmap v3 code detected"))
message(sprintf("  tmap %s: %d verbos verificados contra el paquete instalado",
                v_tmap, length(VERBOS)))

# =====================================================================
# G. MÓDULO 7 — Más allá del coropleto
#
# Cuatro alternativas al coropleto, sobre los 33 departamentos y con el
# número de estudiantes de Saber 11 como valor. Cada una con la medida
# que la juzga, no con un adjetivo.
# =====================================================================
message("G. modulo 7 - mas alla del coropleto")

# Valor por departamento: número de estudiantes (un conteo, que es
# justo lo que el coropleto no debe pintar y el cartograma sí).
s11_dep <- s11[!is.na(divipola) & !is.na(punt_global),
               .(n = .N, punt = mean(punt_global)), by = .(cod_dep = substr(divipola, 1, 2))]
# La unión es por CÓDIGO, nunca por nombre (ver el bloque 0). Y se
# comprueba que no queda ningún departamento sin dato: un NA aquí
# viajaría hasta el cartograma y saldría como un polígono de área cero.
i_dep <- match(dep$cod_dep, s11_dep$cod_dep)
if (any(is.na(i_dep)))
  stop(sprintf("departamentos sin dato de Saber 11: %s",
               paste(dep$nombre[is.na(i_dep)], collapse = ", ")))
dep$n_est <- s11_dep$n[i_dep]
dep$punt  <- s11_dep$punt[i_dep]
ancla(sum(dep$n_est), sum(s11_dep$n), "estudiantes repartidos en los 33 departamentos", tol = 0)

area_dep <- as.numeric(st_area(dep))

# --- Los tres cartogramas -------------------------------------------
carto_n <- geo_carto_ncont(dep, dep$n_est)
carto_d <- geo_carto_dorling(dep, dep$n_est, k = 20)
# El contiguo es iterativo, y con las opciones por defecto del paquete la
# correlación se estanca cerca de 0,82. Hasta el 2026-12-14 el capítulo lo
# explicaba con la topología («no puede ser exacto»), y no es eso: es
# `prepare = "adjust"`, que antes de empezar limita la razón entre el área
# que cada unidad pide y la que tiene a sus cuantiles del 5 y del 95 %, y
# Bogotá, que es la que más pide, queda recortada. Más abajo se mide con
# `prepare = "none"`.
message("  cartograma contiguo (Dougenik, iterativo, barrido)...")
ITERS <- c(1L, 5L, 20L, 60L)
ITER_CONT <- 60L
# La llave lleva la VERSIÓN del paquete: los controles de abajo afirman qué hace
# `cartogram_cont`, y con una versión nueva tienen que ejecutarse, no leer el
# resultado de la anterior.
V_CARTO <- as.character(packageVersion("cartogram"))
f_cc <- file.path(CACHE, sprintf("cap3_carto_cont_v%s_%s.rds", V_CARTO, paste(ITERS, collapse = "-")))
if (file.exists(f_cc)) {
  cc_cache <- readRDS(f_cc); barrido_cont <- cc_cache$barrido; carto_c <- cc_cache$carto
  message("    del cache")
} else {
  barrido_cont <- lapply(ITERS, function(it) {
    cc <- suppressWarnings(cartogram_cont(dep, "n_est", itermax = it, verbose = FALSE))
    a <- as.numeric(st_area(cc))
    list(itermax = it, corr = r10(cor(a, dep$n_est)),
         max_error_rel = r10(max(abs(a / dep$n_est / mean(a / dep$n_est) - 1))))
  })
  carto_c <- suppressWarnings(cartogram_cont(dep, "n_est", itermax = ITER_CONT, verbose = FALSE))
  saveRDS(list(barrido = barrido_cont, carto = carto_c), f_cc)
}

prop_exacta <- function(g, v) {
  a <- as.numeric(st_area(g))
  list(corr = r10(cor(a, v)),
       max_error_rel = r10(max(abs(a / v / mean(a / v) - 1))))
}
p_ncont <- prop_exacta(carto_n, dep$n_est)
p_dorl  <- prop_exacta(carto_d, dep$n_est)
p_cont  <- prop_exacta(carto_c, dep$n_est)

# --- `prepare`: lo que de verdad estanca al contiguo -------------------
# Sobre la geometría completa (876 000 vértices) cada corrida son minutos, así
# que la comparación se hace sobre los mismos departamentos simplificados a
# 2 km, y con los DOS valores de `prepare`: si con «adjust» no se repitiera
# el estancamiento del mapa publicado, la simplificación sería la causa.
TOL_PREP <- 2000
# El recorte de `prepare = "adjust"`, leído de la firma del paquete.
U_PREP <- 100 * formals(getS3method("cartogram_cont", "sf"))$threshold
ITERS_PREP <- c(1L, 5L, 20L, 60L, 200L)
f_prep <- file.path(CACHE, sprintf("cap3_prepare_cont_v%s_%d_%s.rds", V_CARTO, TOL_PREP,
                                   paste(ITERS_PREP, collapse = "-")))
id_bog <- dep$cod_dep == "11"
if (file.exists(f_prep) && identical(readRDS(f_prep)$n_est, dep$n_est)) {
  prep <- readRDS(f_prep)
  message("  contiguo con prepare = adjust y none: de la cache")
} else {
  message("  contiguo con prepare = adjust y none (~25 s)...")
  dep_s <- st_simplify(dep[, c("cod_dep", "n_est")], dTolerance = TOL_PREP, preserveTopology = TRUE)
  if (any(!st_is_valid(dep_s)) || any(st_is_empty(dep_s))) stop("la simplificacion a 2 km rompe algun departamento")
  n_vert <- function(g) sum(rapply(lapply(st_geometry(g), unclass), nrow, how = "unlist"))
  mide <- function(pr, it) {
    g <- captura(cartogram_cont(dep_s, "n_est", itermax = it, prepare = pr, verbose = FALSE))$valor
    a <- as.numeric(st_area(g)); q <- (a / sum(a)) / (dep$n_est / sum(dep$n_est))
    list(itermax = it, corr = r10(cor(a, dep$n_est)), max_error_rel = r10(max(abs(q / mean(q) - 1))),
         bogota_area_pct = r10(100 * a[id_bog] / sum(a)),
         peor = dep$nombre[which.max(abs(log(q)))], peor_razon_pct = r10(100 * q[which.max(abs(log(q)))]))
  }
  prep <- list(n_est = dep$n_est, n_vertices = n_vert(dep_s), n_vertices_completa = n_vert(dep),
               adjust = lapply(ITERS_PREP, mide, pr = "adjust"), none = lapply(ITERS_PREP, mide, pr = "none"))
  saveRDS(prep, f_prep)
}
ult <- function(l) l[[length(l)]]
exige(formals(getS3method("cartogram_cont", "sf"))$prepare == "adjust" &&
        formals(getS3method("cartogram_cont", "sf"))$threshold == 0.05,
      "cartogram_cont recorta por defecto, con el umbral del 5 %")
raz_pedida <- (dep$n_est / sum(dep$n_est)) / (as.numeric(st_area(dep)) / sum(as.numeric(st_area(dep))))
exige(which.max(raz_pedida) == which(id_bog) && raz_pedida[id_bog] > quantile(raz_pedida, 0.95),
      "Bogota es la que mas area pide por la que tiene, y el recorte la alcanza")
exige(ult(prep$adjust)$corr < 0.9 && abs(ult(prep$adjust)$corr - prep$adjust[[3]]$corr) < 0.02,
      "con prepare = adjust la correlacion se estanca")
exige(ult(prep$none)$corr > 0.999 && abs(ult(prep$none)$bogota_area_pct - 100 * dep$n_est[id_bog] / sum(dep$n_est)) < 0.1,
      "con prepare = none la correlacion roza 1 y Bogota ocupa su parte")
exige(ult(prep$none)$max_error_rel > 0.5,
      "y aun asi algun departamento queda lejos de la suya: corr casi 1 no es proporcionalidad")
for (nm in c("adjust", "none"))
  message(sprintf("    prepare = %-6s %s", nm, paste(vapply(prep[[nm]], function(b)
    sprintf("%d: %.4f", b$itermax, b$corr), ""), collapse = " -> ")))

# El contraste externo: el paquete implementa el mismo Olson con otra
# normalización, así que las áreas solo pueden diferir en un FACTOR
# GLOBAL. Si la razón no fuera constante, una de las dos estaría mal.
carto_n_pkg <- cartogram_ncont(dep, "n_est")
rz <- as.numeric(st_area(carto_n)) / as.numeric(st_area(carto_n_pkg))
cv_rz <- sd(rz) / mean(rz)
if (cv_rz > 1e-8)
  stop(sprintf("el Olson propio y el del paquete no difieren en un factor global: cv = %.3e", cv_rz))
ancla(p_ncont$corr, 1, "Olson: corr(area, valor) exacta", tol = 1e-9)
ancla(p_dorl$corr,  1, "Dorling: corr(area, valor) exacta", tol = 1e-9)

# --- Dot density: el mismo mapa con dos semillas ---------------------
# Un punto por cada N estudiantes, colocado al azar dentro del polígono.
# La medida que importa: el mapa CAMBIA con la semilla, y eso es una
# propiedad del método, no un descuido.
POR_PUNTO <- 2000L
n_pts <- pmax(1L, round(dep$n_est / POR_PUNTO))
# R5 · T5.2 (verificación): el mínimo de un punto cambia lo que el mapa cuenta, así que se publica: cuántos
# departamentos no llegan a POR_PUNTO, a cuántos el redondeo no les daría ninguno y el menor de ellos.
menor_dd <- which.min(dep$n_est)
minimo_dd <- list(n_bajo_valor = sum(dep$n_est < POR_PUNTO), n_anadidos = sum(round(dep$n_est / POR_PUNTO) == 0),
                  menor = as.character(dep$nombre[menor_dd]), menor_n = as.integer(dep$n_est[menor_dd]))
exige(minimo_dd$n_anadidos > 0 && minimo_dd$n_bajo_valor >= minimo_dd$n_anadidos &&
        minimo_dd$menor_n < POR_PUNTO / 2 && sum(n_pts) == sum(round(dep$n_est / POR_PUNTO)) + minimo_dd$n_anadidos,
      "el dot density pone al menos un punto por departamento, y sin ese minimo alguno quedaria sin ninguno")
muestrea <- function(semilla) {
  set.seed(semilla)
  pts <- lapply(seq_len(nrow(dep)), function(i)
    st_coordinates(st_sample(dep[i, ], n_pts[i], type = "random", exact = TRUE)))
  do.call(rbind, pts)
}
dd1 <- muestrea(SEM_PUNTOS)
dd2 <- muestrea(SEM_PUNTOS + 1L)
# Distancia de cada punto al punto MÁS PRÓXIMO del otro sorteo. No es lo que
# «se desplaza» un punto —los puntos de dos sorteos no se corresponden—: dice
# a qué distancia queda, en un mapa, el punto más cercano a uno del otro. Con
# una sola pareja de semillas la media no tiene error que declarar, así que se
# repite con N_DD parejas independientes.
d_entre <- function(a, b) apply(sqrt(outer(a[, 1], b[, 1], "-")^2 + outer(a[, 2], b[, 2], "-")^2), 1, min)
dmin12 <- d_entre(dd1, dd2)
N_DD <- 20L
dd_medias <- vapply(seq_len(N_DD), function(i)
  mean(d_entre(muestrea(100000L + 2L * i), muestrea(100001L + 2L * i))), 0) / 1000
exige(mean(dmin12) / 1000 > min(dd_medias) - 2 * sd(dd_medias) && mean(dmin12) / 1000 < max(dd_medias) + 2 * sd(dd_medias),
      "la pareja de sorteos del mapa es una mas de las parejas al azar")

# --- Hexbin ----------------------------------------------------------
# En una rejilla hexagonal, `cellsize` es la distancia entre lados OPUESTOS
# (ayuda de st_make_grid), no el lado. Se publica lo que mide el polígono.
HEX_ENTRE <- 120000
hexes <- st_make_grid(dep, cellsize = HEX_ENTRE, square = FALSE)
hex1 <- st_coordinates(hexes[1])[, 1:2]
hex_lado <- mean(sqrt(rowSums(diff(hex1)^2))); hex_area <- as.numeric(st_area(hexes[1]))
exige(nrow(hex1) == 7L && abs(hex_lado - HEX_ENTRE / sqrt(3)) < 1,
      "el lado del hexagono es cellsize entre raiz de 3")
hexes <- st_sf(id_hex = seq_along(hexes), geometry = hexes)
hexes <- hexes[lengths(st_intersects(hexes, dep)) > 0, ]
hexes$id_hex <- seq_len(nrow(hexes))

# Se reparte el conteo departamental proporcionalmente al ÁREA de la
# intersección: es una reagregación, o sea el MAUP otra vez, y el
# capítulo lo dice en voz alta en vez de presentar el hexbin como una
# vista neutra del dato.
#
# El reparto se agrupa por IDENTIFICADOR, nunca por el valor. La primera
# versión hacía `by = n_est` y funcionaba solo porque los 33 conteos
# resultan ser distintos entre sí: el día que dos departamentos
# empataran, sus áreas se sumarían juntas y el reparto saldría mal sin
# avisar. Es el mismo patrón que el error nº 4 de T0.4.
dep_r <- dep
dep_r$id_dep <- seq_len(nrow(dep_r))
inter <- suppressWarnings(st_intersection(st_make_valid(hexes),
                                          st_make_valid(dep_r[, c("id_dep", "n_est")])))
inter_dt <- as.data.table(st_drop_geometry(inter))
inter_dt[, a := as.numeric(st_area(inter))]
inter_dt[, a_dep := sum(a), by = id_dep]
hex_val <- inter_dt[, .(v = sum(n_est * a / a_dep)), by = id_hex]
hexes$v <- 0
hexes$v[match(hex_val$id_hex, hexes$id_hex)] <- hex_val$v

# La comprobación que puede fallar: el reparto conserva el total. Si un
# trozo de departamento cayera fuera de todo hexágono, aquí se vería.
err_hex <- abs(sum(hexes$v) - sum(dep$n_est)) / sum(dep$n_est)
if (err_hex > 1e-9)
  stop(sprintf("el reparto al hexbin pierde el %.3e del total: hay area sin hexagono", err_hex))

# R3 · T3.1 (lec:C3-23): el módulo 7 dice que las áreas y las distancias se miden en EPSG:9377, el sistema que
# fijó el capítulo 2. Aquí se comprueba, sobre las capas con que se miden (los municipios, los departamentos
# disueltos y la rejilla hexagonal), y el número que la prosa nombra sale de la propia capa.
exige(identical(st_crs(mun)$epsg, 9377L) && identical(st_crs(dep)$epsg, 9377L) && identical(st_crs(hexes)$epsg, 9377L) &&
        identical(st_crs(dep)$units_gdal, "metre"),
      "las capas del modulo 7 estan en EPSG:9377, en metros")
D$m7 <- list(
  crs_epsg = st_crs(dep)$epsg,
  n_departamentos = nrow(dep),
  valor = "estudiantes de Saber 11 por departamento",
  total_estudiantes = sum(dep$n_est),
  cartogramas = list(
    list(id = "ncont", nombre = "No contiguo (Olson 1976)", origen = "implementación propia",
         corr = p_ncont$corr, max_error_rel = p_ncont$max_error_rel),
    list(id = "dorling", nombre = "Dorling (1996)", origen = "implementación propia",
         corr = p_dorl$corr, max_error_rel = p_dorl$max_error_rel,
         iteraciones = as.integer(carto_d$.carto_iter[1])),
    list(id = "cont", nombre = "Contiguo (Dougenik et al. 1985)", origen = "paquete cartogram",
         corr = p_cont$corr, max_error_rel = p_cont$max_error_rel, itermax = ITER_CONT)),
  barrido_contiguo = barrido_cont,
  prepare_contiguo = list(tolerancia_m = TOL_PREP, tolerancia_km = TOL_PREP / 1000,
                          umbral_pct = U_PREP, umbral_alto_pct = 100 - U_PREP,
                          n_vertices = prep$n_vertices, n_vertices_completa = prep$n_vertices_completa,
                          bogota_est_pct = r10(100 * dep$n_est[id_bog] / sum(dep$n_est)),
                          adjust = prep$adjust, none = prep$none),
  contraste_olson = list(cv_razon = r10(cv_rz), factor = r10(mean(rz))),
  dot_density = list(
    por_punto = POR_PUNTO, n_puntos = nrow(dd1), minimo = minimo_dd,
    # Al punto más próximo del otro sorteo, en N_DD parejas de sorteos: la
    # media de las medias y entre qué valores va.
    n_parejas = N_DD, proximo_media_km = r10(mean(dd_medias)),
    proximo_min_km = r10(min(dd_medias)), proximo_max_km = r10(max(dd_medias))),
  hexbin = list(n_hexagonos = nrow(hexes), entre_lados_km = HEX_ENTRE / 1000,
                lado_km = r10(hex_lado / 1000), area_km2 = r10(hex_area / 1e6),
                error_reparto_rel = r10(err_hex),
                n_con_valor = sum(hexes$v > 0)),
  simbolos = list(
    radio_max_rel = r10(sqrt(max(dep$n_est) / min(dep$n_est))),
    razon_valor = r10(max(dep$n_est) / min(dep$n_est))))
message(sprintf("  Olson propio corr = %.10f · Dorling propio corr = %.10f · Dougenik corr = %.10f",
                p_ncont$corr, p_dorl$corr, p_cont$corr))
for (b in barrido_cont)
  message(sprintf("    Dougenik itermax=%-3d corr = %.10f  (error max rel %.5f)",
                  b$itermax, b$corr, b$max_error_rel))
message(sprintf("  contraste con el paquete: la razon de areas es constante (cv = %.2e)", cv_rz))
message(sprintf("  dot density: %d puntos; el mas proximo del otro sorteo, a %.2f km de media (%d parejas, de %.2f a %.2f)",
                nrow(dd1), mean(dd_medias), N_DD, min(dd_medias), max(dd_medias)))
message(sprintf("  hexbin: %d hexagonos, error de reparto %.3e", nrow(hexes), err_hex))

# =====================================================================
# H. MÓDULO 8 — MAUP I, el efecto escala
#
# La escalera de Saber 11, recalculada desde el microdato, y la curva de
# la correlación frente al NÚMERO de zonas. Las zonas intermedias son
# particiones contiguas aleatorias de los municipios: la única forma de
# tener escalas que no existen administrativamente.
# =====================================================================
message("H. modulo 8 - MAUP, efecto escala")

# La correlación entre unidades donde cada una pesa lo que sus estudiantes.
r_pesada <- function(x, p, n) stats::cov.wt(cbind(x, p), wt = n, cor = TRUE)$cor[1, 2]

v <- s11[!is.na(edu_madre) & !is.na(punt_global) & !is.na(divipola),
         .(divipola, edu_madre, punt_global)]
r_ind <- cor(v$edu_madre, v$punt_global)
por_mun <- v[, .(n = .N, x = mean(edu_madre), p = mean(punt_global)), by = divipola]
por_dep <- v[, .(n = .N, x = mean(edu_madre), p = mean(punt_global)),
             by = .(dpto = substr(divipola, 1, 2))]
r_mun <- cor(por_mun$x, por_mun$p)
r_dep <- cor(por_dep$x, por_dep$p)

# Las cifras de T0.4, que están publicadas: tienen que salir otra vez.
ancla(round(r_ind, 4), 0.3627, "escalera de T0.4: r individual", tol = 1e-4)
ancla(round(r_dep, 4), 0.5126, "escalera de T0.4: r departamental", tol = 1e-4)
message(sprintf("  escalera: individuo %+.5f -> municipio %+.5f -> departamento %+.5f",
                r_ind, r_mun, r_dep))

# --- Por qué cambia la correlación al agregar (D3) ---------------------
# El capítulo decía que sube «porque al agregar se destruye la variación de
# dentro y solo sobrevive la de entre». No es el mecanismo: si se reparte a
# los estudiantes AL AZAR en grupos del tamaño de los municipios, la
# variación de dentro se destruye igual y r se queda donde estaba.
#
# Lo que hay es una identidad. La varianza de cada variable y la covarianza
# se parten en una parte ENTRE municipios y otra DENTRO, y
#   r_entre = r_individuo * c / sqrt(a * b),
# con a, b y c las partes «entre» de las dos varianzas y de la covarianza. Si
# las tres son iguales (el azar), r no se mueve; sube si la covarianza está
# más concentrada entre municipios que las varianzas, y baja si lo está menos.
# r_entre es la correlación de las medias PESADAS por n: por eso hay dos
# escaleras, y las dos se publican.
parte_entre <- function(g) {
  N <- nrow(v); mx <- mean(v$edu_madre); mp <- mean(v$punt_global)
  ent <- c(sum(g$n * (g$x - mx)^2), sum(g$n * (g$p - mp)^2), sum(g$n * (g$x - mx) * (g$p - mp))) / (N - 1)
  tot <- c(var(v$edu_madre), var(v$punt_global), cov(v$edu_madre, v$punt_global))
  dn <- tot - ent
  list(pct = 100 * ent / tot, r_entre = ent[3] / sqrt(ent[1] * ent[2]), r_dentro = dn[3] / sqrt(dn[1] * dn[2]),
       factor = (ent[3] / tot[3]) / sqrt(ent[1] / tot[1] * ent[2] / tot[2]))
}
r_mun_p <- r_pesada(por_mun$x, por_mun$p, por_mun$n)
r_dep_p <- r_pesada(por_dep$x, por_dep$p, por_dep$n)
pe_mun <- parte_entre(por_mun); pe_dep <- parte_entre(por_dep)
exige(abs(pe_mun$r_entre - r_mun_p) < 1e-9 && abs(r_ind * pe_mun$factor - r_mun_p) < 1e-9 &&
        abs(pe_dep$r_entre - r_dep_p) < 1e-9 && abs(r_ind * pe_dep$factor - r_dep_p) < 1e-9,
      "r entre unidades, pesada, es la individual por el factor de las tres partes")
exige(pe_mun$pct[3] > max(pe_mun$pct[1:2]) && pe_dep$pct[3] > max(pe_dep$pct[1:2]),
      "la parte de la covarianza entre unidades supera a la de las dos varianzas")
exige(r_mun < r_ind && r_dep > r_ind && r_mun_p > r_dep_p && r_dep_p > r_ind,
      "sin pesos la escalera baja y sube; con pesos sube y baja")

# El contraste: los mismos estudiantes repartidos AL AZAR en grupos con los
# tamaños de los municipios.
set.seed(SEM_AZAR)
g_azar <- rep(seq_len(nrow(por_mun)), por_mun$n)
XP <- cbind(v$edu_madre, v$punt_global)
azar <- vapply(seq_len(N_AZAR), function(i) {
  m <- rowsum(XP[sample.int(nrow(XP)), ], g_azar, reorder = FALSE) / por_mun$n
  g <- list(n = por_mun$n, x = m[, 1], p = m[, 2])
  c(r_pesada(g$x, g$p, g$n), cor(g$x, g$p), parte_entre(g)$pct)
}, numeric(5))
exige(abs(mean(azar[1, ]) - r_ind) < 0.01 && abs(mean(azar[2, ]) - r_ind) < 0.02,
      "repartir al azar no mueve la correlacion")
exige(max(azar[3:5, ]) < 0.5, "y deja dentro de los grupos casi toda la variacion")
# Los mismos estudiantes, al azar en 33 grupos del tamaño de los departamentos: tener
# pocos grupos hace r imprecisa y no la sube (pregunta 6 del quiz).
set.seed(SEM_AZAR_33)
tam_dep <- as.integer(table(substr(v$divipola, 1, 2)))
g_33 <- rep(seq_along(tam_dep), tam_dep)
azar_33 <- vapply(seq_len(2L * N_AZAR), function(i) {
  m <- rowsum(XP[sample.int(nrow(XP)), ], g_33, reorder = FALSE) / tam_dep
  cor(m[, 1], m[, 2])
}, numeric(1))
exige(length(tam_dep) == 33L && abs(mean(azar_33) - r_ind) < 0.04 && mean(azar_33) < r_dep - 0.1 &&
        sd(azar_33) > 3 * sd(azar[2, ]),
      "con 33 grupos al azar r es mas imprecisa, pero no sube")
partes <- function(p) list(edu = r10(p[1]), puntaje = r10(p[2]), cov = r10(p[3]))
mecanismo <- list(
  municipios = c(partes(pe_mun$pct), list(r_entre = r10(pe_mun$r_entre), r_dentro = r10(pe_mun$r_dentro),
                                          factor = r10(pe_mun$factor))),
  departamentos = c(partes(pe_dep$pct), list(r_entre = r10(pe_dep$r_entre), r_dentro = r10(pe_dep$r_dentro),
                                             factor = r10(pe_dep$factor))),
  azar = c(partes(rowMeans(azar[3:5, ])), list(
    n_rep = N_AZAR, n_grupos = nrow(por_mun),
    r_media = r10(mean(azar[1, ])), r_sd = r10(sd(azar[1, ])),
    r_sin_media = r10(mean(azar[2, ])), r_sin_sd = r10(sd(azar[2, ])),
    # lo mismo que en municipios y departamentos (R2 · T2.3): la correlación entre las medias, y el factor
    # con el que la identidad r_entre = r_individuo · c / sqrt(a b) la ha movido
    r_entre = r10(mean(azar[1, ])), factor = r10(mean(azar[1, ]) / r_ind))),
  azar_pocos = list(n_rep = length(azar_33), n_grupos = length(tam_dep),
                    r_sin_media = r10(mean(azar_33)), r_sin_sd = r10(sd(azar_33))))
message(sprintf("  entre municipios: %.2f %% de la educacion, %.2f %% del puntaje y %.2f %% de la covarianza -> r pesada %.5f",
                pe_mun$pct[1], pe_mun$pct[2], pe_mun$pct[3], r_mun_p))
message(sprintf("  al azar en grupos del mismo tamano: r %.5f (sd %.5f), sin pesos %.5f; departamentos con pesos %.5f",
                mean(azar[1, ]), sd(azar[1, ]), mean(azar[2, ]), r_dep_p))

# --- La partición contigua aleatoria ---------------------------------
# Crecimiento de regiones desde k semillas sobre el grafo de contigüidad.
# Los municipios que quedan sin alcanzar (las 2 islas y lo que cuelgue de
# ellas) se declaran, no se rellenan a la fuerza.
particion_contigua <- function(nb, k) {
  n <- length(nb)
  z <- rep(NA_integer_, n)
  semillas <- sample(n, k)
  z[semillas] <- seq_len(k)
  frontera <- lapply(seq_len(k), function(j) {
    v <- nb[[semillas[j]]]; v[v > 0 & is.na(z[v])]
  })
  repeat {
    vivos <- which(vapply(frontera, length, integer(1)) > 0)
    if (!length(vivos)) break
    for (j in sample(vivos)) {
      cand <- frontera[[j]][is.na(z[frontera[[j]]])]
      if (!length(cand)) { frontera[[j]] <- integer(0); next }
      i <- cand[sample.int(length(cand), 1)]
      z[i] <- j
      nuevos <- nb[[i]]; nuevos <- nuevos[nuevos > 0]
      frontera[[j]] <- unique(c(setdiff(frontera[[j]], i), nuevos[is.na(z[nuevos])]))
    }
  }
  z
}

# Índice de los municipios que tienen dato, en el orden de la capa
idx_mun <- match(por_mun$divipola, mun$divipola)
tiene <- !is.na(idx_mun)
por_mun_ok <- por_mun[tiene]; idx_ok <- idx_mun[tiene]

# ---------------------------------------------------------------------
# DOS ESCALERAS, Y LA DIFERENCIA ENTRE ELLAS ES MATERIAL DEL MÓDULO 11.
#
# `r_dep` de arriba agrega TODOS los estudiantes con código de municipio.
# Pero una parte de ellos vive en municipios que el mapa no tiene —los
# huérfanos de T0.4: Belén de Bajirá y compañía—, así que en cuanto el
# análisis pasa por la geometría esos estudiantes desaparecen.
#
# Los módulos 8 y 9 tienen que usar la escalera CARTOGRÁFICA (solo lo
# que existe en el mapa), o compararían una partición real calculada
# sobre 1 065 436 estudiantes con particiones aleatorias calculadas sobre
# menos. Lo detectó el ancla de coherencia de abajo, que es justo para
# lo que estaba puesta.
#
# Y la diferencia entre las dos no se esconde: se publica. Es la cifra
# que sostiene el módulo 11 —quien no tiene polígono no sale en el mapa,
# y no salir en el mapa mueve el resultado— y se mide, no se afirma.
# ---------------------------------------------------------------------
v_mapa <- v[divipola %chin% mun$divipola]
por_dep_mapa <- v_mapa[, .(n = .N, x = mean(edu_madre), p = mean(punt_global)),
                       by = .(cod_dep = substr(divipola, 1, 2))]
r_dep_mapa <- cor(por_dep_mapa$x, por_dep_mapa$p)
r_ind_mapa <- cor(v_mapa$edu_madre, v_mapa$punt_global)
n_fuera <- nrow(v) - nrow(v_mapa)
message(sprintf("  estudiantes fuera del mapa: %s (%.5f %%); r departamental %+.5f -> %+.5f",
                format(n_fuera, big.mark = " "), 100 * n_fuera / nrow(v), r_dep, r_dep_mapa))

# La correlación de una partición: medias de zona PONDERADAS por el
# número de estudiantes. Promediar medias municipales sin peso mezclaría
# un municipio de 2 estudiantes con uno de 30 000.
r_de_zona <- function(z_mun, ponderar = TRUE) {
  dt <- data.table(z = z_mun, n = por_mun_ok$n, x = por_mun_ok$x, p = por_mun_ok$p)
  dt <- dt[!is.na(z)]
  ag <- if (ponderar)
    dt[, .(x = sum(n * x) / sum(n), p = sum(n * p) / sum(n)), by = z]
  else
    dt[, .(x = mean(x), p = mean(p)), by = z]
  if (nrow(ag) < 3) return(NA_real_)
  cor(ag$x, ag$p)
}
# Ancla de coherencia: con la partición departamental REAL, esta función
# tiene que devolver exactamente la correlación departamental CARTOGRÁFICA.
# Si no, o el ponderador está mal o los dos lados no cubren la misma
# población. La primera versión la comparaba contra `r_dep` —el de todos
# los estudiantes— y el ancla paró: la diferencia eran los huérfanos.
z_real <- as.integer(factor(substr(por_mun_ok$divipola, 1, 2)))
ancla(r_de_zona(z_real), r_dep_mapa,
      "r_de_zona() reproduce la particion departamental real", tol = 1e-9)

ESCALAS <- c(5L, 10L, 20L, 33L, 50L, 100L, 200L, 400L, 700L)

# ---------------------------------------------------------------------
# CUÁNTAS PARTICIONES POR ESCALA, y por qué 5 000.
#
# Hasta el 2026-09-24 eran 30, y el capítulo leía la tabla como «sube, hace
# cima y baja»: cima en 50 zonas y un bache en 33. Era ruido. Con 30
# particiones el error de la media (su desviación típica entre la raíz de
# 30) iba de 0.014 a 0.019 en esa zona de la curva, del tamaño de las
# diferencias que la frase leía; y el propio módulo 9, que mide las 33
# zonas con 1 000 particiones, daba 0.542 y no 0.516. Con 5 000 la curva
# tiene una sola cima, en 33 zonas, y cada paso de la subida mide más de
# tres errores de la diferencia.
#
# Las 30 no se tiran: se reproducen con su semilla de siempre y se
# publican, porque el simulador enseña las dos curvas y la lección es
# justo la diferencia entre ellas. El ancla comprueba que salen idénticas
# a las que el capítulo publicó.
# ---------------------------------------------------------------------
N_REP_CORTA <- 30L
N_REP_ESCALA <- 5000L
curva_de <- function(n_rep) lapply(ESCALAS, function(k) {
  rs <- vapply(seq_len(n_rep), function(i) {
    z <- particion_contigua(nb, k)
    r_de_zona(z[idx_ok])
  }, numeric(1))
  rs <- rs[is.finite(rs)]
  # Qué parte de las particiones cae dentro de la banda «media ± 2 desviaciones» que dibuja el gráfico (R2 · V-10):
  # la banda RESUME la nube, no la encierra, y la prosa dice cuánto de ella deja fuera con ESTA cifra.
  list(zonas = k, n_rep = length(rs), media = r10(mean(rs)), sd = r10(sd(rs)),
       ee = r10(sd(rs) / sqrt(length(rs))),
       min = r10(min(rs)), max = r10(max(rs)),
       pct_en_banda = r10(100 * mean(abs(rs - mean(rs)) <= 2 * sd(rs))))
})
set.seed(SEM_ESCALA)
curva_30 <- curva_de(N_REP_CORTA)
ancla(curva_30[[match(33L, ESCALAS)]]$media, 0.5160460159,
      "la curva de 30 particiones reproduce la publicada (33 zonas)", tol = 1e-9)
ancla(curva_30[[match(50L, ESCALAS)]]$media, 0.5392350527,
      "la curva de 30 particiones reproduce la publicada (50 zonas)", tol = 1e-9)

# 5 000 particiones por escala son unos seis minutos: se cachean. La llave
# lleva todo lo que cambia el resultado —semilla, réplicas, escalas y
# capa—, y la caché guarda además la curva de 30 con la que se generó, que
# tiene que coincidir con la de ahora o la caché no es de este grafo.
# `_banda` en la llave (R2 · V-10): la caché anterior no traía `pct_en_banda`, y con la misma semilla la curva sale
# idéntica, así que se recalcula una vez y las cifras que ya se publicaban no se mueven.
f_curva <- file.path(CACHE, sprintf("cap3_curva_escala_banda_%d_%d_%s_%d.rds", N_REP_ESCALA,
                                    SEM_ESCALA_LARGA, paste(ESCALAS, collapse = "-"), nrow(mun)))
if (file.exists(f_curva) && identical(readRDS(f_curva)$curva_30, curva_30)) {
  curva <- readRDS(f_curva)$curva
  message("  curva de ", N_REP_ESCALA, " particiones por escala: de la cache")
} else {
  message("  curva de ", N_REP_ESCALA, " particiones por escala (~6 min)...")
  set.seed(SEM_ESCALA_LARGA)
  curva <- curva_de(N_REP_ESCALA)
  saveRDS(list(curva = curva, curva_30 = curva_30), f_curva)
}

# --- La forma de la curva, resumida AQUÍ y con guarda ----------------
# Lo que el texto dice de ella: sube desde la escala más fina hasta una
# cima; cada paso de esa subida y la bajada al otro lado de la cima miden
# más de tres errores de la diferencia; por debajo de la cima la media se
# mueve menos que la dispersión entre particiones; y esa dispersión crece
# en todo el recorrido a medida que hay menos zonas.
forma_de <- function(cv) {
  m <- vapply(cv, `[[`, 0, "media"); e <- vapply(cv, `[[`, 0, "ee")
  s <- vapply(cv, `[[`, 0, "sd")
  z_paso <- diff(m) / sqrt(e[-1]^2 + e[-length(e)]^2)   # de k[i] a k[i+1] zonas
  ic <- which.max(m)
  list(m = m, e = e, s = s, z_paso = z_paso, ic = ic)
}
f <- forma_de(curva)
ic <- f$ic; nz <- length(ESCALAS)
if (ic == 1L || ic == nz)
  stop(sprintf("modulo 8: la cima de la curva cae en un extremo (%d zonas)", ESCALAS[ic]))
# Subida: de nz zonas hacia la cima la media CRECE, paso a paso, > 3 errores
z_subida <- -f$z_paso[ic:(nz - 1)]
if (any(z_subida <= 3))
  stop(sprintf("modulo 8: un paso de la subida mide %.2f errores; el texto la da por segura",
               min(z_subida)))
# La cima es cima: por debajo cae más de 3 errores. z_paso[ic - 1] va de
# ESCALAS[ic - 1] zonas a la cima, así que es positivo si la cima es más alta.
z_bajada <- f$z_paso[ic - 1L]
if (z_bajada <= 3)
  stop(sprintf("modulo 8: por debajo de la cima la media baja solo %.2f errores", z_bajada))
# A la izquierda de la cima, la media se mueve menos que una desviación típica
izq <- seq_len(ic - 1L)
if (!(diff(range(f$m[izq])) < min(f$s[izq])))
  stop("modulo 8: por debajo de la cima la media se mueve mas que la dispersion entre particiones")
# La dispersión crece en todo el recorrido al bajar el número de zonas
if (!all(diff(f$s) < 0))
  stop("modulo 8: la desviacion tipica entre particiones deja de crecer al haber menos zonas")

# Y lo que la curva de 30 decía, que el texto cuenta como aviso: la cima en
# otra escala, y un bache justo en la escala de la cima verdadera, que no
# llegaba a dos errores por ninguno de sus lados.
f30 <- forma_de(curva_30)
# Hondura del bache hacia cada vecino, en errores de la diferencia: positiva
# si el vecino está más alto (que es lo que hace de 33 zonas un bache).
z_bache <- c(abajo = -f30$z_paso[ic - 1L], arriba = f30$z_paso[ic])
if (any(z_bache <= 0))
  stop("modulo 8: la escala de la cima ya no es un bache en la curva de 30")
if (f30$ic == ic || !(f30$m[ic] < f30$m[ic - 1L] && f30$m[ic] < f30$m[ic + 1L]))
  stop("modulo 8: la curva de 30 particiones ya no pone la cima en otra escala ni el bache en la de verdad")
if (any(z_bache >= 2))
  stop(sprintf("modulo 8: el bache de la curva de 30 mide %.2f errores; el texto dice que es ruido",
               max(z_bache)))

forma <- list(
  cima_zonas = ESCALAS[ic], cima_media = r10(f$m[ic]), cima_ee = r10(f$e[ic]),
  inicio_zonas = ESCALAS[nz], inicio_media = r10(f$m[nz]),
  z_subida_min = r10(min(z_subida)), z_bajada = r10(z_bajada),
  izq_media_min = r10(min(f$m[izq])), izq_media_max = r10(max(f$m[izq])),
  sd_min = r10(f$s[nz]), sd_max = r10(f$s[1]), sd_min_zonas = ESCALAS[nz],
  sd_max_zonas = ESCALAS[1], razon_sd = r10(f$s[1] / f$s[nz]),
  ee_max = r10(max(f$e)))
forma_30 <- list(
  cima_zonas = ESCALAS[f30$ic], cima_media = r10(f30$m[f30$ic]),
  bache_zonas = ESCALAS[ic], bache_media = r10(f30$m[ic]),
  z_bache_min = r10(min(z_bache)), z_bache_max = r10(max(z_bache)),
  ee_min = r10(min(f30$e[(ic - 1L):(ic + 1L)])), ee_max = r10(max(f30$e[(ic - 1L):(ic + 1L)])))
# La banda que dibuja el simulador: media ± 2 errores, calculada aquí para
# que el navegador no sume.
# Y la que de verdad enseña el módulo (R2 · C3-09): media ± 2 desviaciones entre
# particiones, que es la DISPERSIÓN, no el error de la media. Se calculan juntas.
banda <- function(cv) lapply(cv, function(x) c(x, list(lo = r10(x$media - 2 * x$ee),
                                                        hi = r10(x$media + 2 * x$ee),
                                                        lo_sd = r10(x$media - 2 * x$sd),
                                                        hi_sd = r10(x$media + 2 * x$sd))))
curva <- banda(curva); curva_30 <- banda(curva_30)
# La banda ancha RESUME la nube de particiones; no la encierra (R2 · V-10). Con 5 zonas hay una de −0.908 y la banda
# empieza en 0.020. La prosa dice cuánto deja fuera con la cifra de aquí, y que se dibuja cortada en 1.
pct_banda <- vapply(curva, `[[`, 0, "pct_en_banda")
exige(all(pct_banda > 90) && all(pct_banda < 100) && any(vapply(curva, function(x) x$hi_sd > 1, NA)),
      "la banda de ± 2 desviaciones deja dentro a casi todas las particiones de cada escala, no a todas, y en alguna pasa de 1")
message(sprintf("  parte de las particiones dentro de la banda ± 2 desviaciones: de %.1f %% a %.1f %%",
                min(pct_banda), max(pct_banda)))

# --- LAS ZONIFICACIONES, DIBUJADAS (R2 · C3-10, 2026-12-17) ------------------
# El módulo agrupaba municipios en k zonas y el estudiante nunca veía una. Aquí
# se sortea UNA partición contigua por escala (5, 33 y 200 zonas), con su propia
# semilla para no mover ninguna cifra del capítulo, y se mide su r con la misma
# función que usa la curva. Cada zona se pinta de un color de siete, repartidos
# de modo que dos zonas vecinas nunca comparten color: así se ve dónde acaba
# una zona y empieza la siguiente. Las islas que ninguna zona alcanza quedan sin
# color, como en el resto del capítulo.
SEM_ZONAS_MAPA <- 3034L
N_COLORES_ZONA <- 7L
COLORES_ZONA <- c("#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7")
colorea_zonas <- function(z) {
  ij <- do.call(rbind, lapply(which(!is.na(z)), function(i) {
    v <- nb[[i]]; v <- v[v > 0 & !is.na(z[v]) & z[v] != z[i]]
    if (length(v)) cbind(z[i], z[v]) else NULL
  }))
  ady <- lapply(split(ij[, 2], ij[, 1]), unique)
  zs <- sort(unique(z[!is.na(z)]))
  grado <- vapply(as.character(zs), function(k) length(ady[[k]]), 0L)
  col <- setNames(rep(NA_integer_, length(zs)), as.character(zs))
  for (k in as.character(zs[order(-grado)])) {
    usados <- col[as.character(ady[[k]])]
    col[k] <- min(setdiff(seq_len(length(zs)), usados[!is.na(usados)]))
  }
  exige(max(col) <= N_COLORES_ZONA, sprintf("la particion de %d zonas necesita %d colores, y hay %d",
                                           length(zs), max(col), N_COLORES_ZONA))
  as.integer(unname(col[as.character(z)]))
}
set.seed(SEM_ZONAS_MAPA)
ZONAS_M8 <- lapply(c(5L, 33L, 200L), function(k) {
  z <- particion_contigua(nb, k)
  list(zonas = k, z = z, color = colorea_zonas(z), r = r10(r_de_zona(z[idx_ok])),
       media_escala = curva[[match(k, ESCALAS)]]$media, sd_escala = curva[[match(k, ESCALAS)]]$sd,
       n_sin_zona = sum(is.na(z)))
})
exige(all(vapply(ZONAS_M8, function(a) a$n_sin_zona, 0L) < 20L),
      "las islas sin zona son pocas en las tres particiones dibujadas")
message(sprintf("  zonificaciones dibujadas del modulo 8: %s",
                paste(vapply(ZONAS_M8, function(a) sprintf("%d zonas r %.3f (media %.3f)", a$zonas, a$r, a$media_escala), ""), collapse = " | ")))

D$m8 <- list(
  variable = "educacion de la madre (0-9) vs. puntaje global",
  n_estudiantes = nrow(v),
  n_municipios = nrow(por_mun), n_departamentos = nrow(por_dep),
  r_individuo = r10(r_ind), r_municipio = r10(r_mun), r_departamento = r10(r_dep),
  subida_ind_dep_pct = r10(100 * (r_dep / r_ind - 1)),
  # La escalera CARTOGRÁFICA: la que usan los módulos 8 y 9, porque es la
  # única que cubre la misma población que las particiones aleatorias.
  cartografica = list(
    n_estudiantes = nrow(v_mapa),
    n_fuera_del_mapa = n_fuera,
    pct_fuera = r10(100 * n_fuera / nrow(v)),
    r_individuo = r10(r_ind_mapa),
    r_departamento = r10(r_dep_mapa),
    desvio_departamental = r10(r_dep - r_dep_mapa)),
  curva = curva, n_rep = N_REP_ESCALA, escalas = as.integer(ESCALAS),
  forma = forma,
  # La curva con 30 particiones por escala, la que el capítulo publicó hasta
  # el 2026-09-24. Se enseña al lado de la buena: es el aviso.
  curva_30 = curva_30, n_rep_30 = N_REP_CORTA, forma_30 = forma_30,
  # Las dos escaleras: en la primera cada unidad cuenta uno; en la segunda,
  # lo que sus estudiantes.
  ponderada = list(r_municipio = r10(r_mun_p), r_departamento = r10(r_dep_p)),
  mecanismo = mecanismo,
  # La parte de la varianza del puntaje que hay entre municipios.
  var_total = r10(var(v$punt_global)),
  var_entre_municipios = r10(sum(por_mun$n * (por_mun$p - mean(v$punt_global))^2) / (nrow(v) - 1)),
  pct_var_entre = r10(100 * sum(por_mun$n * (por_mun$p - mean(v$punt_global))^2) /
                        ((nrow(v) - 1) * var(v$punt_global))))
message(sprintf("  varianza entre municipios: %.5f %% del total", D$m8$pct_var_entre))
for (i in seq_along(curva))
  message(sprintf("    %4d zonas  r = %+.5f  (sd %.5f, ee %.5f, %d rep.)   con %d: %+.5f (ee %.5f)",
                  curva[[i]]$zonas, curva[[i]]$media, curva[[i]]$sd, curva[[i]]$ee,
                  curva[[i]]$n_rep, N_REP_CORTA, curva_30[[i]]$media, curva_30[[i]]$ee))
message(sprintf("  cima en %d zonas; subida con pasos de al menos %.2f errores; bache de la curva de %d: %.2f y %.2f errores",
                forma$cima_zonas, forma$z_subida_min, N_REP_CORTA,
                forma_30$z_bache_min, forma_30$z_bache_max))

# =====================================================================
# I. MÓDULO 9 — MAUP II, el efecto zonificación
#
# MISMA escala —33 zonas—, distinta partición. Dos distribuciones: una de
# particiones CONTIGUAS y otra de particiones ARBITRARIAS. Lo único que
# distingue a las dos familias es la contigüidad: número de zonas, municipios
# y manera de calcular la media son los mismos.
# =====================================================================
message("I. modulo 9 - MAUP, efecto zonificacion")

# Cada partición se mide DOS veces: con las medias de zona ponderadas por el
# número de estudiantes y sin ponderar. Hasta el 2026-12-14 el capítulo lo
# presentaba como la PRUEBA de que la diferencia entre las dos familias la
# causa el ponderador, y la cifra decía lo contrario: al quitarlo la brecha
# se duplica (de 0,147 a 0,291). El ponderador mueve a las dos familias —dice
# qué municipios cuentan más— y no puede explicar lo que las separa.
#
# En qué se diferencian se mide con la descomposición del módulo 8, ahora de
# municipios a zonas. OJO CON LA CUENTA, que son tres distintas (2026-12-15):
#   1. las r publicadas: la media de cada zona pesa a sus estudiantes, y
#      después CADA ZONA CUENTA UNA VEZ en la correlación;
#   2. la identidad r·c/√(ab) por estudiantes: cada zona pesa por los suyos;
#   3. la identidad contando municipios: cada zona pesa por cuántos tiene.
# La identidad vale en la 2 y en la 3, no en la 1. La ronda 1 explicó la 1 con
# las partes de la 3 y leyó como conservación lo que era una coincidencia (la r
# de los municipios por estudiantes, 0,674, cerca de la media de las
# arbitrarias, 0,688, que cuenta zonas: con 10 o con 400 zonas no se parecen).
# Se publican las dos descomposiciones y se comparan familias DENTRO de cada una.
parte_zonas <- function(z, w) {
  dt <- data.table(z = z, w = w, x = por_mun_ok$x, p = por_mun_ok$p)[!is.na(z)]
  dt[, c("x", "p") := .(x - sum(w * x) / sum(w), p - sum(w * p) / sum(w))]
  ag <- dt[, .(m = sum(w), x = sum(w * x) / sum(w), p = sum(w * p) / sum(w)), by = z]
  ent <- c(sum(ag$m * ag$x^2), sum(ag$m * ag$p^2), sum(ag$m * ag$x * ag$p))
  tot <- c(sum(dt$w * dt$x^2), sum(dt$w * dt$p^2), sum(dt$w * dt$x * dt$p))
  f <- ent / tot
  c(100 * f, ent[3] / sqrt(ent[1] * ent[2]), f[3] / sqrt(f[1] * f[2]))
}
UNO <- rep(1, nrow(por_mun_ok))
mide_particion <- function(z) c(r_de_zona(z, TRUE), r_de_zona(z, FALSE),
                                parte_zonas(z, por_mun_ok$n), parte_zonas(z, UNO))
message(sprintf("  %d particiones contiguas de %d zonas...", N_PARTICIONES, N_ZONAS))
set.seed(SEM_PART_CONT)
ZC <- vector("list", N_PARTICIONES)   # las particiones completas, para dibujar la de r mas baja y la de r mas alta
mc <- vapply(seq_len(N_PARTICIONES), function(i) {
  zc <- particion_contigua(nb, N_ZONAS)
  ZC[[i]] <<- zc
  mide_particion(zc[idx_ok])
}, numeric(12))
r_cont <- mc[1, ]; r_cont_sp <- mc[2, ]
n_no_asignados <- {
  set.seed(SEM_PART_CONT)
  z1 <- particion_contigua(nb, N_ZONAS)
  sum(is.na(z1))
}

message(sprintf("  %d particiones arbitrarias de %d zonas...", N_PARTICIONES, N_ZONAS))
set.seed(SEM_PART_ARB)
tam_real <- as.integer(table(z_real))
ZA1 <- NULL                           # la primera partición arbitraria, para dibujarla
ma <- vapply(seq_len(N_PARTICIONES), function(i) {
  # Se conservan los TAMAÑOS de los departamentos reales, para que la
  # única diferencia con la partición real sea cuáles municipios van
  # juntos, no cuántos.
  z <- rep(seq_along(tam_real), tam_real)[sample(nrow(por_mun_ok))]
  if (i == 1L) ZA1 <<- z
  mide_particion(z)
}, numeric(12))
r_arb <- ma[1, ]; r_arb_sp <- ma[2, ]
cuenta <- function(m, i) c(partes(rowMeans(m[i + 0:2, ])), list(
  r_identidad = r10(mean(m[i + 3, ])), factor = r10(mean(m[i + 4, ])),
  pct_factor_menor_1 = r10(100 * mean(m[i + 4, ] < 1))))
una <- function(v) c(partes(v[1:3]), list(r_identidad = r10(v[4]), factor = r10(v[5])))
partes_zonas <- list(
  contiguas   = list(por_estudiantes = cuenta(mc, 3L), por_municipios = cuenta(mc, 8L)),
  arbitrarias = list(por_estudiantes = cuenta(ma, 3L), por_municipios = cuenta(ma, 8L)),
  real        = list(por_estudiantes = una(parte_zonas(z_real, por_mun_ok$n)),
                     por_municipios = una(parte_zonas(z_real, UNO))))
# Las piezas que se agrupan: los municipios del mapa, con y sin pesos.
r_piezas_p <- r_pesada(por_mun_ok$x, por_mun_ok$p, por_mun_ok$n)
r_piezas_s <- cor(por_mun_ok$x, por_mun_ok$p)
ancla(partes_zonas$real$por_estudiantes$r_identidad,
      r10(r_piezas_p * partes_zonas$real$por_estudiantes$factor), "la identidad r c / raiz(ab), de municipios a zonas", tol = 1e-8)
brecha_p <- mean(r_arb) - mean(r_cont); brecha_s <- mean(r_arb_sp) - mean(r_cont_sp)
exige(brecha_p > 0.1 && brecha_s > 1.5 * brecha_p,
      "las arbitrarias dan mas con y sin ponderador, y sin el la brecha crece")
exige(abs(mean(r_arb_sp) - r_piezas_s) < 0.05,
      "contando municipios, repartirlos al azar conserva su correlacion")
pz_cu <- function(fam, cta) partes_zonas[[fam]][[cta]]
for (cta in c("por_estudiantes", "por_municipios"))
  exige(pz_cu("arbitrarias", cta)$factor - pz_cu("contiguas", cta)$factor > 0.15,
        paste("con vecinos queda entre zonas menos covarianza, en proporcion a las varianzas,", cta))
exige(pz_cu("contiguas", "por_estudiantes")$factor < 1 && pz_cu("contiguas", "por_estudiantes")$pct_factor_menor_1 < 95 &&
        pz_cu("arbitrarias", "por_estudiantes")$factor > 1.1,
      "por estudiantes, c / raiz(ab) es menor que 1 de media en las contiguas, no en todas, y mayor en las arbitrarias")
exige(diff(range(unlist(pz_cu("arbitrarias", "por_municipios")[c("edu", "puntaje", "cov")]))) < 0.5,
      "contando municipios, al azar las tres partes son iguales")
exige(r_de_zona(z_real, FALSE) > 0.3 && abs(partes_zonas$real$por_municipios$r_identidad) < 0.1,
      "con los departamentos y sin pesos, contar zonas y contar municipios no dan lo mismo")
# Con pesos, la media de las arbitrarias depende de cuántas zonas se hagan: por
# eso no puede leerse como «la relación que ya había».
ARB_ZONAS <- c(10L, 33L, 100L, 400L)
set.seed(SEM_ARB_ESCALA)
arb_zonas <- lapply(ARB_ZONAS, function(k) {
  r <- vapply(seq_len(N_PARTICIONES), function(i) r_de_zona(sample(rep_len(seq_len(k), nrow(por_mun_ok)))), numeric(1))
  list(zonas = k, n_rep = N_PARTICIONES, media = r10(mean(r)), sd = r10(sd(r)))
})
exige(all(diff(vapply(arb_zonas, `[[`, 0, "media")) < 0) && arb_zonas[[1]]$media - arb_zonas[[4]]$media > 0.15,
      "con pesos, la r de las zonas al azar baja al haber mas zonas")

# El efecto zonificación frente al error de muestreo de una correlación con 33
# unidades (la z de Fisher, la que usa cor.test): son del mismo orden. La
# pregunta 7 del quiz decía que la zonificación mueve r «mucho más que
# cualquier error de muestreo», y no.
r_m <- mean(r_cont)
ic_m <- tanh(atanh(r_m) + c(-1, 1) * qnorm(0.95) / sqrt(N_ZONAS - 3))
muestreo <- list(n = N_ZONAS, r = r10(r_m), lo90 = r10(ic_m[1]), hi90 = r10(ic_m[2]),
                 ancho90 = r10(diff(ic_m)), ee = r10((1 - r_m^2) / sqrt(N_ZONAS - 1)))
exige(muestreo$ancho90 > diff(quantile(r_cont, c(0.05, 0.95))),
      "el 90 % central de los trazados no es mas ancho que el error de muestreo con 33 unidades")
# El recorrido crece con el numero de sorteos: el de las 200 primeras.
rec_200 <- diff(range(r_cont[1:200]))
exige(diff(range(r_cont)) - rec_200 > 0.02, "el recorrido depende de cuantas particiones se sortean")

pctl <- function(x, v) 100 * mean(x <= v)
# Dos medidas de la misma cosa con sorteos distintos: la curva del módulo 8
# en 33 zonas y las 1 000 particiones contiguas de aquí. Tienen que
# coincidir dentro de su error. Con la curva de 30 coincidían por
# accidente de anchura —su error era de 0.019—; con la de 5 000 la
# comparación ya discrimina, y es la que el módulo 8 cita.
c33 <- curva[[match(N_ZONAS, ESCALAS)]]
ee_cont <- sd(r_cont) / sqrt(length(r_cont))
z_coher <- (c33$media - mean(r_cont)) / sqrt(c33$ee^2 + ee_cont^2)
if (abs(z_coher) > 3)
  stop(sprintf("modulo 9: la media de sus 33 zonas (%.5f) y la de la curva del modulo 8 (%.5f) difieren %.2f errores",
               mean(r_cont), c33$media, z_coher))

D$m9 <- list(
  n_particiones = N_PARTICIONES, n_zonas = N_ZONAS,
  coherencia_curva = list(media_curva = c33$media, ee_curva = c33$ee,
                          n_rep_curva = c33$n_rep, ee_contiguas = r10(ee_cont),
                          z = r10(z_coher)),
  # La referencia es la departamental CARTOGRÁFICA: es la única que cubre
  # la misma población que las 2 000 particiones aleatorias.
  r_real = r10(r_dep_mapa),
  r_real_todos = r10(r_dep),
  no_asignados_por_islas = n_no_asignados,
  contiguas = list(
    media = r10(mean(r_cont)), sd = r10(sd(r_cont)),
    min = r10(min(r_cont)), max = r10(max(r_cont)),
    q05 = r10(quantile(r_cont, 0.05)), q50 = r10(median(r_cont)),
    q95 = r10(quantile(r_cont, 0.95)),
    percentil_real = r10(pctl(r_cont, r_dep_mapa)),
    n_por_encima = sum(r_cont > r_dep_mapa)),
  arbitrarias = list(
    media = r10(mean(r_arb)), sd = r10(sd(r_arb)),
    min = r10(min(r_arb)), max = r10(max(r_arb)),
    q05 = r10(quantile(r_arb, 0.05)), q50 = r10(median(r_arb)),
    q95 = r10(quantile(r_arb, 0.95)),
    percentil_real = r10(pctl(r_arb, r_dep_mapa)),
    n_por_encima = sum(r_arb > r_dep_mapa)),
  # El histograma que dibuja el navegador, precalculado
  hist_contiguas = local({
    h <- hist(r_cont, breaks = 30, plot = FALSE)
    list(cortes = r10(h$breaks), conteo = as.integer(h$counts))
  }),
  hist_arbitrarias = local({
    h <- hist(r_arb, breaks = 30, plot = FALSE)
    list(cortes = r10(h$breaks), conteo = as.integer(h$counts))
  }),
  # El recorrido total: el mismo dato, la misma escala, y la correlación
  # va de aquí a aquí solo cambiando dónde se trazan las fronteras.
  recorrido_contiguas = r10(max(r_cont) - min(r_cont)),
  # ... y depende de cuántas se sorteen; el 90 % central, no.
  recorrido_200 = r10(rec_200),
  ancho90_contiguas = r10(unname(diff(quantile(r_cont, c(0.05, 0.95))))),
  muestreo = muestreo,
  tam_zonas_reales = list(min = min(tam_real), max = max(tam_real),
                          mediana = r10(median(tam_real))),
  # La correlación de las piezas y la parte de cada cantidad que queda entre
  # zonas, con las dos cuentas en que vale la identidad del módulo 8.
  piezas = list(r_ponderada = r10(r_piezas_p), r_sin_ponderar = r10(r_piezas_s), n_municipios = nrow(por_mun_ok)),
  partes_entre_zonas = partes_zonas,
  arbitrarias_por_zonas = arb_zonas,
  # Las mismas particiones, con las medias de zona sin ponderar.
  sin_ponderar = list(
    contiguas_media = r10(mean(r_cont_sp)), contiguas_sd = r10(sd(r_cont_sp)),
    arbitrarias_media = r10(mean(r_arb_sp)), arbitrarias_sd = r10(sd(r_arb_sp)),
    real = r10(r_de_zona(z_real, FALSE)),
    # A cuántas desviaciones de la media de las contiguas queda el real: con
    # pesos está en medio; sin ellos, no.
    real_desviaciones = r10((r_de_zona(z_real, FALSE) - mean(r_cont_sp)) / sd(r_cont_sp)),
    # La brecha entre contiguas y arbitrarias, con y sin ponderador
    brecha_ponderada = r10(mean(r_arb) - mean(r_cont)),
    brecha_sin_ponderar = r10(mean(r_arb_sp) - mean(r_cont_sp))))
message(sprintf("  contiguas : media %+.5f  sd %.5f  [%+.5f, %+.5f]  · la real esta en el percentil %.5f",
                mean(r_cont), sd(r_cont), min(r_cont), max(r_cont), D$m9$contiguas$percentil_real))
message(sprintf("  arbitrarias: media %+.5f  sd %.5f  [%+.5f, %+.5f]  · la real esta en el percentil %.5f",
                mean(r_arb), sd(r_arb), min(r_arb), max(r_arb), D$m9$arbitrarias$percentil_real))

# --- LAS ZONIFICACIONES DEL MÓDULO 9, DIBUJADAS (R2 · C3-10) ---------------
# Los 33 departamentos reales, la partición contigua de r más baja y la de r más
# alta de las 1 000, y la primera de las arbitrarias: las cuatro con 33 zonas. La
# r que se rotula es la que midió el sorteo con `r_de_zona`, y aquí se vuelve a
# calcular desde la partición que se dibuja.
zona_real_full <- as.integer(factor(mun$cod_dep))
i_cmin <- which.min(r_cont); i_cmax <- which.max(r_cont)
za_full <- rep(NA_integer_, nrow(mun)); za_full[idx_ok] <- ZA1
exige(abs(r_de_zona(ZC[[i_cmin]][idx_ok]) - r_cont[i_cmin]) < 1e-9 &&
        abs(r_de_zona(ZC[[i_cmax]][idx_ok]) - r_cont[i_cmax]) < 1e-9 &&
        abs(r_de_zona(ZA1) - r_arb[1]) < 1e-9 && abs(r_de_zona(zona_real_full[idx_ok]) - r_dep_mapa) < 1e-9,
      "las cuatro particiones dibujadas del modulo 9 reproducen las r que se les atribuyen")
mk_zonas <- function(id, etiqueta, z, r, color) list(
  id = id, etiqueta = etiqueta, z = z, color = color, r = r10(r),
  zonas = length(unique(z[!is.na(z)])), n_sin_zona = sum(is.na(z)))
ZONAS_M9 <- list(
  mk_zonas("real", "los departamentos reales", zona_real_full, r_dep_mapa, colorea_zonas(zona_real_full)),
  mk_zonas("min", "la contigua de r más baja", ZC[[i_cmin]], r_cont[i_cmin], colorea_zonas(ZC[[i_cmin]])),
  mk_zonas("max", "la contigua de r más alta", ZC[[i_cmax]], r_cont[i_cmax], colorea_zonas(ZC[[i_cmax]])),
  # Las arbitrarias no son contiguas: dos zonas "vecinas" lo son casi todas, no hay
  # coloreado que las separe, y el color solo reparte siete tonos entre las 33.
  mk_zonas("arbitraria", "una arbitraria", za_full, r_arb[1],
           ifelse(is.na(za_full), NA_integer_, ((za_full - 1L) %% N_COLORES_ZONA) + 1L)))
exige(all(vapply(ZONAS_M9, function(a) a$zonas, 0L) == N_ZONAS),
      "las cuatro particiones dibujadas del modulo 9 tienen 33 zonas")
D$m9$mapa_zonas <- lapply(ZONAS_M9, function(a) a[c("id", "etiqueta", "zonas", "r", "n_sin_zona")])
D$m8$mapa_zonas <- lapply(ZONAS_M8, function(a) a[c("zonas", "r", "media_escala", "sd_escala", "n_sin_zona")])

# EL MISMO EJE PARA LAS DOS FAMILIAS (R2 · C3-29): una sola serie de cortes para
# las contiguas y las arbitrarias, con y sin el ponderador. Antes cada
# histograma traía los suyos, y al conmutar el trazado real saltaba de lugar y no
# se veía que las arbitrarias dan MÁS.
h_lo <- floor(min(r_cont, r_arb, r_cont_sp, r_arb_sp) * 20) / 20
h_hi <- ceiling(max(r_cont, r_arb, r_cont_sp, r_arb_sp) * 20) / 20
cortes_h <- seq(h_lo, h_hi, by = 0.05)
cuenta_h <- function(r) as.integer(hist(r, breaks = cortes_h, right = FALSE, plot = FALSE)$counts)
hist_comun <- list(
  ancho = 0.05, cortes = r10(cortes_h),
  contiguas = cuenta_h(r_cont), arbitrarias = cuenta_h(r_arb),
  contiguas_sin_ponderar = cuenta_h(r_cont_sp), arbitrarias_sin_ponderar = cuenta_h(r_arb_sp))
exige(all(vapply(hist_comun[c("contiguas", "arbitrarias", "contiguas_sin_ponderar", "arbitrarias_sin_ponderar")],
                 sum, 0L) == N_PARTICIONES),
      "los cuatro histogramas del eje comun cuentan las 1 000 particiones")
D$m9$hist_comun <- hist_comun

# --- Gerrymandering: la rejilla sintética -----------------------------
# 5x5 electores, 16 de 25 (64 %) del partido A, en 5 distritos de 5 casillas. El
# clásico: la misma población da a A 2, 3 o 4 escaños de 5 según cómo se corte.
# No lleva dato real a propósito: es una demostración de aritmética, y
# mezclarla con geografía colombiana la volvería una acusación.
LADO <- 5L; N_DIST <- 5L; POR_DIST <- 5L
rej <- matrix(c(
  1,1,0,0,0,
  1,1,0,0,0,
  1,1,1,0,0,
  1,1,1,1,0,
  1,1,1,1,1), nrow = LADO, byrow = TRUE)
voto <- as.integer(t(rej))                 # orden por filas, 1-basado
pct_A <- mean(voto)

# Vecindad de torre sobre la rejilla
vec_rej <- lapply(seq_len(LADO * LADO), function(i) {
  f <- (i - 1) %/% LADO + 1; c0 <- (i - 1) %% LADO + 1
  v <- c(if (f > 1) i - LADO, if (f < LADO) i + LADO,
         if (c0 > 1) i - 1, if (c0 < LADO) i + 1)
  as.integer(v)
})

# Todos los conjuntos de `k` casillas conexas (vecindad de torre) que contienen a `s` y solo
# usan casillas libres: se crecen de una en una y se descartan los repetidos.
conexos <- function(s, libres, k) {
  nivel <- list(s)
  for (paso in seq_len(k - 1L)) {
    sig <- list()
    for (S in nivel) {
      vecinos <- setdiff(intersect(unique(unlist(vec_rej[S])), libres), S)
      for (v in vecinos) sig[[length(sig) + 1L]] <- sort(c(S, v))
    }
    nivel <- unique(sig)
  }
  nivel
}

# LA ENUMERACIÓN EXHAUSTIVA de los trazados contiguos en 5 distritos de 5 casillas. El
# distrito que contiene a la primera casilla sin asignar queda determinado por su forma, así
# que cada trazado sale UNA sola vez, con los distritos numerados por su primera casilla, y
# no hay nada que sortear: son 4 006, y se cuentan todos.
#
# Por qué ya no se sortea (2026-10-01): la primera versión de este bloque crecía distritos al
# azar durante 200 000 intentos y publicaba las FRECUENCIAS de los 15 409 que salían válidos
# (1.82 / 65.97 / 32.21 %). Esas frecuencias eran del muestreador, no del problema: crecer un
# distrito casilla a casilla reparte la probabilidad de otra forma que «todos los trazados
# valen lo mismo», y contra la enumeración (3.34 / 73.49 / 23.17 %) el resultado de 2
# escaños aparecía con 0.54 veces su peso real y el de 4 con 1.39 veces. El capítulo no
# sortea el mapa; cuenta cuántos hay.
enumera_trazados <- function(z, d) {
  libres <- which(is.na(z))
  if (!length(libres)) return(list(z))
  salida <- list()
  for (S in conexos(libres[1], libres, POR_DIST)) {
    z2 <- z; z2[S] <- d
    salida <- c(salida, enumera_trazados(z2, d + 1L))
  }
  salida
}

trazados <- enumera_trazados(rep(NA_integer_, LADO * LADO), 1L)
if (!length(trazados)) stop("la enumeracion de trazados de la rejilla no encontro ninguno")
for (z in trazados) {
  tam <- as.integer(table(z))
  if (length(tam) != N_DIST || !all(tam == POR_DIST))
    stop("trazado de gerrymandering con distritos de tamano desigual: ", paste(tam, collapse = "/"))
}
escanos <- vapply(trazados, function(z)
  sum(vapply(seq_len(N_DIST), function(d) mean(voto[z == d]) > 0.5, logical(1))), integer(1))

# Un trazado por cada resultado alcanzable, para que el simulador pueda pintarlos. No salen de
# mi mano ni de un sorteo: de cada resultado se toma el de MENOR PERÍMETRO (pares de casillas
# vecinas en distritos distintos: el más compacto) y, a igual perímetro, el menor por orden
# lexicográfico de su vector de distritos (no depende del orden en que se enumere).
pares_vec <- do.call(rbind, lapply(seq_len(LADO * LADO), function(i) {
  v <- vec_rej[[i]][vec_rej[[i]] > i]; cbind(rep(i, length(v)), v) }))
perimetro <- vapply(trazados, function(z) sum(z[pares_vec[, 1]] != z[pares_vec[, 2]]), numeric(1))
elegidos <- vapply(sort(unique(escanos)), function(e) {
  w <- which(escanos == e); w <- w[perimetro[w] == min(perimetro[w])]
  mat <- as.data.frame(t(vapply(trazados[w], identity, integer(LADO * LADO))))
  w[do.call(order, mat)[1]] }, integer(1))

tabla_e <- table(factor(escanos, levels = 0:N_DIST))
D$m9$gerrymandering <- list(
  lado = LADO, n_distritos = N_DIST, casillas_por_distrito = POR_DIST,
  pct_A = r10(100 * pct_A), n_A = sum(voto), n_B = sum(voto == 0),
  rejilla = voto,
  # TODOS los trazados contiguos posibles, enumerados (no una muestra).
  n_trazados = length(trazados),
  escanos_min = min(escanos), escanos_max = max(escanos),
  escanos_proporcionales = r10(N_DIST * pct_A),
  distribucion = lapply(0:N_DIST, function(e)
    list(escanos = e, n = as.integer(tabla_e[as.character(e)]),
         pct = r10(100 * as.integer(tabla_e[as.character(e)]) / length(trazados)))),
  # `votos_A` por distrito: el tablero del módulo los LEE, no los cuenta en el navegador (una cifra que
  # calcula el navegador no la ve ningún auditor de prosa).
  ejemplos = lapply(elegidos, function(i)
    list(escanos_A = escanos[i], escanos_B = N_DIST - escanos[i], particion = as.integer(trazados[[i]]),
         votos_A = vapply(seq_len(N_DIST), function(d) sum(voto[trazados[[i]] == d]), integer(1)))))
message(sprintf("  gerrymandering: A tiene el %.5f %% de los votos; hay %d trazados contiguos (enumerados todos)",
                100 * pct_A, length(trazados)))
message(sprintf("    saca entre %d y %d escanos de %d (proporcional serian %.5f)",
                min(escanos), max(escanos), N_DIST, N_DIST * pct_A))

# =====================================================================
# J. MÓDULO 10 — La falacia ecológica
#
# Robinson (1950). Aquí se mide sobre el propio dato: el barrido de
# umbral que T0.4 dejó, más la nube individual contra la agregada.
#
# LO QUE NO SE HACE: publicar las cifras del artículo de Robinson de
# memoria. El capítulo cita el trabajo como origen del concepto —eso es
# una referencia— y todas las MAGNITUDES que publica salen de aquí.
# =====================================================================
message("J. modulo 10 - la falacia ecologica")

UMBRALES <- c(0L, 10L, 30L, 100L, 300L, 1000L)
barrido <- lapply(UMBRALES, function(u) {
  s <- por_mun[n >= u]
  list(umbral = u, n_municipios = nrow(s), r = r10(cor(s$x, s$p)))
})
r_pond <- r_mun_p

# La nube individual es demasiado grande para el navegador: se resume en
# la media del puntaje por cada nivel de educación de la madre, con su
# n y su desviación. Es el dato individual, no una muestra de él.
nube_ind <- v[, .(n = .N, media = r10(mean(punt_global)), sd = r10(sd(punt_global))),
              by = edu_madre][order(edu_madre)]

# LA NUBE AGREGADA, que el simulador del módulo 10 promete en su título («la
# nube individual contra la nube agregada») y en su pie, y que hasta el
# 2026-10-27 no dibujaba: solo daba su r en la lectura. Cada municipio y cada
# departamento es un punto —nivel educativo medio de la madre, puntaje medio—
# con su n, que el navegador usa para el tamaño. Van redondeados a lo que se
# ve (3 decimales de nivel, 1 de puntaje): el auditor recalcula las r desde
# estos puntos, y tienen que salir a menos de 1e-3 de las publicadas.
nube_de <- function(d) {
  d <- d[order(d[[1]])]
  list(x = round(d$x, 3), p = round(d$p, 1), n = d$n)
}

D$m10 <- list(
  r_individuo = r10(r_ind),
  r_municipio = r10(r_mun),
  r_municipio_ponderado = r10(r_pond),
  r_departamento = r10(r_dep),
  barrido = barrido,
  nube_individual = lapply(seq_len(nrow(nube_ind)), function(i)
    list(nivel = nube_ind$edu_madre[i], n = nube_ind$n[i],
         media = nube_ind$media[i], sd = nube_ind$sd[i])),
  niveles_edu = names(EDU_MADRE),
  nube_municipal = nube_de(por_mun),
  nube_departamental = nube_de(por_dep),
  # Lo que la agregación destruye, en una cifra
  pct_var_dentro = r10(100 - D$m8$pct_var_entre))
message(sprintf("  barrido: %s", paste(vapply(barrido, function(b)
  sprintf("n>=%d:%+.4f", b$umbral, b$r), character(1)), collapse = "  ")))

# =====================================================================
# K. MÓDULO 11 — Cartografía y ética
#
# La regla del §6 del plan: análisis, no editorial. Aquí eso significa
# que la lección técnica —el sesgo entra por la unidad geográfica— va
# MEDIDA y por delante, y los dos casos históricos que no se pueden
# medir desde aquí entran declarados como cita.
# =====================================================================
message("K. modulo 11 - cartografia y etica")

# --- El caso de aviso: el estrato -----------------------------------
# T0.4 lo congeló como caso de aviso porque su correlación municipal
# depende del umbral. Con todos los municipios la r es negativa pero no se
# distingue de cero, y la correlación fuerte aparece solo al quedarse con los
# grandes, que es quitar casi nueve de cada diez: se publica el intervalo del
# 95 % de cada r (cor.test) y cuántos municipios se quedan fuera. El capítulo
# decía que el signo lo decidía «un puñado de municipios diminutos».
ve <- s11[!is.na(estrato) & !is.na(punt_global) & !is.na(divipola),
          .(divipola, estrato, punt_global)]
est_mun <- ve[, .(n = .N, x = mean(estrato), p = mean(punt_global)), by = divipola]
barrido_est <- lapply(UMBRALES, function(u) {
  s <- est_mun[n >= u]
  ct <- cor.test(s$x, s$p)
  ic <- ct$conf.int
  list(umbral = u, n_municipios = nrow(s), n_fuera = nrow(est_mun) - nrow(s),
       r = r10(cor(s$x, s$p)), lo = r10(ic[1]), hi = r10(ic[2]), p = r10(ct$p.value))
})
ic_de <- function(u) barrido_est[[match(u, UMBRALES)]]
exige(all(vapply(c(0L, 10L, 30L), function(u) ic_de(u)$lo < 0 && ic_de(u)$hi > 0, NA)) &&
        ic_de(300L)$lo > 0 && ic_de(1000L)$lo > 0,
      "sin filtrar, la r del estrato no se distingue de cero; con los grandes, si")
# R3 · V-15: el intervalo sin filtrar roza el cero. El p del mismo `cor.test` lo dice con un número, y el que lee no tiene
# que adivinar «no se distingue de cero» a partir de dos extremos: -0.116 y 0.001.
exige(ic_de(0L)$p > 0.05 && ic_de(0L)$p < 0.10 && ic_de(300L)$p < 0.05 && ic_de(1000L)$p < 0.05,
      "el p de la r municipal sin filtrar queda justo por encima de 0.05 (el intervalo roza el cero), y los de 300 y 1000 por debajo")
r_est_sin <- cor(est_mun$x, est_mun$p)
r_est_1000 <- cor(est_mun[n >= 1000]$x, est_mun[n >= 1000]$p)

# --- Quien no tiene polígono no sale en el mapa ----------------------
casos <- jsonlite::fromJSON(file.path(PROC, "casos_territoriales.json"),
                            simplifyVector = FALSE)
# R4 · T4.2 (A-068, A-102): el archivo trae dos campos de prosa (`que_pasa`, `consecuencia`) que ninguna página lee y que
# afirman lo que ninguna fuente leída dice («tres entidades del Estado, tres respuestas»; «el territorio quedó dentro de
# Barrancominas»; «el DIVIPOLA vigente retiró el código»). Un campo muerto con una afirmación sin fuente se publica igual
# en el JSON incrustado de la página, así que aquí se quitan; el resto (códigos, polígono y los dos conteos de estudiantes)
# pasa tal cual.
casos <- lapply(casos, function(x) x[setdiff(names(x), c("que_pasa", "consecuencia"))])
exige(length(casos) == 2L && identical(vapply(casos, function(x) x$nombre, ""), c("Belen de Bajira", "Mapiripana")) &&
        identical(casos[[2]]$codigo_usado_por_icfes, "94663") &&
        all(c("estudiantes_saber11_20224", "estudiantes_con_estrato") %in% names(casos[[1]])) &&
        all(vapply(casos, function(x) !any(c("que_pasa", "consecuencia") %in% names(x)), TRUE)),
      "los dos casos territoriales pasan sin sus dos campos de prosa y con todo lo demás (Belén de Bajirá y Mapiripana, 94663)")
# Estudiantes cuyo código de municipio no empareja con ningún polígono
cod_mapa <- mun$divipola
huerfanos <- s11[!is.na(divipola) & !divipola %chin% cod_mapa,
                 .(n = .N), by = divipola][order(-n)]
n_huerfanos <- sum(huerfanos$n)

# --- El tipo de entidad territorial ---------------------------------
# La brecha que T0.4 midió: municipio contra área no municipalizada.
tipo_dt <- data.table(divipola = mun$divipola, tipo = mun$tipo)
por_tipo <- merge(v[, .(divipola, punt_global)], tipo_dt, by = "divipola")[
  , .(n = .N, media = r10(mean(punt_global)), sd = r10(sd(punt_global))), by = tipo]
sin_estudiantes <- tipo_dt[!divipola %chin% unique(v$divipola), .N, by = tipo]
# R3 · T3.2 (lec:C3-16): cuántas unidades hay de cada tipo, y cuántas aportan estudiantes, para que la prosa
# defina los tipos con las cifras de la hoja de fuentes y no de memoria. Y que el tipo «sin clasificar» es
# UNA unidad, Mapiripana (el código 94663, que el DIVIPOLA vigente no lista), que es lo que dice precalculo/FUENTES.md.
unid_tipo <- tipo_dt[, .(unidades = .N, con_estudiantes = sum(divipola %chin% unique(v$divipola))), by = tipo]
por_tipo <- merge(por_tipo, unid_tipo, by = "tipo", sort = FALSE)
por_tipo <- por_tipo[match(c("Municipio", "Isla", "Área no municipalizada", "Sin clasificar en DIVIPOLA vigente"), tipo)]
exige(identical(por_tipo$tipo, c("Municipio", "Isla", "Área no municipalizada", "Sin clasificar en DIVIPOLA vigente")) &&
        sum(por_tipo$n) == sum(v$divipola %chin% tipo_dt$divipola) &&
        por_tipo[tipo == "Isla"]$unidades == 1L && por_tipo[tipo == "Área no municipalizada"]$unidades == 18L &&
        por_tipo[tipo == "Sin clasificar en DIVIPOLA vigente"]$unidades == 1L &&
        tipo_dt[tipo == "Isla"]$divipola == "88001" &&
        identical(tipo_dt[tipo == "Sin clasificar en DIVIPOLA vigente"]$divipola, "94663") &&
        por_tipo[tipo == "Sin clasificar en DIVIPOLA vigente"]$n == sum(v$divipola == "94663") &&
        sum(por_tipo$unidades) == nrow(tipo_dt),
      "los cuatro tipos de entidad: una isla (San Andres), 18 areas no municipalizadas, y una unidad sin clasificar que es Mapiripana (94663)")

D$m11 <- list(
  estrato = list(
    n_estudiantes = nrow(ve), n_municipios = nrow(est_mun),
    barrido = barrido_est,
    r_sin_umbral = r10(r_est_sin), r_umbral_1000 = r10(r_est_1000),
    n_municipios_umbral_1000 = nrow(est_mun[n >= 1000]),
    pct_fuera_umbral_1000 = r10(100 * mean(est_mun$n < 1000))),
  sin_poligono = list(
    n_estudiantes = n_huerfanos,
    # Lo que cuesta no estar en el mapa, medido sobre el resultado y no
    # sobre el censo: la correlación departamental se mueve esto al pasar
    # de "todos los estudiantes" a "los que caen en algún polígono".
    r_departamental_todos = r10(r_dep),
    r_departamental_mapa = r10(r_dep_mapa),
    desvio_departamental = r10(r_dep - r_dep_mapa),
    n_estudiantes_perdidos_escalera = n_fuera,
    pct_cohorte = r10(100 * n_huerfanos / nrow(s11)),
    n_codigos = nrow(huerfanos),
    codigos = lapply(seq_len(min(5, nrow(huerfanos))), function(i)
      list(divipola = huerfanos$divipola[i], n = huerfanos$n[i])),
    casos_documentados = casos),
  por_tipo = lapply(seq_len(nrow(por_tipo)), function(i)
    list(tipo = por_tipo$tipo[i], n = por_tipo$n[i],
         media = por_tipo$media[i], sd = por_tipo$sd[i],
         unidades = por_tipo$unidades[i], con_estudiantes = por_tipo$con_estudiantes[i])),
  sin_estudiantes = lapply(seq_len(nrow(sin_estudiantes)), function(i)
    list(tipo = sin_estudiantes$tipo[i], n = sin_estudiantes$N[i])),
  # Los dos casos históricos, SIN lección atribuida. Traían una cada uno
  # («criterio de crédito», «aprende dónde se ha patrullado») y los años
  # «2011-2020» para un artículo de 2016. Nadie los había leído: el de Lum e
  # Isaac es de pago y Mapping Inequality carga con JavaScript. Hasta que la
  # ronda de fuentes los contraste entran como lectura recomendada, con lo que
  # su ficha permite decir.
  casos_citados = list(
    list(id = "redlining",
         titulo = "Los mapas del HOLC y el redlining",
         que_es = "Una colección en línea sobre los mapas de la Home Owners' Loan Corporation",
         fuente = "Mapping Inequality, Digital Scholarship Lab, University of Richmond",
         url = "https://dsl.richmond.edu/panorama/redlining/"),
    list(id = "predictiva",
         # R4 · fase 3 (B10): «por zonas» y «dónde habrá delitos» eran del capítulo; el resumen de Crossref dice que son
         # sistemas de vigilancia policial predictiva, que se usan para intentar prevenir el delito antes de que ocurra.
         titulo = "La vigilancia policial predictiva",
         que_es = paste("Un artículo sobre qué pasa cuando los sistemas de vigilancia policial predictiva, que las",
                        "fuerzas del orden usan para intentar prevenir el delito antes de que ocurra, se entrenan",
                        "con datos sesgados"),
         fuente = "Lum e Isaac (2016), «To Predict and Serve?», Significance 13(5)",
         url = "https://doi.org/10.1111/j.1740-9713.2016.00960.x")))
# =====================================================================
# R3 · T3.2: lo que el estudiante tiene que poder conciliar, publicado por R.
#
# SIETE POBLACIONES, UNA TABLA (lec:C3-14). Los módulos cuentan estudiantes con
# cifras distintas porque cada uno exige una variable distinta, y el estudiante no
# tenía cómo saberlo. Aquí sale cada una con la condición que la define; el
# recuadro «Quién entra» del módulo 2 las pone en fila y cada módulo remite a ella.
# El código de municipio de Saber 11 es el del COLEGIO (`cole_cod_mcpio_ubicacion`):
# se dice «estudian en», nunca «viven en» (par:C3-24).
# =====================================================================
n_con_cod <- sum(!is.na(s11$divipola))
n_con_punt <- sum(!is.na(s11$punt_global))
n_cod_edu <- uniqueN(v$divipola)
n_cod_edu_mapa <- uniqueN(v_mapa$divipola)
exige(n_con_cod == sum(dep$n_est) && n_con_punt == nrow(s11) &&
        sum(mm$n) + n_huerfanos == n_con_cod &&
        nrow(v) == nrow(v_mapa) + n_fuera && sum(por_tipo$n) == nrow(v_mapa) &&
        nrow(por_mun) == n_cod_edu && n_cod_edu == nrow(mm) + nrow(huerfanos),
      "las poblaciones del capitulo se concilian: cada una es la anterior menos lo que le falta")
D$fuente$poblaciones <- list(
  cohorte = list(n = nrow(s11)),
  con_municipio = list(n = n_con_cod, sin_municipio = nrow(s11) - n_con_cod),
  con_puntaje_en_mapa = list(n = sum(mm$n), n_municipios = nrow(mm)),
  sin_poligono = list(n = n_huerfanos, n_codigos = nrow(huerfanos), codigo = huerfanos$divipola[1]),
  con_educacion_madre = list(n = nrow(v), n_municipios = n_cod_edu),
  con_educacion_madre_sin_poligono = list(n = n_fuera),
  con_educacion_madre_en_mapa = list(n = nrow(v_mapa), n_municipios = n_cod_edu_mapa),
  con_estrato = list(n = nrow(ve), n_municipios = nrow(est_mun)))

# R3 · V-03 (verificación): E y H son menores que A, y no por «pocos»: la educación de la madre y el estrato los declara
# cada estudiante, y quien no lo hizo, respondió «No sabe», «No Aplica» o «Sin Estrato», o dejó la casilla vacía. Se
# publica cuántos, por categoría, y se comprueba que son exactamente lo que A tiene de más.
.vacio <- function(x) is.na(x) | !nzchar(x)
perdidas_edu <- list(sin_dato = sum(.vacio(s11$fami_educacionmadre)),
                     no_sabe = sum(s11$fami_educacionmadre %chin% "No sabe"),
                     no_aplica = sum(s11$fami_educacionmadre %chin% "No Aplica"))
perdidas_est <- list(sin_dato = sum(.vacio(s11$fami_estratovivienda)),
                     sin_estrato = sum(s11$fami_estratovivienda %chin% "Sin Estrato"))
.fuera_edu <- unique(s11$fami_educacionmadre[!s11$fami_educacionmadre %chin% names(EDU_MADRE)])
.fuera_est <- unique(s11$fami_estratovivienda[!s11$fami_estratovivienda %chin% paste("Estrato", 1:6)])
exige(all(.fuera_edu %chin% c("", "No sabe", "No Aplica")) && all(.fuera_est %chin% c("", "Sin Estrato")) &&
        sum(unlist(perdidas_edu)) == nrow(s11) - nrow(v) && sum(unlist(perdidas_est)) == nrow(s11) - nrow(ve) &&
        !any(is.na(s11$divipola) & (s11$fami_educacionmadre %chin% names(EDU_MADRE) |
                                      s11$fami_estratovivienda %chin% paste("Estrato", 1:6))),
      "E y H dejan fuera, por categoria, exactamente lo que A tiene de mas: sin dato, No sabe, No Aplica, Sin Estrato")
D$fuente$poblaciones$con_educacion_madre$pierde <- c(list(n = as.integer(nrow(s11) - nrow(v)),
                                                          pct = r10(100 * (nrow(s11) - nrow(v)) / nrow(s11))),
                                                     lapply(perdidas_edu, as.integer))
D$fuente$poblaciones$con_estrato$pierde <- c(list(n = as.integer(nrow(s11) - nrow(ve)),
                                                  pct = r10(100 * (nrow(s11) - nrow(ve)) / nrow(s11))),
                                             lapply(perdidas_est, as.integer))

# La escala del puntaje global, tal como la cohorte la trae (no se asume una escala: se mide).
D$fuente$puntaje_global <- list(
  min = r10(min(s11$punt_global, na.rm = TRUE)), max = r10(max(s11$punt_global, na.rm = TRUE)),
  media = r10(mean(s11$punt_global, na.rm = TRUE)), sd = r10(sd(s11$punt_global, na.rm = TRUE)))

# La educación de la madre es un CÓDIGO de 0 a 9 (EDU_MADRE) y el estrato, uno de 1 a 6: los dos son
# ordinales y las correlaciones del capítulo los tratan como números de intervalo (par:C3-26). La tabla
# del módulo 8 sale de aquí, con cuántos estudiantes tiene cada categoría.
cod_edu <- v[, .N, by = edu_madre][order(edu_madre)]
exige(identical(as.integer(cod_edu$edu_madre), 0:9), "las diez categorias de educacion de la madre aparecen")
D$m8$codificacion_edu <- lapply(seq_len(nrow(cod_edu)), function(i)
  list(codigo = as.integer(cod_edu$edu_madre[i]),
       categoria = names(EDU_MADRE)[match(cod_edu$edu_madre[i], EDU_MADRE)], n = cod_edu$N[i]))
niv_est <- ve[, .N, by = estrato][order(estrato)]
exige(identical(as.integer(niv_est$estrato), 1:6), "los seis estratos aparecen")
D$m11$estrato$niveles <- lapply(seq_len(nrow(niv_est)), function(i)
  list(estrato = as.integer(niv_est$estrato[i]), n = niv_est$N[i]))
# El caso del módulo 10: la misma pareja (estrato, puntaje) a tres escalas. El estudiante la tiene a la
# vista en el módulo 11; aquí va lo que le falta, la r entre estudiantes.
D$m11$estrato$r_individuo <- r10(cor(ve$estrato, ve$punt_global))
D$m11$estrato$r_ponderada <- r10(r_pesada(est_mun$x, est_mun$p, est_mun$n))
# Entre estudiantes es positiva y modesta; entre municipios, sin filtrar, es negativa pero con un intervalo
# que contiene el cero, y con los de 1 000 estudiantes o más es positiva y mayor que la de los estudiantes.
exige(D$m11$estrato$r_individuo > 0.1 && D$m11$estrato$r_sin_umbral < 0 &&
        ic_de(0L)$lo < 0 && ic_de(0L)$hi > 0 && D$m11$estrato$r_umbral_1000 > 2 * D$m11$estrato$r_individuo,
      "el estrato: positivo entre estudiantes, sin distinguirse de cero entre municipios sin filtrar, y mas alto entre los grandes")

message(sprintf("  estrato: r sin umbral %+.5f [%+.3f, %+.3f], con n>=1000 %+.5f (quedan fuera %d municipios)",
                r_est_sin, ic_de(0L)$lo, ic_de(0L)$hi, r_est_1000, ic_de(1000L)$n_fuera))
message(sprintf("  sin poligono: %s estudiantes (%.5f %% de la cohorte) en %d codigos",
                format(n_huerfanos, big.mark = " "), D$m11$sin_poligono$pct_cohorte, nrow(huerfanos)))
for (i in seq_len(nrow(por_tipo)))
  message(sprintf("    %-28s n = %7d  media %.5f", por_tipo$tipo[i], por_tipo$n[i], por_tipo$media[i]))

# =====================================================================
# L. LOS MAPAS
# =====================================================================
message("L. mapas")

# --- RÓTULOS DE CLASE QUE ESCRIBE R (R2 · C3-15, C3-19, 2026-12-17) -------
# La leyenda rotulaba un conteo como «0.00 – 1.00 | 1.00 – 4.00 | 4.00 – 5.00»:
# con decimales y con el 4 en dos clases, justo en el módulo que enseña que el
# lado del corte decide. Si los datos son enteros, cada clase es un rango de
# enteros que R conoce y que no depende de cómo cierre el programa: [a, b) en
# classInt, (a, b] en mapclassify. Los extremos se recortan al mínimo y al
# máximo del dato: una clase no puede empezar en −1.11 muertes ni en −0.11 %.
miles_r <- function(x) vapply(x, function(v) format(v, big.mark = " ", scientific = FALSE, trim = TRUE), "")
rotulos_enteros <- function(cortes, valor, cierre = "izquierda") {
  n <- length(cortes) - 1L
  cortes[1] <- max(cortes[1], min(valor, na.rm = TRUE)); cortes[n + 1L] <- min(cortes[n + 1L], max(valor, na.rm = TRUE))
  lo <- hi <- numeric(n)
  for (i in seq_len(n)) {
    if (cierre == "izquierda") {
      lo[i] <- if (i == 1L) cortes[1] else ceiling(cortes[i] - 1e-9)
      hi[i] <- if (i == n) cortes[n + 1L] else ceiling(cortes[i + 1L] - 1e-9) - 1
    } else {
      lo[i] <- if (i == 1L) cortes[1] else floor(cortes[i] + 1e-9) + 1
      hi[i] <- floor(cortes[i + 1L] + 1e-9)
    }
  }
  ifelse(lo == hi, miles_r(lo), paste(miles_r(lo), miles_r(hi), sep = " – "))
}
# Lo mismo para un dato continuo, con los decimales que la plantilla elegiría
# por el recorrido de los cortes: solo se recortan los extremos.
rotulos_continuos <- function(cortes, valor) {
  n <- length(cortes) - 1L
  cortes[1] <- max(cortes[1], min(valor, na.rm = TRUE)); cortes[n + 1L] <- min(cortes[n + 1L], max(valor, na.rm = TRUE))
  r <- diff(range(cortes))
  dec <- if (r >= 1000) 0L else if (r >= 100) 1L else if (r >= 1) 2L else if (r >= 0.01) 3L else 4L
  f <- function(v) formatC(v, format = "f", digits = dec, big.mark = " ")
  paste(f(cortes[-(n + 1L)]), f(cortes[-1L]), sep = " – ")
}
# Para un valor continuo que no es un conteo: «[a, b)» por clase, y la última cerrada en los dos lados, con un decimal
# para que el corte que se lee sea el que pinta (a 124.35 el «124» dejaba a un hexágono de 124.2 en la clase 1). Dice qué lado del corte cierra cada clase, que es lo que el módulo 3 enseña.
rotulos_semiabiertos <- function(cortes, valor, dec = 1L) {
  n <- length(cortes) - 1L
  cortes[1] <- max(cortes[1], min(valor, na.rm = TRUE)); cortes[n + 1L] <- min(cortes[n + 1L], max(valor, na.rm = TRUE))
  f <- function(v) formatC(v, format = "f", digits = dec, big.mark = "\u202f")
  # Los extremos se redondean HACIA FUERA (el mínimo hacia abajo, el máximo hacia arriba): redondeados al más cercano, un
  # hexágono de 0.477 quedaba fuera de su propio rótulo, «[0.5, …)». Los cortes de dentro, al más cercano; `audita_cap3.py`
  # comprueba que cada hexágono cae dentro del rótulo de su clase.
  esc <- 10^dec
  lo <- cortes[-(n + 1L)]; lo[1] <- floor(lo[1] * esc) / esc
  hi <- cortes[-1L]; hi[n] <- ceiling(hi[n] * esc) / esc
  paste0("[", f(lo), ", ", f(hi), c(rep(")", n - 1L), "]"))
}
# Afina las vistas de una capa: el centro de «sd» (la media, para que una paleta
# divergente tenga neutro donde el esquema lo tiene) y los rótulos de clase.
afina_vistas <- function(cp, valor, entero) {
  for (j in seq_along(cp$vistas)) {
    v <- cp$vistas[[j]]
    if (identical(v$estilo, "sd")) cp$vistas[[j]]$centro <- mean(valor, na.rm = TRUE)
    if (entero) cp$vistas[[j]]$rotulos <- rotulos_enteros(v$cortes, valor, v$cierre %||% "izquierda")
    else if (identical(v$estilo, "sd")) cp$vistas[[j]]$rotulos <- rotulos_continuos(v$cortes, valor)
  }
  cp
}
# La sexta vista, la de Python: los mismos cinco cortes de cuantiles, cerrados
# por la derecha. `cierre` lo lee quien rotula las clases.
vista_python <- function(valor) {
  ci <- classInt::classIntervals(valor, n = 5, style = "quantile", intervalClosure = "right")
  cl <- as.integer(classInt::findCols(ci))
  list(estilo = "quantile_python", n = 5L, etiqueta = "Cuantiles · Python (a, b]",
       cortes = as.numeric(ci$brks), clase = cl, tam = as.integer(table(factor(cl, 1:5))),
       n_sin_dato = 0L, cierre = "derecha")
}

# --- nc: SID74 (conteo) y su tasa, con los cinco esquemas y el de Python ----
nc_p <- st_transform(nc, 32119)   # NC State Plane, metros
vistas_nc <- lapply(ESQUEMAS, function(e)
  list(estilo = e, n = 5, etiqueta = unname(ESQ_ES[e])))
# La capa de los condados que cambian de clase entre R y Python: 1 = misma clase,
# 2 = R los sube una clase (son los empatados justo en un corte).
cambian_nc <- ifelse(cl_q_izq != cl_q_der, 2L, 1L)
MAPAS$nc_esquemas <- geo_poligonos(
  nc_p, etiquetas = nc$NAME, titulo = "Carolina del Norte · SID74",
  presupuesto = 1500L, delta = TRUE,
  # SIN nombres: `setNames` haría que jsonlite escribiera un OBJETO donde
  # las capas del mapa municipal escriben un ARRAY, y el navegador
  # tendría que distinguir los dos casos para recorrer lo mismo. Una sola
  # forma para una sola cosa.
  capas = list(
    list(id = "conteo", etiqueta = "Conteo de muertes súbitas (SID74)",
         leyenda = "muertes súbitas de lactantes, 1974-78", valor = sid,
         n_clases = 5, estilo = "quantile", vistas = vistas_nc),
    list(id = "tasa", etiqueta = "Tasa por 1 000 nacimientos (SID74 / BIR74)",
         leyenda = "muertes súbitas por 1 000 nacimientos, 1974-78", valor = tasa_nc,
         n_clases = 5, estilo = "quantile", vistas = vistas_nc),
    list(id = "cambian", tipo = "categoria", etiqueta = "Condados que cambian de clase entre R y Python",
         leyenda = "cuantiles del conteo, clases de R contra clases de Python", valor = cambian_nc,
         niveles = c("misma clase en R y en Python", "R los sube una clase"),
         colores = c("#c7d8d0", "#FF6600"))))
for (ik in 1:2) {   # `v` y `k` son del resto del guion: aquí nombres propios
  cp_nc <- MAPAS$nc_esquemas$capas[[ik]]
  val_nc <- if (ik == 1L) sid else tasa_nc
  cp_nc$vistas[[length(cp_nc$vistas) + 1L]] <- vista_python(val_nc)
  MAPAS$nc_esquemas$capas[[ik]] <- afina_vistas(cp_nc, val_nc, entero = (ik == 1L))
}
exige(identical(MAPAS$nc_esquemas$capas[[1]]$vistas[[6]]$tam, as.integer(programas$cuantiles_derecha$sid)) &&
        identical(MAPAS$nc_esquemas$capas[[2]]$vistas[[6]]$clase, MAPAS$nc_esquemas$capas[[2]]$vistas[[2]]$clase),
      "la sexta vista del mapa de nc es la de Python, y con la tasa es la misma que la de R")
# Cuántos condados quedan en la clase más alta de cada vista de la tasa, y cuántos
# más allá de los tres que la descripción del mapa nombra.
D$m3$tasa$oscura <- lapply(MAPAS$nc_esquemas$capas[[2]]$vistas, function(vv) {
  n_top <- sum(vv$clase == max(vv$clase))
  list(estilo = vv$estilo, n = n_top, n_sin_nombrar = max(n_top - 3L, 0L))
})

# --- LOS 1 122 MUNICIPIOS, UNA SOLA VEZ ------------------------------
#
# El capítulo pinta el mapa municipal cuatro veces: deserción con sus
# cinco esquemas (módulos 1 y 4), conteo de estudiantes y puntaje medio
# (módulo 2) y presencia en la cohorte (módulo 11). Cada copia de esa
# geometría cuesta 150 KB, y el presupuesto del capítulo entero es 120.
#
# Así que la geometría se paga UNA vez y las cuatro variables entran como
# CAPAS. Los valores van alineados a los 1 122 rasgos, con NA donde no
# hay dato: eso permite que capas con distinta cobertura —la deserción
# cubre 1 121 municipios y Saber 11 cubre 1 113— compartan la misma
# geometría sin recortarla, y de paso el mapa ENSEÑA dónde falta el dato
# en vez de esconderlo borrando el polígono.
#
# Y va a q = 1024 en vez de 4096. Sobre un lienzo de 900 px el error de
# cuantización pasa de 0,22 a 0,88 px —menos de un píxel— y cada
# coordenada pierde un carácter. En un mapa de pocos rasgos grandes no se
# haría; en uno de 1 122 municipios diminutos es invisible y son 40 KB.
# La simplificación de 1 122 polígonos es lo más caro del guion: la
# bisección de `geo_simplifica` gasta catorce llamadas a ms_simplify para
# terminar en el suelo estructural (cada polígono conserva su anillo
# mínimo, así que 1 122 rasgos no bajan de ~12 500 vértices por mucho que
# se insista). Es determinista, así que se cachea y el mapa se construye
# ya simplificado.
f_simp <- file.path(CACHE, sprintf("mun_simplificado_%d.rds", nrow(mun)))
if (file.exists(f_simp)) {
  mun_s <- readRDS(f_simp)
  message("  municipios simplificados: de la cache")
} else {
  message("  simplificando 1 122 municipios (lento, se cachea)...")
  mun_s <- geo_simplifica(mun, 3200L, verbose = TRUE)
  saveRDS(mun_s, f_simp)
}
if (nrow(mun_s) != nrow(mun)) stop("la simplificacion perdio municipios")
N_VERT_MUN <- geo_n_vertices(mun_s)

val_por_divipola <- function(dt, col) {
  i <- match(mun$divipola, dt$divipola)
  ifelse(is.na(i), NA_real_, as.numeric(dt[[col]][i]))
}
presencia <- as.numeric(mun$divipola %chin% unique(v$divipola))
cl_des5 <- geo_cortes(mun$desercion, 5, "quantile")
niv_des5 <- sprintf("%s %%", rotulos_continuos(cl_des5$cortes, mun$desercion))
# La partición de Python de la deserción (los mismos cuantiles, cerrada por la derecha) y la de R: la capa «quiénes
# cambian» del módulo 6 las compara (R2 · V-13), como la de Carolina del Norte en el módulo 3.
ok_des <- is.finite(mun$desercion)
ci_des <- classInt::classIntervals(mun$desercion[ok_des], n = 5, style = "quantile", intervalClosure = "right")
cl_des_py <- rep(NA_integer_, length(mun$desercion))
cl_des_py[ok_des] <- as.integer(classInt::findCols(ci_des))
cambian_des <- ifelse(is.na(cl_des_py) | is.na(cl_des5$clase), NA_integer_, ifelse(cl_des5$clase != cl_des_py, 2L, 1L))
# Las zonificaciones de los módulos 8 y 9 (C3-10): un color por zona, con siete
# colores repartidos para que dos zonas vecinas no compartan.
# (R2 · V-04) El color NO identifica la zona: 5 zonas salen con 3 colores y 33 con 5, y el color se repite entre zonas
# que no se tocan. Lo que identifica una zona es la mancha contigua de un mismo color, y su número y su tamaño, al señalar.
capas_zonas <- c(
  lapply(ZONAS_M8, function(a) list(
    id = sprintf("zonas8_%d", a$zonas), tipo = "categoria",
    etiqueta = sprintf("%d zonas contiguas al azar", a$zonas),
    leyenda = "cada mancha de un mismo color es una zona; el color se repite en zonas que no se tocan",
    valor = a$color, niveles = sprintf("color %d", seq_len(N_COLORES_ZONA)), colores = COLORES_ZONA)),
  lapply(ZONAS_M9, function(a) list(
    id = sprintf("zonas9_%s", a$id), tipo = "categoria",
    etiqueta = sprintf("33 zonas: %s", a$etiqueta),
    leyenda = if (a$id == "arbitraria")
      "siete colores repartidos entre las 33 zonas: las vecinas pueden compartir color, y los municipios de una zona no forman una mancha"
    else if (a$id == "real")
      "cada departamento, de un color distinto del de sus vecinos; el color se repite en departamentos que no se tocan"
    else "cada mancha de un mismo color es una zona; el color se repite en zonas que no se tocan",
    valor = a$color, niveles = sprintf("color %d", seq_len(N_COLORES_ZONA)), colores = COLORES_ZONA)))
MAPAS$municipios <- geo_poligonos(
  mun_s, titulo = "Colombia · 1 122 municipios",
  leyenda = "", etiquetas = con_tilde(mun$municipio), presupuesto = N_VERT_MUN,
  verbose = FALSE, q = 1024L, delta = TRUE,
  capas = c(list(
    list(id = "desercion", etiqueta = "Deserción escolar (%)",
         leyenda = "% de deserción", valor = mun$desercion, n_clases = 5,
         estilo = "quantile",
         vistas = lapply(ESQUEMAS, function(e)
           list(estilo = e, n = 5, etiqueta = unname(ESQ_ES[e])))),
    list(id = "conteo", etiqueta = "Estudiantes de Saber 11 (conteo)",
         # En un conteo el 0 es un dato (R2 · C3-14): los municipios sin un solo estudiante
         # no tienen `n` en `mm`, y valen 0 y caen en la primera clase; «sin dato» es lo que no se midió.
         leyenda = "estudiantes", valor = {vv <- val_por_divipola(mm, "n"); vv[is.na(vv)] <- 0; vv},
         n_clases = 5, estilo = "quantile"),
    list(id = "tasa", etiqueta = "Puntaje global medio",
         leyenda = "puntaje medio", valor = val_por_divipola(mm, "punt"),
         n_clases = 5, estilo = "quantile"),
    # La presencia es una variable de dos valores, no una escala: capa categórica
    # (C3-34), con la cuenta de cada nivel en la leyenda y sin paleta divergente.
    list(id = "presencia", tipo = "categoria", etiqueta = "Presencia en Saber 11 de 2022 (periodo 20224)",
         leyenda = "municipios y áreas no municipalizadas según aporten o no estudiantes",
         valor = ifelse(presencia == 1, 2L, 1L),
         niveles = c("sin estudiantes", "con estudiantes"),
         # El naranja de la casa para la ausencia y el verde para la presencia: el marrón de antes se
         # confundía con el verde bajo deuteranopia (ΔE 42 frente a 70 con el naranja).
         colores = c("#FF6600", "#1a7358")),
    # Las dos paletas del módulo 5 sobre el mismo mapa: la deserción en cinco clases
    # de cuantiles, pintada con una secuencial y con una divergente. Los colores
    # son los de la tabla de paletas, y las clases son categorías de R para que el
    # conmutador de daltonismo tenga algo que enseñar en el sitio (C3-13).
    list(id = "pal_ylorrd", tipo = "categoria", etiqueta = "Deserción con YlOrRd (secuencial)",
         leyenda = "deserción escolar, cinco clases de cuantiles, con la paleta YlOrRd",
         valor = cl_des5$clase, niveles = niv_des5, colores = brewer.pal(5, "YlOrRd")),
    list(id = "pal_rdylgn", tipo = "categoria", etiqueta = "Deserción con RdYlGn (divergente)",
         leyenda = "deserción escolar, cinco clases de cuantiles, con la paleta RdYlGn",
         valor = cl_des5$clase, niveles = niv_des5,
         # al revés que en la tabla de paletas: aquí la clase más alta, la de más
         # deserción, tiene que ser la roja
         colores = rev(brewer.pal(5, "RdYlGn"))),
    # Los municipios que cambian de clase entre tmap (cierra por la izquierda) y ggplot2 o GeoPandas (por la derecha):
    # son pocos y chicos, y en el mapa de las dos clasificaciones no se encuentran (R2 · V-13).
    list(id = "des_cambian", tipo = "categoria", etiqueta = "Municipios que cambian de clase entre tmap y GeoPandas",
         leyenda = "cuantiles de la deserción, la clase de tmap contra la de ggplot2 y GeoPandas", valor = cambian_des,
         niveles = c("misma clase en los tres programas", "cambia de clase"),
         colores = c("#c7d8d0", "#FF6600"))
  ), capas_zonas))
# Lo que sale de geo_poligonos y no sabe: el rótulo de clase de los conteos, el
# centro de «sd» en la deserción, y que las capas de zonas no llevan clases que
# leer. R ya los tiene, el navegador no los calcula.
ic_cap <- function(id) which(vapply(MAPAS$municipios$capas, `[[`, "", "id") == id)
MAPAS$municipios$capas[[ic_cap("desercion")]] <- afina_vistas(
  MAPAS$municipios$capas[[ic_cap("desercion")]], mun$desercion, entero = FALSE)
# La partición que dan ggplot2 y GeoPandas sobre la deserción: los mismos cuantiles, el intervalo cerrado por
# la derecha (R2 · C3-16). El módulo 6 dibuja «el mismo mapa» con tmap y con los otros dos; con esta vista el
# lector ve cuánto de «el mismo» es verdad. Se exige que sea la que midió el módulo 3.
vp_des <- list(estilo = "quantile_python", n = 5L, etiqueta = "Cuantiles · Python (a, b]",
               cortes = as.numeric(ci_des$brks), clase = cl_des_py,
               tam = as.integer(table(factor(cl_des_py[ok_des], 1:5))),
               n_sin_dato = as.integer(sum(!ok_des)), cierre = "derecha")
exige(identical(vp_des$tam, as.integer(D$m3$programas$cuantiles_derecha$desercion)),
      "la particion de Python sobre la desercion es la que midio el modulo 3")
cp_dpy <- MAPAS$municipios$capas[[ic_cap("desercion")]]
cp_dpy$vistas[[length(cp_dpy$vistas) + 1L]] <- vp_des
MAPAS$municipios$capas[[ic_cap("desercion")]] <- cp_dpy
vq_des <- cp_dpy$vistas[[which(vapply(cp_dpy$vistas, `[[`, "", "estilo") == "quantile")]]
exige(length(vq_des$clase) == length(cl_des_py), "las dos particiones de la desercion tienen el mismo largo")
D$m6$desercion_py <- list(
  n_con_dato = as.integer(sum(ok_des)),
  tam_tmap = I(as.integer(vq_des$tam)), tam_python = I(as.integer(vp_des$tam)),
  n_cambian = as.integer(sum(vq_des$clase != cl_des_py, na.rm = TRUE)),
  n_iguales = as.integer(sum(vq_des$clase == cl_des_py, na.rm = TRUE)))
exige(D$m6$desercion_py$n_cambian > 0 && D$m6$desercion_py$n_cambian < 0.1 * D$m6$desercion_py$n_con_dato,
      "tmap y ggplot2 cambian de clase a unos pocos municipios de la desercion, no a todos")
# QUIÉNES cambian, nombrados (R2 · V-13): son los de la capa «des_cambian», y la descripción del mapa los dice.
i_camb <- which(cambian_des == 2L)
exige(length(i_camb) == D$m6$desercion_py$n_cambian && identical(i_camb, which(vq_des$clase != cl_des_py)),
      "los municipios de la capa «quienes cambian» son los que cambian de clase entre tmap y Python")
D$m6$desercion_py$cambian <- lapply(i_camb[order(mun$desercion[i_camb], mun$municipio[i_camb])], function(i)
  list(municipio = con_tilde(mun$municipio[i]), depto = mun$departamento[i], valor = r10(mun$desercion[i]),
       clase_tmap = as.integer(vq_des$clase[i]), clase_python = as.integer(cl_des_py[i])))
# POR QUÉ SON 11 Y NO 13 (R2 · V-18). Trece municipios tienen una deserción igual a uno de los cuatro cortes
# interiores. Cambian de clase los que valen EXACTAMENTE lo que el corte: con [a, b) caen arriba y con (a, b] abajo.
# Pero el corte de classInt es un cuantil calculado con probabilidades de coma flotante: el tercero sale
# 3.6100000000000012, 10^-15 por encima de dos municipios que valen 3.61, y esos dos quedan en la clase 3 con los dos
# cierres. No es un corte «mal»: es lo que da el programa, y la leyenda no debe prometer que el 3.61 está en la clase 4.
cortes_int <- vq_des$cortes[2:5]
d_ok <- mun$desercion[ok_des]
n_en_corte <- vapply(cortes_int, function(b) sum(abs(d_ok - b) < 1e-9), 0L)
n_exacto <- vapply(cortes_int, function(b) sum(d_ok == b), 0L)
D$m6$desercion_py$empates <- list(
  n_en_un_corte = as.integer(sum(n_en_corte)), n_exactos = as.integer(sum(n_exacto)),
  n_por_ruido = as.integer(sum(n_en_corte - n_exacto)),
  cortes = lapply(seq_along(cortes_int), function(k) list(
    corte = r10(cortes_int[k]), corte_completo = sprintf("%.16g", cortes_int[k]),
    n_en_el_corte = as.integer(n_en_corte[k]), n_exactos = as.integer(n_exacto[k]))))
exige(D$m6$desercion_py$empates$n_exactos == D$m6$desercion_py$n_cambian &&
        D$m6$desercion_py$empates$n_por_ruido > 0L,
      "los que cambian de clase son los empatados EXACTAMENTE en un corte; otros dos lo estan a 1e-15 y no cambian")
cp_ct <- MAPAS$municipios$capas[[ic_cap("conteo")]]
cp_ct$rotulos <- rotulos_enteros(cp_ct$cortes, na.omit(cp_ct$valor))
MAPAS$municipios$capas[[ic_cap("conteo")]] <- cp_ct
for (id in grep("^zonas", vapply(MAPAS$municipios$capas, `[[`, "", "id"), value = TRUE))
  MAPAS$municipios$capas[[ic_cap(id)]]$sin_clases <- TRUE
# LA ZONA DE CADA MUNICIPIO, en las siete particiones dibujadas (R2 · V-04, V-16). El color solo separa a las zonas
# vecinas; lo que dice a qué zona pertenece un municipio y cuántos tiene es este número. Con él, `audita_cap3.py` rehace
# la correlación de cada partición —también la de la arbitraria, que no se podía— y la lectura del mapa lo dice.
zonas_de_capa <- c(
  setNames(lapply(ZONAS_M8, `[[`, "z"), sprintf("zonas8_%d", vapply(ZONAS_M8, `[[`, 0L, "zonas"))),
  setNames(lapply(ZONAS_M9, `[[`, "z"), sprintf("zonas9_%s", vapply(ZONAS_M9, `[[`, "", "id"))))
for (id in names(zonas_de_capa)) {
  z <- as.integer(zonas_de_capa[[id]]); i_c <- ic_cap(id); cp_z <- MAPAS$municipios$capas[[i_c]]
  kz <- max(z, na.rm = TRUE)
  exige(length(z) == nrow(mun) && identical(is.na(z), is.na(cp_z$valor)) && setequal(unique(z[!is.na(z)]), seq_len(kz)),
        sprintf("%s: la zona de cada municipio va de 1 a K, sin huecos, y falta donde falta el color", id))
  cp_z$zona <- z
  cp_z$tam_zona <- as.integer(table(factor(z, levels = seq_len(kz))))
  # Los departamentos reales se llaman por su nombre.
  if (id == "zonas9_real") cp_z$zona_nombres <- as.character(tapply(mun$departamento, z, function(x) x[1]))
  MAPAS$municipios$capas[[i_c]] <- cp_z
}
exige(length(MAPAS$municipios$capas[[ic_cap("zonas9_real")]]$zona_nombres) == N_ZONAS,
      "los departamentos reales son 33 zonas con nombre")

# --- Los cuatro mapas del modulo 7 ----------------------------------
# LA CAJA ES COMPARTIDA, y no es un detalle: sin ella el navegador
# reescala cada mapa para llenar su lienzo y desaparece justo lo que el
# cartograma enseña, que es que unas areas crecen y otras encogen.
# La caja tiene que cubrir TODO lo que se va a cuantizar contra ella,
# hexbin incluido. La primera versión la calculó solo sobre los cuatro
# mapas departamentales y la rejilla de hexágonos —que por construcción
# desborda el país— se salía del rango: vértices en -144 y en 4262 con
# q = 4096. Lo cazó la comprobación nueva de `audita_base`, que decodifica
# las diferencias y mira dónde caen de verdad los vértices.
caja7 <- as.numeric(st_bbox(Reduce(st_union, list(
  st_as_sfc(st_bbox(dep)), st_as_sfc(st_bbox(carto_n)),
  st_as_sfc(st_bbox(carto_d)), st_as_sfc(st_bbox(carto_c)),
  st_as_sfc(st_bbox(hexes))))))

# EL OLSON, A UN FACTOR COMÚN (R2 · C3-03, 2026-12-17). Con Bogotá como
# referencia (la de más estudiantes por km², escala 1), todo lo demás encoge y el
# dibujo ocupaba el 0.99 % del área del país: una nube de motas. Se multiplican
# TODOS los lados por un mismo factor, el mayor con el que ningún par de
# departamentos se solapa, y la proporcionalidad se conserva (el área sigue
# siendo la parte de estudiantes). Hay una excepción, y sale de los datos: con la
# escala de Olson tal cual (factor 1) Bogotá y Cundinamarca ya se tocan, porque el
# distrito está pegado a ella y el centro de Cundinamarca cae junto a él. Ese par
# no limita el factor; cualquier otro, sí.
ctr_olson <- sf::st_centroid(sf::st_geometry(dep), of_largest_polygon = TRUE)
escala_olson <- function(f) {
  g <- lapply(seq_len(nrow(dep)), function(i) {
    c0 <- sf::st_coordinates(ctr_olson[i])[1, 1:2]
    (sf::st_geometry(carto_n)[[i]] - c0) * f + c0
  })
  sf::st_sfc(g, crs = sf::st_crs(dep))
}
solapes <- function(f) { m <- sf::st_intersects(escala_olson(f), sparse = FALSE); diag(m) <- FALSE; m }
base_m <- solapes(1)
w_base <- which(base_m & upper.tri(base_m), arr.ind = TRUE)
exige(nrow(w_base) == 1L && setequal(dep$nombre[w_base[1, ]], c("Bogotá, D.C.", "Cundinamarca")),
      "con el Olson tal cual solo se tocan Bogota y Cundinamarca")
pares_solapan <- function(f) { m <- solapes(f); m[base_m] <- FALSE; any(m) }
f_lo <- 1; f_hi <- 20
exige(!pares_solapan(f_lo) && pares_solapan(f_hi), "el factor comun del Olson tiene un maximo entre 1 y 20")
for (it in 1:40) { f_mid <- (f_lo + f_hi) / 2; if (pares_solapan(f_mid)) f_hi <- f_mid else f_lo <- f_mid }
FACTOR_OLSON <- floor(f_lo * 1000) / 1000
carto_n_mapa <- carto_n
sf::st_geometry(carto_n_mapa) <- escala_olson(FACTOR_OLSON)
olson_info <- list(factor = FACTOR_OLSON,
                   # El único par que se pisa en el dibujo publicado (R2 · V-02): ya se tocaban con la escala de Olson tal
                   # cual, sin ampliar nada, y por eso no limitan el factor.
                   par_solapado = I(as.character(dep$nombre[w_base[1, ]])),
                   area_pct_pais = r10(100 * sum(as.numeric(st_area(carto_n_mapa))) / sum(area_dep)),
                   area_pct_pais_sin_factor = r10(100 * sum(as.numeric(st_area(carto_n))) / sum(area_dep)),
                   corr = prop_exacta(carto_n_mapa, dep$n_est)$corr)
exige(olson_info$corr > 0.999999 && olson_info$area_pct_pais > 2 * olson_info$area_pct_pais_sin_factor,
      "con el factor comun el Olson sigue siendo proporcional y ocupa mas del doble de area")
message(sprintf("  Olson: factor comun %.3f; el dibujo ocupa el %.2f %% del area del pais (con Bogota como referencia, el %.2f %%)",
                FACTOR_OLSON, olson_info$area_pct_pais, olson_info$area_pct_pais_sin_factor))
D$m7$olson <- olson_info

# Rótulos de los departamentos que más estudiantes tienen, en cada mapa: sin
# ellos un cartograma es una nube de formas que nadie reconoce (C3-05).
N_ROTULOS <- 6L
i_rot <- order(-dep$n_est)[seq_len(N_ROTULOS)]
rotulos_de <- function(x, caja = caja7) {
  ct <- sf::st_coordinates(sf::st_centroid(sf::st_geometry(x), of_largest_polygon = TRUE))[i_rot, 1:2, drop = FALSE]
  q <- geo_qxy(ct[, 1], ct[, 2], caja)
  list(id = "nombres", modo = "rotulo", n = N_ROTULOS,
       etiqueta = "Nombres de los departamentos con más estudiantes",
       pts = as.integer(rbind(q$x, q$y)),
       textos = sub(", D\\.C\\.$", "", dep$nombre[i_rot]))
}

# El coropleto departamental, los símbolos proporcionales y el dot
# density comparten EXACTAMENTE la misma geometría: van en un solo
# objeto con dos capas superpuestas, no en tres mapas. Tres copias de la
# geometría departamental son 70 KB por nada.
ctr_dep0 <- st_coordinates(st_centroid(st_geometry(dep), of_largest_polygon = TRUE))[, 1:2]
MAPAS$dep_coropleto <- geo_poligonos(
  dep, valor = dep$n_est, n_clases = 5, estilo = "quantile", caja = caja7,
  etiquetas = dep$nombre, titulo = "Coropleto", leyenda = "estudiantes",
  presupuesto = 1400L, delta = TRUE,
  superpuestos = list(
    list(id = "simbolos", modo = "simbolo", xy = ctr_dep0, valor = dep$n_est,
         etiqueta = "Símbolos proporcionales"),
    list(id = "densidad", modo = "densidad", xy = dd1,
         etiqueta = sprintf("Dot density · 1 punto = %d estudiantes · al menos uno por departamento", POR_PUNTO))))
# El Olson se dibuja en SU PROPIO ENCUADRE (la caja de su dibujo, con un margen del 6 %): con la
# caja común, aun con el factor, ocupa el 3 % del área del país y no se lee. La proporcionalidad
# no depende del encuadre —es la de un departamento con otro—; lo que deja de poder compararse es
# su área absoluta con la de los otros mapas, y la prosa lo dice.
bb_olson <- sf::st_bbox(carto_n_mapa)
mg_o <- 0.06 * max(bb_olson["xmax"] - bb_olson["xmin"], bb_olson["ymax"] - bb_olson["ymin"])
caja_olson <- as.numeric(c(bb_olson["xmin"] - mg_o, bb_olson["ymin"] - mg_o, bb_olson["xmax"] + mg_o, bb_olson["ymax"] + mg_o))
MAPAS$dep_ncont <- geo_poligonos(
  carto_n_mapa, valor = dep$n_est, n_clases = 5, estilo = "quantile", caja = caja_olson,
  etiquetas = dep$nombre, titulo = "Cartograma no contiguo (Olson)",
  leyenda = "estudiantes", presupuesto = 1400L, delta = TRUE)
MAPAS$dep_dorling <- geo_poligonos(
  carto_d, valor = dep$n_est, n_clases = 5, estilo = "quantile", caja = caja7,
  etiquetas = dep$nombre, titulo = "Cartograma de Dorling",
  leyenda = "estudiantes", presupuesto = 1400L, delta = TRUE)
MAPAS$dep_cont <- geo_poligonos(
  carto_c, valor = dep$n_est, n_clases = 5, estilo = "quantile", caja = caja7,
  etiquetas = dep$nombre, titulo = "Cartograma contiguo (Dougenik)",
  leyenda = "estudiantes", presupuesto = 1400L, delta = TRUE)

# Lo que los mapas del módulo 7 pintan además del polígono (post-proceso, sin
# tocar geo.R): los nombres de los de más estudiantes, y lo que explica los
# puntos y los círculos.
MAPAS$dep_ncont$superpuestos <- list(rotulos_de(carto_n_mapa, caja_olson))
MAPAS$dep_dorling$superpuestos <- list(rotulos_de(carto_d))
MAPAS$dep_cont$superpuestos <- list(rotulos_de(carto_c))
hi_sim <- 10^floor(log10(max(dep$n_est))) * floor(max(dep$n_est) / 10^floor(log10(max(dep$n_est))))
REF_SIMBOLOS <- as.integer(hi_sim * c(0.1, 0.5, 1))
for (k in seq_along(MAPAS$dep_coropleto$superpuestos)) {
  sp <- MAPAS$dep_coropleto$superpuestos[[k]]
  if (identical(sp$id, "densidad")) {
    MAPAS$dep_coropleto$superpuestos[[k]]$por_punto <- POR_PUNTO
  } else if (identical(sp$id, "simbolos")) {
    MAPAS$dep_coropleto$superpuestos[[k]]$referencias <- REF_SIMBOLOS
    MAPAS$dep_coropleto$superpuestos[[k]]$valor_max <- max(dep$n_est)
  }
}
exige(all(REF_SIMBOLOS <= max(dep$n_est)) && !is.unsorted(REF_SIMBOLOS),
      "las referencias de tamano de los simbolos no pasan del maximo")
D$m7$simbolos$referencias <- REF_SIMBOLOS
D$m7$n_rotulos <- N_ROTULOS

MAPAS$dep_hexbin <- geo_poligonos(
  hexes, valor = hexes$v, n_clases = 5, estilo = "quantile", caja = caja7,
  titulo = "Hexbin", leyenda = "estudiantes (reparto por área)", presupuesto = 1600L, delta = TRUE)
# Los rótulos de clase de los mapas departamentales los escribe R (R2 · V-15, resto de C3-19): un conteo no repite el
# extremo en dos clases («778 – 7 078 | 7 078 – 19 484»). Los cuatro departamentales clasifican a n_est, de enteros.
# El hexbin reparte estudiantes por área y NO es entero: se rotula con los dos lados del corte a la vista.
for (k_m in c("dep_coropleto", "dep_ncont", "dep_dorling", "dep_cont"))
  MAPAS[[k_m]]$rotulos <- rotulos_enteros(MAPAS[[k_m]]$cortes, dep$n_est)
MAPAS$dep_hexbin$rotulos <- rotulos_semiabiertos(MAPAS$dep_hexbin$cortes, hexes$v)

# El mapa de la ética —quién no tiene polígono— es la capa `presencia`
# del objeto `municipios`: no necesita su propia geometría.

# =====================================================================
# L2. LO QUE SE VE EN CADA MAPA
# =====================================================================
# Cada mapa del capítulo lleva desde el 2026-11-02 una descripción larga:
# lo que se VE en él, para quien no lo ve —dónde cae la clase más oscura de
# cada esquema, qué departamentos encoge un cartograma, qué municipios no
# tienen polígono de color—. La escribe el ensamblador con cifras de aquí;
# lo que el JSON ya traía (los diez primeros de cada lista, el tamaño de
# cada clase) no se repite. `audita_cap3.py` lo recalcula en Python.
message("L2. lo que se ve en cada mapa")

# La zona de un punto dentro de la caja de un mapa, por tercios: la regla
# de los capítulos 2 y 5. La caja es la del dibujo, así que la palabra
# describe el sitio en el lienzo.
zona_de <- function(x, y, caja) {
  fx <- (x - caja[1]) / (caja[3] - caja[1])
  fy <- (y - caja[2]) / (caja[4] - caja[2])
  ns <- c("sur", "", "norte")[findInterval(fy, c(1, 2) / 3) + 1]
  eo <- c("occidente", "", "oriente")[findInterval(fx, c(1, 2) / 3) + 1]
  ifelse(ns == "" & eo == "", "centro",
         ifelse(ns == "", eo, ifelse(eo == "", ns, paste0(c(norte = "nor", sur = "sur")[ns], eo))))
}
# De mayor a menor, y a igualdad por nombre: el JSON sale igual cada vez.
ordena_tabla <- function(x) {
  tb <- table(x)
  if (!length(tb)) return(tb)
  tb[order(-as.integer(tb), names(tb))]
}
# `I()`: con `auto_unbox`, un vector de un solo elemento saldría como un
# escalar («sur» en vez de ["sur"]), y quien lee el JSON tendría que
# distinguir los dos casos para recorrer lo mismo.
cabeza <- function(tb, k = 3) list(nombre = I(head(names(tb), k)), n = I(head(as.integer(tb), k)))


# --- Módulo 2: el puntaje medio y quién ocupa sus extremos ------------
# El módulo publica los diez primeros de cada lista; el mapa del puntaje
# tiene también un extremo de abajo. Se publica cuántos estudiantes tiene
# cada uno, y la mediana para compararlos: lo que dicen los veinte de cada
# punta está en `m2.tamano`.
fila_mm <- function(d) lapply(seq_len(nrow(d)), function(i)
  list(municipio = con_tilde(d$municipio[i]), depto = d$depto[i], n = d$n[i], punt = r10(d$punt[i])))
capa <- function(id) MAPAS$municipios$capas[[which(vapply(MAPAS$municipios$capas, `[[`, "", "id") == id)]]
cl_conteo <- capa("conteo")$clase
alta_conteo <- !is.na(cl_conteo) & cl_conteo == max(cl_conteo, na.rm = TRUE)
n_mun <- val_por_divipola(mm, "n")
visto_m2 <- list(
  tasa_altos = fila_mm(mm[order(-punt)][1:3]),
  tasa_bajos = fila_mm(mm[order(punt)][1:3]),
  mediana_n = median(mm$n),
  conteo_alta_n = sum(alta_conteo),
  conteo_alta_pct_estudiantes = r10(100 * sum(n_mun[alta_conteo]) / sum(n_mun, na.rm = TRUE)))

# --- Módulo 4: dónde cae la clase más oscura de cada esquema ----------
# La prosa dice «conmuta el esquema y mira el norte del país». Cada
# esquema pone en su clase más alta un número muy distinto de municipios
# (de 1 a 225), y esto dice cuántos y dónde: por zona del dibujo y por
# departamento.
cen_mun <- st_coordinates(suppressWarnings(st_centroid(st_geometry(mun), of_largest_polygon = TRUE)))
zona_mun <- zona_de(cen_mun[, 1], cen_mun[, 2], MAPAS$municipios$caja)
oscura_des <- lapply(capa("desercion")$vistas, function(vv) {
  cl <- vv$clase
  en <- !is.na(cl) & cl == max(cl, na.rm = TRUE)
  zt <- ordena_tabla(zona_mun[en]); dt <- ordena_tabla(mun$departamento[en])
  list(estilo = vv$estilo, clase = max(cl, na.rm = TRUE), n = sum(en),
       zonas = I(names(zt)), zonas_n = I(as.integer(zt)),
       deptos = cabeza(dt)$nombre, deptos_n = cabeza(dt)$n,
       municipios = I(if (sum(en) <= 3) con_tilde(mun$municipio[en]) else character(0)),
       municipios_depto = I(if (sum(en) <= 3) mun$departamento[en] else character(0)))
})

# --- Módulo 7: lo que cada cartograma hace con el área ---------------
# Una tabla por departamento: su parte del área del país en el mapa y en
# cada cartograma, y su parte de los estudiantes. Es lo que el ojo
# compara al pasar de un mapa a otro.
pct <- function(a) r10(100 * a / sum(a))
cl_cor <- MAPAS$dep_coropleto$clase
cen_dd <- zona_de(dd1[, 1], dd1[, 2], MAPAS$dep_coropleto$caja)
zt_dd <- ordena_tabla(cen_dd)
# El hexágono más oscuro se nombra por el departamento que MÁS le aporta
# en el reparto por área, no por el de su centro: el centro del de más
# estudiantes cae en Tolima, y lo que lo oscurece es Bogotá.
i_hex <- which.max(hexes$v)
aporte <- inter_dt[id_hex == hexes$id_hex[i_hex], .(v = sum(n_est * a / a_dep)), by = id_dep][order(-v)]
visto_m7 <- list(
  departamento = dep$nombre,
  est_pct = pct(dep$n_est),
  area_pct_mapa = pct(area_dep),
  area_pct_ncont = pct(as.numeric(st_area(carto_n))),
  area_pct_dorling = pct(as.numeric(st_area(carto_d))),
  area_pct_cont = pct(as.numeric(st_area(carto_c))),
  clase_baja_area_pct = r10(sum(pct(area_dep)[cl_cor == min(cl_cor)])),
  clase_baja_est_pct = r10(sum(pct(dep$n_est)[cl_cor == min(cl_cor)])),
  puntos_zonas = I(names(zt_dd)), puntos_zonas_n = I(as.integer(zt_dd)),
  hex_max = r10(hexes$v[i_hex]), hex_max_aporta = dep$nombre[aporte$id_dep[1]],
  hex_max_aporta_pct = r10(100 * aporte$v[1] / hexes$v[i_hex]))

# --- Módulo 11: los municipios sin un solo estudiante -----------------
sin_est <- which(presencia == 0)
visto_m11 <- list(sin_estudiantes = lapply(sin_est, function(i)
  list(municipio = con_tilde(mun$municipio[i]), depto = mun$departamento[i], zona = zona_mun[i])))

D$visto <- list(m2 = visto_m2, m4 = list(oscura = oscura_des), m7 = visto_m7, m11 = visto_m11)
message(sprintf(paste("  tasa: de %s (%d est.) a %s (%d est.), mediana %g · deserción, clase alta:",
                      "%s · cartogramas: Bogotá pasa del %.2f %% del área al %.2f %% (Olson)",
                      "· %d municipios sin estudiantes"),
                visto_m2$tasa_altos[[1]]$municipio, visto_m2$tasa_altos[[1]]$n,
                visto_m2$tasa_bajos[[1]]$municipio, visto_m2$tasa_bajos[[1]]$n, visto_m2$mediana_n,
                paste(vapply(oscura_des, function(o) sprintf("%s %d", o$estilo, o$n), ""), collapse = ", "),
                visto_m7$area_pct_mapa[dep$nombre == "Bogotá, D.C."],
                visto_m7$area_pct_ncont[dep$nombre == "Bogotá, D.C."], length(sin_est)))

# =====================================================================
# M. SALIDA
# =====================================================================
message("M. escribiendo")

# Los CSV que las pestañas de Python del capítulo leen
data.table::fwrite(data.table(
  divipola = mun_ok$divipola, municipio = mun_ok$municipio,
  departamento = mun_ok$departamento, tipo = mun_ok$tipo,
  desercion = des[ok_des],
  clase_equal = clases5[, "equal"], clase_quantile = clases5[, "quantile"],
  clase_fisher = clases5[, "fisher"], clase_sd = clases5[, "sd"],
  clase_headtails = ht_cl$clase),
  file.path(SALIDAS, "cap3_desercion.csv"))
data.table::fwrite(data.table(
  fips = nc$FIPS, condado = nc$NAME, sid74 = sid, bir74 = nc$BIR74),
  file.path(SALIDAS, "cap3_nc.csv"))
# DOS AGREGADOS MUNICIPALES, Y LOS NOMBRES DICEN CUÁL ES CUÁL.
# `por_mun` cubre a los estudiantes con educación de la madre Y puntaje
# —es la población de los módulos 8, 9 y 10— y `mm` cubre a todos los
# que tienen puntaje, que es la del módulo 2. Sobre la misma pareja de
# columnas dan cifras parecidas y DISTINTAS (r = 0,103 contra 0,100), y
# un ejercicio que leyera el archivo equivocado publicaría un número que
# no cuadra con el módulo que dice estar practicando. Se escriben los
# dos, con el sufijo que declara su cobertura.
data.table::fwrite(por_mun, file.path(SALIDAS, "cap3_municipios_edu_madre.csv"))
data.table::fwrite(mm[, .(divipola, municipio, departamento = depto, n, punt)],
                   file.path(SALIDAS, "cap3_municipios_conteo_tasa.csv"))
data.table::fwrite(data.table(
  departamento = dep$nombre, cod_dep = dep$cod_dep, n_est = dep$n_est,
  punt = dep$punt, area_km2 = area_dep / 1e6),
  file.path(SALIDAS, "cap3_departamentos.csv"))

# R3 · T3.3 (D5, lec:C3-08, C3-09): EL EXTRACTO QUE LEEN LOS BLOQUES DE CÓDIGO. Los bloques leían
# datos/procesado/ y precalculo/salidas/, llamaban a carga_municipios() y a source("precalculo/…"),
# y nada de eso viaja al sitio. `genera_datos_cap3.R` escribe en entrega/datos/ lo mínimo que falta
# (los cinco archivos `cap3_*`), comprueba que lo que ya publican los capítulos 1 y 2 sigue siendo lo
# de datos/procesado/ y mide las cifras del módulo 7 sobre el extracto y sobre el completo. Va DESPUÉS
# de los CSV de arriba, de los que copia las columnas que los bloques usan.
source(file.path(AQUI, "genera_datos_cap3.R"))
D$extracto <- extracto_cap3(D, mun, nb, nc, salidas = SALIDAS)

D$meta <- list(
  capitulo = 3,
  titulo = "Cartografia estadistica y el MAUP",
  semana = 4,
  generado = format(Sys.time(), "%Y-%m-%dT%H:%M:%S"),
  semillas = list(base = SEMILLA, particiones_contiguas = SEM_PART_CONT,
                  particiones_arbitrarias = SEM_PART_ARB, puntos = SEM_PUNTOS,
                  escala = SEM_ESCALA, escala_larga = SEM_ESCALA_LARGA, azar = SEM_AZAR,
                  azar_33 = SEM_AZAR_33,
                  arbitrarias_por_zonas = SEM_ARB_ESCALA, zonas_dibujadas = SEM_ZONAS_MAPA),
  n_anclas = N_ANCLAS,
  controles_de_comportamiento = N_CONTROLES,
  # El coste de la geometría municipal, que es lo que decide el peso del
  # capítulo y por qué se comparte entre las cuatro capas.
  geometria = list(n_municipios = nrow(mun_s), n_vertices = N_VERT_MUN,
                   q_municipal = 1024L, q_resto = QMAX),
  r_version = paste(R.version$major, R.version$minor, sep = "."),
  paquetes = list(
    sf = as.character(packageVersion("sf")),
    classInt = as.character(packageVersion("classInt")),
    cartogram = as.character(packageVersion("cartogram")),
    colorspace = as.character(packageVersion("colorspace")),
    spdep = as.character(packageVersion("spdep")),
    tmap = v_tmap))

MAPAS$meta <- list(capitulo = 3, generado = D$meta$generado)

# `na = "null"`: ver la nota de geo_escribe(). Misma guarda aquí.
txt_datos <- jsonlite::toJSON(D, auto_unbox = TRUE, digits = 10,
                              null = "null", na = "null")
if (grepl('"NA"', txt_datos, fixed = TRUE))
  stop("cap3_datos.json: hay NA escritos como la cadena \"NA\"")
writeLines(txt_datos, file.path(SALIDAS, "cap3_datos.json"), useBytes = TRUE)
message(sprintf("  cap3_datos.json: %.1f KB",
                file.size(file.path(SALIDAS, "cap3_datos.json")) / 1024))
# EL PRESUPUESTO DE ESTE CAPÍTULO ES 200 KB, NO 120, Y ESO ES UNA
# DESVIACIÓN DECLARADA (ver A.14 del plan). El §4 fija ~120 KB y afirma
# que los 1 122 municipios «simplificados a tolerancia visual» caben.
# No caben: el suelo de ms_simplify con keep_shapes = TRUE es
# ESTRUCTURAL —cada polígono conserva su anillo mínimo— y 1 122 rasgos
# no bajan de 12 547 vértices con ninguna tolerancia. Los capítulos 1 y
# 2 nunca lo tocaron porque usan la capa DEPARTAMENTAL (33 rasgos).
# Lo que sí se ha hecho es bajarlo de 653 KB a esto, por tres vías
# medidas: geometría compartida entre las cuatro capas municipales
# (-367 KB), cuantización a 1024 en el mapa municipal, y codificación
# por diferencias en todos los mapas del capítulo (-33 %).
#
# EL 2026-12-17 SUBE A 260 KB (R2): los municipios llevan ahora el color de 7
# zonificaciones, las dos paletas del módulo 5 y la presencia como capa
# categórica (un vector de 1 122 enteros cada una), y el mapa de Carolina del
# Norte lleva la tasa y la partición de Python. Es lo que `audita_cap3.py` ya
# declaraba como tope del capítulo.
geo_escribe(MAPAS, file.path(SALIDAS, "cap3_mapas.json"), presupuesto_kb = 260)

message(sprintf("\nLISTO. %d anclas comprobadas, ninguna rota; %d controles de comportamiento.", N_ANCLAS, N_CONTROLES))
