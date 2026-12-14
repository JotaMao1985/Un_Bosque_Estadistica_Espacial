# =====================================================================
# genera_datos_cap2.R — el extracto del capítulo 2, alcanzable desde fuera
#
#   Estadística Espacial 2026-II (20929) · R3 · T3.3 (decisión D3 del
#   PLAN_Mejora_Capitulo2_Fase1.md, tomada por Javier «según medida»)
#
# PARA QUÉ EXISTE
#
# Los bloques de código del capítulo 2 leían `datos/procesado/…` y
# `precalculo/salidas/…`, llamaban a `carga_municipios()` y hacían
# `source("precalculo/fuentes.R")`. Nada de eso viaja a GitHub Pages: quien
# copiaba un bloque desde el sitio no lo podía ejecutar (lec:C2-04, C2-05;
# par:C2-20). Esto escribe en `entrega/datos/`, que sí se publica, lo MÍNIMO
# que los bloques y los ejercicios necesitan:
#
#   cap2_municipios.gpkg   los 1 122 municipios, SIMPLIFICADOS (ver abajo),
#                          en EPSG:9377, con tres columnas: divipola,
#                          municipio y departamento
#   cap2_estaciones.csv    las 361 estaciones del IDEAM como columnas de
#                          lon/lat (el CSV del módulo 8, byte a byte)
#   cap2_sedes.csv         las 2 209 sedes de Bogotá como columnas (el CSV
#                          del módulo 9, byte a byte)
#
# Y CUATRO QUE NO ESCRIBE, PORQUE YA ESTÁN PUBLICADOS: `taller2_sedes.gpkg`,
# `taller2_localidades.gpkg`, `taller1_estaciones.gpkg` y
# `taller1_departamentos.gpkg`. Son copias sin tocar de `bogota_colegios.gpkg`,
# `bogota_localidades.gpkg`, `colombia_estaciones_clima.gpkg` y
# `colombia_adm1.gpkg` (los departamentos entran en R5 · T5.2: los leen los
# ejercicios 3, 6 y 11), y los talleres están repartidos: aquí
# solo se LEEN y se comprueba (anclas) que siguen siendo, vértice a vértice
# y columna a columna, los de `datos/procesado/`, de donde salen las cifras.
#
# LA DECISIÓN D3, MEDIDA (2026-12-08)
#
# La geometría municipal completa son 5 031 858 vértices y 81,7 MB. El
# plan daba dos salidas: polígonos simplificados si pesaban menos de ~5 MB
# y no movían las cifras más de lo que el texto declara, o departamentos.
# Se midió `rmapshaper::ms_simplify()` (Visvalingam, conserva la topología
# entre vecinos y no deja ningún municipio vacío) a cuatro niveles:
#
#     keep     vértices      MB     mín. razón 9377 (6 dec.)   Colombia, esfera − elipsoide
#     0.02     107 325      2.39    0.998401 = completo        4 991.30 km² (completo 4 991.35)
#     0.04     207 520      4.34    0.998401 = completo        4 991.33 km²
#     0.06     307 832      6.01    0.998401 = completo        4 991.35 km²
#     0.10     508 615      9.29    0.998401 = completo        4 991.34 km²
#
# Se elige 0.04: el nivel más fiel por debajo de 5 MB. Lo que el capítulo
# publica de razones (el mínimo de 9377, los errores de área del E1, la
# elección de sistema) no se mueve o se mueve en la quinta cifra; lo que
# se mueve son las ÁREAS ABSOLUTAS, porque simplificar recorta y rellena el
# borde. Departamentos habría roto el módulo 4 entero: el mínimo de la
# razón de 9377 es k₀² precisamente porque hay MUNICIPIOS pegados al
# meridiano central, y un departamento promedia una franja ancha.
#
# QUÉ HACE EL CAPÍTULO CON LA DIFERENCIA. La prosa sigue citando las cifras
# de los polígonos completos, que son las verdaderas. Los bloques de código
# imprimen lo que sale del extracto (si no, un estudiante vería otra cosa
# en su pantalla) y, al lado, el texto declara cuánto se separa cada cifra
# de la completa. Las dos salen de aquí: `cifras$extracto` y
# `cifras$completo`, calculadas con LAS MISMAS operaciones que el bloque.
#
# EL ORDEN DE LAS FILAS ES EL DE `carga_municipios()` (el de
# `colombia_adm2.gpkg`): el bloque del módulo 7 toma las 60 primeras.
#
# LOS BYTES SON REPRODUCIBLES: `OGR_CURRENT_DATE` fija la hora que el
# GeoPackage estampa en `gpkg_contents`, y `ms_simplify` es determinista.
# Reejecutar con el mismo dato deja los mismos bytes y ningún diff.
#
# CÓMO SE REGENERA
#
# Lo llama `genera_cap2.R` al final, justo antes de escribir el JSON, y
# guarda lo que mide en el campo `extracto` de `cap2_datos.json`. Suelto,
#
#     precalculo/rscript.sh precalculo/genera_datos_cap2.R
#
# reescribe el extracto y PARA si lo que mide no es lo que el JSON ya
# publicado dice. Las soluciones de los ejercicios (`genera_soluciones.R 2`)
# leen este extracto, así que se regeneran DESPUÉS.
#
# LICENCIAS — se redistribuye un derivado, y la atribución viaja con él
# (en el capítulo, junto a cada enlace; las licencias son las de
# `datos/procesado/procedencia.json`):
#   · municipios: límites del DANE (MGN) vía geoBoundaries, CC BY 4.0;
#   · estaciones: IDEAM, CC BY-SA 4.0;
#   · sedes: Secretaría de Educación del Distrito, CC BY-SA 4.0;
#   · localidades: Secretaría Distrital de Planeación, CC BY 4.0.
#
# Correr desde la carpeta del curso.
# =====================================================================

