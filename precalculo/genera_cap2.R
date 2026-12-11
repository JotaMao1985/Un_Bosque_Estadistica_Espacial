# =====================================================================
# genera_cap2.R — el precálculo del capítulo 2 (T2.1b)
#
#   «SIG, sistemas de referencia y georreferenciación con sf» · semanas 2-3
#   Material de Estadística Espacial 2026-II (20929).
#
# QUÉ PRODUCE
#   precalculo/salidas/cap2_datos.json   todas las cifras de los 12 módulos
#   precalculo/salidas/cap2_mapas.json   las fuentes de los .geomapa
#   precalculo/salidas/cap2_*.csv        lo que las pestañas de Python leen
#
# LA REGLA QUE MANDA (D10): ninguna cifra del capítulo se escribe a mano.
# El JSON se guarda con 10 decimales y la prosa publica 5, para que no
# haya doble redondeo entre el texto y el bloque de código.
#
# EL RIESGO PROPIO DE ESTE CAPÍTULO, que el §6 del plan declara: es el
# más propenso a afirmaciones plausibles y falsas —«el error es
# pequeño»—. Aquí no se afirma ninguna: cada comparación de áreas, de
# distancias y de ángulos se calcula, y las que tienen valor teórico
# conocido se anclan contra él.
#
# LA REFERENCIA ES EL ELIPSOIDE, Y ESO NO ES UN DETALLE.
# `st_area()` con s2 encendido mide sobre una ESFERA, y sobre Colombia
# esa esfera infla el área un 0,44 % de mediana. Ese 0,44 % se cuela
# entero dentro de cualquier razón que lo use de referencia: con él,
# EPSG:3116 —que tiene k = 1 y por tanto NO PUEDE encoger nada— parecía
# encoger las áreas un 0,4 %. Todas las áreas «verdaderas» de este
# capítulo se miden con `area_elip()`, que apaga s2 y deja medir a
# lwgeom sobre el elipsoide. La discrepancia esfera/elipsoide no se
# esconde: es el módulo 6.
#
# Ejecutar SIEMPRE con el envoltorio, nunca con `Rscript` a pelo:
#     precalculo/rscript.sh precalculo/genera_cap2.R
# desde la carpeta `Estadistica espacial/`. Ver utf8.R y rscript.sh.
# =====================================================================

suppressPackageStartupMessages({
  library(sf)
  library(spData)
  library(jsonlite)
  library(classInt)
})

AQUI <- "precalculo"
source(file.path(AQUI, "utf8.R"))     # PRIMERO: para si el proceso no es UTF-8
source(file.path(AQUI, "fuentes.R"))
source(file.path(AQUI, "geo.R"))

SALIDAS <- file.path(AQUI, "salidas")
dir.create(SALIDAS, showWarnings = FALSE, recursive = TRUE)

SEMILLA <- 2026L
set.seed(SEMILLA)
options(stringsAsFactors = FALSE)

# Las semillas del capítulo, declaradas aquí y no repartidas por el
# archivo: equivocarse de semilla devuelve un número PARECIDO y correcto
# de aspecto, que es el peor tipo de error (lección de T1.1).
SEM_RUIDO <- 2226L      # el ruido posicional del módulo 9

r10 <- function(x) round(as.numeric(x), 10)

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
# Medir sobre el elipsoide y sobre la esfera, a propósito y por separado
#
# No es un envoltorio por comodidad: es la pieza que impide que el
# capítulo compare peras con manzanas sin enterarse. `area_elip` apaga
# s2 y deja que lwgeom integre sobre el elipsoide; `area_esf` es lo que
# hace sf por defecto. La diferencia entre las dos ES el módulo 6.
# ---------------------------------------------------------------------
con_s2 <- function(usar, expr) {
  antes <- suppressMessages(sf_use_s2(usar))
  on.exit(suppressMessages(sf_use_s2(antes)))
  suppressMessages(force(expr))
}
area_elip <- function(x) con_s2(FALSE, as.numeric(st_area(x)))
area_esf  <- function(x) con_s2(TRUE,  as.numeric(st_area(x)))
dist_elip <- function(a, b) con_s2(FALSE, as.numeric(st_distance(a, b, by_element = TRUE)))
dist_esf  <- function(a, b) con_s2(TRUE,  as.numeric(st_distance(a, b, by_element = TRUE)))
pto <- function(lon, lat, crs = 4326) st_sfc(st_point(c(lon, lat)), crs = crs)

# ---------------------------------------------------------------------
# captura() — los avisos y los errores, como DATO (D6 del plan del cap. 2)
#
# El capítulo afirmaba de memoria qué avisa y qué no: «reetiquetar no da
# ningún aviso», «la coma decimal desaparece sin ruido», «GDAL les quita
# las vocales». Las tres eran falsas en sf, y el estudiante que ejecutaba
# el bloque veía lo contrario de lo que leía. Desde la ronda 1 de la mejora
# (2026-12-03) todo lo que el capítulo diga de un aviso, de un error o de
# un comportamiento de sf, s2, GEOS o GDAL se EJECUTA aquí: el texto del
# aviso viaja al JSON y `exige()` para el guion el día que una versión
# nueva lo vuelva falso.
# ---------------------------------------------------------------------
captura <- function(expr) {
  avisos <- character(0); error <- NA_character_
  valor <- withCallingHandlers(
    tryCatch(expr, error = function(e) { error <<- conditionMessage(e); NULL }),
    warning = function(w) { avisos <<- c(avisos, conditionMessage(w)); invokeRestart("muffleWarning") })
  list(valor = valor, avisos = unique(avisos), error = error)
}
# Los mensajes de R base se traducen al idioma de la sesión: aquí sale «NAs
# introducidos por coerción» y un estudiante con R en inglés lee «NAs
# introduced by coercion». Lo que el capítulo cite de R base se captura en los
# DOS idiomas (segunda pasada de la ronda 1, 2026-12-03). Los mensajes de sf,
# s2 y GDAL no se traducen: se comprueba, no se supone.
en_ingles <- function(expr) {
  antes <- Sys.getenv("LANGUAGE", unset = NA)
  Sys.setLanguage("en")
  on.exit(if (is.na(antes)) Sys.unsetenv("LANGUAGE") else Sys.setenv(LANGUAGE = antes))
  force(expr)
}
N_CONTROLES <- 0L
exige <- function(cond, que) {
  N_CONTROLES <<- N_CONTROLES + 1L
  if (!isTRUE(cond)) stop("COMPORTAMIENTO QUE YA NO ES EL QUE EL CAPÍTULO CUENTA · ", que)
  invisible(TRUE)
}

# ---------------------------------------------------------------------
# registro() — lo que PROJ sabe de un CRS, leído de su WKT
#
# El nombre, el elipsoide con sus dos parámetros, el área de uso con su
# caja y el ORDEN DE LOS EJES. Nada de esto se escribe a mano: el quiz
# decía que 4326 y 9377 «comparten el elipsoide GRS80», y no lo comparten.
# ---------------------------------------------------------------------
registro <- function(codigo) {
  w <- st_crs(codigo)$wkt
  uno <- function(patron) {
    m <- regmatches(w, regexec(patron, w))[[1]]
    if (length(m) < 2) stop("el WKT de ", codigo, " no trae ", patron)
    m[-1]
  }
  eli <- uno('ELLIPSOID\\["([^"]+)",([0-9.]+),([0-9.]+)')
  caja <- as.numeric(strsplit(uno('BBOX\\[([-0-9.,]+)\\]'), ",")[[1]])
  ejes <- regmatches(w, gregexpr('AXIS\\["[^"]+",[a-z]+', w))[[1]]
  a <- as.numeric(eli[2]); invf <- as.numeric(eli[3])
  list(codigo = as.character(codigo),
       nombre = uno('^[A-Z]+CRS\\["([^"]+)"'),
       elipsoide = eli[1], a = a, aplanamiento_inv = invf,
       b = r10(a * (1 - 1 / invf)),
       area_uso = uno('AREA\\["([^"]+)"\\]'),
       lat_min = caja[1], lon_min = caja[2], lat_max = caja[3], lon_max = caja[4],
       ejes = sub('.*",', "", ejes),
       ejes_nombre = sub('AXIS\\["([^"]+)".*', "\\1", ejes))
}

# ---------------------------------------------------------------------
# Los nombres, con sus tildes (2026-11-02)
#
# La capa de localidades trae los nombres sin tildes («Los Martires»,
# «Fontibon»), la de departamentos trae el Distrito Capital en inglés y
# `spData::world` nombra la Antártida en inglés. El capítulo los publicaba
# tal cual: el módulo 9 decía «va de 0.22 % en Fontibon a 12.43 % en Los
# Martires», y el 8, que las estaciones «aterrizan en Antarctica». Se
# corrigen aquí, en el origen, y un nombre que no está en la tabla PARA el
# guion en vez de colarse. La tabla de las localidades es la del capítulo 5.
# ---------------------------------------------------------------------
NOMBRE_LOC <- c(
  "Antonio Narino" = "Antonio Nariño", "Barrios Unidos" = "Barrios Unidos", "Bosa" = "Bosa",
  "Chapinero" = "Chapinero", "Ciudad Bolivar" = "Ciudad Bolívar", "Engativa" = "Engativá",
  "Fontibon" = "Fontibón", "Kennedy" = "Kennedy", "La Candelaria" = "La Candelaria",
  "Los Martires" = "Los Mártires", "Puente Aranda" = "Puente Aranda",
  "Rafael Uribe Uribe" = "Rafael Uribe Uribe", "San Cristobal" = "San Cristóbal",
  "Santa Fe" = "Santa Fe", "Suba" = "Suba", "Sumapaz" = "Sumapaz", "Teusaquillo" = "Teusaquillo",
  "Tunjuelito" = "Tunjuelito", "Usaquen" = "Usaquén", "Usme" = "Usme")
# Los 32 departamentos ya traen sus tildes; solo el Distrito Capital viene en inglés.
NOMBRE_DEP <- c("Bogota Capital District" = "Bogotá D. C.")
NOMBRE_DESTINO <- c("Antarctica" = "la Antártida", "(mar abierto)" = "(mar abierto)")
con_tildes <- function(x, tabla, que) {
  falta <- setdiff(unique(x), names(tabla))
  if (length(falta)) stop(sprintf("%s sin su nombre en español: %s", que, paste(falta, collapse = ", ")))
  unname(tabla[x])
}
nombre_dep <- function(x) {
  y <- unname(ifelse(x %in% names(NOMBRE_DEP), NOMBRE_DEP[x], x))
  if (any(grepl("District|Capital|Bogota\\b", y)))
    stop("queda un departamento con el nombre en inglés: ",
         paste(y[grepl("District|Capital|Bogota\\b", y)], collapse = ", "))
  y
}

D <- list()
MAPAS <- list()
# LO QUE SOLO SE DIBUJA (R2 del capítulo 2, 2026-12-07): las curvas densas y las
# nubes de puntos de los gráficos, que la prosa no cita. Viajan en su propio
# archivo, `cap2_graficos.json`, por la misma razón que el cap. 4 separó su
# animación: cada número de `cap2_datos.json` entra en el índice del auditor de
# prosa con todos sus redondeos, y mil cifras de una nube harían «conocida» casi
# cualquier cifra de dos decimales. `audita_cap2.py` las recalcula por su cuenta.
GRAF <- list()

# =====================================================================
# A. MÓDULO 1 — La Tierra no es plana ni una esfera
# =====================================================================
message("A · elipsoide, geoide y datum")

cr <- st_crs(4326)
ea <- as.numeric(cr$SemiMajor); eb <- as.numeric(cr$SemiMinor)
apl_inv <- ea / (ea - eb)
e2 <- (ea^2 - eb^2) / ea^2

# Las dos cifras que DEFINEN el WGS84 (NIMA TR8350.2). No son medidas:
# son la definición, así que la tolerancia es de redondeo puro.
ancla(ea, 6378137, "semieje mayor del WGS84", tol = 1e-6)
ancla(apl_inv, 298.257223563, "aplanamiento inverso del WGS84", tol = 1e-6)

# Radios de curvatura a varias latitudes. M (meridiano) y N (primer
# vertical) son lo que hace que «un grado» no mida lo mismo en todas
# partes, y son la base local de la indicatriz de Tissot del módulo 3.
LATS <- c(0, 4.7110, 40, 59.9139, 80)
w_lat <- sqrt(1 - e2 * sin(LATS * pi / 180)^2)
M_lat <- ea * (1 - e2) / w_lat^3
N_lat <- ea / w_lat

# La esfera contra el elipsoide, sobre una distancia larga de verdad.
BOG <- c(-74.0721, 4.7110); OSL <- c(10.7522, 59.9139)
p_bog <- pto(BOG[1], BOG[2]); p_osl <- pto(OSL[1], OSL[2])
d_esf <- dist_esf(p_bog, p_osl); d_eli <- dist_elip(p_bog, p_osl)
# EL RADIO DE LA ESFERA DE s2 (R4 del capítulo 2, A-016). El módulo 1 dice «la esfera que
# usa s2» y desde esta ronda dice también de qué radio: se publica el que s2 trae de fábrica
# y se comprueba que la distancia de la esfera que da sf es la de una esfera de ese radio.
# R4, fase 3: se llama `radio_s2_fabrica_m` para no confundirla con `radio_s2_m`, el radio que el
# bloque de «medir» despeja del grado medido; un `exige()` de allí compara los dos.
radio_s2_fabrica_m <- s2::s2_earth_radius_meters()
exige(abs(d_esf - s2::s2_distance(s2::s2_geog_point(BOG[1], BOG[2]), s2::s2_geog_point(OSL[1], OSL[2]),
                                  radius = radio_s2_fabrica_m)) < 1e-3,
      "la distancia «de la esfera» de sf ya no es la de la esfera de radio s2_earth_radius_meters()")

# El datum: Bogotá 1975 (EPSG:4218) contra WGS84. Las mismas cifras de
# latitud y longitud, leídas en dos datums, señalan puntos distintos del
# terreno — y ningún programa avisa.
CIUDADES <- data.frame(
  ciudad = c("Bogotá", "Medellín", "Cúcuta", "Leticia", "Quibdó"),
  lon = c(-74.0721, -75.5636, -72.5078, -69.9406, -76.6612),
  lat = c(  4.7110,   6.2518,   7.8891,  -4.2150,   5.6947))
p_wgs <- st_sfc(lapply(seq_len(nrow(CIUDADES)),
                       function(i) st_point(c(CIUDADES$lon[i], CIUDADES$lat[i]))), crs = 4326)
p_bta <- st_transform(p_wgs, 4218)
xy_bta <- st_coordinates(p_bta)
# Se reinterpretan las coordenadas de Bogotá 1975 COMO SI fueran WGS84:
# eso es exactamente lo que hace un programa al que no se le dice el
# datum, y el desplazamiento resultante es el error que comete.
p_como_wgs <- st_sfc(lapply(seq_len(nrow(xy_bta)),
                            function(i) st_point(xy_bta[i, ])), crs = 4326)
desp_datum <- dist_elip(p_wgs, p_como_wgs)

# LAS TRANSFORMACIONES ENTRE LOS DOS DATUMS, LEÍDAS DE PROJ. El capítulo
# decía que el desplazamiento «está publicado como (307, 304, −318) m», con
# esa terna escrita a mano aquí, y la tabla NO sale de ella: el registro
# EPSG trae varias transformaciones de Bogotá 1975 a WGS 84, la de tres
# parámetros es una —con 10 m de exactitud declarada— y `st_transform` no
# la usa donde hay una regional mejor. Se publica la lista, la terna leída
# de la definición de PROJ, lo que daría esa terna en cada ciudad y la
# operación que PROJ pone primero para la zona de cada una.
nombre_op <- function(d) gsub("^Inverse of ", "", gsub(" ?\\+? ?axis order change \\(2D\\) ?\\+? ?", "", d))
ops_bta <- as.data.frame(sf_proj_pipelines("EPSG:4218", "EPSG:4326"))
ops_bta <- ops_bta[!is.na(ops_bta$accuracy), ]      # fuera el «ballpark», que no transforma nada
ops_bta$nombre <- nombre_op(ops_bta$description)
es_3p <- grepl("\\+proj=helmert", ops_bta$definition) & !grepl("\\+rx=", ops_bta$definition)
op_3p <- ops_bta[es_3p & ops_bta$accuracy == max(ops_bta$accuracy[es_3p]), ]
if (nrow(op_3p) != 1) stop("la transformación de tres parámetros de Bogotá 1975 ya no es una sola")
# NO ES «LA» DE TRES PARÁMETROS: hay otra, y es la más exacta de todas (la
# cazó el verificador de la ronda 1). La prosa nombra cada una por su nombre.
otras_3p <- ops_bta[es_3p & ops_bta$nombre != op_3p$nombre, ]
exige(all(grepl("\\+rx=", ops_bta$definition[!es_3p]) & grepl("\\+s=", ops_bta$definition[!es_3p])),
      "las transformaciones que no son de tres parámetros ya no llevan todas rotaciones y factor de escala")
exige(sum(es_3p) == 2 && nrow(otras_3p) == 1 && otras_3p$accuracy < min(ops_bta$accuracy[!es_3p]) &&
        all(ops_bta$accuracy[ops_bta$nombre != op_3p$nombre] < op_3p$accuracy),
      "las transformaciones de tres parámetros ya no son dos (la general, la menos exacta, y otra, la más exacta)")
terna <- vapply(c("x", "y", "z"), function(eje) as.numeric(sub(
  paste0(".*\\+proj=helmert[^s]*\\+", eje, "=([-0-9.]+).*"), "\\1", op_3p$definition)), numeric(1))
p_bta_3p <- st_transform(p_wgs, st_crs(sprintf("+proj=longlat +ellps=intl +towgs84=%s +no_defs",
                                               paste(terna, collapse = ","))))
desp_3p <- dist_elip(p_wgs, st_set_crs(st_set_crs(p_bta_3p, NA), 4326))
op_ciudad <- lapply(seq_len(nrow(CIUDADES)), function(i) {
  caja <- c(CIUDADES$lon[i] - 0.01, CIUDADES$lat[i] - 0.01, CIUDADES$lon[i] + 0.01, CIUDADES$lat[i] + 0.01)
  o <- as.data.frame(sf_proj_pipelines("EPSG:4326", "EPSG:4218", AOI = caja))[1, ]
  list(nombre = nombre_op(o$description), exactitud_m = o$accuracy)
})
exige(max(abs(desp_datum - desp_3p)) > 0.01 && max(abs(desp_datum - desp_3p)) < 10,
      "la tabla del datum ya coincide con la transformación de tres parámetros, o se aparta de ella más de su exactitud")
exige(all(vapply(op_ciudad, function(o) o$exactitud_m, 0) < op_3p$accuracy),
      "PROJ ya no pone por delante una transformación regional más exacta que la de tres parámetros")

# LO QUE LA PROSA NOMBRA DEL REGISTRO Y EL WKT NO TRAE (R4, fase 3). Se lee de la base del propio
# PROJ que usa sf (`proj.db`, una SQLite que GDAL abre como fuente de datos), para que ningún
# código ni ningún área de uso se escriba a mano:
#  · el área de uso de la otra transformación de tres parámetros, la más exacta, que PROJ no
#    ofrece en ninguna de las cinco ciudades porque solo vale en un rincón del país;
#  · el código del datum Bogotá 1975, para que el estudiante llegue a su ficha desde la prosa;
#  · el código de la conversión de 3116 y de 9377, que es la ficha donde están su meridiano
#    central y su k0.
PROJ_DB <- file.path(sf_proj_search_paths()[1], "proj.db")
if (!file.exists(PROJ_DB)) stop("no está la base de PROJ que usa sf: ", PROJ_DB)
lee_db <- function(q) as.data.frame(suppressWarnings(st_read(PROJ_DB, query = q, quiet = TRUE)))
area_otra <- lee_db(sprintf(paste(
  "SELECT e.description, e.west_lon, e.south_lat, e.east_lon, e.north_lat",
  "FROM helmert_transformation h JOIN usage u ON u.object_table_name = 'helmert_transformation'",
  "AND u.object_auth_name = h.auth_name AND u.object_code = h.code",
  "JOIN extent e ON e.auth_name = u.extent_auth_name AND e.code = u.extent_code",
  "WHERE h.auth_name = 'EPSG' AND h.name = '%s'"), otras_3p$nombre))
if (nrow(area_otra) != 1) stop("la otra transformación de tres parámetros no tiene una sola área de uso en proj.db")
# la descripción hasta el primer punto: el resto nombra a otros operadores, y no hace falta
area_otra_txt <- sub("\\.\\s.*$|\\.$", "", area_otra$description)
exige(!any(CIUDADES$lon >= area_otra$west_lon & CIUDADES$lon <= area_otra$east_lon &
             CIUDADES$lat >= area_otra$south_lat & CIUDADES$lat <= area_otra$north_lat),
      "alguna de las cinco ciudades cae ya dentro del área de uso de la transformación más exacta")
datum_bta <- lee_db(paste(
  "SELECT g.datum_code, d.name FROM geodetic_crs g JOIN geodetic_datum d",
  "ON d.auth_name = g.datum_auth_name AND d.code = g.datum_code",
  "WHERE g.auth_name = 'EPSG' AND g.code = '4218'"))
exige(nrow(datum_bta) == 1 && datum_bta$name == "Bogota 1975",
      "el sistema EPSG:4218 ya no tiene por datum uno llamado «Bogota 1975» en proj.db")
conv_db <- lee_db(paste(
  "SELECT p.code, p.conversion_code, c.name FROM projected_crs p JOIN conversion c",
  "ON c.auth_name = p.conversion_auth_name AND c.code = p.conversion_code",
  "WHERE p.auth_name = 'EPSG' AND p.code IN ('3116', '9377')"))
conv_db <- conv_db[match(c("3116", "9377"), conv_db$code), ]
exige(nrow(conv_db) == 2 && !anyNA(conv_db$conversion_code) && grepl("Bogota zone", conv_db$name[1]),
      "proj.db ya no da una conversión para 3116 (la de la zona Bogotá) y otra para 9377")

# EL REGISTRO, leído de PROJ: nombre, elipsoide, área de uso y ejes de cada
# sistema que el capítulo nombra. «OGC:CRS84» es el WGS 84 con la longitud
# primero, y se lee igual.
REG <- lapply(list(4326L, "OGC:CRS84", 3857L, 3116L, 9377L, 4686L, 4218L), registro)
names(REG) <- c("e4326", "crs84", "e3857", "e3116", "e9377", "e4686", "e4218")
ancla(REG$e4326$aplanamiento_inv, 298.257223563, "EPSG:4326 · 1/f del elipsoide WGS 84", tol = 1e-9)
ancla(REG$e9377$aplanamiento_inv, 298.257222101, "EPSG:9377 · 1/f del elipsoide GRS 1980", tol = 1e-9)
exige(REG$e4326$elipsoide == "WGS 84" && REG$e9377$elipsoide == "GRS 1980" &&
        REG$e3116$elipsoide == "GRS 1980" && REG$e4686$elipsoide == "GRS 1980",
      "los elipsoides de 4326, 9377, 3116 y 4686 ya no son WGS 84 y GRS 1980")
exige(REG$e4326$a == REG$e9377$a && REG$e4326$aplanamiento_inv != REG$e9377$aplanamiento_inv,
      "WGS 84 y GRS 1980 ya no comparten el semieje mayor y difieren en el aplanamiento")
# CÓMO SE PUBLICA, Y POR QUÉ NO TAL CUAL. El auditor de prosa da por buena
# cualquier razón entre dos cifras que vivan sueltas en el mismo objeto del
# JSON (`audita_texto_base._recorre_comparables`), así que cada cifra suelta
# de más ensancha su punto ciego. Medido al cerrar la ronda: con todo plano,
# una errata de un dígito en una cifra de cinco decimales se colaba el 8.5 %
# de las veces, contra el 5.7 % de antes de la ronda. Por eso lo nuevo viaja
# AGRUPADO —la caja del área de uso es una lista, los radios van en su
# subobjeto— y el semieje menor de cada elipsoide, que solo servía para una
# resta, no viaja: el de GRS 1980 y el de WGS 84 se distinguen en la cuarta
# decimal, justo lo que una errata cambiaría.
publica_reg <- function(r) list(
  codigo = r$codigo, nombre = r$nombre, elipsoide = r$elipsoide,
  a = r$a, aplanamiento_inv = r$aplanamiento_inv, area_uso = r$area_uso,
  caja = c(r$lon_min, r$lat_min, r$lon_max, r$lat_max),      # oeste, sur, este, norte
  ejes = r$ejes, ejes_nombre = r$ejes_nombre)
D$registro <- c(lapply(REG, publica_reg), list(
  # lo que separa a los dos elipsoides: el semieje menor, en milímetros
  dif_b_wgs84_grs80_mm = r10(1000 * (REG$e4326$b - REG$e9377$b))))

# La curva del simulador del módulo 1, cada 5° (C2-07): con solo las cinco
# latitudes de la tabla, en un eje de categorías y con `tension`, el gráfico
# dibujaba entre 0° y 4.71° un valle que la fórmula no tiene.
LAT_CURVA <- seq(0, 90, by = 5)
w_c <- sqrt(1 - e2 * sin(LAT_CURVA * pi / 180)^2)
GRAF$radios <- list(lat = LAT_CURVA, M_km = round(ea * (1 - e2) / w_c^3 / 1000, 4),
                    N_km = round(ea / w_c / 1000, 4),
                    # los dos sitios que el texto nombra, para rotularlos en la curva
                    ciudades = list(nombre = c("Bogotá", "Oslo"), lat = c(BOG[2], OSL[2])))

