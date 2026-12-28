# =====================================================================
# genera_datos_cap4.R — el extracto del capítulo 4, alcanzable desde fuera
#
#   Estadística Espacial 2026-II (20929) · R3 · T3.3 del PLAN_Mejora_Capitulo4_Fase1.md
#
# PARA QUÉ EXISTE
#
# Los bloques de código del capítulo 4 leían `datos/procesado/` y `precalculo/salidas/`, que no viajan a
# GitHub Pages: quien copiaba un bloque desde el sitio no lo podía ejecutar. Esto escribe en `entrega/datos/`, que
# sí se publica, lo MÍNIMO que les falta:
#
#   cap4_ventana_urbana.gpkg   el perímetro urbano (copia byte a byte de datos/procesado/bogota_ventana_urbana.gpkg,
#                              sin simplificar)
#   cap4_ventana_dc.gpkg       la unión de las localidades del D.C. (ídem, bogota_ventana_dc.gpkg)
#   cap4_regimenes.csv         cells, japanesepines, redwood y swedishpines de spatstat.data (patron, x, y)
#
# Y UNO QUE NO ESCRIBE, PORQUE YA ESTÁ PUBLICADO: las sedes se leen de `taller2_sedes.gpkg` (Taller 2). Aquí solo se
# LEE y se comprueba (anclas) que sus coordenadas son las que genera_cap4.R usa. Ningún archivo de `entrega/datos/`
# que ya existía se reescribe.
#
# Las dos ventanas son copias exactas, así que dos corridas dan los mismos bytes; el CSV también (lo comprueba un
# ancla contra `precalculo/salidas/cap4_regimenes.csv`, del que auditan las cifras).
#
# LICENCIAS (las de datos/procesado/procedencia.json; la atribución viaja en el capítulo junto a cada enlace):
#   · sedes: Secretaría de Educación del Distrito, «colegios-bogota-d-c», CC BY-SA 4.0;
#   · ventanas: Secretaría Distrital de Planeación, «perimetro-urbano-bogota-d-c» y «localidad-bogota-d-c», CC BY 4.0
#     (transformadas: unión y reproyección a EPSG:9377);
#   · cells, japanesepines, redwood, swedishpines: spatstat.data, GPL (>= 2).
#
# CÓMO SE REGENERA: lo llama `genera_cap4.R` al final y guarda lo que mide en el campo `extracto` de
# `cap4_datos.json`. Suelto, `precalculo/rscript.sh precalculo/genera_datos_cap4.R` reescribe el extracto y para si
# lo que mide no es lo que el JSON publicado dice.
# Correr desde la carpeta del curso.
# =====================================================================