KEEP_CAP2 <- 0.04       # la fracción de vértices que conserva ms_simplify (D3, medido arriba)

extracto_cap2 <- function(D, destino = "entrega/datos", proc = "datos/procesado",
                          salidas = "precalculo/salidas") {
  suppressPackageStartupMessages({ library(sf); library(rmapshaper); library(jsonlite) })
  message("Extracto del capítulo 2 → ", destino)
  if (!exists("carga_municipios", mode = "function")) source("precalculo/fuentes.R")

  antes <- Sys.getenv("OGR_CURRENT_DATE", unset = NA)
  Sys.setenv(OGR_CURRENT_DATE = "2026-12-08T00:00:00Z")
  on.exit(if (is.na(antes)) Sys.unsetenv("OGR_CURRENT_DATE")
          else Sys.setenv(OGR_CURRENT_DATE = antes), add = TRUE)
  s2_antes <- suppressMessages(sf_use_s2())
  on.exit(suppressMessages(sf_use_s2(s2_antes)), add = TRUE)

  n_anclas <- 0L
  ancla <- function(cond, que) {
    n_anclas <<- n_anclas + 1L
    if (!isTRUE(cond)) stop("ANCLA ROTA (extracto del cap. 2) · ", que, call. = FALSE)
  }
  r10 <- function(x) round(as.numeric(x), 10)
  con_s2 <- function(usar, expr) {
    a <- suppressMessages(sf_use_s2(usar)); on.exit(suppressMessages(sf_use_s2(a)))
    suppressMessages(force(expr))
  }
  dir.create(destino, recursive = TRUE, showWarnings = FALSE)
  ruta <- function(f) file.path(destino, f)

  # -------------------------------------------------------------------
  # 1. Municipios simplificados: tres columnas, EPSG:9377, orden de la MGN
  # -------------------------------------------------------------------
  mun0 <- carga_municipios()
  ancla(nrow(mun0) == 1122L && st_crs(mun0)$epsg == 9377L, "la capa municipal completa")
  base <- mun0[, c("divipola", "municipio", "departamento")]
  message(sprintf("  simplificando %d vértices con keep = %.2f", nrow(st_coordinates(base)), KEEP_CAP2))
  simp <- st_cast(ms_simplify(base, keep = KEEP_CAP2, keep_shapes = TRUE, sys = FALSE),
                  "MULTIPOLYGON")
  f_mun <- ruta("cap2_municipios.gpkg")
  st_write(simp, f_mun, layer = "cap2_municipios", delete_dsn = TRUE, quiet = TRUE)

  # -------------------------------------------------------------------
  # 2. Los dos CSV de las pestañas, byte a byte los de precalculo/salidas
  # -------------------------------------------------------------------
  f_est <- ruta("cap2_estaciones.csv"); f_sed <- ruta("cap2_sedes.csv")
  file.copy(file.path(salidas, "cap2_estaciones.csv"), f_est, overwrite = TRUE)
  file.copy(file.path(salidas, "cap2_sedes.csv"), f_sed, overwrite = TRUE)
  ancla(unname(tools::md5sum(f_est)) == unname(tools::md5sum(file.path(salidas, "cap2_estaciones.csv"))),
        "cap2_estaciones.csv no es el de precalculo/salidas")
  ancla(unname(tools::md5sum(f_sed)) == unname(tools::md5sum(file.path(salidas, "cap2_sedes.csv"))),
        "cap2_sedes.csv no es el de precalculo/salidas")

  # -------------------------------------------------------------------
  # 3. Las anclas: se RELEE lo escrito
  # -------------------------------------------------------------------
  message("  anclas sobre lo escrito")
  m <- st_read(f_mun, quiet = TRUE)
  ancla(nrow(m) == 1122L && st_crs(m)$epsg == 9377L,
        sprintf("cap2_municipios: %d filas, EPSG %s", nrow(m), st_crs(m)$epsg))
  ancla(identical(m$divipola, mun0$divipola) && identical(m$municipio, mun0$municipio),
        "el orden, los códigos o los nombres de los municipios cambiaron")
  ancla(all(st_is_valid(m)) && !any(st_is_empty(m)), "hay municipios inválidos o vacíos en el extracto")
  ancla(identical(setdiff(names(m), attr(m, "sf_column")), c("divipola", "municipio", "departamento")),
        "el extracto lleva columnas que ningún bloque usa")

  # Los tres archivos de talleres que el capítulo reutiliza: los mismos
  # vértices y las mismas columnas que datos/procesado.
  reutiliza <- list(
    sedes = c("taller2_sedes.gpkg", "bogota_colegios.gpkg"),
    localidades = c("taller2_localidades.gpkg", "bogota_localidades.gpkg"),
    estaciones = c("taller1_estaciones.gpkg", "colombia_estaciones_clima.gpkg"),
    departamentos = c("taller1_departamentos.gpkg", "colombia_adm1.gpkg"))
  leidos <- list()
  for (k in names(reutiliza)) {
    a <- st_read(ruta(reutiliza[[k]][1]), quiet = TRUE)
    b <- st_read(file.path(proc, reutiliza[[k]][2]), quiet = TRUE)
    cols <- setdiff(names(b), attr(b, "sf_column"))
    ancla(identical(st_coordinates(a), st_coordinates(b)) && identical(names(a), names(b)) &&
            all(vapply(cols, function(cl) identical(a[[cl]], b[[cl]]), logical(1))) &&
            st_crs(a) == st_crs(b),
          sprintf("%s ya no es %s", reutiliza[[k]][1], reutiliza[[k]][2]))
    leidos[[k]] <- a
  }

  # -------------------------------------------------------------------
  # 4. Las cifras de los bloques, CON LAS OPERACIONES DE LOS BLOQUES, sobre
  #    el extracto y sobre el polígono completo
  # -------------------------------------------------------------------
  message("  cifras de los bloques de los módulos 4 y 6, sobre el extracto y sobre el completo")
  cifras_de <- function(x) {
    ll <- st_transform(x, 4326)
    verdad <- con_s2(FALSE, as.numeric(st_area(ll)))
    razon <- as.numeric(st_area(st_transform(ll, 9377))) / verdad
    col <- con_s2(TRUE, st_union(st_geometry(ll)))        # la unión del bloque R del M6, con s2
    a_esf <- con_s2(TRUE, as.numeric(st_area(col))) / 1e6
    a_eli <- con_s2(FALSE, as.numeric(st_area(col))) / 1e6
    col_p <- con_s2(FALSE, st_union(st_geometry(ll)))     # la del bloque Python: unión plana en lon/lat
    list(razon_min_9377 = r10(min(razon)),
         n_vertices = nrow(st_coordinates(x)),
         area_esfera_km2 = r10(a_esf), area_elipsoide_km2 = r10(a_eli),
         dif_esfera_km2 = r10(a_esf - a_eli),
         area_elipsoide_union_plana_km2 = r10(con_s2(FALSE, as.numeric(st_area(col_p))) / 1e6),
         suma_9377_km2 = r10(sum(as.numeric(st_area(st_transform(ll, 9377)))) / 1e6))
  }
  ce <- cifras_de(m)
  cc <- cifras_de(base)
  # Lo que el capítulo publica de los polígonos completos (genera_cap2.R) es
  # exactamente lo que aquí sale del completo: si no, el bloque y la prosa
  # estarían midiendo cosas distintas.
  ancla(abs(cc$razon_min_9377 - D$epsg$filas[[which(vapply(D$epsg$filas, `[[`, 0, "codigo") == 9377)]]$razon_min) < 1e-9,
        "el mínimo de la razón de 9377 del completo no es el publicado")
  ancla(abs(cc$dif_esfera_km2 - D$medir$colombia$dif_esfera_km2) < 1e-6 &&
          abs(cc$area_elipsoide_km2 - D$medir$colombia$area_elipsoide_km2) < 1e-6,
        "la esfera y el elipsoide del completo no son los publicados en medir$colombia")
  # LO QUE EL TEXTO DECLARA DEL EXTRACTO: el mínimo de 9377, a las seis
  # cifras que imprime el bloque, no cambia; el exceso de la esfera, en
  # porcentaje con dos decimales, tampoco.
  ancla(round(ce$razon_min_9377, 6) == round(cc$razon_min_9377, 6),
        "el extracto cambia el mínimo de la razón de 9377 a seis cifras")
  pct <- function(z) round(100 * z$dif_esfera_km2 / z$area_elipsoide_km2, 2)
  ancla(pct(ce) == pct(cc), "el extracto cambia el exceso de la esfera en porcentaje a dos decimales")

  # -------------------------------------------------------------------
  # 5. Lo que el capítulo publica del extracto
  # -------------------------------------------------------------------
  ficha <- function(f, filas, columnas, que) {
    b <- file.size(f)
    list(archivo = basename(f), ruta = f, que = que, filas = as.integer(filas),
         columnas = as.list(columnas), bytes = b,
         kb = as.integer(round(b / 1e3)), mb = round(b / 1e6, 1))
  }
  sin_geom <- function(x) setdiff(names(x), attr(x, "sf_column"))
  est <- utils::read.csv(f_est); sed <- utils::read.csv(f_sed)
  f_adm2 <- file.path(proc, "colombia_adm2.gpkg")
  E <- list(
    carpeta = destino,
    municipios = c(ficha(f_mun, nrow(m), sin_geom(m), "municipios simplificados"),
                   list(crs_epsg = 9377L)),
    estaciones_csv = ficha(f_est, nrow(est), names(est), "estaciones como columnas"),
    sedes_csv = ficha(f_sed, nrow(sed), names(sed), "sedes como columnas"),
    sedes = ficha(ruta(reutiliza$sedes[1]), nrow(leidos$sedes), sin_geom(leidos$sedes),
                  "reutilizado del Taller 2"),
    localidades = ficha(ruta(reutiliza$localidades[1]), nrow(leidos$localidades),
                        sin_geom(leidos$localidades), "reutilizado del Taller 2"),
    estaciones = ficha(ruta(reutiliza$estaciones[1]), nrow(leidos$estaciones),
                       sin_geom(leidos$estaciones), "reutilizado del Taller 1"),
    departamentos = ficha(ruta(reutiliza$departamentos[1]), nrow(leidos$departamentos),
                          sin_geom(leidos$departamentos), "reutilizado del Taller 1"),
    # D3, medido: el polígono completo que NO viaja y la simplificación
    simplificacion = list(keep = KEEP_CAP2, metodo = "rmapshaper::ms_simplify (Visvalingam)",
                          completo_mb = round(file.size(f_adm2) / 1e6, 1),
                          completo_vertices = cc$n_vertices, extracto_vertices = ce$n_vertices,
                          pct_vertices = r10(100 * ce$n_vertices / cc$n_vertices)),
    # Las cifras de los bloques de los módulos 4 y 6, del extracto y del completo.
    cifras = list(extracto = ce, completo = cc,
                  dif_esfera_pct = c(pct(cc), pct(ce)))
  )
  nuevos <- c(f_mun, f_est, f_sed)
  E$mb_nuevos <- round(sum(file.size(nuevos)) / 1e6, 1)
  for (k in c("municipios", "estaciones_csv", "sedes_csv", "sedes", "localidades", "estaciones",
              "departamentos"))
    message(sprintf("   %-28s %9.0f B · %d filas", E[[k]]$archivo, E[[k]]$bytes, E[[k]]$filas))
  message(sprintf("   extracto: %d de %d vértices; esfera − elipsoide %.2f km² (completo %.2f)",
                  ce$n_vertices, cc$n_vertices, ce$dif_esfera_km2, cc$dif_esfera_km2))
  message(sprintf("   %d anclas, todas en pie · %.1f MB nuevos", n_anclas, E$mb_nuevos))
  E$n_anclas <- n_anclas
  E
}