D$elipsoide <- list(
  a = r10(ea), b = r10(eb), a_menos_b = r10(ea - eb),
  aplanamiento_inv = r10(apl_inv), e2 = r10(e2),
  radios = list(lat = LATS, M = r10(M_lat), N = r10(N_lat),
                razon_N_M = r10(N_lat / M_lat),
                # cuánto le saca N a M, en km (la prosa decía «más de treinta» a ojo)
                n_menos_m_km = r10((N_lat - M_lat) / 1000)),
  esfera_vs_elipsoide = list(
    origen = "Bogotá", destino = "Oslo",
    d_esfera_m = r10(d_esf), d_elipsoide_m = r10(d_eli),
    dif_m = r10(d_eli - d_esf), dif_pct = r10(100 * (d_eli - d_esf) / d_eli),
    # R4: el radio de la esfera de s2, que la prosa nombra
    radio_s2_km = r10(radio_s2_fabrica_m / 1000)),
  datum = list(
    origen_epsg = 4326L, destino_epsg = 4218L,
    destino_nombre = "Bogota 1975",
    # lo que PROJ sabe de la transformación entre los dos datums
    n_transformaciones = nrow(ops_bta),
    # cuántas son de tres parámetros, y la otra (la más exacta de todas)
    de_tres_parametros = list(n = sum(es_3p), otra = otras_3p$nombre, otra_exactitud_m = otras_3p$accuracy,
                              # R4, fase 3: dónde vale, según proj.db (texto, sin cifras sueltas)
                              otra_area_uso = area_otra_txt),
    # R4, fase 3: el código del datum en el registro, como texto (es un identificador)
    datum_codigo = as.character(datum_bta$datum_code),
    transformaciones = list(nombre = ops_bta$nombre, exactitud_m = ops_bta$accuracy),
    tres_parametros = list(nombre = op_3p$nombre, exactitud_m = op_3p$accuracy,
                           terna = list(dx_m = terna[["x"]], dy_m = terna[["y"]], dz_m = terna[["z"]]),
                           desplazamiento_m = r10(desp_3p),
                           rango_m = r10(range(desp_3p)),
                           dif_max_con_la_tabla_m = r10(max(abs(desp_datum - desp_3p)))),
    operacion = vapply(op_ciudad, function(o) o$nombre, ""),
    operacion_exactitud_m = vapply(op_ciudad, function(o) o$exactitud_m, 0),
    ciudad = CIUDADES$ciudad,
    desplazamiento_m = r10(desp_datum),
    desp_medio_m = r10(mean(desp_datum)),
    desp_min_m = r10(min(desp_datum)), desp_max_m = r10(max(desp_datum))))

# =====================================================================
# B. MÓDULO 2 — Latitud y longitud no son coordenadas cartesianas
# =====================================================================
message("B · un grado, según dónde")

grado <- function(la) {
  a1 <- st_sfc(st_point(c(0, la)), crs = 4326)
  a2 <- st_sfc(st_point(c(1, la)), crs = 4326)
  b2 <- st_sfc(st_point(c(0, la + 1)), crs = 4326)
  c(lon_elip = dist_elip(a1, a2), lat_elip = dist_elip(a1, b2),
    lon_esf = dist_esf(a1, a2), lat_esf = dist_esf(a1, b2))
}
LATS_G <- c(0, 4.7110, 10, 20, 30, 40, 45, 50, 59.9139, 70, 80)
G <- as.data.frame(t(vapply(LATS_G, grado, numeric(4))))
G$lat <- LATS_G

# Las dos cifras publicadas de la geodesia elemental: un grado de latitud
# mide 110,574 km en el ecuador y 111,694 km en el polo. Con tolerancia
# de un metro, porque la fuente publica al metro.
ancla(G$lat_elip[G$lat == 0], 110574.3, "un grado de latitud en el ecuador (m)", tol = 1.0)
ancla(dist_elip(st_sfc(st_point(c(0, 89)), crs = 4326),
                st_sfc(st_point(c(0, 90)), crs = 4326)),
      111694.0, "un grado de latitud junto al polo (m)", tol = 1.5)
ancla(G$lon_elip[G$lat == 0], 111319.5, "un grado de longitud en el ecuador (m)", tol = 1.0)

# Y la consecuencia, medida sobre dato real: la distancia euclídea en
# GRADOS no es una distancia. Se compara contra la geodésica sobre las
# 361 estaciones del IDEAM.
est <- st_transform(st_read("datos/procesado/colombia_estaciones_clima.gpkg", quiet = TRUE), 4326)
xy_est <- st_coordinates(est)
n_est <- nrow(est)
set.seed(SEMILLA)
pares <- cbind(sample(n_est, 2000, replace = TRUE), sample(n_est, 2000, replace = TRUE))
pares <- pares[pares[, 1] != pares[, 2], ]
d_grados <- sqrt((xy_est[pares[, 1], 1] - xy_est[pares[, 2], 1])^2 +
                 (xy_est[pares[, 1], 2] - xy_est[pares[, 2], 2])^2)
d_real <- dist_elip(st_geometry(est)[pares[, 1]], st_geometry(est)[pares[, 2]])
# Si un grado midiera lo mismo en las dos direcciones, la razón
# metros/grado sería constante. Se mide cuánto varía.
razon_km_grado <- (d_real / 1000) / d_grados

# La curva densa del simulador del módulo 2 (C2-07, C2-08): cada 5° de 0 a 85,
# medida sobre el elipsoide y sobre la esfera de s2 igual que la tabla.
LAT_G_CURVA <- seq(0, 85, by = 5)
Gc <- as.data.frame(t(vapply(LAT_G_CURVA, grado, numeric(4))))
GRAF$grados <- list(lat = LAT_G_CURVA, lon_elip_m = round(Gc$lon_elip, 2),
                    lat_elip_m = round(Gc$lat_elip, 2), lat_esf_m = round(Gc$lat_esf, 2))
exige(all(diff(Gc$lat_elip) > 0) && diff(range(Gc$lat_esf)) < 1e-6,
      "el grado de latitud ya no crece sobre el elipsoide, o ya no es constante sobre la esfera de s2")

D$grados <- list(
  lat = G$lat,
  lon_m_elipsoide = r10(G$lon_elip), lat_m_elipsoide = r10(G$lat_elip),
  lon_m_esfera = r10(G$lon_esf), lat_m_esfera = r10(G$lat_esf),
  # cuánto encoge el grado de longitud desde el ecuador
  lon_pct_del_ecuador = r10(100 * G$lon_elip / G$lon_elip[1]),
  bogota_vs_oslo = r10(G$lon_elip[G$lat == 4.7110] / G$lon_elip[G$lat == 59.9139]),
  # el grado de LATITUD sobre la esfera es constante y sobre el
  # elipsoide no: la esfera esconde el achatamiento
  lat_esfera_constante = r10(diff(range(G$lat_esf))),
  lat_elipsoide_recorrido_m = r10(diff(range(G$lat_elip))),
  euclidea = list(
    n_pares = nrow(pares), n_estaciones = n_est,
    km_por_grado_med = r10(median(razon_km_grado)),
    km_por_grado_min = r10(min(razon_km_grado)),
    km_por_grado_max = r10(max(razon_km_grado)),
    recorrido_pct = r10(100 * (max(razon_km_grado) / min(razon_km_grado) - 1)),
    corr = r10(cor(d_grados, d_real))))

# R3 · T3.2 (par:C2-31): QUÉ ES «UN GRADO DE LONGITUD» EN LA TABLA. Lo que se
# publica es la GEODÉSICA entre (0, φ) y (1, φ), que no sigue el paralelo: el
# arco de paralelo, (π/180)·N(φ)·cos φ, es un poco más largo, salvo en el
# ecuador, donde el paralelo es una geodésica. Y el de latitud se toma de φ a
# φ + 1, no centrado en φ. Se publican el arco y la diferencia en el ecuador y
# en Oslo, que es donde la prosa los nombra.
N_de <- function(la) ea / sqrt(1 - e2 * sin(la * pi / 180)^2)      # ea y e2: los del WGS84, sección A
arco_par <- function(la) (pi / 180) * N_de(la) * cos(la * pi / 180)
i_par <- c(which(G$lat == 0), which(G$lat == 59.9139))
# R3, segunda pasada (V-12): la prosa ya no imprime «varía 0.00000000 m»; dice que
# sobre la esfera el grado de latitud no varía. Lo que lo respalda: su recorrido,
# entre el ecuador y la última latitud de la tabla, no llega a un micrómetro, que
# es el redondeo de r10() sobre metros.
exige(diff(range(G$lat_esf)) < 1e-6,
      "sobre la esfera el grado de latitud ya no es constante a la precisión con que se publica")
D$grados$paralelo <- list(
  lat = G$lat[i_par], arco_m = r10(arco_par(G$lat[i_par])),
  dif_m = r10(arco_par(G$lat[i_par]) - G$lon_elip[i_par]))
exige(abs(D$grados$paralelo$dif_m[1]) < 1e-3 && D$grados$paralelo$dif_m[2] > 0,
      "el arco de paralelo ya no coincide con la geodésica en el ecuador, o ya no es más largo que ella en Oslo")

# =====================================================================
# C. MÓDULO 3 — Proyectar es elegir qué destruir (Tissot)
# =====================================================================
message("C · las seis proyecciones, con la distorsión medida")

geo_tissot_autoprueba()      # las tres anclas matemáticas del medidor
N_ANCLAS <- N_ANCLAS + 3L    # Mercator conforme · Mollweide equivalente · eqc

PROY_MUNDO <- list(
  list(nombre = "Mercator", crs = "+proj=merc +ellps=WGS84 +units=m +no_defs",
       familia = "conforme"),
  list(nombre = "Web Mercator (3857)", crs = 3857,
       familia = "ni conforme ni equivalente (es conforme sobre la esfera, no sobre el elipsoide)"),
  list(nombre = "Mollweide", crs = "+proj=moll +ellps=WGS84 +units=m +no_defs",
       familia = "equivalente sobre la esfera"),
  list(nombre = "Equal Earth", crs = "+proj=eqearth +ellps=WGS84 +units=m +no_defs",
       familia = "equivalente"),
  list(nombre = "Robinson", crs = "+proj=robin +ellps=WGS84 +units=m +no_defs",
       familia = "compromiso"),
  list(nombre = "Azimutal equidistante (Bogotá)",
       crs = "+proj=aeqd +lat_0=4.711 +lon_0=-74.0721 +ellps=WGS84 +units=m +no_defs",
       familia = "equidistante desde el centro"))

REJ <- expand.grid(lon = seq(-150, 150, by = 60), lat = seq(-60, 60, by = 30))

mundo <- world[, c("name_long", "continent")]
# Mercator manda la latitud 90 al infinito, así que TODO atlas recorta.
# Se recorta una vez, para las seis vistas, y se declara: es parte de la
# lección, no una trampa para que el mapa salga bonito.
LAT_CORTE <- 84
s2_antes <- suppressMessages(sf_use_s2(FALSE))
mundo <- suppressWarnings(suppressMessages(
  st_crop(st_make_valid(mundo),
          st_bbox(c(xmin = -180, ymin = -LAT_CORTE, xmax = 180, ymax = LAT_CORTE)))))
# LO QUE SE MIDE Y LO QUE SE DIBUJA NO SON LO MISMO, y conviene decirlo.
# La razón de área se mide sobre los 177 PAÍSES —es la cifra que el
# capítulo cita, y sobre países reales significa algo—; lo que viaja
# dentro del HTML es el mundo DISUELTO POR CONTINENTE, porque 177
# polígonos bajo seis proyecciones son 95 KB de los 120 del capítulo
# entero. La forma del planeta, que es lo que el mapa tiene que enseñar,
# sobrevive intacta a la disolución.
continentes <- suppressWarnings(suppressMessages(
  st_make_valid(aggregate(mundo["continent"], by = list(cont = mundo$continent),
                          FUN = function(z) z[1]))))
suppressMessages(sf_use_s2(s2_antes))
ancla(nrow(world), 177, "países de spData::world", tol = 0)

# La razón de área, país a país, sobre la geometría SIN disolver.
razon_pais <- function(crs) {
  ap <- suppressMessages(as.numeric(st_area(st_transform(mundo, crs))))
  ap / area_elip(mundo)
}
rz_mundo <- lapply(PROY_MUNDO, function(p) razon_pais(p$crs))

# LA PRIMERA VISTA DEL MAPA: LA LONGITUD Y LA LATITUD COMO SI FUERAN UN PLANO
# (R2 del capítulo 2, 2026-12-07, C2-02). El módulo 3 decía «la primera vista
# trata la longitud y la latitud como si fueran coordenadas planas» y la
# primera era Mercator: ninguna de las seis lo hacía. Dibujar lon y lat tal
# cual, como x e y, es la equirrectangular de paralelo estándar 0 (plate
# carrée): x = a·λ, y = a·φ. Se dibuja con su nombre y se MIDE como las
# demás. Va solo en el mapa: la tabla del módulo y la razón de área sobre
# los 177 países siguen siendo las de las seis proyecciones de PROY_MUNDO.
PROY_PLANO <- list(nombre = "Equirrectangular (lon/lat tal cual)",
                   crs = "+proj=eqc +ellps=WGS84 +units=m +no_defs",
                   familia = "ni conforme ni equivalente")
# LA RETÍCULA Y EL BORDE (C2-17): meridianos y paralelos cada 30°, y el borde
# del dominio que se dibuja (±180° y ±LAT_CORTE). Se densifican para que las
# proyecciones de meridianos curvos los dibujen curvos: cada 6° de latitud en
# los meridianos y cada 5° de longitud en los paralelos.
PASO_RET <- 30
linea_ll <- function(m) st_linestring(m)
mer_lin <- lapply(seq(-180 + PASO_RET, 180 - PASO_RET, by = PASO_RET), function(lo)
  linea_ll(cbind(lo, seq(-LAT_CORTE, LAT_CORTE, length.out = 29))))
par_lin <- lapply(seq(-60, 60, by = PASO_RET), function(la)
  linea_ll(cbind(seq(-180, 180, by = 5), la)))
RETICULA <- st_sfc(c(mer_lin, par_lin), crs = 4326)
BORDE <- st_sfc(list(
  linea_ll(cbind(seq(-180, 180, by = 5), LAT_CORTE)),
  linea_ll(cbind(seq(-180, 180, by = 5), -LAT_CORTE)),
  linea_ll(cbind(-180, seq(-LAT_CORTE, LAT_CORTE, length.out = 29))),
  linea_ll(cbind(180, seq(-LAT_CORTE, LAT_CORTE, length.out = 29)))), crs = 4326)

# LA AZIMUTAL, CON SU BORDE DE VERDAD (verificación de R2, V-11). El borde de una
# azimutal equidistante es el ANTÍPODA de su centro: todo punto se dibuja a su
# distancia de Bogotá, y el más lejano posible es el antípoda, que se abre en
# el círculo exterior del disco. Se dibuja como el círculo de los puntos a
# ANILLO_KM del antípoda, que en la proyección es una circunferencia exacta de
# radio (distancia al antípoda − ANILLO_KM): se traza en el plano de la azimutal
# y se queda en él (st_transform a su propio CRS no lo toca). ANILLO_KM es 20 y no
# 50 porque hay tierra a 45 km del antípoda (la costa del sur de Sumatra), y un
# anillo de 50 la dejaba fuera. Dos intentos fallidos: st_buffer de s2 daba un
# anillo ondulado de ±15 km, y llevar el círculo a lon/lat y volver lo rompía en
# cuerdas que cruzaban el disco: cerca del antípoda las geodésicas del elipsoide
# desde Bogotá no son únicas, y la ida y vuelta cambia el acimut de algunos puntos.
# Y la retícula se densifica cerca del antípoda: allí un tramo corto del globo
# se estira a lo largo del borde, y con un punto cada 6° salían cuerdas rectas.
i_azi <- which(startsWith(vapply(PROY_MUNDO, `[[`, "", "nombre"), "Azimutal"))
crs_azi <- PROY_MUNDO[[i_azi]]$crs
c_azi <- as.numeric(sub(".*\\+lon_0=([-0-9.]+).*", "\\1", crs_azi))
c_azi <- c(c_azi, as.numeric(sub(".*\\+lat_0=([-0-9.]+).*", "\\1", crs_azi)))
antipoda <- c(c_azi[1] + 180, -c_azi[2])
ANILLO_KM <- 20
d_antipoda_km <- dist_elip(pto(c_azi[1], c_azi[2]), pto(antipoda[1], antipoda[2])) / 1000
ang_an <- seq(0, 2 * pi, length.out = 121)
r_an_m <- (d_antipoda_km - ANILLO_KM) * 1000
anillo <- st_sfc(st_linestring(cbind(r_an_m * cos(ang_an), r_an_m * sin(ang_an))), crs = crs_azi)
# Lejos del antípoda basta un punto cada 6° (los meridianos de una azimutal son rectas
# radiales); a menos de 20° de él, uno cada grado. Más fino pesaba 11 KB (V-13).
denso <- function(fijo, centro, base = 6, fino = 1, cerca = 20, de = -LAT_CORTE, a = LAT_CORTE) {
  v <- seq(de, a, by = base)
  if (abs(fijo - centro[1]) <= cerca)
    v <- c(v, seq(max(de, centro[2] - cerca), min(a, centro[2] + cerca), by = fino))
  sort(unique(c(v, a)))
}
mer_az <- lapply(seq(-180 + PASO_RET, 180 - PASO_RET, by = PASO_RET), function(lo)
  linea_ll(cbind(lo, denso(lo, c(antipoda[1], antipoda[2])))))
par_az <- lapply(seq(-60, 60, by = PASO_RET), function(la)
  linea_ll(cbind(denso(la, c(antipoda[2], antipoda[1]), de = -180, a = 180), la)))
PROY_MUNDO[[i_azi]]$reticula <- st_sfc(c(mer_az, par_az), crs = 4326)
PROY_MUNDO[[i_azi]]$borde <- anillo
# Que el anillo sea el borde: proyectado, todos sus puntos quedan a la distancia
# del antípoda menos ANILLO_KM, y ningún vértice de tierra ni de la retícula
# queda más lejos del centro que él.
r_proj <- function(g) {                    # geometría a geometría: la tierra mezcla tipos
  gt <- st_transform(g, crs_azi)
  xy <- do.call(rbind, lapply(seq_along(gt), function(i) st_coordinates(gt[i])[, 1:2, drop = FALSE]))
  sqrt(xy[, 1]^2 + xy[, 2]^2)
}
r_anillo <- r_proj(anillo)
# El anillo es un círculo exacto del plano; queda entre la tierra y el antípoda,
# sus vértices consecutivos están cerca (ninguna cuerda) y nada se le sale.
exige(max(abs(r_anillo / 1000 - (d_antipoda_km - ANILLO_KM))) < 0.01 &&
        max(sqrt(rowSums(diff(st_coordinates(anillo)[, 1:2])^2))) < 2 * pi * r_an_m / 100 &&
        max(r_proj(st_geometry(continentes))) < min(r_anillo) &&
        max(r_proj(PROY_MUNDO[[i_azi]]$reticula)) < max(r_anillo),
      "el anillo del antípoda ya no es el borde de la azimutal: algo de tierra o de retícula queda fuera de él")

MAPAS$proyecciones_mundo <- geo_proyeccion(
  continentes, c(list(PROY_PLANO), PROY_MUNDO),
  titulo = "El mundo en equirrectangular y bajo seis proyecciones",
  presupuesto = 450L, verbose = FALSE,
  tissot = list(lon = REJ$lon, lat = REJ$lat), radio_km = 500,
  reticula = RETICULA, borde = BORDE, reticula_paso = PASO_RET)
# En la azimutal el borde del rectángulo lon/lat no es el borde del mapa: el
# meridiano ±180° proyectado cruza el interior como un arco oscuro que parece una
# costa. Su borde es el anillo del antípoda, de arriba (C2-17, y V-11 de la
# verificación de R2): todas las vistas traen borde, y solo la azimutal el suyo.
n_vis_borde <- sum(vapply(MAPAS$proyecciones_mundo$vistas, function(v) !is.null(v$borde), logical(1)))
exige(n_vis_borde == length(PROY_MUNDO) + 1L,
      "alguna vista del mundo se quedó sin borde")
exige(length(MAPAS$proyecciones_mundo$vistas) == length(PROY_MUNDO) + 1L &&
        MAPAS$proyecciones_mundo$vistas[[1]]$nombre == PROY_PLANO$nombre,
      "el mapa del mundo ya no abre con la vista de la longitud y la latitud como plano")
# Que esa vista sea lo que su nombre dice: las x de la rejilla son proporcionales a la
# longitud y las y a la latitud, con la misma constante (el semieje mayor del WGS 84).
xy_plano <- st_coordinates(st_transform(
  st_sfc(lapply(seq_len(nrow(REJ)), function(i) st_point(c(REJ$lon[i], REJ$lat[i]))), crs = 4326),
  PROY_PLANO$crs))
exige(max(abs(xy_plano[, 1] - REJ$lon * pi / 180 * ea)) < 1e-3 &&
        max(abs(xy_plano[, 2] - REJ$lat * pi / 180 * ea)) < 1e-3,
      "la vista «longitud y latitud como plano» ya no dibuja x = a·lon, y = a·lat")
v_plano <- MAPAS$proyecciones_mundo$vistas[[1]]
exige(!v_plano$es_conforme && !v_plano$es_equivalente,
      "la vista de la longitud y la latitud como plano ya no es ni conforme ni equivalente")

vis <- MAPAS$proyecciones_mundo$vistas[-1]   # las seis de PROY_MUNDO, en su orden
tab <- data.frame(
  nombre = vapply(vis, `[[`, character(1), "nombre"),
  familia = vapply(vis, `[[`, character(1), "familia"),
  omega_med = vapply(vis, `[[`, numeric(1), "omega_med"),
  omega_max = vapply(vis, `[[`, numeric(1), "omega_max"),
  s_med = vapply(vis, `[[`, numeric(1), "s_med"),
  s_min = vapply(vis, `[[`, numeric(1), "s_min"),
  s_max = vapply(vis, `[[`, numeric(1), "s_max"),
  razon_med = vapply(rz_mundo, median, numeric(1)),
  razon_min = vapply(rz_mundo, min, numeric(1)),
  razon_max = vapply(rz_mundo, max, numeric(1)),
  estiramiento = vapply(rz_mundo, function(r) max(r) / min(r), numeric(1)),
  conforme = vapply(vis, `[[`, logical(1), "es_conforme"),
  equivalente = vapply(vis, `[[`, logical(1), "es_equivalente"))

# EL TEOREMA DE TISSOT, comprobado y no citado: ninguna proyección del
# plano puede ser conforme y equivalente a la vez. Si alguna vista
# saliera con las dos banderas, o el medidor está mal o la geometría
# diferencial ha cambiado; las dos merecen que el guion pare.
if (any(tab$conforme & tab$equivalente))
  stop("ANCLA ROTA · una proyección sale conforme Y equivalente: eso es imposible")
N_ANCLAS <- N_ANCLAS + 1L
# Y la contraria: que haya al menos una de cada, o el capítulo no tiene
# los dos ejemplos que promete.
if (!any(tab$conforme) || !any(tab$equivalente))
  stop("las seis proyecciones no incluyen una conforme y una equivalente")

# Mercator: el factor de escala tiene que ser sec(phi). Se comprueba
# contra la fórmula, no contra la fe.
t_merc <- geo_tissot(PROY_MUNDO[[1]]$crs, rep(0, 4), c(0, 30, 45, 60))
ancla(t_merc$a[1], 1, "Mercator: escala 1 en el ecuador", tol = 1e-6)
ancla(t_merc$s[3] / t_merc$a[3]^2, 1, "Mercator: s = k^2 (es conforme)", tol = 1e-6)
# R3 · T3.2 (par:C2-29): el bloque del módulo 3 CALCULA la escala de Mercator a
# 45° con la fórmula del elipsoide, k = √(1 − e² sin² φ) / cos φ, leyendo e² del
# propio CRS, y la eleva al cuadrado. Antes imprimía un literal. Lo que imprime
# tiene que ser, a cinco cifras, lo que el capítulo mide sobre la proyección.
cr4326 <- st_crs(4326)
e2_bloque <- 1 - (as.numeric(cr4326$SemiMinor) / as.numeric(cr4326$SemiMajor))^2
k_merc45 <- sqrt(1 - e2_bloque * sin(pi / 4)^2) / cos(pi / 4)
exige(round(k_merc45^2, 5) == round(t_merc$s[3], 5),
      "la escala de área de Mercator a 45° calculada con la fórmula ya no es la medida sobre la proyección")
# R3 · T3.2 (lec:C2-14): la tabla del módulo 3 explica por qué 3857 no es conforme
# sobre el elipsoide: PROJ lo define como un Mercator sobre una ESFERA de radio
# igual al semieje mayor, y se aplica a coordenadas del elipsoide WGS84.
p4_3857 <- st_crs(3857)$proj4string
exige(grepl("+proj=merc", p4_3857, fixed = TRUE) && grepl("+a=6378137 +b=6378137", p4_3857, fixed = TRUE),
      "EPSG:3857 ya no es, para PROJ, un Mercator sobre una esfera de radio 6 378 137 m")

# R3, segunda pasada (V-01): Mollweide, en PROJ, va sobre una ESFERA de radio a =
# semieje mayor (no la de s2, de radio medio, que usa el módulo 6). Sobre esa esfera
# es equivalente, así que medida contra el elipsoide su escala de área es el cociente
# de los dos elementos de área, a² cos φ / (M N cos φ) = a² / (M N) = w⁴ / (1 − e²),
# con w² = 1 − e² sin² φ: máxima en el ecuador y mínima en la latitud más alta de la
# rejilla. La prosa dice «una esfera del radio del ecuador»; esto lo comprueba.
s_moll_esfera_a <- function(phi_g) (1 - e2 * sin(phi_g * pi / 180)^2)^2 / (1 - e2)
i_moll <- which(vapply(PROY_MUNDO, `[[`, "", "nombre") == "Mollweide")
lat_rej_max <- max(abs(REJ$lat))
exige(abs(tab$s_max[i_moll] - s_moll_esfera_a(0)) < 1e-5 &&
        abs(tab$s_min[i_moll] - s_moll_esfera_a(lat_rej_max)) < 1e-5,
      "la escala de área de Mollweide ya no es la de una esfera de radio a medida contra el elipsoide, a²/(MN)")