extracto_cap4 <- function(destino = "entrega/datos", proc = "datos/procesado", salidas = "precalculo/salidas") {
  suppressPackageStartupMessages({ library(sf); library(spatstat.data); library(spatstat.geom)
                                   library(data.table); library(jsonlite) })
  message("Extracto del capítulo 4 → ", destino)
  n_anclas <- 0L
  ancla <- function(cond, que) {
    n_anclas <<- n_anclas + 1L
    if (!isTRUE(cond)) stop("ANCLA ROTA (extracto del cap. 4) · ", que, call. = FALSE)
  }
  dir.create(destino, recursive = TRUE, showWarnings = FALSE)
  ruta <- function(f) file.path(destino, f)
  md5 <- function(f) unname(tools::md5sum(f))

  # 1. Las sedes ya publicadas por el Taller 2 son las que usa el precálculo
  f_sed <- ruta("taller2_sedes.gpkg")
  ancla(file.exists(f_sed), "falta taller2_sedes.gpkg: regenera el Taller 2 con datos_taller2.R")
  sed <- st_read(f_sed, quiet = TRUE)
  cole <- st_read(file.path(proc, "bogota_colegios.gpkg"), quiet = TRUE)
  ancla(nrow(sed) == 2209L && st_crs(sed)$epsg == 9377L, "taller2_sedes.gpkg ya no son 2 209 sedes en EPSG:9377")
  ancla(nrow(cole) == nrow(sed) && identical(unname(st_coordinates(sed)), unname(st_coordinates(cole))),
        "las coordenadas de taller2_sedes.gpkg no son las de datos/procesado/bogota_colegios.gpkg")

  # 2. Las dos ventanas, copiadas sin tocar
  for (nm in c("urbana", "dc")) {
    de <- file.path(proc, sprintf("bogota_ventana_%s.gpkg", nm))
    a <- ruta(sprintf("cap4_ventana_%s.gpkg", nm))
    ancla(file.copy(de, a, overwrite = TRUE), paste("no se pudo copiar", basename(de)))
    ancla(md5(de) == md5(a), paste("la copia de", basename(de), "no es idéntica"))
    v <- st_read(a, quiet = TRUE)
    ancla(nrow(v) == 1L && st_crs(v)$epsg == 9377L && all(st_is_valid(v)),
          paste(basename(a), "no es un polígono válido en EPSG:9377"))
  }

  # 3. Los canónicos, de spatstat.data
  data(list = c("cells", "japanesepines", "redwood", "swedishpines"), package = "spatstat.data",
       envir = environment())
  f_reg <- ruta("cap4_regimenes.csv")
  fwrite(rbindlist(lapply(list(cells = cells, japanesepines = japanesepines, redwood = redwood,
                               swedishpines = swedishpines),
                          function(z) data.table(x = z$x, y = z$y)), idcol = "patron"), f_reg)
  s <- file.path(salidas, "cap4_regimenes.csv")
  ancla(file.exists(s) && md5(s) == md5(f_reg),
        "cap4_regimenes.csv de entrega/datos no es el de precalculo/salidas")

  # 4. Lo que el capítulo dice de cada archivo que enlaza
  info <- function(f, filas, columnas) list(archivo = f, ruta = paste0("entrega/datos/", f),
                                            kb = round(file.size(ruta(f)) / 1024),
                                            filas = filas, columnas = columnas)
  reg <- fread(f_reg)

  # 5. Procedencia y licencias: ninguna se escribe en el ensamblador. Las de Bogotá, de procedencia.json; la del
  # paquete, de su DESCRIPTION. Las dos direcciones de catálogo de las ventanas las comprobó el coordinador en
  # datosabiertos.bogota.gov.co el 2026-12-28 (la de las sedes está en procedencia.json).
  p <- fromJSON(file.path(proc, "procedencia.json"), simplifyVector = FALSE)
  col <- p$BOGOTA_COLEGIOS; urb <- p$BOGOTA_VENTANA_URBANA; dc <- p$BOGOTA_VENTANA_DC
  ancla(identical(urb$licencia, dc$licencia), "las dos ventanas ya no tienen la misma licencia")
  ancla(identical(col$licencia, "CC BY-SA 4.0") && identical(urb$licencia, "CC BY 4.0"),
        "las licencias de procedencia.json ya no son las verificadas")
  ancla(identical(as.numeric(urb$geometrias_reparadas), 0) && identical(as.numeric(dc$geometrias_reparadas), 0),
        "datos_bogota.R reparó geometrías: la frase de la transformación tiene que decirlo")
  desc <- utils::packageDescription("spatstat.data")
  cat_url <- "https://datosabiertos.bogota.gov.co/dataset/"
  procedencia <- list(
    sedes = list(fuente = "Secretaría de Educación del Distrito", id = "colegios-bogota-d-c",
                 url = col$fuente_url, version = col$version, licencia = col$licencia),
    urbana = list(fuente = "Secretaría Distrital de Planeación", id = "perimetro-urbano-bogota-d-c",
                  url = paste0(cat_url, "perimetro-urbano-bogota-d-c"), licencia = urb$licencia),
    localidades = list(fuente = "Secretaría Distrital de Planeación", id = "localidad-bogota-d-c",
                       url = paste0(cat_url, "localidad-bogota-d-c"), licencia = dc$licencia,
                       n = dc$n_localidades),
    epsg = col$crs,
    paquete = list(nombre = "spatstat.data", version = desc$Version, licencia = desc$License))
  ancla(identical(procedencia$sedes$url, paste0(cat_url, procedencia$sedes$id)),
        "la dirección de las sedes en procedencia.json ya no es la del catálogo")

  res <- list(
    sedes = info("taller2_sedes.gpkg", nrow(sed), c(setdiff(names(sed), attr(sed, "sf_column")), "geometría")),
    urbana = info("cap4_ventana_urbana.gpkg", 1L, names(st_read(ruta("cap4_ventana_urbana.gpkg"), quiet = TRUE))),
    dc = info("cap4_ventana_dc.gpkg", 1L, names(st_read(ruta("cap4_ventana_dc.gpkg"), quiet = TRUE))),
    regimenes = info("cap4_regimenes.csv", nrow(reg), names(reg)),
    procedencia = procedencia,
    n_anclas = n_anclas)
  message(sprintf("  extracto: %d anclas", n_anclas))
  res
}

if (sys.nframe() == 0L) {
  medido <- extracto_cap4()
  ya <- jsonlite::fromJSON("precalculo/salidas/cap4_datos.json", simplifyVector = TRUE)$extracto
  if (!is.null(ya) && !isTRUE(all.equal(ya, jsonlite::fromJSON(jsonlite::toJSON(medido, auto_unbox = TRUE)))))
    stop("el extracto difiere de lo que cap4_datos.json publica: corre genera_cap4.R")
}