# Suelto: reescribe y comprueba contra lo publicado, sin tocar el JSON.
if (sys.nframe() == 0L) {
  source("precalculo/utf8.R")
  source("precalculo/fuentes.R")
  D <- jsonlite::fromJSON("precalculo/salidas/cap2_datos.json", simplifyVector = FALSE)
  if (is.null(D$extracto)) stop("cap2_datos.json no tiene el campo `extracto`: regenera con genera_cap2.R")
  # fromJSON sin simplificar deja listas: las cifras que se comparan se toman de ahí
  D2 <- jsonlite::fromJSON("precalculo/salidas/cap2_datos.json", simplifyVector = TRUE)
  D2$epsg$filas <- D$epsg$filas
  E <- extracto_cap2(D2)
  viejo <- D$extracto
  clave <- function(x) vapply(c("municipios", "estaciones_csv", "sedes_csv", "sedes", "localidades",
                                "estaciones", "departamentos"),
                              function(k) paste(x[[k]]$archivo, x[[k]]$filas, x[[k]]$bytes),
                              character(1))
  if (!identical(clave(E), clave(viejo)))
    stop("el extracto escrito no es el que cap2_datos.json publica: regenera con genera_cap2.R")
  message("El extracto coincide con lo que publica cap2_datos.json.")
}