D$proyecciones <- list(
  n_paises = nrow(mundo),
  n_dibujados = as.integer(MAPAS$proyecciones_mundo$n),
  dibujado = "continentes disueltos; la razón de área se mide sobre los países sin disolver",
  lat_corte = LAT_CORTE,
  n_indicatrices = nrow(REJ),
  radio_km = 500,
  tabla = list(
    nombre = tab$nombre, familia = tab$familia,
    omega_med_grados = r10(tab$omega_med * 180 / pi),
    omega_max_grados = r10(tab$omega_max * 180 / pi),
    s_med = r10(tab$s_med), s_min = r10(tab$s_min), s_max = r10(tab$s_max),
    razon_med = r10(tab$razon_med), razon_min = r10(tab$razon_min),
    razon_max = r10(tab$razon_max),
    estiramiento = r10(tab$estiramiento),
    conforme = tab$conforme, equivalente = tab$equivalente),
  mercator = list(
    lat = t_merc$lat, escala = r10(t_merc$a), area = r10(t_merc$s),
    sec_phi = r10(1 / cos(t_merc$lat * pi / 180))),
  # Se recalcula desde la tabla, no se hereda de ninguna bandera:
  # una lista que dijera de sí misma «ninguna cumple las dos» no es
  # evidencia de nada (regla 4 de la auditoría).
  ninguna_conforme_y_equivalente = !any(tab$conforme & tab$equivalente))

# =====================================================================
# D. MÓDULO 4 — EPSG en la práctica: 4326, 3857, 3116, 9377
# =====================================================================
message("D · los cuatro códigos EPSG que este curso usa")

mun <- carga_municipios()
ancla(nrow(mun), 1122, "municipios de la capa nacional", tol = 0)
mun_ll <- st_transform(mun, 4326)
area_verdad <- area_elip(mun_ll)          # el elipsoide, no la esfera

EPSG_LISTA <- list(
  list(codigo = 3857L, nombre = "Web Mercator", tipo = "Mercator esférico"),
  list(codigo = 3116L, nombre = "MAGNA-SIRGAS / Colombia Bogotá zone",
       tipo = "transversa de Mercator, k = 1"),
  list(codigo = 9377L, nombre = "MAGNA-SIRGAS 2018 / Origen-Nacional",
       tipo = "transversa de Mercator, k = 0.9992"))

epsg_fila <- function(e) {
  ap <- as.numeric(st_area(st_transform(mun_ll, e$codigo)))
  rz <- ap / area_verdad
  peor <- which.max(abs(rz - 1))
  list(codigo = e$codigo, nombre = e$nombre, tipo = e$tipo,
       razon_med = r10(median(rz)), razon_min = r10(min(rz)), razon_max = r10(max(rz)),
       estiramiento = r10(max(rz) / min(rz)),
       peor_municipio = mun$municipio[peor], peor_dpto = mun$departamento[peor],
       peor_razon = r10(rz[peor]),
       # cuántos municipios se salen del 1 % de error
       n_sobre_1pct = sum(abs(rz - 1) > 0.01))
}
filas <- lapply(EPSG_LISTA, epsg_fila)
names(filas) <- vapply(EPSG_LISTA, function(e) paste0("e", e$codigo), character(1))

# LAS DOS ANCLAS TEÓRICAS DE ESTE MÓDULO, y son exactas:
# una transversa de Mercator es conforme, así que su razón de ÁREA es
# k^2 en el meridiano central y crece hacia los lados. Por tanto el
# MÍNIMO de la razón sobre todo el país tiene que ser exactamente k^2.
ancla(filas$e9377$razon_min, 0.9992^2, "EPSG:9377 · razón de área mínima = k^2", tol = 5e-5)
ancla(filas$e3116$razon_min, 1.0, "EPSG:3116 · razón de área mínima = k^2 = 1", tol = 5e-5)

# 3116 fuera de su zona: se mide el error a lo largo de la longitud,
# porque el argumento del módulo es que 3116 sirve en Bogotá y no en
# Leticia, y eso hay que verlo en una tabla.
cen <- st_coordinates(st_centroid(st_geometry(mun_ll)))
LON_MC_3116 <- -74.0775079166667          # se ancla contra el CRS en el bloque de los meridianos
LON_MC_9377 <- -73                        # ídem
dist_mc_3116 <- abs(cen[, 1] - LON_MC_3116)
rz_3116 <- as.numeric(st_area(st_transform(mun_ll, 3116))) / area_verdad
rz_9377 <- as.numeric(st_area(st_transform(mun_ll, 9377))) / area_verdad
bandas <- cut(dist_mc_3116, breaks = c(-Inf, 1, 2, 3, 4, 5, Inf),
              labels = c("<1°", "1-2°", "2-3°", "3-4°", "4-5°", ">5°"))
# Las medianas por banda (`por_banda`) se publicaban hasta la verificación de R2:
# juntaban los dos lados del meridiano y fingían un cruce. Ver `lados`, abajo.

# EL ARCHIPIÉLAGO MANDA, Y CASI PUBLICO LO CONTRARIO.
#
# Iba a escribir que 9377 minimiza el peor caso nacional, que es para lo
# que el IGAC le puso k = 0,9992. Sobre el PAÍS ENTERO el dato dice lo
# contrario: gana 3116, porque el peor caso de los dos es San Andrés y el
# archipiélago está 700 km mar adentro, más cerca del meridiano de 3116
# (-74,08) que del de 9377 (-73). Separando continente e islas se ve lo
# que de verdad pasa, y es mejor material que la frase que yo tenía
# preparada: 9377 gana el PEOR CASO continental, que es su promesa, y
# pierde la MEDIANA, que es lo que cuesta bajar el factor de escala.
insular <- substr(mun$divipola, 1, 2) == "88"
err3116 <- 100 * abs(rz_3116 - 1); err9377 <- 100 * abs(rz_9377 - 1)
tierra_firme <- list(
  n = sum(!insular),
  max_3116_pct = r10(max(err3116[!insular])), max_9377_pct = r10(max(err9377[!insular])),
  med_3116_pct = r10(median(err3116[!insular])), med_9377_pct = r10(median(err9377[!insular])),
  peor_municipio = mun$municipio[!insular][which.max(err9377[!insular])],
  peor_dpto = mun$departamento[!insular][which.max(err9377[!insular])])
archipielago <- list(
  n = sum(insular), municipios = mun$municipio[insular],
  max_3116_pct = r10(max(err3116[insular])), max_9377_pct = r10(max(err9377[insular])),
  # municipio a municipio: cualquiera de los dos, él solo, invierte la respuesta
  err_3116_pct = r10(err3116[insular]), err_9377_pct = r10(err9377[insular]),
  lon_centroide = r10(cen[insular, 1]))

# EPSG:3116 ES UNA ZONA DE CINCO, Y SE COMPARABA COMO SI FUERA NACIONAL.
# El registro la llama «Colombia Bogota zone» y le da un área de uso de
# tres grados de ancho. Las otras cuatro (3114, 3115, 3117 y 3118) tienen
# cada una su franja; 9377, el «Origen-Nacional», es el único de los seis
# cuya área de uso es Colombia entera, islas incluidas. Se lee todo del
# registro y se mide qué pasa DENTRO de la zona y FUERA: usar 3116 sobre el
# país entero es usarla fuera de su franja en una parte de los municipios,
# y San Andrés es el caso extremo de eso, no un capricho del dato.
ZONAS <- lapply(3114:3118, registro)
z3116 <- REG$e3116
en_zona <- cen[, 1] >= z3116$lon_min & cen[, 1] <= z3116$lon_max
exige(z3116$lon_max - z3116$lon_min < 3.5 && !any(en_zona[insular]) &&
        REG$e9377$lon_min < min(cen[, 1]) && REG$e9377$lon_max > max(cen[, 1]),
      "el área de uso de 3116 ya no es una franja de unos 3° que deja fuera al archipiélago, o la de 9377 ya no cubre el país")
# A qué distancia del continente queda cada isla: el tramo más corto se
# busca en el plano de 9377 y se mide sobre el elipsoide.
mun_9377 <- st_transform(mun, 9377)
cont_9377 <- st_union(st_geometry(mun_9377)[!insular])
dist_isla_km <- vapply(which(insular), function(i) {
  tramo <- st_coordinates(st_transform(st_cast(
    st_nearest_points(st_geometry(mun_9377)[i], cont_9377), "POINT"), 4326))
  dist_elip(pto(tramo[1, 1], tramo[1, 2]), pto(tramo[2, 1], tramo[2, 2])) / 1000
}, numeric(1))
# El área TOTAL del país, que es la cifra que un informe nacional publica.
area_total <- function(crs) sum(as.numeric(st_area(st_transform(mun_ll, crs))))
err_total <- function(crs) 100 * (area_total(crs) / sum(area_verdad) - 1)
rz_3857 <- as.numeric(st_area(st_transform(mun_ll, 3857))) / area_verdad
err3857 <- 100 * abs(rz_3857 - 1)

# QUIÉN GANA NO DEPENDE DE LA DISTANCIA, SINO DEL LADO (verificación de R2,
# V-01, 2026-12-07). El módulo situaba «el cruce» en la banda de 4-5° por la
# MEDIANA de cada banda, que junta los municipios del este y los del oeste del
# meridiano de 3116. Contados por lado, municipio a municipio, no hay cruce: más
# allá de 2° gana 9377 en TODOS los del este y 3116 en TODOS los del oeste, y la
# mediana de 4-5° cambiaba de ganador solo porque en esa banda hay más
# municipios al este. Lo que sí hay es una franja: la de 1-2° al oeste, donde
# 9377 gana casi siempre porque por ella pasa la línea en que SU escala de área
# vale 1 (su k < 1 encoge el centro y la escala sube hasta 1 a unos 2° de su
# meridiano). Se publican las cuentas por lado y banda, y esa línea, medida con
# geo_tissot sobre la latitud mediana de los municipios continentales.
lado_este <- cen[, 1] > LON_MC_3116
gana9377_mun <- err9377 < err3116
cuenta_lado <- function(s) list(n = as.integer(table(bandas[s])),
                                gana_9377 = as.integer(table(bandas[s & gana9377_mun])))
LADOS <- list(este = cuenta_lado(lado_este), oeste = cuenta_lado(!lado_este))
BANDA_LEJOS <- 3L                    # «más allá de 2°»: las bandas 2-3°, 3-4°, 4-5° y >5°
lejos <- BANDA_LEJOS:nlevels(bandas)
LAT_ESCALA1 <- median(cen[!insular, 2])
s_9377 <- function(lon) geo_tissot(9377, lon, rep(LAT_ESCALA1, length(lon)))$s - 1
lon_escala1 <- c(oeste = uniroot(s_9377, c(-78, -73))$root, este = uniroot(s_9377, c(-73, -68))$root)
i_franja <- 2L                       # la banda 1-2°, al oeste
d_esc1_oeste <- LON_MC_3116 - lon_escala1[["oeste"]]
exige(all(LADOS$este$gana_9377[lejos] == LADOS$este$n[lejos]) &&
        all(LADOS$oeste$gana_9377[lejos] == 0L) &&
        all(LADOS$este$gana_9377[seq_len(BANDA_LEJOS - 1L)] == 0L) &&
        LADOS$oeste$gana_9377[1] < LADOS$oeste$n[1] / 10 &&
        LADOS$oeste$gana_9377[i_franja] > 0.9 * LADOS$oeste$n[i_franja] &&
        d_esc1_oeste > 1 && d_esc1_oeste < 2 &&
        sum(LADOS$este$n, LADOS$oeste$n) == nrow(mun),
      paste("quién gana entre 3116 y 9377 ya no es lo que dice el módulo 4: más allá de 2°, 9377 en todos los",
            "del este y 3116 en todos los del oeste; más cerca, 3116, salvo la franja occidental de 1-2°, donde",
            "pasa la línea de escala 1 de 9377"))

# R3 · T3.2 (par:C2-22, C2-30): EL PANEL DEL ERROR DE LA TRANSVERSA DE MERCATOR.
# La prosa decía que el error «crece al alejarse del meridiano, y crece rápido» y
# que un k₀ < 1 «reparte el error», sin deducir ninguna de las dos cosas ni decir
# dónde está el error nulo de 9377. El panel lo deduce sobre la ESFERA (Mercator
# girado 90°: k = k₀ / cos θ, con θ la distancia angular al meridiano central y
# sin θ = cos φ · sin Δλ), lo aproxima por su serie (s = k² ≈ k₀² (1 + θ²)) y aquí
# se mide cuánto se aleja esa aproximación de lo que PROJ calcula sobre el
# elipsoide, a la latitud mediana de los municipios continentales. El factor de
# escala k₀ se LEE del registro de cada CRS, no se escribe.
k0_de <- function(codigo) as.numeric(sub(".*\\+k=([0-9.]+) .*", "\\1", st_crs(codigo)$proj4string))
K0 <- c(e3116 = k0_de(3116), e9377 = k0_de(9377))
exige(K0[["e3116"]] == 1 && K0[["e9377"]] < 1,
      "el registro ya no da k₀ = 1 para 3116 y k₀ < 1 para 9377")
phi_tm <- LAT_ESCALA1 * pi / 180
w_tm <- sqrt(1 - e2 * sin(phi_tm)^2)
R_TM <- ea * sqrt(1 - e2) / w_tm^2                 # √(M N): el radio medio local
DLON_TM <- c(1, 2, 3)
theta_de <- function(dl) asin(cos(phi_tm) * sin(dl * pi / 180))
th_tm <- theta_de(DLON_TM)
s_proj_3116 <- geo_tissot(3116, LON_MC_3116 + DLON_TM, rep(LAT_ESCALA1, length(DLON_TM)))$s
s_aprox_3116 <- K0[["e3116"]]^2 * (1 + th_tm^2)
s_esfera_3116 <- K0[["e3116"]]^2 / cos(th_tm)^2
# La línea de escala 1 de 9377, despejada de la aproximación: k₀² (1 + θ²) = 1.
th_lin <- sqrt(1 / K0[["e9377"]]^2 - 1)
dl_lin <- asin(sin(th_lin) / cos(phi_tm)) * 180 / pi
d_medida <- abs(unname(lon_escala1) - LON_MC_9377)
s_mc_9377 <- geo_tissot(9377, LON_MC_9377, LAT_ESCALA1)$s
exige(all(diff(s_proj_3116) > 0) && all(abs(s_aprox_3116 / s_proj_3116 - 1) < 1e-3) &&
        abs(dl_lin - mean(d_medida)) < 0.1 && abs(s_mc_9377 - K0[["e9377"]]^2) < 1e-6,
      paste("el panel de la transversa de Mercator ya no cuadra: la serie k₀²(1 + θ²) se aleja más de",
            "una milésima de PROJ, la línea de escala 1 despejada de ella más de 0.1° de la medida, o la",
            "escala de área en el meridiano de 9377 ya no es k₀²"))
PANEL_TM <- list(
  lat = r10(LAT_ESCALA1), radio_km = r10(R_TM / 1000),
  k0 = list(e3116 = K0[["e3116"]], e9377 = K0[["e9377"]], e9377_al_cuadrado = r10(K0[["e9377"]]^2)),
  e3116 = list(dlon_grados = DLON_TM, theta_grados = r10(th_tm * 180 / pi),
               x_km = r10(R_TM * th_tm / 1000),
               err_aprox_pct = r10(100 * (s_aprox_3116 - 1)),
               err_esfera_pct = r10(100 * (s_esfera_3116 - 1)),
               err_proj_pct = r10(100 * (s_proj_3116 - 1)),
               dif_aprox_proj_pp = r10(100 * (s_aprox_3116 - s_proj_3116))),
  e9377 = list(err_meridiano_pct = r10(100 * (s_mc_9377 - 1)),
               linea_theta_grados = r10(th_lin * 180 / pi), linea_x_km = r10(R_TM * th_lin / 1000),
               linea_dlon_aprox_grados = r10(dl_lin), linea_dlon_medida_grados = r10(d_medida),
               dif_grados = r10(abs(dl_lin - d_medida))))

# LA NUBE QUE EL MÓDULO 4 PEDÍA Y NO TENÍA (C2-21): el error de área de cada
# municipio en 3116 y en 9377 frente a la longitud de su centroide, con los dos
# meridianos centrales. La tabla por bandas (distancia al meridiano de 3116)
# resume esto; la nube deja ver la V de 3116, centrada en su meridiano, la W
# poco profunda de 9377 —que baja de 1 en su meridiano (k = 0.9992)—, dónde se
# cruzan y que el archipiélago son dos puntos sueltos al occidente. Se dibuja
# en valor absoluto; la prosa cita las cuentas por lado (`D$epsg$lados`), y
# `encoge_9377` deja al auditor recontar los municipios cuya área 9377 encoge
# (V-10), que el valor absoluto ya no deja ver.
GRAF$error_municipios <- list(
  lon = round(cen[, 1], 3),
  err_3116_pct = round(err3116, 4), err_9377_pct = round(err9377, 4),
  insular = as.integer(which(insular) - 1L),       # índices desde 0, para el navegador
  encoge_9377 = as.integer(which(rz_9377 < 1) - 1L))

D$epsg <- list(
  n_municipios = nrow(mun),
  continente = tierra_firme,
  archipielago = c(archipielago, list(
    dist_continente_km = r10(dist_isla_km),
    dist_continente_min_km = r10(min(dist_isla_km)),
    # ¿basta UNO de los dos para que el peor caso nacional lo gane 3116?
    cada_uno_invierte = as.logical(all(
      pmax(tierra_firme$max_3116_pct, err3116[insular]) <
        pmax(tierra_firme$max_9377_pct, err9377[insular]))))),
  # Las dos lecturas, RECALCULADAS desde las cifras. Escribir «gana 9377»
  # a mano habría dejado en el capítulo una afirmación que su propia
  # tabla desmiente.
  gana_9377_peor_caso_continental =
    as.logical(tierra_firme$max_9377_pct < tierra_firme$max_3116_pct),
  gana_3116_mediana_continental =
    as.logical(tierra_firme$med_3116_pct < tierra_firme$med_9377_pct),
  gana_3116_pais_entero =
    as.logical(max(err3116) < max(err9377)),
  # La referencia se mide sobre `mun_ll`, que está en EPSG:4326: su elipsoide
  # es el WGS 84, no el GRS 1980 (decía «GRS80» hasta el 2026-12-03).
  referencia = paste0("área geodésica sobre el elipsoide ", REG$e4326$elipsoide,
                      " (lwgeom), no sobre la esfera de s2"),
  zona_3116 = list(
    nombre = z3116$nombre, area_uso = z3116$area_uso,
    franja = list(lon = c(z3116$lon_min, z3116$lon_max),
                  ancho_grados = r10(z3116$lon_max - z3116$lon_min)),
    municipios = list(n_dentro = sum(en_zona), n_fuera = sum(!en_zona),
                      n_fuera_continente = sum(!en_zona & !insular)),
    dentro = list(max_3116_pct = r10(max(err3116[en_zona])), med_3116_pct = r10(median(err3116[en_zona])),
                  max_9377_pct = r10(max(err9377[en_zona])), med_9377_pct = r10(median(err9377[en_zona]))),
    fuera_continente = list(
      max_3116_pct = r10(max(err3116[!en_zona & !insular])), med_3116_pct = r10(median(err3116[!en_zona & !insular])),
      max_9377_pct = r10(max(err9377[!en_zona & !insular])), med_9377_pct = r10(median(err9377[!en_zona & !insular]))),
    archipielago_dentro = as.logical(any(en_zona[insular]))),
  zonas_magna = list(codigo = vapply(ZONAS, function(z) as.integer(z$codigo), 1L),
                     nombre = vapply(ZONAS, function(z) z$nombre, ""),
                     lon_min = vapply(ZONAS, function(z) z$lon_min, 0),
                     lon_max = vapply(ZONAS, function(z) z$lon_max, 0)),
  nacional_9377 = list(nombre = REG$e9377$nombre, area_uso = REG$e9377$area_uso,
                       lon = c(REG$e9377$lon_min, REG$e9377$lon_max)),
  # R4, fase 3: la conversión de cada uno en el registro (la ficha de su meridiano y su k0),
  # como texto: son identificadores, y sueltos en el JSON ensancharían el punto ciego del índice
  conversion = list(e3116 = list(codigo = as.character(conv_db$conversion_code[1]), nombre = conv_db$name[1]),
                    e9377 = list(codigo = as.character(conv_db$conversion_code[2]), nombre = conv_db$name[2])),
  pais_total = list(err_3116_pct = r10(err_total(3116)), err_9377_pct = r10(err_total(9377)),
                    err_3857_pct = r10(err_total(3857))),
  max_3857_continente_pct = r10(max(err3857[!insular])),
  filas = unname(lapply(filas, identity)),
  # QUIÉN GANA, POR LADO Y POR BANDA (V-01). Sustituye a las medianas por banda
  # y a la «banda del cruce», que juntaban los dos lados del meridiano.
  lados = list(
    meridiano_3116 = LON_MC_3116,
    banda = levels(bandas),
    este = LADOS$este, oeste = LADOS$oeste,
    desde_grados = BANDA_LEJOS - 1L,
    franja_oeste = list(banda = levels(bandas)[i_franja],
                        n = LADOS$oeste$n[i_franja], gana_9377 = LADOS$oeste$gana_9377[i_franja]),
    lejos = list(este_n = sum(LADOS$este$n[lejos]), oeste_n = sum(LADOS$oeste$n[lejos])),
    cerca = list(este_n = sum(LADOS$este$n[seq_len(BANDA_LEJOS - 1L)]),
                 oeste_primera_n = LADOS$oeste$n[1], oeste_primera_gana_9377 = LADOS$oeste$gana_9377[1]),
    escala1_9377 = list(lat = r10(LAT_ESCALA1), lon = r10(unname(lon_escala1)),
                        dist_3116_oeste_grados = r10(d_esc1_oeste),
                        dist_9377_grados = r10(abs(unname(lon_escala1) - LON_MC_9377))),
    # La nube dibuja el error en VALOR ABSOLUTO (V-10): 9377 encoge el área de
    # estos municipios (razón < 1) y agranda la del resto.
    n_9377_encoge = sum(rz_9377 < 1)))
D$epsg$panel_tm <- PANEL_TM      # R3 · T3.2: el panel de la transversa de Mercator

# El mapa: los departamentos coloreados por el error de área de 3116.
dep <- st_read("datos/procesado/colombia_adm1.gpkg", quiet = TRUE)
ancla(nrow(dep), 33, "departamentos de la capa nacional", tol = 0)
dep_ll <- st_transform(dep, 4326)
dep_verdad <- area_elip(dep_ll)
dep_err <- 100 * (as.numeric(st_area(st_transform(dep_ll, 3116))) / dep_verdad - 1)
# `etiquetas`: sin ellas, la tabla de respaldo del mapa («Ver los datos en
# una tabla») numeraba los departamentos del 1 al 33.
MAPAS$error_3116 <- geo_poligonos(
  st_transform(dep_ll, 9377), valor = dep_err, n_clases = 5, estilo = "quantile",
  etiquetas = nombre_dep(dep$shapeName),
  titulo = "Error de área de EPSG:3116 por departamento",
  leyenda = "% de exceso sobre el área geodésica", presupuesto = 900L, verbose = FALSE)

# El CONTORNO del país, no los 33 departamentos: bajo tres proyecciones,
# los departamentos multiplican por tres una geometría cuyo detalle
# interno no aporta nada a la comparación. Lo que hay que ver es cómo
# cambia la SILUETA.
contorno_co <- st_sf(pais = "Colombia", geom = st_union(st_geometry(dep_ll)))
REJ_CO <- list(lon = rep(c(-77, -74, -71, -68), each = 4),
               lat = rep(c(-3, 2, 7, 11), times = 4))
MAPAS$proyecciones_colombia <- geo_proyeccion(
  contorno_co,
  list(list(nombre = "Web Mercator (3857)", crs = 3857,
            familia = "ni conforme ni equivalente (es conforme sobre la esfera, no sobre el elipsoide)"),
       list(nombre = "MAGNA-SIRGAS / Bogotá (3116)", crs = 3116, familia = "conforme"),
       list(nombre = "MAGNA-SIRGAS / Origen Nacional (9377)", crs = 9377, familia = "conforme")),
  titulo = "Colombia bajo tres sistemas", presupuesto = 500L, verbose = FALSE,
  tissot = REJ_CO, radio_km = 120)

# =====================================================================
# E. MÓDULO 5 — st_transform vs. st_set_crs
# =====================================================================
message("E · reproyectar no es reetiquetar")

loc <- st_read("datos/procesado/bogota_localidades.gpkg", quiet = TRUE)
ancla(nrow(loc), 20, "localidades de Bogotá", tol = 0)
loc_bien <- st_transform(loc, 4326)                       # BIEN
# MAL: reetiquetar. Y AVISA: hasta el 2026-12-03 esta línea iba envuelta en
# `suppressWarnings()` y el capítulo decía que reetiquetar «no da ningún
# aviso». El aviso se captura y se publica; lo que NO avisa es ponerle un
# CRS a un objeto que no tiene ninguno, que es el uso correcto.
c_set <- captura(st_set_crs(loc, 4326))
loc_mal <- c_set$valor
exige(length(c_set$avisos) >= 1 && any(grepl("does not reproject", c_set$avisos)),
      "st_set_crs() sobre una capa que ya tiene CRS ya no avisa de que no reproyecta")
c_sin <- captura(st_set_crs(st_set_crs(loc, NA), 9377))
exige(length(c_sin$avisos) == 0 && is.na(c_sin$error),
      "st_set_crs() sobre una capa SIN CRS ya avisa: era el uso correcto y silencioso")
# Qué pasa al medir lo reetiquetado, con el interruptor en sus dos posiciones.
c_area_s2 <- con_s2(TRUE, captura(st_area(loc_mal)))
c_area_geos <- con_s2(FALSE, captura(sum(as.numeric(st_area(loc_mal)))))
exige(!is.na(c_area_s2$error), "st_area() con s2 sobre la capa reetiquetada ya no se detiene con un error")
# Y EL AVISO QUE SÍ LO DELATA: en los dos caminos, antes del error o del NaN,
# sf avisa de que la caja no tiene valores de longitud y latitud. La primera
# versión de la ronda lo capturaba y la prosa decía que nada lo delataba.
aviso_caja <- "invalid value range for longlat"
exige(any(grepl(aviso_caja, c_area_s2$avisos)) && any(grepl(aviso_caja, c_area_geos$avisos)),
      "st_area() sobre la capa reetiquetada ya no avisa de que la caja no es de longitud y latitud (con s2 o sin él)")
exige(identical(en_ingles(captura(st_set_crs(loc, 4326))$avisos), c_set$avisos),
      "el aviso de st_set_crs() ya depende del idioma de R")
exige(is.na(c_area_geos$error) && is.nan(c_area_geos$valor),
      "st_area() sin s2 sobre la capa reetiquetada ya no devuelve NaN")

xy_bien <- st_coordinates(loc_bien)[, 1:2]
xy_mal  <- st_coordinates(loc_mal)[, 1:2]
xy_orig <- st_coordinates(loc)[, 1:2]

# EL SITIO, NO SOLO LAS CIFRAS (R2 del capítulo 2, 2026-12-07, C2-04). El
# gráfico del módulo ponía en un mismo eje un conteo y el logaritmo de una
# resta entre metros y grados, y decía que reproyectar «desplaza» millones y
# reetiquetar nada: lo contrario de la tesis. Lo que el módulo enseña son dos
# preguntas por vértice, y las dos se miden aquí. ¿Cambian sus cifras? ¿Sigue
# señalando su sitio del terreno? Para st_transform, deshaciéndola: cada
# vértice vuelve a su coordenada original a menos de un milímetro. Para
# st_set_crs, las cifras reetiquetadas no son una longitud ni una latitud
# posibles: no señalan ningún sitio de la Tierra.
xy_vuelta <- st_coordinates(st_transform(loc_bien, st_crs(loc)))[, 1:2]
ida_vuelta_m <- sqrt(rowSums((xy_vuelta - xy_orig)^2))
fuera_rango <- abs(xy_mal[, 1]) > 180 | abs(xy_mal[, 2]) > 90
UMBRAL_SITIO_M <- 0.001
exige(st_crs(loc)$IsGeographic == FALSE && max(ida_vuelta_m) < UMBRAL_SITIO_M && all(fuera_rango),
      "st_transform ida y vuelta ya no devuelve cada vértice a menos de 1 mm, o las cifras reetiquetadas ya caben en una longitud y una latitud")

D$etiquetar <- list(
  n_localidades = nrow(loc),
  crs_original = as.character(st_crs(loc)$input),
  # LO QUE DEFINE LA DIFERENCIA, medido: st_set_crs no mueve NI UNA
  # coordenada, y st_transform las mueve todas.
  set_crs_max_delta = r10(max(abs(xy_mal - xy_orig))),
  transform_max_delta = r10(max(abs(xy_bien - xy_orig))),
  transform_n_movidas = sum(rowSums(abs(xy_bien - xy_orig)) > 0),
  n_vertices = nrow(xy_orig),
  bbox_bien = r10(as.numeric(st_bbox(loc_bien))),
  bbox_mal = r10(as.numeric(st_bbox(loc_mal))),
  # el delator: una «longitud» de casi cinco millones de grados
  lon_absurda = r10(max(abs(as.numeric(st_bbox(loc_mal))[c(1, 3)]))),
  area_bien_km2 = r10(sum(area_elip(loc_bien)) / 1e6),
  area_original_km2 = r10(sum(as.numeric(st_area(loc))) / 1e6),
  # las dos preguntas del gráfico, vértice a vértice (C2-04)
  sitio = list(umbral_m = UMBRAL_SITIO_M,
               # ¿conservan sus cifras?, vértice a vértice
               set_crs_mismas_cifras = sum(rowSums(abs(xy_mal - xy_orig)) == 0),
               transform_mismas_cifras = sum(rowSums(abs(xy_bien - xy_orig)) == 0),
               transform_siguen = sum(ida_vuelta_m < UMBRAL_SITIO_M),
               set_crs_siguen = sum(!fuera_rango),
               set_crs_fuera_de_rango = sum(fuera_rango),
               ida_vuelta_max_m = signif(max(ida_vuelta_m), 3)),
  # LO QUE sf DICE, capturado: el aviso de reetiquetar, el error de medir lo
  # reetiquetado con s2 y el NaN de medirlo sin él.
  avisos = list(
    set_crs_avisa = length(c_set$avisos) >= 1,
    set_crs_aviso = c_set$avisos[grepl("does not reproject", c_set$avisos)][1],
    set_crs_sin_crs_avisa = length(c_sin$avisos) >= 1,
    area_s2_error = c_area_s2$error,
    area_sin_s2 = as.character(c_area_geos$valor),
    # el aviso que sale en los dos caminos al medir lo reetiquetado
    area_aviso_caja = c_area_geos$avisos[grepl(aviso_caja, c_area_geos$avisos)][1],
    area_avisa_con_s2 = any(grepl(aviso_caja, c_area_s2$avisos)),
    area_avisa_sin_s2 = any(grepl(aviso_caja, c_area_geos$avisos))))

# El caso que no mueve nada, y hay que decir por qué: reetiquetar 4686 como
# 4326 desplaza 0 m porque la transformación que PROJ tiene entre los dos
# es NULA («+proj=noop»): el registro los da por coincidentes. El
# registro le declara una exactitud de 1 m: «a nivel de centímetros», que es
# lo que el capítulo decía, no sale de ninguna parte. El que rompe es el
# datum viejo. Se lee la operación de PROJ y se publica.
p_4686 <- pto(BOG[1], BOG[2], 4686)
p_4686_como4326 <- suppressWarnings(st_set_crs(p_4686, 4326))
op_magna <- as.data.frame(sf_proj_pipelines("EPSG:4686", "EPSG:4326"))
op_magna <- op_magna[!is.na(op_magna$accuracy), ]
exige(nrow(op_magna) == 1 && grepl("proj=noop", op_magna$definition),
      "la transformación de MAGNA-SIRGAS (4686) a WGS 84 ya no es la operación nula de PROJ")
D$etiquetar$silencioso <- list(
  desde = 4686L, hasta = 4326L,
  operacion = nombre_op(op_magna$description),
  operacion_nula = grepl("proj=noop", op_magna$definition),
  exactitud_m = op_magna$accuracy,
  desplazamiento_m = r10(dist_elip(st_transform(p_4686, 4326), p_4686_como4326)),
  contraste_desde = 4218L,
  contraste_desplazamiento_m = r10(desp_datum[1]))

# =====================================================================
# F. MÓDULO 6 — Medir sobre la Tierra: s2 contra el elipsoide
# =====================================================================
message("F · medir: la esfera y el elipsoide no dan lo mismo")

col_union <- st_union(st_geometry(mun_ll))

# R3 · T3.3 (lec:C2-27): EL CAPÍTULO PIDE INSTALAR `lwgeom`, y lo dice porque sf
# lo necesita: con s2 apagado, `st_area` y `st_distance` sobre longitud y latitud
# miden con `lwgeom::st_geod_area` y `lwgeom::st_geod_distance`, y sin el paquete
# `st_area` se detiene pidiéndolo. Se lee en el código de sf, no se supone.
cuerpo_de <- function(f) paste(deparse(body(f)), collapse = " ")
exige(grepl("lwgeom::st_geod_area", cuerpo_de(sf:::st_area.sfc), fixed = TRUE) &&
        grepl("package lwgeom required", cuerpo_de(sf:::st_area.sfc), fixed = TRUE) &&
        grepl("lwgeom::st_geod_distance", cuerpo_de(sf::st_distance), fixed = TRUE) &&
        !"lwgeom" %in% c(tools::package_dependencies("sf", db = installed.packages(),
                                                    which = c("Depends", "Imports"))[[1]]),
      "sf ya no mide con lwgeom en lon/lat sin s2, o ya lo instala él solo (Depends/Imports)")
a_esf <- area_esf(col_union); a_eli <- area_elip(col_union)
a_9377 <- as.numeric(st_area(st_transform(col_union, 9377)))
# R3 · T3.3: «sobre coordenadas proyectadas no interviene ninguna de las dos»
# (módulo 6). Con el CRS proyectado, st_area da lo mismo con s2 encendido que
# apagado.
exige(identical(con_s2(TRUE, as.numeric(st_area(st_transform(col_union, 9377)))),
                con_s2(FALSE, as.numeric(st_area(st_transform(col_union, 9377))))),
      "st_area sobre EPSG:9377 ya no da lo mismo con s2 encendido y apagado")
rz_area <- area_esf(mun_ll) / area_elip(mun_ll)

# distancias: los mismos pares de estaciones del módulo 2, esfera contra elipsoide
d_e_esf <- dist_esf(st_geometry(est)[pares[, 1]], st_geometry(est)[pares[, 2]])
dif_d <- d_real - d_e_esf

# QUÉ LE HACE LA ESFERA A UNA DISTANCIA, SEGÚN EL RUMBO Y LA LATITUD.
# El capítulo decía que «una distancia larga promedia el achatamiento y un
# área lo acumula», y que por eso en las distancias «el efecto es mucho
# menor». El propio JSON lo desmentía: la mediana del error sobre los pares
# de estaciones es del mismo orden que el del área. Lo que pasa es otra
# cosa, y se mide: en cada punto la esfera de s2 se equivoca distinto de
# norte a sur que de este a oeste, y el error de un área pequeña es el
# producto de los dos. Cerca del ecuador alarga lo primero y acorta lo
# segundo; a latitudes altas acorta las dos. Bogotá–Oslo sale tan bien
# porque cruza de un régimen al otro, no porque sea larga.
tramo_ns <- function(la, f) f(pto(BOG[1], la - 0.5), pto(BOG[1], la + 0.5))
tramo_eo <- function(la, f) f(pto(BOG[1] - 0.5, la), pto(BOG[1] + 0.5, la))
LATS_ESF <- c(0, BOG[2], 20, 40, OSL[2])
esf_ns <- vapply(LATS_ESF, function(la) tramo_ns(la, dist_esf) / tramo_ns(la, dist_elip), numeric(1))
esf_eo <- vapply(LATS_ESF, function(la) tramo_eo(la, dist_esf) / tramo_eo(la, dist_elip), numeric(1))
i_bog <- which(LATS_ESF == BOG[2]); i_osl <- which(LATS_ESF == OSL[2])
# El radio de la esfera de s2, despejado de lo que mide un grado sobre ella.
radio_s2_m <- G$lat_esf[1] * 180 / pi
# R4, fase 3: el radio despejado del grado medido es el que s2 trae de fábrica (el que publica el
# módulo 1). Si un día divergen, el módulo 1 y el módulo 6 hablarían de dos esferas distintas.
exige(abs(radio_s2_m - radio_s2_fabrica_m) < 1e-3,
      "el radio de la esfera despejado del grado medido ya no es el de s2_earth_radius_meters()")
exige(esf_ns[i_bog] > 1 && esf_eo[i_bog] < 1 && esf_ns[i_osl] < 1 && esf_eo[i_osl] < 1,
      "la esfera de s2 ya no alarga norte-sur y acorta este-oeste en Bogotá, o ya no acorta las dos en Oslo")
exige(abs(esf_ns[i_bog] * esf_eo[i_bog] - median(rz_area)) < 5e-4,
      "el error de área de la esfera sobre los municipios ya no es el producto de sus dos errores lineales en Bogotá")
exige(abs(median(100 * dif_d / d_real)) > 0.5 * abs(100 * (a_esf - a_eli) / a_eli),
      "el error de la esfera en las distancias dentro del país ya no es del orden del de las áreas")
# Los dos extremos del error sobre los pares, y hacia dónde apunta cada par: la
# prosa dice que el mínimo es de un par casi este-oeste y el máximo de uno casi
# norte-sur. Se comprueba con el rumbo aproximado de cada par.
exceso_par <- 100 * (d_e_esf / d_real - 1)
d_lat_par <- abs(xy_est[pares[, 1], 2] - xy_est[pares[, 2], 2])
d_lon_par <- abs(xy_est[pares[, 1], 1] - xy_est[pares[, 2], 1]) *
  cos((xy_est[pares[, 1], 2] + xy_est[pares[, 2], 2]) / 2 * pi / 180)
i_min_par <- which.min(exceso_par); i_max_par <- which.max(exceso_par)
exige(d_lon_par[i_min_par] > 3 * d_lat_par[i_min_par] && d_lat_par[i_max_par] > 3 * d_lon_par[i_max_par],
      "el par con menos exceso de la esfera ya no va casi de este a oeste, o el de más ya no va casi de norte a sur")

# Cuántos municipios CABEN en la diferencia: los más pequeños, sumados, hasta
# que la suma la alcanza. `sum(area <= dif)` contaba otra cosa —cuántos son,
# cada uno por separado, menores que ella—, y la prosa decía «la suma de los
# 1 078 más pequeños», que es medio país. Se publican las dos cuentas, cada
# una con su nombre.
a_mun_orden <- sort(area_elip(mun_ll))
n_caben <- sum(cumsum(a_mun_orden) <= (a_esf - a_eli))
n_menores <- sum(a_mun_orden <= (a_esf - a_eli))
exige(n_caben < n_menores && sum(a_mun_orden[seq_len(n_caben)]) <= (a_esf - a_eli) &&
        sum(a_mun_orden[seq_len(n_caben + 1L)]) > (a_esf - a_eli),
      "la cuenta de los municipios que caben en la diferencia esfera–elipsoide")

# LOS MUNICIPIOS UNO A UNO (C2-05): el módulo decía que el simulador recorría
# las medidas «sobre el país y sobre los municipios», y solo traía el país. La
# razón esfera/elipsoide de cada municipio frente a la latitud de su centroide
# enseña lo que la prosa afirma —un sesgo con dirección, no un ruido—.
GRAF$medir_municipios <- list(lat = round(cen[, 2], 3), exceso_pct = round(100 * (rz_area - 1), 4))
exige(all(rz_area > 1), "la esfera de s2 ya no infla el área de todos los municipios")

D$medir <- list(
  colombia = list(
    area_esfera_km2 = r10(a_esf / 1e6),
    area_elipsoide_km2 = r10(a_eli / 1e6),
    area_9377_km2 = r10(a_9377 / 1e6),
    dif_esfera_km2 = r10((a_esf - a_eli) / 1e6),
    dif_esfera_pct = r10(100 * (a_esf - a_eli) / a_eli),
    dif_9377_pct = r10(100 * (a_9377 - a_eli) / a_eli),
    # en km², para el gráfico que dibuja las DIFERENCIAS desde cero (C2-05)
    dif_9377_km2 = r10((a_9377 - a_eli) / 1e6)),
  municipios = list(
    n = nrow(mun),
    razon_med = r10(median(rz_area)), razon_min = r10(min(rz_area)),
    razon_max = r10(max(rz_area)),
    # cuántos de los municipios más pequeños CABEN, sumados, en el error de la esfera
    equivalente_a_municipios = n_caben,
    suma_de_esos_km2 = r10(sum(a_mun_orden[seq_len(n_caben)]) / 1e6),
    # y cuántos son, cada uno por separado, más pequeños que ese error
    n_menores_que_la_diferencia = n_menores),
  distancias = list(
    n_pares = nrow(pares),
    dif_med_m = r10(median(dif_d)), dif_max_m = r10(max(abs(dif_d))),
    dif_pct_med = r10(median(100 * dif_d / d_real)),
    bogota_oslo_dif_m = r10(d_eli - d_esf),
    # cuánto se pasa la esfera, en % de la distancia: en qué fracción de los
    # pares sale más larga que el elipsoide, la mediana y los dos extremos
    esfera_exceso = list(pct_pares_mas_larga = r10(100 * mean(dif_d < 0)),
                         pct_med = r10(median(exceso_par)),
                         pct_rango = r10(range(exceso_par)))),
  # el error LOCAL de la esfera, por rumbo: tramos de un grado centrados en cada latitud
  esfera_local = list(
    radio_s2_m = r10(radio_s2_m),
    lat = LATS_ESF,
    ns_pct = r10(100 * (esf_ns - 1)), eo_pct = r10(100 * (esf_eo - 1)),
    area_pct = r10(100 * (esf_ns * esf_eo - 1)),
    bogota = list(ns_pct = r10(100 * (esf_ns[i_bog] - 1)), eo_pct = r10(100 * (esf_eo[i_bog] - 1)),
                  area_pct = r10(100 * (esf_ns[i_bog] * esf_eo[i_bog] - 1))),
    oslo = list(ns_pct = r10(100 * (esf_ns[i_osl] - 1)), eo_pct = r10(100 * (esf_eo[i_osl] - 1)),
                area_pct = r10(100 * (esf_ns[i_osl] * esf_eo[i_osl] - 1)))))

# LA DISCREPANCIA DECLARADA. El auditor lee esta lista: una discrepancia
# declarada es material didáctico, una sin declarar es un fallo.
D$discrepancias <- list(
  list(que = "st_area con s2 y sin s2 no dan el mismo número",
       motivo = paste("s2 integra sobre una ESFERA y lwgeom sobre el ELIPSOIDE.",
                      "Sobre Colombia la esfera infla el área un",
                      sprintf("%.5f %%", 100 * (a_esf - a_eli) / a_eli),
                      "—", sprintf("%.0f km2", (a_esf - a_eli) / 1e6),
                      sprintf("—, más que la suma de los %d municipios más pequeños.", n_caben)),
       r = r10(a_eli / 1e6), python = r10(a_esf / 1e6),
       donde = "capítulo 2, módulo 6",
       como_recuperar = "sf_use_s2(FALSE) mide sobre el elipsoide; GeoPandas .to_crs(9377).area proyecta"),
  list(que = "Mollweide sale con s distinto de 1 aunque es equivalente",
       motivo = paste("PROJ implementa Mollweide sobre la ESFERA. Medida contra el",
                      "elipsoide, su escala de área se desvía hasta",
                      sprintf("%.5f", max(abs(tab$s_max[3] - 1), abs(tab$s_min[3] - 1))),
                      "· es la brecha entre una esfera de radio a (el semieje mayor) y el",
                      "elipsoide, a²/(MN), no un defecto de la proyección. Equal Earth,",
                      "que PROJ sí resuelve sobre el elipsoide, da s = 1 exacto."),
       r = r10(tab$s_med[3]), python = r10(tab$s_med[4]),
       donde = "capítulo 2, módulo 3",
       como_recuperar = "comparar contra la esfera de radio a en vez de contra el elipsoide"))

# =====================================================================
# G. MÓDULO 7 — Formatos vectoriales, medidos y no citados
# =====================================================================
message("G · el shapefile y sus limitaciones, medidas de verdad")

tmp <- file.path(tempdir(), "fmt"); dir.create(tmp, showWarnings = FALSE)
unlink(list.files(tmp, full.names = TRUE))
# Una muestra con acentos DE VERDAD: los acentos son el canario de la
# codificación. (Lo que no hay es .cpg; el byte 29 del .dbf se publica en `ldid`.)
con_tilde <- grep("[áéíóúñ]", mun$municipio)
sel <- sort(unique(c(head(con_tilde, 40), setdiff(seq_len(nrow(mun)), con_tilde)[1:20])))
mu_s <- mun[sel, c("divipola", "municipio", "departamento", "tipo", "desercion")]
mu_s$desercion_escolar_2024 <- r10(mu_s$desercion)
mu_s$nombre_del_municipio_largo <- mu_s$municipio
mu_s$es_area_no_municipalizada <- mu_s$tipo != "Municipio"
mu_s$fecha_de_corte <- as.Date("2024-06-30")
nombres_antes <- setdiff(names(mu_s), attr(mu_s, "sf_column"))

# QUIÉN LES CAMBIA EL NOMBRE A LOS CAMPOS, MEDIDO (2026-12-03). El capítulo
# decía que «GDAL les quita las vocales», y esta línea iba envuelta en
# `suppressWarnings()`. Las dos cosas escondían lo que pasa:
#   · quien abrevia es `sf::st_write`, antes de llamar a GDAL, con
#     `abbreviate(nombres, minlength = 7)`, y AVISA. Abrevia TODOS los
#     campos en cuanto uno pasa de 10 caracteres, también los cortos;
#   · GDAL, cuando escribe él (`ogr2ogr`, o GeoPandas desde Python), no
#     quita vocales: TRUNCA a diez, y también lo dice.
# Se escriben los dos shapefiles y se capturan los avisos de los dos. El
# `delete_dsn` sobre un archivo que aún no existe añade un aviso de GDAL
# que no es del formato: por eso aquí se borra a mano y no se pide.
unlink(list.files(tmp, pattern = "^prueba\\.", full.names = TRUE))
c_shp <- captura(st_write(mu_s, file.path(tmp, "prueba.shp"), quiet = TRUE))
exige(is.na(c_shp$error) && any(grepl("abbreviated", c_shp$avisos)),
      "sf::st_write() ya no avisa de que abrevia los nombres de campo del shapefile")
st_write(mu_s, file.path(tmp, "prueba.gpkg"), quiet = TRUE, delete_dsn = TRUE)
# El camino de GDAL sin sf por medio: del GeoPackage al shapefile con ogr2ogr.
dir.create(file.path(tmp, "gdal"), showWarnings = FALSE)
unlink(list.files(file.path(tmp, "gdal"), full.names = TRUE))
c_gdal <- captura(gdal_utils("vectortranslate", file.path(tmp, "prueba.gpkg"),
                             file.path(tmp, "gdal", "prueba.shp"),
                             options = c("-f", "ESRI Shapefile"), quiet = TRUE))
re_gdal <- st_read(file.path(tmp, "gdal", "prueba.shp"), quiet = TRUE)
arch_gdal <- list.files(file.path(tmp, "gdal"), pattern = "^prueba\\.")
# Y el .cpg: ninguno de los dos caminos lo escribe solo. Aparece si se pide
# la codificación, que es lo que GeoPandas hace por su cuenta.
dir.create(file.path(tmp, "cpg"), showWarnings = FALSE)
unlink(list.files(file.path(tmp, "cpg"), full.names = TRUE))
suppressWarnings(st_write(mu_s, file.path(tmp, "cpg", "prueba.shp"), quiet = TRUE,
                          layer_options = "ENCODING=UTF-8"))
arch_cpg <- list.files(file.path(tmp, "cpg"), pattern = "^prueba\\.")
st_write(mu_s, file.path(tmp, "prueba.geojson"), quiet = TRUE, delete_dsn = TRUE)
re_shp <- st_read(file.path(tmp, "prueba.shp"), quiet = TRUE)
re_gpkg <- st_read(file.path(tmp, "prueba.gpkg"), quiet = TRUE)
# LA GEOMETRÍA VUELVE ENTERA (R4 del capítulo 2, A-056). La autoevaluación dice que el
# shapefile no simplifica la geometría —lo que pierde son metadatos y tipos—, y hasta
# esta ronda nadie lo comprobaba. Se mide rasgo a rasgo: el mismo número de vértices, y la
# misma figura según GEOS (st_equals, sin CRS para que mande el plano). Se compara la
# figura y no la lista de vértices, porque GDAL puede reorientar los anillos al escribir.
n_vert <- function(g) vapply(st_geometry(g), function(x) nrow(st_coordinates(x)), integer(1))
g_ida <- st_set_crs(st_geometry(mu_s), NA); g_vuelta <- st_set_crs(st_geometry(re_shp), NA)
exige(nrow(re_shp) == nrow(mu_s) && identical(n_vert(re_shp), n_vert(mu_s)) &&
        all(vapply(seq_along(g_ida), function(i) isTRUE(st_equals(g_ida[i], g_vuelta[i], sparse = FALSE)[1, 1]),
                   logical(1))),
      "el shapefile ya no devuelve la misma geometría, con los mismos vértices, que se escribió")

nombres_despues <- setdiff(names(re_shp), attr(re_shp, "sf_column"))
nombres_gdal <- setdiff(names(re_gdal), attr(re_gdal, "sf_column"))
largos <- nombres_antes[nchar(nombres_antes) > 10]
if (length(nombres_despues) != length(nombres_antes) || length(nombres_gdal) != length(nombres_antes))
  stop("el shapefile ya no devuelve los mismos campos, en número, que se escribieron")
exige(identical(nombres_despues, unname(abbreviate(nombres_antes, minlength = 7))),
      "los nombres que escribe sf ya no son abbreviate(nombres, minlength = 7)")
exige(identical(nombres_gdal, substr(nombres_antes, 1, 10)) &&
        any(grepl("laundered", c_gdal$avisos)),
      "GDAL (ogr2ogr) ya no trunca los nombres a 10 caracteres avisando")
exige(!"prueba.cpg" %in% list.files(tmp, pattern = "^prueba\\.") && !"prueba.cpg" %in% arch_gdal &&
        "prueba.cpg" %in% arch_cpg,
      "el .cpg: ya no falta en los dos caminos por defecto, o ya no aparece al pedir ENCODING")
# El byte 29 del .dbf (el «LDID»): la página de códigos que el archivo declara.
ldid <- function(ruta) as.integer(readBin(ruta, "raw", 32)[30])
# POR QUÉ LLEGAN LAS TILDES (verificador de la ronda 1). El .dbf lleva en su
# cabecera un byte de página de códigos y sf escribe el texto en Latin-1, un
# byte por letra acentuada; al releer, GDAL usa ese byte. Se mide: los bytes
# del archivo, y lo que se lee si se le dice a GDAL que no lo use.
bytes_dbf <- readBin(file.path(tmp, "prueba.dbf"), "raw", file.size(file.path(tmp, "prueba.dbf")))
nom_tilde <- mu_s$municipio[grepl("[áéíóúñ]", mu_s$municipio)][1]
esta_en_dbf <- function(txt) length(grepRaw(charToRaw(txt), bytes_dbf, fixed = TRUE)) > 0
re_sin_ldid <- st_read(file.path(tmp, "prueba.shp"), quiet = TRUE, options = "ENCODING=")
col_mun <- nombres_despues[match("municipio", nombres_antes)]
ok_sin_ldid <- validUTF8(re_sin_ldid[[col_mun]]) & re_sin_ldid[[col_mun]] == mu_s$municipio
ok_sin_ldid[is.na(ok_sin_ldid)] <- FALSE
exige(esta_en_dbf(iconv(nom_tilde, "UTF-8", "latin1")) && !esta_en_dbf(enc2utf8(nom_tilde)),
      "sf ya no escribe los textos del .dbf en Latin-1")
exige(sum(!ok_sin_ldid) == length(intersect(sel, con_tilde)) && sum(ok_sin_ldid) + sum(!ok_sin_ldid) == nrow(mu_s),
      "al leer el shapefile sin usar su página de códigos ya no se rompen justo los nombres con tilde")
# EL BLOQUE DE CÓDIGO DEL MÓDULO, EJECUTADO AQUÍ con sus mismas columnas. Su
# salida anunciada reciclaba el primer ejemplo de la tabla de arriba
# («dprtmnt», de un campo que el bloque no crea) y el bloque imprime
# «d__2024»: era el único rojo de `verifica_bloques`.
blq <- mun[1:60, c("divipola", "municipio")]
blq$desercion_escolar_2024 <- 0
ruta_blq <- file.path(tmp, "bloque", "prueba.shp")
dir.create(dirname(ruta_blq), showWarnings = FALSE)
unlink(list.files(dirname(ruta_blq), full.names = TRUE))
c_blq <- captura(st_write(blq, ruta_blq, quiet = TRUE))
nombres_blq <- names(st_read(ruta_blq, quiet = TRUE))
arch_shp <- list.files(tmp, pattern = "^prueba\\.(shp|shx|dbf|prj|cpg)$")
tam_shp <- sum(file.size(file.path(tmp, arch_shp)))

# Los tipos: qué sobrevive al viaje y qué no.
tipo_de <- function(x, nm) if (nm %in% names(x)) class(x[[nm]])[1] else NA_character_
nm_fecha_shp <- nombres_despues[grepl("^f", nombres_despues)][1]
nm_logi_shp <- nombres_despues[grepl("^es_", nombres_despues)][1]
# R5 · T5.1 (D6): la autoevaluación del módulo 12 pregunta qué pierde el shapefile escrito con
# sf, y dos de sus claves son estas: el lógico vuelve como entero y la fecha sobrevive. Hasta
# aquí se medían, pero ningún control paraba el guion si una versión de sf o de GDAL las cambiaba.
exige(identical(tipo_de(mu_s, "es_area_no_municipalizada"), "logical") &&
        identical(tipo_de(re_shp, nm_logi_shp), "integer") &&
        identical(tipo_de(mu_s, "fecha_de_corte"), "Date") &&
        identical(tipo_de(re_shp, nm_fecha_shp), "Date"),
      "el shapefile escrito con sf ya no devuelve el lógico como entero, o ya no conserva la fecha")

D$formatos <- list(
  n_rasgos = nrow(mu_s),
  shapefile = list(
    n_archivos = length(arch_shp), archivos = arch_shp,
    tiene_cpg = "prueba.cpg" %in% arch_shp,
    bytes = as.numeric(tam_shp),
    n_campos = length(nombres_antes),
    n_campos_largos = length(largos),
    ejemplos_antes = head(largos, 5),
    ejemplos_despues = head(nombres_despues[match(head(largos, 5), nombres_antes)], 5),
    # TODOS los campos, con lo que hace cada escritor: sf abrevia (también
    # los cortos), GDAL trunca a diez
    nombres_antes = nombres_antes,
    nombres_sf = nombres_despues,
    nombres_gdal = nombres_gdal,
    n_cambiados_sf = sum(nombres_despues != nombres_antes),
    n_cortos_cambiados_sf = sum(nombres_despues != nombres_antes & nchar(nombres_antes) <= 10),
    n_cambiados_gdal = sum(nombres_gdal != nombres_antes),
    aviso_sf = c_shp$avisos[grepl("abbreviated", c_shp$avisos)][1],
    avisos_gdal = sub("^GDAL Message [0-9]+: ", "", c_gdal$avisos[grepl("laundered", c_gdal$avisos)]),
    gdal_trunca = as.logical(identical(nombres_gdal, substr(nombres_antes, 1, 10))),
    archivos_gdal = arch_gdal, tiene_cpg_gdal = "prueba.cpg" %in% arch_gdal,
    archivos_con_encoding = arch_cpg, tiene_cpg_con_encoding = "prueba.cpg" %in% arch_cpg,
    cpg_dice = readLines(file.path(tmp, "cpg", "prueba.cpg"), warn = FALSE)[1],
    # la codificación: el byte de la cabecera del .dbf en los dos caminos, en qué
    # codificación van los bytes del texto, y cuántos nombres llegan rotos si
    # al leer se ignora ese byte
    codificacion = list(ldid = c(ldid(file.path(tmp, "prueba.dbf")), ldid(file.path(tmp, "gdal", "prueba.dbf"))),
                        texto_en = "Latin-1", ejemplo = nom_tilde,
                        n_rotos_sin_ldid = sum(!ok_sin_ldid)),
    # lo que imprime el bloque de código del módulo, con sus propias columnas
    bloque = list(nombres = setdiff(nombres_blq, "geometry"), tercero = nombres_blq[3],
                  aviso = c_blq$avisos[grepl("abbreviated", c_blq$avisos)][1],
                  n_archivos = length(list.files(dirname(ruta_blq), pattern = "^prueba[.]")),
                  tercero_gdal = nombres_gdal[match("desercion_escolar_2024", nombres_antes)]),
    # el nombre que escribe sf no es el TRUNCADO a diez
    truncado_simple = as.logical(all(head(nombres_despues[match(head(largos, 5), nombres_antes)], 5) ==
                                     substr(head(largos, 5), 1, 10))),
    tipo_fecha_antes = "Date",
    tipo_fecha_despues = tipo_de(re_shp, nm_fecha_shp),
    tipo_logico_antes = "logical",
    tipo_logico_despues = tipo_de(re_shp, nm_logi_shp),
    n_con_tilde = length(intersect(sel, con_tilde)),
    tildes_sobreviven = sum(mu_s$municipio == re_shp[[nombres_despues[match("municipio", nombres_antes)]]])),
  gpkg = list(
    bytes = as.numeric(file.size(file.path(tmp, "prueba.gpkg"))),
    n_campos = length(setdiff(names(re_gpkg), attr(re_gpkg, "sf_column"))),
    nombres_intactos = as.logical(all(nombres_antes %in% names(re_gpkg))),
    tipo_fecha_despues = tipo_de(re_gpkg, "fecha_de_corte"),
    tipo_logico_despues = tipo_de(re_gpkg, "es_area_no_municipalizada")),
  geojson = list(
    bytes = as.numeric(file.size(file.path(tmp, "prueba.geojson")))),
  # el país entero, para que la comparación no dependa de una muestra
  pais = list(
    # El país no está en Shapefile entre los datos del curso: por eso esa
    # barra no existe, y la figura lo dice en vez de dejar el hueco mudo.
    shapefile_en_datos = length(list.files("datos", pattern = "adm2.*[.]shp$", recursive = TRUE, ignore.case = TRUE)) > 0,
    # R3, segunda pasada (V-08): MB decimales (10⁶ bytes), la unidad de todo el
    # capítulo y del extracto (`tam_archivo()`); antes eran MiB (2²⁰) y el mismo
    # archivo salía con dos pesos distintos en los módulos 4 y 7.
    gpkg_mb = r10(file.size("datos/procesado/colombia_adm2.gpkg") / 1e6),
    geojson_mb = r10(file.size("datos/crudo/COL_ADM2.geojson") / 1e6),
    razon = r10(file.size("datos/crudo/COL_ADM2.geojson") /
                file.size("datos/procesado/colombia_adm2.gpkg")),
    # R3 · T3.2 (par:C2-42): la razón no compara solo el formato. El GeoPackage
    # del país guarda las coordenadas en un CRS proyectado (metros) y el GeoJSON
    # crudo en longitud y latitud (grados): se lee de cada archivo, no se supone.
    crs_gpkg_epsg = st_crs(st_layers("datos/procesado/colombia_adm2.gpkg")$crs[[1]])$epsg,
    geojson_lonlat = isTRUE(st_is_longlat(st_layers("datos/crudo/COL_ADM2.geojson")$crs[[1]]))))
exige(D$formatos$pais$crs_gpkg_epsg == 9377 && D$formatos$pais$geojson_lonlat,
      "el GeoPackage del país ya no está en EPSG:9377, o el GeoJSON crudo ya no está en longitud y latitud")
D$formatos$geojson$razon_sobre_shp <-
  r10(D$formatos$geojson$bytes / D$formatos$shapefile$bytes)
# La del GeoPackage faltaba, y el ensamblador la dividía a mano en la prosa
# —la única cifra del capítulo que no salía de aquí—. Encontrada en T2.2,
# al triar las cifras de pocos decimales de los tres capítulos.
D$formatos$gpkg$razon_sobre_shp <-
  r10(D$formatos$gpkg$bytes / D$formatos$shapefile$bytes)

# El shapefile TIENE que perder algo, o la comprobación no comprueba nada.
if (D$formatos$shapefile$n_campos_largos == 0)
  stop("el caso de prueba del shapefile no tiene ningún campo de más de 10 caracteres")

# =====================================================================
# H. MÓDULO 8 — De un CSV a un objeto sf, y la trampa del orden
# =====================================================================
message("H · lon/lat invertidos: dónde aterrizan las 361 estaciones")

ancla(n_est, 361, "estaciones del IDEAM", tol = 0)
# El aviso se MIDE: `hubo_aviso` era un FALSE escrito a mano.
c_inv <- captura(st_as_sf(data.frame(lon = xy_est[, 2], lat = xy_est[, 1]),
                          coords = c("lon", "lat"), crs = 4326))
inv <- c_inv$valor
exige(is.na(c_inv$error) && length(c_inv$avisos) == 0,
      "st_as_sf() con las columnas invertidas ya da un aviso o un error")
d_inv <- dist_elip(st_geometry(est), st_geometry(inv))

s2_antes <- suppressMessages(sf_use_s2(FALSE))
donde <- suppressWarnings(suppressMessages(
  st_join(inv, world[, c("name_long", "continent")], join = st_within)))
suppressMessages(sf_use_s2(s2_antes))
tb_donde <- table(con_tildes(ifelse(is.na(donde$name_long), "(mar abierto)", donde$name_long),
                             NOMBRE_DESTINO, "un destino de las estaciones invertidas"))

D$csv_sf <- list(
  n = n_est,
  centroide_bien = r10(colMeans(xy_est)),
  centroide_mal = r10(rev(colMeans(xy_est))),
  desplazamiento_km_med = r10(mean(d_inv) / 1000),
  desplazamiento_km_min = r10(min(d_inv) / 1000),
  desplazamiento_km_max = r10(max(d_inv) / 1000),
  caja_bien = r10(as.numeric(st_bbox(est))),
  caja_mal = r10(as.numeric(st_bbox(inv))),
  destino = list(nombre = names(tb_donde), n = as.integer(tb_donde)),
  n_en_tierra = sum(!is.na(donde$name_long)),
  n_en_mar = sum(is.na(donde$name_long)),
  # La cifra que hace el argumento: NINGUNA cae en Colombia, y aun así
  # `st_as_sf` no dio ni un aviso.
  n_en_colombia = sum(donde$name_long == "Colombia", na.rm = TRUE),
  hubo_aviso = length(c_inv$avisos) > 0 || !is.na(c_inv$error))

# EL ORDEN DE LOS EJES, QUE EL MÓDULO NO CONTABA. No son dos costumbres: el
# registro EPSG define 4326 con la LATITUD primero. `sf` no le hace caso
# —de fábrica trata toda coordenada geográfica como (longitud, latitud),
# `st_axis_order()` es FALSE— y por eso `coords = c("lon", "lat")` funciona.
# PROJ y pyproj sí obedecen al registro salvo que se les pida lo contrario
# (`always_xy = True`), y «OGC:CRS84» es el mismo sistema con la longitud
# primero. Los ejes se leen del WKT; lo de pyproj lo comprueba el auditor.
exige(identical(REG$e4326$ejes, c("north", "east")) && identical(REG$crs84$ejes, c("east", "north")),
      "los ejes de EPSG:4326 ya no son (latitud, longitud), o los de OGC:CRS84 ya no son (longitud, latitud)")
exige(isTRUE(st_crs(4326)$yx) && !isTRUE(st_crs("OGC:CRS84")$yx) && !isTRUE(st_axis_order()),
      "st_crs(4326)$yx, st_crs('OGC:CRS84')$yx o st_axis_order() ya no valen TRUE, FALSE y FALSE")
geojson_crs <- sub('.*"name": *"([^"]+)".*', "\\1",
                   paste(readLines("datos/crudo/COL_ADM2.geojson", n = 4, warn = FALSE), collapse = " "))
exige(grepl("CRS84$", geojson_crs), "el GeoJSON crudo de límites municipales ya no declara OGC:CRS84")
D$csv_sf$ejes <- list(
  e4326 = REG$e4326$ejes, e4326_nombre = REG$e4326$ejes_nombre,
  crs84 = REG$crs84$ejes, e9377 = REG$e9377$ejes,
  yx_4326 = isTRUE(st_crs(4326)$yx), yx_crs84 = isTRUE(st_crs("OGC:CRS84")$yx),
  sf_obedece_al_registro = isTRUE(st_axis_order()),
  # el CRS que declara el GeoJSON crudo de límites municipales, leído de su cabecera
  geojson_declara = geojson_crs,
  # Bogotá en 9377, para el bloque de Python: (este, norte)
  bogota_9377 = r10(as.numeric(st_coordinates(st_transform(pto(BOG[1], BOG[2]), 9377)))))

# La otra trampa del CSV, y esta es de aquí: el separador decimal. Un
# CSV exportado en configuración regional española trae la coma, y
# `read.csv` lo lee como TEXTO sin quejarse.
csv_coma <- data.frame(estacion = seq_len(5),
                       lon = sub("\\.", ",", sprintf("%.5f", xy_est[1:5, 1])),
                       lat = sub("\\.", ",", sprintf("%.5f", xy_est[1:5, 2])))
# LA COMA DECIMAL NO PASA «SIN RUIDO» (2026-12-03): `as.numeric()` avisa y
# `st_as_sf()` se detiene ante un NA. El peligro es lo que se hace DESPUÉS
# del aviso: quitar las filas con NA «para que funcione». Se ejecuta la
# cadena entera, escribiendo y leyendo un CSV de verdad, y se publica lo
# que dice cada paso, además de la lectura correcta (`dec = ","`).
ruta_coma <- file.path(tempdir(), "coma.csv")
write.table(csv_coma, ruta_coma, sep = ";", row.names = FALSE, quote = FALSE)
leido <- read.csv(ruta_coma, sep = ";")
c_num <- captura(as.numeric(leido$lon))
malo <- data.frame(lon = suppressWarnings(as.numeric(leido$lon)),
                   lat = suppressWarnings(as.numeric(leido$lat)))
c_sf_na <- captura(st_as_sf(malo, coords = c("lon", "lat"), crs = 4326))
bien_leido <- read.csv(ruta_coma, sep = ";", dec = ",")
c_num_en <- en_ingles(captura(as.numeric(leido$lon)))
exige(identical(en_ingles(captura(st_as_sf(malo, coords = c("lon", "lat"), crs = 4326))$error), c_sf_na$error),
      "el error de st_as_sf() ante un NA ya depende del idioma de R")
# LO QUE PASA DESPUÉS DE QUITAR LAS FILAS CON NA, MEDIDO (verificador de la
# ronda 1). La prosa decía «aquí quedan 0 de 5, y el mapa sale, con menos
# puntos y sin ningún mensaje»: con cero filas st_as_sf AVISA (dos veces, y
# de algo que no nombra la coma) y dibujarlo da un error. El silencio es del
# otro caso, el del archivo donde solo una parte de las filas trae coma —dos
# exportaciones pegadas—: ahí sobreviven las demás y nadie dice nada. Se
# ejecutan los dos.
c_vacio <- captura(st_as_sf(na.omit(malo), coords = c("lon", "lat"), crs = 4326))
c_vacio_en <- en_ingles(captura(st_as_sf(na.omit(malo), coords = c("lon", "lat"), crs = 4326)))
pdf(NULL)
c_plot <- captura(plot(st_geometry(c_vacio$valor)))
c_plot_en <- en_ingles(captura(plot(st_geometry(c_vacio$valor))))
invisible(dev.off())
con_coma <- c(1L, 3L, 5L)                          # estas filas traen coma; las otras, punto
csv_mezcla <- data.frame(estacion = seq_len(5),
                         lon = sprintf("%.5f", xy_est[1:5, 1]), lat = sprintf("%.5f", xy_est[1:5, 2]))
csv_mezcla$lon[con_coma] <- csv_coma$lon[con_coma]; csv_mezcla$lat[con_coma] <- csv_coma$lat[con_coma]
ruta_mezcla <- file.path(tempdir(), "mezcla.csv")
write.table(csv_mezcla, ruta_mezcla, sep = ";", row.names = FALSE, quote = FALSE)
leido_m <- read.csv(ruta_mezcla, sep = ";")
malo_m <- data.frame(lon = suppressWarnings(as.numeric(leido_m$lon)),
                     lat = suppressWarnings(as.numeric(leido_m$lat)))
c_mezcla <- captura(st_as_sf(na.omit(malo_m), coords = c("lon", "lat"), crs = 4326))
exige(nrow(na.omit(malo)) == 0 && is.na(c_vacio$error) && length(c_vacio$avisos) >= 1 && !is.na(c_plot$error),
      "con cero filas tras na.omit, st_as_sf() ya no avisa o plot() ya no se detiene")
exige(is.character(leido_m$lon) && sum(is.na(malo_m$lon)) == length(con_coma) &&
        is.na(c_mezcla$error) && length(c_mezcla$avisos) == 0 &&
        nrow(c_mezcla$valor) == 5L - length(con_coma),
      "con parte de las filas con coma, quitar los NA y construir la capa ya no es silencioso")
exige(is.character(leido$lon) && length(c_num$avisos) >= 1 && all(is.na(c_num$valor)),
      "read.csv ya no lee la coma decimal como texto, o as.numeric() ya no avisa al convertirla en NA")
exige(!is.na(c_sf_na$error), "st_as_sf() ya no se detiene ante una coordenada NA")
exige(is.numeric(bien_leido$lon) && max(abs(bien_leido$lon - xy_est[1:5, 1])) < 1e-5,
      "read.csv(dec = ',') ya no lee bien las coordenadas con coma")
D$csv_sf$coma_decimal <- list(
  ejemplo_lon = csv_coma$lon[1],
  clase_leida = class(leido$lon),
  as_numeric_da = as.character(c_num$valor[1]),
  as_numeric_avisa = length(c_num$avisos) >= 1,
  # el aviso, en el idioma de esta máquina y en inglés: R base lo traduce
  as_numeric_aviso = c_num$avisos[1],
  as_numeric_aviso_en = c_num_en$avisos[1],
  st_as_sf_error = c_sf_na$error,
  n_filas = nrow(leido),
  n_na = sum(is.na(c_num$valor)),
  # lo que queda si, tras el aviso, se quitan las filas con NA «para que funcione»
  n_filas_tras_na_omit = nrow(na.omit(malo)),
  clase_con_dec = class(bien_leido$lon),
  n_bien_con_dec = sum(abs(bien_leido$lon - xy_est[1:5, 1]) < 1e-5),
  # tras na.omit no queda ninguna fila: lo que dice st_as_sf y lo que dice plot
  vacio = list(st_as_sf_avisa = length(c_vacio$avisos) >= 1,
               st_as_sf_avisos = c_vacio$avisos, st_as_sf_avisos_en = c_vacio_en$avisos,
               plot_error = c_plot$error, plot_error_en = c_plot_en$error),
  # el archivo donde solo unas filas traen coma: las demás pasan, y en silencio
  mezcla = list(recuento = c(nrow(leido_m), length(con_coma), nrow(c_mezcla$valor)),   # filas, con coma, las que quedan
                clase_leida = class(leido_m$lon),
                st_as_sf_avisa = length(c_mezcla$avisos) >= 1 || !is.na(c_mezcla$error)))

# Mapa: el mundo de fondo y los dos enjambres.
#
# Todo el trabajo de geometría de la costa va con s2 APAGADO. Simplificar
# rompe la topología esférica —«Loop 86: Edge 0 is degenerate»— y s2 se
# niega, con razón; para dibujar una costa de fondo la topología esférica
# no aporta nada y el plano de GEOS sí.
s2_antes <- suppressMessages(sf_use_s2(FALSE))
costa <- st_make_valid(st_union(st_geometry(world)))
# dTolerance en GRADOS: sf avisa de que no es lo correcto para lon/lat, y
# tiene razón en general. Aquí sí lo es: esto no mide nada, es la costa
# de fondo de un mapamundi, y el grado es justo la unidad del lienzo.
costa <- st_make_valid(suppressWarnings(
  st_simplify(costa, dTolerance = 1.5, preserveTopology = TRUE)))
anillos <- suppressWarnings(st_cast(st_cast(costa, "POLYGON"), "LINESTRING"))
suppressMessages(sf_use_s2(s2_antes))
# `lineas` de geo_puntos espera una LISTA de matrices, no un sfc.
lineas_costa <- lapply(anillos, function(g) unclass(st_coordinates(g)[, 1:2, drop = FALSE]))
lineas_costa <- Filter(function(m) nrow(m) >= 4, lineas_costa)

MAPAS$invertidos <- geo_puntos(
  st_coordinates(inv),
  ventana = c(-180, -90, 180, 90),
  lineas = lineas_costa,
  puntos2 = xy_est,
  titulo = "Las 361 estaciones del IDEAM, con la longitud y la latitud cambiadas de sitio",
  leyenda = "rombo = posición correcta · punto = con lon/lat invertidos")

# =====================================================================
# I. MÓDULO 9 — Error posicional, y quién lo paga
# =====================================================================
message("I · degradar la posición a propósito, y medir el sesgo")

cole <- st_read("datos/procesado/bogota_colegios.gpkg", quiet = TRUE)
ancla(nrow(cole), 2209, "sedes educativas de Bogotá", tol = 0)
cole_ll <- st_transform(cole, 4326)
xy_col <- st_coordinates(cole_ll)
xy_col_m <- st_coordinates(cole)
verdad_loc <- st_join(cole["dane_sede"], loc["cod_loca"], join = st_within)$cod_loca

reasigna <- function(g) {
  nuevo <- st_join(g, loc["cod_loca"], join = st_within)$cod_loca
  (is.na(verdad_loc) != is.na(nuevo)) |
    (!is.na(verdad_loc) & !is.na(nuevo) & verdad_loc != nuevo)
}

# (a) redondeo de las coordenadas geográficas
redondeos <- lapply(c(4L, 3L, 2L), function(dg) {
  p <- st_transform(st_as_sf(data.frame(x = round(xy_col[, 1], dg),
                                        y = round(xy_col[, 2], dg)),
                             coords = c("x", "y"), crs = 4326), st_crs(cole))
  d <- dist_elip(st_geometry(cole_ll), st_transform(st_geometry(p), 4326))
  cam <- reasigna(p)
  list(decimales = dg,
       n_posiciones = length(unique(paste(round(xy_col[, 1], dg), round(xy_col[, 2], dg)))),
       desplaz_med_m = r10(mean(d)), desplaz_max_m = r10(max(d)),
       n_cambian = sum(cam), pct_cambian = r10(100 * mean(cam)))
})

# (b) ruido gaussiano en METROS, que es como se comporta de verdad un
# geocodificador: no redondea, se equivoca.
set.seed(SEM_RUIDO)
ruidos <- lapply(c(50, 150, 500), function(s) {
  p <- st_as_sf(data.frame(x = xy_col_m[, 1] + rnorm(nrow(xy_col_m), 0, s),
                           y = xy_col_m[, 2] + rnorm(nrow(xy_col_m), 0, s)),
                coords = c("x", "y"), crs = st_crs(cole))
  d <- as.numeric(st_distance(st_geometry(cole), st_geometry(p), by_element = TRUE))
  cam <- reasigna(p)
  list(sigma_m = s, desplaz_med_m = r10(mean(d)), desplaz_max_m = r10(max(d)),
       n_cambian = sum(cam), pct_cambian = r10(100 * mean(cam)), cambia = cam)
})

# EL SESGO: el mismo error no cuesta lo mismo en toda la ciudad, y lo
# que lo explica NO es la riqueza sino la GEOMETRÍA de la unidad. Se
# mide contra perímetro/área, que es lo que la teoría predice: la
# probabilidad de que un punto cruce el borde escala con perímetro × σ
# repartido sobre el área.
#
# CON RÉPLICAS, Y NO CON UNA. Una sola realización del ruido daba
# correlaciones de 0,38 y de 0,72 según la semilla, y localidades con
# «20,00 %» que eran cuatro sedes de veinte. Eso no es una medida, es
# una anécdota. Con N_REP realizaciones la tasa de cada localidad es un
# promedio con su error de Monte Carlo publicado, igual que la cobertura
# del módulo 4 del capítulo 1.
N_REP <- 200L
loc$perim_km <- as.numeric(st_length(st_cast(st_geometry(loc), "MULTILINESTRING"))) / 1000
loc$area_km2 <- as.numeric(st_area(loc)) / 1e6
loc$compacidad <- loc$perim_km / loc$area_km2

set.seed(SEM_RUIDO + 1L)
reps <- vapply(seq_len(N_REP), function(k) {
  pk <- st_as_sf(data.frame(x = xy_col_m[, 1] + rnorm(nrow(xy_col_m), 0, 150),
                            y = xy_col_m[, 2] + rnorm(nrow(xy_col_m), 0, 150)),
                 coords = c("x", "y"), crs = st_crs(cole))
  as.numeric(reasigna(pk))
}, numeric(nrow(cole)))                     # sedes x réplicas

tasa_sede <- rowMeans(reps)                 # P(cambiar) de cada sede
agg <- aggregate(tasa_sede, list(cod = verdad_loc), function(z) c(n = length(z), p = mean(z)))
agg <- data.frame(cod = agg$cod, n = as.integer(agg$x[, 1]), tasa = agg$x[, 2])
agg <- merge(agg, st_drop_geometry(loc[, c("cod_loca", "localidad", "perim_km",
                                           "area_km2", "compacidad")]),
             by.x = "cod", by.y = "cod_loca")
agg$localidad <- con_tildes(agg$localidad, NOMBRE_LOC, "una localidad")
# El error de Monte Carlo de la tasa GLOBAL, publicado y no escondido.
tasa_global_rep <- colMeans(reps)
emc_global <- sd(tasa_global_rep) / sqrt(N_REP)
agg_f <- agg[agg$n >= 30, ]
agg_f <- agg_f[order(-agg_f$tasa), ]

# Por estrato, que es la lectura que un lector espera y que el dato NO
# sostiene. Se publica igualmente: decir que el patrón esperado no está
# es un resultado.
est_col <- suppressWarnings(as.integer(cole$estrato))
agg_e <- aggregate(tasa_sede, list(e = est_col), function(z) c(n = length(z), p = 100 * mean(z)))
agg_e <- data.frame(estrato = agg_e$e, n = as.integer(agg_e$x[, 1]),
                    pct = r10(agg_e$x[, 2]))

# R3, segunda pasada (V-03): EL ERROR DE MONTE CARLO DEL «PRIMER PASO». r, ρ, el
# factor máx/mín, las dos tasas extremas y las seis del estrato son funciones de
# las N_REP réplicas. Su error se mide remuestreando las réplicas (bootstrap sobre
# las columnas de `reps`): la desviación de cada cifra entre remuestras es su
# error de Monte Carlo. La prosa publica cada una con los decimales que ese error
# sostiene (uno menos que la cifra donde cae 2·emc), y el factor como el rango
# central del 95 % de las remuestras. Y la conclusión tiene que valer en todas.
B_MC <- 500L
set.seed(SEM_RUIDO + 2L)
idx_loc_f <- lapply(agg_f$cod, function(cd) which(verdad_loc == cd))
niv_e <- sort(unique(stats::na.omit(est_col)))
boot_sesgo <- t(vapply(seq_len(B_MC), function(b) {
  ts <- rowMeans(reps[, sample.int(N_REP, N_REP, replace = TRUE), drop = FALSE])
  tl <- vapply(idx_loc_f, function(i) mean(ts[i]), numeric(1))
  te <- vapply(niv_e, function(e) mean(ts[which(est_col == e)]), numeric(1))
  c(r = cor(tl, agg_f$compacidad), rho = cor(tl, agg_f$compacidad, method = "spearman"),
    factor = max(tl) / min(tl), tmin = 100 * min(tl), tmax = 100 * max(tl),
    peor = which.max(tl), mejor = which.min(tl),
    mono = as.numeric(all(diff(te) >= 0) || all(diff(te) <= 0)), 100 * te)
}, numeric(8 + length(niv_e))))
decimales_mc <- function(emc) as.integer(max(0, floor(-log10(2 * emc))))
emc_b <- function(k) sd(boot_sesgo[, k])
MC_SESGO <- list(
  n_remuestras = B_MC,
  emc_corr_pearson = r10(emc_b("r")), emc_corr_spearman = r10(emc_b("rho")),
  dec_corr = decimales_mc(max(emc_b("r"), emc_b("rho"))),
  emc_tasa_min_pct = r10(emc_b("tmin")), emc_tasa_max_pct = r10(emc_b("tmax")),
  dec_tasa_min = decimales_mc(emc_b("tmin")), dec_tasa_max = decimales_mc(emc_b("tmax")),
  factor_rango = r10(unname(quantile(boot_sesgo[, "factor"], c(0.025, 0.975)))),
  emc_estrato_pct = r10(apply(boot_sesgo[, -(1:8), drop = FALSE], 2, sd)),
  dec_estrato = decimales_mc(max(apply(boot_sesgo[, -(1:8), drop = FALSE], 2, sd))),
  pct_peor_igual = r10(100 * mean(boot_sesgo[, "peor"] == 1)),
  pct_mejor_igual = r10(100 * mean(boot_sesgo[, "mejor"] == nrow(agg_f))),
  pct_estrato_monotono = r10(100 * mean(boot_sesgo[, "mono"] == 1)),
  corr_rango = r10(unname(quantile(boot_sesgo[, "r"], c(0.025, 0.975)))))
message(sprintf("  sesgo · emc r %.4f, rho %.4f; factor %.1f-%.1f; tmin ±%.3f, tmax ±%.3f; peor %.0f %%, mejor %.0f %%, monótono %.1f %%",
                MC_SESGO$emc_corr_pearson, MC_SESGO$emc_corr_spearman, MC_SESGO$factor_rango[1],
                MC_SESGO$factor_rango[2], MC_SESGO$emc_tasa_min_pct, MC_SESGO$emc_tasa_max_pct,
                MC_SESGO$pct_peor_igual, MC_SESGO$pct_mejor_igual, MC_SESGO$pct_estrato_monotono))
exige(all(boot_sesgo[, "r"] > 0) && all(boot_sesgo[, "rho"] > 0) &&
        MC_SESGO$pct_estrato_monotono < 5 && min(boot_sesgo[, "factor"]) > 10,
      paste("el primer paso del módulo 9 ya no sale igual en todas las remuestras de Monte Carlo: r o ρ",
            "dejan de ser positivas, el estrato sale monótono en más del 5 %, o el factor baja de 10"))

D$posicional <- list(
  n_sedes = nrow(cole), n_localidades = nrow(loc),
  semilla_ruido = SEM_RUIDO,
  redondeos = lapply(redondeos, function(r) r[names(r) != "cambia"]),
  ruidos = lapply(ruidos, function(r) r[names(r) != "cambia"]),
  # El ancla externa: la fuente del MEN que T0.4 descartó traía las
  # coordenadas con DOS decimales, y allí 2 403 sedes de Bogotá
  # colapsaban en 398 posiciones. Degradar nuestro dato bueno a dos
  # decimales tiene que reproducir esa densidad.
  men_descartada = list(
    fuente = "x5ay-984n (MEN, sedes nacionales) — descartada en T0.4",
    n_sedes = 2403L, n_posiciones = 398L,
    sedes_por_posicion = r10(2403 / 398)),
  sesgo = list(
    sigma_m = 150, n_replicas = N_REP,
    tasa_global_pct = r10(100 * mean(tasa_sede)),
    emc_global_pct = r10(100 * emc_global),
    n_localidades_con_30 = nrow(agg_f),
    localidad = agg_f$localidad, n = agg_f$n,
    tasa_pct = r10(100 * agg_f$tasa),
    area_km2 = r10(agg_f$area_km2), compacidad = r10(agg_f$compacidad),
    corr_pearson = r10(cor(agg_f$tasa, agg_f$compacidad)),
    corr_spearman = r10(cor(agg_f$tasa, agg_f$compacidad, method = "spearman")),
    tasa_min_pct = r10(100 * min(agg_f$tasa)), tasa_max_pct = r10(100 * max(agg_f$tasa)),
    razon_max_min = r10(max(agg_f$tasa) / min(agg_f$tasa)),
    peor = agg_f$localidad[1], mejor = agg_f$localidad[nrow(agg_f)],
    mc = MC_SESGO),
  por_estrato = list(estrato = agg_e$estrato, n = agg_e$n, pct = agg_e$pct,
                     monotono_en_estrato = as.logical(
                       all(diff(agg_e$pct) >= 0) || all(diff(agg_e$pct) <= 0))))
D$posicional$sedes_por_posicion_2dec <-
  r10(nrow(cole) / redondeos[[3]]$n_posiciones)

# LA CURVA DEL SIMULADOR, CON RÉPLICAS. `ruidos` es UNA realización por σ, y
# la prosa la usa así: un geocodificador concreto se equivoca una vez, y el
# mapa de esa vez se ve idéntico. Pero el simulador unía esas tres en una
# curva y su pie decía «cada punto es un promedio sobre réplicas»: no lo era,
# y en 150 m la curva y la tasa global de su propia lectura daban dos cifras
# distintas para la misma pregunta. Cada σ promedia ahora N_REP realizaciones
# con su error de Monte Carlo; la de 150 m REUTILIZA las del sesgo, así que el
# punto y la lectura son la misma cifra y no dos estimaciones de ella. Las
# semillas son propias: lo que viene detrás vuelve a fijar la suya.
tasa_rep_sigma <- function(s, semilla) {
  set.seed(semilla)
  vapply(seq_len(N_REP), function(k) {
    pk <- st_as_sf(data.frame(x = xy_col_m[, 1] + rnorm(nrow(xy_col_m), 0, s),
                              y = xy_col_m[, 2] + rnorm(nrow(xy_col_m), 0, s)),
                   coords = c("x", "y"), crs = st_crs(cole))
    mean(reasigna(pk))
  }, numeric(1))
}
SIGMAS_CURVA <- vapply(ruidos, function(r) r$sigma_m, numeric(1))
if (!D$posicional$sesgo$sigma_m %in% SIGMAS_CURVA)
  stop("la σ del sesgo no está en la curva: el punto y la lectura dejarían de ser la misma cifra")
curva_rep <- lapply(seq_along(SIGMAS_CURVA), function(i) {
  s <- SIGMAS_CURVA[i]
  if (s == D$posicional$sesgo$sigma_m)
    return(list(pct = 100 * mean(tasa_sede), emc = 100 * emc_global))
  tg <- tasa_rep_sigma(s, SEM_RUIDO + 1L + i)
  list(pct = 100 * mean(tg), emc = 100 * sd(tg) / sqrt(N_REP))
})
D$posicional$curva <- list(
  sigma_m = SIGMAS_CURVA, n_replicas = N_REP,
  pct_medio = r10(vapply(curva_rep, `[[`, 0, "pct")),
  emc_pct = r10(vapply(curva_rep, `[[`, 0, "emc")))
message(sprintf("  curva con %d réplicas por σ: %s %%", N_REP,
                paste(sprintf("%.3f", D$posicional$curva$pct_medio), collapse = " / ")))

# LA CURVA DENSA, para el dibujo (C2-12). Tres σ en un eje de categorías
# hacían parecer que la tasa se acelera; en un eje lineal hacen falta más
# puntos para ver la forma. Las tres de la curva se REUTILIZAN —mismas
# realizaciones, misma cifra que la prosa—, y las demás tienen semilla
# propia. Viaja en cap2_graficos.json: es para dibujar, no para la prosa.
SIGMAS_DENSA <- c(10, 25, 50, 75, 100, 150, 200, 300, 400, 500)
exige(all(SIGMAS_CURVA %in% SIGMAS_DENSA),
      "la curva densa del simulador contiene las tres σ de la prosa")
curva_densa <- lapply(seq_along(SIGMAS_DENSA), function(i) {
  s <- SIGMAS_DENSA[i]
  j <- match(s, SIGMAS_CURVA)
  if (!is.na(j)) return(curva_rep[[j]])
  tg <- tasa_rep_sigma(s, SEM_RUIDO + 100L + i)
  list(pct = 100 * mean(tg), emc = 100 * sd(tg) / sqrt(N_REP))
})

# EL MECANISMO (C2-11, D10 del plan). El recuadro decía que la tasa
# «escala con el perímetro por la desviación, repartido sobre el área», y lo
# medía contra perímetro/área: correlación moderada. El mecanismo de verdad
# es por sede: una sede cambia de localidad si el error la saca de la suya,
# y con un error gaussiano isótropo de desviación σ la componente
# perpendicular al borde más cercano es N(0, σ). Si el borde fuera recto, la
# probabilidad de cruzarlo sería P = Φ(−d/σ), con d la distancia de la sede
# a ese borde. El borde no es recto, así que es una aproximación, y lo que
# vale es cuánto se parece a la simulación: se mide, no se supone.
#
# d se mide en el plano de las sedes (EPSG:9377), que es el mismo en el que
# se suma el ruido: la distancia y el error están en la misma regla. Y se
# mide al conjunto de TODOS los bordes, que para una sede dentro de una
# localidad es el borde de la suya: para llegar a otro hay que cruzar antes
# el propio. Cuenta también el borde exterior de Bogotá, porque salir de la
# ciudad es cambiar de localidad para `reasigna()`.
exige(identical(st_crs(cole), st_crs(loc)),
      "las sedes y las localidades están en el mismo CRS, y es plano")
exige(!isTRUE(st_is_longlat(cole)), "el CRS de las sedes es plano: el ruido se suma en metros")
bordes_loc <- st_union(st_boundary(st_geometry(loc)))
d_borde <- as.numeric(st_distance(st_geometry(cole), bordes_loc))
P_sede <- function(s) pnorm(-d_borde / s)
SIG_SESGO <- D$posicional$sesgo$sigma_m
p_sede <- P_sede(SIG_SESGO)
mec <- aggregate(data.frame(sim = tasa_sede, pred = p_sede),
                 list(cod = verdad_loc), mean)
mec <- merge(mec, agg[, c("cod", "localidad", "n", "compacidad")], by = "cod")
mec <- mec[order(-mec$sim), ]
mec_f <- mec[mec$n >= 30, ]
corr_mec <- cor(mec_f$sim, mec_f$pred)
corr_comp <- cor(mec_f$sim, mec_f$compacidad)
exige(isTRUE(all.equal(sort(mec_f$localidad), sort(D$posicional$sesgo$localidad))),
      "el mecanismo se mide sobre las mismas localidades que la correlación con perímetro/área")
exige(corr_mec > corr_comp,
      "la distancia al borde predice la tasa por localidad mejor que el cociente perímetro/área")
dif_pp <- 100 * (mec_f$pred - mec_f$sim)
i_dif <- which.max(abs(dif_pp))
# LO QUE NO DEPENDE DE LA SEMILLA (verificación de R2, V-02). La predicción es
# exacta, pero la tasa simulada de cada localidad lleva su error de Monte Carlo:
# con otras semillas r variaba en la tercera cifra (0.995-0.997) y «la que más se
# aparta» cambiaba de localidad. La prosa ya no da r con cuatro decimales ni nombra
# esa localidad: dice que r pasa de CORR_SUPERA, y que la mayor diferencia supera
# Z_SUPERA errores de Monte Carlo de su localidad —o sea, que no es solo ruido, sino
# lo que la aproximación del borde recto deja fuera—. Las dos cosas se exigen aquí
# y el auditor las rehace con su propio Monte Carlo y otra semilla.
emc_loc <- vapply(mec_f$cod, function(cd) {
  sd(colMeans(reps[which(verdad_loc == cd), , drop = FALSE])) / sqrt(N_REP)
}, numeric(1))
z_dif <- dif_pp / (100 * emc_loc)
CORR_SUPERA <- 0.99
Z_SUPERA <- 3
exige(corr_mec > CORR_SUPERA && max(abs(z_dif)) > Z_SUPERA,
      "el mecanismo ya no correlaciona por encima del umbral que dice la prosa, o su mayor diferencia ya no supera el ruido de Monte Carlo")
D$posicional$mecanismo <- list(
  sigma_m = SIG_SESGO, n_localidades = nrow(mec_f),
  d_mediana_m = r10(median(d_borde)), d_min_m = r10(min(d_borde)),
  tasa_pred_global_pct = r10(100 * mean(p_sede)),
  tasa_sim_global_pct = D$posicional$sesgo$tasa_global_pct,
  corr_localidades = r10(corr_mec),
  corr_sedes = r10(cor(p_sede, tasa_sede)),
  corr_compacidad = r10(corr_comp),
  # La mayor diferencia y su localidad dependen de la semilla: no van a la prosa
  # ni a la lectura del simulador; se publican para que el auditor compruebe que
  # cuadran con la nube de `GRAF$localidades`.
  dif_max_pp = r10(dif_pp[i_dif]), dif_max_localidad = mec_f$localidad[i_dif],
  # lo que la prosa dice, sin la semilla
  robusto = list(corr_supera = CORR_SUPERA, z_supera = Z_SUPERA,
                 emc_localidad_pp = r10(range(100 * emc_loc))),
  # R3 · T3.2 (D10, par:C2-12): las cifras del panel que deduce Φ(−d/σ). Cuánto
  # vale la probabilidad a una y a dos desviaciones del borde, a qué distancia
  # baja del 1 %, y cuántas sedes quedan más cerca que eso.
  ejemplo = list(p_d_sigma_pct = r10(100 * pnorm(-1)), p_d_2sigma_pct = r10(100 * pnorm(-2)),
                 d_1pct_m = r10(SIG_SESGO * qnorm(0.99)),
                 pct_sedes_bajo_d_1pct = r10(100 * mean(d_borde < SIG_SESGO * qnorm(0.99))),
                 p_d_mediana = r10(pnorm(-median(d_borde) / SIG_SESGO))))
message(sprintf("  mecanismo: r > %.2f y la mayor diferencia es %.1f errores de Monte Carlo (EMC por localidad %.2f-%.2f pp)",
                CORR_SUPERA, max(abs(z_dif)), min(100 * emc_loc), max(100 * emc_loc)))
message(sprintf("  mecanismo Φ(−d/σ): r = %.4f por localidad (perímetro/área: %.4f), %.3f %% frente a %.3f %%",
                corr_mec, corr_comp, 100 * mean(p_sede), D$posicional$sesgo$tasa_global_pct))
GRAF$degradar <- list(
  sigma_m = SIGMAS_DENSA, n_replicas = N_REP,
  pct_medio = round(vapply(curva_densa, `[[`, 0, "pct"), 5),
  emc_pct = round(vapply(curva_densa, `[[`, 0, "emc"), 5),
  pred_pct = round(vapply(SIGMAS_DENSA, function(s) 100 * mean(P_sede(s)), 0), 5))
# Las 20 localidades, para la tabla del mapa y para la dispersión: la tasa
# simulada, la que predice el mecanismo, las sedes y perímetro/área. Las de
# menos de 30 sedes van marcadas: no entran en las correlaciones.
GRAF$localidades <- list(
  localidad = mec$localidad, n = mec$n,
  tasa_pct = round(100 * mec$sim, 5), pred_pct = round(100 * mec$pred, 5),
  compacidad = round(mec$compacidad, 5),
  en_correlacion = as.integer(mec$n >= 30))

# Mapas del módulo 9
#
# EL ENCUADRE ES LA CIUDAD, SIN SUMAPAZ (R-E, C2-09 y C2-10). Con Sumapaz
# dentro, la caja iba de 3.7° a 4.8° de latitud y la ciudad —donde está la
# lección— ocupaba el cuarto de arriba: las localidades que más pierden
# cabían en 40 px. El encuadre es ahora la caja de las otras 19, ajustada
# hacia fuera a la centésima de grado, que es la malla del redondeo. Lo que
# queda fuera se cuenta y se publica.
LOC_FUERA <- "Sumapaz"
loc_19 <- loc[con_tildes(loc$localidad, NOMBRE_LOC, "una localidad") != LOC_FUERA, ]
exige(nrow(loc_19) == nrow(loc) - 1L, "el encuadre urbano deja fuera una sola localidad")
bb19 <- st_bbox(st_transform(loc_19, 4326))
CAJA_URB <- c(floor(bb19[["xmin"]] * 100), floor(bb19[["ymin"]] * 100),
              ceiling(bb19[["xmax"]] * 100), ceiling(bb19[["ymax"]] * 100)) / 100
dentro_urb <- function(xy) xy[, 1] >= CAJA_URB[1] & xy[, 1] <= CAJA_URB[3] &
                           xy[, 2] >= CAJA_URB[2] & xy[, 2] <= CAJA_URB[4]

# Las posiciones redondeadas se guardan SIN REPETIR: son 360 distintas
# para 2 209 sedes, y ese colapso es justo lo que el mapa enseña.
xy_red <- unique(cbind(round(xy_col[, 1], 2), round(xy_col[, 2], 2)))
# Las posiciones REALES viajan en una muestra declarada, no las 2 209: a la
# escala de la ciudad 2 209 puntos son una mancha. Se sortea entre las sedes
# del encuadre, para que las 700 se vean.
N_MUESTRA_MAPA <- 700L
en_urb <- dentro_urb(xy_col)
set.seed(SEMILLA)
i_muestra <- sort(sample(which(en_urb), N_MUESTRA_MAPA))
red_urb <- dentro_urb(xy_red)
# LA MALLA DE 0.01°, en líneas: cada posición redondeada cae en un cruce, y
# eso es lo que el mapa tiene que dejar ver. Antes los 700 rombos de las
# posiciones reales iban ENCIMA de las 360 redondeadas y las tapaban.
malla_x <- seq(CAJA_URB[1], CAJA_URB[3], by = 0.01)
malla_y <- seq(CAJA_URB[2], CAJA_URB[4], by = 0.01)
MALLA <- c(lapply(malla_x, function(x) cbind(c(x, x), CAJA_URB[c(2, 4)])),
           lapply(malla_y, function(y) cbind(CAJA_URB[c(1, 3)], c(y, y))))
exige(all(abs(xy_red[red_urb, ] * 100 - round(xy_red[red_urb, ] * 100)) < 1e-9),
      "cada posición redondeada cae en un cruce de la malla de 0.01°")
MAPAS$degradado <- geo_puntos(
  xy_col[i_muestra, ],
  caja = CAJA_URB,
  puntos2 = xy_red[red_urb, ],
  titulo = sprintf("Bogotá sin %s: %d posiciones reales (muestra) y las %d posiciones que quedan al redondear a dos decimales",
                   LOC_FUERA, N_MUESTRA_MAPA, sum(red_urb)),
  leyenda = "rombo = posición redondeada · punto = posición real")
# La malla viaja aparte de `lineas` (que es el fondo gris de los mapas de
# puntos y no tiene entrada en la leyenda): el registro la da como capa con
# nombre, debajo de los rombos y encima de los puntos.
MAPAS$degradado$malla <- unname(lapply(MALLA, function(m) {
  q <- geo_qxy(m[, 1], m[, 2], CAJA_URB); as.integer(rbind(q$x, q$y))
}))
D$posicional$n_muestra_mapa <- N_MUESTRA_MAPA
D$posicional$n_posiciones_2dec <- nrow(xy_red)
D$posicional$encuadre <- list(
  localidad_fuera = LOC_FUERA, caja = CAJA_URB, malla_grados = 0.01,
  n_lineas_malla = length(MALLA),
  n_sedes_fuera = sum(!en_urb), n_posiciones_dentro = sum(red_urb),
  n_posiciones_fuera = sum(!red_urb))
loc_tasa <- merge(loc_19, data.frame(cod_loca = agg$cod, tasa = 100 * agg$tasa),
                  by = "cod_loca", all.x = TRUE)
exige(!anyNA(loc_tasa$tasa), "las 19 localidades del encuadre tienen tasa")
MAPAS$sesgo_localidades <- geo_poligonos(
  loc_tasa, valor = loc_tasa$tasa,
  n_clases = 5, estilo = "quantile",
  etiquetas = con_tildes(loc_tasa$localidad, NOMBRE_LOC, "una localidad"),
  titulo = sprintf("Sedes que cambian de localidad con %d m de error (%d réplicas), sin %s",
                   SIG_SESGO, N_REP, LOC_FUERA),
  leyenda = "% de las sedes de la localidad", presupuesto = 1000L, verbose = FALSE)

# =====================================================================
# J. MÓDULO 10 — Validación topológica y DE-9IM
# =====================================================================
message("J · topología: lo que st_is_valid caza y lo que st_area calla")

# El lazo. Es el ejemplo canónico y aquí importa por una razón concreta:
# `st_area` sobre él devuelve un número sin quejarse. Es el modo de fallo
# dominante de este proyecto —la operación que devuelve un valor
# plausible en vez de fallar— en tres líneas de código.
lazo <- st_sfc(st_polygon(list(rbind(c(0, 0), c(2, 2), c(2, 0), c(0, 2), c(0, 0)))))
lazo_ok <- st_make_valid(lazo)
ancla(as.numeric(st_area(lazo)), 0, "el área del lazo inválido es 0", tol = 1e-12)
ancla(sum(as.numeric(st_area(lazo_ok))), 2, "el área tras st_make_valid es 2", tol = 1e-9)

# EL CERO ES DEL LAZO SIMÉTRICO, NO DE LAS GEOMETRÍAS INVÁLIDAS (2026-12-03).
# El capítulo enseñaba «el área de una geometría inválida es cero» como
# regla, y era la respuesta correcta de una pregunta del quiz. Solo vale
# para este lazo: sus dos triángulos se recorren en sentidos opuestos y se
# cancelan. Con un lazo ASIMÉTRICO sale un número distinto de cero, menor
# que el área reparada y con todo el aspecto de un área; con un hueco fuera
# del anillo exterior, el área del exterior MENOS la del hueco. Y un vértice
# repetido, que el texto daba por inválido, es válido. Se miden los cuatro.
poli <- function(...) st_sfc(st_polygon(list(...)))
lazo_asim <- poli(rbind(c(0, 0), c(3, 3), c(3, 0), c(0, 1), c(0, 0)))
hueco_fuera <- poli(rbind(c(0, 0), c(4, 0), c(4, 4), c(0, 4), c(0, 0)),
                    rbind(c(5, 5), c(6, 5), c(6, 6), c(5, 6), c(5, 5)))
repetido <- poli(rbind(c(0, 0), c(4, 0), c(4, 0), c(4, 4), c(0, 4), c(0, 0)))
caso_invalido <- function(g) {
  c_area <- captura(as.numeric(st_area(g)))
  list(valido = as.logical(st_is_valid(g)), razon = as.character(st_is_valid(g, reason = TRUE)),
       area = r10(c_area$valor), area_avisa = length(c_area$avisos) > 0 || !is.na(c_area$error),
       area_reparada = r10(sum(as.numeric(st_area(st_make_valid(g))))))
}
CI_asim <- caso_invalido(lazo_asim); CI_hueco <- caso_invalido(hueco_fuera)
CI_rep <- caso_invalido(repetido); CI_lazo <- caso_invalido(lazo)
exige(!CI_asim$valido && CI_asim$area > 0 && CI_asim$area < CI_asim$area_reparada && !CI_asim$area_avisa,
      "el lazo asimétrico ya no devuelve, sin avisar, un área positiva y menor que la reparada")
exige(!CI_hueco$valido && CI_hueco$area > 0 && CI_hueco$area != CI_hueco$area_reparada && !CI_hueco$area_avisa,
      "el polígono con el hueco fuera ya no devuelve, sin avisar, un área distinta de la reparada")
exige(CI_rep$valido && CI_rep$area == CI_rep$area_reparada,
      "un polígono con un vértice consecutivo repetido ya no es válido")
exige(!CI_lazo$valido && CI_lazo$area == 0 && !CI_lazo$area_avisa,
      "el lazo simétrico ya no devuelve área 0 sin avisar")
# Y EN LONGITUD Y LATITUD, CON s2, EL MISMO LAZO SÍ DA UN ERROR: el «sin
# avisar» es de GEOS y de lwgeom (sin s2 vuelve). Se publica: es lo que ve quien mide
# una capa en EPSG:4326 con sf tal como viene.
c_lazo_ll <- con_s2(TRUE, captura(st_area(st_set_crs(lazo, 4326))))
exige(!is.na(c_lazo_ll$error), "st_area() con s2 sobre el lazo en lon/lat ya no se detiene con un error")
# Y con s2 APAGADO el mismo lazo en lon/lat vuelve a dar 0 sin avisar: el
# silencio no es «del plano», es de GEOS y de lwgeom. Quien avisa es s2.
c_lazo_ll_sin <- con_s2(FALSE, captura(as.numeric(st_area(st_set_crs(lazo, 4326)))))
exige(is.na(c_lazo_ll_sin$error) && length(c_lazo_ll_sin$avisos) == 0 && c_lazo_ll_sin$valor == 0,
      "st_area() sin s2 sobre el lazo en lon/lat ya no devuelve 0 sin avisar")

valid_mun <- st_is_valid(mun)
crudo_dep <- st_read("datos/crudo/COL_ADM1.geojson", quiet = TRUE)
valid_crudo <- st_is_valid(crudo_dep)

# DE-9IM: las cinco relaciones canónicas, con su matriz calculada.
A <- st_sfc(st_polygon(list(rbind(c(0, 0), c(4, 0), c(4, 4), c(0, 4), c(0, 0)))))
CASOS <- list(
  disjuntos = rbind(c(6, 6), c(8, 6), c(8, 8), c(6, 8), c(6, 6)),
  tocan     = rbind(c(4, 0), c(6, 0), c(6, 4), c(4, 4), c(4, 0)),
  solapan   = rbind(c(2, 2), c(6, 2), c(6, 6), c(2, 6), c(2, 2)),
  contiene  = rbind(c(1, 1), c(3, 1), c(3, 3), c(1, 3), c(1, 1)),
  iguales   = rbind(c(0, 0), c(4, 0), c(4, 4), c(0, 4), c(0, 0)),
  # El sexto (C2-14): «dentro de» es «contiene» con A y B cambiados, y su
  # matriz es la TRASPUESTA. Es lo que enseña que la matriz no es simétrica.
  dentro    = rbind(c(-1, -1), c(5, -1), c(5, 5), c(-1, 5), c(-1, -1)))
de9im <- vapply(CASOS, function(m)
  st_relate(A, st_sfc(st_polygon(list(m))))[1], character(1))
# Las cinco matrices están publicadas en la especificación OGC Simple
# Features. Se anclan como CADENAS, que es lo que son.
ESPERADO <- c(disjuntos = "FF2FF1212", tocan = "FF2F11212", solapan = "212101212",
              contiene = "212FF1FF2", iguales = "2FFF1FFF2")
for (nm in names(ESPERADO)) {
  N_ANCLAS <- N_ANCLAS + 1L
  if (de9im[[nm]] != ESPERADO[[nm]])
    stop(sprintf("ANCLA ROTA · DE-9IM de «%s»: sale %s y la OGC publica %s",
                 nm, de9im[[nm]], ESPERADO[[nm]]))
}
# La de «dentro» no se ancla a una cifra publicada: se exige que sea la
# traspuesta de la de «contiene», que es lo que la figura afirma.
traspuesta <- function(m) paste(matrix(strsplit(m, "")[[1]], 3, byrow = TRUE), collapse = "")
exige(de9im[["dentro"]] == traspuesta(de9im[["contiene"]]) &&
        de9im[["dentro"]] != de9im[["contiene"]],
      "la matriz DE-9IM de «dentro» es la traspuesta de la de «contiene», y no es la misma")
# Y cada predicado de sf dice TRUE en su caso: el nombre de la fila es el
# de la función que la reconoce, comprobado y no supuesto.
PRED_DE9IM <- c(disjuntos = "st_disjoint", tocan = "st_touches", solapan = "st_overlaps",
                contiene = "st_contains", iguales = "st_equals", dentro = "st_within")
exige(all(vapply(names(PRED_DE9IM), function(nm)
  isTRUE(match.fun(PRED_DE9IM[[nm]])(A, st_sfc(st_polygon(list(CASOS[[nm]]))), sparse = FALSE)[1, 1]),
  logical(1))), "cada predicado de sf reconoce su caso DE-9IM")

# R3 · T3.2 (lec:C2-11): LA MATRIZ LEÍDA CELDA A CELDA, sobre el par «solapan».
# El módulo daba las seis cadenas sin enseñar a leerlas. El panel recorre las
# nueve celdas de 212101212 con la geometría de cada intersección, y aquí se
# CONSTRUYE cada una por su cuenta —sin st_relate— y se exige que su dimensión
# sea la que la cadena dice: 2 un área, 1 una línea, 0 puntos, F nada.
B_sol <- st_sfc(st_polygon(list(CASOS$solapan)))
fA <- st_boundary(A); fB <- st_boundary(B_sol)
c_ii <- st_intersection(A, B_sol)                                   # interior con interior
c_ie <- st_difference(A, B_sol)                                     # interior de A fuera de B
c_ei <- st_difference(B_sol, A)                                     # interior de B fuera de A
c_ib <- st_difference(st_intersection(fB, A), fA)                   # frontera de B dentro de A
c_bi <- st_difference(st_intersection(fA, B_sol), fB)               # frontera de A dentro de B
c_bb <- st_intersection(fA, fB)                                     # frontera con frontera
c_be <- st_difference(fA, B_sol)                                    # frontera de A fuera de B
c_eb <- st_difference(fB, A)                                        # frontera de B fuera de A
dim_de <- function(g) {
  if (length(g) == 0 || all(st_is_empty(g))) return("F")
  as.character(max(st_dimension(g), na.rm = TRUE))
}
celdas_sol <- strsplit(de9im[["solapan"]], "")[[1]]
celdas_hechas <- c(dim_de(c_ii), dim_de(c_ib), dim_de(c_ie), dim_de(c_bi), dim_de(c_bb),
                   dim_de(c_be), dim_de(c_ei), dim_de(c_eb), "2")        # E ∩ E: el plano sin las dos
pts_bb <- st_coordinates(st_cast(c_bb, "POINT"))
exige(identical(celdas_hechas, celdas_sol),
      "las nueve intersecciones construidas a mano ya no dan la cadena DE-9IM del par «solapan»")
# El patrón que el texto escribe a mano, «se tocan por una línea», distingue lo
# que st_touches no distingue: dos cuadrados que comparten un lado y dos que
# solo comparten una esquina.
C_esq <- st_sfc(st_polygon(list(rbind(c(4, 4), c(6, 4), c(6, 6), c(4, 6), c(4, 4)))))
B_toc <- st_sfc(st_polygon(list(CASOS$tocan)))
PATRON_LINEA <- "F***1****"
lado <- st_relate(A, B_toc, pattern = PATRON_LINEA, sparse = FALSE)[1, 1]
esquina <- st_relate(A, C_esq, pattern = PATRON_LINEA, sparse = FALSE)[1, 1]
exige(isTRUE(lado) && isFALSE(esquina) &&
        isTRUE(st_touches(A, B_toc, sparse = FALSE)[1, 1]) && isTRUE(st_touches(A, C_esq, sparse = FALSE)[1, 1]),
      "el patrón F***1**** ya no separa «comparten un lado» de «comparten una esquina», o st_touches ya no da TRUE en los dos")
DE9IM_PANEL <- list(
  caso = "solapan", matriz = de9im[["solapan"]], celdas = celdas_sol,
  medidas = list(area_ii = r10(as.numeric(st_area(c_ii))), area_ie = r10(as.numeric(st_area(c_ie))),
                 area_ei = r10(as.numeric(st_area(c_ei))),
                 long_ib = r10(sum(as.numeric(st_length(c_ib)))), long_bi = r10(sum(as.numeric(st_length(c_bi)))),
                 long_be = r10(sum(as.numeric(st_length(c_be)))), long_eb = r10(sum(as.numeric(st_length(c_eb)))),
                 n_bb = nrow(pts_bb), puntos_bb = unname(lapply(seq_len(nrow(pts_bb)), function(i) unname(pts_bb[i, 1:2])))),
  patron_linea = list(patron = PATRON_LINEA, lado = lado, esquina = esquina,
                      caja_esquina = as.numeric(st_bbox(C_esq)),
                      matriz_esquina = st_relate(A, C_esq)[1]))

# El buffer que cambia de tamaño según el CRS: mismo radio nominal,
# distinta superficie real.
#
# TRES COSAS QUE ESTABAN MAL ROTULADAS (2026-12-03):
#   · `st_buffer(x_4326, 0.01)` se anotaba «0,01 grados» y, con s2
#     encendido —lo de fábrica—, sf toma `dist` en METROS: era un buffer de
#     un centímetro, y de ahí los 8·10⁻¹⁰ km² que el gráfico llamaba
#     «grados sobre 4326». En grados solo va con s2 apagado, y avisando;
#   · el área del buffer en 9377 se publicaba como «área real» y es el área
#     PLANA de un polígono de 120 lados, 60·sen(3°) = 3,14016, que no es π
#     ni es lo que el buffer ocupa en el terreno;
#   · el «radio real» de 9377 era un «1000.00 m» escrito en el JavaScript.
# Ahora todo se mide igual: el área, sobre el elipsoide; el radio, como la
# distancia geodésica del centro a cada vértice del buffer.
p_bog <- pto(BOG[1], BOG[2])
c_b_s2 <- con_s2(TRUE, captura(st_buffer(p_bog, 0.01)))        # con s2: 0,01 METROS
c_b_geos <- con_s2(FALSE, captura(st_buffer(p_bog, 0.01)))     # sin s2: 0,01 GRADOS
b_s2_1000 <- con_s2(TRUE, st_buffer(p_bog, 1000))              # con s2: 1 000 m sobre la esfera
b_ll <- c_b_geos$valor
b_9377 <- st_buffer(st_transform(p_bog, 9377), 1000)           # 1 000 m
b_3857 <- st_buffer(st_transform(p_bog, 3857), 1000)
radios_reales <- function(b) {
  v <- st_coordinates(st_transform(b, 4326))[, 1:2]
  v <- v[-nrow(v), , drop = FALSE]                             # el último repite el primero
  d <- dist_elip(rep(p_bog, nrow(v)),
                 st_sfc(lapply(seq_len(nrow(v)), function(i) st_point(v[i, ])), crs = 4326))
  # norte-sur y este-oeste: los vértices más alineados con cada eje
  list(min = min(d), max = max(d), media = mean(d),
       ns = d[which.max(abs(v[, 2] - BOG[2]))], eo = d[which.max(abs(v[, 1] - BOG[1]))])
}
R9 <- radios_reales(b_9377); R8 <- radios_reales(b_3857); RG <- radios_reales(b_ll)
RS <- radios_reales(b_s2_1000)          # el de s2, para poner los cuatro en una regla
# Lo que la figura del buffer dice de cada barra (C2-06, D6): 9377 queda justo
# pasado el radio pedido, 3857 por debajo, s2 a los dos lados y 0.01° sin s2
# por encima. Si GEOS, s2 o PROJ cambian, el guion para antes que el dibujo.
exige(R9$min > 1000 && R8$max < 1000 && RS$min < 1000 && RS$max > 1000 && RG$min > 1000,
      "los radios reales del buffer ya no quedan donde los describe la figura (9377 encima, 3857 debajo, s2 a los dos lados, 0.01° sin s2 encima)")
n_lados <- nrow(st_coordinates(b_9377)) - 1L
exige(area_elip(c_b_s2$valor) / (pi * 0.01^2) > 1.5 && abs(area_elip(b_s2_1000) / (pi * 1000^2) - 1) < 0.02,
      "el buffer de s2 ya no ocupa bastante más que el círculo a 1 cm y casi lo mismo a 1 000 m")
exige(length(c_b_s2$avisos) == 0 && area_elip(c_b_s2$valor) < 1,
      "st_buffer(x, 0.01) en lon/lat con s2 ya no es, sin avisar, un buffer de menos de 1 m²")
exige(length(c_b_geos$avisos) >= 1 && area_elip(b_ll) > 1e6,
      "st_buffer(x, 0.01) en lon/lat sin s2 ya no toma grados avisando")
exige(abs(as.numeric(st_area(b_9377)) / 1e6 - n_lados / 2 * sin(2 * pi / n_lados)) < 1e-9,
      "el área plana del buffer en 9377 ya no es la del polígono regular de sus lados")
exige(R8$max < 1000 && R9$min > 1000 && R9$max - R9$min < 0.01 && R8$max - R8$min > 1,
      "los radios reales: 9377 ya no pasa de 1 000 m en círculo, o 3857 ya no se queda corto en elipse")

D$topologia <- list(
  lazo = list(area_antes = CI_lazo$area, area_despues = r10(sum(as.numeric(st_area(lazo_ok)))),
              valido_antes = CI_lazo$valido,
              area_avisa = CI_lazo$area_avisa,
              # en lon/lat y con s2, medir el mismo lazo SÍ se detiene
              area_lonlat_s2_error = c_lazo_ll$error,
              # …y con s2 apagado, en lon/lat, calla otra vez
              lonlat_sin_s2 = list(area = r10(c_lazo_ll_sin$valor),
                                   avisa = length(c_lazo_ll_sin$avisos) > 0 || !is.na(c_lazo_ll_sin$error)),
              razon = as.character(st_is_valid(lazo, reason = TRUE)),
              tipo_despues = as.character(st_geometry_type(lazo_ok))[1],
              n_partes_despues = length(st_geometry(st_cast(lazo_ok, "POLYGON")))),
  lazo_asimetrico = CI_asim,
  hueco_fuera = CI_hueco,
  vertice_repetido = CI_rep,
  municipios = list(n = nrow(mun), n_invalidos = sum(!valid_mun, na.rm = TRUE)),
  crudo = list(n = nrow(crudo_dep), n_invalidos = sum(!valid_crudo, na.rm = TRUE)),
  de9im_panel = DE9IM_PANEL,      # R3 · T3.2: la matriz leída celda a celda
  de9im = list(caso = names(de9im), matriz = unname(de9im),
               predicado = unname(PRED_DE9IM[names(de9im)]),
               # Las cajas de A y de cada B (xmin, ymin, xmax, ymax), para que
               # el dibujo no lleve una coordenada escrita a mano.
               caja_a = as.numeric(st_bbox(A)),
               caja_b = unname(lapply(CASOS[names(de9im)], function(m) as.numeric(st_bbox(st_polygon(list(m))))))),
  buffer = list(
    # Las cuatro de siempre, sueltas: el área PLANA en 9377 y en 3857 (la del
    # polígono de n lados), y el área y el radio medio reales del de 3857.
    m9377_area_km2 = r10(as.numeric(st_area(b_9377)) / 1e6),
    m3857_area_km2 = r10(as.numeric(st_area(b_3857)) / 1e6),
    m3857_area_real_km2 = r10(area_elip(st_transform(b_3857, 4326)) / 1e6),
    m3857_radio_real_m = r10(R8$media),
    pedido = list(radio_nominal_m = 1000, n_lados = n_lados),
    # EPSG:9377: el área real y el radio real (del centro a los vértices)
    e9377 = list(area_real_km2 = r10(area_elip(st_transform(b_9377, 4326)) / 1e6),
                 radio_real_m = r10(R9$media), radio_rango_m = r10(c(R9$min, R9$max))),
    # EPSG:3857: el buffer de 1 000 m NO mide 1 000 m sobre el terreno, y no es un círculo
    e3857 = list(radio_ns_m = r10(R8$ns), radio_eo_m = r10(R8$eo),
                 radio_rango_m = r10(c(R8$min, R8$max))),
    # EPSG:4326: con s2 (lo de fábrica) `dist` va en METROS, y no hay aviso;
    # con s2 apagado va en GRADOS, y sf avisa
    lonlat = list(dist = 0.01,
                  con_s2 = list(area_m2 = r10(area_elip(c_b_s2$valor)),
                                avisa = length(c_b_s2$avisos) > 0,
                                area_real_1000_km2 = r10(area_elip(b_s2_1000) / 1e6),
                                # s2 arma el buffer con celdas: cuántas veces ocupa lo que el
                                # círculo de ese radio, con 0.01 m y con 1 000 m
                                veces_el_circulo = r10(c(area_elip(c_b_s2$valor) / (pi * 0.01^2),
                                                         area_elip(b_s2_1000) / (pi * 1000^2))),
                                radio_rango_1000_m = r10(c(RS$min, RS$max))),
                  sin_s2 = list(area_real_km2 = r10(area_elip(b_ll) / 1e6),
                                radio_m = list(ns = r10(RG$ns), eo = r10(RG$eo)),
                                radio_rango_m = r10(c(RG$min, RG$max)),
                                avisos = c_b_geos$avisos))))

# =====================================================================
# K. MÓDULO 11 — Ingeniería de datos geoespaciales
# =====================================================================
message("K · índices espaciales y geohash")

# --- El índice: cuántos pares deja de mirar ---------------------------
cajas <- t(vapply(st_geometry(loc), function(g) as.numeric(st_bbox(g)), numeric(4)))
cand <- sum(vapply(seq_len(nrow(xy_col_m)), function(i)
  sum(xy_col_m[i, 1] >= cajas[, 1] & xy_col_m[i, 1] <= cajas[, 3] &
      xy_col_m[i, 2] >= cajas[, 2] & xy_col_m[i, 2] <= cajas[, 4]), integer(1)))
exactos <- sum(lengths(st_within(cole, loc)))

# --- Geohash, implementado aquí y verificado por decodificación -------
#
# NO se instala `h3jsr` (decisión de Javier, 2026-08-04): el geohash es
# un algoritmo público de cuarenta líneas y así el capítulo puede
# ENSEÑARLO en vez de invocarlo. Lo que no se puede es creerse una
# cadena escrita de memoria: la implementación se verifica contra los
# dos vectores canónicos publicados Y, sobre todo, DECODIFICANDO — cada
# punto tiene que caer dentro de la caja de su propia celda. La primera
# versión de esto traía seis «vectores canónicos» y tres eran inventados.
B32 <- strsplit("0123456789bcdefghjkmnpqrstuvwxyz", "")[[1]]
geohash <- function(lon, lat, n = 8L) {
  n <- as.integer(n)
  vapply(seq_along(lon), function(i) {
    la <- c(-90, 90); lo <- c(-180, 180); bits <- integer(n * 5L); par <- TRUE
    for (k in seq_len(n * 5L)) {
      if (par) { mid <- (lo[1] + lo[2]) / 2
        if (lon[i] >= mid) { bits[k] <- 1L; lo[1] <- mid } else lo[2] <- mid
      } else { mid <- (la[1] + la[2]) / 2
        if (lat[i] >= mid) { bits[k] <- 1L; la[1] <- mid } else la[2] <- mid }
      par <- !par
    }
    paste(B32[vapply(seq_len(n), function(j)
      as.integer(sum(bits[((j - 1L) * 5L + 1L):(j * 5L)] * c(16L, 8L, 4L, 2L, 1L))) + 1L,
      integer(1))], collapse = "")
  }, character(1))
}
geohash_caja <- function(g) {
  idx <- match(strsplit(g, "")[[1]], B32) - 1L
  bits <- unlist(lapply(idx, function(v) as.integer(intToBits(v))[5:1]))
  la <- c(-90, 90); lo <- c(-180, 180); par <- TRUE
  for (b in bits) {
    if (par) { mid <- (lo[1] + lo[2]) / 2; if (b == 1L) lo[1] <- mid else lo[2] <- mid }
    else     { mid <- (la[1] + la[2]) / 2; if (b == 1L) la[1] <- mid else la[2] <- mid }
    par <- !par
  }
  c(lo[1], lo[2], la[1], la[2])
}
# Los DOS vectores que sí están publicados y se pueden citar.
N_ANCLAS <- N_ANCLAS + 2L
if (geohash(-5.6, 42.6, 5) != "ezs42")
  stop("ANCLA ROTA · geohash de (-5,6 · 42,6) debería ser ezs42")
if (geohash(-122.4194, 37.7749, 8) != "9q8yyk8y")
  stop("ANCLA ROTA · geohash de San Francisco debería ser 9q8yyk8y")

gh <- lapply(4:8, function(L) {
  g <- geohash(xy_col[, 1], xy_col[, 2], L)
  cajas_g <- lapply(unique(g), geohash_caja)
  names(cajas_g) <- unique(g)
  dentro <- vapply(seq_along(g), function(i) {
    b <- cajas_g[[g[i]]]
    xy_col[i, 1] >= b[1] && xy_col[i, 1] <= b[2] &&
      xy_col[i, 2] >= b[3] && xy_col[i, 2] <= b[4] }, logical(1))
  anchos <- vapply(cajas_g, function(b) (b[2] - b[1]) * 111.320 * cos(4.65 * pi / 180), numeric(1))
  altos <- vapply(cajas_g, function(b) (b[4] - b[3]) * 110.574, numeric(1))
  list(longitud = L, n_celdas = length(unique(g)), n_dentro = sum(dentro),
       celda_ancho_km = r10(mean(anchos)), celda_alto_km = r10(mean(altos)), g = g)
})
# La verificación que de verdad prueba la implementación.
n_dentro_total <- sum(vapply(gh, `[[`, integer(1), "n_dentro"))
N_ANCLAS <- N_ANCLAS + 1L
if (n_dentro_total != 5L * nrow(cole))
  stop(sprintf("ANCLA ROTA · round-trip del geohash: %d de %d puntos dentro de su celda",
               n_dentro_total, 5L * nrow(cole)))

# El defecto que importa: proximidad en geohash != proximidad en el espacio
Dm <- as.matrix(st_distance(cole)); diag(Dm) <- Inf
vecino <- apply(Dm, 1, which.min)
d_vecino <- Dm[cbind(seq_len(nrow(Dm)), vecino)]
frontera <- lapply(gh, function(x)
  list(longitud = x$longitud,
       n_distinto = sum(x$g != x$g[vecino]),
       pct_distinto = r10(100 * mean(x$g != x$g[vecino]))))

D$ingenieria <- list(
  join = list(n_puntos = nrow(cole), n_poligonos = nrow(loc),
              pares_fuerza_bruta = nrow(cole) * nrow(loc),
              pares_tras_cajas = cand,
              reduccion = r10(nrow(cole) * nrow(loc) / cand),
              aciertos_exactos = exactos,
              sin_poligono = nrow(cole) - exactos),
  geohash = list(
    alfabeto = "0123456789bcdefghjkmnpqrstuvwxyz",
    base = 32L,
    vectores_canonicos = list(
      list(lon = -5.6, lat = 42.6, esperado = "ezs42", obtenido = geohash(-5.6, 42.6, 5)),
      list(lon = -122.4194, lat = 37.7749, esperado = "9q8yyk8y",
           obtenido = geohash(-122.4194, 37.7749, 8))),
    round_trip = list(n_puntos = 5L * nrow(cole), n_dentro = n_dentro_total,
                      completo = n_dentro_total == 5L * nrow(cole)),
    niveles = lapply(gh, function(x) x[names(x) != "g"]),
    frontera = frontera,
    d_vecino_mediana_m = r10(median(d_vecino)),
    d_vecino_media_m = r10(mean(d_vecino))))

# Mapa: las celdas de geohash de longitud 6 sobre Bogotá, con su conteo.
g6 <- gh[[2]]$g   # longitud 5: 50 celdas en vez de 503
cel_unicas <- unique(g6)
cel_poly <- st_sfc(lapply(cel_unicas, function(s) {
  b <- geohash_caja(s)
  st_polygon(list(rbind(c(b[1], b[3]), c(b[2], b[3]), c(b[2], b[4]),
                        c(b[1], b[4]), c(b[1], b[3]))))
}), crs = 4326)
# EL MISMO ENCUADRE QUE EL REDONDEO DEL MÓDULO 9 (verificación de R2, V-12): con las
# celdas de Sumapaz dentro, el mapa medía 166 × 420 px y la ciudad, donde están casi
# todas las sedes, quedaba diminuta. Se dibujan las celdas que tocan la caja de la
# ciudad sin Sumapaz (CAJA_URB, a la centésima de grado); las que quedan enteras fuera
# se cuentan, con sus sedes, y se publican.
caja_urb_ll <- st_as_sfc(st_bbox(c(xmin = CAJA_URB[1], ymin = CAJA_URB[2],
                                   xmax = CAJA_URB[3], ymax = CAJA_URB[4]), crs = 4326))
toca_urb <- con_s2(FALSE, lengths(st_intersects(cel_poly, caja_urb_ll)) > 0)
GH_FUERA <- list(n_celdas = sum(!toca_urb), n_sedes = sum(g6 %in% cel_unicas[!toca_urb]),
                 localidad_fuera = LOC_FUERA)
exige(GH_FUERA$n_celdas > 0 && GH_FUERA$n_sedes < 0.05 * length(g6),
      "el encuadre del geohash deja fuera celdas, y pocas sedes")
cel_unicas <- cel_unicas[toca_urb]
cel_poly <- cel_poly[toca_urb]
cel_sf <- st_sf(celda = cel_unicas, n = as.integer(table(g6)[cel_unicas]),
                geom = st_transform(cel_poly, 9377))
MAPAS$geohash <- geo_poligonos(
  cel_sf, valor = cel_sf$n, n_clases = 5, estilo = "quantile",
  titulo = "Celdas de geohash de longitud 5 sobre las sedes de Bogotá",
  leyenda = "sedes por celda", presupuesto = 1500L, verbose = FALSE)
# CORTES ENTEROS, NO CUANTILES (C2-16). Los cuantiles de un conteo con trece
# celdas de una sede empataban en 1: la primera clase salía «1 – 1» y vacía,
# y la última «84.2 – 218». Un conteo se clasifica en enteros. Las clases
# son las de classInt —cerradas por la izquierda—: 1–2, 3–10, 11–50,
# 51–100 y de 101 al máximo, y la plantilla las rotula así porque el mapa
# declara `cortes_enteros`.
CORTES_GH <- c(1, 3, 11, 51, 101, max(cel_sf$n))
exige(min(cel_sf$n) >= CORTES_GH[1] && all(diff(CORTES_GH) > 0),
      "los cortes enteros del geohash cubren todas las celdas")
ci_gh <- classInt::classIntervals(cel_sf$n, style = "fixed", fixedBreaks = CORTES_GH)
MAPAS$geohash$estilo <- "fixed"
MAPAS$geohash$cortes <- as.numeric(CORTES_GH)
MAPAS$geohash$clase <- as.integer(classInt::findCols(ci_gh))
MAPAS$geohash$cortes_enteros <- TRUE
MAPAS$geohash$tam <- as.integer(table(factor(MAPAS$geohash$clase, levels = seq_len(length(CORTES_GH) - 1L))))
exige(all(MAPAS$geohash$tam > 0), "ninguna clase del mapa del geohash queda vacía")
exige(identical(MAPAS$geohash$clase,
                findInterval(cel_sf$n, CORTES_GH, rightmost.closed = TRUE)),
      "classInt cierra las clases por la izquierda, como las rotula la plantilla")

# =====================================================================
# L. Lo que se ve en cada mapa
# =====================================================================
# Cada mapa del capítulo lleva desde el 2026-11-02 una descripción larga:
# lo que se VE en él, para quien no lo ve —dónde crecen las elipses, qué
# departamento sale más oscuro, dónde aterrizan las estaciones invertidas—.
# La escribe el ensamblador con cifras de aquí, y lo que el JSON ya traía
# (las indicatrices, el valor de cada unidad, la caja de las invertidas) no
# se repite. Aquí va lo que faltaba: la rejilla de las indicatrices en
# grados, los extremos con su nombre y su zona, el paso de la cuadrícula del
# redondeo y en qué localidad caen las celdas de geohash. `audita_cap2.py`
# lo recalcula todo en Python, por otro camino.
message("L · lo que se ve en cada mapa")

# La zona de un punto dentro de la caja de un mapa, por tercios: «norte»,
# «suroccidente», «centro»… Es la regla del capítulo 5. La caja es la del
# dibujo (`geo_caja`), así que la palabra describe el sitio en el lienzo.
zona_de <- function(x, y, caja) {
  fx <- (x - caja[1]) / (caja[3] - caja[1])
  fy <- (y - caja[2]) / (caja[4] - caja[2])
  ns <- c("sur", "", "norte")[findInterval(fy, c(1, 2) / 3) + 1]
  eo <- c("occidente", "", "oriente")[findInterval(fx, c(1, 2) / 3) + 1]
  ifelse(ns == "" & eo == "", "centro",
         ifelse(ns == "", eo, ifelse(eo == "", ns, paste0(c(norte = "nor", sur = "sur")[ns], eo))))
}
# Una tabla de frecuencias de mayor a menor, y a igualdad por nombre: `sort`
# no promete el orden de los empates, y el JSON tiene que salir igual cada vez.
ordena_tabla <- function(x) {
  tb <- table(x)
  if (!length(tb)) return(tb)
  tb[order(-as.integer(tb), names(tb))]
}

# --- Módulo 3: dónde se deforma cada proyección -----------------------
# Las indicatrices llegan al navegador en coordenadas del lienzo; para decir
# DÓNDE se deforma una proyección hacen falta en grados. Es la rejilla que
# se le pasó a geo_proyeccion(), en el mismo orden. La deformación angular
# MÍNIMA no estaba publicada (la tabla trae la mediana y la máxima).
CENTRO_AEQD <- c(-74.0721, 4.711)
exige(isTRUE(all.equal(CENTRO_AEQD, c_azi)), "el centro de la azimutal leído del CRS no es el de las distancias")
if (!grepl("lat_0=4.711 +lon_0=-74.0721", PROY_MUNDO[[6]]$crs, fixed = TRUE))
  stop("el centro de la azimutal equidistante ya no es el que se mide aquí")
rej_sfc <- st_sfc(lapply(seq_len(nrow(REJ)), function(i) st_point(c(REJ$lon[i], REJ$lat[i]))),
                  crs = 4326)
d_centro <- dist_elip(rej_sfc, rep(pto(CENTRO_AEQD[1], CENTRO_AEQD[2]), nrow(REJ))) / 1000
om_ext <- vapply(c(list(PROY_PLANO), PROY_MUNDO), function(p) {
  tt <- geo_tissot(p$crs, REJ$lon, REJ$lat)
  if (nrow(tt) != nrow(REJ)) stop("geo_tissot perdió puntos de la rejilla en ", p$nombre)
  range(tt$omega) * 180 / pi
}, numeric(2))
om_min <- om_ext[1, ]
# El máximo en grados, para la vista equirrectangular, que no está en la tabla
# de las seis proyecciones (de ahí sacan el suyo las otras descripciones).
om_max <- om_ext[2, ]

# --- Módulo 4: los meridianos centrales, leídos del CRS ----------------
meridiano <- function(epsg) {
  p4 <- st_crs(epsg)$proj4string
  as.numeric(sub("+lon_0=", "", regmatches(p4, regexpr("\\+lon_0=[-0-9.]+", p4)), fixed = TRUE))
}
MER_CO <- c(e3116 = meridiano(3116), e9377 = meridiano(9377))
ancla(MER_CO[["e3116"]], -74.0775079166667, "EPSG:3116 · meridiano central", tol = 1e-9)
ancla(MER_CO[["e9377"]], -73, "EPSG:9377 · meridiano central", tol = 1e-9)
exige(abs(MER_CO[["e3116"]] - LON_MC_3116) < 1e-9 && abs(MER_CO[["e9377"]] - LON_MC_9377) < 1e-9 &&
        MER_CO[["e9377"]] > lon_escala1[["oeste"]] &&
        MER_CO[["e9377"]] < lon_escala1[["este"]],
      "el meridiano de 3116 con que se cuentan los lados no es el del CRS, o la línea de escala 1 de 9377 no rodea su meridiano")
# Los dos meridianos de la nube del módulo 4, leídos del CRS como los de aquí.
GRAF$error_municipios$meridianos <- as.list(round(MER_CO, 6))

# --- Módulo 4: el error de 3116, departamento a departamento ----------
dep_nom <- nombre_dep(dep$shapeName)
dep_cen9 <- st_coordinates(st_centroid(st_geometry(st_transform(dep_ll, 9377))))
dep_cenll <- st_coordinates(suppressWarnings(st_centroid(st_geometry(dep_ll))))
dep_zona <- zona_de(dep_cen9[, 1], dep_cen9[, 2], MAPAS$error_3116$caja)
o_err <- order(-dep_err)
extremo_dep <- function(ii) lapply(ii, function(i)
  list(departamento = dep_nom[i], pct = r10(dep_err[i]), zona = dep_zona[i],
       lon_centroide = r10(dep_cenll[i, 1])))
cor_mer <- cor(dep_err, abs(dep_cenll[, 1] - MER_CO[["e3116"]]), method = "spearman")

# --- Módulo 9: el sesgo, las 20 localidades del mapa ------------------
# El cuadro del módulo usa las 17 con 30 sedes o más; el MAPA pinta las 20,
# y la descripción describe el mapa. Va con cuántas sedes tiene cada una,
# para poder decir cuándo un color sale de muy pocas.
n_sedes_loc <- as.integer(table(factor(verdad_loc, levels = loc_tasa$cod_loca)))
o_ses <- order(-loc_tasa$tasa, loc_tasa$cod_loca)
ses_loc <- data.frame(
  localidad = con_tildes(loc_tasa$localidad, NOMBRE_LOC, "una localidad")[o_ses],
  pct = r10(loc_tasa$tasa[o_ses]), n_sedes = n_sedes_loc[o_ses])
if (anyNA(ses_loc$pct)) stop("una localidad del mapa del sesgo no tiene tasa")

# --- Módulo 9: la cuadrícula del redondeo -----------------------------
# Redondear a dos decimales deja las sedes en los cruces de una cuadrícula
# de 0.01°. Cuánto mide eso en el suelo depende de la latitud: se mide en la
# mediana de las sedes, sobre el elipsoide.
lat0 <- median(xy_col[, 2]); lon0 <- median(xy_col[, 1])
paso_lat_m <- dist_elip(pto(lon0, lat0), pto(lon0, lat0 + 0.01))
paso_lon_m <- dist_elip(pto(lon0, lat0), pto(lon0 + 0.01, lat0))
por_pos <- table(paste(round(xy_col[, 1], 2), round(xy_col[, 2], 2)))
if (length(por_pos) != D$posicional$n_posiciones_2dec)
  stop("las posiciones de la cuadrícula no son las del mapa del redondeo")

# --- Módulo 11: en qué localidad caen las celdas de geohash -----------
# Cada celda se nombra por la localidad de la MAYORÍA de sus sedes, no por
# la de su centro: una celda de 5 km pisa dos o tres localidades, y lo que
# el color cuenta son sus sedes.
loc_sede <- rep(NA_character_, length(verdad_loc))
con_loc <- !is.na(verdad_loc)
loc_sede[con_loc] <- con_tildes(loc$localidad[match(verdad_loc[con_loc], loc$cod_loca)],
                                NOMBRE_LOC, "una localidad")
celdas_gh <- lapply(cel_unicas, function(s) {
  en <- g6 == s
  tb <- ordena_tabla(loc_sede[en])
  # Una celda cuyas sedes no caen en ninguna localidad (la sede que el
  # join del módulo 11 deja fuera) se queda sin nombre, y no se inventa.
  list(celda = s, n = sum(en), localidad = if (length(tb)) names(tb)[1] else NA_character_,
       sedes_localidad = if (length(tb)) as.integer(tb[1]) else 0L)
})
n_cel <- vapply(celdas_gh, function(z) as.integer(z$n), integer(1))
if (!identical(n_cel, as.integer(MAPAS$geohash$valor)))
  stop("las celdas de geohash no son las del mapa, en el mismo orden")
o_gh <- order(-n_cel, cel_unicas)
# Las celdas del color MÁS CLARO que se ve. No «las de 1 a 3 sedes», que es
# lo que parece decir la leyenda: los cortes por cuantiles empatan en 1, la
# primera clase («1 – 1») sale vacía y las celdas de 3 sedes caen en la clase
# siguiente. La descripción cuenta lo que se ve, y lo que se ve es el color.
clase_gh <- as.integer(MAPAS$geohash$clase)
clara <- clase_gh == min(clase_gh)
tb_claras <- ordena_tabla(vapply(celdas_gh[clara], function(z) z$localidad, ""))

D$visto <- list(
  proyecciones_mundo = list(
    lon = REJ$lon, lat = REJ$lat,
    centro_azimutal = CENTRO_AEQD,
    dist_centro_km = r10(d_centro),
    # el borde de la azimutal (V-11): el antípoda, y el anillo con que se dibuja
    antipoda_km = r10(d_antipoda_km), anillo_km = ANILLO_KM,
    omega_min_grados = r10(om_min), omega_max_grados = r10(om_max)),
  proyecciones_colombia = list(
    lon = REJ_CO$lon, lat = REJ_CO$lat,
    # El mapa trae la ω de cada vista en radianes; el texto la dice en grados.
    omega_max_grados = r10(vapply(MAPAS$proyecciones_colombia$vistas,
                                  function(v) v$omega_max * 180 / pi, numeric(1))),
    meridiano_3116 = r10(MER_CO[["e3116"]]), meridiano_9377 = r10(MER_CO[["e9377"]])),
  error_3116 = list(
    mayores = extremo_dep(o_err[1:3]),
    menores = extremo_dep(rev(o_err)[1:3]),
    cor_spearman_distancia_meridiano = r10(cor_mer)),
  sesgo = list(localidad = ses_loc$localidad, pct = ses_loc$pct, n_sedes = ses_loc$n_sedes,
               umbral_cuadro = 30L),
  degradado = list(paso_grados = 0.01, lat_referencia = r10(lat0),
                   paso_lat_m = r10(paso_lat_m), paso_lon_m = r10(paso_lon_m),
                   max_sedes_posicion = as.integer(max(por_pos))),
  geohash = list(
    mayores = lapply(celdas_gh[o_gh[1:3]], function(z) z[c("n", "localidad", "sedes_localidad")]),
    clase_clara = min(clase_gh), n_claras = sum(clara),
    claras_min = min(n_cel[clara]), claras_max = max(n_cel[clara]),
    claras_localidad = names(tb_claras), claras_n = as.integer(tb_claras),
    fuera = GH_FUERA))
message(sprintf(paste("  error de 3116: mayor %s (%s), menor %s (%s), Spearman con la distancia",
                      "al meridiano %.3f · sesgo: de %s a %s · geohash: %d celdas claras, de %d a %d sedes"),
                dep_nom[o_err[1]], dep_zona[o_err[1]], dep_nom[rev(o_err)[1]],
                dep_zona[rev(o_err)[1]], cor_mer, ses_loc$localidad[1],
                ses_loc$localidad[nrow(ses_loc)], sum(clara), min(n_cel[clara]), max(n_cel[clara])))

# =====================================================================
# M. Coherencia entre módulos, antes de escribir nada
# =====================================================================
message("M · coherencia entre módulos")

# El módulo 3 y el módulo 6 tienen que contar la MISMA historia sobre la
# esfera: la desviación de Mollweide respecto de 1 y el exceso de área de
# s2 sobre Colombia son el mismo fenómeno, y si difirieran en un orden de
# magnitud es que uno de los dos está mal.
desv_moll <- max(abs(tab$s_max[3] - 1), abs(tab$s_min[3] - 1))
exceso_s2 <- abs(D$medir$colombia$dif_esfera_pct) / 100
if (desv_moll / exceso_s2 > 5 || exceso_s2 / desv_moll > 5)
  stop(sprintf(paste("INCOHERENCIA · la brecha esfera/elipsoide sale %.5f en el modulo 3",
                     "y %.5f en el 6: son el mismo fenomeno y no pueden diferir tanto"),
               desv_moll, exceso_s2))

# El módulo 9 tiene que reproducir la densidad de la fuente descartada.
razon_men <- D$posicional$men_descartada$sedes_por_posicion
razon_nuestra <- D$posicional$sedes_por_posicion_2dec
if (abs(razon_nuestra / razon_men - 1) > 0.25)
  stop(sprintf(paste("INCOHERENCIA · degradar a 2 decimales da %.4f sedes por posicion",
                     "y la fuente del MEN daba %.4f"), razon_nuestra, razon_men))

# =====================================================================
# N. Escritura
# =====================================================================
message("N · escritura")
# QUÉ MIDE: el tamaño en disco de cap2_mapas.json, como lo escribe jsonlite (sin
# espacios). No es la cifra del auditor: `audita_cap2.py` suma `json.dumps` de cada
# mapa, con los espacios que pone Python tras «,» y «:», y da ~20 % más (200.3 KB
# frente a 167.7 KB el 2026-12-07). Cada techo va a la medida de su medida más ~5 %
# (verificación de R2, V-13: con 200 sobre 166.8 la guarda ya no mordía).
PRESUPUESTO_MAPAS_KB <- 176L

D$meta <- list(
  capitulo = 2L,
  titulo = "SIG, sistemas de referencia y georreferenciación con sf",
  semana = "2-3",
  generado = format(Sys.Date()),
  semilla = SEMILLA,
  r = R.version.string,
  gdal = as.character(sf_extSoftVersion()[["GDAL"]]),
  geos = as.character(sf_extSoftVersion()[["GEOS"]]),
  proj = as.character(sf_extSoftVersion()[["PROJ"]]),
  anclas_verificadas = N_ANCLAS,
  # los comportamientos de sf, s2, GEOS, GDAL y PROJ que el capítulo afirma
  # y que este guion ejecutó y comprobó (D6 del plan del capítulo 2)
  controles_de_comportamiento = N_CONTROLES,
  sf = as.character(packageVersion("sf")), s2 = as.character(packageVersion("s2")))

# Los CSV que las pestañas de Python necesitan para partir del MISMO
# dato. Sin ellos el bloque de Python del capítulo no podría reproducir
# ninguna cifra de la prosa, y las pestañas serían decorativas.
write.csv(data.frame(
  estacion = seq_len(n_est), lon = r10(xy_est[, 1]), lat = r10(xy_est[, 2])),
  file.path(SALIDAS, "cap2_estaciones.csv"), row.names = FALSE, fileEncoding = "UTF-8")

write.csv(data.frame(
  dane_sede = cole$dane_sede, localidad = cole$localidad,
  estrato = cole$estrato,
  lon = r10(xy_col[, 1]), lat = r10(xy_col[, 2]),
  x_9377 = r10(xy_col_m[, 1]), y_9377 = r10(xy_col_m[, 2])),
  file.path(SALIDAS, "cap2_sedes.csv"), row.names = FALSE, fileEncoding = "UTF-8")

write.csv(data.frame(
  divipola = mun$divipola, municipio = mun$municipio,
  departamento = mun$departamento,
  area_elipsoide_km2 = r10(area_verdad / 1e6),
  area_3116_km2 = r10(as.numeric(st_area(st_transform(mun_ll, 3116))) / 1e6),
  area_9377_km2 = r10(as.numeric(st_area(st_transform(mun_ll, 9377))) / 1e6),
  area_3857_km2 = r10(as.numeric(st_area(st_transform(mun_ll, 3857))) / 1e6),
  lon_centroide = r10(cen[, 1]), lat_centroide = r10(cen[, 2])),
  file.path(SALIDAS, "cap2_areas.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# R3 · T3.3 (D3, lec:C2-04): EL EXTRACTO QUE LEEN LOS BLOQUES DE CÓDIGO. Los
# bloques leían datos/procesado/ y precalculo/salidas/, que no viajan al sitio.
# `genera_datos_cap2.R` escribe en entrega/datos/ los municipios simplificados y
# los dos CSV, comprueba que los archivos de talleres que se reutilizan siguen
# siendo los de datos/procesado/, y calcula las cifras de los bloques de los
# módulos 4 y 6 sobre el extracto y sobre el completo. Va DESPUÉS de los CSV,
# que copia byte a byte.
source(file.path(AQUI, "genera_datos_cap2.R"))
D$extracto <- extracto_cap2(D, salidas = SALIDAS)

write_json(D, file.path(SALIDAS, "cap2_datos.json"),
           auto_unbox = TRUE, digits = 10, pretty = TRUE, na = "null")
write_json(MAPAS, file.path(SALIDAS, "cap2_mapas.json"),
           auto_unbox = TRUE, digits = 8, na = "null")
# Los vectores que solo dibujan las gráficas (las curvas densas de los
# módulos 1, 2 y 9, los municipios de los módulos 4 y 6, las localidades
# del 9). Van aparte del de la prosa porque `audita_texto_base` indexa cada
# número de `cap2_datos.json` con todos sus redondeos: cien cifras de una
# curva le abrirían un punto ciego en el que cualquier número de la prosa
# encontraría pareja. `audita_cap2.py` los recalcula igual.
write_json(GRAF, file.path(SALIDAS, "cap2_graficos.json"),
           auto_unbox = TRUE, digits = 10, na = "null")

kb_d <- file.size(file.path(SALIDAS, "cap2_datos.json")) / 1024
kb_m <- file.size(file.path(SALIDAS, "cap2_mapas.json")) / 1024
message(sprintf("\ncap2_datos.json  %.1f KB", kb_d))
# EL PRESUPUESTO SUBE DE 120 A PRESUPUESTO_MAPAS_KB (R2, 2026-12-07): la
# retícula de meridianos y paralelos de las siete vistas del mundo (C2-02 y
# C2-17), la vista equirrectangular y la malla de 0.01° del redondeo (C2-09).
message(sprintf("cap2_mapas.json  %.1f KB   (presupuesto de geometría: %d KB)", kb_m, PRESUPUESTO_MAPAS_KB))
message(sprintf("cap2_graficos.json  %.1f KB",
                file.size(file.path(SALIDAS, "cap2_graficos.json")) / 1024))
for (nm in names(MAPAS))
  message(sprintf("    %-22s %6.1f KB", nm,
                  nchar(toJSON(MAPAS[[nm]], auto_unbox = TRUE, digits = 8),
                        type = "bytes") / 1024))
if (kb_m > PRESUPUESTO_MAPAS_KB) stop(sprintf(
  "el conjunto de mapas pesa %.1f KB y el listón del capítulo es %d KB", kb_m, PRESUPUESTO_MAPAS_KB))

message("\nCifras que el capítulo va a citar:")
message(sprintf("  datum:   reetiquetar Bogotá 1975 como WGS84 mueve %.2f m de media",
                D$elipsoide$datum$desp_medio_m))
message(sprintf("  grado:   1° de longitud pasa de %.1f m en el ecuador a %.1f m a 80°",
                D$grados$lon_m_elipsoide[1], tail(D$grados$lon_m_elipsoide, 1)))
message(sprintf("  Tissot:  %d proyecciones; conformes %d, equivalentes %d, las dos %d",
                nrow(tab), sum(tab$conforme), sum(tab$equivalente),
                sum(tab$conforme & tab$equivalente)))
message(sprintf("  3857:    omega máx %.5f° y área ×%.5f de mediana sobre el mundo",
                D$proyecciones$tabla$omega_max_grados[2], D$proyecciones$tabla$s_med[2]))
message(sprintf("  EPSG:    9377 razón mín %.6f (= k²) · 3116 razón mín %.6f",
                filas$e9377$razon_min, filas$e3116$razon_min))
message(sprintf("           continente: peor caso 9377 %.5f %% < 3116 %.5f %% · mediana 3116 %.5f %% < 9377 %.5f %%",
                D$epsg$continente$max_9377_pct, D$epsg$continente$max_3116_pct,
                D$epsg$continente$med_3116_pct, D$epsg$continente$med_9377_pct))
message(sprintf("           pero con San Andrés y Providencia gana 3116 en el país entero: %s",
                D$epsg$gana_3116_pais_entero))
message(sprintf("  s2:      la esfera infla Colombia %.5f %% = %.0f km²",
                D$medir$colombia$dif_esfera_pct, D$medir$colombia$dif_esfera_km2))
message(sprintf("  shp:     %d de %d campos con nombre de más de 10 caracteres; ¿truncado simple? %s",
                D$formatos$shapefile$n_campos_largos, D$formatos$shapefile$n_campos,
                D$formatos$shapefile$truncado_simple))
message(sprintf("  lon/lat: invertir manda %d de %d estaciones a %s",
                D$csv_sf$destino$n[which.max(D$csv_sf$destino$n)], n_est,
                D$csv_sf$destino$nombre[which.max(D$csv_sf$destino$n)]))
message(sprintf("  posición: 2 decimales dejan %d posiciones de %d sedes (%.4f por posición)",
                redondeos[[3]]$n_posiciones, nrow(cole), D$posicional$sedes_por_posicion_2dec))
message(sprintf("  sesgo:   global %.4f %% (+- %.4f) · de %.4f %% a %.4f %% según la localidad",
                D$posicional$sesgo$tasa_global_pct, D$posicional$sesgo$emc_global_pct,
                D$posicional$sesgo$tasa_min_pct, D$posicional$sesgo$tasa_max_pct))
message(sprintf("           corr con perímetro/área: Pearson %.5f · Spearman %.5f",
                D$posicional$sesgo$corr_pearson, D$posicional$sesgo$corr_spearman))
message(sprintf("  geohash: %d de %d puntos dentro de su celda (round-trip)",
                n_dentro_total, 5L * nrow(cole)))
message(sprintf("  índice:  %d pares posibles -> %d tras el filtro de cajas (%.2f×)",
                D$ingenieria$join$pares_fuerza_bruta, D$ingenieria$join$pares_tras_cajas,
                D$ingenieria$join$reduccion))
message(sprintf("\n  %d anclas contra la literatura, todas verificadas", N_ANCLAS))
